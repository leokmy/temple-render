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


def fire_base(fm):
    """בסיס האש (x, y פיקסלים) – מרכז משוקלל של המסכה, ובגובה: השורה התחתונה של 20% התחתונים (שם הגחלים)."""
    ys, xs = np.nonzero(fm > 0.5)
    if len(xs) < 6: return None
    w = fm[ys, xs].astype(np.float64)
    x = float((w * xs).sum() / w.sum())
    y = float(np.quantile(ys, 0.8))
    return x, y


def figures(boxes, kmask, shape):
    """לכל דמות: מסכה (רכה) בתוך התיבה, כפות הרגליים (cx, y1), גובה."""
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
        out.append(dict(m=m, feet=(fx, float(y1 - 1)), h=float(y1 - y0), box=(x0, y0, x1, y1)))
    return out


def setup(boxes, kmask, fm, shape, amp=1.0):
    """הכנה (פעם אחת לשוט): כיוון הצל לכל דמות. מחזיר dict או None אם אין אש/דמויות."""
    fb = fire_base(fm)
    figs = figures(boxes, kmask, shape)
    if fb is None or not figs: return None
    H, W = shape[:2]
    for g in figs:
        dx = g['feet'][0] - fb[0]; dy = g['feet'][1] - fb[1]
        d = math.hypot(dx, dy) + 1e-6
        g['dir'] = (dx / d, dy / d)                     # מן האש אל הרגליים – הצל ממשיך בכיוון הזה
        g['dist'] = d / W
        # אש קרובה – צל ארוך יותר ורך יותר; רחוקה – קצר וחלש (עד שאינו נראה)
        g['len'] = LEN * float(np.clip(0.6 + 1.2 * (0.35 - min(g['dist'], 0.35)), 0.6, 1.0))
        g['str'] = float(np.clip(1.2 - 2.0 * g['dist'], 0.0, 1.0))
        g['mask_any'] = float(g['m'].max())
    figm = np.zeros((H, W), np.float32)
    for g in figs: figm = np.maximum(figm, g['m'])
    figm = cv2.dilate(figm, np.ones((5, 5), np.uint8))
    return dict(fire=fb, figs=figs, figm=figm, amp=amp, shape=(H, W), mean=None)


def shadow_map(st, flick, sway):
    """צל מוטל (0..1, ברזולוציה מלאה) ברגע אחד: flick ∈ [-1,1] (גובה/עוצמת הלהבה), sway ∈ [-1,1] (נטייתה)."""
    H, W = st['shape']; hs, ws = max(8, int(H * SC)), max(8, int(W * SC))
    acc = np.zeros((hs, ws), np.float32)
    for g in st['figs']:
        if g['str'] <= 0.01: continue
        L = g['len'] * (1 - LEN_FLICK * flick)                     # הלהבה מתגבהת → הצל מתקצר
        ang = math.radians(SWAY_DEG * sway)
        dx, dy = g['dir']
        dx, dy = dx * math.cos(ang) - dy * math.sin(ang), dx * math.sin(ang) + dy * math.cos(ang)
        a = dx * L; b = dy * L * FLOOR_SQUASH
        px, py = dy, -dx * FLOOR_SQUASH                              # רוחב הגוף – בניצב לכיוון הצל, על הרצפה המקוצרת
        fx, fy = g['feet'][0] * SC, g['feet'][1] * SC
        # u = x − fx (רוחב), v = fy − y (גובה מעל הרגליים): x' = fx + px·u + a·v, y' = fy + py·u + b·v
        M = np.float32([[px, -a, fx - px * fx + a * fy], [py, -b, fy - py * fx + b * fy]])
        m = cv2.resize(g['m'], (ws, hs), interpolation=cv2.INTER_AREA)
        sh = cv2.warpAffine(m, M, (ws, hs), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        # ריכוך שגדל עם המרחק מן הרגליים (שני מעברים: חד ליד הרגליים, רך בקצה)
        soft = cv2.GaussianBlur(sh, (0, 0), max(1.0, 0.035 * g['h'] * SC * 3))
        yy, xx = np.mgrid[0:hs, 0:ws].astype(np.float32)
        r = np.hypot(xx - fx, yy - fy) / max(g['h'] * SC * L, 1.0)
        mix = np.clip(r * 1.4, 0, 1)
        sh = cv2.GaussianBlur(sh, (0, 0), 1.0) * (1 - mix) + soft * mix
        sh = sh * np.clip(1.15 - 0.6 * r, 0, 1)                      # דעיכה לקצה
        acc = np.maximum(acc, sh * g['str'] * (1 + DARK_FLICK * flick))
    return cv2.resize(acc, (W, H), interpolation=cv2.INTER_LINEAR)


def flick_at(ts, seed=1, i=0):
    """הבהוב האש וסחף נטייתה – מאותו מחולל של firelight (still_to_motion.firelight_flicker), כך שהצל והאור מסונכרנים."""
    import still_to_motion as S
    f, j = S.firelight_flicker(ts, i, seed)
    return float(np.clip(f, -1, 1)), float(2 * j - 1)


def mean_map(st, dur, seed=1):
    if st['mean'] is None:
        acc = None
        for k in range(MEAN_N):
            f, s = flick_at(dur * (k + 0.5) / MEAN_N, seed)
            m = shadow_map(st, f, s); acc = m if acc is None else acc + m
        st['mean'] = acc / MEAN_N
    return st['mean']


def delta(st, ts, dur, seed=1, mode='mod'):
    """שדה הכפל לבהירות (H,W): 1 − שינוי. mod – S(t) − S̄ (ממוצע אפס); cast – גם הצל הממוצע עצמו."""
    f, s = flick_at(ts, seed)
    S_t = shadow_map(st, f, s)
    Sm = mean_map(st, dur, seed)
    d = MOD_GAIN * (S_t - Sm) * DARK
    if mode == 'cast': d = d + Sm * DARK
    d = d * st['amp'] * (1 - st['figm'])                           # לא על הדמות עצמה
    d = CLAMP * np.tanh(d / CLAMP)
    return (1 - d).astype(np.float32), d


def anchor_px(st, ts, seed=1):
    """המרחק (פיקסלים) בין שורש הצל (הנקודה הכהה הקרובה לרגליים) לכפות הרגליים – לכל דמות, המרבי."""
    f, s = flick_at(ts, seed)
    S_t = shadow_map(st, f, s)
    worst = 0.0
    for g in st['figs']:
        if g['str'] <= 0.01: continue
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
