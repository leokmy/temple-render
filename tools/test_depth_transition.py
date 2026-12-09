# -*- coding: utf-8 -*-
"""בדיקות ל-tools/depth_transition.py (T-627): מעבר עומק בין שני שוטים. תמונות סינתטיות בלבד (אין תמונות GPT במאגר):
A – קיר רחוק כחלחל ועמוד קרוב בהיר משמאל, עם "אש" חמה במרכז; B – קרקע ירקרקה רחוקה ומזבח קרוב חום.
הרצה: python3 -I tools/test_depth_transition.py"""
import os, sys, tempfile, json
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import depth_transition as D
import still_to_motion as S

ok_n = bad_n = 0


def check(name, cond, extra=''):
    global ok_n, bad_n
    if cond: ok_n += 1
    else: bad_n += 1
    print(('PASS ' if cond else 'FAIL ') + name + (('  ' + extra) if extra else ''))


H, W = 180, 320
rng = np.random.default_rng(5)


def scene_a():
    img = np.empty((H, W, 3), np.float32); img[:] = (0.30, 0.22, 0.15)
    img += rng.normal(0, 0.02, img.shape).astype(np.float32)
    img[:, 20:90] = (0.75, 0.78, 0.80)                       # עמוד קרוב
    fire = np.zeros((H, W), np.uint8); cv2.circle(fire, (200, 90), 10, 1, -1)       # אש (BGR כתום) עם מרקם להבה
    tex = rng.uniform(0.75, 1.0, (H, W)).astype(np.float32)
    img[fire > 0] = (np.array([0.25, 0.65, 1.0], np.float32)[None] * tex[fire > 0][:, None])
    d = np.full((H, W), 0.1, np.float32); d[:, 20:90] = 0.95
    return np.clip(img, 0, 1), d


def scene_b():
    img = np.empty((H, W, 3), np.float32); img[:] = (0.15, 0.35, 0.20)
    img += rng.normal(0, 0.02, img.shape).astype(np.float32)
    img[100:, 120:260] = (0.20, 0.30, 0.45)                   # מזבח קרוב
    d = np.full((H, W), 0.15, np.float32); d[100:, 120:260] = 0.9
    return np.clip(img, 0, 1), d


ia, da = scene_a(); ib, db = scene_b()
sa = D.Side(ia, da); sb = D.Side(ib, db)
N = 15
P = dict(pa=(200.0, 90.0), pb=(190.0, 110.0), zoom_a=1.6, zoom_b=1.3, bloom=0.0, subframes=1)

# 1. עוגן אוטומטי מוצא את האש
ax, ay = D.auto_anchor(ia)
check('עוגן אוטומטי = מרכז האש', abs(ax - 200) < 3 and abs(ay - 90) < 3, '(%.1f, %.1f)' % (ax, ay))

# 2. המפה בזמן 0 היא זהות; בזמן 1 B במקומו
Z = D.Zoom(W, H)
mx, my = Z.maps(sa.disp, P['pa'], 0.0)
check('הגדלה 0 = זהות', float(np.abs(mx - Z.X).max()) < 1e-3 and float(np.abs(my - Z.Y).max()) < 1e-3)
zA, zB, offA, offB, anc = D.plan(1.0, P)
check('בסוף המעבר B בלי הגדלה ובלי הזזה', zB == 0 and abs(offB[0]) < 1e-6 and abs(offB[1]) < 1e-6)
zA, zB, offA, offB, anc = D.plan(0.0, P)
check('בתחילת המעבר עוגן B יושב על עוגן A', abs(P['pb'][0] + offB[0] - P['pa'][0]) < 1e-6 and abs(P['pb'][1] + offB[1] - P['pa'][1]) < 1e-6)

# 3. הקרוב גדל יותר מן הרחוק (פרלקסה) – העמוד הקרוב "בורח" מן העוגן מהר יותר
mx, my = Z.maps(sa.disp, P['pa'], 0.5)
near_src = float(np.abs(mx[90, 22] - 200)); far_src = float(np.abs(mx[90, 150] - 200))
rn, rf = (200 - 22) / near_src, (200 - 150) / far_src
check('פרלקסה: הקרוב מוגדל יותר', rn > rf + 0.2 and abs(rn - 1.48) < 0.05, '%.3f > %.3f' % (rn, rf))

# 4. סדר החילוף: הקרוב של A מתחלף ראשון
z0 = np.zeros((H, W), np.float32)
o, _ = D.order_map(da, db, z0, z0)
wb = D.weight_b(0.4, o)
check('הקרוב של A נעלם לפני הרחוק', float(wb[:, 25:85].mean()) > float(wb[:, 270:310].mean()) + 0.2,
      '%.2f / %.2f' % (wb[:, 25:85].mean(), wb[:, 270:310].mean()))
check('משקל B: 0 בהתחלה, 1 בסוף', float(D.weight_b(0.0, o).max()) == 0.0 and float(D.weight_b(1.0, o).min()) > 0.999)

# 5. אזור מוגן מתחלף כגוף אחד
prot = np.zeros((H, W), np.float32); prot[60:140, 40:70] = 1     # "כהן" על הגבול בין העמוד לקיר
da2 = da.copy(); da2[60:140, 40:55] = 0.1                       # עומק קרוע בתוך הדמות
o2, _ = D.order_map(da2, db, prot, z0)
wbs = [D.weight_b(e, o2)[60:140, 40:70].std() for e in np.linspace(0.05, 0.95, 10)]
check('אזור מוגן – חילוף אחיד', max(wbs) < 0.01, 'std %.4f' % max(wbs))
o3, _ = D.order_map(da2, db, z0, z0)
check('…ובלי הגנה היה נקרע', max(D.weight_b(e, o3)[60:140, 40:70].std() for e in np.linspace(0.05, 0.95, 10)) > 0.05)

