# -*- coding: utf-8 -*-
"""רצף קולנועי פוטוריאליסטי מתמונות המפתח של GPT – T-458 (סוכן ה, לילה כא).
הרחבה של tools/gpt_teaser.py: במקום zoompan שטוח – תנועת מצלמה "2.5D" עם parallax לפי מפת עומק משוערת
(הקרוב – תחתית הפריים – זז ומתקרב מהר מהרחוק), הבהוב אש מקומי (רק על פיקסלים חמים ובהירים),
גצים עולים, אבק בקרני אור, עשן/ערפל נגלל, מעברי עמעום, כותרות BA Vilna בריווח 0.2 עם מקור,
LUT של הפרויקט, גרעין וויניטה; פסקול temp_track v2 שכל שוט לוקח ממנו את קטע הזמן של התחנה שלו
(audio_at), כך שצלילי האירוע (שער גדול, שיר) נופלים על התמונה הנכונה.
רשימת השוטים: shots/gpt_tamid_seq_v1.json (שמות קבצים בלבד; התמונות בדרייב, תיקייה 04 – לא במאגר).
שימוש:
  python3 tools/gpt_sequence.py --shots shots/gpt_tamid_seq_v1.json --imgs work/gpt --fonts work/fonts \
      --lut work/temple_film.cube --out work/gpt/seq.mp4 [--w 1280 --h 720 --mb 6.8 --sheet work/gpt/sheet.jpg]
"""
import argparse, json, math, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument('--shots', required=True); ap.add_argument('--imgs', required=True)
ap.add_argument('--fonts', required=True); ap.add_argument('--lut', required=True)
ap.add_argument('--out', required=True); ap.add_argument('--audio', default='assets/audio/temp_track_v2.m4a')
ap.add_argument('--w', type=int, default=1280); ap.add_argument('--h', type=int, default=720)
ap.add_argument('--fps', type=int, default=25); ap.add_argument('--xfade', type=float, default=1.0)
ap.add_argument('--mb', type=float, default=6.8, help='יעד גודל הקובץ הסופי במגה-בייט')
ap.add_argument('--sheet', default=None, help='גיליון מגע JPG (פריים מאמצע כל שוט)')
ap.add_argument('--target', type=float, default=0.20, help='ממוצע בהירות מינימלי לפני LUT (0–1)')
ap.add_argument('--black', type=float, default=0.03, help='הרמת שחורים')
ap.add_argument('--qa_dir', default=None, help='תיקייה לפריימים לדוגמה לבדיקת visual_qa')
A = ap.parse_args()
W, H, FPS, X = A.w, A.h, A.fps, A.xfade
SPEC = json.load(open(A.shots, encoding='utf-8'))
SHOTS = SPEC['shots']; END = SPEC.get('end_card', {'title': 'בית המקדש השני', 'sub': '', 'dur': 4.0})
MED = os.path.join(A.fonts, 'vilna-medium.ttf')
rng = np.random.default_rng(458)

# ---------- כותרות (BA Vilna, ריווח 0.2, מימין לשמאל, תו-תו) ----------
def draw_tracked(d, ds, txt, size, x_right, y, fill, shadow=True):
    f = ImageFont.truetype(MED, size); trk = 0.2 * size
    ws = [d.textlength(ch, font=f, direction='rtl', features=['-kern']) for ch in txt]
    x = x_right
    for ch, wd in zip(txt, ws):
        x -= wd
        if shadow: ds.text((x + 2, y + 2), ch, font=f, fill=(0, 0, 0, 190))
        d.text((x, y), ch, font=f, fill=fill); x -= trk
    return sum(ws) + trk * (len(txt) - 1)

def title_layer(txt, src):
    s = H / 1080.0
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    y = H - int(210 * s)
    for t, size, a in ((txt, int(58 * s), 255), (src, int(34 * s), 210)):
        draw_tracked(d, ds, t, size, W - int(110 * s), y, (245, 236, 214, a)); y += size * 1.55
    out = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)), im)
    return np.asarray(out, dtype=np.float32) / 255.0

