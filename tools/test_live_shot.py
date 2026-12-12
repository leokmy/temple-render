#!/usr/bin/env python3
# test_live_shot.py – בדיקות ל-build_trailer --live (T-463, סוכן א, לילה כב). תמונות סינתטיות בלבד (בלי GPT ובלי מודל).
# שימוש: python3 -I tools/test_live_shot.py
# T-1170 (הממציא, תחנה 4): תהליך בן עם פלט עברי – '-X utf8' ו-encoding='utf-8', כדי שהבדיקה תרוץ גם ב-Windows; תוכן הבדיקות לא שונה.
import os, sys, json, tempfile, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live_shot as L

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tmp = tempfile.mkdtemp()

# 1. משכי הקליפים: הסכום פחות המעברים = משך החלון, לפי המשקלים
d = L.clip_durations([{'w': 1}, {'w': 2}, {'w': 1}], 5.5)
check('משכים: סכום − 2 מעברים = 5.5 (%.3f)' % (sum(d) - 2 * L.XF), abs(sum(d) - 2 * L.XF - 5.5) < 1e-9 and abs(d[1] - 2 * d[0]) < 1e-9)
check('קליפ יחיד = משך החלון', L.clip_durations([{}], 5.5) == [5.5])

# 2. עומק: פריים חווה עם <depth_dir>/<frame>_depth.npy → העומק של Blender; בלעדיו → MiDaS; תמונה → midas / מפורש
np.save(os.path.join(tmp, 'F1_depth.npy'), np.ones((9, 16), np.float32))
check('עומק auto לפריים עם npy = עומק Blender', L.clip_depth_spec({'frame': 'F1'}, tmp) == os.path.join(tmp, 'F1_depth.npy'))
check('עומק auto לפריים בלי npy = midas', L.clip_depth_spec({'frame': 'F2'}, tmp) == 'midas')
check('עומק מפורש נשמר', L.clip_depth_spec({'image': 'x.png', 'depth': 'heuristic'}, tmp) == 'heuristic')

# 3. אין דם: אדום רווי שנוסף נמדד; קו דק (חוט הסיקרא) אינו נספר; הזזת אדום קיים אינה "אדום חדש"
src = np.full((180, 320, 3), 90, np.uint8)
out = src.copy(); out[60:100, 100:160] = (0, 0, 230)          # כתם אדום מלא חדש (BGR)
check('כתם אדום חדש נתפס (%.4f > %.3f)' % (L.red_added(src, out), L.RED_MAX), L.red_added(src, out) > L.RED_MAX)
thin = src.copy(); thin[90:92, :] = (0, 0, 230)               # קו דק ברוחב 2 פיקסלים
check('קו אדום דק אינו נספר (חוט הסיקרא)', L.red_added(src, thin) == 0.0)
moved_src = src.copy(); moved_src[20:40, 20:60] = (0, 0, 230)
moved_out = src.copy(); moved_out[30:50, 40:80] = (0, 0, 230)  # אותו כתם, מוזז בפרלקסה
check('אדום קיים שזז אינו "חדש"', L.red_added(moved_src, moved_out) <= L.RED_MAX)
check('אש כתומה אינה אדום רווי', L.red_area(np.dstack([np.full((50, 50), 20, np.uint8), np.full((50, 50), 140, np.uint8), np.full((50, 50), 255, np.uint8)])) == 0.0)

# 4. crop + gamma + 16:9
img = np.zeros((400, 800, 3), np.uint8); img[:, 600:] = 255         # 25% ימני לבן ("השולחן")
p = os.path.join(tmp, 'k.png'); cv2.imwrite(p, img)
pr = L.prep_image(p, {'crop': [0, 0, 0.75, 1]}, 320, 180)
check('crop: 25% הימניים הוצאו (אין לבן)', pr.shape == (180, 320, 3) and pr.max() < 0.05)
g = L.prep_image(p, {'gamma': 0.5}, 320, 180)
check('gamma משנה בהירות (ומשאיר 16:9)', g.shape == (180, 320, 3))

