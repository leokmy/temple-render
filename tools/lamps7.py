# -*- coding: utf-8 -*-
"""lamps7.py (T-664, הממציא, לילה לב) – שבעת נרות המנורה חיים, כל נר לעצמו.

עד עכשיו (T-462) המנורה הוקפאה כגוף אחד: הנרות עמדו כמו בתמונה, בלי שום תנועה – "שקופית". כאן לכל אחד משבעת הנרות
שלהבת משלו: הבהוב בהירות (שלוש תדירויות ופאזות שונות לכל נר), נשימה אנכית של הלהבה (מתיחה מן הפתילה ומעלה, הפתילה
במקומה) ונטייה זעירה לצד – זעירה, כי ההיכל סגור ואין בו רוח. סביב כל נר הילה חמה מהבהבת שמאירה את הבזך והקנה.

הלכה (מחייב):
- "אל מול פני המנורה יאירו שבעת הנרות" (במדבר ח,ב); שבעה נרות – רמב"ם הלכות בית הבחירה ג,ב (אומת ב-data/texts).
- אף נר אינו כבה: רצפת הבהירות (FLOOR) – לעולם לא פחות מ-94% מבהירות הנר במקור. הנר המערבי – "ממנה היה מדליק"
  (מנחות פו,ב) – אינו שונה בזה מן השאר בסרט: כולם דולקים בכל פריים.
- מספר הנרות נבדק בכל פריים (count_lamps של still_to_motion) – 7 ולא אחר; להבה לא "מתפצלת" ולא מתמזגת.
- לא נוסף אדום רווי (אין דם; T-464) – גוון ההילה כתום-צהוב.

T-692 (הממציא, לילה לג) – מצב "הטבה": --lamps_lit 0000011 (משמאל לימין במסך; 1 = דולק). נר כבוי – הלהבה מוסרת (inpaint)
  ונשארת פתילה כהה, בלי הילה ובלי ברק על הזהב. --lamps_ignite 1.2,1.9,... – זמני ההדלקה מחדש של הכבויים (משמאל לימין):
  הלהבה צומחת מן הפתילה בתוך IGNITE_S שניות. הלכה: "נכנס ומצא שני נרות מזרחיים דולקים, מדשן את השאר" (תמיד ג,ט; ו,א);
  "כל נר שכבה מסיר הפתילה ... ומדליק נר שכבה. והדלקת הנרות היא הטבתם" (רמב"ם תמידין ומוספין ג,יב); "שאר הנרות כל נר
  שכבה מהן מדליקו מנר חברו" (שם ג,יג). אומת ב-data/texts. איזה צד הוא המזרח – לפי זווית המצלמה (ראה --lamps_lit).
  סדר ההדלקה מחדש בין חמשת הנרות אינו מפורש במקורות שבדקנו – בחירה קולנועית בלבד.
  הבדיקה בכל פריים סופרת את מספר הדולקים הנדרש באותו רגע (lit_count), לא 7.
T-693 (לילה לג) – אור כל נר על הזהב ועל הרצפה: הבהוב כל נר מניע ברק מקומי משלו על הגביע והקנה שמתחתיו (רק פיקסלים
  מוזהבים), ופס השתקפות מהבהב ברצפה מתחת לכל נר (floor_y). נר כבוי – הזהב סביבו מתעמעם. "מנורה של זהב טהור" (שמות כה,לא).
  info לכל נר כולל glint – שינוי הבהירות הממוצע באזור הברק שלו (בדיקה: מתאם ל-gain ≥ GLINT_CORR_MIN).

שימוש: still_to_motion.py --protect menorah --fx lamps7[,dust,...]  (ראה render_shot); או ישירות:
  lamps = find_flames(img, box); fl = LampFlicker(len(lamps), seed); col = apply_lamps(col, screen_lamps, fl, t)
"""
import math
import numpy as np
import cv2

