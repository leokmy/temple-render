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
# שימוש: python3 -I tools/shot_claim_check.py <תיקיית פריימים או קובצי jpg/png> --shots shots/vNN.json[,עוד.json]
#            [--extra data/subject_boxes.json | --extra none] [--assume-empty] [--json report.json] [--sheet sheet.jpg] [--strict]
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


def frac_box(b):
    return [round(b[0] / float(W), 3), round(b[1] / float(H), 3), round(b[2] / float(W), 3), round(b[3] / float(H), 3)]


def check_image(bgr, claim='none', why='', subject=None):
    """bgr בכל גודל ← dict: status ('WARN' / 'INFO' / 'PASS'), checks, figures, objects (תיבות בשברים 0–1)."""
    if bgr.shape[1] != W or bgr.shape[0] != H: bgr = cv2.resize(bgr, (W, H), interpolation=cv2.INTER_AREA)
    figs = find_figures(bgr); objs = find_margin_objects(bgr, subject)
    checks = []
    if claim == 'conflict':
        checks.append(dict(id='C0', status='WARN', detail='הצהרה סותרת – %s' % why))
    if claim == 'empty':
        if figs: checks.append(dict(id='C1', status='WARN', detail='דמות בשוט שהוצהר ריק: %d מועמדים (%s) – להביט בעין' % (len(figs), why)))
        else: checks.append(dict(id='C1', status='PASS', detail='הוצהר ריק (%s) ולא נמצא מועמד לדמות בלבן (אינו ראיה שאין דמות)' % why))
    else:
        checks.append(dict(id='C1', status='INFO', detail='השוט לא הוצהר ריק (%s) – %d מועמדים לדמות בלבן' % (why or claim, len(figs))))
    where = 'מחוץ לתיבת הנושא' if subject else 'לא הוצהר נושא – כל רצועת השוליים'
    cut = [o for o in objs if o['touches']]; inner = [o for o in objs if not o['touches']]
    if cut:
        checks.append(dict(id='C2', status='WARN', detail='עצם בודד חתוך בשפת הפריים (%s): %s – להביט בעין' % (
            where, '; '.join('%s %s' % (o['side'], frac_box(o['box'])) for o in cut))))
    else:
        checks.append(dict(id='C2', status='PASS', detail='לא נמצא עצם בודד חתוך בשפת הפריים (%s)' % where))
    if inner:
        checks.append(dict(id='C2b', status='INFO', detail='עצם בודד ברצועת השוליים, שלם (%s): %s' % (
            where, '; '.join('%s %s' % (o['side'], frac_box(o['box'])) for o in inner))))
    sts = [c['status'] for c in checks]
    status = 'WARN' if 'WARN' in sts else 'PASS'
    for f in figs: f['box'] = frac_box(f['box'])
    for o in objs: o['box'] = frac_box(o['box'])
    return dict(status=status, claim=claim, claim_why=why, subject=subject, checks=checks, figures=figs, objects=objs)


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
            r = check_image(bgr, claim, why, subj.get(sn) if sn else None)
            if r['status'] == 'WARN' and a.sheet: sheet_items.append((name, bgr, r))
        r['file'] = name; r['shot'] = sn
        rows.append(r)
        print('%-4s %s  [%s]' % (r['status'], name, {'empty': 'הוצהר ריק', 'partial': 'ריק חלקי', 'figures': 'דמויות מוצהרות',
                                                     'conflict': 'הצהרה סותרת', 'none': 'בלי הצהרה'}[claim]))
        for c in r['checks']:
            if c['status'] == 'WARN' or c['id'] == 'C2b': print('       %-3s %s  %s' % (c['id'], c['status'], c['detail']))
    def cnt(cid, cl=None):
        return sum(1 for r in rows if (cl is None or r['claim'] == cl) and any(c['id'] == cid and c['status'] == 'WARN' for c in r['checks']))
    n_empty = sum(1 for r in rows if r['claim'] == 'empty')
    summary = dict(frames=len(rows), declared_empty=n_empty, c0_warn=cnt('C0'), c1_warn=cnt('C1'), c2_warn=cnt('C2'),
                   warn_frames=sum(1 for r in rows if r['status'] == 'WARN'),
                   no_subject=sum(1 for r in rows if not r.get('subject')))
    print('shot_claim_check: %d פריימים; הוצהרו ריקים %d, מהם עם מועמד לדמות (C1) %d; עצם בשוליים (C2) %d; הצהרה סותרת (C0) %d; '
          'בלי תיבת נושא %d  (אזהרות למבט בעין – לא שער; בדיקה נוספת, אינה מחליפה את shot_audit ואת visual_qa)'
          % (summary['frames'], n_empty, summary['c1_warn'], summary['c2_warn'], summary['c0_warn'], summary['no_subject']))
    if a.sheet:
        if make_sheet(sheet_items, a.sheet): print('גיליון: %s (%d פריימים)' % (a.sheet, len(sheet_items)))
        else: print('גיליון: אין אזהרות – לא נכתב')
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        rep = dict(tool='shot_claim_check', task='T-1515', note='אזהרות למבט בעין; אין טענה הלכתית', summary=summary, frames=rows,
                   thresholds=dict(white_chroma=WHITE_CHROMA, white_l=WHITE_L, tophat=TOPHAT_MIN, scales=SCALES, fig_h=FIG_H,
                                   fig_aspect=FIG_ASPECT, fig_fill=FIG_FILL, fig_taper=FIG_TAPER, fig_widest=FIG_WIDEST, fig_side=FIG_SIDE, margin=MARGIN,
                                   obj=[OBJ_MIN, OBJ_MAX], obj_edges=OBJ_EDGE_MIN, obj_orient=OBJ_ORIENT, obj_ring=OBJ_RING))
        open(a.json, 'w', encoding='utf-8').write(json.dumps(rep, ensure_ascii=False, indent=1) + '\n')
    return 1 if (a.strict and summary['warn_frames']) else 0


if __name__ == '__main__':
    sys.exit(main())
