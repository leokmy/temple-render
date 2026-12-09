# -*- coding: utf-8 -*-
"""טיזר פוטוריאליסטי מתמונות המפתח של GPT (gpt-image-2.5 דרך פיגמה) – T-416.
כל תמונה מקבלת תנועת מצלמה רכה (דחיפה/הסטה עם האטה), הבהוב אש בשוטי האש, גרעין קולנועי,
LUT של הפרויקט, כותרת BA Vilna בריווח 0.2 עם מקור, ומעברי עמעום; פסקול זמני v2 שהשיר שלו
נופל על שוט הדוכן. התמונות עצמן אינן במאגר (בדרייב, תיקייה 12).
שימוש: python3 tools/gpt_teaser.py --imgs work/gpt --fonts work/fonts --lut work/temple_film.cube --out work/gpt/teaser.mp4
"""
import argparse, os, subprocess, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ap = argparse.ArgumentParser()
ap.add_argument('--imgs'); ap.add_argument('--fonts'); ap.add_argument('--lut'); ap.add_argument('--out')
ap.add_argument('--audio', default='assets/audio/temp_track_v2.m4a')
ap.add_argument('--live', action='store_true', help='T-460: כל שוט מן מנוע "תמונה חיה" (still_to_motion.py) במקום zoompan')
ap.add_argument('--shots', default='shots/gpt_teaser_v2_live.json', help='רשימת השוטים למצב --live')
ap.add_argument('--jobs', type=int, default=2)
A = ap.parse_args()
if A.live:
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from gpt_teaser_live import run_live
    run_live(A); raise SystemExit(0)
W, H, FPS, D, X = 1920, 1080, 25, 7.0, 1.0   # משך שוט ומעבר
MED = A.fonts + '/vilna-medium.ttf'
# (קובץ, כותרת, מקור, תנועה, אש?)
SHOTS = [
    ('K05_kitot', 'באור האבוקות – שתי כיתות בודקות את העזרה', 'תמיד א,ג', 'in', False),
    ('K02_mizbeach', 'אש המערכה – ועמוד העשן עולה', 'אבות ה,ה', 'up', True),
    ('K06_barkai', 'האיר פני כל המזרח', 'תמיד ג,ב', 'left', False),
    ('K01_har_hamishcha', 'בית המקדש השני', 'מידות ד,ו–ז', 'in', False),
    ('K07_nikanor', 'חמש עשרה מעלות, עגולות כחצי גורן', 'מידות ב,ה', 'up', False),
    ('K03_menora', 'הטבת הנרות', 'יומא לג,א', 'in', True),
    ('K04_duchan', 'ודברו הלויים בשיר', 'תמיד ז,ג', 'out', False),
]

def title(txt, src, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    y = H - 210
    for t, size, a in ((txt, 58, 255), (src, 34, 210)):
        f = ImageFont.truetype(MED, size); trk = 0.2 * size
        ws = [d.textlength(ch, font=f, direction='rtl', features=['-kern']) for ch in t]
        x = W - 110
        for ch, wd in zip(t, ws):
            x -= wd
            ds.text((x + 3, y + 3), ch, font=f, fill=(0, 0, 0, 190))
            d.text((x, y), ch, font=f, fill=(245, 236, 214, a))
            x -= trk
        y += size * 1.55
    Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)), im).save(path)

def end_card(path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for i, (t, s) in enumerate((('בית המקדש השני', 84), ('תמונות מפתח: GPT · מידות והכרעה: לפי המקורות', 34))):
        f = ImageFont.truetype(MED, s); trk = 0.2 * s
        ws = [d.textlength(ch, font=f, direction='rtl', features=['-kern']) for ch in t]
        tot = sum(ws) + trk * (len(t) - 1); x = (W + tot) / 2; y = H / 2 - 90 + i * 140
        for ch, wd in zip(t, ws):
            x -= wd; d.text((x, y), ch, font=f, fill=(236, 214, 160, 255)); x -= trk
    im.convert('RGB').save(path)

tmp = os.path.splitext(A.out)[0] + '_parts'; os.makedirs(tmp, exist_ok=True)
n = int(D * FPS); parts = []
for i, (k, t, s, mv, fire) in enumerate(SHOTS):
    tp = f'{tmp}/t{i}.png'; title(t, s, tp)
    e = f'(0.5-0.5*cos(PI*on/{n}))'            # האטה בתחילה ובסוף
    z = {'in': f'1.0+0.12*{e}', 'out': f'1.12-0.12*{e}', 'up': '1.08', 'left': '1.08'}[mv]
    xx = {'left': f'(iw-iw/zoom)*(0.85-0.7*{e})', 'up': '(iw-iw/zoom)/2'}.get(mv, '(iw-iw/zoom)/2')
    yy = {'up': f'(ih-ih/zoom)*(0.9-0.8*{e})'}.get(mv, '(ih-ih/zoom)/2')
    flick = ",eq=brightness='0.025*sin(2*PI*t*1.7)+0.015*sin(2*PI*t*4.3)'" if fire else ''
    out = f'{tmp}/s{i}.mp4'
    fc = (f"[0:v]scale=3840:-1,zoompan=z='{z}':x='{xx}':y='{yy}':d={n}:s={W}x{H}:fps={FPS}{flick},"
          f"lut3d='{A.lut}',noise=alls=7:allf=t,vignette=PI/5[b];"
          f"[1:v]format=rgba,fade=in:st=0.8:d=0.8:alpha=1,fade=out:st={D-1.6}:d=0.8:alpha=1[tt];"
          f"[b][tt]overlay=0:0,format=yuv420p[v]")
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-loop', '1', '-i', f'{A.imgs}/{k}.png',
                    '-loop', '1', '-t', str(D), '-i', tp, '-filter_complex', fc, '-map', '[v]', '-t', str(D),
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', out], check=True)
    parts.append(out)
ec = f'{tmp}/end.png'; end_card(ec)
subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-loop', '1', '-t', '4', '-i', ec, '-vf',
                f'fps={FPS},fade=in:st=0:d=1,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', f'{tmp}/end.mp4'], check=True)
parts.append(f'{tmp}/end.mp4')
# שרשור עם מעברי עמעום
ins = sum([['-i', p] for p in parts], []); fc = ''; last = '[0:v]'; off = 0.0
durs = [D] * len(SHOTS) + [4.0]
for j in range(1, len(parts)):
    off += durs[j - 1] - X
    fc += f"{last}[{j}:v]xfade=transition=fade:duration={X}:offset={off:.2f}[x{j}];"; last = f'[x{j}]'
total = off + durs[-1]
duchan_start = (len(SHOTS) - 1) * (D - X)
a0 = 174.5 - duchan_start - 0.5          # השיר נכנס עם שוט הדוכן
fc += f"[{len(parts)}:a]atrim={a0:.2f}:{a0+total:.2f},asetpts=PTS-STARTPTS,afade=in:d=1.5,afade=out:st={total-3}:d=3[a]"
subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', *ins, '-i', A.audio, '-filter_complex', fc.replace('[x', '[x'),
                '-map', last, '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-c:a', 'aac', '-b:a', '160k',
                '-movflags', '+faststart', A.out], check=True)
print(json.dumps({'out': A.out, 'seconds': round(total, 2), 'shots': len(SHOTS)}, ensure_ascii=False))
