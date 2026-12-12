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
  T-474 (לילה כג): --protect kohanim [--kohanim_boxes "x0,y0,x1,y1;..." (שברים)] [--kohanim_png בקרה.png] – איתור דמויות
      בבגדי פשתן לבנים (או תיבות ידניות), הקפאתן כגוף אחד בלי אפקטים, ריכוך עדין של אזור הראש (בלי פנים מזוהות), ובדיקה
      שאף אפקט (עדשה, הילה) לא חידד את האזור המוגן מעבר למקורו (--sharpen_max, 1.15). אפשר לשלב: --protect menorah,kohanim.
  T-477: --fx ...,smoke_column [--smoke_src x,y] – עמוד עשן ישר מעל אש המערכה, שאינו נוטה ברוח (אבות ה,ה); נבדקת נטייתו.
  T-471: fire_mask לא תופס כתם אור חם על קיר/רצפה (משטח חלק בלי ניגוד מקומי) – ראה drop_lit_surfaces.
  T-489 (לילה כד): --fx ...,heat [--heat_amp 1.0] – אוויר רועד (עיוות שבירה עדין, רעש עולה) מעל אש המערכה ובתוך עמוד
      העשן; 0 מתחת לאש ובאזור המוגן (נמדד בכל פריים → אחרת FAIL). רמב"ם תמידין ומוספין ב,א "אש יקודה על המזבח תמיד".
  T-487: --fx ...,rain [--rain_density 1.0] – גשם שאינו מכבה (אבות ה,ה): בהירות האש אחרי הגשם ≥ 97%, אין טיפות על המוגן.
  T-485: 'pillar' = כינוי ל-'smoke_column' (גרסה אחת, עם בדיקת נטייה).
  T-664 (לילה לב): --fx lamps7 – כל אחד משבעת נרות המנורה מהבהב לעצמו (tools/lamps7.py): בהירות, נשימת הלהבה ונטייה זעירה
      (היכל סגור), פאזה ותדר משלו; אף נר לא כבה (רצפה 94%), 7 בכל פריים, מתאם בין נרות ≤ 0.6 (במדבר ח,ב; רמב"ם בית הבחירה ג,ב).
  T-759/T-764/T-766/T-784 (הממציא, לילה לו): --lamp_heads (הדלקת נר שכבוי במקור, lamps7); --cloth_fire לפי מפת העומק
    (--cloth_fire_flat לביטול); --cloth_gait (בד בקצב הצעד); --fx fire_shadow [--shadow_amp --shadow_mode] (tools/fire_shadow.py);
  T-787 (לילה לז): עם --torch_path הצל החי יוצא מן האבוקות הנעות (--shadow_src auto|fire|torch).
  T-807 (לילה לח): --torch_path pole=x:y:floor_y – אבוקה נעוצה במוט (בלי נושא; צל כפול לכל כהן; האור מן התמונה).
  T-825 (לילה לט): --shadow_boxes – דמות שאינה כהן (הטלה) מטילה צל חי בלבד. T-827: עם fire – ההבהוב והנטייה של
      הצל מן הלהבה המצוירת עצמה (FlameProbe; rep shadow_flame_corr ≥ 0.6, FAIL); --shadow_noflame – המחולל הישן.
  T-852/T-853 (הממציא, לילה מ): עם fire – אור האש על הקירות (firelight) ופס ההשתקפות של הלהבה ברצפה הרטובה מהבהבים
      מן הלהבה המצוירת עצמה (tools/flame_sync.py; rep firelight_flame_corr, reflect_corr ≥ 0.6, reflect_outside_max = 0 –
      FAIL); --firelight_noflame – המחולל הישן; --reflect_amp (0 – בלי פס). ההשתקפות – רק לאבוקות על מוטות / להבות קבועות.
  T-765 (לילה לח): smoke_column + breath + cloth_fire → rep['smoke_wind'] – אין רוח בבד שסותרת את עמוד העשן.
  T-1298 (= T-1220; הממציא, תחנה 7): --fire_src "x,y[;x,y]" – מקורות אש ידניים (שתי אשים בשוט: תמיד ב,ה). האוויר החם (--cloth_fire) והצל
      (--fx fire_shadow) – מן האש הקרובה לכל דמות (cloth_breath.nearest_src), הבהוב נפרד לכל אש; rep fire_src, cloth_fire_nearest,
      shadow_fire_nearest, shadow_away_src_min (≥ 0.99, FAIL – fire_src_check). בדיקות: tools/test_fire_src.py.
  T-537 (לילה כו): --torch_path "t:x:y[:d];..." – אבוקה נעה (האור). T-542 (לילה כז): --torch_follow – גם הלהבה המצוירת
      בתמונה נגזרת ונעה עם המסלול (מקומה ממולא); --torch_path "walk=x:y[:vx:vy[:hz[:bob]]]" – נדנוד ביד בקצב הצעדים.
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
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    m = drop_lit_surfaces(m, v).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), 1.5)


def drop_lit_surfaces(m, v):
    """T-471 (לילה כג): כתם אור חם על קיר/רצפה איננו אש. להבה = מרקם (לפלסיאן גבוה) ובולטת מן הסביבה (ניגוד מקומי);
    קיר מואר = משטח רחב, חלק, שבהירותו כמעט כמו של סביבתו. רכיב ששטחו מעל 0.4% מן הפריים ושהוא חלק (|∇²V| < 0.006)
    או בלי ניגוד מקומי (V − ממוצע מקומי σ=w/32 < 0.06) – יוצא מן המסכה. להבות קטנות (נרות, אבוקות) לא נבדקות."""
    h, w = m.shape
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    if n <= 1: return m
    big = [i for i in range(1, n) if st[i, 4] > 0.004 * h * w]
    if not big: return m
    lap = np.abs(cv2.Laplacian(cv2.GaussianBlur(v, (0, 0), 0.8), cv2.CV_32F)) * (w / 1280.0) ** 2
    con = v - cv2.GaussianBlur(v, (0, 0), max(4.0, w / 32))
    out = m.copy()
    for i in big:
        sel = lab == i
        if float(lap[sel].mean()) < 0.006 or float(con[sel].mean()) < 0.06:
            out[sel] = 0
    return out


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


# ---------------------------------------------------------------- T-474: כהנים מוגנים
# החלטת מיכאל: כהנים בגובה 3.5 אמות, יחפים, בבגדי כהונה, בלי פנים מזוהות. בגדי כהן הדיוט – כתונת, מכנסיים, מגבעת ואבנט
# (רמב"ם כלי המקדש ח,א) – פשתן לבן; המסכה לא תלויה בצבע האבנט (T-469). הדמות זזה כגוף אחד (בלי עיוות פרלקסה), בלי
# אש/עשן/גצים עליה, המיקוד לא מטשטש אותה בחלקים, ו"ראש" הדמות (המגבעת והפנים) מרוכך מעט כך ששום אפקט לא "יחדד" פנים.
KOHEN_MAX = 10