FLOOR = 0.94          # רצפת הבהירות לכל נר – "אף נר לא כבה"
AMP = 0.07            # עוצמת ההבהוב (שבר מן הבהירות)
STRETCH = 0.08        # נשימת הלהבה: ±8% בגובה
SWAY = 0.06           # נטייה מרבית של קצה הלהבה – שבר מגובה הלהבה (היכל סגור – כמעט אין רוח)
HALO = 0.10           # עוצמת ההילה החמה סביב כל נר
CORR_MAX = 0.6        # FAIL: מתאם גבוה מזה בין שני נרות – "הבהוב גלובלי" ולא נר-נר
HALO_TINT = np.array([0.30, 0.62, 1.0], np.float32)   # BGR – כתום-צהוב, לא אדום
GLINT = 0.17          # T-693: עוצמת הברק על הזהב ליחידת הבהוב (o ∈ [-1,1])
GLINT_OFF = 0.18      # T-693: עמעום הזהב סביב נר כבוי
FLOOR_REFLECT = 0.10  # T-693: פס ההשתקפות ברצפה ליחידת הבהוב
GLINT_TINT = np.array([0.55, 0.85, 1.0], np.float32)  # BGR – זהב חם
GLINT_CORR_MIN = 0.7  # T-693: מתאם מזערי בין ברק הנר לבין ההבהוב שלו
IGNITE_S = 0.5        # T-692: משך צמיחת הלהבה מן הפתילה בהדלקה מחדש (שניות)


def _v(img):
    i8 = img if img.dtype == np.uint8 else np.clip(img * 255, 0, 255).astype(np.uint8)
    return cv2.cvtColor(i8, cv2.COLOR_BGR2HSV)[..., 2].astype(np.float32) / 255


def find_flames(img, box, clusters=None):
    """לכל אשכול נר (lamp_clusters) – הלהבה עצמה: מרכז x, קצה עליון (tip), בסיס (base – הפתילה), רוחב וגובה (פיקסלים).
    הלהבה = הרכיב הבהיר הגדול ביותר ברצועה העליונה של תיבת המנורה, בתוך עמודת האשכול."""
    if clusters is None:
        import still_to_motion as s2m
        clusters = s2m.lamp_clusters(img, box)
    if not clusters: return []
    v = _v(img); H, Wd = v.shape
    x0, y0, x1, y1 = [int(round(t)) for t in box]
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, Wd), min(y1, H)
    vb = v[y0:y1, x0:x1]
    # אותו סף כמו lamp_clusters (ליבת הלהבה – הבהירה ביותר בתיבה; הבזכים המוזהבים כהים ממנה)
    thr = max(0.62, float(np.quantile(vb, 0.995)) * 0.88)
    n, lab, st, cen = cv2.connectedComponentsWithStats((vb >= thr).astype(np.uint8))
    out = []
    for xa, xb, _ in clusters:
        cand = [k for k in range(1, n) if xa - 2 <= x0 + cen[k][0] <= xb + 2 and st[k, 4] >= 3]
        if not cand: continue
        k = min(cand, key=lambda k: st[k, 1])                  # העליון שבאשכול – הלהבה (לא השתקפות בגביע)
        bx, by, bw, bh, _ = st[k]
        fw, fh = max(3.0, float(bw)), max(5.0, float(bh))
        cx = x0 + float(cen[k][0])
        tip = y0 + float(by); base = y0 + float(by + bh)
        # הלהבה הנראית גבוהה ורחבה מעט מן הליבה הלבנה (שוליים כתומים): +35% כלפי מעלה, +15% כלפי מטה (הפתילה)
        out.append(dict(cx=cx, tip=tip - 0.35 * fh, base=base + 0.15 * fh, w=fw, h=fh * 1.5,
                        peak=float(vb[lab == k].max())))
    return sorted(out, key=lambda q: q['cx'])


