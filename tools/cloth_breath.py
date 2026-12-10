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
"""
import math
import numpy as np
import cv2

BREATH = 0.0035        # משרעת הנשימה (שבר מגובה הדמות)
SWAY = 0.005           # משרעת שולי הבגד (שבר מגובה הדמות)
BREATH_PX_MAX = 4.0    # FAIL: תזוזה מרבית בפיקסלים (ב-1280)
HEAD_FRAC = 0.17       # החלק העליון של התיבה – ראש (זז כגוף קשיח)
FEET_FRAC = 0.05       # החלק התחתון – כפות הרגליים (לא זזות)


def source_maps(shape, boxes, kmask=None):
    """במרחב התמונה: ערוצים fig (מסכת הדמות, רכה), v (גובה יחסי בדמות: 0 ברגליים, 1 בקודקוד), ph (פאזה לכל דמות),
    fh (גובה הדמות בפיקסלים). boxes: [(x0,y0,x1,y1),...]; kmask: מסכת הכהנים (kohanim_mask) – אם אין, אליפסה בתוך התיבה."""
    H, W = shape[:2]
    fig = np.zeros((H, W), np.float32); v = np.zeros((H, W), np.float32)
    ph = np.zeros((H, W), np.float32); fh = np.zeros((H, W), np.float32)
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
    return fig, v, ph, fh


def weights(v):
    """פרופילי המשקל לפי הגובה: נשימה (0 ברגליים → 1 בכתפיים, וקבוע בראש) ובד (מרבי בשוליים, 0 בכפות הרגליים ומעל המותניים)."""
    f = np.clip((v - FEET_FRAC) / (1 - HEAD_FRAC - FEET_FRAC), 0, 1)
    wb = f * f * (3 - 2 * f)                                            # smoothstep – בלי קפיצה
    hem = np.clip((v - FEET_FRAC) / 0.08, 0, 1) * np.clip((0.55 - v) / 0.25, 0, 1)
    return wb, hem


def displacement(fig, v, ph, fh, t, amp=1.0, seed=1):
    """תזוזה (dx, dy) בפיקסלים למסך הנוכחי. הראש: dy אחיד (קשיח) ו-dx = 0."""
    r = np.random.RandomState(seed + 913)
    fb = 1.0 / (3.6 + r.rand())                                         # תדירות נשימה ~0.22–0.28 הרץ
    wb, hem = weights(v)
    br = math.sin(2 * math.pi * fb * t)
    dy = -BREATH * amp * fh * wb * np.sin(2 * math.pi * fb * t + ph)
    # הבד: גל שעולה מלמטה (הפאזה מתקדמת עם הגובה), שתי תדירויות – לא מטוטלת מכנית
    wave = (0.65 * np.sin(2 * math.pi * 0.31 * t + ph * 1.3 - 5.0 * v) +
            0.35 * np.sin(2 * math.pi * 0.83 * t + ph * 0.7 - 9.0 * v + 1.1))
    dx = SWAY * amp * fh * hem * wave
    dx = dx * fig; dy = dy * fig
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
