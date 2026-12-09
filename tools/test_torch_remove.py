# -*- coding: utf-8 -*-
"""בדיקות ל-tools/torch_remove.py (T-605): הסרת אבוקה עם הזוהר וההשתקפות שלה. תמונות סינתטיות בלבד (אין תמונות GPT
במאגר): קיר אבן מואר בשתי "אבוקות" (זוהר חם מוסף), רצפה רטובה עם פס השתקפות מתחת לכל אחת. מסירים אחת ובודקים שהזוהר
והפס שלה ירדו, שהשנייה לא כובתה, ושבלי deglow (שיטת לילה כח) המילוי יוצא כהה מן הסביבה.
הרצה: python3 -I tools/test_torch_remove.py"""
import os, sys
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch_remove as T
import patch_fill as P

ok_n = bad_n = 0


def check(name, cond, extra=''):
    global ok_n, bad_n
    if cond: ok_n += 1
    else: bad_n += 1
    print(('PASS ' if cond else 'FAIL ') + name + (('  ' + extra) if extra else ''))


H, W = 240, 480
FLOOR = 160
A_XY, B_XY = (130.0, 80.0), (350.0, 80.0)       # A מוסרת, B נשארת


def scene(seed=3, with_a=True):
    rng = np.random.default_rng(seed)
    base = np.empty((H, W, 3), np.float32); base[:] = (0.05, 0.07, 0.09)          # אבן בלילה (BGR)
    for y in range(0, FLOOR, 20): base[y:y + 2] *= 0.6                             # תפרים
    base[FLOOR:] = (0.04, 0.05, 0.06)
    base += rng.normal(0, 0.006, base.shape).astype(np.float32)
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    warm = np.array([0.35, 0.75, 1.3], np.float32)                                  # אור חם: B<G<R
    L = np.zeros((H, W, 3), np.float32)
    for (cx, cy), on in ((A_XY, with_a), (B_XY, True)):
        if not on: continue
        r2 = (xx - cx) ** 2 + (yy - cy) ** 2
        L += np.exp(-r2 / (2 * 30.0 ** 2))[..., None] * warm * 1.6
        # השתקפות ברצפה – פס אנכי מתחת לאבוקה
        st = np.exp(-((xx - cx) ** 2) / (2 * 5.0 ** 2)) * (yy > FLOOR + 6) * np.exp(-(yy - FLOOR) / 120.0)
        st *= 0.35 + 0.65 * np.sin(yy * 0.8) ** 2 * (1 + 0.3 * rng.normal(0, 1, st.shape))       # אדוות במים – מרקם
        L += st[..., None] * np.array([0.1, 0.35, 1.3], np.float32) * 30.0           # רצפה רטובה: ההשתקפות בהירה כמעט כמו הלהבה
    img = base * (1 + L)
    for (cx, cy), on in ((A_XY, with_a), (B_XY, True)):
        if not on: continue
        # להבה: גבוהה מרוחבה, צהובה-כתומה, ומקל כהה
        cv2.ellipse(img, (int(cx), int(cy)), (5, 10), 0, 0, 360, (0.25, 0.75, 1.0), -1)
        img[int(cy) + 10:int(cy) + 40, int(cx) - 1:int(cx) + 2] = (0.03, 0.03, 0.04)
    return np.clip(img, 0, 1), np.clip(base * (1 + L * 0), 0, 1)


img, _ = scene()
clean, _ = scene(with_a=False)
tA = (A_XY[0] / W, A_XY[1] / H); tB = (B_XY[0] / W, B_XY[1] / H)
box = [((A_XY[0] - 9) / W, (A_XY[1] - 13) / H, (A_XY[0] + 9) / W, (A_XY[1] + 42) / H)]

# 1. ספירת האבוקות (T-536): לפני 2, אחרי 1
fl0, orph0 = T.count_flames(img)
check('לפני: 2 להבות, 0 השתקפויות יתומות', len(fl0) == 2 and not orph0, '%d/%d' % (len(fl0), len(orph0)))

out, hole, rep = T.remove_torches(img, [tA], box, keep_f=[tB], expect=1, R_frac=0.25, baseline=True)
check('אחרי: להבה אחת בדיוק (expect 1)', len(rep['flames']) == 1, str(rep['flames']))
check('אחרי: 0 השתקפויות יתומות (הפס שמתחת לאבוקה המוסרת ירד)', rep['orphan_reflections'] == 0)

# 2. הזוהר ירד: הבהירות בסביבת A קרובה לתמונה שבה A מעולם לא הייתה
yy, xx = np.mgrid[:H, :W].astype(np.float32)
rA = np.hypot(xx - A_XY[0], yy - A_XY[1])
ann = (rA > 18) & (rA < 45) & (yy < FLOOR) & ~hole
g = lambda im: cv2.cvtColor(im.astype(np.float32), cv2.COLOR_BGR2GRAY)
e_before = abs(g(img)[ann].mean() / g(clean)[ann].mean() - 1)
e_after = abs(g(out)[ann].mean() / g(clean)[ann].mean() - 1)
check('הזוהר סביב A: שגיאה מול "בלי A" ירדה פי 4 לפחות', e_after < e_before / 4, '%.3f → %.3f' % (e_before, e_after))
check('glow_resid אחרי ≈ 1 (±0.12)', abs(rep['glow_after'][0] - 1) <= T.GLOW_MAX, str(rep['glow_after']))
check('glow לפני > 1.12 (המדד מזהה זוהר)', rep['glow_before'][0] > 1 + T.GLOW_MAX, str(rep['glow_before']))