class LampFlicker:
    """לכל נר: שלוש תדירויות (רעד מהיר 7–12 הרץ, נדנוד 2–4, סחף 0.3–0.9) ופאזות משלו – נרות בלתי תלויים.
    state(i, t) → (gain ≥ FLOOR, stretch, sway[שבר מן הגובה])."""

    def __init__(self, n, seed=1, amp=AMP, floor=FLOOR, stretch=STRETCH, sway=SWAY):
        r = np.random.RandomState(1000 + seed)
        self.n, self.amp, self.floor, self.st, self.sw = n, amp, floor, stretch, sway
        # תדירויות ברצועות נפרדות (מעורבבות בין הנרות) – כך הנרות אינם מתואמים גם בשוט קצר של 3–4 שניות
        band = lambda a, b: r.permutation(np.linspace(a, b, n)) + r.uniform(-0.15, 0.15, n) * (b - a) / max(n, 2)
        self.f = np.stack([band(7, 12), band(2, 4), band(0.3, 0.9)], 1)
        self.ph = r.uniform(0, 2 * math.pi, (n, 6))
        self.fs = np.stack([r.uniform(0.5, 1.1, n), r.uniform(1.8, 3.2, n)], 1)

    def _osc(self, i, t, k0):
        f = self.f[i]; p = self.ph[i]
        return (0.45 * math.sin(2 * math.pi * f[0] * t + p[k0]) + 0.35 * math.sin(2 * math.pi * f[1] * t + p[k0 + 1])
                + 0.20 * math.sin(2 * math.pi * f[2] * t + p[k0 + 2]))

    def state(self, i, t):
        o = self._osc(i, t, 0)
        gain = max(self.floor, 1.0 + self.amp * o)
        stretch = 1.0 + self.st * (0.6 * o + 0.4 * self._osc(i, t * 0.83, 3))
        fs = self.fs[i]
        sway = self.sw * (0.65 * math.sin(2 * math.pi * fs[0] * t + self.ph[i, 4]) + 0.35 * math.sin(2 * math.pi * fs[1] * t + self.ph[i, 5]))
        return gain, stretch, sway

    def series(self, t):
        return np.array([[self.state(i, x)[0] for i in range(self.n)] for x in t])


def parse_lit(spec, n):
    """'0000011' → [0,0,0,0,0,1,1]. None/'' → כולם דולקים. אורך שונה מ-n – שגיאה (לא "משלימים")."""
    if not spec: return [1] * n
    v = [int(c) for c in str(spec).strip() if c in '01']
    if len(v) != n: raise ValueError('lamps_lit: %d ספרות ולא %d נרות' % (len(v), n))
    return v


class LitSchedule:
    """לכל נר: שבר "דולק" a(t) ∈ [0,1]. lit – המצב בתחילת השוט; ignite – זמני ההדלקה מחדש של הכבויים (משמאל לימין)."""

    def __init__(self, lit, ignite=(), dur_s=IGNITE_S):
        self.lit = list(lit); self.dur = dur_s
        off = [i for i, v in enumerate(self.lit) if not v]
        self.t_on = {i: float(t) for i, t in zip(off, ignite)}

    def frac(self, i, t):
        if self.lit[i]: return 1.0
        t0 = self.t_on.get(i)
        if t0 is None or t < t0: return 0.0
        x = min(1.0, (t - t0) / max(self.dur, 1e-6))
        return x * x * (3 - 2 * x)                                   # smoothstep – הלהבה צומחת בעדינות

    def count(self, t):
        """מספר הנרות הדולקים "בעליל" ברגע t (a ≥ 0.5) – זה שהבדיקה סופרת."""
        return sum(1 for i in range(len(self.lit)) if self.frac(i, t) >= 0.5)

    def settled(self, t, tol=0.15):
        """True כשאף נר אינו באמצע הדלקה (הספירה בפריים הזה חד-משמעית)."""
        return all(not (tol < self.frac(i, t) < 1 - tol) for i in range(len(self.lit)))