# 6. המעבר המלא: מונוטוני, בלי קפיצה, בלי אדום חדש
fa = [ia] * N; fb = [ib] * N
rep = {}
seg = D.transition(fa, fb, sa, sb, P, rep)
wm = rep['wb_mean']
check('משקל B ממוצע עולה מונוטונית', all(b >= a - 1e-6 for a, b in zip(wm, wm[1:])), str(wm[:3]) + '…' + str(wm[-2:]))
st = D.steps([ia] + seg + [ib])
cut = float(np.abs(D.luma(ib) - D.luma(ia)).mean())
check('אין קפיצת חיתוך', max(st) < 0.5 * cut, 'max_step %.4f, cut %.4f' % (max(st), cut))
check('אין אדום רווי חדש (אין דם)', rep['red_max_seen'] <= D.RED_MAX and not rep['red_bad'], '%.5f' % rep['red_max_seen'])
check('פריים אחרון קרוב ל-B', float(np.abs(seg[-1] - ib).mean()) < 0.08, '%.4f' % float(np.abs(seg[-1] - ib).mean()))
check('פריים ראשון קרוב ל-A', float(np.abs(seg[0] - ia).mean()) < 0.08, '%.4f' % float(np.abs(seg[0] - ia).mean()))

# 7. בדיקת האדום תופסת כתם אדום שנוסף
bad = ia.copy(); bad[10:40, 200:260] = (0.0, 0.0, 0.9)
check('בדיקת "אין דם" תופסת אדום שנוסף', D.red_new(bad, ia, ib) > D.RED_MAX)

# 8. גשר האור: חם, ושיאו באמצע
col = D.fire_color(ia, (200, 90))
check('צבע הגשר חם (R > B)', col[2] > col[0], str(np.round(col, 2)))
b25 = D.bloom_layer(W, H, (200, 90), 0.25, col, 0.35).max(); b50 = D.bloom_layer(W, H, (200, 90), 0.5, col, 0.35).max()
check('שיא ההילה באמצע המעבר', b50 > b25 > 0)

# 9. מנורה: 7 נרות נספרים בתוך המעבר כשהיא גלויה
img7 = np.full((H, W, 3), 0.12, np.float32)
cv2.rectangle(img7, (95, 70), (225, 150), (0.10, 0.45, 0.60), -1)          # גוף "זהב" כהה
for k in range(7): cv2.circle(img7, (100 + k * 20, 66), 3, (0.85, 0.97, 1.0), -1)
s7 = D.Side(img7, np.full((H, W), 0.5, np.float32))
s7.menorah = np.zeros((H, W), np.float32); s7.menorah[60:152, 90:232] = 1; s7.flames = 7; s7.static = s7.menorah.copy()
rep7 = {}
D.transition([img7] * 6, [ib] * 6, s7, sb, dict(P, pa=(160.0, 110.0), zoom_a=0.3, zoom_b=0.3), rep7)
check('מנורה: 7 נרות בכל פריים שבו היא גלויה', rep7['flames_checked'] >= 1 and not rep7['flames_bad'],
      'נבדקו %d, חריגים %s' % (rep7['flames_checked'], rep7['flames_bad']))
check('מנורה מתחלפת כגוף אחד', rep7['uniform_max_seen'] < D.UNIFORM_MAX, '%.4f' % rep7['uniform_max_seen'])

# 10. הרצה מקצה לקצה (CLI) עם קליפים: אורך = NA + NB − N, דוח תקין
tmp = tempfile.mkdtemp()
def clip(path, img, n):
    vw = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*'mp4v'), 25, (W, H))
    for k in range(n): vw.write((np.clip(np.roll(img, k, axis=1), 0, 1) * 255).astype(np.uint8))
    vw.release()
pa_, pb_ = os.path.join(tmp, 'a.mp4'), os.path.join(tmp, 'b.mp4')
clip(pa_, ia, 30); clip(pb_, ib, 30)
np.save(os.path.join(tmp, 'z.npy'), np.full((H, W), 5.0, np.float32))
out = os.path.join(tmp, 'ab.mp4'); rp = os.path.join(tmp, 'r.json')
rc = D.main(['--a', pa_, '--b', pb_, '--out', out, '--dur', '0.4', '--w', str(W), '--h', str(H), '--depth', 'heuristic',
             '--report', rp, '--before', os.path.join(tmp, 'xf.mp4')])
r = json.load(open(rp, encoding='utf-8'))
cap = cv2.VideoCapture(r['out']); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); cap.release()
check('CLI: אורך = 30 + 30 − 10', n == 50 and r['total_frames'] == 50, 'n=%d' % n)
check('CLI: עבר את כל הבדיקות', rc == 0 and r['ok'], str(r.get('fails')))
check('CLI: גרסת xfade להשוואה נכתבה', os.path.exists(os.path.join(tmp, 'xf.mp4')))

print('\n%d/%d עברו' % (ok_n, ok_n + bad_n))
sys.exit(1 if bad_n else 0)
