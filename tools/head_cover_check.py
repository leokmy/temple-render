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

COVERED, SUSPECT, UNCLEAR = 'מכוסה', 'חשד', 'לא ברור'


def masks(bgr):
    """(לבן, עור, כהה) – מסכות בוליאניות. גוון עור: H 0–25 או 170–180 (סולם OpenCV), רוויה 45–210, בהירות ≥ 70."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    white = (s <= WHITE_S_MAX) & (v >= WHITE_V_MIN)
    skin = ((h <= 25) | (h >= 170)) & (s >= 45) & (s <= 210) & (v >= 70)
    dark = v < 70
    return white, skin, dark


def find_heads(white, skin, dark):
    """מועמדים לראש: כתם קטן בגוון עור או כהה (פנים / שיער / עורף) שמתחתיו כתפיים בבגד לבן.
    מחזיר תיבות ראש (x0, y0, x1, y1) – הכתם, מורחב כלפי מעלה ב-HEAD_UP מגובהו (מקום הכיסוי)."""
    H, W = white.shape
    k = max(1, int(round(H / 540)))
    hm = cv2.morphologyEx(((skin | dark) & ~white).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2 * k + 1, 2 * k + 1), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(hm, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, area = (int(t) for t in st[i])
        if not (MIN_HEAD * H <= h <= MAX_HEAD * H) or w < 3: continue
        if not (HEAD_ASPECT[0] <= w / h <= HEAD_ASPECT[1]) or area / (w * h) < HEAD_FILL: continue
        sh = frac(white, (int(x - 0.6 * w), y + h, int(x + 1.6 * w), int(y + h + max(2, h))))      # הכתפיים
        if sh is None or sh < SHOULDERS_MIN: continue
        out.append((int(round(x - 0.1 * w)), int(round(y - HEAD_UP * h)), int(round(x + 1.1 * w)), y + h))
    return sorted(out)


def frac(mask, box):
    x0, y0, x1, y1 = box
    H, W = mask.shape
    x0, x1 = max(0, x0), min(W, x1); y0, y1 = max(0, y0), min(H, y1)
    if x1 - x0 < 1 or y1 - y0 < 1: return None
    return float(mask[y0:y1, x0:x1].mean())


def judge_head(white, skin, dark, box, known_head=False):
    """פסק לתיבת ראש אחת: dict עם verdict ועם השיעורים שעליהם הוא נשען."""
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
    if bw > BG_WHITE_MAX:
        r.update(verdict=UNCLEAR, why='הרקע שמאחורי הראש לבן – אי אפשר להבחין בכיסוי בהיר')
    elif not known_head and head < HEAD_MIN:
        r.update(verdict=UNCLEAR, why='לא נמצא ראש (עור/שיער) בתיבה')
    elif cover >= COVER_MIN:
        r.update(verdict=COVERED, why='ראש, וכיסוי בהיר בחלקו העליון')
    else:
        r.update(verdict=SUSPECT, why='נמצא ראש (עור/שיער) בלי כיסוי בהיר מעליו – להביט בעין')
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
        for box in find_heads(white, skin, dark):
            r = judge_head(white, skin, dark, box, known_head=True); r['source'] = 'auto'; heads.append(r)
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
