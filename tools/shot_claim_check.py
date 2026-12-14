#!/usr/bin/env python3
# shot_claim_check.py – T-1515 (הממציא, סבב תחנה 12, 13.12.2026): פריים החווה מול הצהרת השוט. בלי bpy – cv2 + numpy בלבד.
# הכלי מזהיר ומפנה את העין; הוא אינו שער ואינו מכריע. קוד היציאה 0 גם כשיש אזהרות (--strict: 1).
# הוא בדיקה נוספת – אינו מחליף ואינו מקל ב-shot_audit (סעיף 9, M077 – שנבדק מן המודל), ב-visual_qa, ב-shot_occlusion_report,
# ב-subject_exposure_check וב-head_cover_check, ואינו משנה אותם.
#
# למה: בסבב תחנה 11 (ריצת החווה 49101248051) נמצאו בעין, ולא בכלי, שתי תקלות:
#   - K65f_delatot_chatach_mimaarav: הערת השוט אומרת "אין דמות (M077)", ובפריים עומדות שלוש דמויות בלבן על רצפת האולם;
#   - K65e_delatot_mibifnim: עצם לא מזוהה בפינה השמאלית התחתונה של הפריים, מחוץ לתיבת הנושא.
#   shot_audit בודק את M077 מן המודל ומקובץ השוטים; שום כלי לא הביט בפריים עצמו מול מה שהשוט הצהיר.
#
# מה נבדק בכל פריים (על עותק 960×540):
#   C0 הצהרה סותרת (בלי תמונה): ההערה אומרת "אין דמות" (בלי סייג מקום) ובשוט יש שדה "figures" שאינו ריק – WARN.
#   C1 דמות בשוט שהוצהר ריק: כתם בהיר וחסר צבע (בגד לבן), בודד, צר מסביבתו, זקוף (גובה/רוחב 1.3–5), 4%–60% מגובה הפריים,
#      שחלקו העליון צר מגופו (ראש מעל כתפיים), שהשורה הרחבה שלו בחלקו התחתון (שולי הכתונת), ושסביבתו מימין ומשמאל כהה ממנו.
#      שוט שהוצהר ריק ויש בו מועמד – WARN "דמות בשוט שהוצהר ריק". שוט שלא הוצהר ריק – המועמדים נמנים כ-INFO בלבד.
#   C2 עצם לא צפוי בשוליים: צבר קטן וסגור של קווי מתאר (אופקיים וגם אנכיים), מחוץ לתיבת הנושא, שסביבתו חלקה (בודד – לא חלק
#      ממרקם או מהמון). צבר ש**נחתך בשפת הפריים** – WARN (כך נראו שני מקרי האמת); צבר שלם שיושב ברצועת השוליים (12% מכל
#      צד) – C2b, INFO בלבד (בכיול: רוב אלה כלים ודמויות שהשוט התכוון אליהם).
#      בלי תיבת נושא מוצהרת – נבדק בכל רצועת השוליים והשורה מסומנת "לא הוצהר נושא".
#
# מהי "הצהרת ריק": השדה "expect_figures": 0 בשוט (מפורש; גובר), או הערה (note) שיש בה "אין/בלי/ללא דמות|דמויות|אדם" שאין אחריה
#   סייג מקום ("אין דמות באולם" אינו הצהרת ריק לכל הפריים – שוט כזה מסומן "ריק חלקי" ו-C1 בו INFO בלבד), ובלי "figures" בשוט.
#   "expect_figures": N>0 – השוט מצהיר על דמויות; C1 בו INFO.
#   --assume-empty: להתייחס לכל הפריימים כאילו הוצהרו ריקים (לבדיקת תיקייה בלי קובץ שוטים).
#
# גבולות (ביושר; המדידה ב-data/shot_claim_check_station12.md):
#   - C1 מוצא רק דמות **בלבן, מוארת, זקופה ושלמה** על רקע כהה ממנה. דמות בצל, בבגד צבעוני, כפופה, חתוכה בשפת הפריים, גדולה
#     מ-60% מגובה הפריים או לפני קיר שיש בהיר – אינה נמצאת. "לא נמצא מועמד" אינו ראיה שהשוט ריק.
#   - C1 עלול לסמן עמוד שיש קצר, כד, נר או פס אור זקוף שראשו צר. לכן אזהרה למבט בעין.
#   - C2 אינו יודע מהו "צפוי": הוא מסמן כל עצם קטן ובודד בשוליים, גם כלי שרת שהשוט התכוון אליו וגם דמות בקצה הפריים.
#     עצם שבתוך מרקם עמוס (המון, אבני רצפה מודגשות) אינו נמצא. שיעור אזהרות השווא נמדד ונרשם בדוח – אינו אפס.
#   - אין כאן טענה הלכתית: הכלי אומר רק שהפריים אינו תואם את מה שהשוט הצהיר על עצמו.
#
# T-1520 + T-1521 (הממציא, סבב תחנה 14, 14.12.2026) – פחות אזהרות שווא ב-C2, ומדידת C1 מול אמת. שלוש תוספות, כולן רשות;
# בלעדיהן הכלי מתנהג בדיוק כבתחנה 12 (שום סף לא שונה):
#   --figures <תיקייה>: קובצי <שוט>_figures.json של tools/shot_figures.py (הטלת המודל למצלמת השוט, בלי רינדור). מהם:
#      C1m  שוט שהוצהר ריק ובמודל נראית בו דמות – WARN מן המודל (לא מן הצבע). אם במודל אין דמות נראית – מועמדי הצבע של C1
#           יורדים ל-INFO ("כתם אור"), כי האמת הגאומטרית גוברת על הצורה. (גבול: דמות שאינה מופע של אוסף kohen/levi/yisrael/goref
#           אינה מוכרת ל-shot_figures.)
#      כיסוי C1 – כמה מן הדמויות שבמודל נראות בפריים (שלמות, 4%–60% מגובה הפריים) נמצאו כמועמד, וכמה מועמדים אינם דמות.
#      C2: עצם חתוך בשפה שהוא דמות מן המודל ("דמות") או שעצם המודל שבתיבתו (objmap) נזכר בשמו בהערת השוט או מתחיל באחת
#           הקידומות שבשדה "expect_objects" של השוט ("מוצהר") – INFO ולא WARN. לכל עצם נרשם מהו לפי המודל. עצם-רקע (מעל 25% מן הפריים, כותל) אינו "מצהיר".
#      קובץ שהמצלמה שבו אינה מצלמת השוט – אינו בשימוש (נרשם FIG).
#   --known <json> (ברירת מחדל data/shot_claim_known.json אם קיים): עצמים שנבדקו בעין – {"known": [{"shot", "box", "what",
#      "verdict": "ok" | "defect", "seen_by"}]}. "ok" – INFO ("ידוע"); "defect" – נשאר WARN ("תקלה ידועה שלא תוקנה").
#   --baseline <דוח json קודם של הכלי, או תיקיית הפריימים של הריצה הקודמת>: עצם חתוך שהיה באותו מקום באותו שוט בריצה הקודמת –
#      INFO ("חוזר"); רק עצם **חדש** נשאר WARN. אם מצלמת השוט השתנתה בין הריצות – אין השוואה. זהירות: תקלה שלא נבדקה בעין בריצה
#      הקודמת תושתק כאן – לכן "חוזר" נמנה בסיכום, ותקלה שנמצאה נרשמת ב---known כ-"defect".
#   סדר ההכרעה לעצם חתוך: תקלה ידועה (WARN) ← דמות ← מוצהר ← ידוע ← חוזר ← אחרת WARN.
#
# שימוש: python3 -I tools/shot_claim_check.py <תיקיית פריימים או קובצי jpg/png> --shots shots/vNN.json[,עוד.json]
#            [--extra data/subject_boxes.json | --extra none] [--assume-empty] [--json report.json] [--sheet sheet.jpg] [--strict]
#            [--figures <תיקיית _figures.json>] [--known <json> | --known none] [--baseline <דוח קודם.json | תיקיית פריימים>]
#   --sheet: גיליון הפריימים שיש בהם אזהרה, עם המועמדים מסומנים (אדום – C1, צהוב – C2, ירוק – תיבת הנושא). לא לשמור במאגר.
#   שם הפריים = שם השוט (עם סיומת _a/_b/_c או מספר פריים אחרי קו תחתון – השם הארוך ביותר שמתאים).
# קוד יציאה: 0; עם --strict 1 אם יש WARN; 2 על שורת פקודה או קובץ שוטים לא תקינים. תמונה לא קריאה – WARN (לא דילוג).
import os, sys, re, json, glob, argparse
import numpy as np
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import shot_subjects as SS

