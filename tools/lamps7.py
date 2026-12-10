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

T-759 (הממציא, לילה לו) – נר שכבוי כבר בתמונת המקור (K33b: שניים דולקים, חמישה כבויים): find_flames רואה רק להבות, ולכן
  --lamp_heads "x1,..,x7@y" (או "x:y,..." או auto – find_heads_by_cups, לפי הגביעים המוזהבים) נותן את שבעת ראשי הקנים;
  merge_heads משייך כל להבה לקנה שלה, ולכבויים – נר src_dark בלי הסרה, שנדלק (ignite_dark) מלהבת הנר הדולק הקרוב (אור
  עודף מעל הרקע שלו, screen), צומח מן הפתילה. הלכה: "ומדליק נר שכבה" (רמב"ם תמידין ומוספין ג,יב); "שאר הנרות ... מדליקו
  מנר חברו" (שם ג,יג) – הלהבה נלקחת מנר דולק ממש. 7 ראשים בכל פריים; הספירה לפי LitSchedule.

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
HALO_RING = (1.0, 1.5)   # T-721: טבעת הבדיקה סביב נר כבוי (בגבהי להבה)
HALO_FAR = (3.0, 4.0)    # T-721: הרקע הרחוק
HALO_RATIO_MAX = 1.05    # T-721: FAIL אם הטבעת בהירה מן הרקע הרחוק ביותר מזה (נר כבוי – בלי אור)
DEHALO_R = (1.8, 3.2)   # T-721: מודל ההילה – משקל מלא עד 1.8 גבהים, דועך לאפס ב-3.2; הרקע נמשך מ-3.0 ומעלה
DEHALO_KEEP = 0.20       # T-721: הסרת ההילה לא תחשיך פיקסל מתחת ל-20% מערכו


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


def apply_lamps(col, lamps, fl, t, halo=HALO, lit=None, dehalo_on=True):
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
        for i, L in enumerate(lamps):                # T-721: קודם ההילה שבמקור (מודל רדיאלי, מן המקור) – ואז הלהבה
            a = float(lit[i])
            if a >= 1 or not dehalo_on or L.get('src_dark'): continue
            (hx0, hy0, hx1, hy1), dl = dehalo(orig, lamps, i, lit)
            col[hy0:hy1, hx0:hx1] -= (1 - a) * dl
        for i, L in enumerate(lamps):
            a = float(lit[i])
            if a >= 1 or L.get('src_dark'): continue          # T-759: נר שכבוי כבר במקור – אין מה להסיר
            px0, py0, px1, py1 = _win(L)
            if px1 - px0 < 4 or py1 - py0 < 4: continue
            d_, ms_ = extinguish(col[py0:py1, px0:px1], L, px0, py0)
            k_ = ((1 - a) * ms_)[..., None]
            col[py0:py1, px0:px1] = col[py0:py1, px0:px1] * (1 - k_) + d_ * k_
    if orig is None and any(L.get('src_dark') for L in lamps): orig = col.copy()
    info = [None] * len(lamps)
    for i, L in enumerate(lamps):
        if not L.get('src_dark'): continue
        info[i] = (fl.state(i, t)[0], None)
    for i, L in enumerate(lamps):
        if L.get('src_dark'): continue      # T-759: נרות שכבויים במקור – אחרי כל השאר (ראה למטה)
        gain, stretch, sway = fl.state(i, t)
        a = 1.0 if lit is None else float(lit[i])
        if a < 1: stretch = stretch * (0.25 + 0.75 * a)              # T-692: הלהבה צומחת מן הפתילה
        h, w = L['h'], L['w']
        px0, py0, px1, py1 = _win(L)
        if px1 - px0 < 4 or py1 - py0 < 4: info[i] = (gain, 1.0 if a >= 1 else None); continue
        if a <= 0: info[i] = (gain, None); continue                  # כבוי לגמרי – אין להבה, אין הילה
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
        info[i] = (gain, float(newp.max()) / max(before_peak, 1e-6) if a >= 1 else None)
    if any(L.get('src_dark') for L in lamps):
        # T-759: הבסיס לבדיקת "כבוי זוהר" – אחרי ההילות והברק של הנרות הדולקים (כף מבריקה ליד נר דולק קולטת את אורו)
        dark_refs(col, lamps)
        for i, L in enumerate(lamps):
            if not L.get('src_dark'): continue
            a = 1.0 if lit is None else float(lit[i])
            if a > 0:
                gain, stretch, sway = fl.state(i, t)
                col, _ = ignite_dark(col, orig, lamps, i, a, gain, stretch, sway)
    return col, info


def _halo_geom(shape, lamps, i, r_out=HALO_FAR[1]):
    """חלון סביב נר i (עד r_out גבהים) + מרחק מנורמל (בגבהי להבה) + מסכת "שייך לנר הזה" (ורונוי בין הנרות, מעל הפתילה)."""
    H, W = shape[:2]; L = lamps[i]; h = max(L['h'], 4.0)
    cy = L['base'] - 0.5 * L['h']; R = r_out * h + 2
    x0, x1 = int(max(0, L['cx'] - R)), int(min(W, L['cx'] + R + 1))
    y0, y1 = int(max(0, cy - R)), int(min(H, cy + R + 1))
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.hypot(X - L['cx'], Y - cy) / h
    own = np.ones_like(d, bool)
    for j, M in enumerate(lamps):                      # פיקסלים קרובים יותר לנר אחר – שייכים לו (ולהילה שלו, שנשארת)
        if j == i: continue
        dj = np.hypot(X - M['cx'], Y - (M['base'] - 0.5 * M['h'])) / max(M['h'], 4.0)
        own &= dj > d
    upper = Y <= L['base']                             # מעל הפתילה – בלי הגביע והקנה המוזהבים
    return (x0, y0, x1, y1), d, own & upper, Y


def halo_ratio(col, lamps, i):
    """T-721 בדיקה: בהירות ממוצעת בטבעת 1–1.5 גבהים סביב נר i ÷ הרקע הרחוק (3–4 גבהים), רק מעל הפתילה ובתחום הנר."""
    (x0, y0, x1, y1), d, sel, _ = _halo_geom(col.shape, lamps, i)
    v = col[y0:y1, x0:x1].max(axis=2)
    ring = sel & (d >= HALO_RING[0]) & (d <= HALO_RING[1]); far = sel & (d >= HALO_FAR[0]) & (d <= HALO_FAR[1])
    if ring.sum() < 8 or far.sum() < 8: return None
    return float(v[ring].mean()) / max(float(v[far].mean()), 1e-4)


def dehalo(col, lamps, i, lit=None):
    """T-721: ההילה שבתמונת המקור סביב להבה (פיזור האור באוויר ובעדשה) – מודל אור רך, לא תיקון פיקסל-פיקסל:
    1. רקע בלי הילה: קונבולוציה מנורמלת (טשטוש רחב, σ = גובה להבה) של התמונה כשהעיגול d < 2.2 גבהים מוסתר – כך הרקע
       "נמשך" פנימה מן הקיר שסביב, בבהירות המקומית שלו (קיר זהב משמאל, פרוכת כהה במרכז).
    2. ההילה = העודף של התמונה על הרקע, מוחלק (σ = 0.35 גובה) – רק התדר הנמוך; המרקם (רקמת הפרוכת, פסי הזהב) נשאר.
    3. משקל: 1 עד 1.6 גבהים, דועך ל-0 ב-2.4; רק מעל הפתילה (מעבר רך של 0.3 גובה) – הגביע והקנה המוזהבים אינם נוגעים
       (העמעום שלהם – apply_glints); ובתחום הנר הזה בלבד (מעבר רך מול נר שכן – ההילה שלו נשארת).
    מחזיר (תיבה, דלתא) – מה להחסיר מן החלון כשהנר כבה. לעולם לא מחשיך פיקסל מתחת ל-DEHALO_KEEP מערכו."""
    box, d, _, Y = _halo_geom(col.shape, lamps, i)
    x0, y0, x1, y1 = box
    L = lamps[i]; h = max(L['h'], 4.0)
    p = col[y0:y1, x0:x1].astype(np.float32)
    if p.shape[0] < 8 or p.shape[1] < 8: return box, np.zeros_like(p)
    X = np.mgrid[y0:y1, x0:x1][1].astype(np.float32)
    # מקורות הרקע: קיר/פרוכת רחוקים מעל הפתילה – לא הגביעים והקנים המוזהבים שמתחת, ולא הילת נר שכן (רחוק מכל להבה)
    src_ok = (d >= DEHALO_R[1] - 0.2) & (Y <= L['base'])
    for j, M in enumerate(lamps):
        if j == i: continue
        src_ok &= np.hypot(X - M['cx'], Y - (M['base'] - 0.5 * M['h'])) / max(M['h'], 4.0) >= DEHALO_R[1] - 0.2
    hole = src_ok.astype(np.float32)
    sg = max(2.0, 1.2 * h)
    num = cv2.GaussianBlur(p * hole[..., None], (0, 0), sg, borderType=cv2.BORDER_REFLECT)
    den = cv2.GaussianBlur(hole, (0, 0), sg, borderType=cv2.BORDER_REFLECT)[..., None]
    bg = num / np.maximum(den, 1e-3)
    # במקום שהטשטוש לא הגיע (den קטן) – אין הערכה; משקל אפס
    conf = (den[..., 0] > 1e-5).astype(np.float32)       # הממוצע המנורמל תקף גם הרחק מן המקורות (רק לא באפס מוחלט)
    ex = np.maximum(p - bg, 0)
    ex = cv2.GaussianBlur(ex, (0, 0), max(1.0, 0.2 * h), borderType=cv2.BORDER_REFLECT)
    w = np.clip((DEHALO_R[1] - d) / (DEHALO_R[1] - DEHALO_R[0]), 0, 1)
    w = w * np.clip((L['base'] + 0.15 * h - Y) / (0.3 * h), 0, 1)             # מעל הפתילה בלבד, מעבר רך
    for j, M in enumerate(lamps):                                        # חלוקה בין הנרות: כל פיקסל מוחסר פעם אחת; שכן דולק – ההילה שלו נשארת
        if j == i: continue
        dj = np.hypot(X - M['cx'], Y - (M['base'] - 0.5 * M['h'])) / max(M['h'], 4.0)
        wid = 0.4 if (lit is None or float(lit[j]) <= 0) else 1.0           # שכן דולק – מעבר רחב (בלי "קו" בהילה שלו)
        w = w * np.clip((dj - d) / wid + 0.5, 0, 1)
    delta = ex * (w * conf)[..., None]
    delta = np.minimum(delta, p * (1 - DEHALO_KEEP))
    return box, delta.astype(np.float32)


def extinguish(patch, L, px0, py0):
    """T-692: נר כבוי – הלהבה מוסרת ופתילה כהה קטנה במקומה.
    T-721 (לילה לד): (א) המסכה – אליפסה מעט מעל הקצה ועד שפת הגביע (לא נכנסת לשפה – בלי "חריץ" בגביע), ועוד שרידי קצה
    בהירים בעמודת הלהבה; (ב) המילוי – לא inpaint (שמשך את ההילה הכתומה פנימה ויצר "ביצה" בהירה) אלא קונבולוציה מנורמלת
    של הסביבה (אחרי dehalo) – התדר הנמוך – ועליו המרקם של הקיר/הפרוכת שמעל (הפסים האנכיים ממשיכים); (ג) תקרה – לא בהיר
    מחציון הטבעת; (ד) מעבר רך (σ ≈ 0.1 גובה) – בלי "ביצה" חדה."""
    ph, pw = patch.shape[:2]
    m = np.zeros((ph, pw), np.uint8)
    cx = L['cx'] - px0
    top, bot = L['tip'] - 0.15 * L['h'] - py0, L['base'] - 0.06 * L['h'] - py0
    cy, ry = 0.5 * (top + bot), 0.5 * (bot - top)
    cv2.ellipse(m, (int(round(cx)), int(round(cy))), (int(round(0.85 * L['w'] + 2)), int(round(ry + 1))), 0, 0, 360, 255, -1)
    v = patch.max(axis=2)
    col_ = np.zeros_like(m); x0_, x1_ = int(max(0, cx - L['w'])), int(min(pw, cx + L['w'] + 1))
    col_[int(max(0, top - 1.0 * L['h'])):int(max(0, bot)), x0_:x1_] = 1
    vr = np.median(v[cv2.dilate(m, np.ones((15, 15), np.uint8)) == 0]) if (m == 0).any() else 0.2
    m[(v > max(0.55, vr + 0.3)) & (col_ > 0)] = 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    above = (np.arange(ph)[:, None] < (L['base'] - py0 - 0.1 * L['h'])) & np.ones((1, pw), bool)   # בלי הגביע המוזהב
    hole = ((m == 0) & above).astype(np.float32)
    sg = max(1.5, 0.45 * L['h'])
    num = cv2.GaussianBlur(patch * hole[..., None], (0, 0), sg, borderType=cv2.BORDER_REFLECT)
    den = cv2.GaussianBlur(hole, (0, 0), sg, borderType=cv2.BORDER_REFLECT)[..., None]
    lf = num / np.maximum(den, 1e-3)                        # התדר הנמוך – מן הסביבה (אחרי dehalo)
    ring = (cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0) & (m == 0) & above
    if ring.any():
        cap = float(np.quantile(patch[ring].max(axis=1), 0.5))
        fv = lf.max(axis=2, keepdims=True)
        lf = np.where(fv > cap, lf * (cap / np.maximum(fv, 1e-6)), lf)
    # המרקם – מן הקיר/הפרוכת שמעל (פסים אנכיים ממשיכים), בלי התדר הנמוך שלו
    sh = float(bot - top) + 0.3 * L['h']
    up = cv2.warpAffine(patch, np.float32([[1, 0, 0], [0, 1, sh]]), (pw, ph), flags=cv2.INTER_LINEAR,
                        borderMode=cv2.BORDER_REFLECT)
    tex = up - cv2.GaussianBlur(up, (0, 0), sg, borderType=cv2.BORDER_REFLECT)
    fill = np.clip(lf + tex, 0, 1)
    if ring.any():                                          # גם עם המרקם – לא בהיר מן הטבעת (פס זהב מוחזר לא "מדליק" נר)
        cap2 = float(np.quantile(patch[ring].max(axis=1), 0.6))
        fv = fill.max(axis=2, keepdims=True)
        fill = np.where(fv > cap2, fill * (cap2 / np.maximum(fv, 1e-6)), fill)
    out = patch.copy()
    big = cv2.dilate(m, np.ones((7, 7), np.uint8)) > 0     # המילוי גם בשולי המעבר הרך
    out[big] = fill[big]
    wx, wy = int(round(cx)), int(round(L['base'] - py0 - 0.10 * L['h']))
    cv2.ellipse(out, (wx, wy), (max(1, int(round(0.10 * L['w']))), max(1, int(round(0.06 * L['h'])))), 0, 0, 360, (0.07, 0.10, 0.13), -1)
    ms = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32) / 255, (0, 0), max(1.5, 0.1 * L['h']))
    return out, np.clip(ms * 1.4, 0, 1)