# 3. הגוון החם ירד יותר מן הכחול (רווח לכל ערוץ)
rr = out[ann][:, 2].mean() / img[ann][:, 2].mean(); bb = out[ann][:, 0].mean() / img[ann][:, 0].mean()
check('האדום ירד יותר מן הכחול (אור חם)', rr < bb, 'R×%.2f B×%.2f' % (rr, bb))

# 4. השתקפות A ברצפה ירדה, של B נשארה
colA = (np.abs(xx - A_XY[0]) < 4) & (yy > FLOOR + 10) & (yy < FLOOR + 60)
colB = (np.abs(xx - B_XY[0]) < 4) & (yy > FLOOR + 10) & (yy < FLOOR + 60)
check('פס ההשתקפות של A: לפחות 60% מן העודף ירד', (g(out)[colA].mean() - g(clean)[colA].mean()) < 0.4 * (g(img)[colA].mean() - g(clean)[colA].mean()),
      '%.3f/%.3f/%.3f' % (g(img)[colA].mean(), g(out)[colA].mean(), g(clean)[colA].mean()))
check('פס ההשתקפות של B נשאר (≥ 95%)', g(out)[colB].mean() >= 0.95 * g(img)[colB].mean())

# 5. האבוקה שנשארת לא כובתה: הלהבה עצמה זהה, והסביבה ירדה מעט לכל היותר
fB = (np.abs(xx - B_XY[0]) < 4) & (np.abs(yy - B_XY[1]) < 8)
check('להבת B לא השתנתה (≤ 1%)', abs(g(out)[fB].mean() / g(img)[fB].mean() - 1) < 0.01)
check('kept_drop ≤ 10%', all(k <= T.KEPT_MAX for k in rep['kept_drop']), str(rep['kept_drop']))

# 6. מילוי: עובר את השופט; בלי deglow – כהה יותר מן הסביבה (lum_diff גבוה יותר)
check('השופט: PASS', rep['ok'], '; '.join(rep['fails']))
check('בלי deglow lum_diff גבוה יותר', rep['without_deglow']['lum_diff'] > rep['metrics']['lum_diff'],
      '%.3f מול %.3f' % (rep['without_deglow']['lum_diff'], rep['metrics']['lum_diff']))

# 7. מחוץ לרדיוס ההשפעה ומחוץ לפסים – אף פיקסל לא השתנה
far = (rA > 0.25 * W + 2) & (np.hypot(xx - B_XY[0], yy - B_XY[1]) > 0.25 * W + 2) & (np.abs(xx - A_XY[0]) > 90)   # חלון dereflect: חצי רוחב הפס המורחב + שוליים
check('רחוק מכל אבוקה – ללא שינוי', float(np.abs(out - img)[far].max()) < 1e-6)

# 8. שופט: מכשיל כשמבקשים מספר אבוקות שגוי, וכשנשארת השתקפות יתומה (בלי dereflect)
_, _, rep2 = T.remove_torches(img, [tA], box, keep_f=[tB], expect=2, R_frac=0.25)
check('expect 2 → FAIL', not rep2['ok'] and any('flames' in f for f in rep2['fails']))
orig_deref = T.dereflect
T.dereflect = lambda im, m, pad=None: im.copy()
_, _, rep3 = T.remove_torches(img, [tA], box, keep_f=[tB], expect=1, R_frac=0.25)
T.dereflect = orig_deref
check('בלי dereflect → השתקפות יתומה → FAIL', rep3['orphan_reflections'] >= 1 and not rep3['ok'], str(rep3['orphan_reflections']))

# 9. regrain: מוסיף גרעין עד לרמת הטבעת, לא מעבר
rng = np.random.default_rng(0)
noisy = np.clip(0.3 + rng.normal(0, 0.03, (120, 120, 3)), 0, 1).astype(np.float32)
flat = noisy.copy(); hh = np.zeros((120, 120), bool); hh[40:80, 40:80] = True; flat[hh] = 0.3
rg = T.regrain(noisy, flat, hh)
hp = lambda im: im - cv2.GaussianBlur(im, (0, 0), 1.0)
s_ring = hp(noisy)[~hh].std(); s_in = hp(rg)[hh].std()
check('regrain: גרעין החור ≈ הטבעת (±25%)', abs(s_in / s_ring - 1) < 0.25, '%.4f/%.4f' % (s_in, s_ring))

# 10. parse
b, s = T.parse_boxes_shift('0.1,0.2,0.3,0.4@0,-0.1;0.5,0.5,0.6,0.6')
check('parse_boxes_shift', b == [(0.1, 0.2, 0.3, 0.4), (0.5, 0.5, 0.6, 0.6)] and s == [(0.0, -0.1), None])

print('\n%d/%d' % (ok_n, ok_n + bad_n))
sys.exit(1 if bad_n else 0)
