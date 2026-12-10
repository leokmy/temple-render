# -*- coding: utf-8 -*-
"""T-848 (סוכן ה, לילה מ): סרגל "רומו מאה" לשוט הגג (K49) – 13 שכבות ההיכל לפי מידות ד,ו, מלמטה למעלה,
בכתב BA Vilna בריווח 0.2. מפיק שתי שכבות שקופות (1280×720): בסיס, והדגשה של המעקה (3) וכלה עורב (1) לסוף השוט,
ומטביע אותן על קטע בסרטון (ffmpeg overlay עם עמעום).
שימוש: python3 -I tools/meah_ruler.py --fonts work/fonts --in v21.mp4 --t0 71.1 --t1 73.9 --out v21_ruler.mp4
מקור: מידות ד,ו ("וְשָׁלֹשׁ אַמּוֹת מַעֲקֶה, וְאַמָּה כָּלֵה עוֹרֵב"); רמב"ם בית הבחירה ד,ג. דעת רבי יהודה (ארבע אמות מעקה בלי כלה עורב) – בערך."""
import argparse, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gpt_teaser_live import _track, _width

W, H = 1280, 720
LAYERS = [('האטם', 6), ('גובהו', 40), ('כיור', 1), ('בית דלפה', 2), ('תקרה', 1), ('מעזיבה', 1),
          ('גובה העליה', 40), ('כיור', 1), ('בית דלפה', 2), ('תקרה', 1), ('מעזיבה', 1), ('מעקה', 3), ('כלה עורב', 1)]
assert sum(v for _, v in LAYERS) == 100


def ruler(med, path, hi=False):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    yb, yt, xb = 560, 80, 70; ppc = (yb - yt) / 100.0
    f = ImageFont.truetype(med, 19); fh = ImageFont.truetype(med, 22)
    cream, gold, dim = (245, 236, 214, 235), (255, 205, 90, 255), (245, 236, 214, 120)
    pan = Image.new('RGBA', (W, H), (0, 0, 0, 0))   # רקע כהה רך – קריאוּת על שמיים ואבן בהירים
    ImageDraw.Draw(pan).rounded_rectangle((xb - 34, yt - 30, xb + 290, yb + 52), 18, fill=(8, 6, 4, 125))
    im = Image.alpha_composite(im, pan.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.rectangle((xb, yt, xb + 10, yb), fill=(245, 236, 214, 40))
    y = yb; n = len(LAYERS); step = (yb - yt - 20) / (n - 1)
    for k, (name, v) in enumerate(LAYERS):
        y0 = y - v * ppc; top = k >= n - 2
        col = gold if (hi and top) else (dim if hi else cream)
        if hi and top: d.rectangle((xb, y0, xb + 10, y), fill=(255, 205, 90, 200))
        d.line((xb - 4, y0, xb + 14, y0), fill=col, width=2)
        ly = yb - 10 - k * step; cy = (y + y0) / 2
        d.line((xb + 14, cy, xb + 34, ly), fill=col, width=1)
        ff = fh if (hi and top) else f; lab = f'{name} {v}'
        _track(d, lab, ff, xb + 40 + _width(d, lab, ff), ly - 12, col, ds)
        y = y0
    d.line((xb - 4, yb, xb + 14, yb), fill=cream, width=2)
    lab = 'רומו מאה – מידות ד,ו'; _track(d, lab, f, xb + 40 + _width(d, lab, f), yb + 14, cream, ds)
    Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)), im).save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fonts', default='work/fonts'); ap.add_argument('--in', dest='inp'); ap.add_argument('--out')
    ap.add_argument('--t0', type=float); ap.add_argument('--t1', type=float)
    A = ap.parse_args(); med = os.path.join(A.fonts, 'vilna-medium.ttf')
    base = os.path.splitext(A.out)[0]; p0, p1 = base + '_ruler.png', base + '_ruler_hi.png'
    ruler(med, p0); ruler(med, p1, hi=True)
    t0, t1 = A.t0, A.t1; th = t0 + 0.55 * (t1 - t0)
    fc = (f"[1:v]format=rgba,fade=in:st={t0:.2f}:d=0.6:alpha=1,fade=out:st={th:.2f}:d=0.4:alpha=1[r0];"
          f"[2:v]format=rgba,fade=in:st={th:.2f}:d=0.4:alpha=1,fade=out:st={t1 - 0.5:.2f}:d=0.5:alpha=1[r1];"
          f"[0:v][r0]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[a];[a][r1]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})',format=yuv420p[v]")
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', A.inp, '-loop', '1', '-i', p0, '-loop', '1', '-i', p1,
                    '-filter_complex', fc, '-map', '[v]', '-map', '0:a?', '-t', str(float(subprocess.run(
                        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', A.inp],
                        capture_output=True, text=True).stdout)), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-c:a', 'copy', A.out], check=True)
    print(A.out, p0, p1)


if __name__ == '__main__':
    main()
