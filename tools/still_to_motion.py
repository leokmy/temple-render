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
  T-462 (לילה כב): --mask_static <png> (לבן = קפוא: מנורה, כהנים – זז עם המצלמה כגוף אחד, בלי הבהוב/עשן/גצים/קרניים);
      --protect menorah – איתור אוטומטי של המנורה (7 ראשי קנים בשורה, במרווחים שווים) והקפאתה, ובדיקה ש-7 נרות בכל פריים
      (--flames N לשינוי). מקור הנרות 7: שמות כה,לז; רמב"ם בית הבחירה ג,ב ו-ג,ז (אומת ב-data/texts); החלטת מיכאל 3+1+3.
  T-464: אין דם – בכל פריים נבדק שהאפקטים לא הוסיפו אדום רווי (גוון 0–8°/352–360°, S>0.7) מעבר ל---red_max (0.2%).
  כשל באחת הבדיקות: הקובץ נשמר כ-<out>.FAIL.mp4 וקוד יציאה ≠ 0. --report <json> – דוח הבדיקות.
  T-470: --lens all|haze,focus,bloom,ca,weave [--focus d0,d1] – "עדשה ואוויר" (tools/film_lens.py).
"""
import argparse, os, sys, subprocess, math
import numpy as np
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))      # film_lens (T-470) גם תחת python3 -I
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


# ---------------------------------------------------------------- T-462: אזורים קפואים ומנורה של 7 נרות
# מקור: שמות כה,לז "ועשית את נרתיה שבעה"; רמב"ם בית הבחירה ג,ב (ששת הקנים – "שלשה מצד זה ושלשה מצד זה"),
# ג,ז ("שבעת נרותיה מעכבין זה את זה") – אומת מול data/texts (ג,א עוסק בצורת המנורה – גביעים, כפתורים ופרחים);
# החלטת מיכאל: מנורה 7 נרות 3+1+3. אזור קפוא זז עם המצלמה כגוף קשיח אחד, אבל לא מהבהב, לא מקבל עשן/גצים/קרניים.
def crop16(im, w, h, interp=cv2.INTER_AREA):
    """חיתוך מרכזי ליחס w:h ואז שינוי גודל – אותו חיתוך לתמונה ולמסכה."""
    ih, iw = im.shape[:2]; r = w / h
    if iw / ih > r: c = int(ih * r); im = im[:, (iw - c) // 2:(iw - c) // 2 + c]
    else: c = int(iw / r); im = im[(ih - c) // 2:(ih - c) // 2 + c]
    return cv2.resize(im, (w, h), interpolation=interp)


def load_static_mask(path, w, h):
    """png: לבן = קפוא. מוחזר 0..1 באותו חיתוך כמו --img."""
    m = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if m is None: raise SystemExit('מסכה לא נקראה: %s' % path)
    return np.clip(crop16(m.astype(np.float32) / 255, w, h, cv2.INTER_LINEAR), 0, 1)


def lamp_clusters(img, box):
    """ספירת נרות בתוך box=(x0,y0,x1,y1): הפיקסלים הבהירים ביותר (סף יחסי), ברצועה העליונה – שם הנרות, שכן כל הקנים
    "עולין כנגד גבה המנורה" (רמב"ם בית הבחירה ג,י) – מוטלים על ציר x ומקובצים. מחזיר רשימת (x_from, x_to, משקל)."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, img.shape[1]), min(img.shape[0], y1)
    if x1 - x0 < 8 or y1 - y0 < 8: return []
    c = img[y0:y1, x0:x1]
    if c.dtype != np.uint8: c = np.clip(c * 255, 0, 255).astype(np.uint8)
    v = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)[..., 2].astype(np.float32) / 255
    thr = max(0.62, float(np.quantile(v, 0.995)) * 0.88)
    ys, xs = np.nonzero(v >= thr)
    if len(xs) == 0: return []
    band = max(4, int(0.07 * (y1 - y0)))
    sel = ys <= ys.min() + band
    prof = np.bincount(xs[sel], minlength=x1 - x0)
    k = max(3, int(round(0.02 * (x1 - x0))))
    occ = cv2.morphologyEx((prof > 0).astype(np.uint8)[None], cv2.MORPH_CLOSE, np.ones((1, k), np.uint8))[0] > 0
    cl, s = [], None
    for i, o in enumerate(list(occ) + [False]):
        if o and s is None: s = i
        if not o and s is not None: cl.append((s + x0, i + x0, int(prof[s:i].sum()))); s = None
    if not cl: return []
    med = float(np.median([q[2] for q in cl]))
    return [q for q in cl if q[2] >= 0.2 * med]


