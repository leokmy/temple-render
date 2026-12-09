# -*- coding: utf-8 -*-
"""still_to_motion.py (T-459, הממציא, לילה כא) – מנוע "תמונה חיה": הופך תמונת סטילס (תמונת GPT פוטוריאליסטית או פריים
רינדור) לשוט חי, במקום "זום על שקופית" (zoompan של gpt_teaser.py).

מה המנוע עושה:
1. עומק: לפריים רינדור – מפת עומק גאומטרית אמיתית מן המודל (tools/blender_depth.py → .npy); לתמונת GPT – מודל העומק
   MiDaS v2.1 small (ONNX, הורדה חד-פעמית מ-GitHub אל work/depthmodel, לא במאגר); אם אין מודל – אומדן היוריסטי
   (גובה בתמונה + פילוח שמיים). העומק מוגדל מונחה-תמונה (guided filter) כדי שהשפות ייצמדו לקצוות האמיתיים.
2. פרלקסה 2.5D אמיתית: התמונה מפורקת ל-N שכבות עומק; בכל שכבה האזור שהסתירו השכבות הקרובות "ממולא" (inpainting),
   וכל שכבה מוזזת לפי פרלקסה רציפה לפיקסל (1/Z): דחיפה, הסטה, עגורן וגלגול – הקרוב זז יותר מן הרחוק, ונגלה מה שמאחוריו.
3. חיים: הבהוב אש מקומי לפי מסכת בהירות-אש (רעש מרחבי מונפש, לא הבהוב גלובלי), זוהר חם נושם על הסביבה,
   קרני אור נפחיות (טשטוש רדיאלי ממקור האור), גצים עולים מן האש (חלקיקים עם מערבולת ופסי תנועה), אבק מרחף באור,
   עשן/אובך מונפש, רעד מצלמה ידנית עדין, טשטוש תנועה (ממוצע תת-פריימים), גרעין קולנועי, וינייטה, ו-LUT של הפרויקט.
הכלי לא מוסיף דמויות ולא משנה את תוכן התמונה (אין דם, אין פנים) – רק תנועה ואור. התמונות של GPT אינן במאגר.

שימוש:
  python3 -I tools/still_to_motion.py --img work/s2m/in/K02_mizbeach.png --depth midas --move crane_up \
      --fx fire,embers,rays,smoke,dust,shake --dur 6 --out work/s2m/K02_live.mp4 [--lut work/temple_film.cube]
  --depth: midas | heuristic | <קובץ .npy של blender_depth.py (מרחק Z)> | <תמונת עומק png, בהיר=קרוב>
  --move: dolly_in | dolly_out | truck_left | truck_right | crane_up | orbit_left   (--amp מכפיל את עוצמת התנועה)
  --rays_src x,y (שבר 0–1 ממרכז התמונה; ברירת מחדל: מרכז מסכת האש או הנקודה הבהירה ביותר)
  --before <נתיב>: מפיק גם את גרסת "לפני" (זום שטוח כמו ב-gpt_teaser) להשוואה.
"""
import argparse, os, sys, subprocess, math
import numpy as np
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIDAS = os.path.join(ROOT, 'work', 'depthmodel', 'model-small.onnx')
MIDAS_URL = 'https://github.com/isl-org/MiDaS/releases/download/v2_1/model-small.onnx'


# ---------------------------------------------------------------- עומק
def depth_midas(img, model=MIDAS):
    """img: BGR float 0..1 → disparity 0..1 (1 = קרוב). MiDaS מחזיר disparity יחסי."""
    import onnxruntime as ort
    if not os.path.exists(model):
        os.makedirs(os.path.dirname(model), exist_ok=True)
        subprocess.run(['curl', '-sSL', '-o', model, MIDAS_URL], check=True)
    s = ort.InferenceSession(model, providers=['CPUExecutionProvider'])
    x = cv2.resize(img[:, :, ::-1], (256, 256), interpolation=cv2.INTER_AREA)
    x = (x - np.array([0.485, 0.456, 0.406])) / np.array([0.229, 0.224, 0.225])
    o = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0]
    o = cv2.resize(o, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC)
    lo, hi = np.percentile(o, 1), np.percentile(o, 99.5)
    return np.clip((o - lo) / max(hi - lo, 1e-6), 0, 1).astype(np.float32)