def lit_count_screen(col, lamps, lit_mask, thr_rel=0.85, ignore=()):
    """T-692/T-694: בפלט – כמה מן הנרות שאמורים לדלוק אכן נראים להבה נפרדת: בהירות שיא בעמודת הנר (ברצועת הלהבה)
    גבוהה מן הבהירות באמצע הדרך לשכנו. ignore – נרות שבתחילת הדלקה (0 < a < 0.5): לא נספרים כ"כבוי זוהר". מחזיר (n_lit_seen, n_dark_bright): דולקים שנראו, וכבויים שעדיין זוהרים."""
    H, W = col.shape[:2]
    v = col.max(axis=2) if col.dtype != np.uint8 else col.max(axis=2).astype(np.float32) / 255
    peaks = []
    for L in lamps:
        y0 = int(max(0, L['tip']))
        # T-759: בנר שכבוי במקור base הוא שפת הגביע (ולא תחתית להבה מורחבת) – בלי שפת הזהב המבריקה עצמה
        y1 = int(min(H, (L['base'] - 0.12 * L['h']) if L.get('src_dark') else (L['base'] + 1)))
        xa = int(max(0, L['cx'] - max(1.0, 0.6 * L['w']))); xb = int(min(W, L['cx'] + max(1.0, 0.6 * L['w']) + 1))
        peaks.append(float(v[y0:y1, xa:xb].max()) if y1 > y0 and xb > xa else 0.0)
    ref = max([p for p, m in zip(peaks, lit_mask) if m] or [max(peaks or [1.0])])
    seen = sum(1 for p, m in zip(peaks, lit_mask) if m and p >= thr_rel * ref)
    # T-759: נר שכבוי כבר במקור – "זוהר" רק אם בהיר מן המקור שלו (כף או בזך מבריק מעליו אינם להבה)
    dark_bright = sum(1 for j, (p, m) in enumerate(zip(peaks, lit_mask)) if not m and j not in ignore and p >= thr_rel * ref
                      and p >= lamps[j].get('dark_ref', -1.0) + DARK_REF_MARGIN)
    return seen, dark_bright