# 5. load_live / live_by_t0 על קובץ הטריילר v29
lv = L.load_live(os.path.join(ROOT, 'shots', 'trailer_v29_live.json'))
m = L.live_by_t0(lv)
titles = json.load(open(os.path.join(ROOT, 'shots', 'trailer_v28_titles.json'), encoding='utf-8'))
t0s = [round(float(x['t0'] if isinstance(x, dict) else x[0]), 2) for x in titles]
check('v29: כל חלונות v28 חיים (%d/%d)' % (sum(t in m for t in t0s), len(t0s)), all(t in m for t in t0s))
bad = [c.get('image') for s in lv['shots'] for c in s['clips'] if 'K12' in str(c.get('image')) or 'K09' in str(c.get('image')) or 'K01' in str(c.get('image'))]
check('v29: בלי K12 (מעוכב), K09, K01', not bad)
k13 = [c for s in lv['shots'] for c in s['clips'] if 'K13' in str(c.get('image'))]
check('v29: K13 רק בחיתוך בלי 25% הימניים (השולחן)', all(c.get('crop') and c['crop'][2] <= 0.75 for c in k13))
# מפת האפקטים: אש/גצים/עשן רק בתמונות שיש בהן אש
FIRE_OK = ('K02', 'K05', 'K08', 'K11', 'TF_01_moked')
fire_bad = [str(c.get('image') or c.get('frame')) for s in lv['shots'] for c in s['clips']
            if set(L.fx_list(c)) & {'fire', 'embers', 'smoke'} and not any(k in str(c.get('image') or c.get('frame')) for k in FIRE_OK)]
check('מפת אפקטים: אש/גצים/עשן רק במקום שיש בו אש %s' % (fire_bad or ''), not fire_bad)

# 6. build_slot מקצה לקצה: שני קליפים סינתטיים (עומק heuristic) → 5.5 ש', מטמון עובד
syn = np.zeros((180, 320, 3), np.uint8); syn[:60] = (110, 60, 30); syn[60:] = (100, 110, 120); syn[:, 140:180] = (190, 190, 180)
cv2.circle(syn, (60, 120), 8, (40, 140, 255), -1)
sp = os.path.join(tmp, 's.png'); cv2.imwrite(sp, syn)
spec = {'t0': 5.5, 'clips': [{'image': sp, 'depth': 'heuristic', 'move': 'dolly_in', 'fx': 'fire,dust', 'seed': 1},
                             {'image': sp, 'depth': 'heuristic', 'move': 'truck_left', 'fx': 'dust,shake', 'seed': 2, 'w': 2}]}
outv = os.path.join(tmp, 'slot.mp4'); cache = os.path.join(tmp, 'cache')
reps = L.build_slot(spec, 2.0, outv, tmp, tmp, None, cache, 320, 180, 10, log=lambda *a: None)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', outv],
                           capture_output=True, text=True, encoding='utf-8', errors='replace').stdout)
check('build_slot: וידאו באורך החלון (%.2f ש\')' % dur, abs(dur - 2.0) < 0.15)
check('build_slot: כל הקליפים עברו את בדיקת האדום', all(r['ok'] for r in reps))
mt = [os.path.getmtime(r['clip']) for r in reps]
L.build_slot(spec, 2.0, outv, tmp, tmp, None, cache, 320, 180, 10, log=lambda *a: None)
check('מטמון: קליפים לא מופקים שוב', mt == [os.path.getmtime(r['clip']) for r in reps])
# הפריים האמצעי שונה מן הראשון (השוט חי, לא קפוא)
cap = cv2.VideoCapture(outv); fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    fr.append(f.astype(np.float32))
check('השוט חי: הפריים האחרון שונה מן הראשון (%.1f)' % np.abs(fr[-1] - fr[0]).mean(), len(fr) > 5 and np.abs(fr[-1] - fr[0]).mean() > 1.0)


