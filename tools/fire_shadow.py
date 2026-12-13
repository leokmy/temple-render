# -*- coding: utf-8 -*-
"""fire_shadow.py (T-784, הממציא, לילה לו) – "הצל חי": צל הכהן על הרצפה זז עם להבות המערכה.

למה: ב"תמונה חיה" האש מהבהבת והאור על הקירות נושם (firelight), אבל הצל שהכהן מטיל על אבני המזבח או על רצפת העזרה עומד
קפוא – כמו בתמונה. ליד אש אמיתית הצל "רועד": כשהלהבה מתגבהת הצל מתקצר, כשהיא נוטה לצד – הצל נוטה לצד השני, וכשהיא
מתגברת – הצל מתכהה. זה מה שהעין מזהה כ"אש אמיתית ליד אדם אמיתי".

איך (בלי לזהות את הצל שבתמונה ובלי "לצייר צל שני"):
  1. לכל כהן (תיבה + מסכת הדמות) – צל מוטל על מישור הרצפה: הדמות מוטלת מכפות הרגליים הרחק מן האש (כיוון אופקי מן האש
     אל הרגליים, מקוצר אנכית – הרצפה במבט אלכסוני), באורך שתלוי בגובה הלהבה ובמרחק ממנה; ריכוך שגדל עם המרחק מן הרגליים
     (צל של אש קרובה – רך).
  2. הצל מחושב בכל פריים לפי הבהוב האש (firelight_flicker – אותו הבהוב של אור האש על הקירות, כך שהם מסונכרנים):
     אורך (±LEN_FLICK), זווית (±SWAY_DEG – הלהבה נוטה) ועוצמה (±DARK_FLICK).
  3. מה שמוחל על התמונה הוא **ההפרש** בין הצל ברגע זה לבין הצל הממוצע (S(t) − S̄): ממוצע אפס. במקום שבו הצל שבתמונה
     נמצא – שוליו זזים ונושמים; במקום שאין צל – כמעט אין שינוי. לכן אין "צל כפול" ואין צל שסותר את התמונה.
     מצב cast (רשות) – מוסיף גם את הצל הממוצע עצמו, לתמונה שאין בה צל כלל.
  4. הדמות עצמה אינה מוחשכת (הצל רק על הרצפה, מחוץ למסכת הכהנים), והשינוי מוגבל (CLAMP).

הלכה ומדיניות: לא נוסף ולא נמחק דבר בתמונה – רק בהירות הרצפה סביב הצל משתנה במעט (≤ CLAMP); הכהנים יחפים ועומדים
על הרצפה (שמות ג,ה; זבחים כד,א) – הצל יוצא מכפות הרגליים בדיוק (מעוגן), ולכן הם אינם "מרחפים". אין אדום – רק הכהיה.
האש – אש המערכה ("מהלך לאור המערכה" – תמיד א,ד) או המערכה השנייה (תמיד ב,ה); בהיכל (fire_soft, נרות) – לא חל.

בדיקות (rep): shadow_anchor_px – המרחק בין שורש הצל לכפות הרגליים (≤ ANCHOR_MAX); shadow_on_figure – השינוי המרבי
בתוך הדמות (≈ 0); shadow_mean_abs – ממוצע השינוי לאורך השוט (≈ 0 במצב mod: "אין צל כפול"); shadow_live – סטיית התקן
בזמן של השינוי ברצועת הצל (> 0: הצל אכן חי); shadow_dir – כיוון הצל (סימן הפוך לכיוון האש).

שימוש: still_to_motion.py ... --protect kohanim --fx fire,fire_shadow[,breath,...] [--shadow_amp 1.0] [--shadow_mode mod|cast]

T-787 (הממציא, לילה לז) – צל האבוקה הנעה: עם --torch_path (walk=...) הצל יוצא מן האבוקות שבידי הכהנים ההולכים –
כיוון מן הנקודה שמתחת לאבוקה (כפות רגלי הנושא) בכל פריים, אורך ≈ D/(Hl−h) בקצב הצעד, כל כת לאור האבוקה שלה
(setup_torch; בדיקות shadow_away_min ו-shadow_gait_hz; tools/test_torch_shadow.py). מקור: תמיד א,ג.
"""
import math
import numpy as np
import cv2

