#!/usr/bin/env python3
# test_dehalo_redcap.py – בדיקות ל-T-720 (העדשה אינה מוסיפה אדום רווי על פרוכת ארגמן), ל-T-721 (נר כבוי – בלי שארית הילה)
# ול-T-743 (נשימה ותנועת בד לכהנים – tools/cloth_breath.py).
# הממציא, לילה לד (10.12.2026). תמונות סינתטיות בלבד (בלי GPT). שימוש: python3 -I tools/test_dehalo_redcap.py
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lamps7 as L7
import film_lens as F
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))


def synth_halo(n=7, w=960, h=540, halo=0.35):
    """רקע עם שיפוע אנכי עדין ופסים אנכיים (קיר/פרוכת), גביעים מוזהבים, להבות – ולכל להבה הילה גאוסיאנית ידועה."""
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    bg = (0.10 + 0.05 * (yy / h))[..., None] * np.array([0.55, 0.75, 1.0], np.float32)
    bg = bg * (1 + 0.15 * np.sin(xx / 7.0))[..., None]                          # פסים אנכיים – מרקם
    img = bg.copy()
    xs = [int(w * (0.22 + 0.56 * i / (n - 1))) for i in range(n)]
    fy, fh = 200, 26
    gold = np.array([40, 150, 205], np.float32) / 255
    halo_f = np.zeros((h, w), np.float32)
    for x in xs:
        halo_f += np.exp(-((xx - x) ** 2 + (yy - (fy - 0.5 * fh)) ** 2) / (2 * (0.9 * fh) ** 2))
    img = img + halo * halo_f[..., None] * np.array([0.35, 0.65, 1.0], np.float32)
    for x in xs:
        cv2.rectangle(img, (x - 14, fy), (x + 14, fy + 16), gold.tolist(), -1)
        cv2.line(img, (x, fy + 16), (x, fy + 160), gold.tolist(), 4)
        cv2.ellipse(img, (x, fy - fh // 2), (5, fh // 2), 0, 0, 360, (0.80, 0.97, 1.0), -1)
        cv2.ellipse(img, (x, fy - fh // 2 + 3), (2, 6), 0, 0, 360, (1.0, 1.0, 1.0), -1)
    return np.clip(img, 0, 1), bg, xs


print('\n— T-721: שארית ההילה של נר כבוי —')
img, bg, xs = synth_halo()
box = (min(xs) - 40, 120, max(xs) + 40, 400)
lamps = L7.find_flames(img, box)
check('7 להבות אותרו בתמונה הסינתטית', len(lamps) == 7)
fl = L7.LampFlicker(len(lamps), 1)


def ring_vs_true(col, i):
    """בהירות הטבעת 1–1.5 גבהים סביב נר i (מעל הפתילה, בתחומו) ÷ אותה טבעת ברקע האמיתי (בלי הילה) – 1.0 = אין שארית."""
    (x0, y0, x1, y1), d, sel, _ = L7._halo_geom(col.shape, lamps, i)
    ring = sel & (d >= L7.HALO_RING[0]) & (d <= L7.HALO_RING[1])
    return float(col[y0:y1, x0:x1].max(axis=2)[ring].mean()) / float(bg[y0:y1, x0:x1].max(axis=2)[ring].mean())


src_r = [ring_vs_true(img, i) for i in range(7)]
check('במקור יש הילה ברורה סביב כל נר (טבעת/רקע > 1.3)', min(src_r) > 1.3)
off = [0] * 7
old, _ = L7.apply_lamps(img.copy(), lamps, fl, 0.0, lit=off, dehalo_on=False)
new, _ = L7.apply_lamps(img.copy(), lamps, fl, 0.0, lit=off)
old_r = [ring_vs_true(old, i) for i in range(7)]; new_r = [ring_vs_true(new, i) for i in range(7)]
print('   טבעת/רקע: מקור %s | בלי dehalo %s | עם %s' % (['%.2f' % r for r in src_r], ['%.2f' % r for r in old_r],
                                                         ['%.2f' % r for r in new_r]))
check('בלי dehalo (המצב הקודם) – נשארת הילה (> 1.2) – הבעיה משוחזרת', max(old_r) > 1.2)
check('עם dehalo – כל הנרות הכבויים: טבעת ≤ %.2f מן הרקע האמיתי' % L7.HALO_RATIO_MAX, max(new_r) <= L7.HALO_RATIO_MAX)
check('ולא מחשיך מעבר לרקע (≥ 0.85)', min(new_r) >= 0.85)
# המרקם (הפסים) נשמר בטבעת: מתאם בין הפרש אופקי בתוצאה לבין הרקע
(x0, y0, x1, y1), d, sel, _ = L7._halo_geom(img.shape, lamps, 3)
ring = sel & (d >= 1.0) & (d <= 2.0)
gx_new = np.diff(new[y0:y1, x0:x1].mean(axis=2), axis=1)[ring[:, 1:]]
gx_bg = np.diff(bg[y0:y1, x0:x1].mean(axis=2), axis=1)[ring[:, 1:]]
c = float(np.corrcoef(gx_new, gx_bg)[0, 1])
check('המרקם בטבעת נשמר (מתאם שיפוע אופקי לרקע %.2f ≥ 0.7)' % c, c >= 0.7)
# אזור הלהבה הממולא – לא בהיר מן הרקע שסביבו (אין "ביצה" בהירה) ולא חור כהה
for i in (0, 3, 6):
    L = lamps[i]
    yA, yB = int(L['tip']), int(L['base'] - 0.1 * L['h']); xA, xB = int(L['cx'] - 0.5 * L['w']), int(L['cx'] + 0.5 * L['w']) + 1
    inner = float(new[yA:yB, xA:xB].max(axis=2).mean()); truth = float(bg[yA:yB, xA:xB].max(axis=2).mean())
    check('נר %d: מקום הלהבה ממולא ברמת הרקע (%.3f מול %.3f, ±35%%)' % (i, inner, truth), abs(inner / truth - 1) <= 0.35)
# נר דולק – לא נוגעים בו (גם כששכנו כבה)
mix = [0, 0, 0, 1, 1, 0, 0]
m1, _ = L7.apply_lamps(img.copy(), lamps, fl, 0.0, lit=mix)
m0, _ = L7.apply_lamps(img.copy(), lamps, fl, 0.0, lit=mix, dehalo_on=False)
for i in (3, 4):
    L = lamps[i]; ya, yb = int(L['tip']), int(L['base']); xa, xb = int(L['cx'] - L['w']), int(L['cx'] + L['w']) + 1
    dpk = abs(float(m1[ya:yb, xa:xb].max()) - float(m0[ya:yb, xa:xb].max()))
    check('נר דולק %d: שיא הלהבה לא השתנה (Δ=%.3f ≤ 0.02)' % (i, dpk), dpk <= 0.02)
seen, darkb = L7.lit_count_screen(m1, lamps, [bool(v) for v in mix], thr_rel=0.6)
check('ספירה בפלט: 2 דולקים נראים, 0 כבויים זוהרים (%d, %d)' % (seen, darkb), seen == 2 and darkb == 0)
# הדלקה חלקית: dehalo חל ביחס (1-a) – באמצע ההדלקה ההילה חוזרת בהדרגה
half, _ = L7.apply_lamps(img.copy(), lamps, fl, 0.0, lit=[0.5] * 7)
hr = [ring_vs_true(half, i) for i in range(7)]
check('באמצע הדלקה (a=0.5) ההילה בין הכבוי לדולק (%.2f)' % float(np.mean(hr)),
      float(np.mean(new_r)) < float(np.mean(hr)) < float(np.mean(src_r)))

print('\n— T-720: העדשה ואדום רווי חדש —')
h, w = 360, 640
yy, xx = np.mgrid[:h, :w].astype(np.float32)
# פרוכת ארגמן כהה (גוון ~350°, רוויה ~0.68 – מתחת לסף) + פס כתום-אדום (גוון ~10°) + אור חזק במרכז (בלום)
cur = np.zeros((h, w, 3), np.float32)
cur[...] = np.array([0.12, 0.08, 0.26], np.float32) * (1 + 0.2 * np.sin(xx / 9))[..., None]
cur[200:260, :400] = np.array([0.10, 0.06, 0.30], np.float32)          # רצועת ארגמן כהה (גוון ~350°) – בגבול הסף
cur[:, 400:520] = np.array([0.03, 0.07, 0.32], np.float32)
cv2.circle(cur, (320, 120), 10, (1.0, 1.0, 1.0), -1)
disp = np.clip(1 - yy / h, 0, 1) * 0.6
before = (np.clip(cur, 0, 1) * 255).astype(np.uint8)
o0 = F.parse('haze,bloom,weave', None, disp); o0['red_cap'] = 0
o1 = F.parse('haze,bloom,weave', None, disp)
a0 = F.apply(cur.copy(), disp, 1.0, 3.0, o0)
a1 = F.apply(cur.copy(), disp, 1.0, 3.0, o1)
rg0 = S.red_growth(before, np.clip(a0 * 255, 0, 255).astype(np.uint8))
rg1 = S.red_growth(before, np.clip(a1 * 255, 0, 255).astype(np.uint8))
print('   אדום רווי חדש: בלי red_cap %.3f%% | עם %.3f%%' % (rg0 * 100, rg1 * 100))
check('בלי red_cap – העדשה מוסיפה אדום רווי (הבעיה משוחזרת, > 0.2%)', rg0 > 0.002)
check('עם red_cap – אדום רווי חדש ≤ 0.05%', rg1 <= 0.0005)
dm = float(np.abs(a1 - a0).mean())
check('השינוי בתמונה קטן (ממוצע %.4f ≤ 0.01) – רק הרוויה באדום' % dm, dm <= 0.01)
hsv0 = cv2.cvtColor(np.clip(a0 * 255, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(int)
hsv1 = cv2.cvtColor(np.clip(a1 * 255, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(int)
chg = np.any(hsv0 != hsv1, axis=2)
dv = np.abs(hsv0[..., 2] - hsv1[..., 2])[chg]
check('הבהירות (V) נשמרת בפיקסלים שתוקנו (Δ מרבי %d ≤ 2)' % (dv.max() if dv.size else 0), (dv.max() if dv.size else 0) <= 2)
# אדום רווי שכבר היה במקור – לא נוגעים בו
red_src = cur.copy(); red_src[50:90, 50:150] = np.array([0.02, 0.02, 0.8], np.float32)
b2 = F.apply(red_src.copy(), disp, 0.0, 3.0, dict(F.parse('bloom', None, disp)))
b2n = F.apply(red_src.copy(), disp, 0.0, 3.0, dict(F.parse('bloom', None, disp), red_cap=0))
check('אדום רווי שהיה במקור – לא שונה', float(np.abs(b2[55:85, 55:145] - b2n[55:85, 55:145]).max()) < 1e-4)

print('\n— T-743: נשימה ותנועת בד (cloth_breath) —')
import cloth_breath as CB
Hh, Ww = 540, 960
boxes = [(200, 80, 300, 480), (600, 100, 690, 470)]
fig, v, ph, fh = CB.source_maps((Hh, Ww), boxes)
px_all, hd_all, ft_all, s0, s1 = 0.0, 0.0, 0.0, [], []
for k in range(100):
    t = k / 25.0
    dx, dy, _ = CB.displacement(fig, v, ph, fh, t)
    px, hd, ft = CB.measure(dx, dy, fig, v, ph)
    px_all, hd_all, ft_all = max(px_all, px), max(hd_all, hd), max(ft_all, ft)
    s0.append(float(dy[200, 250])); s1.append(float(dy[200, 645]))
check('תזוזה מרבית %.2f פיקס\' – נראית (≥ 0.8) ולא גדולה (≤ %.1f)' % (px_all, CB.BREATH_PX_MAX), 0.8 <= px_all <= CB.BREATH_PX_MAX)
check('הראש זז כגוף קשיח (עיוות %.4f ≤ 0.02)' % hd_all, hd_all <= 0.02)
check('הרגליים אינן זזות (%.3f ≤ 0.05)' % ft_all, ft_all <= 0.05)
cc = float(np.corrcoef(s0, s1)[0, 1])
check('שתי הדמויות אינן נושמות יחד (מתאם %.2f ≤ 0.8)' % cc, abs(cc) <= 0.8)
dx, dy, _ = CB.displacement(fig, v, ph, fh, 1.3)
check('הרקע הרחוק מן הדמויות אינו זז', float(np.abs(dx[:, 400:550]).max() + np.abs(dy[:, 400:550]).max()) == 0.0)
tex = np.random.RandomState(3).rand(Hh, Ww, 3).astype(np.float32)
out = CB.apply(tex, dx, dy)
check('apply: מחוץ לדמויות – זהה למקור', float(np.abs(out[:, 400:550] - tex[:, 400:550]).max()) < 1e-6)

print('\n%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
