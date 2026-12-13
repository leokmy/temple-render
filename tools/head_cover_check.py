#!/usr/bin/env python3
# head_cover_check.py – T-1404 (הממציא, סבב תחנה 9, 13.12.2026): בודק "ראש מגולה" לפריימי רינדור ולתמונות מחולל.
# בלי bpy, בלי רשת עצבית – cv2 + numpy בלבד. הכלי מזהיר ומכין גיליון ראשים למבט בעין; הוא אינו מכריע.
#
# למה: החלטת מיכאל מ-13.12.2026 – "כולם על כיסויי ראש כיפות וכדו'": אין דמות גלוית ראש במודל, ברינדורים ובתמונות המחולל.
#   מקורות (לשון המקור ב-data/texts; לבדיקת הבודק ההלכתי):
#   - כהנים – מגבעות: שמות כח,מ ("ומגבעות תעשה להם"); שמות כט,ט ("וחבשת להם מגבעת").
#   - רקע למנהג כיסוי הראש (מאוחר לזמן הבית – לא מקור למראה המקדש): טור אורח חיים סימן ב ("ויכסה ראשו... רב הונא לא אזיל
#     ד' אמות בגילוי הראש"); מקורו בקידושין לא,א ("רב הונא בריה דרב יהושע") – אומת מול data/texts (הבודק ההלכתי, תחנה 9, T-1408).
#   ההחלטה עצמה (שכל דמות, גם ישראל ולוי, תהיה מכוסת ראש) היא של מיכאל; הכלי אינו טוען דבר על צורת הכיסוי או על צבעו.
#
# T-1409 (הממציא, תחנה 10, 13.12.2026) – זיהוי הדמויות הוחלף (המדידה: data/head_cover_check_station10.md):
#   - כתם ראש נמצא גם כ"כתם כהה מסביבתו" (black-hat), כך שנמצאים ראשים מעל בגד לבן שבצל ובשורה צפופה;
#   - מתחת לכתם נדרש בגד בהיר וחסר צבע **בצורת כתפיים** – תחום משני צדיו, 1.3–4.6 רוחבי ראש (שדה figure: 'כתפיים' / 'שורה');
#     כתם שמתחתיו משטח לבן שאינו תחום (אבן, רצפה, גוף בתקריב) נשאר ברשימה כ-'חלש' ופסקו לעולם אינו "חשד";
#   - כתם רווי צבע (זהב, עץ) או כהה ואחיד לגמרי (צל) אינו "חשד"; ראש מאושר שמעליו קיר בהיר **חלק** – "חשד" (קודם: "לא ברור");
#   - כיסוי בהיר שנבדל מן הרקע שבצדדיו נחשב כיסוי גם כשהרקע בהיר. כיסוי שאינו בהיר (כיפה חומה/כהה) – עדיין "חשד" (T-1441).
#   הסעיפים 1–4 שלהלן מתארים את T-1404; מה שהשתנה – כאן.
#
# מה הכלי עושה:
#   1. מוצא "ראשים": כתם קטן בגוון עור או כהה (פנים, שיער, עורף) שמתחתיו כתפיים בבגד לבן/בהיר. כלומר רק דמויות בלבוש לבן
#      (כהנים, ורוב דמויות המודל). דמות בבגד צבעוני אינה נמצאת כלל – לה צריך תיבת ראש ידנית (--boxes).
#   2. תיבת הראש = הכתם, מורחב כלפי מעלה (מקום הכיסוי), ושתי תיבות רקע מצדדיה.
#   3. בחלק העליון של התיבה: שיעור הפיקסלים הלבנים (כיסוי בהיר), בניכוי שיעורם ברקע שבצדדים.
#   4. פסק לכל ראש:  "מכוסה"   – יש כיסוי בהיר מעל הראש;
#                    "חשד"     – אין מעליו כיסוי בהיר  → להביט בעין;
#                    "לא ברור" – הרקע שמאחורי הראש לבן ואי אפשר להבחין (בתיבה ידנית: גם כשלא נמצא בה ראש).
#
# גבולות (ביושר – המדידה על תמונות התחנה ב-data/head_cover_check_station9.md):
#   - רק כיסוי **בהיר** מזוהה. כיפה כהה או צבעונית תסומן "חשד" (אזהרת שווא). לכן זו אזהרה למבט בעין, לא כשל.
#   - דמות שאינה בלבן, ראש קטן מ-MIN_HEAD מגובה הפריים, דמות כפופה/משתחווה, ראש שכולו עטוף לבן (מצנפת במבט מאחור בלי
#     עורף נראה) – אינם נמצאים כלל, ולכן גם אינם נספרים. "לא נמצאו ראשים" אינו ראיה שאין דמויות.
#   - יד, אבנט, צל או כלי כהה שמתחתיהם בד לבן עלולים להיחשב "ראש" (אזהרת שווא או "מכוסה" שווא).
#   - קיר בגוון עור (זהב, אבן צהבהבה) או צל כהה מאחורי הראש – הראש מתמזג ברקע ואינו נמצא.
#   - רקע לבן (אבן בהירה, שמים שרופים) מאחורי הראש → "לא ברור"; ראש מגולה לפני קיר בהיר אינו נתפס.
#   - "מכוסה" אינו ערובה: בד לבן שמאחורי הראש (דמות אחרת, שרוול) נספר ככיסוי.
#   קוד היציאה 0 גם כשיש חשדות; --strict מחזיר 1 אם יש "חשד" (לא לשימוש כשער – שיעור אזהרות השווא גבוה).
#
# תיבות ידניות (--boxes קובץ JSON; רשות): {"<שם הקובץ בלי סיומת>": [[x0, y0, x1, y1], ...]} – תיבות **ראש** בשברי הפריים 0–1
#   (x משמאל, y מלמעלה; התיבה כוללת את הראש ואת כיסויו). כשיש תיבות לתמונה – הזיהוי האוטומטי מדולג בה.
#   מפתחות שמתחילים ב-"_" אינם נקראים. (data/subject_boxes.json ו-data/material_regions.json אינם תיבות ראש ואינם נקראים כאן.)
#
# שימוש: python3 -I tools/head_cover_check.py <תמונה או תיקייה> [עוד...] [--boxes heads.json] [--json out.json]
#                                             [--sheet sheet.jpg] [--pattern '*_preview.jpg'] [--strict]
#   --sheet: גיליון של כל הראשים שנמצאו (מוגדלים) עם הפסק – בשביל המבט בעין. אל תשמור גיליון של תמונות מחולל במאגר.
import os, sys, json, glob, fnmatch, argparse
import numpy as np
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_EXT = ('.jpg', '.jpeg', '.png')