def to_screen(lamps, W_, cam, d):
    """העברת הלהבות (במרחב המקור) למסך דרך Warper.point – המנורה קשיחה (עומק אחיד d לכל נר)."""
    out = []
    for i, L in enumerate(lamps):
        dd = d[i] if hasattr(d, '__len__') else d
        bx, by = W_.point(L['cx'], L['base'], dd, cam)
        tx, ty = W_.point(L['cx'], L['tip'], dd, cam)
        s = max(by - ty, 1.0) / max(L['base'] - L['tip'], 1.0)
        q = dict(cx=bx, tip=ty, base=by, w=L['w'] * s, h=by - ty, peak=L['peak'])
        for k_ in ('src_dark', 'donor', 'dark_ref'):          # T-759: נר כבוי במקור והנר התורם – עוברים למסך
            if k_ in L: q[k_] = L[k_]
        out.append(q)
    return out


# ---------------------------------------------------------------- T-759 (הממציא, לילה לו): ראשי קנים בלי להבה
DARK_REF_MARGIN = 0.12   # T-759: נר כבוי במקור נחשב "זוהר" רק מעל בהירותו בפריים (לפני ההדלקה) ב-0.12 (גרעין הסרט ±0.05)
HEAD_MATCH = 0.45     # להבה שנמצאה "שייכת" לראש קנה אם היא קרובה ממנו פחות מ-0.45 מן המרווח בין הקנים


