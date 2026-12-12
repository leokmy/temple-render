# -*- coding: utf-8 -*-
"""cloth_breath.py (T-743, הממציא, לילה לד) – "הכהן חי": נשימה ותנועת בד עדינות לדמויות הכהנים בתמונה חיה.

למה: בכל השוטים של "תמונה חיה" (still_to_motion) הכהנים מוקפאים (T-462/T-474 – כדי לא לשנות פנים) – האש מהבהבת, האבק
מרחף, הנרות חיים, אבל האדם עומד כפסל. זה הדבר הראשון שהעין מזהה כ"שקופית". כאן הדמות עצמה חיה – בלי לשנות דבר בצורתה:
  נשימה  – הכתפיים והחזה עולים ויורדים ~0.35% מגובה הדמות במחזור של 3.6–4.6 שניות (נשימה רגועה של עומד), מעוגן ברגליים
           (הרגליים היחפות אינן זזות על הרצפה – "ורגליהם רגל ישרה", אין החלקה).
  בד     – שולי הכתונת וקצות האבנט התלויים מתנדנדים לצד ~0.5% מגובה הדמות, בגל שעולה מלמטה (פאזה לפי הגובה) –
           בד פשתן כבד שזז מעט עם הנשימה ועם תזוזת המשקל. בהיכל (בלי רוח) – העוצמה נמוכה פי 2 (--breath_amp 0.5).
  ראש    – זז **כגוף קשיח** עם הכתפיים (רק הזזה אנכית אחידה, בלי עיוות): הפנים (שאינן מזוהות ממילא) אינן משתנות.
הלכה ומדיניות (מחייב): לא נוסף ולא נמחק דבר (אין דם, אין פנים); הבגדים נשארים בגדי כהונה כפי שהם בתמונה – רק תזוזה
תת-פיקסלית עד 2–3 פיקסלים; הכהנים יחפים (שמות ג,ה; זבחים כד,א – "אין דבר חוצץ בינו לבין הרצפה") – הרגליים אינן זזות.

בדיקות (rep): breath_px_max – התזוזה המרבית בפיקסלים (≤ BREATH_PX_MAX); breath_head_deform – פיזור התזוזה בתוך אזור הראש
(עיוות; חייב ≈ 0); breath_feet_px – התזוזה המרבית ברצועת הרגליים (≤ 0.3); breath_corr – מתאם התזוזה בין שתי דמויות
(שאינן "נושמות יחד" – ≤ 0.8).

שימוש: still_to_motion.py ... --protect kohanim --fx breath[,...] [--breath_amp 1.0]

T-745 (הממציא, לילה לה) – הבד מגיב לאש ולתנועת המצלמה (תוספת; ברירת המחדל לא השתנתה – בלי הפרמטרים החדשים הפלט זהה):
  אוויר חם – fire_push() מחשב לכל דמות את כיוון "הנשיפה" מן האש הקרובה (מסכת האש של המערכה: כיוון אופקי ממוצע
           מן הלהבות אל שולי הבגד, משוקלל בשטח האש ובדעיכה עם המרחק R = 0.35 מן הרוחב). displacement(fire=...) מטה את שולי
           הכתונת הרחק מן האש (FIRE_LEAN מן ה-SWAY) עם משבים (0.47/1.13 הרץ) ורפרוף מהיר של אוויר חם (2.1 הרץ) – כמו הבד
           ליד המערכה. רק בעזרה: still_to_motion מדלג כשאין 'fire' (רק fire_soft/lamps7 – ההיכל, בלי רוח).
  אינרציה – CamInertia: קפיץ מרוסן (0.9 הרץ, ζ=0.3) שמונע בתאוצה האופקית של המצלמה; כשהמצלמה (צלם הולך / יד) נעצרת –
           שולי הבד ממשיכים מעט ושבים. displacement(lag=...) – מקדם -1..1. סגנוני (כמו "רעד יד" של shake), עוצמה קטנה.
  הכול נחתך רך (tanh) כך שהתזוזה לא עוברת CLAMP_PX; הראש והרגליים – בלי שינוי (hem = 0 שם).
T-764 (לילה לו): fire_push(disp=...) – המרחק לאש תלת-ממדי (הפרש ה-disparity בין הדמות לכל פיקסל אש, FIRE_DEPTH_SCALE);
  כהן שעומד הרחק לפני האש או מאחוריה בעומק נדחף פחות (K17: 0.20→0.17; כשהפער 0.4 – 0.06; K32b: 0.80→0.46 – האש הגדולה
  שמאחור רחוקה בעומק, והמערכה השנייה הסמוכה היא הקובעת).
T-766 (לילה לו): displacement(gait=הרץ) – בד בהליכה: נדנוד בקצב הצעדים במקום גל הנשימה של עומד; hem_dx_mean/peak_hz – בדיקת
  הקצב. הרגליים אינן זזות (תמיד א,ג – הכהנים הולכים באבוקות; שמות ג,ה – יחפים, אין החלקה).
בדיקה (rep): cloth_fire_corr – מתאם dx בשולי הבגד עם כיוון "הרחק מן האש" לאורך כל השוט (≥ fire_corr_need: FIRE_CORR_MIN
כשהדחיפה ≥ 0.5, ובאופן יחסי לדחיפה חלשה – אש רחוקה).
"""
import math
import numpy as np
import cv2

