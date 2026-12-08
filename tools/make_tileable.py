# make_tileable.py – הופך לוח מרקם (למשל של GPT) לרציף בקצוות: היסט של חצי לוח ומיזוג רך עם המקור.
# באמצע הלוח נשאר המקור; ליד הקצוות נכנס הלוח המוסט (שמרכזו רציף) – כך הקצה השמאלי תואם לימני והעליון לתחתון.
# שימוש: python3 -I tools/make_tileable.py IN.jpg OUT.jpg [--margin 0.22] [--size 1024] [--crop 8]
import sys, numpy as np
from PIL import Image
a = sys.argv[1:]
src, dst = a[0], a[1]
margin = float(a[a.index('--margin') + 1]) if '--margin' in a else 0.22
size = int(a[a.index('--size') + 1]) if '--size' in a else 1024
crop = int(a[a.index('--crop') + 1]) if '--crop' in a else 8   # קצוות הלוח המקורי (פסי צבע של דחיסה) – נחתכים
im0 = Image.open(src).convert('RGB'); im0 = im0.crop((crop, crop, im0.width - crop, im0.height - crop))
im = np.asarray(im0.resize((size, size), Image.LANCZOS)).astype(np.float32)
h, w = im.shape[:2]
sh = np.roll(np.roll(im, h // 2, 0), w // 2, 1)
def ramp(n):
    t = np.minimum(np.arange(n), np.arange(n)[::-1]) / (margin * n)
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
m = np.minimum.outer(ramp(h), ramp(w))[..., None]
out = im * m + sh * (1 - m)
# שמירה על הניגוד: המיזוג מרכך מעט את הרעש – מחזירים את סטיית התקן המקורית
mu, sd0, sd1 = out.mean((0, 1)), im.std((0, 1)), out.std((0, 1)) + 1e-6
out = (out - mu) * (sd0 / sd1) + mu
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst, quality=94)
o = out
print('seam LR %.2f TB %.2f (neighbor %.2f)' % (abs(o[:, 0] - o[:, -1]).mean(), abs(o[0] - o[-1]).mean(), abs(o[:, 1:] - o[:, :-1]).mean()))