def count_lamps(img, box):
    return len(lamp_clusters(img, box))


def detect_menorah(img):
    """--protect menorah: מחפש שורה של 7 נקודות בהירות במרווחים כמעט שווים ובגובה אחד (ראשי הקנים/הנרות).
    מחזיר box=(x0,y0,x1,y1) של המנורה (מן הנרות ועד הבסיס בקירוב), או None."""
    h, w = img.shape[:2]
    i8 = img if img.dtype == np.uint8 else np.clip(img * 255, 0, 255).astype(np.uint8)
    v = cv2.cvtColor(i8, cv2.COLOR_BGR2HSV)[..., 2].astype(np.float32) / 255
    thr = max(0.62, float(np.quantile(v, 0.997)) * 0.9)
    n, lab, st, cen = cv2.connectedComponentsWithStats((v >= thr).astype(np.uint8))
    pts = sorted((cen[i][0], cen[i][1], st[i, 4]) for i in range(1, n) if 2 <= st[i, 4] <= 0.002 * h * w)
    groups = []
    for x, y, a in pts:
        for g in groups:
            if abs(g[0] - x) < 0.008 * w and abs(g[1] - y) < 0.02 * h:
                A = g[2] + a; g[0] = (g[0] * g[2] + x * a) / A; g[1] = (g[1] * g[2] + y * a) / A; g[2] = A; break
        else: groups.append([x, y, a])
    best = None
    for g in groups:
        row = sorted(q for q in groups if abs(q[1] - g[1]) < 0.03 * h)
        for i in range(len(row) - 6):
            r = row[i:i + 7]; xs = np.array([q[0] for q in r]); ysr = np.array([q[1] for q in r]); d = np.diff(xs)
            if d.max() > 0.08 * w or d.min() < 3: continue
            cvar = d.std() / d.mean()
            if cvar > 0.12 or ysr.std() > 0.3 * d.mean(): continue
            # ניגוד: הנקודות בולטות מעל הסביבה (לא מרקם אבן בהיר)
            bx = (int(xs[0] - d.mean()), int(ysr.min() - d.mean()), int(xs[-1] + d.mean()), int(ysr.max() + 3 * d.mean()))
            patch = v[max(bx[1], 0):bx[3], max(bx[0], 0):bx[2]]
            if patch.size == 0 or float(np.median(patch)) > thr - 0.15: continue
            if best is None or cvar < best[0]: best = (cvar, xs, ysr, d.mean())
    if best is None: return None
    _, xs, ysr, sp = best
    span = xs[-1] - xs[0]
    return (int(max(0, xs[0] - sp)), int(max(0, ysr.min() - 0.8 * sp)), int(min(w, xs[-1] + sp)),
            int(min(h, ysr.max() + 1.5 * span + sp)))