def _gold(p):
    """מסכה רכה של פיקסלים מוזהבים (BGR float 0..1): גוון 8–34 (OpenCV), רוויה ובהירות בינוניות ומעלה."""
    i8 = np.clip(p * 255, 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(i8, cv2.COLOR_BGR2HSV).astype(np.float32)
    hue = hsv[..., 0]; sat = hsv[..., 1] / 255; val = hsv[..., 2] / 255
    return (np.clip(1 - np.abs(hue - 21) / 13, 0, 1) * np.clip((sat - 0.25) / 0.25, 0, 1) * np.clip((val - 0.18) / 0.25, 0, 1))


def apply_glints(col, lamps, fl, t, lit=None, floor_y=None, glint=GLINT, glint_off=GLINT_OFF, reflect=FLOOR_REFLECT):
    """T-693: לכל נר – ברק מהבהב על הזהב שמתחתיו ופס השתקפות ברצפה (מתחת ל-floor_y). מחזיר (col, glints[i])."""
    H, W = col.shape[:2]
    out = []
    for i, L in enumerate(lamps):
        g, _, _ = fl.state(i, t)
        a = 1.0 if lit is None else lit[i]
        o = (g - 1.0) / max(fl.amp, 1e-6)                             # ההבהוב של הנר הזה ∈ [-1,1] (חתוך מלמטה ברצפה)
        h, w = max(L['h'], 3.0), max(L['w'], 2.0)
        x0 = int(max(0, L['cx'] - max(4 * w, 1.5 * h))); x1 = int(min(W, L['cx'] + max(4 * w, 1.5 * h) + 1))
        y0 = int(max(0, L['base'] - 0.2 * h)); y1 = int(min(H, L['base'] + 5 * h + 1))
        meas = 0.0
        if x1 - x0 > 3 and y1 - y0 > 3:
            p = col[y0:y1, x0:x1]
            X, Y = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32))
            sx = max(2 * w, 0.7 * h); sy = 2.5 * h
            wgt = np.exp(-((X - L['cx']) ** 2) / (2 * sx * sx) - ((Y - (L['base'] + 0.8 * h)) ** 2) / (2 * sy * sy)) * _gold(p)
            d = wgt * (a * glint * o - (1 - a) * glint_off)
            pre = float((p * wgt[..., None]).sum()) / max(float(wgt.sum()), 1e-6)
            col[y0:y1, x0:x1] = p * (1 + d[..., None] * GLINT_TINT)
            post = float((col[y0:y1, x0:x1] * wgt[..., None]).sum()) / max(float(wgt.sum()), 1e-6)
            meas = post / max(pre, 1e-6) - 1
        if floor_y is not None and floor_y < H - 4 and reflect > 0:
            fy = int(max(0, floor_y)); fx0 = int(max(0, L['cx'] - 4 * w)); fx1 = int(min(W, L['cx'] + 4 * w + 1))
            if fx1 - fx0 > 3:
                q = col[fy:, fx0:fx1]
                X, Y = np.meshgrid(np.arange(fx0, fx1, dtype=np.float32), np.arange(fy, H, dtype=np.float32))
                spec = np.clip((q.max(axis=2) - 0.12) / 0.5, 0, 1)        # רק רצפה שכבר מבריקה – לא ממציאים מראה
                ww = np.exp(-((X - L['cx']) ** 2) / (2 * (1.2 * w + 2) ** 2)) * np.exp(-(Y - fy) / max(0.35 * (H - fy), 1)) * spec
                col[fy:, fx0:fx1] = q * (1 + (ww * a * reflect * o)[..., None] * GLINT_TINT)
        out.append(meas)
    return col, out


def max_corr(series):
    """המתאם המרבי בין שני נרות (עמודות) – בדיקה שההבהוב נר-נר ולא גלובלי."""
    s = np.asarray(series, np.float64)
    if s.shape[1] < 2: return 0.0
    s = s - s.mean(0); sd = s.std(0); sd[sd < 1e-9] = 1e-9
    c = (s.T @ s) / len(s) / np.outer(sd, sd)
    np.fill_diagonal(c, 0)
    return float(np.abs(c).max())