# T-472 (לילה כג): ברירות מחדל – עדשה לכל קליפ, הגנת מנורה אוטומטית לשוטי מנורה, ביטול מפורש
e = L.effective({'frame': 'TF_22_hatava2_a'}, {'lens': 'all'})
check('T-472: שוט hatava → protect=menorah ו-lens=all', e.get('protect') == 'menorah' and e.get('lens') == 'all')
check('T-472: V51_menorah_7of7 → protect=menorah', L.effective({'frame': 'V51_menorah_7of7'}).get('protect') == 'menorah')
check('T-472: שוט רגיל – בלי הגנת מנורה', 'protect' not in L.effective({'frame': 'V51_K_kevesh'}, {'lens': 'all'}))
check('T-472: "lens": "" בקליפ גובר על ברירת המחדל', L.effective({'frame': 'X', 'lens': ''}, {'lens': 'all'})['lens'] == '')
check('T-472: "protect": "" מבטל במפורש', L.effective({'frame': 'TF_15_hatava5_a', 'protect': ''})['protect'] == '')

# T-484/T-485 (לילה כד): מסכת כהנים מן המודל, protect דרך apply_protect, pillar → smoke_column, FAIL על חידוד/נטייה
check('T-485: pillar מוחלף ב-smoke_column', L.fx_list(L.effective({'frame': 'X', 'fx': 'fire,pillar,smoke_column'})) == ['fire', 'smoke_column'])
check('T-485: protect_list', L.protect_list({'protect': 'menorah, kohanim'}) == ['menorah', 'kohanim'] and L.protect_list({}) == [])
km = np.zeros((720, 1280), np.uint8); km[300:500, 200:260] = 255; km[320:520, 900:950] = 255; km[10:12, 10:12] = 255
cv2.imwrite(os.path.join(tmp, 'FK_kohanim.png'), km)
check('T-484: מסכת המודל נמצאת ליד העומק', L.kohanim_mask_path({'frame': 'FK'}, '/nonexistent', tmp) == os.path.join(tmp, 'FK_kohanim.png'))
check('T-484: mask_static מפורש גובר', L.kohanim_mask_path({'frame': 'FK', 'mask_static': 'a.png'}, tmp, tmp) == 'a.png')
m = L.prep_mask(os.path.join(tmp, 'FK_kohanim.png'), {}, 640, 360)
bx = L.mask_boxes(m)
check('T-484: שתי דמויות מן המסכה (רעש קטן מסונן) – %s' % bx, len(bx) == 2 and abs(bx[0][0] - 100) <= 3)
mc = L.prep_mask(os.path.join(tmp, 'FK_kohanim.png'), {'crop': [0.5, 0, 1, 1]}, 640, 360)
check('T-484: המסכה נחתכת כמו התמונה (crop)', len(L.mask_boxes(mc)) == 1)
import still_to_motion as S
img = np.full((360, 640, 3), 0.35, np.float32); img[150:250, 100:130] = 0.95; img[160:260, 450:475] = 0.95
disp = np.tile(np.linspace(0.2, 0.8, 360)[:, None], (1, 640)).astype(np.float32)
im2, st, fl, info = L.protect_setup(img, disp, {'frame': 'FK', 'protect': 'kohanim'}, '/nonexistent', tmp, S, 640, 360)
check('T-485: protect kohanim עם מסכת המודל → static מכסה את שתי הדמויות', st is not None and st[200, 115] > 0.5 and st[210, 462] > 0.5 and st[50, 50] < 0.1 and info.get('kohanim_mask'))
check('T-485: ראשי הכהנים רוככו (img שונה רק באזור הדמויות)', np.abs(im2 - img)[:140].max() < 1e-6)
_, st3, fl3, info3 = L.protect_setup(img, disp, {'image': 'x.png', 'protect': 'menorah', 'menorah_box': [0.1, 0.3, 0.4, 0.9]}, tmp, tmp, S, 640, 360)
check('T-496: menorah_box ידני → flames=7 ותיבה בפיקסלים', fl3 == 7 and info3.get('menorah') == [64, 108, 256, 324] and info3.get('menorah_found'))
_, st4, fl4, info4 = L.protect_setup(img, disp, {'image': 'x.png', 'protect': 'menorah'}, tmp, tmp, S, 640, 360)
check('T-496: מנורה שלא אותרה → menorah_found=false', info4.get('menorah_found') is False and fl4 is None)