WHITE_S_MAX = 50        # רוויה מרבית (0–255) של "בד לבן"
WHITE_V_MIN = 120       # בהירות מזערית של "בד לבן"
MIN_HEAD = 0.012        # גובה מזערי של כתם ראש (פנים/שיער), כשבר מגובה הפריים
MAX_HEAD = 0.22
HEAD_ASPECT = (0.5, 1.8)   # רוחב/גובה של כתם הראש
HEAD_FILL = 0.5         # שטח הכתם / שטח התיבה החוסמת
SHOULDERS_MIN = 0.45    # שיעור הלבן בתיבת הכתפיים שמתחת לכתם
HEAD_UP = 0.8           # הרחבת התיבה כלפי מעלה (מקום הכיסוי), ביחידות גובה הכתם
CROWN = 0.45            # החלק העליון של תיבת הראש שבו מחפשים כיסוי
COVER_MIN = 0.3         # שיעור לבן (מעבר לרקע) בחלק העליון → "מכוסה"
HEAD_MIN = 0.15         # בתיבה ידנית: שיעור עור/כהה (מעבר לרקע) → "יש ראש"
BG_WHITE_MAX = 0.6      # רקע שיותר מזה ממנו לבן → "לא ברור"
# T-1409 (תחנה 10): זיהוי דמויות
BH_SCALES = (0.014, 0.022, 0.035, 0.055, 0.09, 0.14)   # קני המידה של חיפוש "כתם כהה מסביבתו" (גובה ראש כשבר מגובה הפריים)
BH_MIN = 22             # כמה הכתם כהה מסביבתו (L של Lab, 0–255)
ROUND_TOP = 0.85        # רוחב 15% השורות העליונות של הכתם, חלקי רוחבו המרבי – מעל זה הקצה העליון ישר ולא ראש
RECT_FILL = 0.93        # כתם שממלא יותר מזה מתיבתו – מלבן (פתח, חלון), לא ראש
GARMENT_TOL = (22, 9)   # סטייה מותרת מצבע הבגד: בהירות, וכל אחד מערוצי הצבע
SHOULDER_W = (1.3, 4.6) # רוחב הבגד בשורות הכתפיים, ברוחבי ראש
UNBOUNDED_MAX = 0.5     # שיעור שורות הכתפיים שבהן הבגד אינו תחום – מעל זה אין "כתפיים"
ROW_UNBOUNDED_MAX = 0.75   # כנ"ל, לראש שעומד בשורת ראשים מאושרים
CONTRAST_MIN = 25       # הבדל מזערי בין צבע הראש לצבע הבגד (סכום הפרשי Lab)
LIGHTER_MIN = 15        # הבגד בהיר מן הראש לפחות בזה (L)
CLOTH_CHROMA_MAX = 22   # הבגד חסר צבע: |a|+|b| של Lab – אבן צהבהבה, זהב ועץ נדחים
COVER_DIST = 12.0       # כיסוי בהיר שנבדל מן הרקע שבשני צדדיו (סכום הפרשי Lab) – גם כשהרקע בהיר
HEAD_CHROMA_MAX = 42    # כתם "ראש" שרוויית צבעו (|a|+|b|) מעל זה – זהב או עץ, לא שיער ולא עור
HEAD_SD_MIN = 8.0       # כתם כהה (L < HEAD_FLAT_L) שסטיית הבהירות שבו קטנה מזה – צל אחיד, לא ראש
HEAD_FLAT_L = 90
FLAT_GRAD = 5.0         # רקע "חלק" מעל הראש: אחוזון 95 של שיפוע הבהירות קטן מזה
FLAT_DIFF = 8.0         # ...והבהירות שמעל הראש שווה לזו שבצדדיו עד כדי זה