def parse_heads(spec, w, h):
    """'x1,..,x7@y' או 'x1:y1,x2:y2,...' – ראשי הקנים (הפתילה: היכן שהלהבה מתחילה). ערכים ≤ 1.5 – שברים מן הרוחב/הגובה,
    אחרת פיקסלים. 'auto' – None (גילוי לפי הגביעים – find_heads_by_cups). מחזיר רשימת (x, y) בפיקסלים, משמאל לימין."""
    if spec is None: return None
    s = str(spec).strip()
    if not s or s == 'auto': return None
    if '@' in s:
        xs, y = s.split('@'); pts = [(float(x), float(y)) for x in xs.split(',') if x.strip()]
    else:
        pts = [tuple(float(t) for t in q.split(':')) for q in s.split(',') if q.strip()]
    frac = all(x <= 1.5 and y <= 1.5 for x, y in pts)
    out = [(x * w, y * h) if frac else (x, y) for x, y in pts]
    return sorted(out)


def find_heads_by_cups(img, box, n=7, y_hint=None):
    """גילוי ראשי הקנים לפי הגביעים המוזהבים (לא לפי הלהבה): ברצועה העליונה של תיבת המנורה – פרופיל עמודות של "זהב
    בולט" (זהב פחות הרקע המטושטש, כך שקיר מוזהב אחיד אינו נספר), ו-n השיאים הגבוהים שמרוחקים זה מזה. y – שפת הגביע
    העליונה בכל עמודה. מחזיר רשימת (x, y) או [] אם לא נמצאו n."""
    H, W = img.shape[:2]
    x0, y0, x1, y1 = [int(round(t)) for t in box]
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    bh = y1 - y0
    if x1 - x0 < 20 or bh < 20: return []
    g = _gold(img[y0:y1, x0:x1])
    pop = np.clip(g - cv2.GaussianBlur(g, (0, 0), max(3.0, 0.03 * (x1 - x0))), 0, 1)
    if y_hint is not None:
        ya = int(max(0, y_hint - y0 - 0.05 * bh)); yb = int(min(bh, y_hint - y0 + 0.10 * bh))
    else:
        rows = pop.sum(1); ya = int(np.argmax(rows > 0.25 * rows.max())) if rows.max() > 0 else 0; yb = int(min(bh, ya + 0.15 * bh))
    band = pop[ya:yb]
    if band.size == 0: return []
    prof = cv2.GaussianBlur(band.sum(0).astype(np.float32)[None, :], (0, 0), 2.0)[0]
    min_sep = 0.5 * (x1 - x0) / max(n, 1)
    order = np.argsort(-prof); picks = []
    for i in order:
        if prof[i] <= 0.15 * prof.max(): break
        if all(abs(i - j) >= min_sep for j in picks): picks.append(int(i))
        if len(picks) == n: break
    if len(picks) != n: return []
    out = []
    for i in sorted(picks):
        colv = band[:, max(0, i - 2):i + 3].max(1)
        top = int(np.argmax(colv > 0.3 * max(colv.max(), 1e-6)))
        out.append((float(x0 + i), float(y0 + ya + top)))
    return out