def detect_kohanim(img, max_n=KOHEN_MAX):
    """מחזיר רשימת (x0,y0,x1,y1,score) של דמויות בבגדי פשתן: בהירות מן הרקע שמשמאלן ומימינן (הקשר אופקי – כך מדרגות
    וקצוות אופקיים לא נתפסים), רוויה נמוכה, אנכיות (גובה 2.2–6.5 רוחב), מלאות (≥ 35% מן התיבה – זרועות פתוחות), לא נוגעות בראש הפריים
    ולא מקור אור (V < 0.93), ובלי "ריצוד" שורות (השתקפות אבוקה ברצפה רטובה). המיון לפי ניגוד × גובה; עד max_n. ההיוריסטיקה עלולה לתפוס גם עמוד דק או השתקפות – מה שאינו
    מזיק (הוא רק זז כגוף אחד ובלי אפקטים); לתמונה מסוימת אפשר לתת תיבות ידניות (--kohanim_boxes) או --mask_static."""
    h, w = img.shape[:2]
    i8 = img if img.dtype == np.uint8 else np.clip(img * 255, 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(i8, cv2.COLOR_BGR2HSV).astype(np.float32)
    s, v = hsv[..., 1] / 255, hsv[..., 2] / 255
    hloc = cv2.blur(v, (max(15, int(w / 16)) | 1, 3))
    lin = (v > max(0.3, float(np.quantile(v, 0.5)))) & (s < 0.45) & (v > hloc + 0.05)
    m = cv2.morphologyEx(lin.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (3, max(5, h // 60))))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (max(2, w // 400), max(5, h // 40))))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    # איחוד חלקים של אותה דמות: האבנט (צבעוני) חוצה את הכתונת לשני רכיבים – מאחדים רכיבים זה מעל זה עם פער קטן
    cand = [i for i in range(1, n) if st[i, 3] >= 0.012 * h and st[i, 2] >= 3]
    par = {i: i for i in cand}
    def root(i):
        while par[i] != i: i = par[i]
        return i
    for ii, i in enumerate(cand):
        xi, yi, wi, hi_ = st[i, :4]
        for j in cand[ii + 1:]:
            xj, yj, wj, hj = st[j, :4]
            ov = min(xi + wi, xj + wj) - max(xi, xj)
            gap = max(yi, yj) - min(yi + hi_, yj + hj)
            if ov >= 0.6 * min(wi, wj) and gap <= max(0.25 * min(hi_, hj), 0.02 * h) and abs(wi - wj) <= 0.6 * max(wi, wj):
                par[root(j)] = root(i)
    groups = {}
    for i in cand: groups.setdefault(root(i), []).append(i)
    out = []
    for ids in groups.values():
        x = int(min(st[i, 0] for i in ids)); y = int(min(st[i, 1] for i in ids))
        bw = int(max(st[i, 0] + st[i, 2] for i in ids)) - x; bh = int(max(st[i, 1] + st[i, 3] for i in ids)) - y
        a = int(sum(st[i, 4] for i in ids))
        if not (0.04 * h <= bh <= 0.75 * h) or not (2.2 * bw <= bh <= 6.5 * bw): continue
        if bw < max(4, 0.006 * w) or a < 0.35 * bw * bh or y <= 1: continue
        sel = np.isin(lab[y:y + bh, x:x + bw], ids)
        vv = v[y:y + bh, x:x + bw][sel]
        if float(vv.mean()) > 0.93 or float(s[y:y + bh, x:x + bw][sel].mean()) > 0.36: continue
        con = float((v - hloc)[y:y + bh, x:x + bw][sel].mean())
        if con < 0.08: continue
        rows = v[y:y + bh, x:x + bw].mean(axis=1)
        if float(np.median(np.abs(np.diff(rows)))) > 0.03: continue   # השתקפות ברצפה רטובה – פסים מרצדים, לא גוף אחיד
        out.append((x, y, x + bw, y + bh, round(con * bh / h, 5)))
    out.sort(key=lambda b: -b[4])
    return out[:max_n]


def kohanim_mask(img, boxes):
    """מסכה 0..1: לכל דמות – המעטפת הקמורה של פיקסלי הפשתן בתיבה (כוללת את הפנים, הידיים והאבנט שביניהם), מורחבת מעט
    לצדדים ולמטה (רגליים יחפות וצל המגע ברצפה). תיבה בלי פיקסלים מובחנים – אליפסה ממלאת."""
    h, w = img.shape[:2]
    i8 = img if img.dtype == np.uint8 else np.clip(img * 255, 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(i8, cv2.COLOR_BGR2HSV).astype(np.float32)
    s, v = hsv[..., 1] / 255, hsv[..., 2] / 255
    m = np.zeros((h, w), np.uint8)
    for b in boxes:
        x0, y0, x1, y1 = (int(t) for t in b[:4])
        bw, bh = x1 - x0, y1 - y0
        px = max(2, int(0.25 * bw)); X0, X1 = max(0, x0 - px), min(w, x1 + px)
        Y0, Y1 = max(0, y0 - int(0.04 * bh)), min(h, y1 + int(0.06 * bh) + 1)
        c = v[Y0:Y1, X0:X1]
        loc = cv2.blur(c, (max(3, (X1 - X0) | 1), 3))
        sub = ((c > loc + 0.03) & (s[Y0:Y1, X0:X1] < 0.45)).astype(np.uint8)
        pts = cv2.findNonZero(sub)
        if pts is not None and len(pts) > 0.15 * bw * bh:
            cv2.fillConvexPoly(m[Y0:Y1, X0:X1], cv2.convexHull(pts), 1)
        else:
            cv2.ellipse(m, ((x0 + x1) // 2, (y0 + y1) // 2), (max(1, bw // 2), max(1, bh // 2)), 0, 0, 360, 1, -1)
    if not m.any(): return m.astype(np.float32)
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, w // 320) | 1,) * 2))
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)


def head_boxes(boxes, frac=0.2):
    """אזור הראש (מגבעת ופנים): החמישית העליונה של כל דמות."""
    return [(b[0], b[1], b[2], b[1] + max(2, int(round((b[3] - b[1]) * frac)))) for b in boxes]


def soften_heads(img, boxes):
    """ריכוך עדין של אזור הראש (σ ≈ 6% מרוחב הדמות, לפחות 0.8 פיקסל) עם שוליים רכים – הפנים לא ניתנות לזיהוי, ושום
    אפקט אחר (מיקוד, הילה, LUT) לא יכול להחזיר להן חדות שאיננה."""
    out = img.copy()
    h, w = img.shape[:2]
    for x0, y0, x1, y1 in head_boxes(boxes):
        bw = x1 - x0; pad = max(3, bw // 3)
        X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad)
        sig = max(0.8, 0.06 * bw)
        bl = cv2.GaussianBlur(img[Y0:Y1, X0:X1], (0, 0), sig)
        a = np.zeros((Y1 - Y0, X1 - X0), np.float32); a[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = 1
        a = cv2.GaussianBlur(a, (0, 0), max(1.0, pad / 2))[..., None]
        out[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - a) + bl * a
    return out


def hf_energy(img, mask):
    """אנרגיית התדר הגבוה (|∇²| של הבהירות) בתוך המסכה – למדידת "חידוד"."""
    g = img.mean(axis=2) if img.ndim == 3 else img
    lap = np.abs(cv2.Laplacian(g.astype(np.float32), cv2.CV_32F))
    sel = mask > 0.5
    return float(lap[sel].mean()) if sel.any() else 0.0


def apply_protect(img, disp, protect, static=None, kohanim_boxes=None):
    """עזר למודולים אחרים (live_shot / gpt_teaser_live / build_trailer): protect = "menorah", "kohanim" או "menorah,kohanim".
    מחזיר (img, static, flames, info): img – עם ראשי הכהנים מרוככים; static – המסכה הקפואה המאוחדת; flames – 7 אם יש מנורה.
    מנורה שלא אותרה – info['menorah']=None (הקורא מחליט אם להיכשל)."""
    prot = [p for p in (protect.split(',') if isinstance(protect, str) else protect or []) if p]
    info, flames = {}, None
    if 'menorah' in prot:
        box = detect_menorah(img); info['menorah'] = box
        if box is not None:
            mm = menorah_mask(img, disp, box); static = mm if static is None else np.maximum(static, mm); flames = 7
    if 'kohanim' in prot:
        kb = [tuple(b[:4]) for b in (kohanim_boxes if kohanim_boxes is not None else detect_kohanim(img))]
        info['kohanim'] = kb
        if kb:
            img = soften_heads(img, kb)
            km = kohanim_mask(img, kb); static = km if static is None else np.maximum(static, km)
    return img, static, flames, info


SHARPEN_MAX = 1.15   # T-474: האזור המוגן לא יהיה חד יותר ממקורו (אותה גאומטריה, בלי אפקטים) ביותר מ-15%


# ---------------------------------------------------------------- T-477: עמוד העשן של המערכה
# משנה אבות ה,ה: "ולא נצחה הרוח את עמוד העשן" (אומת ב-data/texts/Pirkei_Avot.json). העשן עולה ישר כעמוד – אינו נוטה
# ברוח ואינו נסחף לצדדים: המרקם זז רק כלפי מעלה, הציר אנכי בסצנה (נע עם המצלמה כמו המזבח), והעמוד מתרחב מעט בגובה.
SMOKE_TILT_MAX = 2.0     # מעלות: סטייה מרבית של ציר העשן מן האנך (בסצנה) – מעבר לזה FAIL ("הרוח נצחה")


def smoke_source(fm, disp):
    """מקור העמוד: מרכז הרכיב הגדול של מסכת האש (x חציוני), בראש הלהבות (אחוזון 10 של y)."""
    n, lab, st, _ = cv2.connectedComponentsWithStats((fm > 0.5).astype(np.uint8))
    if n <= 1: return None
    i = 1 + int(np.argmax(st[1:, 4]))
    ys, xs = np.nonzero(lab == i)
    x, y = float(np.median(xs)), float(np.percentile(ys, 10))
    return x, y, float(disp[int(y), int(x)])


def smoke_column_alpha(w, h, base, top, ts, seed, width=None, rise=None):
    """alpha (h,w) של עמוד עשן בין base=(x,y) ל-top=(x,y) (הנקודות אחרי עיוות המצלמה). המרקם נדגם בקואורדינטות
    העמוד (u = מרחק מן הציר ביחידות רוחב, v = גובה + עלייה בזמן), כך שהוא זז רק לאורך הציר – אין סחיפה לצד.
    מחזיר (alpha, axis) – axis = (x0,y0,x1,y1) לבדיקת הנטייה."""
    (bx, by), (tx, ty) = base, top
    L = max(by - ty, 1.0)
    width = width or 0.018 * w
    rise = rise if rise is not None else 0.11 * h            # פיקסלים לשנייה
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (by - Y) / L                                         # 0 בבסיס, 1 בראש
    cx = bx + (tx - bx) * t
    sig = width * (1 + 1.6 * np.clip(t, 0, 1))               # מתרחב מעט בגובה
    u = (X - cx) / sig
    prof = np.exp(-0.5 * u * u)
    fade = np.clip(t * 12, 0, 1) * np.clip(1 - t, 0, 1) ** 0.6
    # מרקם: רעש דו-ממדי בקואורדינטות (u, v) – v עולה עם הזמן
    nz = noise_field(640, 64, ts * 0.35, seed + 77, scale=12)        # 640 שורות (גובה, בלי גלישה עד ~25 ש') × 64 (u)
    nz2 = noise_field(640, 64, ts * 0.8, seed + 91, scale=5)
    tex = 0.65 * nz + 0.35 * nz2
    vv = np.clip((Y + ts * rise) / max(h, 1) * 256 * 0.6, 0, 639)      # Y + עלייה: המרקם נע רק כלפי מעלה
    uu = np.clip(u * 8 + 32, 0, 63)
    tx_ = cv2.remap(tex.astype(np.float32), uu.astype(np.float32), vv.astype(np.float32), cv2.INTER_LINEAR,
                    borderMode=cv2.BORDER_REFLECT)
    a = prof * fade * np.clip(0.35 + 1.1 * (tx_ - 0.35), 0, 1)
    a = np.where((t >= 0) & (t <= 1), a, 0).astype(np.float32)
    return a, (bx, by, tx, ty)


def smoke_tilt(alpha, axis):
    """זווית (מעלות) בין קו מרכזי-הכובד של העשן (בשורות) לבין הציר הצפוי (האנך של הסצנה אחרי עיוות המצלמה)."""
    bx, by, tx, ty = axis
    ys = np.arange(alpha.shape[0]); s = alpha.sum(axis=1)
    sel = s > 0.05 * max(float(s.max()), 1e-6)
    if sel.sum() < 8: return 0.0
    xs = (alpha * np.arange(alpha.shape[1])[None, :]).sum(axis=1)[sel] / s[sel]
    k = np.polyfit(ys[sel], xs, 1)[0]                       # dx/dy של העשן
    k0 = (tx - bx) / (ty - by) if abs(ty - by) > 1e-3 else 0.0
    return abs(math.degrees(math.atan(k) - math.atan(k0)))


# ---------------------------------------------------------------- T-489 (לילה כד): אוויר רועד מעל המערכה
# "אש יקודה על המזבח תמיד" (רמב"ם תמידין ומוספין ב,א) – האש בוערת בכל שוט של המזבח, והאוויר שמעליה רועד: עיוות שבירה
# עדין (רעש עולה) רק מעל אש גדולה (המערכה – לא נרות ולא אבוקות קטנות) ובתוך עמוד העשן. מתחת לתחתית האש העיוות = 0,
# ובאזור המוגן (מנורה, כהנים) ובשוליו העיוות = 0 – הם לא "רועדים" בתוך עצמם. נמדד בכל פריים (heat_below_fire_max,
# heat_protect_max) וכל ערך > 0 → FAIL.
HEAT_PX = 3.2            # עיוות מרבי בפיקסלים ב-1280 רוחב (--heat_amp מכפיל)
HEAT_MIN_AREA = 0.001    # רכיב אש קטן מזה (שבר מן הפריים) – נר/אבוקה, בלי אוויר רועד


def protect_zone(k_st, reach):
    """האזור המוגן מורחב ב-reach פיקסלים: פיקסל מחוצה לו, גם אחרי הזזה של reach, לא דוגם מתוך האזור המוגן."""
    z = (k_st > 0.02).astype(np.uint8)
    if not z.any(): return z.astype(bool)
    r = int(math.ceil(reach)) + 2
    return cv2.dilate(z, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) > 0


def heat_region(m, smoke_a=None, min_area=HEAT_MIN_AREA, decay=0.22):
    """עוצמת האוויר הרועד 0..1 (h,w): מעל אש גדולה בלבד – סכום חד-כיווני כלפי מעלה (כל שורה מקבלת רק מאש שמתחתיה),
    דועך exp(-מרחק/(decay·h)); ובתוך עמוד העשן (smoke_a). מתחת לתחתית האש – 0 בדיוק. מחזיר (region, y_bottom|None)."""
    h, w = m.shape
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8))
    keep = [i for i in range(1, n) if st[i, 4] >= min_area * h * w]
    reg = np.zeros((h, w), np.float32); ybot = None
    if keep:
        src = np.isin(lab, keep).astype(np.float32)
        ybot = int(max(st[i, 1] + st[i, 3] for i in keep)) - 1
        sc = 0.25; hs, ws = max(8, int(h * sc)), max(8, int(w * sc))
        s = cv2.resize(src, (ws, hs), interpolation=cv2.INTER_AREA)
        s = cv2.GaussianBlur(s, (0, 0), sigmaX=max(1.0, ws / 200), sigmaY=0.01)
        L = max(2.0, decay * hs); K = int(3 * L)
        ker = np.zeros((2 * K + 1, 1), np.float32); ker[K:, 0] = np.exp(-np.arange(K + 1) / L)   # רק שורות מתחת (y+j)
        up = cv2.filter2D(s, -1, ker, anchor=(0, K), borderType=cv2.BORDER_CONSTANT)
        up = 1 - np.exp(-up / max(2.0, 0.03 * hs))
        reg = cv2.resize(up.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    if smoke_a is not None:
        reg = np.maximum(reg, np.clip(smoke_a * 1.3, 0, 0.8))
    if ybot is not None:
        reg[ybot + 1:] = 0               # מתחת לאש – אין אוויר רועד
    elif smoke_a is None:
        reg[:] = 0
    return np.clip(reg, 0, 1).astype(np.float32), ybot


class HeatShimmer:
    """רעש עולה (שדה גבוה שנדגם בהיסט כלפי מעלה, עם התפתחות איטית) → שדה הזזה (dx, dy) מוכפל ב-region."""
    def __init__(self, w, h, dur, seed, amp=1.0, rise=0.30):
        self.w, self.h = w, h
        self.A = HEAT_PX * amp * w / 1280.0
        self.rise = rise * h
        Ht = h + int(self.rise * (dur + 0.5)) + 4
        sc = max(4, w // 96)
        self.f = [noise_field(Ht, w, k, seed + 31 + 7 * j, scale=sc, oct=2) for j in range(2) for k in (0, 1)]
        self.X, self.Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))

    def field(self, ts, region, zone=None):
        o = int(self.rise * ts); e = 0.5 - 0.5 * math.cos(ts * 0.9)
        nx = self.f[0][o:o + self.h] * (1 - e) + self.f[1][o:o + self.h] * e
        ny = self.f[2][o:o + self.h] * (1 - e) + self.f[3][o:o + self.h] * e
        r = region
        if zone is not None and zone.any():
            soft = cv2.GaussianBlur(zone.astype(np.float32), (0, 0), 3)
            r = region * np.clip(1 - soft, 0, 1); r[zone] = 0
        dx = (self.A * 2.0 * (nx - 0.5) * r).astype(np.float32)
        dy = (self.A * 1.2 * (ny - 0.5) * r).astype(np.float32)
        return dx, dy

    def apply(self, col, dx, dy):
        return cv2.remap(col, self.X + dx, self.Y + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- T-487 (לילה כד): גשם שאינו מכבה
# משנה אבות ה,ה: "ולא כבו גשמים אש של עצי המערכה" (אומת ב-data/texts). טיפות בעומק (קרוב = מהיר, ארוך ועבה יותר),
# מוסתרות מאחורי מה שקרוב מהן, נוצצות באור האבוקות (צבע הסביבה המטושטש). הגשם רק מוסיף אור – לעולם לא מחשיך את האש:
# בכל פריים נבדק שבהירות מסכת האש אחרי הגשם ≥ 97% ממנה לפניו (rain_fire_ratio_min), ושאין טיפה באזור המוגן.
RAIN_FIRE_MIN = 0.97


class Rain:
    def __init__(self, w, h, seed, density=1.0, slant=0.06):
        r = np.random.RandomState(seed + 57)
        n = int(1100 * density * (w * h) / (1280 * 720))
        self.n, self.w, self.h = n, w, h
        self.d = 0.05 + 0.95 * r.rand(n) ** 1.6                    # רוב הטיפות רחוקות
        self.vy = (0.9 + 2.2 * self.d) * h                          # פיקסלים לשנייה
        self.vx = slant * self.vy                                   # נטייה קבועה ומתונה
        self.x0, self.y0 = r.rand(n) * w, r.rand(n) * h
        self.a = 0.035 + 0.06 * self.d * r.rand(n)
        self.th = np.where(self.d > 0.7, 2, 1)
        self.bins = (0.0, 0.3, 0.6, 1.01)

    def layer(self, ts, fps, dwarp, warper=None, cam=None):
        h, w = self.h, self.w
        span = h * 1.15
        y = (self.y0 + self.vy * ts) % span - 0.1 * h
        x = (self.x0 + self.vx * ts) % w
        sh = 0.55 / fps
        out = np.zeros((h, w), np.float32)
        for b0, b1 in zip(self.bins[:-1], self.bins[1:]):
            sel = np.nonzero((self.d >= b0) & (self.d < b1))[0]
            if not len(sel): continue
            L = np.zeros((h * 1, w * 1), np.float32)
            for i in sel:
                x1, y1 = x[i], y[i]
                if warper is not None and cam is not None: x1, y1 = warper.point(x1, y1, self.d[i] * 0.6, cam)
                x0_, y0_ = x1 - self.vx[i] * sh, y1 - self.vy[i] * sh
                cv2.line(L, (int(x0_ * 4), int(y0_ * 4)), (int(x1 * 4), int(y1 * 4)), float(self.a[i]), int(self.th[i]), cv2.LINE_AA, shift=2)
            if b1 > 0.6: L = cv2.GaussianBlur(L, (0, 0), 0.9)          # הקרובות – מחוץ למיקוד
            vis = np.clip((b1 + 0.05 - dwarp) * 12, 0, 1)                # מוסתרת מאחורי מה שקרוב ממנה
            out += L * vis
        return out


# ---------------------------------------------------------------- T-464: אין דם
# ---------------------------------------------------------------- T-534 (הממציא, לילה כה): אור אש חי על הסביבה
# האש איננה רק "כתם מהבהב": היא מקור אור. כל מקור (רכיב של מסכת האש – המערכה, אבוקה) מאיר את הסביבה לפי מרחק
# תלת-ממדי אמיתי מן העומק (פסאודו-3D: X=(x-cx)/f·Z, Z=1/disp) – הקיר הסמוך לאש מואר והקיר שמאחור כמעט לא; צל רך
# (צעידה לאורך הקרן אל המקור בעומק: עצם קרוב שעומד בדרך מסתיר); הלהבה "רוקדת" (שני מיקומי מקור, צד ימין/שמאל,
# בתמהיל מונפש) ולכן הצללים זזים מעט. ההבהוב הוא שינוי סביב האור הקיים (ממוצע 0) – החשיפה נשמרת. על האזור המוגן
# (כהנים/מנורה) – רק אור רך (מטושטש, חצי עוצמה): הדמות מוארת ואינה משתנה (בלי קצוות חדשים, בלי חידוד).
# בדיקות: firelight_expo_max (שינוי הבהירות הממוצעת), firelight_protect_hf (קצוות חדשים באזור המוגן), red (אין דם).
FIRELIGHT_AMP = 0.16          # עוצמת ההבהוב (שבר מן האור הקיים במרחק 0 מן המקור)
FIRELIGHT_SRC_MAX = 3         # מקורות עצמאיים לכל היותר (הגדולים)
FIRELIGHT_EXPO_MAX = 0.10     # שינוי מרבי בבהירות הממוצעת של הפריים בגלל ההבהוב – מעבר לזה FAIL ("החשיפה נושמת")
FIRELIGHT_PROTECT_HF = 0.004  # ממוצע |∇²| מרבי של מפת האור בתוך האזור המוגן – מעבר לזה FAIL (צל חד על דמות)
FIRELIGHT_PROTECT_K = 0.5     # עוצמת האור על האזור המוגן ביחס לסביבה
FIRELIGHT_TINT = np.array([0.55, 0.80, 1.0], np.float32)   # BGR – אור אש חם (כתום-צהוב, לא אדום)


FLAME_CORE_MIN = 0.08        # T-878: שבר מינימלי של "ליבה לוהטת" (V>0.96, S<0.45) ברכיב גדול כדי שייחשב להבה
FLAME_CORE_AREA = 120        # T-878: רכיבים מעל השטח הזה (בפריים 1280) נבדקים; נרות (נר המנורה) פטורים
FLAME_POWER_FLOOR = 0.25     # T-878: רכיב קטן (לא נבדק בליבה) שעוצמתו פחות מ-25% מן החזק ביותר – בהק, לא מקור אור


def flame_core_frac(img, sel):
    """T-878: שבר הפיקסלים הלוהטים-לבנים בתוך הרכיב. בלהבה אמיתית הליבה כמעט לבנה (צהוב-לבן, רוויה נמוכה);
    כתם אור חם על עמוד, קיר או שולי בגד – כתום ורווי, אף פעם לא לבן. מדידה ב-K38: אבוקות 0.20–0.28, כתם העמוד 0, שולי הגלימה 0."""
    c = np.clip(img, 0, 1).astype(np.float32)
    v = c.max(axis=2); mn = c.min(axis=2); sat = (v - mn) / np.maximum(v, 1e-6)
    hot = (v > 0.96) & (sat < 0.45)
    return float(np.count_nonzero(hot & sel)) / max(1, int(np.count_nonzero(sel)))


def firelight_sources(fm, img, disp, max_n=FIRELIGHT_SRC_MAX, min_px=6, flame_test=True):
    """מקורות האור: רכיבי מסכת האש, ממוינים לפי עוצמה (שטח × בהירות). מחזיר רשימת dict: x,y (מרכז), d (disparity
    חציוני), w (רוחב), rel (עוצמה יחסית 0..1, שורש).
    T-878 (לילה מא, flame_test): (1) רכיב גדול בלי ליבה לוהטת (flame_core_frac < FLAME_CORE_MIN) – כתם אור, לא אש;
    (2) השתקפות – רכיב שיש מעליו להבה (עם ליבה) באותו x ובפער אנכי – יוצא גם כשהוא חזק מן הלהבה (ברצפה רטובה
    ההשתקפות גדולה מן האבוקה עצמה; כך K05/K15 בחרו את ההשתקפות כמקור הראשון)."""
    n, lab, st, _ = cv2.connectedComponentsWithStats((fm > 0.5).astype(np.uint8))
    v = img.max(axis=2); out = []
    h_, w_ = fm.shape; area_min = FLAME_CORE_AREA * (w_ / 1280.0) ** 2
    for i in range(1, n):
        if st[i, 4] < min_px: continue
        sel = lab == i; ys, xs = np.nonzero(sel)
        s_ = dict(x=float(xs.mean()), y=float(ys.mean()), d=float(np.median(disp[sel])), w=float(st[i, 2]),
                  power=float(st[i, 4]) * float(v[sel].mean()), y0=float(st[i, 1]), y1=float(st[i, 1] + st[i, 3]),
                  big=bool(st[i, 4] >= area_min))
        s_['core'] = flame_core_frac(img, sel) if (flame_test and s_['big']) else 1.0
        out.append(s_)
    if flame_test and not any(s['big'] and s['core'] >= FLAME_CORE_MIN for s in out):
        flame_test = False   # אין בפריים אף להבה עם ליבה לבנה (רינדור כהה, תמונה סינתטית) – אין על מה להישען; ההתנהגות הקודמת
    if flame_test:
        out = [s for s in out if not s['big'] or s['core'] >= FLAME_CORE_MIN]
        flames = [s for s in out if s['core'] >= FLAME_CORE_MIN and s['power'] >= 0.05 * max([o['power'] for o in out] or [1])]
        out = [s for s in out if not any(f is not s and f['y1'] + 0.5 * (f['y1'] - f['y0']) < s['y0']
                                         and abs(f['x'] - s['x']) < 0.6 * max(f['w'], s['w']) for f in flames)]
    out.sort(key=lambda s: -s['power'])
    keep = []
    for s in out:      # השתקפות האש ברצפה (רטובה/מלוטשת) – רכיב חלש יותר שנמצא ישר מתחת למקור חזק – אינה מקור אור
        if any(abs(s['x'] - k['x']) < 0.6 * max(k['w'], s['w']) and s['y'] > k['y'] for k in keep): continue
        keep.append(s)
    if flame_test and keep: keep = [s for s in keep if s['big'] or s['power'] >= FLAME_POWER_FLOOR * keep[0]['power']]
    out = keep[:max_n]
    for s in out:
        s['rel'] = math.sqrt(s['power'] / out[0]['power'])
        for k_ in ('y0', 'y1', 'big', 'core'): s.pop(k_, None)
    return out


def firelight_autolimit(img, maps, amp, target=None):
    """מקטין את העוצמה כשהאש מאירה את רוב הפריים (חדר שכולו מואר באש), כך שהשינוי הצפוי בבהירות הממוצעת
    (סכום |f|≤1 על כל המקורות, משוקלל בבהירות) לא יעבור target (ברירת מחדל 70% מן הסף). מחזיר (amp, predicted)."""
    target = FIRELIGHT_EXPO_MAX * 0.7 if target is None else target
    lum = img.mean(axis=2); ml = max(float(lum.mean()), 1e-4)
    pred = amp * sum(float((0.5 * (maps[i] + maps[i + 1]) * lum).mean()) for i in range(0, len(maps), 2)) / ml * 0.8
    return (amp * target / pred, pred) if pred > target else (amp, pred)


def _z_of(d): return 1.0 / (0.08 + d)


def firelight_map(disp, src, fm=None, sc=0.25, steps=16, reach=0.9, shadow=True, backface=0.0):
    """מפת האור (h,w) 0..1 של מקור אחד src=dict(x,y,d,rel): נפילה 1/(1+r²/R²) במרחק התלת-ממדי, כפול נראות (צל).
    R = reach·Z_src. הצל: לאורך הקטע במסך מן הפיקסל אל המקור, ה-disparity של הקרן משתנה ליניארית (1/Z ליניארי במסך);
    נקודה שבה העומק בתמונה קרוב מן הקרן ביותר מ-0.04 – חוסמת. האש עצמה מקבלת 0 (ההבהוב שלה – fx fire)."""
    h, w = disp.shape; hs, ws = max(int(h * sc), 8), max(int(w * sc), 8)
    dsrc = np.ascontiguousarray(disp, dtype=np.float32)
    # T-537: ברזולוציה נמוכה ממוצע (INTER_AREA) נותן לפיקסל קצה (עמוד/קיר) עומק "ביניים" שמואר בטעות – עם backface: דגימה
    d = cv2.resize(dsrc, (ws, hs), interpolation=cv2.INTER_NEAREST if backface > 0 else cv2.INTER_AREA)
    Z = _z_of(d); f = float(ws)
    X, Y = np.meshgrid(np.arange(ws, dtype=np.float32), np.arange(hs, dtype=np.float32))
    sx, sy = src['x'] * ws / w, src['y'] * hs / h; Zs = _z_of(src['d'])
    PX, PY = (X - ws / 2) / f * Z, (Y - hs / 2) / f * Z
    SX, SY = (sx - ws / 2) / f * Zs, (sy - hs / 2) / f * Zs
    R = reach * Zs * (0.6 + 0.4 * src.get('rel', 1.0))
    fall = 1.0 / (1.0 + ((PX - SX) ** 2 + (PY - SY) ** 2 + (Z - Zs) ** 2) / (R * R))
    vis = np.ones_like(d)
    if shadow:
        for k in range(1, steps + 1):
            t = k / (steps + 1.0)
            qx, qy = X + t * (sx - X), Y + t * (sy - Y)
            dq = cv2.remap(d, qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            dl = d + t * (src['d'] - d)
            vis = np.minimum(vis, 1 - np.clip((dq - dl - 0.04) / 0.08, 0, 1))
        vis = cv2.GaussianBlur(vis, (0, 0), 1.2)       # צל רך (מקור אור בעל גודל)
    if backface > 0:   # T-537: עצם שקרוב למצלמה יותר מן המקור – פניו אל המצלמה, והאור מאחוריו מאיר רק את שוליו
        fall = fall * (1 - backface * np.clip((Zs - Z - 0.15 * Zs) / (0.3 * Zs), 0, 1))   # רצפה סמוכה – לא
    L = fall * vis * src.get('rel', 1.0)
    L = cv2.resize(L.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    if fm is not None:
        L = L * (1 - np.clip(cv2.dilate((fm > 0.3).astype(np.float32), np.ones((5, 5), np.uint8)), 0, 1))
    return np.clip(L, 0, 1).astype(np.float32)


def firelight_maps(disp, sources, fm=None, sway=0.35):
    """לכל מקור – שתי מפות: הלהבה נוטה שמאלה / ימינה (±sway·רוחב האש), כדי שהצללים "ירקדו"."""
    maps = []
    for s in sources:
        for o in (-1, 1):
            maps.append(firelight_map(disp, dict(s, x=s['x'] + o * sway * max(s['w'], 4.0)), fm))
    return maps


def firelight_flicker(ts, i, seed=1):
    """הבהוב המקור i בזמן ts: (f, j) – f ∈ [-1,1] בממוצע 0 (סכום סינוסים בתדרי להבה 1.3–9 הרץ, פאזות לכל מקור),
    j ∈ [0,1] – תמהיל ההטיה (צד הלהבה) לצללים הנעים."""
    r = np.random.RandomState(seed * 977 + i * 31); ph = r.rand(6) * 2 * math.pi; fq = 1 + 0.15 * (r.rand(4) - 0.5)
    tp = 2 * math.pi * ts
    f = (0.45 * math.sin(tp * 1.3 * fq[0] + ph[0]) + 0.28 * math.sin(tp * 2.9 * fq[1] + ph[1])
         + 0.17 * math.sin(tp * 5.3 * fq[2] + ph[2]) + 0.10 * math.sin(tp * 9.1 * fq[3] + ph[3]))
    j = 0.5 + 0.35 * math.sin(tp * 0.7 * fq[0] + ph[4]) + 0.15 * math.sin(tp * 2.3 * fq[1] + ph[5])
    return f, min(max(j, 0.0), 1.0)


def firelight_delta(Ls, ts, seed=1, amp=FIRELIGHT_AMP, flick=None):
    """Ls – רשימת זוגות מפות (שמאל, ימין) אחרי עיוות המצלמה. מחזיר שדה שינוי האור (h,w): ההבהוב (סביב 0) ועוד תזוזת
    הצל (ההפרש בין המפה הנוכחית לממוצע שתי ההטיות). flick(ts, i) → (f, j) או None (T-852: מן הלהבה המצוירת)."""
    delta = None
    for i in range(0, len(Ls), 2):
        a, b = Ls[i], Ls[i + 1]
        fj = flick(ts, i // 2) if flick is not None else None
        f, j = fj if fj is not None else firelight_flicker(ts, i // 2, seed)
        cur = a * (1 - j) + b * j
        dd = cur * f + 0.8 * (cur - 0.5 * (a + b))
        delta = dd if delta is None else delta + dd
    return delta * amp


# ---------------------------------------------------------------- T-537 (הממציא, לילה כו): מקור אור נע – אבוקה בתנועה
# "ונכנסו אחריו הכהנים ושתי אבוקות של אור בידם" (תמיד א,ג; רמב"ם בית הבחירה ח,יא); "ואבוקות דלוקות לפניו" (ח,י).
# מקור עם מסלול (t, x, y, d) בשברי התמונה (d = disparity; None – מן העומק בנקודה). מפת האור מחושבת בחלל הפלט (על העומק
# המעוות של הפריים, כך שהצללים נכונים גם כשהמצלמה זזה) ברזולוציה 1/8 כל 3 פריימים, לשתי נקודות המסלול (תחילת הקטע וסופו),
# ומשולבת ביניהן לפי המיקום בקטע (מעבר רך). האבוקה עצמה נראית רק כשאין לפניה עצם קרוב יותר (בין העמודים – כן, מאחורי עמוד –
# לא). על האזור המוגן (הכהן הנושא) – אור רך בלבד, FIRELIGHT_PROTECT_K מן העוצמה. בדיקות: torch_track_err_max (מרכז הכובד של
# שדה האור מול נקודת המסלול, שבר מרוחב הפריים, סף TORCH_TRACK_MAX), torch_protect_ratio (≤ FIRELIGHT_PROTECT_K + 0.05).
TORCH_AMP = 0.55              # עוצמת האבוקה הנעה (שבר מן האור הקיים, במרחק 0)
TORCH_LIFT = 0.06             # תוספת אור חם (ולא רק הכפלה) – כדי שגם אבן כהה כמעט שחורה תקבל את האור
TORCH_STEP = 3                # חישוב מפה כל 3 פריימים
TORCH_SC = 0.125              # ברזולוציה 1/8
TORCH_TRACK_MAX = 0.05        # FAIL: מרכז האור (לאורך התנועה, x) רחוק מן האבוקה ביותר מ-5% מרוחב הפריים
TORCH_PROTECT_EPS = 0.05
TORCH_PROTECT_GAIN = 0.08      # תקרה: על הכהן המוגן האבוקה מוסיפה עד 8% בהירות – הפנים לא "מתבהרות" ולא מזוהות (T-474)
TORCH_SCALE = 1.0             # T-581 (סוכן ה, לילה כח): קנה מידה ללהבה המצוירת – אבוקה קרובה למצלמה (בשליש התחתון) גדולה יותר
TORCH_REFLECT = 0.0           # T-581: השתקפות הלהבה ברצפה רטובה (0 – בלי; 0.3 – פס אור אנכי מתחת ללהבה, כמו השתקפות הכנים בתמונה)
TORCH_HANDLE = False          # T-581: מקל האבוקה – פס כהה קצר מתחת ללהבה (אבוקה ביד, לא "כדור אש" מרחף)


def parse_torch_path(spec):
    """'t:x:y[:d];t:x:y[:d];...' (t בשניות, x,y שברי 0..1, d disparity רשות) → [(t,x,y,d|None)] ממוין לפי t."""
    out = []
    for part in (spec or '').split(';'):
        v = [p for p in part.strip().split(':') if p != '']
        if len(v) < 3: continue
        out.append((float(v[0]), float(v[1]), float(v[2]), float(v[3]) if len(v) > 3 else None))
    if len(out) < 1: raise ValueError('torch_path: נדרשת לפחות נקודה אחת t:x:y')
    return sorted(out)


def torch_at(path, ts, w, h, disp=None):
    """מיקום האבוקה בזמן ts (פיקסלים בתמונת המקור + disparity): אינטרפולציה רכה (smoothstep) בין נקודות המסלול."""
    if ts <= path[0][0]: a, b, u = path[0], path[0], 0.0
    elif ts >= path[-1][0]: a, b, u = path[-1], path[-1], 0.0
    else:
        k = max(i for i in range(len(path)) if path[i][0] <= ts)
        a, b = path[k], path[k + 1]; u = (ts - a[0]) / max(b[0] - a[0], 1e-6); u = u * u * (3 - 2 * u)
    x, y = (a[1] + (b[1] - a[1]) * u) * w, (a[2] + (b[2] - a[2]) * u) * h
    def dd(p):
        if p[3] is not None or disp is None: return p[3] if p[3] is not None else 0.4
        return float(disp[int(min(max(p[2] * h, 0), h - 1)), int(min(max(p[1] * w, 0), w - 1))])
    return float(x), float(y), float(dd(a) + (dd(b) - dd(a)) * u)


def torch_light_centroid(L, frac=0.5):
    """מרכז הכובד של שדה האור – רק החלק העליון (מעל frac מן המקסימום), כדי שהמשטחים הרחוקים לא "ימשכו" אותו."""
    wgt = np.clip(L - frac * float(L.max()), 0, None)
    s = float(wgt.sum())
    if s <= 0: return None
    ys, xs = np.mgrid[:L.shape[0], :L.shape[1]]
    return float((xs * wgt).sum() / s), float((ys * wgt).sum() / s)


class MovingTorch:
    """אבוקה נעה אחת. field(f, ts, dwarp, W, cam, m) → (L בחלל הפלט 0..1, (px,py), d). מפות במטמון לפי פריים מפתח."""

    def __init__(self, path, w, h, disp, fps, rel=1.0, step=TORCH_STEP, sc=TORCH_SC, seed=1):
        self.path, self.w, self.h, self.disp, self.fps = path, w, h, disp, fps
        self.rel, self.step, self.sc, self.seed = rel, step, sc, seed
        self.cache = {}; self.free = {}; self.pos = {}; self.dkey = {}; self.n_maps = 0; self.n_exact = 0

    def _map(self, key, dwarp, W, cam):
        if key not in self.cache:
            x, y, d = torch_at(self.path, key / self.fps, self.w, self.h, self.disp)
            px, py = (float(v_) for v_ in W.point(x, y, d, cam))
            L = firelight_map(dwarp, dict(x=px, y=py, d=d, rel=self.rel, w=4.0), None, sc=self.sc, steps=12, reach=0.7, backface=0.85)
            self.free[key] = firelight_map(dwarp, dict(x=px, y=py, d=d, rel=self.rel, w=4.0), None, sc=self.sc, shadow=False, reach=0.7)
            self.cache = {k: v for k, v in self.cache.items() if k >= key - self.step}   # שומרים רק את הקודם
            self.free = {k: v for k, v in self.free.items() if k >= key - self.step}
            self.cache[key] = L; self.pos[key] = (px, py); self.dkey[key] = d; self.n_maps += 1
        return self.cache[key]

    @staticmethod
    def hidden(dwarp, px, py, d):
        h, w = dwarp.shape
        if not (0 <= px < w and 0 <= py < h): return False
        return float(dwarp[int(py), int(px)]) > d + 0.04

    def field(self, f, ts, dwarp, W, cam, m=None):
        """שתי מפות המפתח (תחילת הקטע וסופו) מוזזות כל אחת אל מיקום האבוקה הנוכחי ומשולבות – האור "נוסע" ולא מתחלף."""
        k0 = (f // self.step) * self.step; u = (f - k0) / float(self.step)
        x, y, d = torch_at(self.path, ts, self.w, self.h, self.disp)
        px, py = (float(v_) for v_ in W.point(x, y, d, cam))
        L = None
        self._map(k0, dwarp, W, cam); self._map(k0 + self.step, dwarp, W, cam)
        hid = [self.hidden(dwarp, *self.pos[k0], self.dkey[k0]), self.hidden(dwarp, *self.pos[k0 + self.step], self.dkey[k0 + self.step]),
               self.hidden(dwarp, px, py, d)]
        if u > 0 and len(set(hid)) > 1:      # האבוקה נכנסת אל מאחורי עמוד או יוצאת ממנו בקטע הזה – מפה מדויקת לפריים
            L = firelight_map(dwarp, dict(x=px, y=py, d=d, rel=self.rel, w=4.0), None, sc=self.sc, steps=12, reach=0.7, backface=0.85)
            self.n_exact += 1
        for k_, wt in (() if L is not None else ((k0, 1 - u), (k0 + self.step, u))):
            if wt <= 1e-6: continue
            Lk = self._map(k_, dwarp, W, cam)
            qx, qy = self.pos[k_]
            M = np.float32([[1, 0, px - qx], [0, 1, py - qy]])
            Lk = cv2.warpAffine(Lk, M, (Lk.shape[1], Lk.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            L = Lk * wt if L is None else L + Lk * wt
        # שדה "חופשי" (בלי צל): אותה הזזה ושילוב – למדידת המעקב בלי ההטיה הפיזיקלית של עמוד שחוסם צד אחד
        Fk = [cv2.warpAffine(self.free[k_], np.float32([[1, 0, px - self.pos[k_][0]], [0, 1, py - self.pos[k_][1]]]),
                             (self.w, self.h), flags=cv2.INTER_LINEAR) * wt for k_, wt in ((k0, 1 - u), (k0 + self.step, u)) if wt > 1e-6]
        self.last_free = sum(Fk)
        if m is not None:
            L = L * (1 - np.clip(cv2.dilate((m > 0.3).astype(np.float32), np.ones((5, 5), np.uint8)), 0, 1))
        return L, (px, py), d

    def draw(self, col, p, d, dwarp, ts, i=0):
        """הלהבה עצמה – רק אם אין לפניה עצם קרוב יותר (dwarp בנקודה ≤ d + 0.04). כתום-צהוב, לא אדום."""
        h, w = col.shape[:2]; px, py = p
        if not (2 <= px < w - 2 and 2 <= py < h - 2): return False
        if float(dwarp[int(py), int(px)]) > d + 0.04: return False
        f, j = firelight_flicker(ts, 7 + i, self.seed)
        r = max(1.5, 0.0045 * w * (0.6 + 0.6 * d)) * (1 + 0.15 * f) * TORCH_SCALE
        y, x = np.ogrid[:h, :w]
        dx, dy = (x - px - (j - 0.5) * r * 0.6), (y - py + 0.6 * r)
        if TORCH_HANDLE:             # T-581: מקל – פס כהה צר מתחת ללהבה (מוכפל, לא מוסף – כהה גם על רקע בהיר)
            hx = np.exp(-((x - px) ** 2) / (2 * (0.22 * r) ** 2)); hy = ((y > py + 0.2 * r) & (y < py + 3.2 * r)).astype(np.float32)
            col *= (1 - 0.55 * (hx * hy))[..., None].astype(np.float32)
        if TORCH_REFLECT > 0:        # T-581: השתקפות ברצפה רטובה – פס אנכי מהבהב מתחת ללהבה, דועך עם המרחק
            L_ = 9.0 * r; yy = (y - (py + 3.5 * r)) / L_
            st = np.exp(-((x - px - (j - 0.5) * r * 0.4) ** 2) / (2 * (0.7 * r) ** 2)) * np.clip(1 - yy, 0, 1) ** 1.5 * (yy > 0)
            col += (st[..., None] * np.array([0.25, 0.55, 0.95], np.float32) * TORCH_REFLECT * (0.85 + 0.15 * f)).astype(np.float32)
        core = np.exp(-(dx * dx / (r * r * 0.35) + dy * dy / (r * r * 1.6)))
        rh = r / math.sqrt(max(TORCH_SCALE, 1.0))   # T-581: ההילה גדלה רק כשורש קנה המידה – שלא תשנה את חשיפת הפריים כולו
        halo = np.exp(-((x - px) ** 2 + (y - py) ** 2) / (2 * (4 * rh) ** 2)) * 0.35
        col += (core[..., None] * np.array([0.45, 0.82, 1.0], np.float32) * (0.9 + 0.1 * f)
                + halo[..., None] * np.array([0.10, 0.30, 0.55], np.float32)).astype(np.float32)
        return True


def torch_autolimit(img, disp, torches, amp, fps, dur, target=None):
    """העוצמה של האבוקות הנעות מוגבלת כך שגם בנקודה הגרועה במסלול השינוי הצפוי בבהירות הממוצעת ≤ target."""
    target = FIRELIGHT_EXPO_MAX * 0.7 if target is None else target
    h, w = disp.shape; lum = img.mean(axis=2); ml = max(float(lum.mean()), 1e-4); worst = 0.0
    for ts in np.linspace(0, dur, 7):
        tot = 0.0
        for tr in torches:
            x, y, d = torch_at(tr.path, ts, w, h, disp)
            L = firelight_map(disp, dict(x=x, y=y, d=d, rel=tr.rel, w=4.0), None, sc=TORCH_SC, steps=8, reach=0.7, backface=0.85)
            tot += float((L * (amp * lum + TORCH_LIFT * amp / TORCH_AMP * np.clip(0.3 + lum, 0, 1))).mean()) / ml * float(FIRELIGHT_TINT.mean())
        worst = max(worst, tot)
    return (amp * target / worst, worst) if worst > target else (amp, worst)


# ---------------------------------------------------------------- T-542 (הממציא, לילה כז): "הלהבה הולכת עם האור"
# עד T-537 רק האור של האבוקה נע – הלהבה המצוירת בתמונת GPT נשארה במקומה. follow: הלהבה עצמה נגזרת מן התמונה (רכיב
# fire_mask הקרוב לנקודת ההתחלה של המסלול), מקומה ממולא מן הסביבה (inpaint), והיא מודבקת בכל פריים במיקום הנוכחי
# (חיבור "עודף האור": מקור = רקע ממולא + עודף, ולכן בפריים 0 התמונה זהה למקור) עם הבהוב – מתיחה אנכית, נטייה והבהרה.
# בדיקות: מספר הלהבות בסביבת המסלול קבוע (אין להבה כפולה – "רוח" במקום המקורי), ואין "חור": כשהלהבה רחוקה, בהירות
# המקום המקורי שונה מן הטבעת שסביבו ב-≤ 5% (FOLLOW_HOLE_MAX). מקור: משנה תמיד א,ג "ושתי אבוקות של אור בידם".
# walk: מסלול "צעידה" – נדנוד האבוקה ביד בקצב הצעדים (gait_hz) – ורשימת זמני הצעדים (torch_steps) לפס הקול (T-546).
FOLLOW_HOLE_MAX = 0.05
FOLLOW_SEARCH = 0.05          # רדיוס החיפוש של הלהבה סביב נקודת ההתחלה (שבר מן הרוחב)


def walk_path(x, y, dur, vx=0.0, vy=0.0, gait_hz=1.7, bob=0.004, sway=0.003, dt=0.02):
    """מסלול אבוקה בידי כהן הולך: נקודת התחלה (x,y שברים), מהירות (שברים לשנייה), נדנוד אנכי בקצב הצעדים (שפל בכל צעד)
    וטלטול צדדי בחצי הקצב (צעד ימין/שמאל). מחזיר (path, steps): path ברשימת (t,x,y,None) צפופה, steps – זמני השפל (שניות)."""
    pts = []
    n = int(math.ceil(dur / dt)) + 1
    for k in range(n):
        t = k * dt
        ph = 2 * math.pi * gait_hz * t
        pts.append((round(t, 4), x + vx * t + sway * math.sin(ph / 2), y + vy * t + bob * math.cos(ph), None))
    steps = [round(k / gait_hz, 4) for k in range(int(dur * gait_hz) + 1) if k / gait_hz <= dur]   # cos(ph)=1 → y מרבי בתמונה = שפל (מגע העקב)
    return pts, steps


def parse_torch_spec(spec, dur):
    """'t:x:y[:d];...' (T-537) או 'walk=x:y[:vx:vy[:hz[:bob]]]' (T-542) או 'pole=x:y:floor_y[:d]' (T-807: אבוקה נעוצה
    במוט – נייחת, ובסיס המוט על הרצפה ב-floor_y; לצל: אין נושא, כל כהן מקבל צל מכל אבוקה). מחזיר dict(path, steps|None[, floor])."""
    s = (spec or '').strip()
    if s.startswith('pole='):
        v = [float(a) for a in s[5:].split(':') if a != '']
        if len(v) < 3: raise ValueError('pole=: נדרש x:y:floor_y')
        if not v[2] > v[1]: raise ValueError('pole=: בסיס המוט (floor_y) חייב להיות מתחת לאבוקה')
        return dict(path=[(0.0, v[0], v[1], v[3] if len(v) > 3 else None)], steps=None, floor=v[2], pole=True)
    if s.startswith('walk='):
        v = [float(a) for a in s[5:].split(':') if a != '']
        if len(v) < 2: raise ValueError('walk=: נדרש x:y')
        x, y = v[0], v[1]; vx = v[2] if len(v) > 2 else 0.0; vy = v[3] if len(v) > 3 else 0.0
        hz = v[4] if len(v) > 4 else 1.7; bob = v[5] if len(v) > 5 else 0.004
        p, st = walk_path(x, y, dur, vx, vy, hz, bob)
        return dict(path=p, steps=st, gait_hz=hz)
    return dict(path=parse_torch_path(s), steps=None)


def _fire_components(fm, min_px=6):
    n, lab, st, cen = cv2.connectedComponentsWithStats((fm > 0.5).astype(np.uint8))
    return [(i, st[i], cen[i]) for i in range(1, n) if st[i, 4] >= min_px], lab


def extract_flame(img, fm, x, y, search=FOLLOW_SEARCH):
    """הלהבה הקרובה ל-(x,y) (פיקסלים): הרכיב של fire_mask שתיבתו הקרובה ביותר, בתוך search·w. מחזיר (img_ממולא, sprite) או
    (img, None). sprite: excess (עודף האור, h×w×3), R (האזור שמולא), cx, cy (מרכז), bx, by (בסיס הלהבה), size, area."""
    h, w = img.shape[:2]
    comps, lab = _fire_components(fm)
    best, bd = None, search * w
    for i, s_, c_ in comps:
        x0, y0, bw, bh = s_[:4]
        dd = math.hypot(max(x0 - x, 0, x - (x0 + bw)), max(y0 - y, 0, y - (y0 + bh)))
        if dd < bd or (dd == bd == 0 and best is not None and s_[4] > best[1][4]): best, bd = (i, s_, c_), dd
    if best is None: return img, None
    i, s_, c_ = best
    size = float(max(s_[2], s_[3]))
    comp = (lab == i).astype(np.uint8)
    k = 2 * int(round(max(2, 0.35 * size))) + 1
    R = cv2.dilate(comp, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    i8 = np.clip(img * 255, 0, 255).astype(np.uint8)
    inp = cv2.inpaint(i8, R, max(3.0, 0.4 * size), cv2.INPAINT_TELEA).astype(np.float32) / 255
    Rf = np.clip(cv2.GaussianBlur(R.astype(np.float32), (0, 0), 1.0) * 1.2, 0, 1)[..., None]
    out = img * (1 - Rf) + inp * Rf
    # מאט: מקור = a·F + (1−a)·רקע + זוהר. ליבת הלהבה (a≈1 על הרכיב) נשמרת בצבעה (פולטת אור – לא "דוהה" על רקע כהה),
    # והזוהר סביבה (עודף האור מחוץ לליבה) מתווסף. בפריים 0, במקום המקורי: inp(1−a) + img·a + (img−inp)(1−a) = img.
    a = np.clip(cv2.GaussianBlur(comp.astype(np.float32), (0, 0), 0.8) * 1.4, 0, 1)[..., None]
    excess = (np.clip(img - out, 0, None) * (1 - a)).astype(np.float32)
    F = (img * a).astype(np.float32)
    ys, xs = np.nonzero(comp)
    return out.astype(np.float32), dict(excess=excess, F=F, a=a[..., 0].astype(np.float32), R=R, cx=float(c_[0]), cy=float(c_[1]),
                                        bx=float(c_[0]), by=float(ys.max()),
                                        size=size, area=int(s_[4]), box=tuple(int(v) for v in s_[:4]))


def flame_affine(sp, dx, dy, d, cam, W, f, j):
    """מטריצת 2×3: מתיחה/נטייה סביב בסיס הלהבה (הבהוב), הזזה במסלול (dx,dy במקור), ואז ההטלה של המצלמה בעומק d."""
    bx, by = sp['bx'], sp['by']
    sy, sx, sh = 1 + 0.12 * f, 1 - 0.05 * f, 0.18 * (j - 0.5)
    # מקור → מקור: x' = bx + sx(x-bx) + sh(by-y) + dx (ראש הלהבה נוטה); y' = by + sy(y-by) + dy
    A = np.array([[sx, -sh, bx - sx * bx + sh * by + dx], [0, sy, by - sy * by + dy], [0, 0, 1]], np.float64)
    tx, ty, tz, roll = cam
    s = W.z0 * (1 + tz * d)
    c, si = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    Rm = np.array([[c * s, -si * s], [si * s, c * s]])
    t = np.array([W.cx, W.cy]) - Rm @ np.array([W.cx, W.cy]) + np.array([tx * d, ty * d])
    P = np.array([[Rm[0, 0], Rm[0, 1], t[0]], [Rm[1, 0], Rm[1, 1], t[1]], [0, 0, 1]])
    return (P @ A)[:2].astype(np.float32), s


def flame_count(img8, centers, radius, amin, zone=None):
    """מספר הלהבות (רכיבי fire_mask ששטחם ≥ amin) שנוגעים באחד העיגולים (centers, radius) או במסכה zone – כל רכיב פעם אחת."""
    fm = fire_mask(img8.astype(np.float32) / 255 if img8.dtype == np.uint8 else img8)
    fm = cv2.morphologyEx((fm > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(np.float32)  # להבה אחת שנקרעה לשניים
    comps, lab = _fire_components(fm, max(3, int(amin)))
    h, w = fm.shape
    yy, xx = np.ogrid[:h, :w]
    zone = np.zeros((h, w), bool) if zone is None else zone.copy()
    for cx, cy in centers: zone |= (xx - cx) ** 2 + (yy - cy) ** 2 <= radius * radius
    return len({i for i, s_, c_ in comps if zone[lab == i].any()})


def hole_ratio(col, R_dst, ring_px):
    """|בהירות האזור שמולא − בהירות הטבעת שסביבו| / בהירות הטבעת (בפריים הפלט, האזור אחרי עיוות המצלמה)."""
    Rb = R_dst > 0.5
    if Rb.sum() < 4: return 0.0
    ring = cv2.dilate(Rb.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ring_px + 1,) * 2)).astype(bool) & ~Rb
    v = col.mean(axis=2) if col.ndim == 3 else col
    mr = float(v[ring].mean()) if ring.any() else 0.0
    return abs(float(v[Rb].mean()) - mr) / max(mr, 1e-3)


RED_MAX = 0.002     # שבר מן הפריים: אדום רווי חדש שהאפקטים הוסיפו מעבר לזה – FAIL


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


def shake_amt_(fx):
    return 1.0 if 'shake' in fx else 0.0


class FlameProbe:
    """T-827 (הממציא, לילה לט): מדידת הלהבה המצוירת של כל אבוקה – כפי ש-fx fire מהבהב אותה.
    fn(ts) – חיזוי (במרחב המקור) של תזוזת מרכז הכובד של אור הלהבה ושל עוצמתה בפריים ts: אותו שדה רעש (noise_field
    בזמן ts·2.2, קנה 40) באותם קואורדינטות פלט (המצלמה ברגע זה), אותה נוסחת הכפלה ואותה רוויה (≤1).
    measure_out – מדידה עצמאית בפלט האמיתי (אחרי ה-fire): מרכז הכובד של הבהירות בחלון הלהבה מול הפריים שלפני ה-fire."""
    def __init__(self, img, fm, disp, pts, w, h, fps, dur, move, amp, shake, seed, subframes, r_frac=0.03):
        self.w, self.h, self.fps, self.move, self.amp, self.shake, self.seed, self.sub = w, h, fps, move, amp, shake, seed, subframes
        self.N = int(round(dur * fps)); self.Wp = Warper(w, h)
        lum = np.clip(img, 0, 1).max(axis=2)
        self.r = max(8.0, r_frac * w); self.fl = []
        n, lab, st, cen = cv2.connectedComponentsWithStats((fm > 0.3).astype(np.uint8))
        for (x, y) in pts:
            best, bd = None, 1e9
            for i in range(1, n):
                if st[i, 4] < 6: continue
                d_ = math.hypot(cen[i][0] - x, cen[i][1] - y)
                if d_ < bd: best, bd = i, d_
            if best is None or bd > 2.0 * self.r:
                self.fl.append(None); continue
            ys, xs = np.nonzero(lab == best)
            wg = (lum[ys, xs] * fm[ys, xs]).astype(np.float64)
            self.fl.append(dict(xs=xs.astype(np.float32), ys=ys.astype(np.float32), wg=wg, lum=lum[ys, xs].astype(np.float64),
                                mv=fm[ys, xs].astype(np.float64), d=disp[ys, xs].astype(np.float32),
                                x=float(x), y=float(y), dp=float(np.median(disp[ys, xs])),
                                c0=float((wg * xs).sum() / max(wg.sum(), 1e-9)), sw=float(max(wg.sum(), 1e-9))))
        self._nf = {}

    def any(self):
        return any(f is not None for f in self.fl)

    def cam(self, ts):
        f = ts * self.fps
        t = (f + (self.sub - 0.5) / self.sub - 0.5) / max(self.N - 1, 1)
        return cam_at(self.move, min(max(t, 0), 1), self.amp, self.shake, self.seed, self.w)

    def nf(self, ts):
        k = round(float(ts), 5)
        if k not in self._nf:
            if len(self._nf) > 8: self._nf.clear()
            self._nf[k] = noise_field(self.h, self.w, ts * 2.2, self.seed, scale=40)
        return self._nf[k]

    def fn(self, ts):
        if not self.any(): return [None] * len(self.fl)
        nf = self.nf(ts); cam = self.cam(ts); out = []
        for F in self.fl:
            if F is None: out.append(None); continue
            px, py = self.Wp.point(F['xs'], F['ys'], F['d'], cam)
            # לילה מז (סוכן ה): OpenCV 5 אוסר מפה ברוחב ≥ 32767 – מקפלים לשורות של 4096 ומחזירים לשורה אחת
            px_, py_ = px.reshape(-1).astype(np.float32), py.reshape(-1).astype(np.float32); n_ = px_.size; pad_ = (-n_) % 4096
            px_ = np.pad(px_, (0, pad_), mode='edge').reshape(-1, 4096); py_ = np.pad(py_, (0, pad_), mode='edge').reshape(-1, 4096)
            s_ = cv2.remap(nf, px_, py_, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1)[:n_].astype(np.float64)
            fl = 1 + 0.45 * (s_ - 0.5) * 2 * F['mv'] + 0.10 * math.sin(ts * 9.1) * F['mv']
            wv = np.minimum(F['lum'] * fl, 1.0) * F['mv']
            sw = max(float(wv.sum()), 1e-9)
            out.append((float((wv * F['xs']).sum() / sw) - F['c0'], sw / F['sw']))
        return out

    def measure_out(self, before, after, m, Wp, cam):
        """בפלט: לכל להבה – תזוזת מרכז הכובד (פיקסלי מקור) של הבהירות בחלון הלהבה, אחרי ה-fire מול לפניו."""
        out = []
        H, Wd = m.shape
        for F in self.fl:
            if F is None: out.append(None); continue
            cx, cy = Wp.point(F['x'], F['y'], F['dp'], cam)
            R = self.r * Wp.z0 * 1.3
            x0, x1 = int(max(0, cx - R)), int(min(Wd, cx + R + 1)); y0, y1 = int(max(0, cy - 1.6 * R)), int(min(H, cy + R + 1))
            if x1 - x0 < 3 or y1 - y0 < 3: out.append(None); continue
            mm = np.clip(m[y0:y1, x0:x1], 0, 1).astype(np.float64)
            if mm.sum() < 3: out.append(None); continue
            xx = np.arange(x0, x1, dtype=np.float64)[None, :]
            a = np.clip(after[y0:y1, x0:x1], 0, 1).max(axis=2) * mm; b = np.clip(before[y0:y1, x0:x1], 0, 1).max(axis=2) * mm
            if a.sum() < 1e-6 or b.sum() < 1e-6: out.append(None); continue
            out.append(float(((a * xx).sum() / a.sum() - (b * xx).sum() / b.sum()) / Wp.z0))
        return out


    def measure_I(self, before, after, m, Wp, cam):
        """T-852: בפלט – לכל להבה יחס הבהירות (סכום) בחלון הלהבה, אחרי ה-fire מול לפניו."""
        out = []
        H, Wd = m.shape
        for F in self.fl:
            if F is None: out.append(None); continue
            cx, cy = Wp.point(F['x'], F['y'], F['dp'], cam)
            R = self.r * Wp.z0 * 1.3
            x0, x1 = int(max(0, cx - R)), int(min(Wd, cx + R + 1)); y0, y1 = int(max(0, cy - 1.6 * R)), int(min(H, cy + R + 1))
            if x1 - x0 < 3 or y1 - y0 < 3: out.append(None); continue
            mm = np.clip(m[y0:y1, x0:x1], 0, 1).astype(np.float64)
            a = float((np.clip(after[y0:y1, x0:x1], 0, 1).max(axis=2) * mm).sum())
            b = float((np.clip(before[y0:y1, x0:x1], 0, 1).max(axis=2) * mm).sum())
            out.append(a / b if b > 1e-6 else None)
        return out


def flame_probe(img, fm, disp, pts, w, h, fps, dur, move, amp, shake, seed, subframes):
    return FlameProbe(img, fm, disp, pts, w, h, fps, dur, move, amp, shake, seed, subframes)


def render_shot(img, disp, out_frames, move='dolly_in', fx=(), dur=6.0, fps=25, amp=1.0, seed=1, layers_n=4,
                subframes=2, rays_src=None, emit=None, static=None, flames=None, flame_box=None, report=None,
                red_max=RED_MAX, lens=None, smoke_src=None, sharpen_max=SHARPEN_MAX, heat_amp=1.0, rain_density=1.0, firelight_amp=FIRELIGHT_AMP,
                firelight_src_max=FIRELIGHT_SRC_MAX, torches=None, torch_amp=TORCH_AMP, torch_draw=True, firelight_src=None,
                lamps_lit=None, lamps_ignite=(), lamps_glint=True, breath_boxes=None, breath_kmask=None, breath_amp=1.0,
                cloth_fire=0.0, cloth_inertia=0.0, cloth_fire_depth=True, cloth_gait=0.0, lamp_heads=None,
                shadow_amp=1.0, shadow_mode='mod', shadow_src='auto', shadow_boxes=None, shadow_kmask=None, shadow_flame=True,
                flame_sync=True, reflect_amp=None, fire_src=None):
    """T-1298: fire_src – מקורות אש ידניים [(x, y), ...] בפיקסלים; האוויר החם (cloth_fire) והצל (fire_shadow) – מן הקרובה לכל דמות.
    מחזיר גנרטור של פריימים (uint8 BGR). fx: fire, fire_soft (מנורה – הבהוב עדין), embers, rays, smoke, pillar (עמוד עשן ישר), dust, shake, grain.
    static (T-462): מסכה 0..1 – אזור שזז עם המצלמה כגוף קשיח ובלי שום אפקט. flames: מספר הנרות הנדרש בכל פריים
    (בתוך flame_box, או תיבת המסכה הקפואה). report: מילון שמתמלא בתוצאות הבדיקות (flames_bad, red_bad, red_max_seen).
    lens: מילון אפשרויות ל-film_lens.apply (ערפל אווירי, מיקוד, הילה) – ראה tools/film_lens.py.
    T-477: fx 'smoke_column' – עמוד עשן ישר מעל אש המערכה (smoke_src=(x,y) בפיקסלים, או אוטומטי ממסכת האש);
    rep['smoke_tilt_max'] – הנטייה המרבית (מעלות). T-474: rep['sharpen_max_seen'] – יחס החדות באזור המוגן מול מקורו.
    T-489 (לילה כד): fx 'heat' – אוויר רועד מעל אש המערכה ובתוך עמוד העשן (heat_amp); rep['heat_below_fire_max'],
    rep['heat_protect_max'] (פיקסלי עיוות – חייבים 0), rep['heat_px_max']. T-487: fx 'rain' (rain_density);
    rep['rain_fire_ratio_min'] (≥ 0.97), rep['rain_protect_max'] (= 0). 'pillar' הוא כינוי ל-'smoke_column' (T-485).
    T-534 (לילה כה): fx 'firelight' – אור האש מאיר את הסביבה לפי עומק, עם צל רך והבהוב לכל מקור (firelight_amp);
    rep['firelight_sources'], rep['firelight_expo_max'], rep['firelight_protect_hf'], rep['firelight_px_max'].
    T-535 (סוכן א, לילה כו): firelight_src_max – מספר מקורות האור המרבי (1 = המערכה בלבד, תמיד א,ד "מהלך לאור המערכה").
    T-537 (הממציא, לילה כו): torches – רשימת מסלולים [(t,x,y,d|None),...] או dict(path=..., rel=...) – אבוקות נעות
    (torch_amp, torch_draw – לצייר את הלהבה כשאינה מוסתרת); rep['torch_track_err_max'], rep['torch_protect_ratio'],
    rep['torch_frames_visible'], rep['torch_amp']. T-542 (לילה כז): torch dict עם follow=True – הלהבה המצוירת נגזרת ונעה
    (rep['torch_follow'], rep['torch_flames_ref'], rep['torch_flames_bad'], rep['torch_hole_max']); steps – זמני צעדים לדוח."""
    h, w = img.shape[:2]
    rep = report if report is not None else {}
    fx = list(fx)
    pillar_alias = 'pillar' in fx
    if pillar_alias:                 # T-485 (לילה כד): גרסה אחת לעמוד העשן – עם בדיקת נטייה ותנועה עם המצלמה
        fx = [x for x in fx if x != 'pillar'] + ([] if 'smoke_column' in fx else ['smoke_column'])
    rep.update(flames_bad=[], red_bad=[], red_max_seen=0.0, frames=0, flames_expected=flames,
               sharpen_bad=[], sharpen_max_seen=0.0)
    follow = []                      # T-542: הלהבות שנגזרות מן התמונה ונעות עם המסלול
    fm0 = img_pre_follow = None      # T-920: מסכת האש והתמונה לפני גזירת האבוקות – לאיתור מקורות האור (firelight)
    if torches and any(isinstance(tq, dict) and tq.get('follow') for tq in torches):
        fm0 = fire_mask(img); img_pre_follow = img.copy()
        rep.update(torch_follow=[], torch_follow_missing=0, torch_flames_bad=[], torch_hole_max=0.0, torch_hole_n=0)
        for i_, tq in enumerate(torches):
            if not (isinstance(tq, dict) and tq.get('follow')): continue
            x_, y_, d_ = torch_at(tq['path'], 0.0, w, h, disp)
            img, sp = extract_flame(img, fm0, x_, y_); img = img.astype(np.float32)
            if sp is None:
                rep['torch_follow_missing'] += 1; continue
            sp.update(i=i_, x0=x_, y0=y_, d=d_)
            follow.append(sp)
            rep['torch_follow'].append(dict(i=i_, box=sp['box'], area=sp['area'], size=sp['size']))
    for tq in (torches or []):
        if isinstance(tq, dict) and tq.get('steps'): rep.setdefault('torch_steps', []).append(tq['steps'])
    fm = fire_mask(img) if ({'fire', 'fire_soft', 'embers', 'rays', 'pillar', 'smoke_column', 'heat', 'rain', 'firelight'} & set(fx)) else np.zeros((h, w), np.float32)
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
    lamps = None
    if 'lamps7' in fx:               # T-664 (לילה לב): כל אחד משבעת הנרות מהבהב לעצמו – בתוך המנורה המוגנת
        import lamps7 as _l7
        lbox = flame_box
        if lbox is None and static.max() > 0.5:
            ys_, xs_ = np.nonzero(static > 0.5); lbox = (xs_.min(), ys_.min(), xs_.max() + 1, ys_.max() + 1)
        if lbox is None: lbox = detect_menorah(img)
        lamps = _l7.find_flames(img, lbox) if lbox is not None else []
        need = flames or 7
        if lamp_heads is not None:   # T-759 (לילה לו): ראשי הקנים – ידני (רשימת (x,y)) או 'auto' (לפי הגביעים)
            heads_ = lamp_heads
            if isinstance(heads_, str):
                heads_ = _l7.find_heads_by_cups(img, lbox, need, y_hint=float(np.mean([L['base'] for L in lamps])) if lamps else None) \
                    if lbox is not None else []
            rep['lamps7_heads'] = [[round(x_, 1), round(y_, 1)] for x_, y_ in heads_]
            if len(heads_) == need and not isinstance(lamp_heads, str):
                # תיבת חיפוש הלהבות – סביב ראשי הקנים בלבד (לא הכהן או בגדיו הלבנים שבתוך האזור המוגן)
                lamps = _l7.flames_at_heads(img, heads_)
            rep['lamps7_found_flames'] = len(lamps)
            if len(heads_) == need:
                lamps = _l7.merge_heads(lamps, heads_, h, img)
                rep['lamps7_src_dark'] = [j_ for j_, L in enumerate(lamps) if L.get('src_dark')]
            else:
                rep['lamps7_heads_bad'] = 'נמצאו %d ראשי קנים ולא %d' % (len(heads_), need)
        rep.update(lamps7_n=len(lamps), lamps7_need=need, lamps7_gain_min=9.0, lamps7_peak_min=9.0, lamps7_low=[],
                   lamps7_box=[int(v) for v in lbox] if lbox is not None else None)
        if len(lamps) != need:
            rep['lamps7_low'].append((-1, 'נמצאו %d להבות ולא %d' % (len(lamps), need)))
        l7_fl = _l7.LampFlicker(len(lamps), seed)
        l7_d = [float(disp[int(min(max(L['base'], 0), h - 1)), int(min(max(L['cx'], 0), w - 1))]) for L in lamps]
        l7_series = []
        if not flames: flames, flame_box = need, lbox
        # T-692 (לילה לג): מצב הטבה – אילו נרות דולקים ומתי נדלקים מחדש; T-693: ברק על הזהב ובקרקע
        l7_sched = _l7.LitSchedule(_l7.parse_lit(lamps_lit, len(lamps)), lamps_ignite or ()) if lamps else None
        l7_glint = []
        rep.update(lamps7_lit=lamps_lit or '1' * len(lamps), lamps7_ignite=list(lamps_ignite or ()), lamps7_count_bad=[],
                   lamps7_merge_bad=[], lamps7_glint_corr_min=None, lamps7_count_stage='pre_lens' if lens else 'out')
        l7_floor = float(lbox[3]) if lbox is not None else None
    fl_maps = []
    if 'firelight' in fx:            # T-534: מפות האור – בחלל המקור, נעות עם המצלמה כשכבות (ערוצים נוספים)
        if firelight_src:
            fl_src = [dict(s_) for s_ in firelight_src][:int(firelight_src_max)]; rep['firelight_from'] = 'model'
        else:
            if follow and fm0 is not None:
                # T-920 (הממציא, לילה מג): האבוקות נגזרו מן התמונה (torch_follow) – במסכה שאחרי הגזירה נשארו רק
                # השתקפויותיהן ברצפה הרטובה (K15: 3 "מקורות" ב-y≈624–671, כולם השתקפויות), ומבחן "יש להבה מעליו"
                # של T-878 אינו מוצא את הלהבה. לכן המקורות נמצאים בתמונה שלפני הגזירה – שם הלהבה וההשתקפות יחד.
                fl_src = firelight_sources(fm0, img_pre_follow, disp, max_n=int(firelight_src_max)); rep['firelight_from'] = 'color_pre_follow'
            else:
                fl_src = firelight_sources(fm, img, disp, max_n=int(firelight_src_max)); rep['firelight_from'] = 'color'
        fl_maps = firelight_maps(disp, fl_src, fm)
        firelight_amp, fl_pred = firelight_autolimit(img, fl_maps, firelight_amp) if fl_maps else (firelight_amp, 0.0)
        rep['firelight_amp'] = round(firelight_amp, 4)
        rep.update(firelight_sources=[dict(x=round(s_['x'], 1), y=round(s_['y'], 1), d=round(s_['d'], 3), rel=round(s_['rel'], 3))
                                      for s_ in fl_src], firelight_expo_max=0.0, firelight_protect_hf=0.0, firelight_px_max=0.0)
    # T-542: אזור המילוי של כל להבה נגזרת – ערוץ נוסף שעובר את אותו עיוות שכבות (כדי למדוד "חור" בדיוק במקומו בפלט)
    br_maps = []                     # T-743: נשימה ותנועת בד לכהנים (tools/cloth_breath.py) – ערוצים שעוברים עם המצלמה
    if 'breath' in fx and breath_boxes:
        import cloth_breath as _cb
        cf_push = None
        if cloth_fire > 0:           # T-745: אוויר חם מן המערכה – רק בעזרה (יש 'fire'; לא בהיכל עם fire_soft/lamps7 בלבד)
            if 'fire' not in fx:
                rep['cloth_fire_skipped'] = 'אין fire בשוט (היכל/נר) – בלי אוויר חם'
            else:
                cf_info = {}         # T-764: מרחק תלת-ממדי – לפי מפת העומק (אלא אם cloth_fire_depth=False)
                if fire_src:         # T-1298: מקורות ידניים – כל דמות נדחפת מן האש הקרובה אליה
                    cf_push, cf_near = _cb.fire_push_src(breath_boxes, fire_src, (h, w), disp=disp if cloth_fire_depth else None, info=cf_info)
                    cf_c = None
                    rep.update(fire_src=[[round(float(v_), 1) for v_ in s_] for s_ in fire_src], cloth_fire_nearest=cf_near,
                               cloth_fire_dist=cf_info.get('dist'))
                else:
                    fm_cf = fm if float(fm.sum()) > 20 else fire_mask(img)
                    cf_push, cf_c = _cb.fire_push(breath_boxes, fm_cf, disp=disp if cloth_fire_depth else None, info=cf_info)
                if cloth_fire_depth:
                    rep.update(cloth_fire_push_2d=cf_info.get('push_2d'), cloth_fire_fig_disp=cf_info.get('fig_disp'),
                               cloth_fire_fire_disp=cf_info.get('fire_disp'))
                rep.update(cloth_fire=cloth_fire, cloth_fire_push=[round(p_, 3) for p_ in cf_push],
                           cloth_fire_center=[round(c_, 1) for c_ in cf_c] if cf_c else None, cloth_fire_corr=None)
                if not any(abs(p_) > 0.05 for p_ in cf_push): cf_push = None; rep['cloth_fire_skipped'] = 'האש רחוקה מן הכהנים'
        br_maps = list(_cb.source_maps((h, w), breath_boxes, breath_kmask, push=cf_push))
        rep.update(breath_figures=len(breath_boxes), breath_px_max=0.0, breath_head_deform=0.0, breath_feet_px=0.0,
                   breath_amp=breath_amp)
        cf_acc = None
        cin = _cb.CamInertia(fps, w) if cloth_inertia > 0 else None
        if cin is not None: rep.update(cloth_inertia=cloth_inertia, cloth_lag_max=0.0)
        gait_series = []
        if cloth_gait > 0: rep.update(cloth_gait=cloth_gait, cloth_gait_peak_hz=None)
    fl_probe = None                  # T-827
    sh_st, uv_maps = None, []        # T-784 (לילה לו): צל הכהנים זז עם להבות האש (tools/fire_shadow.py) – במרחב המקור
    if 'fire_shadow' in fx:
        import fire_shadow as _fs
        use_torch = bool(torches) and shadow_src in ('auto', 'torch')
        if use_torch and breath_boxes:      # T-787 (לילה לז): הצל מן האבוקות הנעות – כיוון ואורך בכל פריים
            tqs_ = [tq if isinstance(tq, dict) else dict(path=tq) for tq in torches]
            def _tfn(ts_, _t=tqs_):
                return [torch_at(tq['path'], ts_, w, h, disp)[:2] for tq in _t]
            g_hzs = [float(tq.get('gait_hz', 0.0) or 0.0) for tq in tqs_]; g_hz = max(g_hzs + [0.0])
            fls_ = [tq['floor'] * h if tq.get('floor') is not None else None for tq in tqs_]   # T-807: אבוקות על מוטות
            sh_ex_ = (shadow_boxes, shadow_kmask) if shadow_boxes else None      # T-825: הטלה – צל בלבד
            sh_st = _fs.setup_torch(breath_boxes, breath_kmask, (h, w), _tfn, shadow_amp, g_hz, floors=fls_, extra=sh_ex_)
            if sh_st is None:
                rep['shadow_skipped'] = 'לא נמצאו אבוקות או דמויות'
            else:
                Xs, Ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
                uv_maps = [Xs, Ys]
                rep.update(shadow_src='torch', shadow_lit_figs=len(sh_st['lit_figs']),
                           shadow_carriers={str(k): v for k, v in sh_st['carrier'].items()},
                           shadow_anchor_px=round(_fs.anchor_px(sh_st, 0.0, seed), 2), shadow_on_figure=0.0,
                           shadow_live=0.0, shadow_mode=shadow_mode, shadow_amp=shadow_amp, shadow_away_min=1.0,
                           shadow_away_n=0, shadow_gait_hz=None, shadow_gait_need=[round(v_, 3) for v_ in g_hzs] if g_hz > 0 else None,
                           shadow_poles=sum(1 for v_ in fls_ if v_ is not None))
                fl_probe = None              # T-827: הצל נוטה עם הלהבה המצוירת (רק כשה-fire מצייר את הבהוב הלהבות שבתמונה)
                if shadow_flame and 'fire' in fx and float(fm.sum()) > 20:
                    fl_probe = flame_probe(img, fm, disp, [p_[:2] for p_ in _tfn(0.0)], w, h, fps, dur, move, amp, shake_amt_(fx), seed, subframes)
                    srcs_ = _fs.attach_flame(sh_st, fl_probe.fn, dur) if fl_probe.any() else None
                    rep['shadow_flame_src'] = srcs_ or ['gen'] * len(tqs_)
                    if not any(v_ == 'drawn' for v_ in rep['shadow_flame_src']): fl_probe = None
                    else: rep.update(shadow_flame_corr=None, shadow_flame_corr_gen=None)
                    fl_ser = {}
                if sh_ex_:                       # T-825
                    oth_ = _fs.other_figs(sh_st)
                    rep.update(shadow_other_figs=len(oth_), shadow_other_lit=sum(1 for g_ in oth_ if g_ in sh_st['lit_figs']))
                if rep['shadow_poles'] >= 2:     # T-807: כל כהן – צל מכל אבוקה (צל כפול)
                    nd_, nl_, cs_ = _fs.double_shadows(sh_st, 0.0, seed)
                    rep.update(shadow_double_figs=nd_, shadow_double_need=nl_, shadow_double_counts=cs_)
                    if sh_ex_:                   # T-825: הטלה – שני צלים, אחד מכל אבוקה
                        lit_ = sh_st['lit_figs']
                        rep['shadow_other_double'] = [cs_[lit_.index(g_)] for g_ in _fs.other_figs(sh_st) if g_ in lit_]
                sh_sum = None; sh_sq = None; sh_n = 0; sh_mean_abs = []; sh_gait = [[] for _ in tqs_]
        elif 'fire' not in fx:
            rep['shadow_skipped'] = 'אין fire בשוט (היכל/נר) – בלי צל אש'
        elif not breath_boxes:
            rep['shadow_skipped'] = 'אין תיבות כהנים (--protect kohanim)'
        else:
            if fire_src:             # T-1298: מקורות ידניים – כל דמות מטילה צל מן האש הקרובה אליה
                sh_st = _fs.setup_src(breath_boxes, breath_kmask, fire_src, (h, w), shadow_amp,
                                      extra=(shadow_boxes, shadow_kmask) if shadow_boxes else None,
                                      disp=disp if cloth_fire_depth else None)
            else:
                fm_sh = fm if float(fm.sum()) > 20 else fire_mask(img)
                sh_st = _fs.setup(breath_boxes, breath_kmask, fm_sh, (h, w), shadow_amp,
                                  extra=(shadow_boxes, shadow_kmask) if shadow_boxes else None)
            if sh_st is None:
                rep['shadow_skipped'] = 'לא נמצאו אש או דמויות'
            else:
                Xs, Ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
                uv_maps = [Xs, Ys]   # קואורדינטות המקור – עוברות עם המצלמה, כך שהצל "דבוק" לרצפה
                rep.update(shadow_dir=_fs.shadow_dir(sh_st), shadow_fire=[round(v_, 1) for v_ in sh_st['fire']],
                           shadow_anchor_px=round(_fs.anchor_px(sh_st, 0.0, seed), 2), shadow_on_figure=0.0,
                           shadow_live=0.0, shadow_mode=shadow_mode, shadow_amp=shadow_amp)
                if sh_st.get('fires'):   # T-1298
                    rep.update(fire_src=[[round(float(v_), 1) for v_ in s_] for s_ in sh_st['fires']],
                               shadow_fire_nearest=[g_['src'] for g_ in sh_st['figs']],
                               shadow_fire_boxes=[list(g_['box']) for g_ in sh_st['figs']],
                               shadow_away_src_min=round(min(fire_src_away(g_['dir'], g_['feet'], sh_st['fires'][g_['src']])
                                                             for g_ in sh_st['figs']), 3))
                sh_sum = None; sh_sq = None; sh_n = 0; sh_mean_abs = []
    # T-852/T-853 (הממציא, לילה מ): להבה, אור והשתקפות – מהבהבים כאחד (tools/flame_sync.py)
    fsync, refl = None, []
    if flame_sync and 'fire' in fx and 'fire_soft' not in fx and float(fm.sum()) > 20:
        import flame_sync as _fsy
        fs_src_ = fl_src if (fl_maps and not follow) else firelight_sources(fm, img, disp, max_n=int(firelight_src_max))   # T-920: עם torch_follow – כמו קודם (הבדיקה על התמונה שאחרי הגזירה)
        if fs_src_:
            fs_pts_ = [(s_['x'], s_['y']) for s_ in fs_src_]
            fs_probe = flame_probe(img, fm, disp, fs_pts_, w, h, fps, dur, move, amp, shake_amt_(fx), seed, subframes)
            if fs_probe.any():
                fsync = _fsy.FlameSync(fs_probe.fn, dur, len(fs_pts_))
                if not fsync.any(): fsync = None
            if fsync is not None:
                rep['flame_sync_src'] = fsync.src()
                ra_ = _fsy.REFLECT_AMP if reflect_amp is None else float(reflect_amp)
                if ra_ > 0 and any(not (isinstance(tq, dict) and tq.get('pole')) for tq in (torches or [])):
                    rep['reflect_skipped'] = 'אבוקה נעה – ההשתקפות שלה זזה איתה (לא בכלי זה)'; ra_ = 0.0
                if ra_ > 0:
                    floors_ = []
                    for (px_, py_) in fs_pts_:          # בסיס המוט (T-807) – אם יש אבוקה על מוט בעמודה של הלהבה
                        fy_ = None
                        for tq in (torches or []):
                            if isinstance(tq, dict) and tq.get('floor') is not None:
                                tx_, ty_ = torch_at(tq['path'], 0.0, w, h, disp)[:2]
                                if abs(tx_ - px_) < 0.04 * w and abs(ty_ - py_) < 0.08 * h: fy_ = tq['floor'] * h
                        floors_.append(fy_)
                    if any(v_ is not None for v_ in floors_):   # יש מוטות: השתקפות רק מתחת ללהבות שעל מוטות (לא כתם אור על עמוד)
                        fl_r_ = [F_ if floors_[i_] is not None else None for i_, F_ in enumerate(fs_probe.fl)]
                    else: fl_r_ = fs_probe.fl
                    refl = [(i_, R_) for i_, R_ in _fsy.reflection_masks(img, fm, fl_r_, floors_) if i_ in fsync.stats]
                    if float(static.max()) > 0.01:       # לא על אזור מוגן (כהנים, מנורה)
                        kz_ = 1 - np.clip(cv2.dilate(static, np.ones((9, 9), np.uint8)) * 1.5, 0, 1)
                        refl = [(i_, R_ * kz_) for i_, R_ in refl if float((R_ * kz_ > 0.3).sum()) >= _fsy.REFLECT_MIN_PX]
                    rep.update(reflect_amp=ra_, reflect_strips=[dict(i=i_, px=int((R_ > 0.3).sum())) for i_, R_ in refl],
                               reflect_outside_max=0.0, reflect_corr=None)
                fs_ser = dict(I={}, ring={}, gen={}, refl={})
    layers = build_layers(img, disp, layers_n, extra=np.dstack([fm, static, disp] + fl_maps + [sp['R'].astype(np.float32) for sp in follow]
                                                              + br_maps + uv_maps + [R_ for _, R_ in refl]))
    rf_ch = 6 + len(fl_maps) + len(follow) + len(br_maps) + len(uv_maps)
    for k_, sp in enumerate(follow): sp['ch'] = 6 + len(fl_maps) + k_
    br_ch = 6 + len(fl_maps) + len(follow)
    W = Warper(w, h)
    mts = []
    # T-807: אבוקות על מוטות בלבד – הלהבות כבר בתמונה ו-firelight מאיר מהן; אור נוסף מן המסלול היה מכפיל את האור (ו"שופך"
    # אותו על הכהן הסמוך למוט). לכן כאן הן משמשות לצל בלבד. בשילוב עם אבוקה ביד – כולן מאירות (שמירת סדר האינדקסים).
    if torches and all(isinstance(tq, dict) and tq.get('pole') for tq in torches):
        rep['torch_light'] = 'pole_shadow_only'
    elif torches:                    # T-537: אבוקות נעות
        for i_, tq in enumerate(torches):
            tq = tq if isinstance(tq, dict) else dict(path=tq)
            mts.append(MovingTorch(tq['path'], w, h, disp, fps, rel=float(tq.get('rel', 1.0)), seed=seed + i_))
        torch_amp, t_pred = torch_autolimit(img, disp, mts, torch_amp, fps, dur)
        rep.update(torch_amp=round(torch_amp, 4), torch_pred=round(t_pred, 4), torch_track_err_max=0.0, torch_track_n=0,
                   torch_protect_ratio=0.0, torch_frames_visible=0, torch_path_px=[])
        rep.setdefault('firelight_expo_max', 0.0); rep.setdefault('firelight_px_max', 0.0)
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
    col_src = None
    if 'smoke_column' in fx:
        if smoke_src is not None:
            sx, sy = smoke_src; col_src = (sx, sy, float(disp[int(min(max(sy, 0), h - 1)), int(min(max(sx, 0), w - 1))]))
        else:
            col_src = smoke_source(fm, disp)
        if col_src is None:
            rep['smoke_column'] = 'אין אש במסכה – העמוד לא נוצר (אפשר --smoke_src)'
        else:
            n_, lab_, st_, _ = cv2.connectedComponentsWithStats((fm > 0.5).astype(np.uint8))
            fw = float(st_[1 + int(np.argmax(st_[1:, 4])), 2]) if n_ > 1 else 0.02 * w
            col_w = float(np.clip(0.22 * fw, 0.008 * w, 0.04 * w))
            rep['smoke_column'] = dict(x=round(col_src[0], 1), y=round(col_src[1], 1), width=round(col_w, 1))
            if pillar_alias: rep['pillar'] = dict(x=round(col_src[0] / w, 3), top=round(col_src[1] / h, 3), alias='smoke_column')
            if rep.get('cloth_fire_push') and breath_boxes and not rep.get('cloth_fire_skipped'):   # T-765: אין רוח שסותרת את העמוד
                import cloth_breath as _cbw
                rep['smoke_wind'] = _cbw.smoke_wind(rep['cloth_fire_push'], breath_boxes, col_src[0])
        rep['smoke_tilt_max'] = 0.0
    hs = None
    if 'heat' in fx:
        hs = HeatShimmer(w, h, dur, seed, heat_amp)
        rep.update(heat_below_fire_max=0.0, heat_protect_max=0.0, heat_px_max=0.0, heat_frames=0)
    rain = Rain(w, h, seed, rain_density) if 'rain' in fx else None
    if rain is not None: rep.update(rain_fire_ratio_min=1.0, rain_protect_max=0.0, rain_drops=rain.n)
    acc_a, acc_ax = None, []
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
        if br_maps:                  # T-743: הדמות נושמת והבד זז – לפני כל האפקטים (הם חלים על הדמות שכבר זזה)
            fg_ = np.clip(acc[..., br_ch], 0, 1); vv_ = acc[..., br_ch + 1] / np.maximum(fg_, 1e-3)
            ph_ = acc[..., br_ch + 2] / np.maximum(fg_, 1e-3); fh_ = acc[..., br_ch + 3] / np.maximum(fg_, 1e-3)
            pu_ = np.clip(acc[..., br_ch + 4] / np.maximum(fg_, 1e-3), -1, 1) if len(br_maps) > 4 else None
            lag_ = cin.step(cam[0]) if cin is not None else 0.0
            if cin is not None: rep['cloth_lag_max'] = max(rep['cloth_lag_max'], abs(lag_))
            bdx, bdy, _ = _cb.displacement(fg_, vv_, ph_, fh_, ts, breath_amp, seed, fire=pu_, fire_amp=cloth_fire,
                                           lag=lag_, lag_amp=cloth_inertia, gait=cloth_gait)
            if cloth_gait > 0:       # T-766: סדרת הנדנוד בשוליים – לבדיקת הקצב
                gait_series.append(_cb.hem_dx_mean(bdx, fg_, vv_, ph_))
                if len(gait_series) >= 8: rep['cloth_gait_peak_hz'] = round(_cb.peak_hz(gait_series, fps), 3)
            if pu_ is not None:
                cf_acc = _cb.fire_corr_accum(cf_acc, bdx, fg_, vv_, pu_); rep['cloth_fire_corr'] = _cb.fire_corr(cf_acc)
            col = _cb.apply(np.ascontiguousarray(col), bdx, bdy)
            k_st = _cb.apply(np.ascontiguousarray(k_st[..., 0]), bdx, bdy)[..., None]
            px_, hd_, ft_ = _cb.measure(bdx, bdy, fg_, vv_, ph_)
            rep['breath_px_max'] = max(rep['breath_px_max'], px_)
            rep['breath_head_deform'] = max(rep['breath_head_deform'], hd_)
            rep['breath_feet_px'] = max(rep['breath_feet_px'], ft_)
        if sh_st is not None:        # T-784: הצל זז עם הלהבה – שדה כפל במרחב המקור, נדגם דרך קואורדינטות המקור אחרי המצלמה
            uch_ = br_ch + len(br_maps)
            mul_src, d_src = _fs.delta(sh_st, ts, dur, seed, shadow_mode)
            mul_ = cv2.remap(mul_src, acc[..., uch_], acc[..., uch_ + 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            col = col * mul_[..., None]
            fsel_ = sh_st['figm'] > 0.5
            rep['shadow_on_figure'] = max(rep['shadow_on_figure'], float(np.abs(d_src[fsel_]).max()) if fsel_.any() else 0.0)
            sm_ = cv2.resize(d_src, (w // 8, h // 8), interpolation=cv2.INTER_AREA).astype(np.float64)
            sh_sum = sm_ if sh_sum is None else sh_sum + sm_; sh_sq = sm_ * sm_ if sh_sq is None else sh_sq + sm_ * sm_; sh_n += 1
            sh_mean_abs.append(float(np.abs(d_src).mean()))
            if sh_st.get('torch_fn') is not None:          # T-787: הצל הולך הרחק מן האבוקה; אורכו בקצב הצעד
                for li_, ser_ in enumerate(sh_gait): ser_.append(_fs.gait_len(sh_st, li_))
                if f % 3 == 0:
                    c_, n_ = _fs.away_cos(sh_st, ts, seed)
                    if n_: rep['shadow_away_min'] = round(min(rep['shadow_away_min'], c_), 3); rep['shadow_away_n'] += n_
                    rep['shadow_anchor_px'] = max(rep['shadow_anchor_px'], round(_fs.anchor_px(sh_st, ts, seed), 2))
                if len(sh_gait[0]) >= 8:
                    import cloth_breath as _cbp
                    rep['shadow_gait_hz'] = [round(_cbp.peak_hz(ser_, fps), 3) if ser_ and any(ser_[0]) else None for ser_ in sh_gait]
            if sh_n >= 3:
                var_ = sh_sq / sh_n - (sh_sum / sh_n) ** 2
                rep['shadow_live'] = round(float(np.sqrt(np.maximum(var_, 0)).max()), 4)
                rep['shadow_mean_abs'] = round(float(np.abs(sh_sum / sh_n).max()), 4) if shadow_mode == 'mod' else None
        base = col.copy()
        light = None
        if 'fire' in fx or 'fire_soft' in fx:
            nf = noise_field(h, w, ts * 2.2, seed, scale=40)
            if 'fire_soft' in fx:   # T-460: נרות המנורה – הבהוב עדין שלעולם אינו מכבה נר (רצפה 0.9)
                fl = np.maximum(1 + 0.10 * (nf - 0.5) * 2 * m + 0.03 * math.sin(ts * 9.1) * m, 0.9)
            else:
                fl = 1 + 0.45 * (nf - 0.5) * 2 * m + 0.10 * math.sin(ts * 9.1) * m
            if refl:                 # T-853: רעש האש אינו חל על פס ההשתקפות – הפס מהבהב עם הלהבה שמעליו
                rw_tot = np.clip(sum(acc[..., rf_ch + k_] for k_ in range(len(refl))), 0, 1)
                fl = 1 + (fl - 1) * (1 - rw_tot)
            col = col * fl[..., None]
            glow = cv2.GaussianBlur(m, (0, 0), 35) * (0.85 + 0.25 * math.sin(ts * 5.3) + 0.15 * (nf.mean() - 0.5))
            col = col + glow[..., None] * np.array([0.05, 0.16, 0.34], np.float32)
            if fsync is not None and 'fire_soft' not in fx:   # T-852: עוצמת הלהבה כפי שצוירה בפלט
                fI_ = fs_probe.measure_I(base, col, m, W, cam)
                for li_, v_ in enumerate(fI_):
                    if v_ is not None and li_ in fsync.stats: fs_ser['I'].setdefault(li_, []).append((f, v_))
                if refl:             # T-853: הפס מוכפל ב-(1 + amp·f) וזז עם הלהבה
                    pre_r = col
                    for k_, (li_, _) in enumerate(refl):
                        ob_ = fsync.obs(ts, li_)
                        if ob_ is None: continue
                        col = _fsy.apply_reflection(col, np.clip(acc[..., rf_ch + k_], 0, 1), ob_[0], ob_[2] * W.z0, ra_)
                    out_ = rw_tot < _fsy.OUTSIDE_EPS
                    if out_.any():
                        rep['reflect_outside_max'] = max(rep['reflect_outside_max'], float(np.abs(col - pre_r)[out_].max()))
            if fl_probe is not None and 'fire_soft' not in fx:   # T-827: נטיית הלהבה כפי שצוירה בפלט מול נטיית הצל
                lts_ = _fs.torch_lights(sh_st, ts, seed)
                for li_, dxm_ in enumerate(fl_probe.measure_out(base, col, m, W, cam)):
                    if dxm_ is None or lts_[li_]['src'] != 'drawn': continue
                    j_ = firelight_flicker(ts, 11 + li_, seed)[1]
                    fl_ser.setdefault(li_, []).append((dxm_, lts_[li_]['sway'], 2 * j_ - 1))
                cs_ = [_fs.flame_corr([a_ for a_, _, _ in v_], [b_ for _, b_, _ in v_]) for v_ in fl_ser.values()]
                cg_ = [_fs.flame_corr([a_ for a_, _, _ in v_], [c_ for _, _, c_ in v_]) for v_ in fl_ser.values()]
                if cs_ and all(c_ is not None for c_ in cs_):
                    rep['shadow_flame_corr'] = round(min(cs_), 3); rep['shadow_flame_corr_all'] = [round(c_, 3) for c_ in cs_]
                    rep['shadow_flame_corr_gen'] = [round(c_, 3) if c_ is not None else None for c_ in cg_]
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
        if col_src is not None:      # T-477: עמוד העשן – ישר, נע עם המצלמה כגוף המזבח, המרקם עולה בלבד
            pb = W.point(col_src[0], col_src[1], col_src[2], cam)
            pt = W.point(col_src[0], -0.25 * h, col_src[2], cam)
            a, axis = smoke_column_alpha(w, h, pb, pt, ts, seed, width=col_w * W.z0)
            # הנטייה נמדדת על ממוצע ה-alpha לאורך הזמן (במרקם של פריים בודד מרכז-הכובד רועד; הציר הוא מה שנמדד)
            acc_a = a if acc_a is None else acc_a + a; acc_ax.append(axis)
            rep['smoke_tilt_max'] = smoke_tilt(acc_a, tuple(np.mean(acc_ax, axis=0)))
            tt = np.clip((pb[1] - np.arange(h, dtype=np.float32)) / max(pb[1] - pt[1], 1), 0, 1)[:, None, None]
            warm = np.array([0.42, 0.62, 0.95], np.float32); grey = np.array([0.80, 0.82, 0.86], np.float32)
            sc = (warm * np.exp(-tt * 5) + grey * (1 - np.exp(-tt * 5))) * (0.55 + 0.45 * np.clip(col.mean(axis=2, keepdims=True) * 2, 0, 1))
            a = (a * 0.55)[..., None]
            col = col * (1 - a) + sc * a
            smoke_a_now = a[..., 0]
        else:
            smoke_a_now = None
        if hs is not None:           # T-489: אוויר רועד – רק מעל אש גדולה ובתוך העשן; 0 מתחת לאש ובאזור המוגן
            reg, ybot = heat_region(m, smoke_a_now)
            zone = protect_zone(k_st[..., 0], hs.A)
            dxh, dyh = hs.field(ts, reg, zone)
            mag = np.hypot(dxh, dyh)
            if ybot is not None and ybot + 1 < h:
                rep['heat_below_fire_max'] = max(rep['heat_below_fire_max'], float(mag[ybot + 1:].max()))
            if zone.any(): rep['heat_protect_max'] = max(rep['heat_protect_max'], float(mag[zone].max()))
            rep['heat_px_max'] = max(rep['heat_px_max'], float(mag.max()))
            if float(mag.max()) > 0: rep['heat_frames'] += 1
            col = hs.apply(col, dxh, dyh)
        if rain is not None:         # T-487: גשם שאינו מכבה – מוסיף אור בלבד; לא באזור המוגן
            rl = rain.layer(ts, fps, dwarp, W, cam)
            zone_r = protect_zone(k_st[..., 0], 2)
            rl[zone_r] = 0
            rep['rain_protect_max'] = max(rep['rain_protect_max'], float(rl[zone_r].max()) if zone_r.any() else 0.0)
            glint = cv2.GaussianBlur(col, (0, 0), 25) * 2.2 + 0.06
            fsel = m > 0.5
            pre = float(col[fsel].mean()) if fsel.any() else None
            col = col + rl[..., None] * glint
            if pre:
                rep['rain_fire_ratio_min'] = min(rep['rain_fire_ratio_min'], float(col[fsel].mean()) / pre)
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
        if lamps:                    # T-664: שלהבת לכל נר – אחרי ההקפאה (המנורה עצמה קשיחה; רק הלהבות וההילה חיות)
            l7_scr = _l7.to_screen(lamps, W, cam, l7_d)
            l7_a = [l7_sched.frac(j_, ts) for j_ in range(len(lamps))]
            if lamps_glint:          # T-693: ברק כל נר על הזהב שלו ופס בקרקע – לפני הלהבה (הלהבה עצמה אינה "מוזהבת")
                fy_ = None
                if l7_floor is not None:
                    _, fy_ = W.point(float(np.mean([L['cx'] for L in lamps])), l7_floor, float(np.mean(l7_d)), cam)
                col, gl_ = _l7.apply_glints(col, l7_scr, l7_fl, ts, lit=l7_a, floor_y=fy_)
                l7_glint.append(gl_)
            col, l7_info = _l7.apply_lamps(col, l7_scr, l7_fl, ts, lit=l7_a)
            l7_series.append([g_ for g_, _ in l7_info])
            for j_, (g_, pr_) in enumerate(l7_info):
                if pr_ is None: continue                     # נר כבוי/נדלק – "לא כבה" אינו חל עליו (T-692)
                rep['lamps7_gain_min'] = min(rep['lamps7_gain_min'], round(g_, 4))
                rep['lamps7_peak_min'] = min(rep['lamps7_peak_min'], round(pr_, 4))
                if g_ < _l7.FLOOR - 1e-6 or pr_ < _l7.FLOOR - 0.02: rep['lamps7_low'].append((f, j_, round(g_, 3), round(pr_, 3)))
            if len(l7_series) > 1: rep['lamps7_corr_max'] = round(_l7.max_corr(l7_series), 3)
            if len(l7_glint) > 4:    # T-693: ברק הנר עוקב אחרי ההבהוב שלו (רק נרות שדלקו כל השוט)
                gs_, ls_ = np.array(l7_glint), np.array(l7_series)
                cs_ = []
                for j_ in range(len(lamps)):
                    if l7_sched.lit[j_] and gs_[:, j_].std() > 1e-6 and ls_[:, j_].std() > 1e-6:
                        cs_.append(float(np.corrcoef(gs_[:, j_], ls_[:, j_])[0, 1]))
                if cs_: rep['lamps7_glint_corr_min'] = round(min(cs_), 3)
            col_l7 = col.copy()
        if fl_maps:                  # T-534: אור האש על הקירות, הרצפה והכהנים – אחרי ההקפאה, כדי שגם הדמות תואר (רך בלבד)
            fd = firelight_delta([acc[..., 6 + i] for i in range(len(fl_maps))], ts, seed, firelight_amp,
                                 flick=fsync.flicker if fsync is not None else None)
            if k_st.max() > 0.01:
                kz = cv2.GaussianBlur(k_st[..., 0], (0, 0), 3)
                fd = fd * (1 - kz) + cv2.GaussianBlur(fd, (0, 0), 6) * FIRELIGHT_PROTECT_K * kz
                zsel = k_st[..., 0] > 0.5
                if zsel.any():
                    rep['firelight_protect_hf'] = max(rep['firelight_protect_hf'], float(np.abs(cv2.Laplacian(fd, cv2.CV_32F))[zsel].mean()))
            pre = float(col.mean())
            col = col * (1 + fd[..., None] * FIRELIGHT_TINT)
            rep['firelight_expo_max'] = max(rep['firelight_expo_max'], abs(float(col.mean()) / max(pre, 1e-4) - 1))
            rep['firelight_px_max'] = max(rep['firelight_px_max'], float(np.abs(fd).max()))
        if mts:                      # T-537: האבוקות הנעות – האור עוקב אחרי המסלול; על הכהן הנושא – רך בלבד
            tl = np.zeros((h, w), np.float32); vis_n = 0
            for i_, mt in enumerate(mts):
                L, p_, d_ = mt.field(f, ts, dwarp, W, cam, m)
                fl_, _ = firelight_flicker(ts, 11 + i_, seed)
                Li = L * (1 + 0.22 * fl_)
                inside = 0.1 * w <= p_[0] < 0.9 * w and 0.05 * h <= p_[1] < 0.95 * h   # ליד שולי הפריים הכתם נחתך
                # מאחורי עמוד/דמות האבוקה מוסתרת והאור יוצא רק מן הפתחים משני צדיה – המעקב נמדד רק כשהיא גלויה
                hidden = inside and float(dwarp[int(p_[1]), int(p_[0])]) > d_ + 0.04
                if hidden: rep['torch_hidden_frames'] = rep.get('torch_hidden_frames', 0) + 1
                if inside and not hidden and Li.max() > 0.05:
                    # המעקב (FAIL): מרכז שדה האור החופשי (אותו מסלול, מצלמה, שילוב מפות – בלי צל) מול האבוקה, לאורך התנועה (x).
                    # עם הצל – מידע בלבד: אבוקה ליד עמוד מאירה צד אחד, והמרכז זז אל הפתח (פיזיקלי, לא תקלה).
                    c_ = torch_light_centroid(mt.last_free, 0.9); cs_ = torch_light_centroid(Li, 0.85)
                    if c_ is not None:
                        rep['torch_track_err_max'] = max(rep['torch_track_err_max'], abs(c_[0] - p_[0]) / w)
                        rep['torch_track_dy_max'] = max(rep.get('torch_track_dy_max', 0.0), abs(c_[1] - p_[1]) / w)
                    if cs_ is not None:
                        rep['torch_track_shadow_max'] = max(rep.get('torch_track_shadow_max', 0.0), abs(cs_[0] - p_[0]) / w)
                        rep['torch_track_n'] += 1
                rep['torch_path_px'].append((f, i_, round(p_[0], 1), round(p_[1], 1)))
                tl += Li
            raw = tl
            if k_st.max() > 0.01:
                kz = np.clip(cv2.GaussianBlur(cv2.dilate(np.ascontiguousarray(k_st[..., 0]), np.ones((9, 9), np.uint8)), (0, 0), 3) * 1.3, 0, 1)
                soft = np.minimum(cv2.GaussianBlur(tl, (0, 0), 6) * FIRELIGHT_PROTECT_K, TORCH_PROTECT_GAIN / max(torch_amp, 1e-4))
                tl = tl * (1 - kz) + soft * kz
                zsel = k_st[..., 0] > 0.5
                if zsel.any() and float(raw[zsel].mean()) > 1e-3:
                    rep['torch_protect_ratio'] = max(rep['torch_protect_ratio'], float(tl[zsel].mean()) / float(raw[zsel].mean()))
                    rep['firelight_protect_hf'] = max(rep.get('firelight_protect_hf', 0.0),
                                                      float(np.abs(cv2.Laplacian(tl * torch_amp, cv2.CV_32F))[zsel].mean()))
            pre = float(col.mean())
            lum_l = cv2.GaussianBlur(col.mean(axis=2), (0, 0), 3)[..., None]
            col = col * (1 + torch_amp * tl[..., None] * FIRELIGHT_TINT) + (TORCH_LIFT * torch_amp / TORCH_AMP) * tl[..., None] * FIRELIGHT_TINT * np.clip(0.3 + lum_l, 0, 1)
            fl_info = []; col_nf = col.copy() if follow else None
            for sp in follow:            # T-542: הלהבה עצמה במיקום הנוכחי – מודבקת כ"עודף אור" עם הבהוב, מוסתרת מאחורי עצם קרוב
                x_, y_, d_ = torch_at(mts[sp['i']].path, ts, w, h, disp)
                f_, j_ = firelight_flicker(ts, 7 + sp['i'], seed)
                M_, s_ = flame_affine(sp, x_ - sp['x0'], y_ - sp['y0'], sp['d'], cam, W, f_, j_)
                ex = cv2.warpAffine(sp['excess'], M_, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
                Fw = cv2.warpAffine(sp['F'], M_, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
                aw = cv2.warpAffine(sp['a'], M_, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
                vis = cv2.GaussianBlur((dwarp <= sp['d'] + 0.04).astype(np.float32), (0, 0), 1.0)
                av = (aw * vis)[..., None]; fk = 0.95 + 0.10 * f_
                col = col * (1 - av) + Fw * vis[..., None] * fk + ex * vis[..., None] * (0.9 + 0.2 * f_)
                ex = np.maximum(ex, Fw)
                M0, _ = flame_affine(sp, 0.0, 0.0, sp['d'], cam, W, 0.0, 0.5)
                pc = M_ @ np.array([sp['cx'], sp['cy'], 1.0]); po = M0 @ np.array([sp['cx'], sp['cy'], 1.0])
                Rd = acc[..., sp['ch']]
                seen = float((vis * (ex.max(axis=2) > 0.05)).sum()) / max(float((ex.max(axis=2) > 0.05).sum()), 1.0)
                if seen > 0.5: vis_n += 1
                fl_info.append((sp, s_, (float(pc[0]), float(pc[1])), (float(po[0]), float(po[1])), Rd, seen > 0.5))
            if torch_draw:
                for i_, mt in enumerate(mts):
                    if any(sp['i'] == i_ for sp in follow): continue
                    x_, y_, d_ = torch_at(mt.path, ts, w, h, disp)
                    p_ = W.point(x_, y_, d_, cam)
                    if mt.draw(col, p_, d_, dwarp, ts, i_): vis_n += 1
            if vis_n: rep['torch_frames_visible'] += 1
            rep['torch_n_maps'] = sum(mt.n_maps for mt in mts); rep['torch_n_exact'] = sum(mt.n_exact for mt in mts)
            rep['firelight_expo_max'] = max(rep['firelight_expo_max'], abs(float(col.mean()) / max(pre, 1e-4) - 1))
            rep['firelight_px_max'] = max(rep['firelight_px_max'], float(tl.max() * torch_amp))
        col_pl = col.copy() if follow else None    # T-542: הספירה – אחרי ההדבקה ולפני העדשה (הילה/ערפל מורידים רוויה – לא כפילות)
        if lens:                     # T-470: העדשה והאוויר חלים על כל הפריים (גם על המנורה – בלי "חלון"); המיקוד לא מטשטש אותה
            import film_lens
            col = film_lens.apply(col, dwarp, ts, dur, lens, seed=seed, static=k_st[..., 0])
        if k_st.max() > 0.5:         # T-474: אף אפקט לא "מחדד" את האזור המוגן (כהנים: פנים לא מזוהות) מעבר למקורו
            sr = hf_energy(col, k_st[..., 0]) / max(hf_energy(base, k_st[..., 0]), 1e-6)
            rep['sharpen_max_seen'] = max(rep['sharpen_max_seen'], sr)
            if sr > sharpen_max: rep['sharpen_bad'].append((f, round(sr, 3)))
        col = col * vig
        if gain is None:     # T-459: שמירת החשיפה של המקור – מקדם קבוע מן הפריים הראשון (בלי "נשימת" חשיפה)
            gain = float(np.clip(src_mean / max(float(col.mean()), 1e-4), 1.0, 1.6))
        col = col * gain
        if fsync is not None:        # T-852/T-853: בפלט (לפני הגרעין) – הטבעת שבה אור הלהבה שולט, ופס ההשתקפות
            b_ = base * vig * gain
            rt_ = np.clip(sum(acc[..., rf_ch + k_] for k_ in range(len(refl))), 0, 1) if refl else np.zeros((h, w), np.float32)
            if fl_maps and f % 2 == 0:
                Lp_ = [0.5 * (acc[..., 6 + 2 * i_] + acc[..., 7 + 2 * i_]) for i_ in range(len(fl_maps) // 2)]
                for i_, mk_ in enumerate(_fsy.ring_masks(Lp_, m, rt_, k_st[..., 0])):
                    if i_ not in fsync.stats: continue
                    r_ = _fsy.region_ratio(col, b_, mk_)
                    if r_ is not None:
                        fs_ser['ring'].setdefault(i_, []).append((f, r_)); fs_ser['gen'].setdefault(i_, []).append((f, firelight_flicker(ts, i_, seed)[0]))
            for k_, (li_, _) in enumerate(refl):
                r_ = _fsy.region_ratio(col, b_, np.clip(acc[..., rf_ch + k_], 0, 1) ** 2)
                if r_ is not None: fs_ser['refl'].setdefault(li_, []).append((f, r_))
            def _cr(ser_, tag_):
                cs_ = {}
                for i_, v_ in ser_.items():
                    Id_ = dict(fs_ser['I'].get(i_, []))
                    pr_ = [(Id_[f_], x_) for f_, x_ in v_ if f_ in Id_]
                    if len(pr_) >= 8:
                        c_ = _fsy.corr([a_ for a_, _ in pr_], [b2_ for _, b2_ in pr_])
                        if c_ is not None: cs_[i_] = round(c_, 3)
                return cs_
            if f % 5 == 4 or f == N - 1:
                c1_ = _cr(fs_ser['ring'], 'ring'); c0_ = _cr(fs_ser['gen'], 'gen'); c2_ = _cr(fs_ser['refl'], 'refl')
                if c1_: rep.update(firelight_flame_corr=min(c1_.values()), firelight_flame_corr_all=c1_, firelight_flame_corr_gen=c0_)
                if c2_: rep.update(reflect_corr=min(c2_.values()), reflect_corr_all=c2_)
        g = rng.normal(0, 0.018, (h // 2, w // 2)).astype(np.float32)
        pre_grain = col
        col = col + cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)[..., None] * (0.4 + 0.6 * (1 - col.mean(axis=2, keepdims=True)))
        # T-720 (לילה לד): גרעין חיבורי מעלה את הרוויה של ארגמן כהה (הורדה שווה בכל הערוצים) – לא "אדום חדש" מן הגרעין
        import film_lens as _fl
        col, _ = _fl.red_guard(col, pre_grain)
        out8 = np.clip(col * 255, 0, 255).astype(np.uint8)
        # T-464: אין דם – אדום רווי חדש שהאפקטים הוסיפו (מול אותו פריים בלי אפקטים)
        rg = red_growth(np.clip(base * vig * gain * 255, 0, 255).astype(np.uint8), out8)
        rep['red_max_seen'] = max(rep['red_max_seen'], rg)
        if rg > red_max: rep['red_bad'].append((f, round(rg, 5)))
        if follow and mts:           # T-542: מספר הלהבות בסביבת המסלול קבוע; אין "חור" במקום המקורי כשהלהבה רחוקה ממנו
            # הצפי: הלהבות הקבועות באותה סביבה (פריים בלי ההדבקה – אבוקות אחרות שהמסלול עובר לידן) + הלהבות הנעות הגלויות
            cen = []; rad = 0.0; amin = 1e9
            for sp, s_, pc, po, Rd, sn in fl_info:
                cen += [pc, po]; rad = max(rad, 1.2 * sp['size'] * s_); amin = min(amin, 0.15 * sp['area'] * s_ * s_)
            pl8 = np.clip(col_pl * gain * 255, 0, 255).astype(np.uint8)   # בלי וינייטה: בשולי הפריים היא מורידה את הלהבה מתחת לסף הצבע
            nfl = flame_count(pl8, cen, rad, amin)
            nbig = flame_count(pl8, cen, rad, amin * 2.5)   # להבה כפולה אמיתית בגודל הלהבה; פירור קטן (הבהוב, עשן מואר) – לא
            n_bg = flame_count(np.clip(col_nf * gain * 255, 0, 255).astype(np.uint8), cen, rad, amin)
            exp_ = n_bg + sum(1 for x_ in fl_info if x_[5])
            fm_bg = None; n_merge = 0
            for sp, s_, pc, po, Rd, sn in fl_info:   # להבה נעה שנוגעת ברכיב חם קבוע (להבה אחרת, עשן מואר) – מתמזגים לאחד (לא חסר)
                if sn:
                    if fm_bg is None: fm_bg = fire_mask(np.clip(col_nf * gain, 0, 1)) > 0.5
                    yy_, xx_ = np.ogrid[:h, :w]
                    if fm_bg[(xx_ - pc[0]) ** 2 + (yy_ - pc[1]) ** 2 <= (0.8 * sp['size'] * s_) ** 2].any(): n_merge += 1
            ok_ = exp_ - n_merge <= nfl and nbig <= exp_
            rep['torch_flames_ref'] = rep.get('torch_flames_ref') or len(fl_info)
            if not ok_: rep['torch_flames_bad'].append((f, nfl, exp_))
            # החור נמדד על הפריים אחרי עיוות המצלמה ולפני האפקטים (base): שדה האור של האבוקה משתנה בכוונה בין האזור לטבעת
            # (צל, מרחק) – כך נמדד המילוי עצמו, כמו שהיה נראה גם בתמונה בלי להבה. אור האבוקה חל על שניהם באותה מידה.
            o32 = base * vig * gain
            for sp, s_, pc, po, Rd, sn in fl_info:
                if math.hypot(pc[0] - po[0], pc[1] - po[1]) > 1.5 * sp['size'] * s_:
                    # "רוח": להבה שנשארה במקום המקורי (במסכת המילוי אחרי העיוות) כשהלהבה הנעה כבר רחוקה ממנו
                    ng = flame_count(pl8, [], 0, amin, zone=Rd > 0.5)
                    if ng: rep['torch_flames_bad'].append((f, 'ghost', ng)); rep['torch_ghost_frames'] = rep.get('torch_ghost_frames', 0) + 1
                    hr = hole_ratio(o32, Rd, max(3, int(round(0.15 * sp['size'] * s_))))
                    rep['torch_hole_out_max'] = max(rep.get('torch_hole_out_max', 0.0),          # מידע: בפלט, כולל אור האבוקה
                                                    hole_ratio(out8.astype(np.float32) / 255, Rd, max(3, int(round(0.15 * sp['size'] * s_)))))
                    rep['torch_hole_max'] = max(rep['torch_hole_max'], hr); rep['torch_hole_n'] += 1
        # T-462: 7 נרות בכל פריים
        if lamps:                    # T-692/T-694: הספירה – מספר הדולקים ברגע זה, לפני העדשה; ובפלט – אין שני נרות שהתמזגו
            for L in l7_scr:         # T-759: בסיס הנר שכבוי במקור – אחרי הוויניטה והחשיפה (gain) כמו הפלט
                if L.get('dark_ref') is not None:
                    L['dark_ref'] = L['dark_ref'] * gain * float(vig[int(min(max(L['base'], 0), h - 1)), int(min(max(L['cx'], 0), w - 1)), 0])
            # T-988 (לילה מה): סופרים רק כשכל נר מיושב כמעט לגמרי (0.03) – נר שנדלק מחברו ב-90% מגובה הלהבה עדיין עמום מסף 0.85 (פריים 65 ב-v26)
            if l7_sched.settled(ts, tol=0.03):
                need_ = l7_sched.count(ts)
                c8_ = np.clip(col_l7 * 255, 0, 255).astype(np.uint8) if lens else out8
                lm_ = [l7_sched.frac(j_, ts) >= 0.5 for j_ in range(len(lamps))]
                ig_ = [j_ for j_ in range(len(lamps)) if 0 < l7_sched.frac(j_, ts) < 0.5]   # נר שהחל להידלק
                if need_ == len(lamps):
                    if k_st.max() > 0.5:
                        ys, xs = np.nonzero(k_st[..., 0] > 0.5); bx_ = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
                    else: bx_ = flame_box
                    nb = count_lamps(c8_, bx_)
                else:                # חלק כבויים: ספירה לפי עמודות הנרות (lamp_clusters אינו יודע היכן היו הכבויים)
                    nb, db_ = _l7.lit_count_screen(c8_, l7_scr, lm_, ignore=ig_)
                    if db_: rep['lamps7_count_bad'].append((f, 'כבוי זוהר', db_))
                if nb != need_: rep['lamps7_count_bad'].append((f, nb, need_))
                sn_, db2_ = _l7.lit_count_screen(out8, l7_scr, lm_, thr_rel=0.6, ignore=ig_)
                if sn_ != need_ or db2_: rep['lamps7_merge_bad'].append((f, sn_, need_, db2_))
        elif flames and k_st.max() > 0.5:
            ys, xs = np.nonzero(k_st[..., 0] > 0.5)
            nb = count_lamps(out8, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
            if nb != flames: rep['flames_bad'].append((f, nb))
        elif flames and flame_box is not None:
            nb = count_lamps(out8, flame_box)
            if nb != flames: rep['flames_bad'].append((f, nb))
        rep['frames'] += 1
        yield out8


def parse_fire_src(spec, w, h):
    """T-1298: '--fire_src x,y[;x,y]' → [(x, y), ...] בפיקסלים. ערכים 0..1 – שבר מן הרוחב/הגובה (כמו --smoke_src);
    ערך מעל 1 – פיקסלים. שגיאה (ValueError) על זוג חסר, על ערך שאינו מספר ועל נקודה מחוץ לתמונה."""
    out = []
    for part in (spec or '').split(';'):
        part = part.strip()
        if not part: continue
        vals = part.split(',')
        if len(vals) != 2: raise ValueError('--fire_src: צריך x,y – התקבל "%s"' % part)
        try: x, y = float(vals[0]), float(vals[1])
        except ValueError: raise ValueError('--fire_src: "%s" אינו זוג מספרים' % part)
        if not (math.isfinite(x) and math.isfinite(y)) or x < 0 or y < 0: raise ValueError('--fire_src: "%s" – ערך שלילי או לא סופי' % part)
        if x <= 1.0 and y <= 1.0: x, y = x * w, y * h
        if x > w or y > h: raise ValueError('--fire_src: "%s" מחוץ לתמונה (%dx%d)' % (part, w, h))
        out.append((x, y))
    if not out: raise ValueError('--fire_src: לא ניתן אף מקור')
    return out


def fire_src_away(direction, feet, src):
    """T-1298: קוסינוס בין כיוון הצל של דמות לבין הכיוון "הרחק מן האש" (מן המקור אל כפות הרגליים). 1 = בדיוק הרחק."""
    dx, dy = feet[0] - src[0], feet[1] - src[1]
    n = math.hypot(dx, dy) + 1e-9
    return float((direction[0] * dx + direction[1] * dy) / n)


def fire_src_check(rep, boxes=None):
    """T-1298: בדיקות הדוח של --fire_src; מחזיר רשימת כשלים (ריקה = עבר).
    1. כל דמות שנדחפת (|push| > 0.05) – נדחפת הרחק מן האש הקרובה אליה (הסימן לפי מקומה ביחס לאותה אש).
    2. הצל של כל דמות פונה הרחק מן האש הקרובה אליה (קוסינוס ≥ 0.99).
    3. האוויר החם והצל בחרו לאותה דמות אותה אש."""
    fails = []
    srcs = rep.get('fire_src')
    if not srcs: return fails
    near, push = rep.get('cloth_fire_nearest'), rep.get('cloth_fire_push')
    if near and push and boxes:
        for i, (b, n_, p_) in enumerate(zip(boxes, near, push)):
            if n_ is None or abs(p_) <= 0.05: continue
            side = 0.5 * (b[0] + b[2]) - srcs[n_][0]
            if abs(side) > 1.0 and (p_ > 0) != (side > 0):
                fails.append('דמות %d נדחפת אל האש הקרובה אליה (מקור %d) ולא הרחק ממנה (T-1298)' % (i, n_))
    if rep.get('shadow_away_src_min') is not None and rep['shadow_away_src_min'] < 0.99:
        fails.append('צל שאינו פונה הרחק מן האש הקרובה (קוסינוס %.3f; T-1298)' % rep['shadow_away_src_min'])
    sn, sb = rep.get('shadow_fire_nearest'), rep.get('shadow_fire_boxes')
    if near and sn and sb and boxes:
        for i, b in enumerate(boxes):
            for n2, b2 in zip(sn, sb):
                if all(abs(float(u) - float(v)) <= 1.0 for u, v in zip(b, b2)) and near[i] is not None and n2 != near[i]:
                    fails.append('דמות %d: האוויר החם מן המקור %d והצל מן המקור %d (T-1298)' % (i, near[i], n2))
    return fails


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


def _set_torch_look(scale, reflect, handle):
    """T-581: מראה הלהבה המצוירת (קנה מידה, השתקפות ברצפה, מקל) – משתני המודול שבהם משתמש MovingTorch.draw."""
    global TORCH_SCALE, TORCH_REFLECT, TORCH_HANDLE
    TORCH_SCALE, TORCH_REFLECT, TORCH_HANDLE = float(scale), float(reflect), bool(handle)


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
    ap.add_argument('--lamps_lit', default=None, help='T-692 מצב הטבה: 7 ספרות משמאל לימין במסך, 1 = דולק (למשל 0000011)')
    ap.add_argument('--lamps_ignite', default=None, help='T-692 זמני ההדלקה מחדש של הכבויים, משמאל לימין (שניות, בפסיקים)')
    ap.add_argument('--lamps_noglint', action='store_true', help='T-693 בלי ברק הנרות על הזהב ועל הרצפה')
    ap.add_argument('--report', default=None, help='כתיבת דוח הבדיקות ל-json')
    ap.add_argument('--cloth_fire', type=float, default=0.0, help='T-745 שולי הבגד נוטים הרחק מן האש (אוויר חם; רק עם fire – בעזרה). 1.0 = מלא')
    ap.add_argument('--lamp_heads', default=None,
                    help='T-759 ראשי שבעת הקנים: "x1,..,x7@y" או "x:y,..." (שברים או פיקסלים), או auto – לפי הגביעים; להדלקת נר שכבוי במקור')
    ap.add_argument('--shadow_amp', type=float, default=1.0, help='T-784 עוצמת הצל החי (--fx fire_shadow; 1.0 = רגיל)')
    ap.add_argument('--shadow_src', default='auto', choices=('auto', 'fire', 'torch'),
                    help='T-787 מקור הצל החי: auto – האבוקות הנעות אם יש --torch_path, אחרת האש; fire / torch – בכפייה')
    ap.add_argument('--shadow_mode', default='mod', choices=('mod', 'cast'),
                    help='T-784 mod – רק תנודת הצל סביב הממוצע (ברירת מחדל: בלי צל כפול); cast – גם צל ממוצע (תמונה בלי צל)')
    ap.add_argument('--cloth_fire_flat', action='store_true', help='T-764 האוויר החם לפי מרחק דו-ממדי בלבד (בלי מפת העומק – כמו T-745)')
    ap.add_argument('--cloth_gait', type=float, default=0.0,
                    help='T-766 בד בהליכה: קצב הצעדים בהרץ (≈1.7; 0 – עומד). עם --torch_path walk=... – ברירת המחדל קצב ההליכה שלו')
    ap.add_argument('--cloth_inertia', type=float, default=0.0, help='T-745 אינרציה של הבד כשהמצלמה נעצרת (0 – בלי)')
    ap.add_argument('--breath_amp', type=float, default=1.0, help='T-743 עוצמת הנשימה ותנועת הבד (--fx breath; 0.5 בהיכל – בלי רוח)')
    # T-474 / T-477 (לילה כג)
    ap.add_argument('--kohanim_boxes', default=None,
                    help='תיבות ידניות לכהנים (במקום האיתור האוטומטי): "x0,y0,x1,y1;..." בשברים 0..1 של התמונה אחרי חיתוך 16:9')
    ap.add_argument('--shadow_boxes', default=None,
                    help='T-825 דמויות שאינן כהנים (הטלה) שמטילות צל חי בלבד – "x0,y0,x1,y1;..." (שברים); בלי נשימה ובלי הקפאה')
    ap.add_argument('--firelight_noflame', action='store_true', help='T-852 בלי סנכרון: אור האש והשתקפות הלהבה מן המחולל הישן')
    ap.add_argument('--reflect_amp', type=float, default=None, help='T-853 עוצמת הבהוב פס ההשתקפות ברצפה הרטובה (0 – בלי)')
    ap.add_argument('--shadow_noflame', action='store_true', help='T-827 בלי מדידת הלהבה המצוירת – ההבהוב מן המחולל (כמו לפני)')
    ap.add_argument('--kohanim_png', default=None, help='שמירת תמונת בקרה: מסכת הכהנים ואזורי הראש על התמונה')
    ap.add_argument('--smoke_src', default=None, help='T-477 מקור עמוד העשן x,y (שבר 0..1); ברירת מחדל – ראש אש המערכה')
    ap.add_argument('--sharpen_max', type=float, default=SHARPEN_MAX, help='T-474 יחס חדות מרבי באזור המוגן מול מקורו')
    # T-489 / T-487 (לילה כד)
    ap.add_argument('--heat_amp', type=float, default=1.0, help='T-489 עוצמת האוויר הרועד (1.0 = %.1f פיקסלים ב-1280)' % HEAT_PX)
    ap.add_argument('--rain_density', type=float, default=1.0, help='T-487 צפיפות הגשם (1.0 ≈ 1100 טיפות ב-1280×720)')
    ap.add_argument('--firelight_amp', type=float, default=FIRELIGHT_AMP, help='T-534 עוצמת אור האש המהבהב על הסביבה')
    ap.add_argument('--firelight_expo_max', type=float, default=FIRELIGHT_EXPO_MAX, help='T-534 סף השינוי בבהירות הממוצעת (FAIL)')
    # T-537 (לילה כו)
    ap.add_argument('--torch_path', action='append', default=[],
                    help='T-537 אבוקה נעה: "t:x:y[:d];t:x:y[:d];..." (t שניות, x,y שברי 0..1, d disparity רשות); אפשר כמה פעמים')
    ap.add_argument('--torch_amp', type=float, default=TORCH_AMP, help='T-537 עוצמת האבוקה הנעה')
    ap.add_argument('--torch_nodraw', action='store_true', help='T-537 בלי לצייר את הלהבה (רק האור – אבוקה מחוץ לפריים)')
    ap.add_argument('--torch_scale', type=float, default=TORCH_SCALE, help='T-581 קנה מידה ללהבה המצוירת (אבוקה קרובה)')
    ap.add_argument('--torch_reflect', type=float, default=TORCH_REFLECT, help='T-581 עוצמת השתקפות הלהבה ברצפה רטובה (0 – בלי)')
    ap.add_argument('--torch_handle', action='store_true', help='T-581 מקל כהה מתחת ללהבה – אבוקה ביד')
    ap.add_argument('--torch_track_max', type=float, default=TORCH_TRACK_MAX, help='T-537 סף מרחק מרכז האור מן האבוקה (שבר מן הרוחב)')
    ap.add_argument('--torch_follow', action='store_true',
                    help='T-542 הלהבה המצוירת בתמונה (הקרובה לנקודת ההתחלה) נגזרת, מקומה ממולא, והיא נעה עם המסלול')
    ap.add_argument('--torch_hole_max', type=float, default=FOLLOW_HOLE_MAX, help='T-542 סף "החור" במקום המקורי של הלהבה')
    ap.add_argument('--fire_src', default=None,
                    help='T-1298 מקורות אש ידניים "x,y[;x,y]" (שבר 0..1 מן התמונה, או פיקסלים): האוויר החם (--cloth_fire) והצל '
                         '(--fx fire_shadow) – מן האש הקרובה לכל דמות, במקום ממרכז מסכת האש')
    A = ap.parse_args(argv)
    fire_src = None
    if A.fire_src:
        try: fire_src = parse_fire_src(A.fire_src, A.w, A.h)
        except ValueError as e_: raise SystemExit('FAIL: %s' % e_)
        print('מקורות אש ידניים (T-1298): %s' % [(round(x_), round(y_)) for x_, y_ in fire_src])
    _set_torch_look(A.torch_scale, A.torch_reflect, A.torch_handle)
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
    kboxes = None
    if 'kohanim' in A.protect.split(','):
        if A.kohanim_boxes:
            kboxes = [tuple(int(round(float(t) * (A.w if j % 2 == 0 else A.h))) for j, t in enumerate(b.split(',')))
                      for b in A.kohanim_boxes.split(';') if b.strip()]
        else:
            kboxes = [b[:4] for b in detect_kohanim(img)]
        if kboxes:
            img = soften_heads(img, kboxes)
            km = kohanim_mask(img, kboxes)
            static = km if static is None else np.maximum(static, km)
        print('כהנים: %d דמויות מוגנות %s' % (len(kboxes), kboxes))
        if A.kohanim_png:
            vis = (img * 255).astype(np.uint8).copy()
            if kboxes:
                vis[km > 0.5] = (vis[km > 0.5] * 0.55 + np.array([60, 200, 60]) * 0.45).astype(np.uint8)
                for x0, y0, x1, y1 in head_boxes(kboxes): cv2.rectangle(vis, (x0, y0), (x1, y1), (0, 220, 255), 1)
            cv2.imwrite(A.kohanim_png, vis)
    sboxes, skm = None, None         # T-825: הטלה – צל בלבד (לא מוקפא, לא נושם)
    if A.shadow_boxes:
        sboxes = [tuple(int(round(float(t) * (A.w if j % 2 == 0 else A.h))) for j, t in enumerate(b.split(',')))
                  for b in A.shadow_boxes.split(';') if b.strip()]
        skm = kohanim_mask(img, sboxes)
        print('צל בלבד (T-825): %d דמויות %s' % (len(sboxes), sboxes))
    lens = None
    if A.lens:
        import film_lens
        lens = film_lens.parse(A.lens, A.focus, disp)
    rep = {}
    n = write_video(render_shot(img, disp, None, A.move, fx, A.dur, A.fps, A.amp, A.seed, A.layers, A.subframes, rs,
                                static=static, flames=flames, flame_box=None, report=rep, red_max=A.red_max, lens=lens,
                                smoke_src=(tuple(float(v) * d for v, d in zip(A.smoke_src.split(','), (A.w, A.h)))
                                           if A.smoke_src else None), sharpen_max=A.sharpen_max,
                                heat_amp=A.heat_amp, rain_density=A.rain_density, firelight_amp=A.firelight_amp,
                                torches=[dict(parse_torch_spec(s_, A.dur), follow=A.torch_follow) for s_ in A.torch_path] or None,
                                torch_amp=A.torch_amp,
                                torch_draw=not A.torch_nodraw, lamps_lit=A.lamps_lit,
                                lamps_ignite=[float(v) for v in A.lamps_ignite.split(',')] if A.lamps_ignite else (),
                                lamps_glint=not A.lamps_noglint,
                                breath_boxes=kboxes if ('breath' in fx or 'fire_shadow' in fx) else None,
                                breath_kmask=(km if kboxes else None) if ('breath' in fx or 'fire_shadow' in fx) else None, breath_amp=A.breath_amp,
                                cloth_fire=A.cloth_fire, cloth_inertia=A.cloth_inertia, cloth_fire_depth=not A.cloth_fire_flat,
                                shadow_amp=A.shadow_amp, shadow_mode=A.shadow_mode, shadow_src=A.shadow_src,
                                shadow_boxes=sboxes, shadow_kmask=skm, shadow_flame=not A.shadow_noflame,
                                flame_sync=not A.firelight_noflame, reflect_amp=A.reflect_amp, fire_src=fire_src,
                                lamp_heads=(A.lamp_heads if A.lamp_heads in (None, 'auto') else
                                            __import__('lamps7').parse_heads(A.lamp_heads, A.w, A.h)),
                                cloth_gait=A.cloth_gait or next((parse_torch_spec(s_, A.dur).get('gait_hz', 0.0)
                                                                 for s_ in A.torch_path if s_.strip().startswith('walk=')), 0.0)),
                    A.out, A.w, A.h, A.fps, A.lut)
    print('still_to_motion: %s → %s (%d פריימים, עומק %s, תנועה %s, אפקטים %s%s)' % (
        A.img, A.out, n, A.depth, A.move, ','.join(fx), (', עדשה ' + A.lens) if A.lens else ''))
    fails = []
    if rep.get('fire_src'):          # T-1298
        print('מקורות אש ידניים (T-1298): %s; האש הקרובה לכל דמות – אוויר חם %s, צל %s; הרחק מן האש (צל) %s' % (
            rep['fire_src'], rep.get('cloth_fire_nearest'), rep.get('shadow_fire_nearest'), rep.get('shadow_away_src_min')))
        fails += fire_src_check(rep, kboxes)
    elif fire_src:
        print('מקורות אש ידניים (T-1298): לא היו בשימוש (צריך --cloth_fire עם breath, או --fx fire_shadow, ו-fire בשוט)')
    if flames:
        print('נרות: נדרש %d, במקור %s, פריימים חריגים %d' % (flames, rep.get('flames_source'), len(rep['flames_bad'])))
        if rep['flames_bad']: fails.append('מספר הנרות אינו %d: %s' % (flames, rep['flames_bad'][:6]))
    if 'breath' in fx:               # T-743
        import cloth_breath as _cb
        if not rep.get('breath_figures'):
            fails.append('--fx breath בלי כהנים (צריך --protect kohanim או --kohanim_boxes)')
        else:
            print('נשימה ובד (T-743): %d דמויות, תזוזה מרבית %.2f פיקס\' (סף %.1f), עיוות בראש %.3f, רגליים %.2f' % (
                rep['breath_figures'], rep['breath_px_max'], _cb.BREATH_PX_MAX, rep['breath_head_deform'], rep['breath_feet_px']))
            if rep['breath_px_max'] > _cb.BREATH_PX_MAX: fails.append('תזוזת הנשימה/הבד גדולה מדי (T-743)')
            if rep['breath_head_deform'] > 0.15: fails.append('הראש מתעוות (T-743: הראש זז רק כגוף קשיח)')
            if rep['breath_feet_px'] > 0.3: fails.append('הרגליים זזות על הרצפה (T-743)')
            if A.cloth_fire > 0:     # T-745
                if rep.get('cloth_fire_skipped'):
                    print('אוויר חם (T-745): דולג – %s' % rep['cloth_fire_skipped'])
                else:
                    cc_ = rep.get('cloth_fire_corr')
                    need_ = _cb.fire_corr_need(rep.get('cloth_fire_push') or [])
                    rep['cloth_fire_corr_need'] = round(need_, 3)
                    print('אוויר חם (T-745): דחיפה לכל דמות %s, מרכז האש %s, מתאם "הרחק מן האש" %s (סף %.2f)' % (
                        rep.get('cloth_fire_push'), rep.get('cloth_fire_center'), None if cc_ is None else round(cc_, 3), need_))
                    if cc_ is None or cc_ < need_: fails.append('שולי הבגד אינם נוטים הרחק מן האש (T-745)')
            if A.cloth_inertia > 0:
                print('אינרציה (T-745): lag מרבי %.3f' % rep.get('cloth_lag_max', 0.0))
            if rep.get('cloth_gait'):    # T-766
                pk_ = rep.get('cloth_gait_peak_hz')
                print('בד בהליכה (T-766): קצב הצעדים %.2f הרץ, התדירות השלטת בשוליים %s' % (rep['cloth_gait'], pk_))
                if pk_ is None or abs(pk_ - rep['cloth_gait']) > _cb.GAIT_PEAK_TOL:
                    fails.append('הבד אינו מתנדנד בקצב הצעדים (T-766)')
            if rep.get('cloth_fire_push_2d') is not None and A.cloth_fire > 0 and not rep.get('cloth_fire_skipped'):
                print('אוויר חם לפי עומק (T-764): דו-ממדי %s → תלת-ממדי %s; disparity דמויות %s, אש %s' % (
                    rep['cloth_fire_push_2d'], rep.get('cloth_fire_push'), rep.get('cloth_fire_fig_disp'),
                    rep.get('cloth_fire_fire_disp')))
    if rep.get('smoke_wind'):        # T-765
        sw_ = rep['smoke_wind']
        import cloth_breath as _cbw
        print('עמוד העשן והבד (T-765): נדחפות אל העמוד %s, דעיכה הפוכה %s, רוח משותפת %.3f (סף %.2f, %d זוגות)' % (
            sw_['side_bad'], sw_['decay_bad'], sw_['wind'], _cbw.WIND_COMMON_MAX, sw_['pairs']))
        if not sw_['ok']: fails.append('הבד מראה רוח שסותרת את עמוד העשן שעולה ישר (T-765)')
    if 'fire_shadow' in fx:      # T-784
        import fire_shadow as _fs
        if rep.get('shadow_skipped'):
            print('צל חי (T-784): דולג – %s' % rep['shadow_skipped'])
        else:
            print('צל חי (T-784): כיוון %s, שורש הצל %.2f פ\' מן הרגליים (סף %.1f), על הדמות %.4f, חיות %.4f, ממוצע %s' % (
                rep.get('shadow_dir'), rep.get('shadow_anchor_px', 0), _fs.ANCHOR_MAX, rep.get('shadow_on_figure', 0),
                rep.get('shadow_live', 0), rep.get('shadow_mean_abs')))
            if rep.get('shadow_anchor_px', 0) > _fs.ANCHOR_MAX: fails.append('הצל אינו יוצא מכפות הרגליים (T-784)')
            if rep.get('shadow_on_figure', 0) > 1e-3: fails.append('הצל מחשיך את הכהן עצמו (T-784)')
            if rep.get('shadow_live', 0) < 0.002: fails.append('הצל אינו זז (T-784)')
            if rep.get('shadow_src') == 'torch':   # T-787
                print('צל האבוקה הנעה (T-787): דמויות מוארות %s, נושאים %s, הרחק מן האבוקה – קוסינוס מזערי %s (סף %.2f, %s בדיקות), '
                      'קצב אורך הצל %s הרץ (צעד %s, או חציו)' % (rep.get('shadow_lit_figs'), rep.get('shadow_carriers'), rep.get('shadow_away_min'),
                      _fs.AWAY_MIN, rep.get('shadow_away_n'), rep.get('shadow_gait_hz'), rep.get('shadow_gait_need')))
                if rep.get('shadow_away_n', 0) and rep.get('shadow_away_min', 1) < _fs.AWAY_MIN:
                    fails.append('הצל פונה אל האבוקה ולא הרחק ממנה (T-787)')
                if rep.get('shadow_poles', 0) >= 2:   # T-807
                    print('אבוקות על מוטות (T-807): %s אבוקות, דמויות עם צל כפול %s/%s (צלים לכל דמות %s)' % (
                        rep['shadow_poles'], rep.get('shadow_double_figs'), rep.get('shadow_double_need'), rep.get('shadow_double_counts')))
                    if rep.get('shadow_double_figs', 0) < rep.get('shadow_double_need', 0):
                        fails.append('לא כל כהן מטיל צל מכל אחת מן האבוקות שעל המוטות (T-807)')
                if rep.get('shadow_other_figs'):      # T-825
                    print('   צל דמות שאינה כהן (T-825): %s דמויות, מוארות %s, צלים %s' % (
                        rep['shadow_other_figs'], rep.get('shadow_other_lit'), rep.get('shadow_other_double')))
                    if rep.get('shadow_poles', 0) >= 2 and not all(c_ >= 2 for c_ in rep.get('shadow_other_double') or [0]):
                        fails.append('הטלה אינו מטיל צל מכל אבוקה (T-825)')
                if rep.get('shadow_flame_src'):       # T-827
                    print('   צל ↔ להבה מצוירת (T-827): מקור %s, מתאם %s (≥ %.2f; במחולל הישן %s)' % (
                        rep['shadow_flame_src'], rep.get('shadow_flame_corr_all'), _fs.FLAME_CORR_MIN, rep.get('shadow_flame_corr_gen')))
                    if 'drawn' in rep['shadow_flame_src'] and (rep.get('shadow_flame_corr') is None
                                                               or rep['shadow_flame_corr'] < _fs.FLAME_CORR_MIN):
                        fails.append('הצל אינו נוטה עם הלהבה המצוירת (T-827)')
                if rep.get('shadow_gait_need') and rep.get('shadow_gait_hz') and \
                        not all(_fs.gait_ok(p_, n_) for p_, n_ in zip(rep['shadow_gait_hz'], rep['shadow_gait_need'])):
                    fails.append('אורך הצל אינו בקצב הצעד (T-787)')
    if 'lamps7' in fx:               # T-664
        import lamps7 as _l7
        print('נרות חיים (lamps7): להבות %s/%s, בהירות מזערית %.3f (רצפה %.2f), שיא מזערי %.3f, מתאם בין נרות מרבי %s (סף %.2f)' % (
            rep.get('lamps7_n'), rep.get('lamps7_need'), rep.get('lamps7_gain_min', 0), _l7.FLOOR, rep.get('lamps7_peak_min', 0),
            rep.get('lamps7_corr_max'), _l7.CORR_MAX))
        if rep.get('lamps7_low'): fails.append('נר חסר/כבה (lamps7): %s' % rep['lamps7_low'][:6])
        print('הטבה/ברק (T-692/T-693): דולקים %s, הדלקות %s, ספירה (%s) חריגה %d, מיזוג בפלט %d, מתאם ברק-הבהוב מזערי %s (סף %.2f)' % (
            rep.get('lamps7_lit'), rep.get('lamps7_ignite'), rep.get('lamps7_count_stage'), len(rep.get('lamps7_count_bad', [])),
            len(rep.get('lamps7_merge_bad', [])), rep.get('lamps7_glint_corr_min'), _l7.GLINT_CORR_MIN))
        if rep.get('lamps7_count_bad'): fails.append('מספר הנרות הדולקים שגוי (T-692): %s' % rep['lamps7_count_bad'][:6])
        if rep.get('lamps7_merge_bad'): fails.append('נרות התמזגו/כבוי זוהר בפלט (T-694): %s' % rep['lamps7_merge_bad'][:6])
        gcm_ = rep.get('lamps7_glint_corr_min')
        if gcm_ is not None and gcm_ < _l7.GLINT_CORR_MIN: fails.append('ברק הזהב אינו עוקב אחרי הנר (מתאם %.2f)' % gcm_)
        if (rep.get('lamps7_corr_max') or 0) > _l7.CORR_MAX: fails.append('הבהוב הנרות אינו נר-נר (מתאם %.2f)' % rep['lamps7_corr_max'])
    print('אין דם: אדום רווי חדש מרבי %.4f%% (סף %.2f%%)' % (rep['red_max_seen'] * 100, A.red_max * 100))
    if rep['red_bad']: fails.append('אפקט הוסיף אדום רווי (נראה כדם) ב-%d פריימים' % len(rep['red_bad']))
    if static is not None:
        print('אזור מוגן: יחס חדות מרבי %.3f (סף %.2f)' % (rep['sharpen_max_seen'], A.sharpen_max))
        if rep['sharpen_bad']: fails.append('האזור המוגן (כהנים/מנורה) חודד ב-%d פריימים – פנים לא יחודדו' % len(rep['sharpen_bad']))
    if 'smoke_column' in fx or 'pillar' in fx:
        print('עמוד העשן: %s, נטייה מרבית %.2f° (סף %.1f°)' % (rep.get('smoke_column'), rep.get('smoke_tilt_max', 0), SMOKE_TILT_MAX))
        if rep.get('smoke_tilt_max', 0) > SMOKE_TILT_MAX: fails.append('עמוד העשן נוטה (%.1f°) – "ולא נצחה הרוח את עמוד העשן"' % rep['smoke_tilt_max'])
    if 'heat' in fx:
        print('אוויר רועד: עיוות מרבי %.2f פ\' (%d פריימים), מתחת לאש %.3f, באזור המוגן %.3f (חייבים 0)' % (
            rep['heat_px_max'], rep['heat_frames'], rep['heat_below_fire_max'], rep['heat_protect_max']))
        if rep['heat_below_fire_max'] > 0: fails.append('אוויר רועד מתחת לאש (%.3f פ\')' % rep['heat_below_fire_max'])
        if rep['heat_protect_max'] > 0: fails.append('אוויר רועד על האזור המוגן (%.3f פ\')' % rep['heat_protect_max'])
    if 'rain' in fx:
        print('גשם: %d טיפות, בהירות האש אחרי הגשם ≥ %.3f מן המקור (סף %.2f), טיפות באזור המוגן %.4f' % (
            rep['rain_drops'], rep['rain_fire_ratio_min'], RAIN_FIRE_MIN, rep['rain_protect_max']))
        if rep['rain_fire_ratio_min'] < RAIN_FIRE_MIN: fails.append('הגשם החליש את האש – "ולא כבו גשמים אש של עצי המערכה"')
        if rep['rain_protect_max'] > 0: fails.append('טיפות גשם על האזור המוגן')
    if 'firelight' in fx:
        print('אור אש: %d מקורות, עוצמה %.3f, שינוי מרבי %.3f, בהירות ממוצעת ±%.3f (סף %.2f), קצוות באזור המוגן %.4f (סף %.4f)' % (
            len(rep['firelight_sources']), rep.get('firelight_amp', 0), rep['firelight_px_max'], rep['firelight_expo_max'], A.firelight_expo_max,
            rep['firelight_protect_hf'], FIRELIGHT_PROTECT_HF))
        if rep['firelight_expo_max'] > A.firelight_expo_max: fails.append('אור האש משנה את חשיפת הפריים כולו (%.3f)' % rep['firelight_expo_max'])
        if rep['firelight_protect_hf'] > FIRELIGHT_PROTECT_HF: fails.append('אור האש יצר קצוות על האזור המוגן (%.4f)' % rep['firelight_protect_hf'])
    if rep.get('flame_sync_src'):    # T-852/T-853
        import flame_sync as _fsy
        print('להבה↔אור↔השתקפות (T-852/853): מקור %s; מתאם אור %s (≥ %.2f; במחולל הישן %s); פסי השתקפות %s, מתאם %s, '
              'מחוץ לפס %.5f' % (rep['flame_sync_src'], rep.get('firelight_flame_corr_all'), _fsy.CORR_MIN,
                                  rep.get('firelight_flame_corr_gen'), rep.get('reflect_strips'), rep.get('reflect_corr_all'),
                                  rep.get('reflect_outside_max', 0.0)))
        if rep.get('firelight_flame_corr') is not None and rep['firelight_flame_corr'] < _fsy.CORR_MIN:
            fails.append('אור האש על הקירות אינו עוקב אחרי הלהבה המצוירת (%.3f)' % rep['firelight_flame_corr'])
        if rep.get('reflect_strips') and (rep.get('reflect_corr') is None or rep['reflect_corr'] < _fsy.CORR_MIN):
            fails.append('השתקפות הלהבה ברצפה אינה מהבהבת עם הלהבה (%s)' % rep.get('reflect_corr'))
        if rep.get('reflect_outside_max', 0.0) > 1e-4:
            fails.append('השתקפות הלהבה שינתה פיקסלים מחוץ לפס (%.5f)' % rep['reflect_outside_max'])
    if A.torch_path and rep.get('torch_light') == 'pole_shadow_only':   # T-807
        print('אבוקות על מוטות: %d – האור מן הלהבות שבתמונה (firelight), המסלול משמש לצל בלבד' % len(A.torch_path))
    elif A.torch_path:               # T-537
        print('אבוקה נעה: %d, עוצמה %.3f, מרכז האור מן האבוקה ≤ %.3f מן הרוחב (%d פריימים, סף %.2f), על הכהן הנושא ×%.2f (סף %.2f), '
              'הלהבה נראית ב-%d פריימים, בהירות ממוצעת ±%.3f' % (
                  len(A.torch_path), rep['torch_amp'], rep['torch_track_err_max'], rep['torch_track_n'], A.torch_track_max,
                  rep['torch_protect_ratio'], FIRELIGHT_PROTECT_K + TORCH_PROTECT_EPS, rep['torch_frames_visible'], rep['firelight_expo_max']))
        if rep['torch_track_err_max'] > A.torch_track_max: fails.append('האור אינו עוקב אחרי האבוקה (%.3f)' % rep['torch_track_err_max'])
        if rep['torch_protect_ratio'] > FIRELIGHT_PROTECT_K + TORCH_PROTECT_EPS:
            fails.append('אור האבוקה חזק מדי על הכהן המוגן (×%.2f)' % rep['torch_protect_ratio'])
        if 'firelight' not in fx and rep['firelight_expo_max'] > A.firelight_expo_max:
            fails.append('האבוקה משנה את חשיפת הפריים כולו (%.3f)' % rep['firelight_expo_max'])
        if rep.get('firelight_protect_hf', 0) > FIRELIGHT_PROTECT_HF and 'firelight' not in fx:
            fails.append('אור האבוקה יצר קצוות על האזור המוגן (%.4f)' % rep['firelight_protect_hf'])
        if A.torch_follow:           # T-542
            print('הלהבה הולכת עם האור: %d להבות נגזרו (%d לא נמצאו), להבות בסביבת המסלול %s בכל פריים (חריגים %d), '
                  '"חור" במקום המקורי ≤ %.3f (%d פריימים, סף %.2f)' % (
                      len(rep.get('torch_follow', [])), rep.get('torch_follow_missing', 0), rep.get('torch_flames_ref'),
                      len(rep.get('torch_flames_bad', [])), rep.get('torch_hole_max', 0), rep.get('torch_hole_n', 0), A.torch_hole_max))
            if rep.get('torch_follow_missing'): fails.append('לא נמצאה להבה ליד נקודת ההתחלה של %d מסלולים' % rep['torch_follow_missing'])
            if rep.get('torch_flames_bad'): fails.append('מספר הלהבות השתנה (להבה כפולה/חסרה) ב-%d פריימים' % len(rep['torch_flames_bad']))
            if rep.get('torch_hole_max', 0) > A.torch_hole_max: fails.append('"חור" במקום המקורי של הלהבה (%.3f)' % rep['torch_hole_max'])
        if rep.get('torch_steps'): print('צעדים (לפס הקול, T-546): %s' % [len(s_) for s_ in rep['torch_steps']])
        rep.pop('torch_path_px', None) if len(rep.get('torch_path_px', [])) > 2000 else None
    if kboxes is not None: rep['kohanim'] = kboxes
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