COVERED, SUSPECT, UNCLEAR = 'מכוסה', 'חשד', 'לא ברור'


def masks(bgr):
    """(לבן, עור, כהה) – מסכות בוליאניות. גוון עור: H 0–25 או 170–180 (סולם OpenCV), רוויה 45–210, בהירות ≥ 70."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    white = (s <= WHITE_S_MAX) & (v >= WHITE_V_MIN)
    skin = ((h <= 25) | (h >= 170)) & (s >= 45) & (s <= 210) & (v >= 70)
    dark = v < 70
    return white, skin, dark


def _iou_min(a, b):
    """שטח החיתוך חלקי שטח התיבה הקטנה – לאיחוד מועמדים כפולים."""
    i = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    return i / float(min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])) + 1e-9)


def head_blobs(bgr, white, skin, dark):
    """T-1409: כתמי ראש (x0, y0, x1, y1) משני מקורות – (א) כמו ב-T-1404: כתם עור/כהה שאינו לבן; (ב) כתם **כהה מסביבתו**
    (black-hat על הבהירות, בכמה קני מידה) בגוון עור/כהה – כך נמצא ראש גם כשהבגד שמתחתיו בצל, וכשצללים שבין הדמויות מחברים
    את הראשים לכתם אחד. מלבן מלא (פתח, חלון – קצוות ישרים) נדחה ב-RECT_FILL."""
    H, W = white.shape
    L = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)[..., 0]
    k = max(1, int(round(H / 540)))
    out = []

    def take(m, hmin, hmax, strict_rect):
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
        for i in range(1, n):
            x, y, w, h, area = (int(t) for t in st[i])
            if not (hmin <= h <= hmax) or w < 3: continue
            if not (HEAD_ASPECT[0] <= w / h <= HEAD_ASPECT[1]) or area / (w * h) < HEAD_FILL: continue
            if strict_rect and h >= 12 * k and area / (w * h) > RECT_FILL: continue
            if strict_rect and h >= 10:       # ראש מעוגל למעלה; צל, פתח ואבן – קצה עליון ישר
                rows = (lab[y:y + h, x:x + w] == i).sum(axis=1)
                if rows[:max(1, int(round(0.15 * h)))].mean() > ROUND_TOP * rows.max(): continue
            b = (x, y, x + w, y + h)
            if any(_iou_min(b, c) > 0.3 for c in out): continue
            out.append(b)

    take(cv2.morphologyEx(((skin | dark) & ~white).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2 * k + 1, 2 * k + 1), np.uint8)),
         MIN_HEAD * H, MAX_HEAD * H, False)
    hc = skin | dark
    for s in BH_SCALES:
        d = max(5, int(round(s * H)))
        q = int(2.2 * d) | 1
        bh = cv2.morphologyEx(L, cv2.MORPH_BLACKHAT, np.ones((q, q), np.uint8))
        o = max(3, (d // 2) | 1)
        m = cv2.morphologyEx(((bh > BH_MIN) & hc).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (o, o)))
        take(m, max(MIN_HEAD * H, 0.6 * d), min(MAX_HEAD * H, 1.8 * d), True)
    return out


def shoulders(lab, box):
    """T-1409: האם מתחת לכתם יש "בגד בצורת כתפיים" – כתם בצבע אחיד (כצבע הטלאי שמתחת לראש), שרוחבו בשורות הכתפיים
    SHOULDER_W[0]–SHOULDER_W[1] מרוחב הראש והוא **תחום משני צדיו**. קיר אבן, רצפה או גוף בתקריב ממשיכים הלאה ואינם תחומים.
    מחזיר dict: width (ברוחבי ראש), unbounded (שיעור השורות שבהן הבגד מגיע לקצה חלון החיפוש), contrast (ראש מול בגד), או None."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    H, W = lab.shape[:2]
    py0, py1 = y1 + max(1, int(0.25 * h)), y1 + max(3, int(0.9 * h))
    if py1 >= H or w < 3: return None
    q = max(0, w // 4)
    g = np.median(lab[py0:py1, x0 + q:x1 - q + 1].reshape(-1, 3).astype(float), axis=0)
    hd = np.median(lab[y0:y1, x0 + q:x1 - q + 1].reshape(-1, 3).astype(float), axis=0)
    wx0, wx1 = max(0, x0 - 3 * w), min(W, x1 + 3 * w)
    cx = (x0 + x1) // 2 - wx0
    ws, unb = [], 0
    for yy in range(y1 + max(1, int(0.5 * h)), min(H, y1 + max(3, int(1.3 * h)))):
        row = lab[yy, wx0:wx1].astype(float)
        sim = (np.abs(row[:, 0] - g[0]) < GARMENT_TOL[0]) & (np.abs(row[:, 1] - g[1]) < GARMENT_TOL[1]) & (np.abs(row[:, 2] - g[2]) < GARMENT_TOL[1])
        if not sim[cx]: ws.append(0); continue
        gaps = np.flatnonzero(~sim)
        lft = gaps[gaps < cx]; rgt = gaps[gaps > cx]
        l = int(lft[-1]) + 1 if len(lft) else 0
        r = int(rgt[0]) - 1 if len(rgt) else len(sim) - 1
        if l == 0 or r == len(sim) - 1: unb += 1
        ws.append(r - l + 1)
    if not ws: return None
    return {'width': float(np.median(ws)) / w, 'unbounded': unb / float(len(ws)), 'contrast': float(np.abs(g - hd).sum()),
            'lighter': float(g[0] - hd[0]), 'chroma': float(abs(g[1] - 128) + abs(g[2] - 128))}


def find_heads(white, skin, dark, bgr=None):
    """מועמדים לראש: כתם ראש (head_blobs) שמתחתיו בגד בצורת כתפיים (shoulders). מחזיר רשימת (תיבה, חוזק):
    'כתפיים' – נמצאו כתפיים תחומות; 'שורה' – הבגד אינו תחום לגמרי אבל יש לפחות שני ראשים מאושרים באותו גובה ובאותו גודל
    (שורת אנשים כתף אל כתף); 'חלש' – רק התנאי הישן של T-1404 (לבן מתחת לכתם) בלי צורת כתפיים: הפסק שלו לעולם אינו "חשד".
    תיבת הראש – הכתם, מורחב כלפי מעלה ב-HEAD_UP מגובהו (מקום הכיסוי). bgr=None – ההתנהגות הישנה (לבן מתחת לכתם בלבד)."""
    H, W = white.shape
    ext = lambda b: (int(round(b[0] - 0.1 * (b[2] - b[0]))), int(round(b[1] - HEAD_UP * (b[3] - b[1]))), int(round(b[2] + 0.1 * (b[2] - b[0]))), b[3])
    old_sh = lambda b: frac(white, (int(b[0] - 0.6 * (b[2] - b[0])), b[3], int(b[2] + 0.6 * (b[2] - b[0])), int(b[3] + max(2, b[3] - b[1]))))
    if bgr is None:
        k = max(1, int(round(H / 540)))
        hm = cv2.morphologyEx(((skin | dark) & ~white).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2 * k + 1, 2 * k + 1), np.uint8))
        n, lab_, st, _ = cv2.connectedComponentsWithStats(hm, 8)
        out = []
        for i in range(1, n):
            x, y, w, h, area = (int(t) for t in st[i])
            if not (MIN_HEAD * H <= h <= MAX_HEAD * H) or w < 3: continue
            if not (HEAD_ASPECT[0] <= w / h <= HEAD_ASPECT[1]) or area / (w * h) < HEAD_FILL: continue
            sh = old_sh((x, y, x + w, y + h))
            if sh is None or sh < SHOULDERS_MIN: continue
            out.append((ext((x, y, x + w, y + h)), 'חלש'))
        return sorted(out)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    cand = [(b, shoulders(lab, b)) for b in head_blobs(bgr, white, skin, dark)]
    strong, rest = [], []
    cloth = lambda s: s['lighter'] >= LIGHTER_MIN and s['chroma'] <= CLOTH_CHROMA_MAX     # בד בהיר מן הראש ובלי צבע (לבן, גם בצל)
    for b, s in cand:
        if s and cloth(s) and s['contrast'] >= CONTRAST_MIN and SHOULDER_W[0] <= s['width'] <= SHOULDER_W[1] and s['unbounded'] < UNBOUNDED_MAX:
            strong.append(b)
        else: rest.append((b, s))
    out = [(ext(b), 'כתפיים') for b in strong]
    for b, s in rest:
        h = b[3] - b[1]
        row = [c for c in strong if abs(c[1] - b[1]) <= 1.2 * h and 0.65 <= (c[3] - c[1]) / float(h) <= 1.55 and abs(c[0] - b[0]) <= 12 * (b[2] - b[0])]
        if s and cloth(s) and s['contrast'] >= CONTRAST_MIN and s['width'] >= SHOULDER_W[0] and s['unbounded'] < ROW_UNBOUNDED_MAX and len(row) >= 2:
            out.append((ext(b), 'שורה'))
        else:
            sh = old_sh(b)
            if sh is not None and sh >= SHOULDERS_MIN and (s is None or s['unbounded'] >= UNBOUNDED_MAX or s['width'] > SHOULDER_W[1]) \
                    and (s is None or s['contrast'] >= CONTRAST_MIN):
                out.append((ext(b), 'חלש'))
    return sorted(out)