LEN = 0.9           # אורך הצל ביחס לגובה הדמות (אש קרובה ונמוכה – צל ארוך)
LEN_FLICK = 0.20    # שינוי האורך עם הבהוב הלהבה (שבר)
SWAY_DEG = 7.0      # נטיית הצל עם נטיית הלהבה (מעלות)
DARK = 0.38         # עוצמת הצל המלא (שבר הכהיה) במצב cast; ההפרש במצב mod – ביחס לזה
DARK_FLICK = 0.22   # שינוי העוצמה עם הבהוב הלהבה (שבר)
FLOOR_SQUASH = 0.35 # קיצור אנכי – הרצפה במבט אלכסוני
MOD_GAIN = 1.0      # עוצמת ההפרש (S − S̄) במצב mod
CLAMP = 0.12        # שינוי בהירות מרבי (שבר)
ANCHOR_MAX = 3.0    # FAIL: שורש הצל רחוק מכפות הרגליים (פיקסלים)
SC = 0.5            # רזולוציית החישוב (שבר מן התמונה)
MEAN_N = 24         # מספר הדגימות לצל הממוצע
# T-787 (הממציא, לילה לז) – צל האבוקה הנעה
MEAN_N_TORCH = 48   # דגימות לצל הממוצע במקור נע (גם קצב הצעד וגם ההבהוב – צריך יותר)
TORCH_HOLD = 1.15   # גובה האבוקה מעל הרצפה ביחס לגובה הנושא, כשאין נושא מזוהה (K15: היד מורמת מעל הראש)
TORCH_LMAX = 1.8    # אורך הצל המרבי (ביחס לגובה הדמות) – רוויה רכה (אבוקה נמוכה כמעט כגובה הדמות → צל ארוך מאוד)
TORCH_REACH = 0.45  # מעבר למרחק הזה (שבר מן הרוחב) האבוקה אינה מטילה צל נראה (כל כת – לאור האבוקה שלה)
TORCH_CARRIER_MIN = 0.12  # נושא האבוקה: אם האבוקה כמעט מעל רגליו (מרחק < שבר זה מגובהו) – בלי צל (אין כיוון מוגדר)
AWAY_MIN = 0.5      # FAIL: קוסינוס בין כיוון הצל לכיוון "הרחק מן האבוקה" – נמוך מזה
TORCH_MOD_GAIN = 0.4  # במקור נע קצה הצל עובר מרחק גדול – ההפרש קטן יותר, כדי שיישאר בתחום הלינארי של ה-tanh (ממוצע אפס)
POLE_REACH = 0.85   # T-807: אבוקה נעוצה במוט מאירה את כל העזרה הקטנה שסביבה (מעבר לזה – אין צל נראה)
POLE_MOD_GAIN = 0.8 # T-807: אבוקות נייחות – רק ההבהוב מזיז את הצל (תנודה קטנה), ולכן ההפרש גדול יותר מן הנעה
DOUBLE_MIN = 0.05   # T-807: צל "נראה" ממקור אחד – עוצמה מרבית מעל זה
DOUBLE_SEP_DEG = 25.0  # T-807: שני צלים נחשבים נפרדים רק אם כיווניהם (על הרצפה) רחוקים זה מזה ביותר מזה
GAIT_TOL = 0.25     # FAIL: התדר השלט של אורך הצל רחוק מקצב הצעד (או מחציו – הטלטול הצדדי) ביותר מזה (הרץ)
# T-827 (הממציא, לילה לט) – הצל נוטה עם הלהבה המצוירת
FLAME_N = 48        # דגימות לסטטיסטיקה של הלהבה המצוירת (נרמול הנטייה וההבהוב)
FLAME_CORR_MIN = 0.6  # FAIL: מתאם בין נטיית הצל לבין תזוזת קצה הלהבה שנמדדה בפלט – נמוך מזה


def fire_base(fm):
    """בסיס האש (x, y פיקסלים) – מרכז משוקלל של המסכה, ובגובה: השורה התחתונה של 20% התחתונים (שם הגחלים)."""
    ys, xs = np.nonzero(fm > 0.5)
    if len(xs) < 6: return None
    w = fm[ys, xs].astype(np.float64)
    x = float((w * xs).sum() / w.sum())
    y = float(np.quantile(ys, 0.8))
    return x, y


