#!/usr/bin/env python3
"""T-920 (הממציא, לילה מג): השתקפות אבוקה ברצפה רטובה אינה מקור אור – גם כשהאבוקה נגזרת ונעה (torch_follow).
הבאג (K15, לילה מב): render_shot גוזר את להבות האבוקות מן התמונה לפני fire_mask, ולכן במסכה נשארו רק ההשתקפויות
ברצפה, ו-firelight_sources בחר אותן (3 "מקורות" ב-y≈624–671). התיקון: עם torch_follow – המקורות נמצאים בתמונה שלפני
הגזירה, שם הלהבה מעל ההשתקפות ומבחן T-878 מוציא את ההשתקפות.
מקור: תמיד א,ג ("ושתי אבוקות של אור בידם"); תמיד א,ד ("מהלך לאור המערכה" – אור מן האש, לא מן הרצפה)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cv2
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))

W, H = 640, 360
rs = np.random.RandomState(5)
img = np.zeros((H, W, 3), np.float32); img[:200] = (0.12, 0.10, 0.09); img[200:] = (0.09, 0.08, 0.08)
img += cv2.GaussianBlur(rs.rand(H, W).astype(np.float32), (0, 0), 1.2)[..., None] * 0.04
disp = np.full((H, W), 0.25, np.float32); disp[200:] = np.linspace(0.3, 0.7, H - 200, dtype=np.float32)[:, None]
yy, xx = np.mgrid[:H, :W].astype(np.float32)


def add_flame(im, cx, cy, r=7.0, k=1.0, stretch=1.0, white=0.0):
    d2 = ((xx - cx) / (r * 0.7)) ** 2 + ((yy - cy) / (r * 1.2 * stretch)) ** 2
    core = (np.exp(-d2 * 1.6) * k)[..., None]
    hot = (np.exp(-d2 * 4.0) * white)[..., None]                    # ליבה לבנה-צהובה (V>0.96) – כמו באבוקות של K15
    halo = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * (r * 3.5) ** 2))[..., None]
    im[:] = im * (1 - core) + core * np.array([0.35, 0.75, 1.0], np.float32) + halo * np.array([0.02, 0.07, 0.14], np.float32) * k
    im[:] = im * (1 - hot) + hot * np.array([0.80, 0.98, 1.0], np.float32)


TX = [0.15, 0.80]
for tx in TX:
    x = tx * W
    img[int(0.30 * H) + 8:int(0.30 * H) + 60, int(x - 1.5):int(x + 2)] = (0.05, 0.06, 0.07)   # המוט
    add_flame(img, x, 0.30 * H, r=9.0, white=1.0)                                             # הלהבה
    for j, yr in enumerate((0.80, 0.86, 0.92)):                                                # השתקפות ארוכה ברצפה הרטובה
        add_flame(img, x - 2 + j, yr * H, r=10.0, k=0.95, stretch=1.6, white=0.6 if j == 1 else 0.0)
img = np.clip(img, 0, 1)

src0 = S.firelight_sources(S.fire_mask(img), img, disp, max_n=3)
check('בתמונה המלאה: %d מקורות, כולם בגובה הלהבות (y %s)' % (len(src0), [round(s['y']) for s in src0]),
      len(src0) == 2 and all(s['y'] < 0.45 * H for s in src0))

fm = S.fire_mask(img); ex = img.copy()
for tx in TX:
    ex, sp = S.extract_flame(ex, S.fire_mask(ex), tx * W, 0.30 * H); ex = ex.astype(np.float32)
src_bug = S.firelight_sources(S.fire_mask(ex), ex, disp, max_n=3)
check('שחזור הבאג: אחרי גזירת הלהבות נשארות רק ההשתקפויות (y %s)' % [round(s['y']) for s in src_bug],
      src_bug and all(s['y'] > 0.7 * H for s in src_bug))


def run(follow, fx=('firelight',)):
    r = {}
    tq = [dict(path=S.parse_torch_path('0:%.2f:0.30;2.0:%.2f:0.30' % (tx, tx + 0.05)), follow=follow) for tx in TX]
    list(S.render_shot(img, disp, None, 'dolly_in', list(fx), dur=1.0, fps=5, amp=0.0, layers_n=2, subframes=1, report=r, torches=tq))
    return r


r1 = run(True)
ys = [s['y'] for s in r1.get('firelight_sources', [])]
check('render_shot עם torch_follow: מקורות האור מן התמונה שלפני הגזירה (%s), %d מקורות, y %s' % (
      r1.get('firelight_from'), len(ys), [round(y) for y in ys]),
      r1.get('firelight_from') == 'color_pre_follow' and len(ys) == 2 and all(y < 0.45 * H for y in ys))
r2 = run(False)
ys2 = [s['y'] for s in r2.get('firelight_sources', [])]
check('בלי follow – כמו קודם (color), 2 מקורות בגובה הלהבות (y %s)' % [round(y) for y in ys2],
      r2.get('firelight_from') == 'color' and len(ys2) == 2 and all(y < 0.45 * H for y in ys2))

print('%d/%d' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
