#!/usr/bin/env python3
"""T-852 + T-853 (הממציא, לילה מ): להבה, אור והשתקפות – מהבהבים כאחד.

עד עכשיו בשוטי האבוקות (K38, K15) היו שלושה מחוללים שאינם יודעים זה על זה:
  1. הלהבה המצוירת מהבהבת מתוך noise_field (fx fire).
  2. האור על הקירות ועל הרצפה (fx firelight) מהבהב מתוך firelight_flicker – סכום סינוסים נפרד.
  3. השתקפות הלהבה ברצפה הרטובה הייתה חלק ממסכת האש, ולכן הבהבה מתוך הרעש **במקומה שלה** – לא של הלהבה שמעליה.
העין קולטת זאת מיד: הלהבה מתגברת, והקיר שלידה דווקא מתעמעם; הלהבה נוטה ימינה, והפס שבשלולית קופץ בקצב אחר.

כאן – מקור אחד: FlameProbe (T-827) מחשב לכל להבה מצוירת את עוצמתה I(t) ואת תזוזת מרכז הכובד שלה dx(t), בדיוק כפי
שה-fire יצייר אותה. ממנו:
  * FlameSync.flicker(ts, i) → (f, j) במקום firelight_flicker: f = (I − Ī)/(2.5σ) ∈ [−1, 1], j = ½ + ½·(dx − d̄x)/(2σ).
    האור על הקיר מתגבר כשהלהבה מתגברת, והצל הרך של האור נוטה לצד שאליו נוטה הלהבה.
  * reflection_masks – פס ההשתקפות שמתחת לכל להבה: בהיר יחסית לסביבתו האופקית (top-hat), חם, בעמודה של הלהבה,
    מתחת לבסיס המוט (או, בלי מוט, מתחת ללהבה בשני גבהי להבה). ריכוך אנכי (σy גדול מ-σx – כמו מריחת המים).
    בפלט: הפס מוכפל ב-(1 + amp·f) וזז אופקית עם dx של הלהבה (מראה אנכית אינה הופכת את הציר האופקי); הרעש של ה-fire
    אינו חל עוד על הפס.
בדיקות (בפלט האמיתי, לפני הגרעין): firelight_flame_corr – מתאם בין עוצמת הלהבה שנמדדה בפלט לבין יחס הבהירות בטבעת
שבה האור של אותה להבה שולט; reflect_corr – אותו דבר לפס ההשתקפות; reflect_outside_max – אין שינוי מחוץ לפס.
טכני, בלי שאלה הלכתית. רק הבהוב ותנועה – לא נוסף ולא נמחק דבר בתמונה.
"""
import math

import cv2
import numpy as np

FLAME_N = 24            # דגימות לסטטיסטיקה של כל להבה לאורך השוט
CORR_MIN = 0.6          # סף המתאם (FAIL)
REFLECT_AMP = 0.5       # עוצמת ההבהוב של פס ההשתקפות (×f; f ∈ [−1,1], סטיית תקן ≈ 0.4 → ±20%)
REFLECT_SWAY = 1.0      # הפס זז אופקית כמו הלהבה (×dx)
REFLECT_MIN_PX = 40     # פס קטן מזה – אין השתקפות
OUTSIDE_EPS = 1e-3      # "מחוץ לפס" – משקל הפס קטן מזה (וגם apply_reflection אינו נוגע שם)
HP_WIN = 13             # חלון המסנן (פריימים) – מוריד את הסחיפה האיטית של המצלמה לפני המתאם


# ---------------------------------------------------------------- הבהוב מן הלהבה המצוירת
def flame_stats(fn, dur, L, n=FLAME_N):
    """סטטיסטיקה (ממוצע וסטיית תקן של dx ושל I) לכל להבה li, מ-n דגימות לאורך השוט. להבה שאינה נמצאה/קבועה – חסרה."""
    samp = [fn(dur * (k + 0.5) / n) for k in range(n)]
    st = {}
    for li in range(L):
        ser = [s_[li] for s_ in samp if s_ and li < len(s_) and s_[li] is not None]
        if len(ser) < n // 2: continue
        dx = np.array([a for a, _ in ser], np.float64); I = np.array([b for _, b in ser], np.float64)
        if dx.std() < 1e-4 and I.std() < 1e-4: continue
        st[li] = dict(dx_m=float(dx.mean()), dx_s=float(max(dx.std(), 1e-4)),
                      I_m=float(I.mean()), I_s=float(max(I.std(), 1e-4)))
    return st