def sky_mask(img):
    """שמיים: באזור העליון, כחול-כהה או אחיד (מעט קצוות), מחובר לשפה העליונה."""
    h, w = img.shape[:2]
    hsv = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    g = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
    edge = cv2.GaussianBlur(np.abs(cv2.Laplacian(g, cv2.CV_32F)), (0, 0), 6)
    cand = ((edge < 6) | ((hsv[..., 0] > 95) & (hsv[..., 0] < 135))).astype(np.uint8)
    cand[int(h * 0.75):] = 0
    n, lab = cv2.connectedComponents(cand)
    top = set(np.unique(lab[0])) - {0}
    m = np.isin(lab, list(top)).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), 3)


def depth_heuristic(img):
    """בלי מודל: הקרקע מתקרבת כלפי מטה, השמיים הכי רחוקים, ופרטים חדים (ניגודיות מקומית) מעט קרובים יותר."""
    h, w = img.shape[:2]
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None].repeat(w, 1)
    d = np.clip((y - 0.35) / 0.65, 0, 1) ** 1.2 * 0.85 + 0.1
    g = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    det = cv2.GaussianBlur(np.abs(cv2.Laplacian(g, cv2.CV_32F)), (0, 0), 15)
    d += 0.08 * det / (det.max() + 1e-6)
    d *= (1 - sky_mask(img))
    return np.clip(d, 0, 1).astype(np.float32)


def depth_from_file(path, shape):
    h, w = shape
    if path.endswith('.npy'):
        z = np.load(path).astype(np.float32)
        far = np.nanmax(z) if np.isfinite(z).any() else 1.0
        z = np.where(np.isfinite(z), z, far * 4)          # שמיים/החטאה = רחוק מאוד
        d = 1.0 / np.maximum(z, 1e-3)
        lo, hi = np.percentile(d, 0.5), np.percentile(d, 99.5)
        d = np.clip((d - lo) / max(hi - lo, 1e-9), 0, 1)
    else:
        d = cv2.imread(path, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    return cv2.resize(d.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)


def refine_depth(img, d):
    """הגדלה מונחית-תמונה: השפות של העומק נצמדות לקצוות בתמונה."""
    g = cv2.cvtColor(img.astype(np.float32), cv2.COLOR_BGR2GRAY)
    try:
        return np.clip(cv2.ximgproc.guidedFilter(g, d.astype(np.float32), 12, 1e-3), 0, 1)
    except Exception:
        return cv2.bilateralFilter(d.astype(np.float32), 9, 0.1, 9)


# ---------------------------------------------------------------- מסכות
def fire_mask(img):
    """אש/להבות/אבוקות: בהיר, חם (כתום-צהוב) ורווי – או קרוב ללבן-חם בליבה."""
    hsv = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    hue, s, v = hsv[..., 0], hsv[..., 1] / 255, hsv[..., 2] / 255
    warm = (hue <= 28) | (hue >= 172)
    m = (warm & (v > 0.72) & (s > 0.30)) | ((v > 0.93) & (hue <= 30) & (s > 0.12))
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), 1.5)