BREATH = 0.0035        # משרעת הנשימה (שבר מגובה הדמות)
SWAY = 0.005           # משרעת שולי הבגד (שבר מגובה הדמות)
BREATH_PX_MAX = 4.0    # FAIL: תזוזה מרבית בפיקסלים (ב-1280)
HEAD_FRAC = 0.17       # החלק העליון של התיבה – ראש (זז כגוף קשיח)
FEET_FRAC = 0.05       # החלק התחתון – כפות הרגליים (לא זזות)
# T-745
FIRE_LEAN = 0.9        # נטיית שולי הבגד הרחק מן האש (כפולה של SWAY)
FIRE_FLUTTER = 0.30    # רפרוף מהיר באוויר החם (כפולה של SWAY)
FIRE_REACH = 0.35      # מרחק הדעיכה (שבר מן הרוחב)
FIRE_CORR_MIN = 0.5    # FAIL: מתאם מזערי של dx בשולי הבגד עם הכיוון "הרחק מן האש"
INERTIA = 0.006        # משרעת האינרציה המרבית (שבר מגובה הדמות, ב-lag = 1)
CLAMP_PX = 3.6         # חיתוך רך של התזוזה (פיקסלים) כשהתוספות פעילות
FIRE_CORR_SAT = 0.6    # T-764: הסף המלא רק מדחיפה 0.6 (עם העומק הדחיפות חלשות יותר; המתאם הצפוי ≈ הדחיפה – K32b: 0.44 → 0.43)
FIRE_DEPTH_SCALE = 1.0 # T-764: הפרש disparity של 1 = מרחק של רוחב תמונה אחד בעומק
GAIT_SWAY = 1.4        # T-766: משרעת נדנוד השוליים בהליכה (כפולה של SWAY)
GAIT_BOB = 0.0025      # T-766: עלייה וירידה של פלג הגוף העליון בכל צעד (שבר מגובה הדמות; מעוגן ברגליים)
GAIT_PEAK_TOL = 0.25   # T-766: FAIL אם התדירות השלטת של השוליים רחוקה מקצב הצעדים ביותר מזה (הרץ)


def source_maps(shape, boxes, kmask=None, push=None):
    """במרחב התמונה: ערוצים fig (מסכת הדמות, רכה), v (גובה יחסי בדמות: 0 ברגליים, 1 בקודקוד), ph (פאזה לכל דמות),
    fh (גובה הדמות בפיקסלים). boxes: [(x0,y0,x1,y1),...]; kmask: מסכת הכהנים (kohanim_mask) – אם אין, אליפסה בתוך התיבה."""
    H, W = shape[:2]
    fig = np.zeros((H, W), np.float32); v = np.zeros((H, W), np.float32)
    ph = np.zeros((H, W), np.float32); fh = np.zeros((H, W), np.float32)
    pu = np.zeros((H, W), np.float32)
    for k, (x0, y0, x1, y1) in enumerate(boxes):
        x0, y0, x1, y1 = [int(round(t)) for t in (x0, y0, x1, y1)]
        x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
        if x1 - x0 < 6 or y1 - y0 < 12: continue
        m = np.zeros((H, W), np.float32)
        if kmask is not None:
            m[y0:y1, x0:x1] = kmask[y0:y1, x0:x1]
        else:
            cv2.ellipse(m, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 1.0, -1)
        # הרחבה רכה מעט אל מחוץ לקו המתאר – כך שהקצה זז עם הבד (בלי "קו" בין דמות לרקע)
        m = np.maximum(m, cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)), (0, 0), 2.0) * 0.9)
        yy = np.arange(H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32)
        vv = np.clip((y1 - yy) / max(y1 - y0, 1), 0, 1.05)
        sel = m > fig
        fig = np.where(sel, m, fig); v = np.where(sel, vv, v)
        ph = np.where(sel, 1.7 * k + 0.6, ph); fh = np.where(sel, float(y1 - y0), fh)
        if push is not None: pu = np.where(sel, float(push[k]), pu)
    if push is not None:             # T-745: ערוץ חמישי – כיוון ועוצמת האוויר החם לכל דמות (-1..1)
        return fig, v, ph, fh, pu
    return fig, v, ph, fh


