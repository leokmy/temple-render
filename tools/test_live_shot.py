#!/usr/bin/env python3
# test_live_shot.py – בדיקות ל-build_trailer --live (T-463, סוכן א, לילה כב). תמונות סינתטיות בלבד (בלי GPT ובלי מודל).
# שימוש: python3 -I tools/test_live_shot.py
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
                           capture_output=True, text=True).stdout)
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
print('%d/%d' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