def apply_lamps(col, lamps, fl, t, halo=HALO, lit=None):
    """col: פריים float BGR 0..1 (נכתב במקום ומוחזר). lamps: רשימת להבות בקואורדינטות המסך (cx, tip, base, w, h).
    lit (T-692): לכל נר שבר "דולק" 0..1 (None = כולם דולקים). נר כבוי – הלהבה מוסרת ונשארת פתילה כהה.
    מחזיר (col, info): info = לכל נר (gain, peak_ratio) – peak_ratio = הבהירות המרבית בליבה אחרי/לפני (בדיקת "לא כבה");
    לנר שאינו דולק במלואו peak_ratio = None (הבדיקה אינה חלה עליו)."""
    H, W = col.shape[:2]
    info = []
    def _win(L):
        h, w = L['h'], L['w']; hw = max(2.5 * w, 2.2 * h)               # ההילה דועכת לאפס בתוך החלון (בלי "בלוקים")
        return (int(max(0, L['cx'] - hw)), int(max(0, L['tip'] - 1.4 * h)),
                int(min(W, L['cx'] + hw + 1)), int(min(H, L['base'] + 1.2 * h + 1)))
    orig = None
    if lit is not None and min(lit) < 1:      # T-692: מעבר מקדים – כל הנרות הכבויים מוסרים (ברצף, כך ששכן אינו "מחזיר" להבה)
        orig = col.copy()
        for i, L in enumerate(lamps):
            a = float(lit[i])
            if a >= 1: continue
            px0, py0, px1, py1 = _win(L)
            if px1 - px0 < 4 or py1 - py0 < 4: continue
            d_, ms_ = extinguish(col[py0:py1, px0:px1], L, px0, py0)
            k_ = ((1 - a) * ms_)[..., None]
            col[py0:py1, px0:px1] = col[py0:py1, px0:px1] * (1 - k_) + d_ * k_
    for i, L in enumerate(lamps):
        gain, stretch, sway = fl.state(i, t)
        a = 1.0 if lit is None else float(lit[i])
        if a < 1: stretch = stretch * (0.25 + 0.75 * a)              # T-692: הלהבה צומחת מן הפתילה
        h, w = L['h'], L['w']
        px0, py0, px1, py1 = _win(L)
        if px1 - px0 < 4 or py1 - py0 < 4: info.append((gain, 1.0 if a >= 1 else None)); continue
        if a <= 0: info.append((gain, None)); continue                  # כבוי לגמרי – אין להבה, אין הילה
        patch = col[py0:py1, px0:px1]
        before_peak = float((orig if orig is not None else col)[py0:py1, px0:px1].max())
        X, Y = np.meshgrid(np.arange(px0, px1, dtype=np.float32), np.arange(py0, py1, dtype=np.float32))
        yrel = np.clip((L['base'] - Y) / max(h, 1), 0, 1.6)          # 0 בפתילה, 1 בקצה
        sy = L['base'] - (L['base'] - Y) / stretch                     # מתיחה מן הפתילה ומעלה – הפתילה במקומה
        sx = X - sway * h * yrel ** 1.5                                 # הקצה נוטה, הבסיס עומד
        warped = cv2.remap(orig if orig is not None else col, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # מסכה רכה סביב הלהבה בלבד (אליפסה מן הפתילה עד מעל הקצה) – הקנה והבזך אינם מעוותים
        ex = (X - L['cx']) / (1.6 * w + 2); ey = (Y - (L['base'] - 0.55 * h)) / (0.85 * h + 2)
        m = np.clip(1.5 - (ex * ex + ey * ey), 0, 1)[..., None] * (Y <= L['base'] + 1)[..., None]
        if a < 1:                                                       # T-692: הלהבה הנדלקת – רק בחלקה (ובנמוך, מן הפתילה)
            m = m * a
        newp = patch * (1 - m) + warped * m
        # הבהוב הבהירות – רק על הלהבה (פיקסלים בהירים בתוך המסכה)
        bright = np.clip((newp.max(axis=2, keepdims=True) - 0.45) / 0.35, 0, 1) * m
        newp = newp * (1 + (gain - 1) * bright)
        # הילה חמה מהבהבת סביב הנר – מאירה את הבזך והקנה
        r2 = ((X - L['cx'] - 0.3 * sway * h) ** 2 + (Y - (L['base'] - 0.5 * h)) ** 2) / (2 * (0.6 * h) ** 2)
        win = (np.sin(np.pi * np.clip((X - px0) / max(px1 - px0 - 1, 1), 0, 1)) *
               np.sin(np.pi * np.clip((Y - py0) / max(py1 - py0 - 1, 1), 0, 1)))          # חלון רך: 0 בשולי החלון
        hal = (np.exp(-r2) * win * halo * a * (1.0 + 4.0 * (gain - 1)))[..., None]
        newp = newp + hal * HALO_TINT * (1 - bright)
        col[py0:py1, px0:px1] = newp
        info.append((gain, float(newp.max()) / max(before_peak, 1e-6) if a >= 1 else None))
    return col, info


def extinguish(patch, L, px0, py0):
    """T-692: נר כבוי – הלהבה (אליפסה מן הפתילה עד מעל הקצה) מוסרת ב-inpaint מן הסביבה; פתילה כהה קטנה במקומה."""
    ph, pw = patch.shape[:2]
    m = np.zeros((ph, pw), np.uint8)
    cx, cy = L['cx'] - px0, (L['base'] - 0.5 * L['h']) - py0
    cv2.ellipse(m, (int(round(cx)), int(round(cy))), (int(round(0.9 * L['w'] + 2)), int(round(0.62 * L['h'] + 2))), 0, 0, 360, 255, -1)
    # גם ההילה הבהירה שבמקור סביב הלהבה (פיקסלים בהירים מאוד שנוגעים בה)
    v = patch.max(axis=2)
    near = cv2.dilate(m, np.ones((5, 5), np.uint8)) > 0
    m[(v > 0.8) & near] = 255
    i8 = np.clip(patch * 255, 0, 255).astype(np.uint8)
    r = max(3, int(round(0.4 * L['w'] + 2)))
    out = cv2.inpaint(i8, cv2.dilate(m, np.ones((3, 3), np.uint8)), r, cv2.INPAINT_TELEA).astype(np.float32) / 255
    # האזור שמולא – כהה מעט (אין להבה שמאירה אותו): לא בהיר מן החציון שסביבו
    ring = (cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0) & (m == 0)
    if ring.any():
        cap = float(np.median(out.max(axis=2)[ring]))
        mm = (m > 0)[..., None]
        vv = out.max(axis=2, keepdims=True)
        out = np.where(mm & (vv > cap), out * (cap / np.maximum(vv, 1e-6)), out)
    wx, wy = int(round(cx)), int(round(L['base'] - py0 - 0.12 * L['h']))
    cv2.ellipse(out, (wx, wy), (max(1, int(round(0.10 * L['w']))), max(1, int(round(0.07 * L['h'])))), 0, 0, 360, (0.07, 0.10, 0.13), -1)
    ms = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)).astype(np.float32) / 255, (0, 0), 1.5)
    return out, np.clip(ms * 1.3, 0, 1)