def frac(mask, box):
    x0, y0, x1, y1 = box
    H, W = mask.shape
    x0, x1 = max(0, x0), min(W, x1); y0, y1 = max(0, y0), min(H, y1)
    if x1 - x0 < 1 or y1 - y0 < 1: return None
    return float(mask[y0:y1, x0:x1].mean())


def flat_above(L, box):
    """T-1409: האם מעל הראש רקע חלק ורציף (אין שם שום עצם – גם לא כיסוי לבן על קיר לבן, שיש לו קו מתאר וצל).
    מחזיר (שיפוע – אחוזון 95, הפרש הבהירות בין מה שמעל הראש לבין צדדיו)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    H, W = L.shape
    ya, yb = max(0, y0), max(0, y0) + max(2, int(round(0.9 * CROWN * h)))
    xa, xb = max(0, x0 - w // 2), min(W, x1 + w // 2)
    reg = L[ya:yb, xa:xb].astype(np.float32)
    if reg.shape[0] < 2 or reg.shape[1] < 4: return None
    gx, gy = np.abs(np.diff(reg, axis=1)), np.abs(np.diff(reg, axis=0))
    grad = max(float(np.percentile(gx, 95)), float(np.percentile(gy, 95)))
    yc = ya + (yb - ya) // 2          # החצי התחתון – צמוד לראש, שם היה הכיסוי אילו היה
    mid = L[yc:yb, max(0, x0 + w // 5):min(W, x1 - w // 5)].astype(np.float32)
    side = np.concatenate([L[yc:yb, xa:max(xa + 1, x0)].ravel(), L[yc:yb, min(xb - 1, x1):xb].ravel()]).astype(np.float32)
    if not mid.size or not side.size: return None
    return grad, abs(float(mid.mean()) - float(side.mean()))


def judge_head(white, skin, dark, box, known_head=False, strength=None, L=None, lab=None):
    """פסק לתיבת ראש אחת: dict עם verdict ועם השיעורים שעליהם הוא נשען.
    strength (T-1409): 'כתפיים'/'שורה' – דמות מאושרת: על רקע לבן **חלק** מעל הראש הפסק "חשד" (אין שם כיסוי);
    'חלש' – לא נראו כתפיים: "חשד" מוחלף ב"לא ברור"."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    H, W = white.shape
    r = {'box_px': [int(t) for t in box]}
    if w < 3 or h < 3 or y0 < 0 or x0 < 0 or x1 > W:
        r.update(verdict=UNCLEAR, why='הראש חתוך בשולי הפריים או קטן מדי'); return r
    crown = (x0, y0, x1, y0 + max(1, int(round(CROWN * h))))
    sides = [(x0 - w, y0, x0 - max(1, w // 4), y1), (x1 + max(1, w // 4), y0, x1 + w, y1)]

    def bg(mask):
        v = [f for f in (frac(mask, b) for b in sides) if f is not None]
        return min(v) if v else 0.0      # הצד ה"נקי" יותר – כדי שדמות שכנה לא תמחק את הראש

    bw, bs, bd = bg(white), bg(skin), bg(dark)
    cw = frac(white, crown)
    cover = max(0.0, cw - bw)
    head = max(0.0, frac(skin, box) - bs) + max(0.0, frac(dark, box) - bd)
    r.update(cover_white=round(cover, 3), head_skin_or_dark=round(head, 3), bg_white=round(bw, 3), bg_skin=round(bs, 3))
    rel = None
    if lab is not None and strength in ('כתפיים', 'שורה'):
        med = lambda b: (np.median(lab[max(0, b[1]):b[3], max(0, b[0]):b[2]].reshape(-1, 3).astype(float), axis=0)
                         if b[3] > max(0, b[1]) and b[2] > max(0, b[0]) and b[0] < W else None)
        q = w // 5
        c = med((x0 + q, crown[1], x1 - q, crown[3]))
        hd = med((x0 + q, y0 + int(0.6 * h), x1 - q, y1))
        sd = [m for m in (med((x0 - w, crown[1], x0 - max(1, w // 4), crown[3])), med((x1 + max(1, w // 4), crown[1], x1 + w, crown[3]))) if m is not None]
        if c is not None and hd is not None and sd:
            rel = min(float(np.abs(c - m).sum()) for m in sd)
            bright = c[0] - hd[0] >= LIGHTER_MIN and abs(c[1] - 128) + abs(c[2] - 128) <= CLOTH_CHROMA_MAX
            r['cover_vs_bg'] = round(rel, 1)
            if not (bright and rel >= COVER_DIST): rel = None
    fl = flat_above(L, box) if (L is not None and strength in ('כתפיים', 'שורה')) else None
    if fl: r.update(above_grad=round(fl[0], 1), above_diff=round(fl[1], 1))
    if rel is not None and cover < COVER_MIN:
        r.update(verdict=COVERED, why='ראש, ומעליו כיסוי בהיר שנבדל מן הרקע שבצדדיו')
    elif bw > BG_WHITE_MAX and fl and fl[0] < FLAT_GRAD and fl[1] < FLAT_DIFF:
        r.update(verdict=SUSPECT, why='ראש מעל כתפיים, ומעליו רקע בהיר חלק – אין שם כיסוי; להביט בעין')
    elif bw > BG_WHITE_MAX:
        r.update(verdict=UNCLEAR, why='הרקע שמאחורי הראש לבן – אי אפשר להבחין בכיסוי בהיר')
    elif not known_head and head < HEAD_MIN:
        r.update(verdict=UNCLEAR, why='לא נמצא ראש (עור/שיער) בתיבה')
    elif cover >= COVER_MIN:
        r.update(verdict=COVERED, why='ראש, וכיסוי בהיר בחלקו העליון')
    else:
        r.update(verdict=SUSPECT, why='נמצא ראש (עור/שיער) בלי כיסוי בהיר מעליו – להביט בעין')
    if strength == 'חלש' and r['verdict'] == SUSPECT:
        r.update(verdict=UNCLEAR, why='כתם כהה מעל לבן, בלי צורת כתפיים תחומה – כנראה אינו ראש (צל, יד, אבן)')
    if lab is not None and strength in ('כתפיים', 'שורה') and r['verdict'] == SUSPECT:
        # הכתם עצמו (בלי ההרחבה כלפי מעלה): זהב/עץ רווי, או כתם כהה אחיד לגמרי (צל) – אינם ראש
        yb, q = y0 + int(round(h * HEAD_UP / (1 + HEAD_UP))), w // 4
        reg = lab[max(0, yb):y1, x0 + q:x1 - q].reshape(-1, 3).astype(float)
        if len(reg):
            m = np.median(reg, axis=0); chroma = abs(m[1] - 128) + abs(m[2] - 128); sd = float(reg[:, 0].std())
            r.update(blob_L=round(float(m[0])), blob_chroma=round(float(chroma)), blob_sd=round(sd, 1))
            if chroma > HEAD_CHROMA_MAX:
                r.update(verdict=UNCLEAR, why='הכתם רווי צבע (זהב, עץ) – כנראה אינו ראש')
            elif sd < HEAD_SD_MIN and m[0] < HEAD_FLAT_L:
                r.update(verdict=UNCLEAR, why='כתם כהה אחיד (צל) – כנראה אינו ראש')
    if strength: r['figure'] = strength
    return r


def check_image(bgr, manual=None):
    """manual: רשימת תיבות ראש בשברי הפריים, או None לזיהוי אוטומטי. מחזיר רשימת פסקים."""
    white, skin, dark = masks(bgr)
    H, W = white.shape
    heads = []
    if manual:
        for b in manual:
            box = (int(round(b[0] * W)), int(round(b[1] * H)), int(round(b[2] * W)), int(round(b[3] * H)))
            r = judge_head(white, skin, dark, box); r['source'] = 'boxes'; heads.append(r)
    else:
        lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB); L = lab[..., 0]
        for box, strength in find_heads(white, skin, dark, bgr):
            r = judge_head(white, skin, dark, box, known_head=True, strength=strength, L=L, lab=lab); r['source'] = 'auto'; heads.append(r)
    return heads


def valid_box(b):
    return (isinstance(b, (list, tuple)) and len(b) == 4 and all(isinstance(t, (int, float)) and not isinstance(t, bool) for t in b)
            and 0 <= b[0] < b[2] <= 1 and 0 <= b[1] < b[3] <= 1)


def load_boxes(path):
    d = json.load(open(path, encoding='utf-8'))
    out = {}
    for k, v in d.items():
        if k.startswith('_'): continue
        if not isinstance(v, list) or not all(valid_box(b) for b in v):
            raise ValueError('תיבות לא תקינות ל-%s (נדרש [[x0, y0, x1, y1], ...] בשברים 0–1)' % k)
        out[k] = v
    return out


def imread(path):
    """cv2.imread אינו קורא נתיב עברי ב-Windows – קוראים דרך numpy."""
    try:
        return cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    except Exception:
        return None


def collect(paths, pattern):
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += sorted(f for f in glob.glob(os.path.join(p, '*')) if f.lower().endswith(IMG_EXT)
                          and fnmatch.fnmatch(os.path.basename(f), pattern))
        else: out.append(p)
    return out


def make_sheet(items, cell=96, cols=10):
    """items: [(תמונה, פסק)] → גיליון ראשים מוגדלים. מסגרת: ירוק – מכוסה, אדום – חשד, אפור – לא ברור."""
    col = {COVERED: (60, 170, 60), SUSPECT: (40, 40, 230), UNCLEAR: (150, 150, 150)}
    tiles = []
    for n, (img, r) in enumerate(items):
        x0, y0, x1, y1 = r['box_px']
        w, h = x1 - x0, y1 - y0
        H, W = img.shape[:2]
        a, b, c, d = max(0, x0 - w), max(0, y0 - h // 2), min(W, x1 + w), min(H, y1 + h // 2)
        if c - a < 2 or d - b < 2: crop = np.zeros((cell, cell, 3), np.uint8)
        else: crop = cv2.resize(img[b:d, a:c], (cell, cell), interpolation=cv2.INTER_CUBIC)
        crop = cv2.copyMakeBorder(crop, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=col[r['verdict']])
        cv2.putText(crop, str(n + 1), (7, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3)
        cv2.putText(crop, str(n + 1), (7, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        tiles.append(crop)
    if not tiles: return None
    while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
    return np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])


def main(argv=None):
    ap = argparse.ArgumentParser(description='בודק "ראש מגולה" (T-1404): מסמן ראשים שנראים בלי כיסוי בהיר – אזהרה למבט בעין, לא הכרעה.')
    ap.add_argument('paths', nargs='+', help='תמונות או תיקיות (jpg/png)')
    ap.add_argument('--boxes', help='JSON של תיבות ראש ידניות: {"<שם בלי סיומת>": [[x0,y0,x1,y1], ...]} בשברים 0–1')
    ap.add_argument('--pattern', default='*', help="תבנית שמות בתוך תיקייה (למשל '*_preview.jpg')")
    ap.add_argument('--json', help='לכתוב את הדוח המלא לקובץ')
    ap.add_argument('--sheet', help='לכתוב גיליון ראשים (jpg) למבט בעין – לא לשמור במאגר גיליון של תמונות מחולל')
    ap.add_argument('--strict', action='store_true', help='קוד יציאה 1 אם יש "חשד" (ברירת המחדל: אזהרה בלבד, קוד 0)')
    a = ap.parse_args(argv)
    try:
        boxes = load_boxes(a.boxes) if a.boxes else {}
    except (OSError, ValueError) as e:
        print('FAIL קובץ התיבות:', e); return 2
    files = collect(a.paths, a.pattern)
    if not files:
        print('FAIL לא נמצאו תמונות'); return 2
    rep, items, tot, bad = {}, [], {COVERED: 0, SUSPECT: 0, UNCLEAR: 0}, 0
    for f in files:
        img = imread(f)
        stem = os.path.splitext(os.path.basename(f))[0]
        if img is None:
            print('FAIL לא נקרא:', f); bad += 1; continue
        heads = check_image(img, boxes.get(stem))
        for r in heads:
            tot[r['verdict']] += 1; items.append((img, r)); r['sheet_no'] = len(items)
        key = os.path.basename(f)
        if key in rep: key = f.replace(os.sep, '/')      # אותו שם בשתי תיקיות – המפתח הוא הנתיב
        rep[key] = heads
        c = {v: sum(1 for r in heads if r['verdict'] == v) for v in tot}
        tag = 'WARN' if c[SUSPECT] else ('INFO' if not heads else 'OK  ')
        print('%s %s: ראשים %d – מכוסה %d, חשד %d, לא ברור %d%s' % (tag, os.path.basename(f), len(heads), c[COVERED], c[SUSPECT], c[UNCLEAR],
              '' if heads else ' (לא נמצא ראש מעל בגד לבן – אין זו ראיה שאין דמויות)'))
        for r in heads:
            if r['verdict'] == SUSPECT: print('     חשד #%d בתיבה %s – %s' % (r['sheet_no'], r['box_px'], r['why']))
    print('סיכום: %d תמונות, %d ראשים – מכוסה %d, חשד %d, לא ברור %d. זו אזהרה למבט בעין, לא הכרעה.'
          % (len(rep), sum(tot.values()), tot[COVERED], tot[SUSPECT], tot[UNCLEAR]))
    if a.json:
        json.dump({'tool': 'head_cover_check', 'task': 'T-1404', 'totals': tot, 'images': rep}, open(a.json, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
    if a.sheet:
        sh = make_sheet(items)
        if sh is not None:
            ok, buf = cv2.imencode('.jpg', sh, [cv2.IMWRITE_JPEG_QUALITY, 88])
            if ok: buf.tofile(a.sheet); print('גיליון הראשים:', a.sheet)
    if bad: return 2
    return 1 if (a.strict and tot[SUSPECT]) else 0


if __name__ == '__main__':
    sys.exit(main())