W, H = 960, 540
# C1 – דמות בלבן
WHITE_CHROMA = 24.0          # Lab: מרחק מן האפור
WHITE_L = 120.0              # בהירות מזערית של בגד מואר (0–255)
TOPHAT_MIN = 28.0            # כמה הכתם בהיר מן השורה שסביבו
SCALES = (0.045, 0.11, 0.26)  # רוחב מרבי של דמות, בשברי רוחב הפריים – שלושה קני מידה
FIG_H = (0.04, 0.60)         # גובה הדמות בשברי גובה הפריים
FIG_ASPECT = (1.3, 5.0)      # גובה/רוחב
FIG_FILL = 0.38              # שטח הכתם / שטח התיבה
FIG_TAPER = 0.60             # רוחב רבע עליון / רוחב מרבי של השאר – ראש צר מכתפיים
FIG_WIDEST = 0.60            # השורה הרחבה ביותר של הכתם – בחלקו התחתון (שולי הכתונת); כתם אור על קיר רחב למעלה או באמצע
FIG_SIDE = 22.0              # הכתם בהיר מצדדיו לפחות בכך
# C2 – עצם בשוליים
MARGIN = 0.12
OBJ_MIN, OBJ_MAX = 0.025, 0.24   # צלע התיבה בשברי הפריים (המרבית מול גובה; המזערית – הצלע הארוכה)
OBJ_EDGE_MIN = 60                # פיקסלי קו מתאר מזעריים בצבר
OBJ_ORIENT = 0.18                # שיעור מזערי של קווים בכל אחד משני הכיוונים
OBJ_RING = 0.30                  # צפיפות הקווים בטבעת שסביב ≤ כך מצפיפותם בתיבה
OBJ_SUBJ_OVERLAP = 0.30          # יותר מכך בתוך תיבת הנושא – אינו "לא צפוי"