def end_layer():
    s = H / 1080.0
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for i, (t, size) in enumerate(((END['title'], int(84 * s)), (END.get('sub', ''), int(32 * s)))):
        if not t: continue
        f = ImageFont.truetype(MED, size); trk = 0.2 * size
        tot = sum(d.textlength(ch, font=f, direction='rtl', features=['-kern']) for ch in t) + trk * (len(t) - 1)
        draw_tracked(d, d, t, size, (W + tot) / 2, H / 2 - int(90 * s) + i * int(140 * s), (236, 214, 160, 255), shadow=False)
    return np.asarray(im.convert('RGB'), dtype=np.float32) / 255.0

# ---------- שכבות אווירה ----------
def smoke_texture():
    """מרקם ערפל רציף (סכום רעש מטושטש בכמה קני מידה), פי 2 בגובה – לגלילה."""
    t = np.zeros((H * 2, W), np.float32)
    for k, amp in ((64, 1.0), (24, 0.5), (8, 0.25)):
        n = rng.random((H * 2 // k + 2, W // k + 2)).astype(np.float32)
        t += amp * cv2.resize(n, (W, H * 2), interpolation=cv2.INTER_CUBIC)
    t = cv2.GaussianBlur(t, (0, 0), 6)
    t = (t - t.min()) / (t.max() - t.min() + 1e-6)
    return np.clip((t - 0.45) * 2.2, 0, 1)
SMOKE = smoke_texture()

def particles(kind, n):
    p = {'x': rng.random(n) * W, 'y': rng.random(n) * H, 'ph': rng.random(n) * 6.28}
    if kind == 'ember':
        p.update(vy=-(30 + rng.random(n) * 70), vx=rng.normal(0, 8, n), r=0.8 + rng.random(n) * 1.6,
                 col=np.array([1.0, 0.55, 0.18]), a=0.55 + rng.random(n) * 0.45)
        p['y'] = H * (0.45 + rng.random(n) * 0.6)
    elif kind == 'dust':
        p.update(vy=-(2 + rng.random(n) * 6), vx=4 + rng.random(n) * 8, r=0.6 + rng.random(n) * 1.2,
                 col=np.array([1.0, 0.93, 0.8]), a=0.12 + rng.random(n) * 0.22)
    else:  # rain_spark – טיפות מים מנצנצות
        p.update(vy=60 + rng.random(n) * 90, vx=rng.normal(0, 3, n), r=0.6 + rng.random(n) * 0.8,
                 col=np.array([1.0, 0.95, 0.85]), a=0.25 + rng.random(n) * 0.35)
        p['x'] = W * (0.15 + rng.random(n) * 0.6)
    return p

def draw_particles(frame, p, tsec):
    layer = np.zeros((H, W), np.float32)
    xs = (p['x'] + p['vx'] * tsec + 6 * np.sin(p['ph'] + tsec * 1.3)) % W
    ys = (p['y'] + p['vy'] * tsec) % H
    a = p['a'] * (0.6 + 0.4 * np.sin(p['ph'] + tsec * 5.0))
    for x, y, r, aa in zip(xs, ys, p['r'], a):
        cv2.circle(layer, (int(x), int(y)), max(1, int(round(r))), float(aa), -1, cv2.LINE_AA)
    layer = cv2.GaussianBlur(layer, (0, 0), 1.2)
    frame += layer[..., None] * p['col'][None, None, :]

# ---------- הכנת שוט ----------
def ease(t): return 0.5 - 0.5 * math.cos(math.pi * min(max(t, 0), 1))

class Shot:
    def __init__(self, sp):
        self.sp = sp
        img = cv2.imread(os.path.join(A.imgs, sp['img'] + '.png'), cv2.IMREAD_COLOR)
        if img is None: sys.exit('חסרה תמונה: ' + sp['img'])
        self.src = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        sh, sw = self.src.shape[:2]; self.sx, self.sy = sw / W, sh / H
        # חשיפה: תמונת לילה חשוכה מדי מורמת בגמא עד ממוצע בהירות יעד (ה-LUT מכהה ~25%), והשחורים מורמים מעט
        # (פילמי) – כדי שכל פריים יעבור visual_qa (בהירות ≥35, בלי פינות שחורות). אפשר לעקוף ב-"target" בשוט.
        lum0 = float((self.src @ np.array([0.2126, 0.7152, 0.0722], np.float32)).mean())
        tgt = sp.get('target', A.target)
        if lum0 < tgt: self.src = self.src ** (math.log(tgt) / math.log(max(lum0, 1e-3)))
        self.src = A.black + (1 - A.black) * self.src
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.xx, self.yy = xx - W / 2, yy - H / 2
        # מפת עומק משוערת: תחתית הפריים קרובה, האופק רחוק; מעט תרומה מהניגודיות (עצמים בחזית בהירים/חדים)
        g = np.clip((yy / H - 0.35) / 0.65, 0, 1) ** 1.3
        lum = cv2.cvtColor(cv2.resize(self.src, (W, H)), cv2.COLOR_RGB2GRAY)
        edge = cv2.GaussianBlur(np.abs(cv2.Laplacian(lum, cv2.CV_32F, ksize=3)), (0, 0), 25)
        edge = edge / (edge.max() + 1e-6)
        self.depth = cv2.GaussianBlur(np.clip(0.8 * g + 0.35 * edge, 0, 1), (0, 0), 20) * sp.get('depth', 0.55)
        # מסכת אש: פיקסלים חמים ובהירים, מורחבת – להבהוב מקומי
        r, gg, b = [self.src[..., i] for i in range(3)]
        warm = np.clip((r - b - 0.25) * 3, 0, 1) * np.clip((r - 0.45) * 2.5, 0, 1)
        self.fire = cv2.resize(cv2.GaussianBlur(warm, (0, 0), 18), (W, H)) if 'fire' in sp.get('fx', []) else None
        self.parts = []
        fx = sp.get('fx', [])
        if 'fire' in fx: self.parts.append(particles('ember', 70))
        if 'dust' in fx: self.parts.append(particles('dust', 140))
        if 'rain_spark' in fx: self.parts.append(particles('rain', 50))
        self.smoke = 'smoke' in fx
        self.title = title_layer(sp['title'], sp['src'])
        self.ph = rng.random() * 10

    def frame(self, tl):
        """tl – זמן בשניות מתחילת השוט."""
        dur = self.sp['dur']; e = ease(tl / dur); mv = self.sp.get('move', 'dolly_in'); d = self.depth
        z, ox, oy, pz = 1.06, 0.0, 0.0, 0.0
        if mv == 'dolly_in': z, pz = 1.02 + 0.08 * e, 0.10 * e
        elif mv == 'dolly_out': z, pz = 1.10 - 0.08 * e, 0.10 * (1 - e)
        elif mv == 'truck_left': z, ox = 1.12, (0.5 - e) * 0.05 * W
        elif mv == 'truck_right': z, ox = 1.12, (e - 0.5) * 0.05 * W
        elif mv == 'crane_up': z, oy = 1.12, (e - 0.5) * 0.05 * H
        # "נשימה" עדינה של מצלמה ביד
        bx = 1.5 * math.sin(tl * 0.7 + self.ph); by = 1.2 * math.sin(tl * 0.53 + self.ph * 1.7)
        zz = z * (1 + pz * d)                       # parallax בדחיפה: הקרוב גדל יותר
        par = 0.35 + 1.3 * d                        # parallax בהסטה: הקרוב זז יותר
        mx = (self.xx / zz + W / 2 + ox * par + bx) * self.sx
        my = (self.yy / zz + H / 2 + oy * par + by) * self.sy
        f = cv2.remap(self.src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if self.fire is not None:
            fl = 0.10 * math.sin(tl * 9.1 + self.ph) + 0.07 * math.sin(tl * 23.3) + 0.05 * math.sin(tl * 3.7)
            f *= (1 + fl * self.fire)[..., None]
        if self.smoke:
            off = int((tl * 18) % H)
            sm = SMOKE[off:off + H] * (0.10 + 0.04 * math.sin(tl * 0.9))
            f = f * (1 - sm[..., None]) + sm[..., None] * np.array([0.78, 0.74, 0.70])
        for p in self.parts: draw_particles(f, p, tl)
        # כותרת: נכנסת ב-0.8–1.6 ש', יוצאת 1.6 ש' לפני הסוף
        ta = min(max((tl - 0.8) / 0.8, 0), 1) * min(max((dur - 0.8 - tl) / 0.8, 0), 1)
        if ta > 0:
            al = self.title[..., 3:4] * ta
            f = f * (1 - al) + self.title[..., :3] * al
        return np.clip(f, 0, 1)

# ---------- ציר זמן ----------
starts, t = [], 0.0
for sp in SHOTS: starts.append(t); t += sp['dur'] - X
end_start = t; total = end_start + END['dur']
nframes = int(round(total * FPS))
shots = [Shot(sp) for sp in SHOTS]
END_IMG = end_layer()
print(json.dumps({'shots': len(shots), 'seconds': round(total, 2)}, ensure_ascii=False), flush=True)

base = os.path.splitext(A.out)[0]
master = base + '_master.mp4'
vf = f"lut3d='{A.lut}',noise=alls=4:allf=t,vignette=PI/7,format=yuv420p"
enc = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                        '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', vf, '-c:v', 'libx264', '-preset', 'medium',
                        '-crf', '16', master], stdin=subprocess.PIPE)
for fi in range(nframes):
    T = fi / FPS; acc = None
    for i, sh in enumerate(shots):
        tl = T - starts[i]
        if 0 <= tl < SHOTS[i]['dur']:
            w = min(1.0, tl / X) if i > 0 else min(1.0, tl / 0.8)   # עמעום פנימה (השוט הראשון – מתוך שחור)
            fr = sh.frame(tl) * w
            acc = fr if acc is None else acc + fr
    tl = T - end_start
    if tl >= 0:
        w = min(1.0, tl / X); fr = END_IMG * w
        acc = fr if acc is None else acc + fr
    if T > total - 1.2: acc = acc * max(0.0, (total - T) / 1.2)
    out = (np.clip(acc, 0, 1) * 255).astype(np.uint8)
    enc.stdin.write(out.tobytes())
    if fi % 250 == 0: print(f'{fi}/{nframes}', flush=True)
enc.stdin.close(); enc.wait()

# ---------- פסקול: קטע לכל שוט לפי audio_at, מעברי acrossfade ----------
segs = []
for i, sp in enumerate(SHOTS):
    ln = sp['dur'] + (END['dur'] - X if i == len(SHOTS) - 1 else 0)
    segs.append((sp.get('audio_at', 0.0), ln))
fc = ''
for i, (a0, ln) in enumerate(segs):
    fc += f"[0:a]atrim={a0:.2f}:{a0 + ln:.2f},asetpts=PTS-STARTPTS[s{i}];"
last = '[s0]'
for i in range(1, len(segs)):
    fc += f"{last}[s{i}]acrossfade=d={X}:c1=tri:c2=tri[c{i}];"; last = f'[c{i}]'
fc += f"{last}afade=in:d=1.0,afade=out:st={total - 3:.2f}:d=3,loudnorm=I=-18:TP=-1.5[a]"
wav = base + '_audio.m4a'
subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', A.audio, '-filter_complex', fc, '-map', '[a]',
                '-t', f'{total:.2f}', '-c:a', 'aac', '-b:a', '96k', wav], check=True)

