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


def max_corr(series):
    """המתאם המרבי בין שני נרות (עמודות) – בדיקה שההבהוב נר-נר ולא גלובלי."""
    s = np.asarray(series, np.float64)
    if s.shape[1] < 2: return 0.0
    s = s - s.mean(0); sd = s.std(0); sd[sd < 1e-9] = 1e-9
    c = (s.T @ s) / len(s) / np.outer(sd, sd)
    np.fill_diagonal(c, 0)
    return float(np.abs(c).max())


def apply_lamps(col, lamps, fl, t, halo=HALO):
    """col: פריים float BGR 0..1 (נכתב במקום ומוחזר). lamps: רשימת להבות בקואורדינטות המסך (cx, tip, base, w, h).
    מחזיר (col, info): info = לכל נר (gain, peak_ratio) – peak_ratio = הבהירות המרבית בליבה אחרי/לפני (בדיקת "לא כבה")."""
    H, W = col.shape[:2]
    info = []
    for i, L in enumerate(lamps):
        gain, stretch, sway = fl.state(i, t)
        h, w = L['h'], L['w']
        hw = max(2.5 * w, 2.2 * h)                                       # ההילה דועכת לאפס בתוך החלון (בלי "בלוקים")
        px0 = int(max(0, L['cx'] - hw)); px1 = int(min(W, L['cx'] + hw + 1))
        py0 = int(max(0, L['tip'] - 1.4 * h)); py1 = int(min(H, L['base'] + 1.2 * h + 1))
        if px1 - px0 < 4 or py1 - py0 < 4: info.append((gain, 1.0)); continue
        patch = col[py0:py1, px0:px1]
        before_peak = float(patch.max())
        X, Y = np.meshgrid(np.arange(px0, px1, dtype=np.float32), np.arange(py0, py1, dtype=np.float32))
        yrel = np.clip((L['base'] - Y) / max(h, 1), 0, 1.6)          # 0 בפתילה, 1 בקצה
        sy = L['base'] - (L['base'] - Y) / stretch                     # מתיחה מן הפתילה ומעלה – הפתילה במקומה
        sx = X - sway * h * yrel ** 1.5                                 # הקצה נוטה, הבסיס עומד
        warped = cv2.remap(col, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # מסכה רכה סביב הלהבה בלבד (אליפסה מן הפתילה עד מעל הקצה) – הקנה והבזך אינם מעוותים
        ex = (X - L['cx']) / (1.6 * w + 2); ey = (Y - (L['base'] - 0.55 * h)) / (0.85 * h + 2)
        m = np.clip(1.5 - (ex * ex + ey * ey), 0, 1)[..., None] * (Y <= L['base'] + 1)[..., None]
        newp = patch * (1 - m) + warped * m
        # הבהוב הבהירות – רק על הלהבה (פיקסלים בהירים בתוך המסכה)
        bright = np.clip((newp.max(axis=2, keepdims=True) - 0.45) / 0.35, 0, 1) * m
        newp = newp * (1 + (gain - 1) * bright)
        # הילה חמה מהבהבת סביב הנר – מאירה את הבזך והקנה
        r2 = ((X - L['cx'] - 0.3 * sway * h) ** 2 + (Y - (L['base'] - 0.5 * h)) ** 2) / (2 * (0.6 * h) ** 2)
        win = (np.sin(np.pi * np.clip((X - px0) / max(px1 - px0 - 1, 1), 0, 1)) *
               np.sin(np.pi * np.clip((Y - py0) / max(py1 - py0 - 1, 1), 0, 1)))          # חלון רך: 0 בשולי החלון
        hal = (np.exp(-r2) * win * halo * (1.0 + 4.0 * (gain - 1)))[..., None]
        newp = newp + hal * HALO_TINT * (1 - bright)
        col[py0:py1, px0:px1] = newp
        info.append((gain, float(newp.max()) / max(before_peak, 1e-6)))
    return col, info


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