def menorah_mask(img, disp, box):
    """מסכה למנורה בתוך box: פיקסלים "זהב" (חמים, רוויים ובהירים מן הרקע המקומי) או נרות בהירים, ואם העומק מבחין –
    גם קרובים לפחות כמו ראשי הנרות; מורחבים מעט. נופל למלבן רק כשאין הבחנה (כך אין "חלון" חד סביב המנורה)."""
    h, w = disp.shape; x0, y0, x1, y1 = box
    m = np.zeros((h, w), np.float32)
    c = img[y0:y1, x0:x1]
    c8 = c if c.dtype == np.uint8 else np.clip(c * 255, 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(c8, cv2.COLOR_BGR2HSV).astype(np.float32)
    v = hsv[..., 2] / 255
    loc = cv2.GaussianBlur(v, (0, 0), max(4, (x1 - x0) / 12))
    gold = (hsv[..., 0] >= 8) & (hsv[..., 0] <= 32) & (hsv[..., 1] > 70) & (v > loc + 0.06)
    bright = v >= max(0.62, float(np.quantile(v, 0.995)) * 0.8)
    top = disp[y0:min(y1, y0 + max(6, (y1 - y0) // 8)), x0:x1]
    ref = float(np.quantile(top, 0.5)) if top.size else 0.0
    near = disp[y0:y1, x0:x1] >= ref - 0.06
    sub = gold | bright
    if 0.05 < near.mean() < 0.6: sub = sub | (near & (v > loc))
    sub = sub.astype(np.uint8)
    if sub.mean() < 0.02: sub[:] = 1                              # לא הובחן – כל המלבן
    sub = cv2.morphologyEx(sub, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    m[y0:y1, x0:x1] = cv2.dilate(sub, np.ones((5, 5), np.uint8))
    return cv2.GaussianBlur(m, (0, 0), 1.2)


def rigidify(disp, static):
    """כל רכיב קפוא זז כגוף אחד: העומק שלו = החציון שלו (עם מעבר רך בשוליים), כך שגבול שכבה לא "חותך" את המנורה."""
    if static is None or static.max() < 0.5: return disp
    n, lab = cv2.connectedComponents((static > 0.5).astype(np.uint8))
    flat = disp.copy()
    for i in range(1, n):
        sel = lab == i
        flat[sel] = float(np.median(disp[sel]))
    flat = np.where(static > 0.5, flat, disp)
    a = np.clip(cv2.GaussianBlur(cv2.dilate((static > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 2) * 1.6, 0, 1)
    a = np.maximum(a, (static > 0.5).astype(np.float32))
    return (disp * (1 - a) + flat * a).astype(np.float32)


# ---------------------------------------------------------------- T-464: אין דם
RED_MAX = 0.002      # שבר מן הפריים: אדום רווי חדש שהאפקטים הוסיפו מעבר לזה – FAIL


def red_mask(img):
    """אדום רווי: גוון 0–8° (וגם 352–360°, אדום-ארגמן כהה), רוויה > 0.7, ולא שחור. img: BGR uint8 או float 0..1."""
    i8 = img if img.dtype == np.uint8 else np.clip(img * 255, 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(i8, cv2.COLOR_BGR2HSV)
    hue, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    return ((hue <= 4) | (hue >= 176)) & (s > 178) & (v > 50)


def red_growth(src, out):
    """שבר הפיקסלים שהם אדום רווי ב-out ואינם (גם לא בשכנות של 3 פיקסלים) אדום רווי ב-src."""
    rs = cv2.dilate(red_mask(src).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    return float((red_mask(out) & ~rs).mean())


# ---------------------------------------------------------------- שכבות + inpainting
def resize_n(a, size, interp):
    """cv2.resize עד 4 ערוצים; מעבר לזה – בחלקים (צבע + אש + קפוא + עומק = 6 ערוצים)."""
    if a.ndim == 2 or a.shape[2] <= 4: return cv2.resize(a, size, interpolation=interp)
    return np.dstack([cv2.resize(a[..., i:i + 3], size, interpolation=interp).reshape(size[1], size[0], -1)
                      for i in range(0, a.shape[2], 3)])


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
    small = resize_n(chans, (int(w * sc), int(h * sc)), cv2.INTER_AREA)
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
            fill = resize_n(fill, (w, h), cv2.INTER_CUBIC)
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
    return crop16(im, w, h)      # חיתוך ליחס 16:9 ואז שינוי גודל (אותו חיתוך כמו --mask_static)


def get_depth(spec, img):
    if spec == 'midas':
        try: return depth_midas(img)
        except Exception as ex:
            print('MiDaS לא זמין (%s) – אומדן היוריסטי' % ex, file=sys.stderr); return depth_heuristic(img)
    if spec == 'heuristic': return depth_heuristic(img)
    return depth_from_file(spec, img.shape[:2])


def render_shot(img, disp, out_frames, move='dolly_in', fx=(), dur=6.0, fps=25, amp=1.0, seed=1, layers_n=4,
                subframes=2, rays_src=None, emit=None, static=None, flames=None, flame_box=None, report=None,
                red_max=RED_MAX, lens=None):
    """מחזיר גנרטור של פריימים (uint8 BGR). fx: fire, fire_soft (מנורה – הבהוב עדין), embers, rays, smoke, dust, shake, grain.
    static (T-462): מסכה 0..1 – אזור שזז עם המצלמה כגוף קשיח ובלי שום אפקט. flames: מספר הנרות הנדרש בכל פריים
    (בתוך flame_box, או תיבת המסכה הקפואה). report: מילון שמתמלא בתוצאות הבדיקות (flames_bad, red_bad, red_max_seen).
    lens: מילון אפשרויות ל-film_lens.apply (ערפל אווירי, מיקוד, הילה) – ראה tools/film_lens.py."""
    h, w = img.shape[:2]
    rep = report if report is not None else {}
    rep.update(flames_bad=[], red_bad=[], red_max_seen=0.0, frames=0, flames_expected=flames)
    fm = fire_mask(img) if ({'fire', 'fire_soft', 'embers', 'rays'} & set(fx)) else np.zeros((h, w), np.float32)
    if static is not None:
        static = np.clip(static.astype(np.float32), 0, 1)
        disp = rigidify(disp, static)
        fm = fm * (1 - np.clip(cv2.dilate(static, np.ones((9, 9), np.uint8)) * 1.5, 0, 1))   # אין גצים/הבהוב מן המנורה
    else:
        static = np.zeros((h, w), np.float32)
    if flames and flame_box is None and static.max() > 0.5:
        ys, xs = np.nonzero(static > 0.5); flame_box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    if flames and flame_box is not None:
        n0 = count_lamps(img, flame_box)
        rep['flames_source'] = n0
        if n0 != flames:
            rep['flames_bad'].append((-1, n0))      # תמונת המקור עצמה – לא 7
    layers = build_layers(img, disp, layers_n, extra=np.dstack([fm, static, disp]))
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
        k_st = np.clip(acc[..., 4], 0, 1)[..., None]; dwarp = acc[..., 5]
        base = col.copy()
        light = None
        if 'fire' in fx or 'fire_soft' in fx:
            nf = noise_field(h, w, ts * 2.2, seed, scale=40)
            if 'fire_soft' in fx:   # T-460: נרות המנורה – הבהוב עדין שלעולם אינו מכבה נר (רצפה 0.9)
                fl = np.maximum(1 + 0.10 * (nf - 0.5) * 2 * m + 0.03 * math.sin(ts * 9.1) * m, 0.9)
            else:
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
        if k_st.max() > 0.01:        # T-462: האזור הקפוא – רק הגאומטריה (התנועה), בלי אש/עשן/גצים/קרניים/אבק
            col = col * (1 - k_st) + base * k_st
        if lens:                     # T-470: העדשה והאוויר חלים על כל הפריים (גם על המנורה – בלי "חלון"); המיקוד לא מטשטש אותה
            import film_lens
            col = film_lens.apply(col, dwarp, ts, dur, lens, seed=seed, static=k_st[..., 0])
        col = col * vig
        if gain is None:     # T-459: שמירת החשיפה של המקור – מקדם קבוע מן הפריים הראשון (בלי "נשימת" חשיפה)
            gain = float(np.clip(src_mean / max(float(col.mean()), 1e-4), 1.0, 1.6))
        col = col * gain
        g = rng.normal(0, 0.018, (h // 2, w // 2)).astype(np.float32)
        col = col + cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)[..., None] * (0.4 + 0.6 * (1 - col.mean(axis=2, keepdims=True)))
        out8 = np.clip(col * 255, 0, 255).astype(np.uint8)
        # T-464: אין דם – אדום רווי חדש שהאפקטים הוסיפו (מול אותו פריים בלי אפקטים)
        rg = red_growth(np.clip(base * vig * gain * 255, 0, 255).astype(np.uint8), out8)
        rep['red_max_seen'] = max(rep['red_max_seen'], rg)
        if rg > red_max: rep['red_bad'].append((f, round(rg, 5)))
        # T-462: 7 נרות בכל פריים
        if flames and k_st.max() > 0.5:
            ys, xs = np.nonzero(k_st[..., 0] > 0.5)
            nb = count_lamps(out8, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
            if nb != flames: rep['flames_bad'].append((f, nb))
        elif flames and flame_box is not None:
            nb = count_lamps(out8, flame_box)
            if nb != flames: rep['flames_bad'].append((f, nb))
        rep['frames'] += 1
        yield out8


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
    # T-462 / T-464 / T-470
    ap.add_argument('--mask_static', default=None, help='png: לבן = אזור קפוא (מנורה, כהנים) – זז עם המצלמה כגוף אחד, בלי אפקטים')
    ap.add_argument('--protect', default='', help='menorah – איתור אוטומטי של המנורה (7 ראשי קנים בשורה) והקפאתה; גם בודק 7 נרות')
    ap.add_argument('--flames', type=int, default=None, help='מספר הנרות הנדרש בכל פריים (ברירת מחדל עם --protect menorah: 7)')
    ap.add_argument('--red_max', type=float, default=RED_MAX, help='אין דם: שבר מרבי של אדום רווי חדש שהאפקטים הוסיפו')
    ap.add_argument('--lens', default='', help='T-470 עדשה קולנועית: haze,focus,bloom,ca,weave או "all" (tools/film_lens.py)')
    ap.add_argument('--focus', default=None, help='מיקוד נודד: d0,d1 (disparity 0..1 בתחילת השוט ובסופו; ברירת מחדל אוטומטית)')
    ap.add_argument('--report', default=None, help='כתיבת דוח הבדיקות ל-json')
    A = ap.parse_args(argv)
    img = load_img(A.img, A.w, A.h)
    disp = refine_depth(img, get_depth(A.depth, img))
    if A.depth_png: cv2.imwrite(A.depth_png, (disp * 255).astype(np.uint8))
    fx = [x for x in A.fx.split(',') if x]
    rs = tuple(float(v) for v in A.rays_src.split(',')) if A.rays_src else None
    static = load_static_mask(A.mask_static, A.w, A.h) if A.mask_static else None
    flames, box = A.flames, None
    if 'menorah' in A.protect.split(','):
        box = detect_menorah(img)
        if box is None:
            raise SystemExit('FAIL: --protect menorah – המנורה (7 ראשי קנים בשורה) לא אותרה; יש לספק --mask_static')
        mm = menorah_mask(img, disp, box)
        static = mm if static is None else np.maximum(static, mm)
        flames = flames or 7
        print('מנורה אותרה: box=%s' % (box,))
    lens = None
    if A.lens:
        import film_lens
        lens = film_lens.parse(A.lens, A.focus, disp)
    rep = {}
    n = write_video(render_shot(img, disp, None, A.move, fx, A.dur, A.fps, A.amp, A.seed, A.layers, A.subframes, rs,
                                static=static, flames=flames, flame_box=None, report=rep, red_max=A.red_max, lens=lens),
                    A.out, A.w, A.h, A.fps, A.lut)
    print('still_to_motion: %s → %s (%d פריימים, עומק %s, תנועה %s, אפקטים %s%s)' % (
        A.img, A.out, n, A.depth, A.move, ','.join(fx), (', עדשה ' + A.lens) if A.lens else ''))
    fails = []
    if flames:
        print('נרות: נדרש %d, במקור %s, פריימים חריגים %d' % (flames, rep.get('flames_source'), len(rep['flames_bad'])))
        if rep['flames_bad']: fails.append('מספר הנרות אינו %d: %s' % (flames, rep['flames_bad'][:6]))
    print('אין דם: אדום רווי חדש מרבי %.4f%% (סף %.2f%%)' % (rep['red_max_seen'] * 100, A.red_max * 100))
    if rep['red_bad']: fails.append('אפקט הוסיף אדום רווי (נראה כדם) ב-%d פריימים' % len(rep['red_bad']))
    if A.report:
        import json
        json.dump(dict(rep, fails=fails, img=os.path.basename(A.img), fx=fx, lens=A.lens), open(A.report, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    if fails:
        bad = os.path.splitext(A.out)[0] + '.FAIL.mp4'
        os.replace(A.out, bad)
        raise SystemExit('FAIL: ' + ' | '.join(fails) + ' → ' + bad)
    if A.before:
        write_video(render_before(img, A.dur, A.fps, A.move), A.before, A.w, A.h, A.fps, A.lut)
        print('before →', A.before)


if __name__ == '__main__':
    main()
