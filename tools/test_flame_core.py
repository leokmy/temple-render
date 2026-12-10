#!/usr/bin/env python3
"""T-878 (הממציא, לילה מא): כתם אור על עמוד, שולי בגד מוארים והשתקפות ברצפה רטובה אינם "אש".
firelight_sources(flame_test=True): רכיב גדול בלי ליבה לבנה-לוהטת – כתם אור; רכיב שיש מעליו להבה עם ליבה – השתקפות,
גם כשהוא חזק ממנה. "ושתי אבוקות של אור בידם" (תמיד א,ג) – בשוטי האבוקות יש בדיוק שני מקורות.
מדידה על תמונות GPT (1280×720, max_n=3): K38 3→2 (העמוד ושולי הגלימה יצאו), K05 3→2 (ההשתקפות והזוהר באופק יצאו),
K15 3→2 (שתי השתקפויות יצאו), K02 3→3 (המערכה ושתי קערות האש – ללא שינוי)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print(('✓ ' if ok else '✗ ') + name)

H, W = 720, 1280
def flame(img, cx, cy, rx, ry, core=True):
    cv2.ellipse(img, (cx, cy), (rx, ry), 0, 0, 360, (0.10, 0.55, 1.0), -1)               # כתום-צהוב רווי
    if core: cv2.ellipse(img, (cx, cy + ry // 3), (max(2, rx // 2), max(3, ry // 2)), 0, 0, 360, (0.82, 0.97, 1.0), -1)  # ליבה לבנה

img = np.full((H, W, 3), 0.08, np.float32)
flame(img, 240, 170, 16, 36)                                   # אבוקה שמאלית
flame(img, 920, 185, 14, 40)                                   # אבוקה ימנית
img[372:467, 1083:1103] = (0.15, 0.55, 0.92)                   # כתם אור כתום על עמוד – בלי ליבה
img[345:605, 725:762] = (0.20, 0.60, 0.95)                     # שולי גלימה מוארים – גדול מן האבוקות, בלי ליבה
flame(img, 240, 560, 22, 70)                                   # השתקפות האבוקה ברצפה רטובה – גדולה וחזקה מן האבוקה
disp = np.full((H, W), 0.3, np.float32)
fm = S.fire_mask(img)

src = S.firelight_sources(fm, img, disp, max_n=3)
xs = sorted(round(s['x']) for s in src)
check('שתי האבוקות בלבד גם עם max_n=3 (x=%s)' % xs, len(src) == 2 and abs(xs[0] - 240) < 6 and abs(xs[1] - 920) < 6)
check('הראשונה עוצמה 1, השנייה 0<rel≤1', src[0]['rel'] == 1.0 and 0 < src[1]['rel'] <= 1.0)
old = S.firelight_sources(fm, img, disp, max_n=3, flame_test=False)
check('בלי flame_test – הבעיה הישנה: נבחר כתם בלי ליבה (x=%s)' % sorted(round(s['x']) for s in old),
      any(abs(s['x'] - 743) < 8 or abs(s['x'] - 1093) < 8 for s in old))
tm = np.zeros((H, W), np.uint8); cv2.ellipse(tm, (920, 185), (14, 40), 0, 0, 360, 1, -1)
cm = np.zeros((H, W), bool); cm[372:467, 1083:1103] = True
ct, cc = S.flame_core_frac(img, tm > 0), S.flame_core_frac(img, cm)
check('ליבה: אבוקה %.2f ≥ %.2f, העמוד %.2f' % (ct, S.FLAME_CORE_MIN, cc), ct >= S.FLAME_CORE_MIN and cc == 0.0)

# נר קטן (מנורה) – פטור מבדיקת הליבה: שבעה נרות קטנים כתומים בלי ליבה נשארים כולם (max_n=7)
m7 = np.full((H, W, 3), 0.08, np.float32)
for i in range(7): cv2.ellipse(m7, (400 + 70 * i, 300), (3, 6), 0, 0, 360, (0.10, 0.55, 1.0), -1)
s7 = S.firelight_sources(S.fire_mask(m7), m7, disp, max_n=7, min_px=6)
check('שבעת נרות המנורה (קטנים, בלי ליבה) – 7 מקורות (%d)' % len(s7), len(s7) == 7)

# אין בפריים אף להבה עם ליבה – ההתנהגות הקודמת (רינדור כהה/תמונה סינתטית)
nc = np.full((H, W, 3), 0.08, np.float32); flame(nc, 300, 300, 30, 40, core=False); flame(nc, 900, 300, 20, 30, core=False)
snc = S.firelight_sources(S.fire_mask(nc), nc, disp)
check('בלי ליבה בכל הפריים – אין סינון (%d מקורות)' % len(snc), len(snc) == 2)

print('%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