def figures(boxes, kmask, shape, kind='kohen'):
    """לכל דמות: מסכה (רכה) בתוך התיבה, כפות הרגליים (cx, y1), גובה. kind – 'kohen' או 'other' (T-825: דמות שאינה
    כהן – הטלה – מטילה צל בלבד: בלי נשימה, בלי הקפאה, ואינה נושאת אבוקה ואינה קנה מידה לגובה האבוקה)."""
    H, W = shape[:2]
    out = []
    for (x0, y0, x1, y1) in boxes:
        x0, y0, x1, y1 = [int(round(t)) for t in (x0, y0, x1, y1)]
        x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
        if x1 - x0 < 4 or y1 - y0 < 8: continue
        m = np.zeros((H, W), np.float32)
        if kmask is not None:
            m[y0:y1, x0:x1] = kmask[y0:y1, x0:x1]
        else:
            cv2.ellipse(m, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 1.0, -1)
        ys, xs = np.nonzero(m[max(y1 - max(3, (y1 - y0) // 12), y0):y1] > 0.5)
        fx = float(xs.mean()) if len(xs) else 0.5 * (x0 + x1)
        out.append(dict(m=m, feet=(fx, float(y1 - 1)), h=float(y1 - y0), box=(x0, y0, x1, y1), kind=kind))
    return out


def all_figures(boxes, kmask, shape, extra=None):
    """T-825: הכהנים ואחריהם הדמויות הנוספות (extra = (תיבות, מסכה) – הטלה). סדר האינדקסים: הכהנים קודם."""
    figs = figures(boxes, kmask, shape) if boxes else []
    if extra and extra[0]:
        figs += figures(extra[0], extra[1], shape, kind='other')
    return figs


def kohanim_of(figs):
    """הכהנים בלבד (קנה המידה לגובה האבוקה ולנושא); אם אין – כל הדמויות."""
    k = [g for g in figs if g.get('kind', 'kohen') == 'kohen']
    return k or figs


def setup(boxes, kmask, fm, shape, amp=1.0, extra=None):
    """הכנה (פעם אחת לשוט): כיוון הצל לכל דמות. מחזיר dict או None אם אין אש/דמויות. extra (T-825) – דמויות נוספות."""
    fb = fire_base(fm)
    figs = all_figures(boxes, kmask, shape, extra)
    if fb is None or not figs: return None
    H, W = shape[:2]
    for g in figs: _fig_geom(g, fb, W)
    return dict(fire=fb, figs=figs, figm=_fig_union(figs, (H, W)), amp=amp, shape=(H, W), mean=None)


def _fig_geom(g, fb, W):
    """כיוון, אורך ועוצמת הצל של דמות אחת מאש קבועה fb = (x, y)."""
    dx = g['feet'][0] - fb[0]; dy = g['feet'][1] - fb[1]
    d = math.hypot(dx, dy) + 1e-6
    g['dir'] = (dx / d, dy / d)                     # מן האש אל הרגליים – הצל ממשיך בכיוון הזה
    g['dist'] = d / W
    # אש קרובה – צל ארוך יותר ורך יותר; רחוקה – קצר וחלש (עד שאינו נראה)
    g['len'] = LEN * float(np.clip(0.6 + 1.2 * (0.35 - min(g['dist'], 0.35)), 0.6, 1.0))
    g['str'] = float(np.clip(1.2 - 2.0 * g['dist'], 0.0, 1.0))
    g['mask_any'] = float(g['m'].max())


def _fig_union(figs, shape):
    figm = np.zeros(shape, np.float32)
    for g in figs: figm = np.maximum(figm, g['m'])
    return cv2.dilate(figm, np.ones((5, 5), np.uint8))


def setup_src(boxes, kmask, srcs, shape, amp=1.0, extra=None, disp=None):
    """T-1298 (= T-1220): כמו setup, אבל האש נתונה ביד – srcs = [(x, y), ...] פיקסלים (--fire_src), אחת או יותר
    (שתי אשים בשוט: תמיד ב,ג–ה). כל דמות מטילה צל מן האש **הקרובה אליה** (cloth_breath.nearest_src – אותה בחירה
    שקובעת את האוויר החם), ולכל אש הבהוב משלה (flick_at עם אינדקס המקור), כך ששני הצלים אינם רוקדים יחד.
    st['fires'] – המקורות; g['src'] – אינדקס האש של הדמות. מקור יחיד – זהה ל-setup עם אותו בסיס אש."""
    import cloth_breath as _cb
    srcs = [(float(x), float(y)) for (x, y) in (srcs or [])]
    figs = all_figures(boxes, kmask, shape, extra)
    if not srcs or not figs: return None
    H, W = shape[:2]
    sd = [_cb.point_disp(disp, x, y) for (x, y) in srcs] if disp is not None else None
    for g in figs:
        g['src'] = _cb.nearest_src(g['box'], srcs, W, disp, None, sd)[0]
        _fig_geom(g, srcs[g['src']], W)
    return dict(fire=srcs[0], fires=srcs, figs=figs, figm=_fig_union(figs, (H, W)), amp=amp, shape=(H, W), mean=None)


def _cast(g, hs, ws, dx, dy, L, strength):
    """רסטר של צל דמות אחת (ברזולוציית החישוב): כיוון יחידה (dx,dy), אורך L (ביחס לגובה הדמות), עוצמה."""
    a = dx * L; b = dy * L * FLOOR_SQUASH
    px, py = dy, -dx * FLOOR_SQUASH                              # רוחב הגוף – בניצב לכיוון הצל, על הרצפה המקוצרת
    fx, fy = g['feet'][0] * SC, g['feet'][1] * SC
    # u = x − fx (רוחב), v = fy − y (גובה מעל הרגליים): x' = fx + px·u + a·v, y' = fy + py·u + b·v
    M = np.float32([[px, -a, fx - px * fx + a * fy], [py, -b, fy - py * fx + b * fy]])
    if g.get('_ms') is None or g['_ms'].shape != (hs, ws):
        g['_ms'] = cv2.resize(g['m'], (ws, hs), interpolation=cv2.INTER_AREA)
    m = g['_ms']
    sh = cv2.warpAffine(m, M, (ws, hs), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    # ריכוך שגדל עם המרחק מן הרגליים (שני מעברים: חד ליד הרגליים, רך בקצה)
    soft = cv2.GaussianBlur(sh, (0, 0), max(1.0, 0.035 * g['h'] * SC * 3))
    yy, xx = np.mgrid[0:hs, 0:ws].astype(np.float32)
    r = np.hypot(xx - fx, yy - fy) / max(g['h'] * SC * L, 1.0)
    mix = np.clip(r * 1.4, 0, 1)
    sh = cv2.GaussianBlur(sh, (0, 0), 1.0) * (1 - mix) + soft * mix
    sh = sh * np.clip(1.15 - 0.6 * r, 0, 1)                      # דעיכה לקצה
    return sh * strength


def _rot(dx, dy, deg):
    ang = math.radians(deg)
    return dx * math.cos(ang) - dy * math.sin(ang), dx * math.sin(ang) + dy * math.cos(ang)


def shadow_map(st, flick, sway, lights=None, per_fig=False):
    """צל מוטל (0..1, ברזולוציה מלאה) ברגע אחד: flick ∈ [-1,1] (גובה/עוצמת הלהבה), sway ∈ [-1,1] (נטייתה).
    lights (T-787): רשימת מקורות נעים מ-torch_lights – כל דמות מקבלת צל מכל אבוקה לפי מקומה ברגע זה (flick/sway לכל
    מקור מתוך הרשימה; הפרמטרים הכלליים אינם בשימוש). per_fig – מחזיר גם רשימת (דמות, מקור, מפה) לבדיקת הכיוון."""
    H, W = st['shape']; hs, ws = max(8, int(H * SC)), max(8, int(W * SC))
    acc = np.zeros((hs, ws), np.float32); parts = []
    if lights is None:
        for g in st['figs']:
            if g['str'] <= 0.01: continue
            # T-1298: flick/sway כרשימה – ערך לכל מקור אש (g['src']); מספר – אש אחת (כמו תמיד)
            fl_ = flick[g.get('src', 0)] if isinstance(flick, (list, tuple)) else flick
            sw_ = sway[g.get('src', 0)] if isinstance(sway, (list, tuple)) else sway
            L = g['len'] * (1 - LEN_FLICK * fl_)                       # הלהבה מתגבהת → הצל מתקצר
            dx, dy = _rot(g['dir'][0], g['dir'][1], SWAY_DEG * sw_)
            sh = _cast(g, hs, ws, dx, dy, L, g['str'] * (1 + DARK_FLICK * fl_))
            acc = np.maximum(acc, sh)
            if per_fig: parts.append((g, None, sh))
    else:
        for li, lt in enumerate(lights):
            for gi, g in enumerate(st['figs']):
                geo = torch_geom(st, g, lt)
                if geo is None: continue
                dx, dy, L, strength = geo
                dx, dy = _rot(dx, dy, SWAY_DEG * 0.5 * lt['sway'])  # הלהבה הקטנה נוטה פחות מן המערכה
                sh = _cast(g, hs, ws, dx, dy, L * (1 - LEN_FLICK * 0.5 * lt['flick']), strength * (1 + DARK_FLICK * lt['flick']))
                acc = np.maximum(acc, sh)
                if per_fig: parts.append((g, lt, sh))
    full = cv2.resize(acc, (W, H), interpolation=cv2.INTER_LINEAR)
    return (full, parts) if per_fig else full


def flick_at(ts, seed=1, i=0):
    """הבהוב האש וסחף נטייתה – מאותו מחולל של firelight (still_to_motion.firelight_flicker), כך שהצל והאור מסונכרנים."""
    import still_to_motion as S
    f, j = S.firelight_flicker(ts, i, seed)
    return float(np.clip(f, -1, 1)), float(2 * j - 1)


def map_at(st, ts, seed=1, per_fig=False):
    """הצל ברגע ts: מן האש הקבועה (T-784) או מן האבוקות הנעות (T-787, st['torch_fn'])."""
    if st.get('torch_fn') is not None:
        return shadow_map(st, 0.0, 0.0, lights=torch_lights(st, ts, seed), per_fig=per_fig)
    if len(st.get('fires') or ()) > 1:                              # T-1298: הבהוב נפרד לכל אש
        fs_ = [flick_at(ts, seed, i) for i in range(len(st['fires']))]
        return shadow_map(st, [a for a, _ in fs_], [b for _, b in fs_], per_fig=per_fig)
    f, s = flick_at(ts, seed)
    return shadow_map(st, f, s, per_fig=per_fig)


def mean_map(st, dur, seed=1):
    if st['mean'] is None:
        acc = None
        n = MEAN_N if st.get('torch_fn') is None else MEAN_N_TORCH
        for k in range(n):
            m = map_at(st, dur * (k + 0.5) / n, seed); acc = m if acc is None else acc + m
        st['mean'] = acc / n
    return st['mean']


def figure_guard(figm):
    """T-1335: כמה מן הצל מותר בכל פיקסל (1 – רצפה, 0 – דמות). כל פיקסל שהוא "דמות" לפי הבדיקה (figm > 0.5) מוגן לגמרי."""
    return 1 - np.clip(2.0 * figm, 0, 1)


def delta(st, ts, dur, seed=1, mode='mod'):
    """שדה הכפל לבהירות (H,W): 1 − שינוי. mod – S(t) − S̄ (ממוצע אפס); cast – גם הצל הממוצע עצמו."""
    S_t = map_at(st, ts, seed)
    Sm = mean_map(st, dur, seed)
    d = (MOD_GAIN if st.get('torch_fn') is None else st.get('mod_gain', TORCH_MOD_GAIN)) * (S_t - Sm) * DARK
    if mode == 'cast': d = d + Sm * DARK
    # לא על הדמות עצמה. T-787: מסכה רכה – מחצי ומעלה הדמות מוגנת לגמרי. T-1335 (תחנה 8): כך גם באש הקבועה (T-784) –
    #   קודם ההגנה שם הייתה ליניארית (1 − figm), ועם מסכת כהנים רכה (kohanim_mask: שוליים מטושטשים, 0.5–1) דלף עד חצי
    #   מן הצל אל שולי הבגד (0.02 מול הסף 0.001 של "הצל מחשיך את הכהן עצמו", שנמדד על figm > 0.5). הסף לא השתנה.
    d = d * st['amp'] * figure_guard(st['figm'])
    d = CLAMP * np.tanh(d / CLAMP)
    return (1 - d).astype(np.float32), d


def anchor_px(st, ts, seed=1):
    """המרחק (פיקסלים) בין שורש הצל (הנקודה הכהה הקרובה לרגליים) לכפות הרגליים – לכל דמות, המרבי."""
    S_t = map_at(st, ts, seed)
    worst = 0.0
    lit = st.get('lit_figs')
    for gi, g in enumerate(st['figs']):
        if (g['str'] <= 0.01) if lit is None else (gi not in lit): continue
        fx, fy = g['feet']
        r = int(max(6, 0.25 * g['h']))
        y0, y1 = int(max(0, fy - r)), int(min(S_t.shape[0], fy + r + 1)); x0, x1 = int(max(0, fx - r)), int(min(S_t.shape[1], fx + r + 1))
        win = S_t[y0:y1, x0:x1]
        if win.max() < 0.05: worst = max(worst, float(r)); continue
        ys, xs = np.nonzero(win > 0.5 * win.max())
        d = np.hypot(xs + x0 - fx, ys + y0 - fy).min()
        worst = max(worst, float(d))
    return worst


def shadow_dir(st):
    """לדוח: כיוון הצל (dx, dy) לכל דמות, והכיוון אל האש (סימן הפוך)."""
    return [[round(g['dir'][0], 3), round(g['dir'][1], 3)] for g in st['figs']]


# ---------------------------------------------------------------- T-787 (הממציא, לילה לז): צל האבוקה הנעה
# ב-K15/K05 האור בא מן האבוקות שבידי הכהנים ההולכים ("ושתי אבוקות של אור בידם" – תמיד א,ג), לא מאש קבועה. האבוקה
# נעה ביד בקצב הצעדים (walk= : נדנוד אנכי בקצב הצעד, טלטול צדדי בחצי הקצב) ומהבהבת – והצל של הכהנים שאחרי הנושא
# צריך "ללכת" איתה: כיוונו מחושב בכל פריים מן האבוקה אל כפות הרגליים, ואורכו מן הגאומטריה של מקור נקודתי מעל הרצפה:
#   אורך ≈ גובה הדמות · D / (Hl − h)   (D – מרחק אופקי מן הנקודה שמתחת לאבוקה, Hl – גובה האבוקה, h – גובה הדמות)
# כשהאבוקה עולה – הצל מתקצר, וכשהיא יורדת בצעד – מתארך. ליד הנושא (Hl − h קטן) התנודה מוגברת – "מנוף" של צל, כמו
# בהליכה אמיתית לאור לפיד. הרוויה רכה (TORCH_LMAX) והתנודה היחסית נשמרת: L(t) = L̄ · raw(t)/raw̄.
# הנקודה שמתחת לאבוקה – כפות רגלי הנושא (התיבה הקרובה אופקית שהאבוקה בגובהה או מעל ראשה); בלי נושא – TORCH_HOLD.
# הנושא עצמו: אם האבוקה כמעט מעליו – בלי צל (אין כיוון), אחרת צל קצר לצד השני.

def setup_torch(boxes, kmask, shape, torch_fn, amp=1.0, gait_hz=0.0, floors=None, extra=None):
    """gait_hz – מספר, או רשימה לכל אבוקה (שתי הכיתות יכולות ללכת בקצב שונה).
    floors (T-807) – רשימה לכל אבוקה: y (פיקסלים) של נקודת הרצפה שמתחתיה (בסיס המוט), או None לאבוקה ביד. אבוקה עם
    floor אינה ביד אף אחד (אין נושא), גובהה נמדד מבסיס המוט, והיא מאירה עד POLE_REACH."""
    """הכנה לשוט עם אבוקות נעות. torch_fn(ts) → רשימת (x, y) בפיקסלי המקור לכל אבוקה (למשל torch_at של כל מסלול)."""
    figs = all_figures(boxes, kmask, shape, extra)      # T-825: extra – דמויות שאינן כהנים (צל בלבד)
    if not figs or torch_fn is None: return None
    pts0 = torch_fn(0.0)
    if not pts0: return None
    H, W = shape[:2]
    figm = np.zeros((H, W), np.float32)
    for g in figs: figm = np.maximum(figm, g['m']); g['str'] = 1.0
    figm = cv2.dilate(figm, np.ones((5, 5), np.uint8))
    st = dict(fire=tuple(float(v) for v in pts0[0]), figs=figs, figm=figm, amp=amp, shape=(H, W), mean=None,
              torch_fn=torch_fn, gait_hz=gait_hz, carrier={}, raw_mean={},
              floors=list(floors) if floors else [None] * len(pts0))
    st['floors'] += [None] * (len(pts0) - len(st['floors']))
    st['mod_gain'] = POLE_MOD_GAIN if all(v is not None for v in st['floors']) else TORCH_MOD_GAIN
    # הנושא של כל אבוקה ונקודת הרצפה שמתחתיה – לפי מקומה בתחילת השוט (הנושא אינו מתחלף באמצע)
    for li, (x, y) in enumerate(pts0):
        if st['floors'][li] is not None:      # T-807: אבוקה על מוט – אין נושא (גם אם המוט סמוך לכהן)
            st['carrier'][li] = None; continue
        best, bd = None, 1e9
        for gi, g in enumerate(figs):
            if g.get('kind') == 'other': continue        # T-825: הטלה אינו נושא אבוקה
            x0, y0, x1, y1 = g['box']
            if not (y0 - 0.6 * g['h'] <= y <= y1): continue
            d = max(0.0, x0 - x, x - x1)
            if d <= 0.35 * (x1 - x0) and d < bd: best, bd = gi, d
        st['carrier'][li] = best
    st['carrier_dir'] = {}
    hs = [g['h'] for g in kohanim_of(figs)]
    st['h_med'] = float(np.median(hs))
    # האורך הגאומטרי הממוצע (לרוויה) – מדגימות לאורך שנייה של הליכה
    acc = {}
    for k in range(24):
        for li, lt in enumerate(torch_lights(st, k / 24.0 * 2.0, 1, raw_only=True)):
            for gi, g in enumerate(figs):
                r_ = _torch_raw(st, g, lt)
                if r_ is not None: acc.setdefault((li, gi), []).append(r_[2])
    st['raw_mean'] = {k: float(np.mean(v)) for k, v in acc.items()}
    st['lit_figs'] = sorted({gi for (li, gi), v in st['raw_mean'].items() if _torch_raw(st, figs[gi], torch_lights(st, 0.0, 1, True)[li])[3] > 0.01})
    return st


def torch_lights(st, ts, seed=1, raw_only=False):
    """המקורות ברגע ts: מיקום (x,y), נקודת הרצפה שמתחתיה (floor_y), הנושא, וההבהוב – אותו הבהוב של אור האבוקה
    ב-still_to_motion (firelight_flicker(ts, 11+i)), כך שהצל והאור מסונכרנים."""
    out = []
    for li, (x, y) in enumerate(st['torch_fn'](ts)):
        ci = st['carrier'].get(li)
        fls = st.get('floors') or []; fl = fls[li] if li < len(fls) else None
        if fl is not None:                    # T-807: בסיס המוט – גובה האבוקה בגבהי הדמות שעומדת באותו עומק (רגליה הקרובות ל-fl)
            gref = min(kohanim_of(st['figs']), key=lambda g_: abs(g_['feet'][1] - fl))   # T-825: קנה המידה – כהן, לא הטלה
            fy = float(fl); href = max(gref['h'], 1.0); hl = (fy - y) / href
        elif ci is not None:
            fy = st['figs'][ci]['feet'][1]; href = st['figs'][ci]['h']; hl = (fy - y) / href
        else:
            href = st.get('h_med', 100.0); fy = y + TORCH_HOLD * href; hl = TORCH_HOLD
        lt = dict(i=li, x=float(x), y=float(y), floor_y=float(fy), hl=float(hl), href=float(href), carrier=ci, flick=0.0, sway=0.0,
                  reach=POLE_REACH if fl is not None else TORCH_REACH, pole=fl is not None, src='gen')
        if not raw_only:
            ob = flame_obs(st, ts, li)
            if ob is not None:                # T-827: ההבהוב והנטייה – מן הלהבה המצוירת עצמה
                lt['flick'], lt['sway'], dxp = ob; lt['x'] += dxp; lt['src'] = 'drawn'
            else:
                import still_to_motion as S
                f, j = S.firelight_flicker(ts, 11 + li, seed)
                lt['flick'] = float(np.clip(f, -1, 1)); lt['sway'] = float(2 * j - 1)
        out.append(lt)
    return out


# ---------------------------------------------------------------- T-827 (הממציא, לילה לט): הצל נוטה עם הלהבה המצוירת
# באבוקות על מוטות הלהבה שבתמונה מהבהבת (fx fire – שדה רעש שמכפיל את בהירות הלהבה), אבל הצל קיבל את ההבהוב והנטייה
# ממחולל נפרד (firelight_flicker(ts, 11+i)) – כך שהלהבה נטתה ימינה והצל נטה לפעמים לכיוון אחר. כאן st['flame_fn'](ts)
# מחזיר לכל אבוקה (dx, I): תזוזת מרכז הכובד של אור הלהבה (פיקסלי מקור, + ימינה) ועוצמתה היחסית – כפי שה-fire יצייר אותה
# בפריים הזה. ההבהוב (flick) והנטייה (sway) מנורמלים לפי FLAME_N דגימות לאורך השוט (ממוצע 0, סטיית תקן כמו במחולל),
# והאבוקה עצמה זזה ב-dx – הצל נוטה הרחק מן הלהבה באותו רגע (גאומטריה, לא סיבוב שרירותי).

def attach_flame(st, flame_fn, dur, n=FLAME_N):
    """מחבר מדידת להבה (T-827). flame_fn(ts) → רשימה לכל אבוקה: (dx, I) או None (לא נמצאה להבה מצוירת – מחולל).
    מחזיר רשימת מקורות לכל אבוקה: 'drawn' / 'gen'."""
    if st is None or flame_fn is None: return None
    samp = [flame_fn(dur * (k + 0.5) / n) for k in range(n)]
    L = len(samp[0]) if samp else 0
    stats = {}
    for li in range(L):
        ser = [s_[li] for s_ in samp if s_ and s_[li] is not None]
        if len(ser) < n // 2: continue
        dx = np.array([a for a, _ in ser]); I = np.array([b for _, b in ser])
        if dx.std() < 1e-4 and I.std() < 1e-4: continue
        stats[li] = dict(dx_m=float(dx.mean()), dx_s=float(max(dx.std(), 1e-4)), I_m=float(I.mean()), I_s=float(max(I.std(), 1e-4)))
    st['flame_fn'] = flame_fn; st['flame_stats'] = stats; st['flame_cache'] = {}
    st['mean'] = None                       # הצל הממוצע מחושב מחדש עם ההבהוב החדש
    return ['drawn' if li in stats else 'gen' for li in range(L)]


def flame_obs(st, ts, li):
    """(flick, sway, dx_px) לאבוקה li ברגע ts מן הלהבה המצוירת, או None."""
    fn = st.get('flame_fn'); stt = (st.get('flame_stats') or {}).get(li)
    if fn is None or stt is None: return None
    c = st['flame_cache']; key = round(float(ts), 5)
    if key not in c:
        if len(c) > 4096: c.clear()
        c[key] = fn(ts)
    ob = c[key][li] if c[key] and li < len(c[key]) else None
    if ob is None: return None
    dx, I = ob
    sway = float(np.clip((dx - stt['dx_m']) / (2.0 * stt['dx_s']), -1, 1))     # ±2σ → ±1 (כמו 2j−1 של המחולל)
    flick = float(np.clip((I - stt['I_m']) / (2.5 * stt['I_s']), -1, 1))
    return flick, sway, float(dx - stt['dx_m'])


def flame_corr(a, b):
    """מתאם פירסון (None כשאחת הסדרות קבועה)."""
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64)
    if len(a) < 6 or a.std() < 1e-9 or b.std() < 1e-9: return None
    return float(np.corrcoef(a, b)[0, 1])


def _torch_raw(st, g, lt):
    """(dx, dy, raw_len, strength) – כיוון יחידה מן הנקודה שמתחת לאבוקה אל כפות הרגליים, אורך גאומטרי (לא רווי), עוצמה."""
    H, W = st['shape']
    fx, fy = g['feet']
    # על הרצפה (מבטלים את הקיצור האנכי של הפרספקטיבה): הכיוון והמרחק נמדדים במישור הרצפה, ו-_cast מקצר שוב –
    # כך שבתמונה הצל ממשיך בדיוק את הקו שבין הנקודה שמתחת לאבוקה לבין כפות הרגליים
    vx, vy = fx - lt['x'], (fy - lt['floor_y']) / FLOOR_SQUASH
    D = math.hypot(vx, vy)
    if lt['carrier'] is not None and st['figs'][lt['carrier']] is g:
        # הנושא: ההכרעה (צל או לא) והכיוון נקבעים פעם אחת לשוט – כדי שהטלטול הצדדי של היד לא "יכבה ויתהפך" את צלו
        cd = st.setdefault('carrier_dir', {})
        if lt['i'] not in cd:
            cd[lt['i']] = (vx / D, vy / D) if D >= TORCH_CARRIER_MIN * g['h'] else None
        if cd[lt['i']] is None: return 0.0, 0.0, 0.0, 0.0
        if D < TORCH_CARRIER_MIN * g['h'] or (vx * cd[lt['i']][0] + vy * cd[lt['i']][1]) <= 0:
            D = TORCH_CARRIER_MIN * g['h']; vx, vy = cd[lt['i']][0] * D, cd[lt['i']][1] * D
    if D < 1e-6: return 0.0, 0.0, 0.0, 0.0
    dn = D / max(g['h'], 1.0)                         # מרחק "בגבהי אדם"
    hl = lt['hl']
    if g.get('kind') == 'other' and lt.get('href'):   # T-825: גובה האבוקה בגבהי הטלה (נמוך – האבוקה "גבוהה" יחסית אליו)
        hl = lt['hl'] * lt['href'] / max(g['h'], 1.0)
    raw = dn / max(hl - 1.0, 0.08)                    # ≈ D/(Hl−h)
    strength = float(np.clip(2.0 - 2.0 * (D / W) / lt.get('reach', TORCH_REACH), 0.0, 1.0))   # מלא עד חצי הטווח, ואפס בקצהו
    return vx / D, vy / D, raw, strength


def torch_geom(st, g, lt):
    """(dx, dy, L, strength) לדמות g מן המקור lt, או None כשאין צל. L – רווי ברכות, עם התנודה היחסית של הצעד."""
    gi = next(i for i, x in enumerate(st['figs']) if x is g)
    r_ = _torch_raw(st, g, lt)
    if r_ is None or r_[3] <= 0.01 or r_[2] <= 0: return None
    dx, dy, raw, strength = r_
    rm = st['raw_mean'].get((lt['i'], gi), raw)
    Lm = TORCH_LMAX * math.tanh(rm / TORCH_LMAX)
    L = Lm * float(np.clip(raw / max(rm, 1e-6), 0.6, 1.4))
    st.setdefault('last_len', {})[(lt['i'], gi)] = L
    return dx, dy, L, strength


def away_cos(st, ts, seed=1):
    """בדיקה: לכל דמות ומקור – הקוסינוס בין כיוון מרכז הכובד של הצל (מכפות הרגליים) לבין הכיוון הרחק מן הנקודה שמתחת
    לאבוקה. מחזיר את המינימום (1 – בדיוק הרחק; < 0 – הצל פונה אל האבוקה) ומספר הזוגות שנבדקו."""
    _, parts = map_at(st, ts, seed, per_fig=True)
    worst, n = 1.0, 0
    for g, lt, sh in parts:
        if lt is None or sh.max() < 0.05: continue
        ys, xs = np.nonzero(sh > 0.3 * sh.max())
        w_ = sh[ys, xs]
        cx, cy = float((xs * w_).sum() / w_.sum()) / SC, float((ys * w_).sum() / w_.sum()) / SC
        fx, fy = g['feet']
        sx, sy = cx - fx, (cy - fy) / FLOOR_SQUASH          # מבטלים את הקיצור האנכי – משווים כיוונים על הרצפה
        ax, ay = fx - lt['x'], (fy - lt['floor_y']) / FLOOR_SQUASH
        ns, na = math.hypot(sx, sy), math.hypot(ax, ay)
        if ns < 1e-6 or na < 1e-6: continue
        worst = min(worst, (sx * ax + sy * ay) / (ns * na)); n += 1
    return worst, n


def other_figs(st):
    """T-825: אינדקסי הדמויות שאינן כהנים (לדוח)."""
    return [gi for gi, g in enumerate(st['figs']) if g.get('kind') == 'other']


def double_shadows(st, ts, seed=1):
    """T-807: לכל דמות מוארת – כמה צלים נפרדים היא מטילה (ממקורות שונים, בכיוונים שונים על הרצפה ביותר מ-DOUBLE_SEP_DEG).
    מחזיר (מספר הדמויות עם שני צלים לפחות, מספר הדמויות המוארות, רשימת הספירות)."""
    _, parts = map_at(st, ts, seed, per_fig=True)
    by = {}
    for g, lt, sh in parts:
        if lt is None or sh.max() < DOUBLE_MIN: continue
        fx, fy = g['feet']
        by.setdefault(id(g), []).append(math.atan2((fy - lt['floor_y']) / FLOOR_SQUASH, fx - lt['x']))
    counts = []
    for gi in st.get('lit_figs', []):
        angs = by.get(id(st['figs'][gi]), [])
        sep = [a for k_, a in enumerate(angs)
               if all(abs((a - b + math.pi) % (2 * math.pi) - math.pi) > math.radians(DOUBLE_SEP_DEG) for b in angs[:k_])]
        counts.append(len(sep))
    return sum(1 for c in counts if c >= 2), len(counts), counts


def gait_len(st, li=None):
    """לדוח הצעד: אורך הצל הגאומטרי (בלי הבהוב) של כל זוג (מקור, דמות) המואר – לסדרת peak_hz. li – מקור אחד בלבד."""
    out = []
    for (l_, gi), rm in sorted(st['raw_mean'].items()):
        if gi not in st.get('lit_figs', []) or (li is not None and l_ != li): continue
        out.append(st.get('last_len', {}).get((l_, gi), 0.0))
    return out


def gait_ok(peak, hz):
    """הקצב תקין אם התדר השלט הוא קצב הצעד (נדנוד אנכי – כל צעד) או חציו (טלטול צדדי – צעד ימין ושמאל)."""
    if peak is None or not hz: return True
    return min(abs(peak - hz), abs(peak - hz / 2.0)) <= GAIT_TOL