def merge_heads(flames, heads, img_h=None, img=None):
    """ראשי הקנים + הלהבות שנמצאו: לכל ראש – הלהבה הקרובה (אם יש) או נר "כבוי במקור" (src_dark): להבה מדומה באותו גודל
    כמו הלהבות שנמצאו (חציון), שהפתילה שלה בראש הקנה, ו-donor – אינדקס הלהבה הדולקת הקרובה שממנה תילקח הלהבה בהדלקה.
    מחזיר רשימה באורך heads, משמאל לימין."""
    heads = sorted(heads)
    sp = float(np.median(np.diff([x for x, _ in heads]))) if len(heads) > 1 else 40.0
    used = set(); out = []
    if flames:
        mw = float(np.median([f['w'] for f in flames])); mh = float(np.median([f['h'] for f in flames]))
        mp = float(np.median([f['peak'] for f in flames]))
    else:
        mh = max(8.0, 0.35 * sp) if img_h is None else max(8.0, min(0.35 * sp, 0.05 * img_h)); mw = 0.3 * mh; mp = 1.0
    for x, y in heads:
        best = None
        for k, f in enumerate(flames or []):
            if k in used: continue
            dd = abs(f['cx'] - x)
            if dd <= HEAD_MATCH * sp and (best is None or dd < best[1]): best = (k, dd)
        if best is not None:
            used.add(best[0]); out.append(dict(flames[best[0]]))
        else:
            out.append(dict(cx=float(x), tip=float(y) - mh, base=float(y), w=mw, h=mh, peak=mp, src_dark=True))
    if img is not None: dark_refs(img, out)
    lit_idx = [i for i, L in enumerate(out) if not L.get('src_dark')]
    for i, L in enumerate(out):
        if L.get('src_dark'):
            L['donor'] = min(lit_idx, key=lambda j: abs(j - i)) if lit_idx else None
    return out


