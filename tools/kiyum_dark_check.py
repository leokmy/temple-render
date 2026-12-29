# kiyum_dark_check.py – בדיקה קבועה לממצא 136 (צד מוצל שחור מדי בעצי הקיום בשוט הצהריים).
# ענן (סבב 29.12.2026 12:35), לפי הערה 2 של בודק v310: "ממצא שחוזר פעמיים הופך לבדיקה קבועה".
# שימוש:  python3 tools/kiyum_dark_check.py FRAME.jpg [FRAME2.png ...] [--max 45] [--max-top 30]
# מודד בשוט k (מצלמת V3xxk_kiyum_tzohorayim, 1280x720 או כל גודל ביחס 16:9) את שיעור הפיקסלים שבהירותם האפורה < 20:
#   העץ הקדמי x110–770,y260–690; העליון x440–1215,y80–300 (בקואורדינטות 1280x720, כמו בבודק v310).
# יוצא ב-1 אם אחד הפריימים עובר את הסף. הסף 45% בעץ הקדמי ו-30% בעליון (v307 ‏41%/‏28%).
import sys
from PIL import Image
import numpy as np

FRONT = (110, 260, 770, 690); TOP = (440, 80, 1215, 300)

def dark(path):
    im = np.asarray(Image.open(path).convert('L').resize((1280, 720), Image.BILINEAR)).astype(float)
    r = lambda b: float((im[b[1]:b[3], b[0]:b[2]] < 20).mean() * 100)
    return r(FRONT), r(TOP)

def main(a):
    mx = float(a[a.index('--max') + 1]) if '--max' in a else 45.0
    mt = float(a[a.index('--max-top') + 1]) if '--max-top' in a else 30.0
    files = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] not in ('--max', '--max-top'))]
    if not files: print(__doc__ or 'שימוש: kiyum_dark_check.py FRAME ...'); return 2
    bad = 0
    for f in files:
        fr, tp = dark(f); ok = fr <= mx and tp <= mt; bad += not ok
        print('%s %s  קדמי %.1f%% (סף %.0f)  עליון %.1f%% (סף %.0f)' % ('OK  ' if ok else 'FAIL', f, fr, mx, tp, mt))
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