EMPTY_RE = re.compile(r'(?:אין|בלי|ללא)\s+(?:שום\s+)?(?:דמות|דמויות|אדם)(?![א-ת])\s*(\S*)')
PLACE_RE = re.compile(r'^[\(\[–-]*ב[א-ת]')       # "באולם", "בהיכל", "(בפריים" – סייג מקום


def claim_of(shot):
    """שוט ← ('empty' | 'partial' | 'figures' | 'none', הסבר). בלי תמונה."""
    if not isinstance(shot, dict): return 'none', 'אין שוט תואם'
    ef = shot.get('expect_figures')
    if isinstance(ef, (int, float)) and not isinstance(ef, bool):
        return ('empty', '"expect_figures": 0') if ef == 0 else ('figures', '"expect_figures": %d' % ef)
    note = str(shot.get('note') or '')
    hits = list(EMPTY_RE.finditer(note))
    figs = shot.get('figures')
    if not hits:
        return ('figures', 'יש "figures" בשוט') if figs else ('none', 'אין הצהרה על דמויות')
    plain = [m for m in hits if not PLACE_RE.match(m.group(1))]
    if plain and not figs: return 'empty', 'ההערה: "%s"' % plain[0].group(0).strip()
    if plain and figs: return 'conflict', 'ההערה: "%s" – ובשוט %d figures' % (plain[0].group(0).strip(), len(figs))
    return 'partial', 'ההערה: "%s" (סייג מקום)' % hits[0].group(0).strip()


def _lab(bgr):
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    return lab[..., 0], np.hypot(lab[..., 1] - 128.0, lab[..., 2] - 128.0)