def normalize(ob, stt):
    """(dx, I) → (f, j, dx_px): f ∈ [−1,1] (±2.5σ), j ∈ [0,1] (±2σ), ותזוזת הלהבה בפיקסלי מקור (סביב 0)."""
    dx, I = ob
    f = float(np.clip((I - stt['I_m']) / (2.5 * stt['I_s']), -1, 1))
    s = float(np.clip((dx - stt['dx_m']) / (2.0 * stt['dx_s']), -1, 1))
    return f, 0.5 + 0.5 * s, float(dx - stt['dx_m'])


class FlameSync:
    """fn(ts) → [(dx, I) | None] לכל להבה (FlameProbe.fn). flicker(ts, i) → (f, j) או None (אין להבה מצוירת – מחולל)."""
    def __init__(self, fn, dur, L, n=FLAME_N):
        self.fn, self.L = fn, L
        self.stats = flame_stats(fn, dur, L, n)
        self._c = {}

    def src(self):
        return ['drawn' if i in self.stats else 'gen' for i in range(self.L)]

    def any(self):
        return bool(self.stats)

    def obs(self, ts, i):
        stt = self.stats.get(i)
        if stt is None: return None
        k = round(float(ts), 5)
        if k not in self._c:
            if len(self._c) > 256: self._c.clear()
            self._c[k] = self.fn(ts)
        ob = self._c[k][i] if self._c[k] and i < len(self._c[k]) else None
        return None if ob is None else normalize(ob, stt)

    def flicker(self, ts, i):
        o = self.obs(ts, i)
        return None if o is None else (o[0], o[1])


# ---------------------------------------------------------------- פס ההשתקפות ברצפה הרטובה
def flame_bbox(F):
    """(x0, y0, x1, y1) של רכיב הלהבה מ-FlameProbe.fl."""
    return float(F['xs'].min()), float(F['ys'].min()), float(F['xs'].max()) + 1, float(F['ys'].max()) + 1