# ---------- קידוד סופי בשני מעברים, לפי יעד גודל ----------
kbps = int(A.mb * 8 * 1024 / total) - 100
plog = base + '_2pass'
common = ['-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{kbps}k', '-pix_fmt', 'yuv420p', '-passlogfile', plog]
subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', master, *common, '-pass', '1', '-an', '-f', 'mp4',
                os.devnull], check=True)
subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', master, '-i', wav, '-map', '0:v', '-map', '1:a',
                *common, '-pass', '2', '-c:a', 'copy', '-movflags', '+faststart', '-shortest', A.out], check=True)

# פריימים לדוגמה – מן הווידאו המוגמר (אחרי LUT, גרעין וויניטה), מאמצע כל שוט
mids = [(i, starts[i] + SHOTS[i]['dur'] / 2) for i in range(len(SHOTS))]
qa = A.qa_dir or (base + '_qa'); os.makedirs(qa, exist_ok=True); samples = {}
for i, tm in mids:
    pth = os.path.join(qa, f"{i + 1:02d}_{SHOTS[i]['img']}.png")
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-ss', f'{tm:.2f}', '-i', master, '-frames:v', '1', pth], check=True)
    samples[i] = Image.open(pth).convert('RGB')
if A.sheet:
    tw, th = 480, 270; cols = 4; rows = math.ceil(len(samples) / cols)
    sheet = Image.new('RGB', (cols * tw, rows * th), (12, 12, 12))
    for i in sorted(samples):
        sheet.paste(samples[i].resize((tw, th), Image.LANCZOS), ((i % cols) * tw, (i // cols) * th))
    sheet.save(A.sheet, quality=88)
print(json.dumps({'out': A.out, 'seconds': round(total, 2), 'kbps_video': kbps,
                  'bytes': os.path.getsize(A.out)}, ensure_ascii=False))