def _iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    if x1 <= x0 or y1 <= y0: return 0.0
    i = (x1 - x0) * (y1 - y0)
    return i / float((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i)


def find_figures(bgr):
    """bgr 540×960 ← רשימת מועמדים {box:[x0,y0,x1,y1] בפיקסלים, taper, side, fill}. דמות בלבן, זקופה, בודדת."""
    L, C = _lab(bgr)
    Ls = cv2.GaussianBlur(L, (0, 0), 1.0)
    white = (C < WHITE_CHROMA) & (Ls > WHITE_L)
    out = []
    for sc in SCALES:
        k = max(9, int(round(sc * W)) | 1)
        th = Ls - cv2.morphologyEx(Ls, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (k, 1)))
        m = (white & (th > TOPHAT_MIN)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 3), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
        for i in range(1, n):
            x, y, w, h, area = [int(v) for v in st[i]]
            if not (FIG_H[0] * H <= h <= FIG_H[1] * H) or w < 5 or w >= k: continue
            if not (FIG_ASPECT[0] <= h / float(w) <= FIG_ASPECT[1]): continue
            if area < FIG_FILL * w * h: continue
            if x <= 1 or y <= 1 or x + w >= W - 1 or y + h >= H - 1: continue          # חתוך בשפה – לא נשפט
            comp = lab[y:y + h, x:x + w] == i
            rows = comp.sum(1).astype(np.float32)
            q = max(1, h // 4)
            taper = float(rows[:q].mean() / max(1.0, rows[q:].max()))
            if taper > FIG_TAPER: continue
            widest = float(np.argmax(rows)) / h
            if widest < FIG_WIDEST: continue
            pad = max(4, w // 2)
            xl0, xr1 = max(0, x - pad), min(W, x + w + pad)
            sides = np.concatenate([Ls[y:y + h, xl0:x].ravel(), Ls[y:y + h, x + w:xr1].ravel()])
            if sides.size == 0: continue
            side = float(Ls[y:y + h, x:x + w][comp].mean() - sides.mean())
            if side < FIG_SIDE: continue
            box = [x, y, x + w, y + h]
            if any(_iou(box, o['box']) > 0.4 for o in out): continue
            out.append(dict(box=box, taper=round(taper, 2), widest=round(widest, 2), side=round(side, 1), fill=round(area / float(w * h), 2)))
    return out


def _overlap_frac(box, subj):
    """כמה מן התיבה (פיקסלים) בתוך תיבת הנושא (שברים)."""
    if not subj: return 0.0
    sx0, sy0, sx1, sy1 = subj[0] * W, subj[1] * H, subj[2] * W, subj[3] * H
    x0, y0, x1, y1 = max(box[0], sx0), max(box[1], sy0), min(box[2], sx1), min(box[3], sy1)
    if x1 <= x0 or y1 <= y0: return 0.0
    return (x1 - x0) * (y1 - y0) / float(max(1, (box[2] - box[0]) * (box[3] - box[1])))


def find_margin_objects(bgr, subject=None):
    """bgr 540×960 ← רשימת {box, edges, ring, side}: צבר קווי מתאר קטן, בודד, בשוליים ומחוץ לתיבת הנושא."""
    g = cv2.GaussianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), (0, 0), 1.2)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    e = cv2.Canny(g, 30, 80) > 0
    vert = e & (np.abs(gx) >= np.abs(gy)); horz = e & ~vert
    m = cv2.morphologyEx(e.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    mx, my = MARGIN * W, MARGIN * H
    out = []
    for i in range(1, n):
        x, y, w, h, _a = [int(v) for v in st[i]]
        if max(w / float(W), h / float(H)) > OBJ_MAX or max(w, h) < OBJ_MIN * H * 1.6 or min(w, h) < 8: continue
        cx, cy = x + w / 2.0, y + h / 2.0
        sides = [s for s, t in (('שמאל', x <= 2), ('ימין', x + w >= W - 2), ('למעלה', y <= 2), ('למטה', y + h >= H - 2)) if t]
        in_band = cx < mx or cx > W - mx or cy < my or cy > H - my
        if not sides and not in_band: continue
        box = [x, y, x + w, y + h]
        if _overlap_frac(box, subject) > OBJ_SUBJ_OVERLAP: continue
        ne = int(e[y:y + h, x:x + w].sum())
        if ne < OBJ_EDGE_MIN: continue
        nv, nh = int(vert[y:y + h, x:x + w].sum()), int(horz[y:y + h, x:x + w].sum())
        if min(nv, nh) < OBJ_ORIENT * ne: continue
        px, py = max(10, int(w * 0.6)), max(10, int(h * 0.6))
        X0, Y0, X1, Y1 = max(0, x - px), max(0, y - py), min(W, x + w + px), min(H, y + h + py)
        ring_area = (X1 - X0) * (Y1 - Y0) - w * h
        if ring_area <= 0: continue
        ring_e = int(e[Y0:Y1, X0:X1].sum()) - ne
        ratio = (ring_e / float(ring_area)) / (ne / float(w * h))
        if ratio > OBJ_RING: continue
        if not sides:
            sides = [s for s, t in (('שמאל', cx < mx), ('ימין', cx > W - mx), ('למעלה', cy < my), ('למטה', cy > H - my)) if t]
        out.append(dict(box=box, edges=ne, ring=round(ratio, 2), side='/'.join(sides), touches=bool(x <= 2 or y <= 2 or x + w >= W - 2 or y + h >= H - 2)))
    return out


KNOWN = os.path.join(ROOT, 'data', 'shot_claim_known.json')
MATCH_IOU = 0.25             # התאמת תיבות בין ריצות / מול רשימת הידועים / מועמד מול דמות
FIG_COVER = 0.30             # שיעור תיבת העצם שבתוך תיבת דמות מן המודל ← "דמות"
BACKDROP = 0.25              # עצם מודל שתופס יותר מכך מכל הפריים הוא רקע – שמו בהערת השוט אינו "מצהיר" על העצם שבתיבה
NAME_SHARE = 0.15            # שיעור מזערי של משבצות ה-objmap כדי שעצם מודל ייחשב "מה שבתיבה"


def box_match(a, b):
    """שתי תיבות (באותן יחידות) – אותו עצם: IoU ≥ MATCH_IOU, או שמרכז האחת בתוך האחרת."""
    if _iou(a, b) >= MATCH_IOU: return True
    for p, q in ((a, b), (b, a)):
        cx, cy = (p[0] + p[2]) / 2.0, (p[1] + p[3]) / 2.0
        if q[0] <= cx <= q[2] and q[1] <= cy <= q[3]: return True
    return False


def _cover(a, b):
    """כמה מן התיבה a בתוך b."""
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    if x1 <= x0 or y1 <= y0: return 0.0
    return (x1 - x0) * (y1 - y0) / max(1e-9, (a[2] - a[0]) * (a[3] - a[1]))


def model_names(model, fb):
    """שמות עצמי המודל שבתיבה (מן ה-objmap של shot_figures) ← [[שם, שיעור], ...]; [] בלי מודל."""
    if not model or not model.get('objmap'): return []
    import shot_figures as SF
    return SF.names_in_box(model['objmap'], fb)


def frame_share(model, name):
    """איזה חלק מכל הפריים תופס עצם המודל (לפי ה-objmap)."""
    om = (model or {}).get('objmap')
    if not om or name not in om['names']: return 0.0
    k = om['names'].index(name); n = 0
    for j, row in enumerate(om['idx']):
        if isinstance(row, str): row = om['idx'][j] = [int(t) for t in row.split()]
        n += row.count(k)
    return n / float(int(om['w']) * int(om['h']))


def classify_object(fb, model=None, note='', expect=(), known=(), baseline=None):
    """עצם חתוך בשפה (תיבה בשברים) ← (מחלקה, הסבר). מחלקות: defect / figure / declared / known / recurring / new."""
    for k in known or ():
        if str(k.get('verdict', 'ok')) == 'defect' and box_match(fb, k['box']):
            return 'defect', 'תקלה ידועה שלא תוקנה: %s' % (k.get('what') or '')
    for f in (model or {}).get('figures', []):
        if f.get('seen') and f.get('box') and _cover(fb, f['box']) >= FIG_COVER:
            return 'figure', 'דמות מן המודל: %s' % f.get('name', '')
    for nm, share in model_names(model, fb):
        if share < NAME_SHARE or nm.startswith('(') or frame_share(model, nm) > BACKDROP: continue     # עצם-רקע (כותל שלם) אינו מסביר
        if (note and nm in note) or (expect and nm.startswith(tuple(expect))):
            return 'declared', 'מוצהר בשוט: %s (%d%% מן התיבה)' % (nm, round(100 * share))
    for k in known or ():
        if str(k.get('verdict', 'ok')) != 'defect' and box_match(fb, k['box']):
            return 'known', 'ידוע, נבדק בעין: %s' % (k.get('what') or '')
    for b in baseline or ():
        if box_match(fb, b): return 'recurring', 'חוזר מן הריצה הקודמת באותו מקום'
    return 'new', ''


def c1_coverage(figs_frac, model):
    """מועמדי C1 (תיבות בשברים) מול דמויות המודל ← dict: model_seen, in_range, matched, cand, cand_false, missed (שמות)."""
    seen = [f for f in model.get('figures', []) if f.get('seen') and f.get('box')]
    rng = [f for f in seen if not f.get('cut') and FIG_H[0] <= f.get('h_frac', 0) <= FIG_H[1]]
    hit = [f for f in rng if any(box_match(c, f['box']) for c in figs_frac)]
    false = [c for c in figs_frac if not any(box_match(c, f['box']) for f in seen)]
    return dict(model_seen=len(seen), in_range=len(rng), matched=len(hit), cand=len(figs_frac), cand_false=len(false),
                missed=[f.get('name', '') for f in rng if f not in hit][:40])


def cam_sig(shot):
    """חתימת המצלמה של השוט (להשוואה בין ריצות ומול קובץ הדמויות); None לשוט בלי loc/target."""
    if not isinstance(shot, dict) or 'loc' not in shot or 'target' not in shot: return None
    try: return [round(float(x), 3) for x in list(shot['loc']) + list(shot['target'])] + [round(float(shot.get('lens', shot.get('focal', 35))), 3)]
    except (TypeError, ValueError): return None


def model_for(figdir, shot):
    """← (קובץ הדמויות של השוט או None, הערה או None). קובץ שמצלמתו אינה מצלמת השוט – אינו בשימוש."""
    if not figdir or not isinstance(shot, dict): return None, None
    p = os.path.join(figdir, str(shot.get('name')) + '_figures.json')
    if not os.path.isfile(p): return None, 'אין קובץ דמויות לשוט'
    try: m = json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError): return None, 'קובץ הדמויות אינו נקרא'
    if m.get('skipped'): return None, 'shot_figures דילג על השוט (%s)' % m['skipped']
    sig = cam_sig(shot); loc = (m.get('cam') or {}).get('loc')
    if sig and loc and (max(abs(a - b) for a, b in zip(sig[:3], loc)) > 0.01 or
                        (m.get('target') and max(abs(a - float(b)) for a, b in zip(sig[3:6], m['target'])) > 0.01) or
                        (isinstance(m.get('lens'), (int, float)) and abs(sig[6] - float(m['lens'])) > 0.01)):
        return None, 'קובץ הדמויות הוטל ממצלמה אחרת – אינו בשימוש (להריץ שוב את shot_figures)'
    return m, None