def reflection_mask(img, fm, bbox, floor_y=None, min_px=REFLECT_MIN_PX):
    """מסכת (h,w) 0..1 של פס ההשתקפות מתחת ללהבה bbox. floor_y – בסיס המוט (פיקסלים) אם ידוע.
    הפס: בעמודה של הלהבה (חצי רוחב max(1.2·רוחב, 2% מן הפריים)), מתחת לבסיס; בהיר מסביבתו האופקית ב-≥0.03, חם
    (גוון ≤ 30 או ≥ 172, רוויה > 0.2), או חלק ממסכת האש. מחזיר None כשאין פס (פחות מ-min_px פיקסלים)."""
    h, w = fm.shape
    x0, y0, x1, y1 = bbox
    fw, fh = max(x1 - x0, 4.0), max(y1 - y0, 4.0); cx = 0.5 * (x0 + x1)
    top = float(floor_y) if floor_y is not None else y1 + 2.0 * fh
    if top >= h - 3: return None
    hw = max(1.2 * fw, 0.02 * w)
    hsv = cv2.cvtColor((np.clip(img, 0, 1) * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    hue, s, v = hsv[..., 0], hsv[..., 1] / 255, hsv[..., 2] / 255
    exc = v - cv2.GaussianBlur(v, (0, 0), sigmaX=2.5 * hw, sigmaY=2.0)
    warm = (((hue <= 30) | (hue >= 172)) & (s > 0.2)).astype(np.float32)
    raw = np.maximum(np.clip((exc - 0.03) / 0.10, 0, 1) * warm, (fm > 0.3).astype(np.float32) * warm)
    X = np.arange(w, dtype=np.float32)[None, :]; Y = np.arange(h, dtype=np.float32)[:, None]
    band = np.clip(1.0 - (np.abs(X - cx) - 0.7 * hw) / (0.3 * hw), 0, 1)          # שוליים רכים
    below = np.clip((Y - top) / max(2.0, 0.15 * fh), 0, 1)
    R = raw * band * below
    if int((R > 0.3).sum()) < min_px: return None
    R = cv2.dilate(R, np.ones((3, 3), np.uint8))
    R = cv2.GaussianBlur(R, (0, 0), sigmaX=2.0, sigmaY=5.0)                          # ריכוך אנכי – מריחת המים
    R = R * band * below
    return np.clip(R / max(float(R.max()), 1e-6), 0, 1).astype(np.float32)


def reflection_masks(img, fm, flames, floors=None, min_px=REFLECT_MIN_PX):
    """flames – FlameProbe.fl (dict או None); floors – רשימה מקבילה של floor_y או None. מחזיר [(i, R)]."""
    out = []
    for i, F in enumerate(flames):
        if F is None: continue
        fy = floors[i] if floors and i < len(floors) else None
        R = reflection_mask(img, fm, flame_bbox(F), fy, min_px)
        if R is not None: out.append((i, R))
    return out


def apply_reflection(col, Rw, f, dx_out, amp=REFLECT_AMP, sway=REFLECT_SWAY):
    """col (h,w,3) בפלט; Rw – מסכת הפס אחרי עיוות המצלמה. הפס מוכפל ב-(1 + amp·f) וזז אופקית ב-sway·dx_out פיקסלים.
    מחוץ לפס (Rw = 0) – ללא שינוי. מחזיר col חדש."""
    ys, xs = np.nonzero(Rw >= OUTSIDE_EPS)
    if len(xs) == 0: return col
    pad = int(abs(sway * dx_out)) + 3
    h, w = Rw.shape
    xa, xb = max(0, xs.min() - pad), min(w, xs.max() + pad + 1); ya, yb = ys.min(), ys.max() + 1
    sub = np.ascontiguousarray(col[ya:yb, xa:xb])
    if abs(sway * dx_out) > 1e-3:
        mx = (np.arange(xa, xb, dtype=np.float32)[None, :] - xa - float(sway * dx_out)).repeat(yb - ya, 0).astype(np.float32)
        my = np.arange(yb - ya, dtype=np.float32)[:, None].repeat(xb - xa, 1).astype(np.float32)
        sh = cv2.remap(sub, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    else:
        sh = sub
    r = Rw[ya:yb, xa:xb, None]
    r = np.where(r < OUTSIDE_EPS, 0, r)
    new = sh * (1 + amp * f)
    out = col.copy()
    out[ya:yb, xa:xb] = sub + r * (new - sub)
    return out


# ---------------------------------------------------------------- מדידה
def hp(a, win=HP_WIN):
    """מסנן מעביר-גבוהים: הסדרה פחות ממוצע נע (מסיר את הסחיפה האיטית של ה-dolly)."""
    a = np.asarray(a, np.float64)
    if len(a) < win: return a - a.mean()
    k = np.ones(win) / win
    pad = np.pad(a, (win // 2, win - 1 - win // 2), mode='edge')
    return a - np.convolve(pad, k, mode='valid')


def corr(a, b, win=HP_WIN):
    """מתאם פירסון אחרי hp (None כשאחת הסדרות קבועה או קצרה)."""
    a = hp(a, win); b = hp(b, win)
    if len(a) < 6 or a.std() < 1e-9 or b.std() < 1e-9: return None
    return float(np.corrcoef(a, b)[0, 1])


def region_ratio(after, before, mask):
    """יחס הבהירות (max ערוצים) באזור mask בין after ל-before – או None כשהאזור ריק."""
    sw = float(mask.sum())
    if sw < 3: return None
    a = float((np.clip(after, 0, None).max(axis=2) * mask).sum()); b = float((np.clip(before, 0, None).max(axis=2) * mask).sum())
    return a / b if b > 1e-6 else None


def ring_masks(Lpairs, m, Rtot, k_st, dom=1.5, frac=0.3, sc=4):
    """לכל מקור – טבעת שבה האור שלו שולט: L_i > frac·max, L_i > dom·L_אחרים, לא אש, לא פס השתקפות, לא אזור מוגן.
    מחושב ברזולוציה 1/sc ומוחזר בגודל מלא (bool float32)."""
    h, w = m.shape
    ds = lambda a: cv2.resize(a.astype(np.float32), (w // sc, h // sc), interpolation=cv2.INTER_AREA)
    Ls = [ds(L) for L in Lpairs]
    ok = (ds(m) < 0.02) & (ds(Rtot) < 0.02) & (ds(k_st) < 0.5)
    out = []
    for i, L in enumerate(Ls):
        oth = np.max([Ls[j] for j in range(len(Ls)) if j != i], axis=0) if len(Ls) > 1 else np.zeros_like(L)
        mk = (L > frac * max(float(L.max()), 1e-6)) & (L > dom * oth) & ok
        out.append(cv2.resize(mk.astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST))
    return out