def figure_disp(disp, box):
    """T-764: ה-disparity של הדמות – חציון ברצועת השוליים (5%–35% מלמטה) בעמודה המרכזית (30% מן הרוחב), שם הבד ולא הרקע."""
    H, W = disp.shape[:2]
    x0, y0, x1, y1 = box; bh = max(y1 - y0, 1); bw = max(x1 - x0, 1)
    ya, yb = int(max(0, y1 - 0.35 * bh)), int(min(H, y1 - 0.05 * bh) + 1)
    xa, xb = int(max(0, x0 + 0.35 * bw)), int(min(W, x1 - 0.35 * bw) + 1)
    if yb <= ya or xb <= xa: return None
    return float(np.median(disp[ya:yb, xa:xb]))


def fire_push(boxes, fm, reach=FIRE_REACH, area_ref=0.012, disp=None, depth_scale=None, info=None):
    """T-745: לכל דמות – מקדם -1..1: הסימן = הכיוון האופקי הרחק מן האש (+ ימינה), הגודל = קרבה ושטח האש.
    הנקודה בדמות: גובה השוליים (20% מלמטה). fm – מסכת האש 0..1 (fire_mask). מוחזר גם (cx, cy) של מרכז האש לדוח.
    T-764: disp (מפת העומק 0..1, 1 = קרוב) – המרחק תלת-ממדי: לכל פיקסל אש נוסף רכיב עומק dz = |Δdisp|·depth_scale·W
    (ההפרש בין הדמות לאותו פיקסל אש). כהן שעומד הרחק לפני האש או מאחוריה נדחף פחות, והאש הקרובה אליו בעומק (ולא הרחוקה
    שנראית סמוכה בתמונה) היא שקובעת את הכיוון. info (רשות, מילון) – מקבל fig_disp, fire_disp, push_2d לכל דמות."""
    H, W = fm.shape[:2]
    sc = 8
    small = cv2.resize(fm.astype(np.float32), (max(W // sc, 1), max(H // sc, 1)), interpolation=cv2.INTER_AREA)
    ys, xs = np.nonzero(small > 0.05)
    if len(xs) == 0: return [0.0] * len(boxes), None
    fd = None
    if disp is not None:
        ds = cv2.resize(disp.astype(np.float32), (small.shape[1], small.shape[0]), interpolation=cv2.INTER_AREA)
        fd = ds[ys, xs].astype(np.float64)
        depth_scale = FIRE_DEPTH_SCALE if depth_scale is None else depth_scale
    wv = small[ys, xs].astype(np.float64); xs = (xs + 0.5) * sc; ys = (ys + 0.5) * sc
    R = reach * W; out = []
    if info is not None: info.update(fig_disp=[], fire_disp=None if fd is None else round(float((wv * fd).sum() / wv.sum()), 3),
                                     push_2d=[])
    for (x0, y0, x1, y1) in boxes:
        cx = 0.5 * (x0 + x1); cy = y1 - 0.2 * (y1 - y0)
        ddx = cx - xs; d2 = np.hypot(ddx, cy - ys) + 1e-3
        d = d2
        if fd is not None:
            gd = figure_disp(disp, (x0, y0, x1, y1))
            if gd is not None:
                d = np.sqrt(d2 * d2 + ((gd - fd) * depth_scale * W) ** 2) + 1e-3
            if info is not None:
                info['fig_disp'].append(None if gd is None else round(gd, 3))
                e2 = wv * np.exp(-d2 / R)
                info['push_2d'].append(round(float(np.clip((e2 * ddx / d2).sum() / max(e2.sum(), 1e-12)
                                                           * min(1.0, float(e2.sum()) * sc * sc / (area_ref * H * W)), -1, 1)), 3))
        e = wv * np.exp(-d / R)
        if e.sum() < 1e-9: out.append(0.0); continue
        dirx = float((e * ddx / d).sum() / e.sum())
        strength = min(1.0, float(e.sum()) * sc * sc / (area_ref * H * W))
        out.append(float(np.clip(dirx * strength, -1, 1)))
    c = (float((wv * xs).sum() / wv.sum()), float((wv * ys).sum() / wv.sum()))
    return out, c


def nearest_src(box, srcs, W, disp=None, depth_scale=None, src_disp=None):
    """T-1298: האש הקרובה לדמות מתוך מקורות ידניים srcs = [(x, y), ...] (פיקסלים). המרחק נמדד מכפות הרגליים (אמצע
    תחתית התיבה); עם disp – תלת-ממדי כמו ב-T-764 (הפרש disparity · depth_scale · W). מחזיר (אינדקס, מרחק בפיקסלים).
    זו הפונקציה האחת שקובעת "איזו אש" גם לאוויר החם וגם לצל (fire_shadow.setup_src) – כדי שלא יסתרו זה את זה."""
    x0, y0, x1, y1 = box
    fx, fy = 0.5 * (x0 + x1), float(y1)
    gd = figure_disp(disp, box) if disp is not None else None
    depth_scale = FIRE_DEPTH_SCALE if depth_scale is None else depth_scale
    best = (None, float('inf'))
    for i, (sx, sy) in enumerate(srcs):
        d = math.hypot(fx - sx, fy - sy)
        if gd is not None:
            sd = src_disp[i] if src_disp is not None else point_disp(disp, sx, sy)
            if sd is not None: d = math.sqrt(d * d + ((gd - sd) * depth_scale * W) ** 2)
        if d < best[1]: best = (i, d)
    return best


def point_disp(disp, x, y, r=4):
    """T-1298: disparity חציוני בחלון קטן סביב נקודה (מקור אש ידני). None אם מחוץ לתמונה."""
    H, W = disp.shape[:2]
    xi, yi = int(round(x)), int(round(y))
    if not (0 <= xi < W and 0 <= yi < H): return None
    win = disp[max(0, yi - r):yi + r + 1, max(0, xi - r):xi + r + 1]
    return float(np.median(win)) if win.size else None


def fire_push_src(boxes, srcs, shape, reach=FIRE_REACH, disp=None, depth_scale=None, info=None):
    """T-1298 (= T-1220): אוויר חם ממקורות אש ידניים (--fire_src) – שתי אשים בשוט (המערכה והאבוקה, או שתי מערכות:
    תמיד ב,ג–ה). לכל דמות – מקדם -1..1 כמו fire_push, אבל מן האש **הקרובה אליה בלבד** (nearest_src): הסימן = הרחק
    מאותה אש, הגודל = exp(-מרחק / (reach·W)). מקור ידני נחשב אש מלאה (אין מקדם שטח). מחזיר (push, nearest) –
    nearest: אינדקס המקור לכל דמות. info (רשות): fig_disp, src_disp, dist (שבר מן הרוחב), push_2d."""
    H, W = shape[:2]
    srcs = [(float(x), float(y)) for (x, y) in srcs]
    if not srcs: return [0.0] * len(boxes), [None] * len(boxes)
    depth_scale = FIRE_DEPTH_SCALE if depth_scale is None else depth_scale
    sd = [point_disp(disp, x, y) for (x, y) in srcs] if disp is not None else None
    R = reach * W; out = []; near = []
    if info is not None: info.update(fig_disp=[], src_disp=None if sd is None else [None if v is None else round(v, 3) for v in sd],
                                     dist=[], push_2d=[])
    for box in boxes:
        x0, y0, x1, y1 = box
        i, _ = nearest_src(box, srcs, W, disp, depth_scale, sd)
        cx = 0.5 * (x0 + x1); cy = y1 - 0.2 * (y1 - y0)                  # גובה השוליים – כמו fire_push
        ddx = cx - srcs[i][0]; d2 = math.hypot(ddx, cy - srcs[i][1]) + 1e-3
        d = d2; gd = None
        if disp is not None:
            gd = figure_disp(disp, box)
            if gd is not None and sd[i] is not None:
                d = math.sqrt(d2 * d2 + ((gd - sd[i]) * depth_scale * W) ** 2) + 1e-3
        out.append(float(np.clip(ddx / d * math.exp(-d / R), -1, 1))); near.append(i)
        if info is not None:
            info['fig_disp'].append(None if gd is None else round(gd, 3)); info['dist'].append(round(d / W, 4))
            info['push_2d'].append(round(float(np.clip(ddx / d2 * math.exp(-d2 / R), -1, 1)), 3))
    return out, near


class CamInertia:
    """T-745: קפיץ מרוסן שמונע בתאוצה האופקית של המצלמה (tx בשבר מן הרוחב). step() מחזיר lag -1..1."""
    def __init__(self, fps, w, hz=0.9, zeta=0.3, gain=2000.0):
        self.dt = 1.0 / fps; self.w = float(w); self.om = 2 * math.pi * hz; self.z = zeta; self.g = gain
        self.x = 0.0; self.v = 0.0; self.hist = []

    def step(self, tx):
        self.hist.append(tx / self.w)
        if len(self.hist) >= 3:
            a = (self.hist[-1] - 2 * self.hist[-2] + self.hist[-3]) / (self.dt * self.dt)
        else:
            a = 0.0
        n = 4; h = self.dt / n           # אינטגרציה סמי-אימפליציטית בתת-צעדים – יציב
        for _ in range(n):
            self.v += (-a - 2 * self.z * self.om * self.v - self.om * self.om * self.x) * h
            self.x += self.v * h
        return float(np.tanh(self.x * self.g))


def weights(v):
    """פרופילי המשקל לפי הגובה: נשימה (0 ברגליים → 1 בכתפיים, וקבוע בראש) ובד (מרבי בשוליים, 0 בכפות הרגליים ומעל המותניים)."""
    f = np.clip((v - FEET_FRAC) / (1 - HEAD_FRAC - FEET_FRAC), 0, 1)
    wb = f * f * (3 - 2 * f)                                            # smoothstep – בלי קפיצה
    hem = np.clip((v - FEET_FRAC) / 0.08, 0, 1) * np.clip((0.55 - v) / 0.25, 0, 1)
    return wb, hem


def displacement(fig, v, ph, fh, t, amp=1.0, seed=1, fire=None, fire_amp=1.0, lag=0.0, lag_amp=1.0, gait=0.0):
    """תזוזה (dx, dy) בפיקסלים למסך הנוכחי. הראש: dy אחיד (קשיח) ו-dx = 0.
    T-745: fire – ערוץ האוויר החם (מ-source_maps(push=...)), lag – מקדם האינרציה (CamInertia). בלעדיהם – כמו קודם."""
    r = np.random.RandomState(seed + 913)
    fb = 1.0 / (3.6 + r.rand())                                         # תדירות נשימה ~0.22–0.28 הרץ
    wb, hem = weights(v)
    br = math.sin(2 * math.pi * fb * t)
    dy = -BREATH * amp * fh * wb * np.sin(2 * math.pi * fb * t + ph)
    # הבד: גל שעולה מלמטה (הפאזה מתקדמת עם הגובה), שתי תדירויות – לא מטוטלת מכנית
    wave = (0.65 * np.sin(2 * math.pi * 0.31 * t + ph * 1.3 - 5.0 * v) +
            0.35 * np.sin(2 * math.pi * 0.83 * t + ph * 0.7 - 9.0 * v + 1.1))
    dx = SWAY * amp * fh * hem * wave
    if gait and gait > 0:
        # T-766: כהן הולך – הבד מתנדנד בקצב הצעדים (gait הרץ) ולא בגל האיטי של עומד: דחיפה בכל צעד (gait) ונדנוד
        # ימין-שמאל בקצב הפסיעה הכפולה (gait/2), גל שעולה מן השוליים; פלג הגוף העליון עולה ויורד מעט בכל צעד.
        # הרגליים – hem = 0 ו-wb = 0 ברצועת כפות הרגליים: אין "החלקה" על הרצפה (התמונה עצמה אינה זזה).
        sp = 2 * math.pi * gait * t + ph * 1.9
        gw = 0.7 * np.sin(sp - 2.5 * v) + 0.3 * np.sin(0.5 * sp - 1.5 * v + 0.8)
        dx = SWAY * GAIT_SWAY * amp * fh * hem * gw
        dy = dy - GAIT_BOB * amp * fh * wb * np.cos(sp)
    extra = (fire is not None and fire_amp > 0) or (lag and lag_amp > 0) or (gait and gait > 0)
    if fire is not None and fire_amp > 0:
        gust = 0.75 + 0.25 * (0.6 * np.sin(2 * math.pi * 0.47 * t + ph * 2.1) + 0.4 * np.sin(2 * math.pi * 1.13 * t + ph * 0.9 + 0.7))
        flut = np.sin(2 * math.pi * 2.1 * t + ph * 2.0 - 14.0 * v)
        dx = dx + SWAY * fire_amp * fh * hem * (FIRE_LEAN * fire * gust + FIRE_FLUTTER * np.abs(fire) * flut)
    if lag and lag_amp > 0:
        # השוליים הנמוכים מפגרים יותר (מטוטלת תלויה מן המותניים)
        dx = dx + INERTIA * lag_amp * float(lag) * fh * hem * np.clip((0.6 - v) / 0.5, 0, 1)
    dx = dx * fig; dy = dy * fig
    if extra:
        dx = CLAMP_PX * np.tanh(dx / CLAMP_PX)
    return dx.astype(np.float32), dy.astype(np.float32), br


def apply(col, dx, dy):
    """עיוות אחורה (remap) של col לפי (dx, dy). col: float HxWxC."""
    H, W = col.shape[:2]
    if float(np.abs(dx).max()) < 1e-3 and float(np.abs(dy).max()) < 1e-3: return col
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    return cv2.remap(col, X - dx, Y - dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def measure(dx, dy, fig, v, ph=None):
    """מדדים לדוח: (px_max, head_deform, feet_px). העיוות בראש – לכל דמות לחוד (ph מזהה את הדמות)."""
    mag = np.hypot(dx, dy)
    px = float(mag.max())
    head = (fig > 0.97) & (v >= 1 - HEAD_FRAC + 0.02) & (v <= 1.0)
    hd = 0.0
    if head.any():
        ids = np.round(ph[head], 2) if ph is not None else np.zeros(int(head.sum()))
        for u in np.unique(ids):
            sel = ids == u
            hd = max(hd, float(dy[head][sel].std() + np.abs(dx[head][sel]).max()))
    feet = (fig > 0.5) & (v <= FEET_FRAC * 0.8)
    ft = float(mag[feet].max()) if feet.any() else 0.0
    return px, hd, ft


def fire_corr_accum(acc, dx, fig, v, fire):
    """T-745: צבירת המתאם בין dx בשולי הבגד לבין הכיוון "הרחק מן האש" (sign(fire)). acc – מילון (נוצר אם None).
    מחזיר acc; fire_corr(acc) – הערך."""
    if acc is None: acc = dict(sxy=0.0, sxx=0.0, syy=0.0)
    wb, hem = weights(v)
    sel = (fig > 0.5) & (hem > 0.3) & (np.abs(fire) > 0.05)
    if sel.any():
        a = np.sign(fire[sel]).astype(np.float64); x = dx[sel].astype(np.float64)
        acc['sxy'] += float((a * x).sum()); acc['sxx'] += float((x * x).sum()); acc['syy'] += float((a * a).sum())
    return acc


def fire_corr_need(push):
    """T-745: הסף למתאם לפי עוצמת הדחיפה: מלא (FIRE_CORR_MIN) כשהדחיפה החזקה ≥ 0.5; ליד אש רחוקה הנטייה חלשה במכוון
    (הנדנוד העצמאי שולט) – הסף יורד באופן יחסי."""
    m = max([abs(p) for p in push] or [0.0])
    return FIRE_CORR_MIN * min(1.0, m / FIRE_CORR_SAT)


def fire_corr(acc):
    if not acc or acc['sxx'] <= 0 or acc['syy'] <= 0: return None
    return acc['sxy'] / math.sqrt(acc['sxx'] * acc['syy'])


def hem_dx_mean(dx, fig, v, ph=None):
    """T-766: ממוצע dx בשולי הבגד – לכל דמות לחוד (ph מזהה את הדמות; בלי ph – ממוצע אחד). מחזיר רשימה (סדר קבוע לפי ph)."""
    wb, hem = weights(v)
    sel = (fig > 0.5) & (hem > 0.3)
    if not sel.any(): return [0.0]
    if ph is None: return [float(dx[sel].mean())]
    ids = np.round(ph[sel], 1); x = dx[sel]
    return [float(x[ids == u].mean()) for u in np.unique(ids)]


def peak_hz(series, fps, fmin=0.15):
    """T-766: התדירות השלטת (הרץ) בסדרה – סכום הספקטרום של כל הדמויות (כך ששתי דמויות בפאזה הפוכה אינן מבטלות זו את זו).
    series: רשימת ערכים, או רשימת רשימות (פריים × דמויות; אורך משתנה – לפי המינימום)."""
    rows = [r if hasattr(r, '__len__') else [r] for r in series]
    if len(rows) < 8: return None
    k = min(len(r) for r in rows)
    x = np.array([r[:k] for r in rows], np.float64)
    x = (x - x.mean(axis=0)) * np.hanning(len(x))[:, None]
    n = 1 << int(math.ceil(math.log2(len(x) * 4)))
    sp = (np.abs(np.fft.rfft(x, n, axis=0)) ** 2).sum(axis=1); fr = np.fft.rfftfreq(n, 1.0 / fps)
    sp[fr < fmin] = 0
    return float(fr[int(np.argmax(sp))])

# ---------------------------------------------------------------- T-765 (הממציא, לילה לח): אין "רוח" שסותרת את עמוד העשן
# "לא נצחה הרוח את עמוד העשן" (אבות ה,ה; יומא כא,ב): העשן עולה ישר, ולכן בד הכהנים אסור שיראה רוח כללית לצד אחד. התנועה
# האופקית היחידה בבד היא האוויר החם מן המערכה (fire_push) – היא חייבת להיות "הרחק מן העמוד" לכל דמות, לדעוך עם המרחק ממנו,
# ובשתי דמויות משני צדי העמוד במרחק דומה – סימנים מנוגדים ובגודל דומה (רכיב משותף ≈ 0).
WIND_MIN = 0.05        # דחיפה קטנה מזה – אינה נבדקת (אין תנועה נראית)
WIND_DECAY_TOL = 0.05  # דמות רחוקה יותר מאותו צד – דחיפתה לא תעלה על הקרובה ביותר מזה
WIND_PAIR_RATIO = 1.3  # זוג משני הצדדים "במרחק דומה" – יחס המרחקים עד זה
WIND_COMMON_MAX = 0.35 # FAIL: הרכיב המשותף (רוח) בזוג כזה – מעל שבר זה מגודל הדחיפה הממוצע


def smoke_wind(push, boxes, col_x, fig_dist=None):
    """push – דחיפה לכל דמות (fire_push), boxes – תיבות (פיקסלים), col_x – x של עמוד העשן (פיקסלים).
    fig_dist (רשות) – מרחק לכל דמות (למשל תלת-ממדי); ברירת המחדל: |cx − col_x|.
    מחזיר dict: side_bad – דמויות שנדחפות אל העמוד (או מעבר לו), decay_bad – זוגות (קרובה, רחוקה) מאותו צד שהרחוקה נדחפת
    יותר, wind – הרכיב המשותף המרבי בזוגות משני הצדדים במרחק דומה (שבר מגודל הדחיפה), pairs – מספר הזוגות, ok."""
    cx = [0.5 * (b[0] + b[2]) for b in boxes]
    dist = list(fig_dist) if fig_dist is not None else [abs(c - col_x) for c in cx]
    side = [1.0 if c >= col_x else -1.0 for c in cx]
    side_bad = [i for i, p in enumerate(push) if abs(p) > WIND_MIN and p * side[i] < 0]
    decay_bad = []
    for i in range(len(push)):
        for j in range(len(push)):
            if i != j and side[i] == side[j] and dist[i] < dist[j] and abs(push[j]) > abs(push[i]) + WIND_DECAY_TOL:
                decay_bad.append((i, j))
    wind, pairs = 0.0, 0
    for i in range(len(push)):
        for j in range(len(push)):
            if side[i] < 0 < side[j] and abs(push[i]) > WIND_MIN and abs(push[j]) > WIND_MIN:
                lo, hi = sorted((max(dist[i], 1e-6), max(dist[j], 1e-6)))
                if hi / lo > WIND_PAIR_RATIO: continue
                pairs += 1
                mag = 0.5 * (abs(push[i]) + abs(push[j]))
                wind = max(wind, abs(0.5 * (push[i] + push[j])) / mag)
    ok = not side_bad and not decay_bad and wind <= WIND_COMMON_MAX
    return dict(side_bad=side_bad, decay_bad=decay_bad, wind=round(wind, 3), pairs=pairs, ok=ok)