def load_known(path):
    """← {שם שוט: [רשומות]}. ValueError על קובץ לא תקין."""
    if not path or path == 'none': return {}
    d = json.load(open(path, encoding='utf-8'))
    out = {}
    for k in (d.get('known', []) if isinstance(d, dict) else d):
        b = k.get('box') if isinstance(k, dict) else None
        if not (isinstance(k, dict) and k.get('shot') and isinstance(b, list) and len(b) == 4 and 0 <= b[0] < b[2] <= 1 and 0 <= b[1] < b[3] <= 1):
            raise ValueError('רשומה לא תקינה ברשימת הידועים: %s' % (k,))
        if str(k.get('verdict', 'ok')) not in ('ok', 'defect'): raise ValueError('verdict חייב להיות ok או defect: %s' % (k,))
        out.setdefault(str(k['shot']), []).append(k)
    return out


def frac_box(b):
    return [round(b[0] / float(W), 3), round(b[1] / float(H), 3), round(b[2] / float(W), 3), round(b[3] / float(H), 3)]


def check_image(bgr, claim='none', why='', subject=None, model=None, note='', expect=(), known=(), baseline=None):
    """bgr בכל גודל ← dict: status ('WARN' / 'INFO' / 'PASS'), checks, figures, objects (תיבות בשברים 0–1).
    model – קובץ הדמויות של השוט (shot_figures); known – רשומות הידועים של השוט; baseline – תיבות העצמים החתוכים של הריצה הקודמת
    (שברים; None = אין השוואה). בלי שלושתם – ההתנהגות של תחנה 12."""
    if bgr.shape[1] != W or bgr.shape[0] != H: bgr = cv2.resize(bgr, (W, H), interpolation=cv2.INTER_AREA)
    figs = find_figures(bgr); objs = find_margin_objects(bgr, subject)
    checks = []
    cover = None
    n_model = None
    if model is not None:
        cover = c1_coverage([frac_box(f['box']) for f in figs], model); n_model = cover['model_seen']
    if claim == 'conflict':
        checks.append(dict(id='C0', status='WARN', detail='הצהרה סותרת – %s' % why))
    if claim == 'empty' and n_model is not None:
        if n_model: checks.append(dict(id='C1m', status='WARN', detail='במודל נראות %d דמויות בשוט שהוצהר ריק (%s): %s' % (
            n_model, why, ', '.join(f.get('name', '') for f in model['figures'] if f.get('seen'))[:300])))
        else: checks.append(dict(id='C1m', status='PASS', detail='לפי המודל אין דמות נראית בפריים (גאומטריה; shot_figures)'))
    if claim == 'empty' and n_model == 0 and figs:
        checks.append(dict(id='C1', status='INFO', detail='%d מועמדים לפי צבע, אך במודל אין דמות נראית בפריים – כנראה כתם אור (%s)' % (len(figs), why)))
    elif claim == 'empty':
        if figs: checks.append(dict(id='C1', status='WARN', detail='דמות בשוט שהוצהר ריק: %d מועמדים (%s) – להביט בעין' % (len(figs), why)))
        else: checks.append(dict(id='C1', status='PASS', detail='הוצהר ריק (%s) ולא נמצא מועמד לדמות בלבן (אינו ראיה שאין דמות)' % why))
    else:
        checks.append(dict(id='C1', status='INFO', detail='השוט לא הוצהר ריק (%s) – %d מועמדים לדמות בלבן' % (why or claim, len(figs))))
    where = 'מחוץ לתיבת הנושא' if subject else 'לא הוצהר נושא – כל רצועת השוליים'
    cut = [o for o in objs if o['touches']]; inner = [o for o in objs if not o['touches']]
    for o in objs:
        fb = frac_box(o['box'])
        nm = model_names(model, fb)
        if nm: o['model'] = nm
        if o['touches']: o['cls'], o['cls_why'] = classify_object(fb, model, note, expect, known, baseline)
    def _desc(o):
        t = '%s %s' % (o['side'], frac_box(o['box']))
        if o.get('cls_why'): t += ' – ' + o['cls_why']
        elif o.get('model'): t += ' – לפי המודל: ' + ', '.join('%s %d%%' % (k, round(100 * v)) for k, v in o['model'][:3])
        return t
    bad = [o for o in cut if o['cls'] in ('new', 'defect')]; quiet = [o for o in cut if o['cls'] not in ('new', 'defect')]
    if bad:
        checks.append(dict(id='C2', status='WARN', detail='עצם בודד חתוך בשפת הפריים (%s): %s – להביט בעין' % (
            where, '; '.join(_desc(o) for o in bad))))
    else:
        checks.append(dict(id='C2', status='PASS', detail='לא נמצא עצם בודד חתוך בשפת הפריים (%s)%s' % (
            where, ' שאינו מוסבר' if quiet else '')))
    if quiet:
        checks.append(dict(id='C2k', status='INFO', detail='עצם חתוך בשפה שהוסבר (לא אזהרה): %s' % '; '.join(_desc(o) for o in quiet)))
    if inner:
        checks.append(dict(id='C2b', status='INFO', detail='עצם בודד ברצועת השוליים, שלם (%s): %s' % (
            where, '; '.join('%s %s' % (o['side'], frac_box(o['box'])) for o in inner))))
    sts = [c['status'] for c in checks]
    status = 'WARN' if 'WARN' in sts else 'PASS'
    for f in figs: f['box'] = frac_box(f['box'])
    for o in objs: o['box'] = frac_box(o['box'])
    r = dict(status=status, claim=claim, claim_why=why, subject=subject, checks=checks, figures=figs, objects=objs)
    if cover is not None: r['c1_cover'] = cover
    return r