def lit_count_screen(col, lamps, lit_mask, thr_rel=0.85, ignore=()):
    """T-692/T-694: בפלט – כמה מן הנרות שאמורים לדלוק אכן נראים להבה נפרדת: בהירות שיא בעמודת הנר (ברצועת הלהבה)
    גבוהה מן הבהירות באמצע הדרך לשכנו. ignore – נרות שבתחילת הדלקה (0 < a < 0.5): לא נספרים כ"כבוי זוהר". מחזיר (n_lit_seen, n_dark_bright): דולקים שנראו, וכבויים שעדיין זוהרים."""
    H, W = col.shape[:2]
    v = col.max(axis=2) if col.dtype != np.uint8 else col.max(axis=2).astype(np.float32) / 255
    peaks = []
    for L in lamps:
        y0 = int(max(0, L['tip'])); y1 = int(min(H, L['base'] + 1))
        xa = int(max(0, L['cx'] - max(1.0, 0.6 * L['w']))); xb = int(min(W, L['cx'] + max(1.0, 0.6 * L['w']) + 1))
        peaks.append(float(v[y0:y1, xa:xb].max()) if y1 > y0 and xb > xa else 0.0)
    ref = max([p for p, m in zip(peaks, lit_mask) if m] or [max(peaks or [1.0])])
    seen = sum(1 for p, m in zip(peaks, lit_mask) if m and p >= thr_rel * ref)
    dark_bright = sum(1 for j, (p, m) in enumerate(zip(peaks, lit_mask)) if not m and j not in ignore and p >= thr_rel * ref)
    return seen, dark_bright


def to_screen(lamps, W_, cam, d):
    """העברת הלהבות (במרחב המקור) למסך דרך Warper.point – המנורה קשיחה (עומק אחיד d לכל נר)."""
    out = []
    for i, L in enumerate(lamps):
        dd = d[i] if hasattr(d, '__len__') else d
        bx, by = W_.point(L['cx'], L['base'], dd, cam)
        tx, ty = W_.point(L['cx'], L['tip'], dd, cam)
        s = max(by - ty, 1.0) / max(L['base'] - L['tip'], 1.0)
        out.append(dict(cx=bx, tip=ty, base=by, w=L['w'] * s, h=by - ty, peak=L['peak']))
    return out