# T-543 (סוכן א, לילה כז): מסלול האבוקה מן המודל (<frame>_torch_path.json) → שברי התמונה + d מן העומק
zz = np.full((18, 32), 20.0, np.float32); zz[:, :16] = 5.0                   # חצי קרוב (5 אמות), חצי רחוק (20)
np.save(os.path.join(tmp, 'FT_depth.npy'), zz)
json.dump(dict(shot='FT', w=1280, h=720, torches=[dict(object='kohen_kita_E_1', points=[[0, 0.25, 0.5, 5.0, 1], [2.0, 0.75, 0.5, 20.0, 1]])]),
          open(os.path.join(tmp, 'FT_torch_path.json'), 'w'))
tp = L.torch_paths({'frame': 'FT', 'torch': True}, '/nonexistent', tmp, 1280, 720)
check('T-543: מסלול אחד, שתי נקודות, x נשמר בלי crop', len(tp) == 1 and len(tp[0]) == 2 and abs(tp[0][0][1] - 0.25) < 1e-6 and abs(tp[0][1][1] - 0.75) < 1e-6)
check('T-543: d מן z – הקרוב (5) גבוה מן הרחוק (20) (%.2f > %.2f)' % (tp[0][0][3], tp[0][1][3]), tp[0][0][3] > 0.9 and tp[0][1][3] < 0.1)
tpc = L.torch_paths({'frame': 'FT', 'torch': True, 'crop': [0.5, 0, 1, 1]}, '/nonexistent', tmp, 1280, 720)
check('T-543: crop – הנקודה 0.75 עוברת למרכז (%.3f)' % tpc[0][1][1], abs(tpc[0][1][1] - 0.5) < 0.01)
check('T-543: torch_path ידני', len(L.torch_paths({'image': 'x', 'torch_path': '0:0.1:0.5;1:0.2:0.5'}, tmp, tmp, 640, 360)[0]) == 2)
try:
    L.torch_paths({'frame': 'NOPE', 'torch': True}, tmp, tmp, 640, 360); check('T-543: בלי קובץ – שגיאה', False)
except SystemExit:
    check('T-543: "torch": true בלי קובץ מסלול – שגיאה (לא ניחוש)', True)

# T-545 (סוכן א + הבודק, לילה כז): "ולא נר בידו" – תרומת הדשן עם אבוקה או עם יותר ממקור אש אחד → FAIL
check('T-545: תרומת הדשן + אבוקה → FAIL', L.avoda_fail({'avoda': 'trumat_hadeshen'}, n_torches=1) is not None)
check('T-545: תרומת הדשן + 2 מקורות אש → FAIL', L.avoda_fail({'avoda': 'trumat_hadeshen'}, 0, 2) is not None)
check('T-545: תרומת הדשן + מקור אחד (המערכה) → עובר', L.avoda_fail({'avoda': 'trumat_hadeshen'}, 0, 1) is None)
check('T-545: שוט הכיתות עם אבוקות – אין מגבלה', L.avoda_fail({'avoda': 'kitot'}, 2, 3) is None and L.avoda_fail({}, 2, 2) is None)
rp = L.render_clip({'image': sp, 'depth': 'heuristic', 'fx': 'dust', 'avoda': 'trumat_hadeshen', 'torch_path': '0:0.2:0.5;1:0.4:0.5'},
                   1.0, os.path.join(tmp, 'av.mp4'), tmp, tmp, None, 320, 180, 10, log=lambda *a: None)
check('T-545: render_clip – קליפ תרומת הדשן עם אבוקה נכשל לפני הרינדור (%s)' % rp.get('avoda_fail'), rp['ok'] is False and rp.get('avoda_fail'))
rq = L.render_clip({'image': sp, 'depth': 'heuristic', 'fx': 'dust', 'torch_path': '0:0.35:0.55;1.0:0.45:0.55'},
                   1.0, os.path.join(tmp, 'tq.mp4'), tmp, tmp, None, 320, 180, 10, log=lambda *a: None)
check('T-543: render_clip עם אבוקה נעה – עובר, האור עוקב (err %.3f)' % float(rq.get('torch_track_err_max') or 0), rq['ok'] and rq['torches'] == 1)
print('%d/%d' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