def imread(path):
    try: buf = np.fromfile(path, dtype=np.uint8)
    except OSError: return None
    return cv2.imdecode(buf, cv2.IMREAD_COLOR) if buf.size else None


def collect(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            for ext in ('*.jpg', '*.jpeg', '*.png'): files += sorted(glob.glob(os.path.join(p, ext)))
        else: files.append(p)
    return files


def match_shot(stem, shots):
    """שם קובץ (בלי סיומת) ← השוט ששמו שווה לו, או הארוך ביותר שהשם מתחיל בו ואחריו קו תחתון."""
    if stem in shots: return stem
    best = None
    for n in shots:
        if stem.startswith(n + '_') and (best is None or len(n) > len(best)): best = n
    return best


def load_declarations(shot_files, extra_path):
    """← ({שם שוט: שוט}, {שם שוט: תיבת נושא}). SubjectError על קובץ לא תקין."""
    shots = {}
    for f in shot_files:
        for s in SS.load_shots(f):
            if isinstance(s, dict) and s.get('name'): shots[str(s['name'])] = s
    extra = {} if extra_path == 'none' else SS.load_extra(extra_path)
    subj, _meta = SS.build(shot_files, extra, ext='') if shot_files else ({}, {})
    return shots, subj


def baseline_boxes(base, name, stem, sn, shot, subject):
    """תיבות (שברים) של העצמים החתוכים באותו שוט בריצה הקודמת ← (רשימה או None, הערה או None).
    base: ('report', דוח) או ('dir', תיקיית פריימים)."""
    if not base: return None, None
    kind, val = base
    if kind == 'dir':
        p = next((q for q in (os.path.join(val, name), os.path.join(val, stem + '.jpg'), os.path.join(val, stem + '.png')) if os.path.isfile(q)), None)
        if p is None: return None, 'אין פריים קודם לשוט – אין השוואה'
        im = imread(p)
        if im is None: return None, 'הפריים הקודם לא נקרא – אין השוואה'
        if im.shape[1] != W or im.shape[0] != H: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
        return [frac_box(o['box']) for o in find_margin_objects(im, subject) if o['touches']], None
    row = next((r for r in val.get('frames', []) if r.get('file') == name), None) or \
        next((r for r in val.get('frames', []) if sn and r.get('shot') == sn), None)
    if row is None: return None, 'השוט אינו בדוח הקודם – אין השוואה'
    a, b = row.get('cam'), cam_sig(shot)
    if a and b and max(abs(x - y) for x, y in zip(a, b)) > 0.01: return None, 'המצלמה השתנתה מאז הריצה הקודמת – אין השוואה'
    return [o['box'] for o in row.get('objects', []) if o.get('touches')], None


def make_sheet(items, path, cols=2, cw=640):
    ch = cw * H // W; cells = []
    for name, bgr, r in items:
        im = cv2.resize(bgr, (cw, ch), interpolation=cv2.INTER_AREA)
        def rect(b, col, t=2):
            cv2.rectangle(im, (int(b[0] * cw), int(b[1] * ch)), (int(b[2] * cw) - 1, int(b[3] * ch) - 1), col, t)
        if r.get('subject'): rect(r['subject'], (0, 200, 0), 1)
        for f in r['figures']: rect(f['box'], (0, 0, 255) if r['claim'] == 'empty' else (255, 160, 0))
        for o in r['objects']: rect(o['box'], (0, 230, 255))
        cv2.putText(im, name[:60], (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3)
        cv2.putText(im, name[:60], (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cells.append(im)
    if not cells: return False
    while len(cells) % cols: cells.append(np.zeros_like(cells[0]))
    sheet = np.vstack([np.hstack(cells[i:i + cols]) for i in range(0, len(cells), cols)])
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    ok, buf = cv2.imencode('.jpg', sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
    if ok: buf.tofile(path)
    return bool(ok)


def usage_text():
    out = []
    for ln in open(os.path.abspath(__file__), encoding='utf-8').read().splitlines()[1:]:
        if not ln.startswith('#'): break
        out.append(ln[2:] if ln.startswith('# ') else ln[1:])
    return '\n'.join(out)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if '--help' in argv or '-h' in argv:
        print(usage_text()); return 0
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument('paths', nargs='*')
    ap.add_argument('--shots'); ap.add_argument('--extra'); ap.add_argument('--json'); ap.add_argument('--sheet')
    ap.add_argument('--figures'); ap.add_argument('--known'); ap.add_argument('--baseline')
    ap.add_argument('--assume-empty', action='store_true'); ap.add_argument('--strict', action='store_true')
    try: a = ap.parse_args(argv)
    except SystemExit: return 2
    files = collect(a.paths)
    if not files: print('FAIL  לא ניתנו פריימים (ראה --help)'); return 2
    shot_files = [s for s in (a.shots or '').split(',') if s]
    extra = a.extra if a.extra is not None else (SS.EXTRA if os.path.isfile(SS.EXTRA) else 'none')
    try: shots, subj = load_declarations(shot_files, extra)
    except SS.SubjectError as e: print('FAIL  --shots: %s' % e); return 2
    if not shot_files and not a.assume_empty:
        print('הערה: לא ניתן --shots – אין הצהרות; C1 מדווח INFO בלבד (או הוסף --assume-empty)')
    kpath = a.known if a.known is not None else (KNOWN if os.path.isfile(KNOWN) else 'none')
    try: known = load_known(kpath)
    except (OSError, ValueError, AttributeError) as e: print('FAIL  --known: %s' % e); return 2
    base = None
    if a.baseline:
        if os.path.isdir(a.baseline): base = ('dir', a.baseline)
        else:
            try: base = ('report', json.load(open(a.baseline, encoding='utf-8')))
            except (OSError, ValueError) as e: print('FAIL  --baseline: %s' % e); return 2
    if a.figures and not os.path.isdir(a.figures): print('FAIL  --figures: אין תיקייה %s' % a.figures); return 2
    rows, sheet_items = [], []
    for f in files:
        name = os.path.basename(f); stem = os.path.splitext(name)[0]
        sn = match_shot(stem, shots)
        claim, why = claim_of(shots.get(sn)) if sn else ('none', 'אין שוט תואם בקובצי השוטים')
        if a.assume_empty and claim in ('none', 'partial'): claim, why = 'empty', '--assume-empty'
        bgr = imread(f)
        if bgr is None:
            r = dict(status='WARN', claim=claim, claim_why=why, subject=None, figures=[], objects=[],
                     checks=[dict(id='IO', status='WARN', detail='התמונה לא נקראה')])
        else:
            shot = shots.get(sn) if sn else None
            model, mnote = model_for(a.figures, shot)
            bl, bnote = baseline_boxes(base, name, stem, sn, shot, subj.get(sn) if sn else None)
            r = check_image(bgr, claim, why, subj.get(sn) if sn else None, model=model, note=str((shot or {}).get('note') or ''),
                            expect=tuple((shot or {}).get('expect_objects') or ()), known=known.get(sn, ()), baseline=bl)
            for nt in (mnote and ('FIG', mnote)), (bnote and ('BASE', bnote)):
                if nt and (a.figures if nt[0] == 'FIG' else True): r['checks'].append(dict(id=nt[0], status='INFO', detail=nt[1]))
            r['cam'] = cam_sig(shot)
            if r['status'] == 'WARN' and a.sheet: sheet_items.append((name, bgr, r))
        r['file'] = name; r['shot'] = sn
        rows.append(r)
        print('%-4s %s  [%s]' % (r['status'], name, {'empty': 'הוצהר ריק', 'partial': 'ריק חלקי', 'figures': 'דמויות מוצהרות',
                                                     'conflict': 'הצהרה סותרת', 'none': 'בלי הצהרה'}[claim]))
        for c in r['checks']:
            if c['status'] == 'WARN' or c['id'] in ('C2b', 'C2k', 'FIG', 'BASE') or (c['id'] == 'C1' and 'כתם אור' in c['detail']): print('       %-3s %s  %s' % (c['id'], c['status'], c['detail']))
    def cnt(cid, cl=None):
        return sum(1 for r in rows if (cl is None or r['claim'] == cl) and any(c['id'] == cid and c['status'] == 'WARN' for c in r['checks']))
    n_empty = sum(1 for r in rows if r['claim'] == 'empty')
    summary = dict(frames=len(rows), declared_empty=n_empty, c0_warn=cnt('C0'), c1_warn=cnt('C1'), c2_warn=cnt('C2'),
                   warn_frames=sum(1 for r in rows if r['status'] == 'WARN'),
                   no_subject=sum(1 for r in rows if not r.get('subject')))
    cls = {}
    for r in rows:
        for o in r.get('objects', []):
            if o.get('cls'): cls[o['cls']] = cls.get(o['cls'], 0) + 1
    summary['c2_objects'] = cls
    summary['c2_explained_frames'] = sum(1 for r in rows if any(c['id'] == 'C2k' for c in r['checks']) and not any(c['id'] == 'C2' and c['status'] == 'WARN' for c in r['checks']))
    summary['c1m_warn'] = cnt('C1m')
    summary['c1_downgraded'] = sum(1 for r in rows if any(c['id'] == 'C1' and c['status'] == 'INFO' and 'כתם אור' in c['detail'] for c in r['checks']))
    cv = [r['c1_cover'] for r in rows if r.get('c1_cover')]
    if cv:
        summary['c1_cover'] = dict(frames=len(cv), **{k: sum(c[k] for c in cv) for k in ('model_seen', 'in_range', 'matched', 'cand', 'cand_false')})
    print('shot_claim_check: %d פריימים; הוצהרו ריקים %d, מהם עם מועמד לדמות (C1) %d; עצם בשוליים (C2) %d; הצהרה סותרת (C0) %d; '
          'בלי תיבת נושא %d  (אזהרות למבט בעין – לא שער; בדיקה נוספת, אינה מחליפה את shot_audit ואת visual_qa)'
          % (summary['frames'], n_empty, summary['c1_warn'], summary['c2_warn'], summary['c0_warn'], summary['no_subject']))
    if cls:
        he = dict(new='חדש (WARN)', defect='תקלה ידועה (WARN)', figure='דמות', declared='מוצהר', known='ידוע', recurring='חוזר')
        print('   C2 – עצמים חתוכים לפי הכרעה: %s; פריימים שירדו מ-WARN: %d' % (
            ', '.join('%s %d' % (he[k], v) for k, v in sorted(cls.items())), summary['c2_explained_frames']))
    if cv:
        c = summary['c1_cover']
        print('   C1 מול המודל (%d פריימים): דמויות נראות %d; בטווח הכלי (שלמות, 4%%–60%%) %d, מהן נמצאו %d (%s); מועמדים %d, מהם אינם דמות %d; '
              'C1m (דמות במודל בשוט ריק) %d; מועמדי צבע שירדו ל-INFO %d' % (
                  c['frames'], c['model_seen'], c['in_range'], c['matched'], ('%.0f%%' % (100.0 * c['matched'] / c['in_range'])) if c['in_range'] else '–',
                  c['cand'], c['cand_false'], summary['c1m_warn'], summary['c1_downgraded']))
    if a.sheet:
        if make_sheet(sheet_items, a.sheet): print('גיליון: %s (%d פריימים)' % (a.sheet, len(sheet_items)))
        else: print('גיליון: אין אזהרות – לא נכתב')
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        rep = dict(tool='shot_claim_check', task='T-1515; T-1520; T-1521', note='אזהרות למבט בעין; אין טענה הלכתית', summary=summary, frames=rows,
                   thresholds=dict(white_chroma=WHITE_CHROMA, white_l=WHITE_L, tophat=TOPHAT_MIN, scales=SCALES, fig_h=FIG_H,
                                   fig_aspect=FIG_ASPECT, fig_fill=FIG_FILL, fig_taper=FIG_TAPER, fig_widest=FIG_WIDEST, fig_side=FIG_SIDE, margin=MARGIN,
                                   obj=[OBJ_MIN, OBJ_MAX], obj_edges=OBJ_EDGE_MIN, obj_orient=OBJ_ORIENT, obj_ring=OBJ_RING))
        open(a.json, 'w', encoding='utf-8').write(json.dumps(rep, ensure_ascii=False, indent=1) + '\n')
    return 1 if (a.strict and summary['warn_frames']) else 0


if __name__ == '__main__':
    sys.exit(main())