# ---------------------------------------------------------------- שכבות + inpainting
def build_layers(img, disp, n=4, extra=None):
    """מחזיר רשימת (color[h,w,C], alpha[h,w], disp_layer[h,w]) מן הרחוק אל הקרוב.
    בכל שכבה, מה שמאחורי השכבות הקרובות ממולא ב-inpaint (ברזולוציה מוקטנת), כך שתזוזה חושפת רקע ולא חור."""
    h, w = disp.shape
    chans = img if extra is None else np.dstack([img, extra])
    th = [np.percentile(disp, 100.0 * k / n) for k in range(n)] + [1.01]
    th[0] = -1.0
    if any(b <= a + 1e-3 for a, b in zip(th[1:-1], th[2:-1])) or th[1] <= disp.min() + 1e-3:
        lo, hi = float(disp.min()), float(disp.max())     # עומק מדורג (ערכים חוזרים) – ספים בריווח שווה
        th = [-1.0] + [lo + (hi - lo) * k / n for k in range(1, n)] + [1.01]
    layers = []
    sc = 0.25
    small = cv2.resize(chans, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
    if small.ndim == 2: small = small[..., None]
    for k in range(n):
        nearer = (disp >= th[k + 1]).astype(np.uint8)
        col = chans.copy()
        if nearer.any() and k < n - 1:
            m_s = cv2.resize(cv2.dilate(nearer, np.ones((7, 7), np.uint8)), small.shape[1::-1], interpolation=cv2.INTER_NEAREST)
            fill = np.zeros_like(small)
            for c in range(0, small.shape[2], 3):
                part = small[..., c:c + 3]
                p8 = np.clip(part * 255, 0, 255).astype(np.uint8)
                if p8.shape[2] < 3: p8 = np.dstack([p8] + [p8[..., :1]] * (3 - p8.shape[2]))
                r = cv2.inpaint(p8, m_s, 6, cv2.INPAINT_TELEA).astype(np.float32) / 255
                fill[..., c:c + 3] = r[..., :part.shape[2]]
            fill = cv2.resize(fill, (w, h), interpolation=cv2.INTER_CUBIC)
            if fill.ndim == 2: fill = fill[..., None]
            soft = cv2.GaussianBlur(nearer.astype(np.float32), (0, 0), 2)[..., None]
            col = col * (1 - soft) + fill.reshape(col.shape) * soft
        if k == 0:
            a = np.ones((h, w), np.float32)
        else:
            a = cv2.GaussianBlur((disp >= th[k]).astype(np.float32), (0, 0), 1.2)
        dl = np.minimum(disp, th[k + 1] if k < n - 1 else 1.0).astype(np.float32)
        layers.append((col.astype(np.float32), a, dl))
    return layers


# ---------------------------------------------------------------- מצלמה
def ease(t): return 0.5 - 0.5 * math.cos(math.pi * min(max(t, 0), 1))


def cam_at(move, t, amp=1.0, shake=0.0, seed=0, w=1280):
    """t 0..1 → (tx, ty, tz, roll). tx/ty בפיקסלים לפרלקסה מלאה (disp=1), tz = הגדלה יחסית לקרוב."""
    e = ease(t); a = amp * w / 1280.0
    tx = ty = tz = roll = 0.0
    if move == 'dolly_in': tz = 0.10 * e * amp; ty = -6 * e * a
    elif move == 'dolly_out': tz = 0.10 * (1 - e) * amp
    elif move == 'truck_left': tx = (40 - 80 * e) * a; tz = 0.03 * amp
    elif move == 'truck_right': tx = (-40 + 80 * e) * a; tz = 0.03 * amp
    elif move == 'crane_up': ty = (-30 + 60 * e) * a; tz = 0.05 * e * amp
    elif move == 'orbit_left': tx = (35 - 70 * e) * a; tz = 0.06 * e * amp; roll = (0.4 - 0.8 * e) * amp
    if shake:
        r = np.random.RandomState(seed + 99); ph = r.rand(9) * 6.283; T = t * 6.0
        tx += shake * a * (2.2 * math.sin(T * 1.3 + ph[0]) + 1.1 * math.sin(T * 3.1 + ph[1]) + 0.4 * math.sin(T * 7.7 + ph[2]))
        ty += shake * a * (1.8 * math.sin(T * 1.1 + ph[3]) + 0.9 * math.sin(T * 2.7 + ph[4]) + 0.3 * math.sin(T * 8.3 + ph[5]))
        roll += shake * (0.12 * math.sin(T * 0.9 + ph[6]) + 0.05 * math.sin(T * 2.3 + ph[7]))
    return tx, ty, tz, roll


class Warper:
    def __init__(self, w, h, base_zoom=1.08):
        self.w, self.h, self.z0 = w, h, base_zoom
        self.X, self.Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        self.cx, self.cy = (w - 1) / 2, (h - 1) / 2

    def maps(self, dl, cam):
        """מפה אחורית: לכל פיקסל יעד – מאיפה לדגום במקור. הקרוב (dl גבוה) זז ומתקרב יותר."""
        tx, ty, tz, roll = cam
        s = self.z0 * (1 + tz * dl)
        dx, dy = self.X - self.cx - tx * dl, self.Y - self.cy - ty * dl
        if roll:
            c, si = math.cos(math.radians(-roll)), math.sin(math.radians(-roll))
            dx, dy = c * dx - si * dy, si * dx + c * dy
        return (self.cx + dx / s).astype(np.float32), (self.cy + dy / s).astype(np.float32)

    def composite(self, layers, cam):
        out = None
        for col, a, dl in layers:
            mx, my = self.maps(dl, cam)
            c = cv2.remap(col, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            if c.ndim == 2: c = c[..., None]
            if out is None: out = c; continue
            al = cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)[..., None]
            out = out * (1 - al) + c * al
        return out

    def point(self, x, y, d, cam):
        """הזזה קדימה של נקודה (לחלקיקים): היפוך של maps."""
        tx, ty, tz, roll = cam
        s = self.z0 * (1 + tz * d)
        dx, dy = (x - self.cx) * s, (y - self.cy) * s
        if roll:
            c, si = math.cos(math.radians(roll)), math.sin(math.radians(roll))
            dx, dy = c * dx - si * dy, si * dx + c * dy
        return self.cx + dx + tx * d, self.cy + dy + ty * d


# ---------------------------------------------------------------- אפקטים
def noise_field(h, w, t, seed, scale=48, oct=3):
    """רעש חלק מונפש (ערבוב של שני שדות אקראיים מוגדלים) – 0..1."""
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(oct):
        gs = max(2, scale >> o); gh, gw = h // gs + 3, w // gs + 3
        k0 = int(math.floor(t)); f = t - k0
        a = np.random.RandomState(seed * 131 + o * 17 + k0).rand(gh, gw).astype(np.float32)
        b = np.random.RandomState(seed * 131 + o * 17 + k0 + 1).rand(gh, gw).astype(np.float32)
        g = a * (1 - ease(f)) + b * ease(f)
        acc += amp * cv2.resize(g, (gw * gs, gh * gs), interpolation=cv2.INTER_CUBIC)[:h, :w]
        tot += amp; amp *= 0.5
    return acc / tot


def radial_rays(src, cx, cy, strength=0.6, steps=6):
    """קרני אור: טשטוש רדיאלי (הגדלות חוזרות סביב מקור האור) של מסכת האור, ברזולוציה מוקטנת."""
    h, w = src.shape[:2]; sc = 0.25
    s = cv2.resize(src, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
    acc = s.copy(); cur = s
    for i in range(steps):
        z = 1.0 + 0.06 * (2 ** i) / 2
        M = np.float32([[z, 0, (1 - z) * cx * sc], [0, z, (1 - z) * cy * sc]])
        cur = cur + cv2.warpAffine(cur, M, (s.shape[1], s.shape[0]), borderMode=cv2.BORDER_CONSTANT) * 0.9
        acc = acc + cur / (2 ** (i + 1))
    acc = cv2.resize(acc, (w, h), interpolation=cv2.INTER_LINEAR)
    return acc * strength / (acc.max() + 1e-6)


class Particles:
    """גצים (עולים מן האש, חמים, מהבהבים) ואבק (מרחף לאט באור)."""
    def __init__(self, kind, n, w, h, disp, fmask, seed):
        self.kind, self.w, self.h = kind, w, h
        r = self.r = np.random.RandomState(seed + (7 if kind == 'embers' else 13))
        if kind == 'embers':
            ys, xs = np.nonzero(fmask > 0.5)
            if len(xs) == 0: self.n = 0; return
            i = r.randint(0, len(xs), n)
            self.x0, self.y0 = xs[i].astype(np.float32), ys[i].astype(np.float32)
            self.t0 = r.rand(n) * 1.0; self.life = 0.35 + r.rand(n) * 0.5
            self.vy = -(60 + r.rand(n) * 170) * h / 720; self.vx = (r.rand(n) - 0.5) * 50 * w / 1280
            self.size = 0.8 + r.rand(n) * 1.6
        else:
            self.x0, self.y0 = r.rand(n) * w, r.rand(n) * h
            self.t0 = np.zeros(n); self.life = np.full(n, 1e9)
            self.vy = (r.rand(n) - 0.6) * 14 * h / 720; self.vx = (r.rand(n) - 0.5) * 18 * w / 1280
            self.size = 0.7 + r.rand(n) * 1.5
        self.n = n
        self.d = disp[np.clip(self.y0.astype(int), 0, h - 1), np.clip(self.x0.astype(int), 0, w - 1)]
        if kind == 'dust': self.d = np.clip(self.d + 0.15 + 0.2 * r.rand(n), 0, 1.4)
        self.ph = r.rand(n) * 6.283

    def pos(self, ts):
        """ts – זמן בשניות. גצים: מחזוריים (נולדים מחדש), עם מערבולת."""
        if self.kind == 'embers':
            age = (ts + self.t0 * 3) % (self.life * 3)          # כל גץ חי ~1–2.5 ש' ונולד מחדש
            x = self.x0 + self.vx * age + 9 * np.sin(age * 5 + self.ph)
            y = self.y0 + self.vy * age - 12 * age * age
            fade = np.clip(1 - age / (self.life * 3), 0, 1) * np.clip(age * 8, 0, 1)
        else:
            x = (self.x0 + self.vx * ts + 6 * np.sin(ts * 0.7 + self.ph)) % self.w
            y = (self.y0 + self.vy * ts + 4 * np.sin(ts * 0.5 + self.ph * 2)) % self.h
            fade = 0.55 + 0.45 * np.sin(ts * 1.7 + self.ph)
        return x, y, fade

    def draw(self, layer, warper, ts, dt, cam0, cam1, light=None):
        if not self.n: return
        xa, ya, _ = self.pos(ts - dt); xb, yb, fade = self.pos(ts)
        for i in range(self.n):
            if fade[i] <= 0.02: continue
            p0 = warper.point(xa[i], ya[i], self.d[i], cam0); p1 = warper.point(xb[i], yb[i], self.d[i], cam1)
            if not (-10 < p1[0] < self.w + 10 and -10 < p1[1] < self.h + 10): continue
            if abs(p1[0] - p0[0]) + abs(p1[1] - p0[1]) > 0.05 * self.w: continue   # גלישה מקצה לקצה / לידה מחדש – לא פס
            if self.kind == 'embers':
                fl = fade[i] * (0.6 + 0.4 * math.sin(ts * 23 + self.ph[i] * 9))
                col = (0.25 * fl, 0.62 * fl, 1.0 * fl)
            else:
                lv = 1.0 if light is None else float(np.clip((light[int(min(max(p1[1], 0), self.h - 1)), int(min(max(p1[0], 0), self.w - 1))] - 0.3) * 2.5, 0, 1))   # אבק נראה רק באור
                v = 0.10 * fade[i] * lv; col = (v * 0.8, v * 0.92, v)
            th = max(1, int(round(self.size[i] * (0.6 + self.d[i]))))
            cv2.line(layer, (int(p0[0] * 4), int(p0[1] * 4)), (int(p1[0] * 4), int(p1[1] * 4)), col, th, cv2.LINE_AA, shift=2)


# ---------------------------------------------------------------- שוט
def load_img(path, w, h):
    im = cv2.imread(path, cv2.IMREAD_COLOR).astype(np.float32) / 255
    # חיתוך ליחס 16:9 ואז שינוי גודל
    ih, iw = im.shape[:2]; r = w / h
    if iw / ih > r: c = int(ih * r); im = im[:, (iw - c) // 2:(iw - c) // 2 + c]
    else: c = int(iw / r); im = im[(ih - c) // 2:(ih - c) // 2 + c]
    return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)


def get_depth(spec, img):
    if spec == 'midas':
        try: return depth_midas(img)
        except Exception as ex:
            print('MiDaS לא זמין (%s) – אומדן היוריסטי' % ex, file=sys.stderr); return depth_heuristic(img)
    if spec == 'heuristic': return depth_heuristic(img)
    return depth_from_file(spec, img.shape[:2])


def render_shot(img, disp, out_frames, move='dolly_in', fx=(), dur=6.0, fps=25, amp=1.0, seed=1, layers_n=4,
                subframes=2, rays_src=None, emit=None):
    """מחזיר גנרטור של פריימים (uint8 BGR). fx: fire, embers, rays, smoke, dust, shake, grain."""
    h, w = img.shape[:2]
    fm = fire_mask(img) if ({'fire', 'embers', 'rays'} & set(fx)) else np.zeros((h, w), np.float32)
    layers = build_layers(img, disp, layers_n, extra=fm)
    W = Warper(w, h)
    em = Particles('embers', 140, w, h, disp, fm, seed) if 'embers' in fx else None
    du = Particles('dust', 260, w, h, disp, fm, seed) if 'dust' in fx else None
    if rays_src is None:
        if fm.sum() > 20:
            ys, xs = np.nonzero(fm > 0.5); rays_src = (float(np.median(xs)), float(np.median(ys)))
        else:
            g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (0, 0), 15)
            _, _, _, mxl = cv2.minMaxLoc(g); rays_src = (float(mxl[0]), float(mxl[1]))
    else:
        rays_src = (rays_src[0] * w, rays_src[1] * h)
    shake = 1.0 if 'shake' in fx else 0.0
    N = int(round(dur * fps)); rng = np.random.RandomState(seed)
    Yn = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    smoke_reg = None
    if 'smoke' in fx:
        col = cv2.GaussianBlur(fm, (0, 0), 25)
        # אזור העשן: מעל האש – הצטברות כלפי מעלה של מסכת האש
        up = np.flipud(np.maximum.accumulate(np.flipud(cv2.GaussianBlur(fm, (0, 0), 30) * 4), axis=0))
        smoke_reg = np.clip(0.55 * np.clip(up, 0, 1) + 0.25 * (1 - Yn) * (1 - Yn), 0, 1)
    vy, vx = np.ogrid[:h, :w]
    vig = (1 - 0.24 * (((vx - w / 2) / (w / 2)) ** 2 + ((vy - h / 2) / (h / 2)) ** 2)).astype(np.float32)[..., None]
    src_mean = float(img.mean()); gain = None
    for f in range(N):
        ts = f / fps; acc = None
        subs = [(f + (s + 0.5) / subframes - 0.5) / max(N - 1, 1) for s in range(subframes)]
        cams = [cam_at(move, min(max(t, 0), 1), amp, shake, seed, w) for t in subs]
        for cam in cams:
            c = W.composite(layers, cam); acc = c if acc is None else acc + c
        acc /= len(cams); cam = cams[-1]
        col, m = acc[..., :3], acc[..., 3]
        light = None
        if 'fire' in fx:
            nf = noise_field(h, w, ts * 2.2, seed, scale=40)
            fl = 1 + 0.45 * (nf - 0.5) * 2 * m + 0.10 * math.sin(ts * 9.1) * m
            col = col * fl[..., None]
            glow = cv2.GaussianBlur(m, (0, 0), 35) * (0.85 + 0.25 * math.sin(ts * 5.3) + 0.15 * (nf.mean() - 0.5))
            col = col + glow[..., None] * np.array([0.05, 0.16, 0.34], np.float32)
        if 'rays' in fx:
            px, py = W.point(rays_src[0], rays_src[1], 0.3, cam)
            br = np.clip(col.max(axis=2) - 0.7, 0, 1) * 3 + m
            rr = radial_rays(br.astype(np.float32), px, py, strength=0.22 * (0.85 + 0.15 * math.sin(ts * 2.1)))
            col = col + rr[..., None] * np.array([0.55, 0.78, 1.0], np.float32)
        if smoke_reg is not None:
            sn = noise_field(h, w, ts * 0.6, seed + 5, scale=90)
            sh = int(ts * 22) % h          # העשן עולה
            sn = np.roll(sn, -sh, axis=0)
            a = np.clip((sn - 0.42) * 2.2, 0, 1) * smoke_reg * 0.28
            col = col * (1 - a[..., None]) + a[..., None] * np.array([0.42, 0.44, 0.47], np.float32) * (0.5 + col.mean(axis=2, keepdims=True))
        part = np.zeros((h, w, 3), np.float32)
        if du is not None:
            light = cv2.GaussianBlur(col.max(axis=2), (0, 0), 20)
            du.draw(part, W, ts, 1 / fps, cam_at(move, max(f - 1, 0) / max(N - 1, 1), amp, shake, seed, w), cam, light)
        if em is not None:
            em.draw(part, W, ts, 1 / fps, cam_at(move, max(f - 1, 0) / max(N - 1, 1), amp, shake, seed, w), cam)
        if part.any():
            col = col + cv2.GaussianBlur(part, (0, 0), 1.6) * 1.4 + cv2.GaussianBlur(part, (0, 0), 6) * 0.8
        col = col * vig
        if gain is None:     # T-459: שמירת החשיפה של המקור – מקדם קבוע מן הפריים הראשון (בלי "נשימת" חשיפה)
            gain = float(np.clip(src_mean / max(float(col.mean()), 1e-4), 1.0, 1.6))
        col = col * gain
        g = rng.normal(0, 0.018, (h // 2, w // 2)).astype(np.float32)
        col = col + cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)[..., None] * (0.4 + 0.6 * (1 - col.mean(axis=2, keepdims=True)))
        yield np.clip(col * 255, 0, 255).astype(np.uint8)


def render_before(img, dur=6.0, fps=25, move='dolly_in'):
    """"לפני": זום שטוח כמו ב-gpt_teaser.py (zoompan) – כל התמונה זזה כגוף אחד."""
    h, w = img.shape[:2]; N = int(round(dur * fps))
    for f in range(N):
        e = ease(f / max(N - 1, 1)); z = 1.0 + 0.12 * e if move != 'dolly_out' else 1.12 - 0.12 * e
        M = cv2.getRotationMatrix2D(((w - 1) / 2, (h - 1) / 2), 0, z)
        yield (np.clip(cv2.warpAffine(img, M, (w, h), borderMode=cv2.BORDER_REFLECT), 0, 1) * 255).astype(np.uint8)


def write_video(frames, out, w, h, fps=25, lut=None, crf=19):
    vf = ['format=yuv420p']
    if lut and os.path.exists(lut): vf.insert(0, "lut3d='%s'" % lut)
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                          '-s', '%dx%d' % (w, h), '-r', str(fps), '-i', 'pipe:0', '-vf', ','.join(vf),
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-movflags', '+faststart', out],
                         stdin=subprocess.PIPE)
    n = 0
    for fr in frames:
        p.stdin.write(fr.tobytes()); n += 1
    p.stdin.close(); rc = p.wait()
    if rc: raise SystemExit('ffmpeg נכשל (%d)' % rc)
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(description='מנוע "תמונה חיה" – T-459')
    ap.add_argument('--img', required=True); ap.add_argument('--depth', default='midas')
    ap.add_argument('--move', default='dolly_in'); ap.add_argument('--amp', type=float, default=1.0)
    ap.add_argument('--fx', default='fire,embers,rays,smoke,dust,shake'); ap.add_argument('--dur', type=float, default=6.0)
    ap.add_argument('--fps', type=int, default=25); ap.add_argument('--w', type=int, default=1280); ap.add_argument('--h', type=int, default=720)
    ap.add_argument('--layers', type=int, default=4); ap.add_argument('--subframes', type=int, default=2)
    ap.add_argument('--seed', type=int, default=1); ap.add_argument('--rays_src', default=None)
    ap.add_argument('--lut', default=None); ap.add_argument('--out', required=True)
    ap.add_argument('--before', default=None); ap.add_argument('--depth_png', default=None, help='שמירת מפת העומק לבדיקה')
    A = ap.parse_args(argv)
    img = load_img(A.img, A.w, A.h)
    disp = refine_depth(img, get_depth(A.depth, img))
    if A.depth_png: cv2.imwrite(A.depth_png, (disp * 255).astype(np.uint8))
    fx = [x for x in A.fx.split(',') if x]
    rs = tuple(float(v) for v in A.rays_src.split(',')) if A.rays_src else None
    n = write_video(render_shot(img, disp, None, A.move, fx, A.dur, A.fps, A.amp, A.seed, A.layers, A.subframes, rs),
                    A.out, A.w, A.h, A.fps, A.lut)
    print('still_to_motion: %s → %s (%d פריימים, עומק %s, תנועה %s, אפקטים %s)' % (A.img, A.out, n, A.depth, A.move, ','.join(fx)))
    if A.before:
        write_video(render_before(img, A.dur, A.fps, A.move), A.before, A.w, A.h, A.fps, A.lut)
        print('before →', A.before)


if __name__ == '__main__':
    main()