def _flame_sprite(hh, ww, h, w):
    """להבה מדומה (כשאין שום נר דולק בתמונה): טיפה – ליבה לבנה, שוליים צהובים-כתומים. hh×ww פיקסלים, פתילה בתחתית."""
    Y, X = np.mgrid[0:hh, 0:ww].astype(np.float32)
    cx = (ww - 1) / 2.0; base = hh - 1.0
    yr = np.clip((base - Y) / max(h, 1), 0, 1.4)
    rad = (0.5 * w) * np.sin(np.pi * np.clip(yr, 0, 1) ** 0.7) + 0.5
    r = np.abs(X - cx) / np.maximum(rad, 0.5)
    a = np.clip(1.2 - r, 0, 1) * (yr <= 1.0)
    core = np.clip(1.4 - 1.6 * r, 0, 1) * np.clip(1 - yr * 1.1, 0, 1)
    col = np.stack([0.25 + 0.75 * core, 0.70 + 0.30 * core, np.ones_like(core)], -1)    # BGR
    return col * a[..., None], a


def ignite_dark(col, orig, lamps, i, a, gain=1.0, stretch=1.0, sway=0.0):
    """T-759: הדלקת נר שהיה כבוי בתמונת המקור – הלהבה נלקחת מן הנר הדולק הקרוב (donor; אותו צבע ואותה רזולוציה) כ"אור
    עודף" (מעל רקע הנר התורם) ומוספת בראש הקנה הכבוי, צומחת מן הפתילה (a: 0..1). בלי donor – להבה מדומה."""
    H, W = col.shape[:2]
    L = lamps[i]; h, w = L['h'], L['w']
    hw = max(2.5 * w, 2.2 * h)
    px0, py0 = int(max(0, L['cx'] - hw)), int(max(0, L['tip'] - 1.4 * h))
    px1, py1 = int(min(W, L['cx'] + hw + 1)), int(min(H, L['base'] + 1.2 * h + 1))
    if px1 - px0 < 4 or py1 - py0 < 4 or a <= 0: return col, 0.0
    X, Y = np.meshgrid(np.arange(px0, px1, dtype=np.float32), np.arange(py0, py1, dtype=np.float32))
    st = max(stretch * (0.25 + 0.75 * a), 1e-3)
    yrel = np.clip((L['base'] - Y) / max(h, 1), 0, 1.6)
    d = L.get('donor')
    if d is not None:
        D = lamps[d]; s = D['h'] / max(h, 1e-3)
        sx = D['cx'] + (X - L['cx'] - sway * h * yrel ** 1.5) * s
        sy = D['base'] + (Y - L['base']) * s / st
        src = cv2.remap(orig, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # רקע הנר התורם: החציון בטבעת שסביב הלהבה שלו – כך שרק אור הלהבה עובר, לא הקיר שמאחוריה
        ry0, ry1 = int(max(0, D['tip'] - 0.6 * D['h'])), int(min(H, D['base'] + 0.2 * D['h']))
        rx0, rx1 = int(max(0, D['cx'] - 3 * D['w'])), int(min(W, D['cx'] + 3 * D['w'] + 1))
        ring = orig[ry0:ry1, rx0:rx1].reshape(-1, 3)
        rv = ring.max(1); low = ring[rv <= np.quantile(rv, 0.6)] if len(ring) > 10 else ring
        bg = np.median(low if len(low) else ring, axis=0)
        exc = np.clip(src - bg[None, None, :], 0, 1)
        # רק בתוך אליפסת הלהבה (לא הגביע של התורם)
        ex = (X - L['cx']) / (1.6 * w + 2); ey = (Y - (L['base'] - 0.55 * h * st)) / (0.85 * h * st + 2)
        m = np.clip(1.5 - (ex * ex + ey * ey), 0, 1) * (Y <= L['base'] + 1)
        add = exc * m[..., None]
    else:
        hh, ww = py1 - py0, px1 - px0
        spr, al = _flame_sprite(int(L['base'] - py0 + 1), ww, h * st, w)
        add = np.zeros((hh, ww, 3), np.float32); k = min(hh, spr.shape[0]); add[:k] = spr[:k]
    add = add * (a * gain)
    patch = col[py0:py1, px0:px1]
    col[py0:py1, px0:px1] = 1 - (1 - patch) * (1 - np.clip(add, 0, 1))          # screen – אור מוסף, לא "מדבקה"
    # הילה חמה (כמו apply_lamps)
    r2 = ((X - L['cx']) ** 2 + (Y - (L['base'] - 0.5 * h)) ** 2) / (2 * (0.6 * h) ** 2)
    win = (np.sin(np.pi * np.clip((X - px0) / max(px1 - px0 - 1, 1), 0, 1)) *
           np.sin(np.pi * np.clip((Y - py0) / max(py1 - py0 - 1, 1), 0, 1)))
    col[py0:py1, px0:px1] += (np.exp(-r2) * win * HALO * a * gain)[..., None] * HALO_TINT * 0.8
    return col, float(add.max())


def flames_at_heads(img, heads, v_min=0.85, contrast=0.25):
    """T-759: לכל ראש קנה – האם יש מעליו להבה בתמונה (חלון צר מעל הפתילה בלבד; לא מושפע מבגדי הכהן או מכף מבריקה
    רחוקה). להבה = רכיב בהיר (V ≥ v_min, ניגוד ≥ contrast מחציון החלון), שתחתיתו קרובה לראש הקנה. מחזיר רשימת להבות
    בפורמט find_flames (רק לראשים שיש בהם להבה)."""
    v = _v(img); H, W = v.shape
    hs = sorted(heads)
    sp = float(np.median(np.diff([x for x, _ in hs]))) if len(hs) > 1 else 40.0
    out = []
    for x, y in hs:
        xa, xb = int(max(0, x - 0.35 * sp)), int(min(W, x + 0.35 * sp + 1))
        ya, yb = int(max(0, y - 1.6 * sp)), int(min(H, y + 0.15 * sp + 1))
        win = v[ya:yb, xa:xb]
        if win.size == 0: continue
        thr = max(v_min, float(np.median(win)) + contrast)
        n, lab, st, cen = cv2.connectedComponentsWithStats((win >= thr).astype(np.uint8))
        cand = [k for k in range(1, n) if st[k, 4] >= 3 and abs(xa + cen[k][0] - x) <= 0.3 * sp
                and ya + st[k, 1] + st[k, 3] >= y - 0.6 * sp and st[k, 3] >= 1.3 * st[k, 2]]   # צר וגבוה – להבה, לא שפה
        if not cand: continue
        k = max(cand, key=lambda k: st[k, 4])
        bx, by, bw, bh, _ = st[k]
        fw, fh = max(3.0, float(bw)), max(5.0, float(bh))
        tip = ya + float(by); base = ya + float(by + bh)
        out.append(dict(cx=xa + float(cen[k][0]), tip=tip - 0.35 * fh, base=base + 0.15 * fh, w=fw, h=fh * 1.5,
                        peak=float(win[lab == k].max())))
    return out


def dark_refs(col, lamps):
    """T-759: לכל נר שכבוי במקור – בהירות השיא באזור הלהבה שלו (כף או בזך מבריק מעליו) לפני ההדלקות, בקואורדינטות של
    lamps (מקור או מסך). זה הבסיס לבדיקת "כבוי זוהר" (lit_count_screen). נכתב ל-L['dark_ref']."""
    v = col.max(axis=2) if col.dtype != np.uint8 else col.max(axis=2).astype(np.float32) / 255
    H, W = v.shape
    for L in lamps:
        if not L.get('src_dark'): continue
        y0 = int(max(0, L['tip'])); y1 = int(min(H, L['base'] - 0.12 * L['h']))
        xa = int(max(0, L['cx'] - max(1.0, 0.6 * L['w']))); xb = int(min(W, L['cx'] + max(1.0, 0.6 * L['w']) + 1))
        L['dark_ref'] = float(v[y0:y1, xa:xb].max()) if y1 > y0 and xb > xa else 0.0
    return lamps
