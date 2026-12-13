#!/usr/bin/env python3
# subject_exposure_check.py – T-1444: "הנושא שרוף או חיוור" (הממציא, סבב תחנה 11, 13.12.2026). בלי bpy – רק numpy ו-PIL (או cv2).
#
# למה: בסבב תחנה 10 הפריים K65c_arba_delatot_niftachot (ריצת החווה 49097021405) עבר visual_qa כשדלת ההיכל המוזהבת שרופה
# ונקראת שמנת. visual_qa סופר "שרוף" רק פיקסל ששלושת ערוציו ≥ 250, ועל כל הפריים; זהב שרוף מאבד קודם את הערוץ האדום בלבד
# (R=255, G≈235, B≈215), ולכן אינו נספר. shot_occlusion_report בודק אם הנושא מכוסה או חסר פרטים, לא אם הוא שרוף.
# הכלי הזה הוא בדיקה נוספת – לא תחליף ל-visual_qa ול-shot_occlusion_report ואינו משנה אותם.
#
# מה נבדק בתיבת הנושא של כל פריים (על עותק מוקטן 640×360):
#   E1 ערוץ שרוף – שיעור הפיקסלים שבתיבה שאחד מערוציהם ≥ 250, בלי שמיים (כחול גבוה מאדום ביותר מ-12).
#      FAIL ≥ 15% מן התיבה;  WARN ≥ 5%.  (שיש לבן בשמש מגיע בפריימי v83 ל-230 בקירוב – אינו נספר.)
#      כיול: ב-44 פריימי החווה v80–v83 שבתחנה (39 מהם עם תיבת נושא), שלושת הפריימים שמעל 15% (38.4%, 18.1%, 17.1%) נבדקו
#      בעין (שניים מהם) ובהם זהב שרוף שנקרא שמנת; הבא אחריהם 8.4%.
#   E2 לבן שרוף – שיעור הפיקסלים שבתיבה ששלושת ערוציהם ≥ 250 (ההגדרה של visual_qa, אבל בתוך התיבה). FAIL ≥ 10%;  WARN ≥ 3%.
#   E3 שרוף וחיוור – מתוך הפיקסלים של E1, כמה איבדו גם את צבעם (רוויה < 0.25). מדווח כפרט; WARN אם ≥ 5% מן התיבה
#      (אם E1 כבר FAIL – השורה מסבירה אותו ואינה מוסיפה חומרה).
#   E4 צבע מצופה – רק כשהוצהר צבע לנושא ("gold"): שיעור הפיקסלים שבתיבה שנקראים זהב (גוון 18°–55°, רוויה ≥ 0.28, בהירות ≥ 64)
#      מול שיעור "זהב שנקרא שמנת" (גוון 10°–65°, רוויה 0.09–0.28, בהירות ≥ 235 – בהיר מן השיש שבשמש).
#      FAIL אם השמנת ≥ 10% מן התיבה וגם גדולה מן הזהב;  WARN אם השמנת ≥ 5%, או אם הזהב < 5% מן התיבה (הנושא המוזהב כמעט אינו נראה).
#      בלי הצהרת צבע: INFO "לא הוצהר צבע" – לא PASS.
#   E5 שורת visual_qa של הפריים (qa*.json באותה תיקייה או --qa). פריים ש-visual_qa העביר והכלי הזה מכשיל מסומן
#      "עבר visual_qa – הנושא שרוף". אין שורה – INFO.
# בלי תיבת נושא: המדידות נעשות על כל הפריים, החומרה מוגבלת ל-WARN, והשורה מסומנת "לא הוצהר נושא" (לא PASS שקט).
# הגבולות נקבעו על פריימי v83 (ריצות החווה 49097021405 ו-49097537385) ועל תמונות סינתטיות (tools/test_subject_exposure_check.py).
# אין כאן טענה הלכתית: הכלי אומר רק אם מה שהשוט בא להראות נשרף בחשיפה. הצהרת "gold" אומרת רק שבמודל הנושא מצופה זהב –
# היא אינה מקור לציפוי עצמו.
#
# מקור התיבות: --shots (השדה "subject_box" שבקובצי השוטים וקובץ ההשלמה data/subject_boxes.json, דרך tools/shot_subjects.py),
#   --subjects (קובץ JSON {"שם קובץ": [x0,y0,x1,y1]}; גובר על --shots), או --subject x0,y0,x1,y1 לכל הפריימים.
# מקור הצבע המצופה: "expect": "gold" בתוך השדה subject_box שבקובץ השוטים; או המפתח "expect": {"<שם השוט>": "gold"} שבקובץ
#   ההשלמה (data/subject_boxes.json); או --expect gold לכל הפריימים. ערך אחר מ-"gold" – קוד 2 (לא התעלמות).
#
# שימוש: python3 -I tools/subject_exposure_check.py <תיקייה או קובצי jpg/png> [--shots shots.json[,shots2.json]] [--subjects subj.json]
#            [--subject x0,y0,x1,y1] [--expect gold] [--extra data/subject_boxes.json | --extra none] [--qa <תיקייה או json>] [--out report.json]
# קוד יציאה: 1 אם יש FAIL, 2 על שורת פקודה/קובץ הצהרות לא תקינים, אחרת 0. תמונה חסרה או לא קריאה – FAIL (לא דילוג).
import os, sys, json, glob
import numpy as np

W, H = 640, 360
CLIP = 250.0
SKY_MARGIN = 12.0
E1_FAIL, E1_WARN = 0.15, 0.05
E2_FAIL, E2_WARN = 0.10, 0.03
E3_WARN = 0.05
PALE_SAT = 0.25
GOLD_HUE = (18.0, 55.0); GOLD_SAT = 0.28; GOLD_V = 64.0
CREAM_HUE = (10.0, 65.0); CREAM_SAT = (0.09, 0.28); CREAM_V = 235.0
E4_FAIL, E4_WARN, E4_MIN_GOLD = 0.10, 0.05, 0.05
EXPECT_OK = ('gold',)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXTRA = os.path.join(ROOT, 'data', 'subject_boxes.json')


def load_rgb(path):
    """תמונה ← מערך float32 H×W×3 (RGB, 0–255) בגודל 640×360."""
    try:
        from PIL import Image
        im = Image.open(path).convert('RGB').resize((W, H), Image.BOX)
        return np.asarray(im, dtype=np.float32)
    except ImportError:
        import cv2
        a = cv2.imdecode(np.fromfile(path, np.uint8), 1)
        if a is None: raise IOError('לא תמונה: ' + path)
        return cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32)


def parse_box(s):
    v = [float(x) for x in (s.split(',') if isinstance(s, str) else s)]
    if len(v) != 4 or not (0 <= v[0] < v[2] <= 1 and 0 <= v[1] < v[3] <= 1): raise ValueError('תיבת נושא: x0,y0,x1,y1 בין 0 ל-1')
    return v


def hsv(rgb):
    """rgb (…×3, 0–255) ← (גוון במעלות 0–360, רוויה 0–1, בהירות 0–255)."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = rgb.max(-1); mn = rgb.min(-1); d = mx - mn
    s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0.0)
    dd = np.maximum(d, 1e-6)
    h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60.0
    h = np.where(d <= 0, 0.0, h)
    return h, s, mx


def measure(rgb, subject=None):
    """המדידות הגולמיות בתיבת הנושא (או בכל הפריים). מחזיר dict של שברים 0–1."""
    hh, ww = rgb.shape[:2]
    if subject is not None:
        x0, y0, x1, y1 = subject
        ya = int(y0 * hh); yb = max(ya + 1, int(round(y1 * hh))); xa = int(x0 * ww); xb = max(xa + 1, int(round(x1 * ww)))
        rgb = rgb[ya:yb, xa:xb]
    px = rgb.reshape(-1, 3).astype(np.float64); n = float(len(px))
    h, s, v = hsv(px)
    sky = px[:, 2] > px[:, 0] + SKY_MARGIN
    chan = (v >= CLIP) & ~sky
    white = px.min(1) >= CLIP
    pale = chan & (s < PALE_SAT)
    gold = (h >= GOLD_HUE[0]) & (h <= GOLD_HUE[1]) & (s >= GOLD_SAT) & (v >= GOLD_V)
    cream = (h >= CREAM_HUE[0]) & (h <= CREAM_HUE[1]) & (s >= CREAM_SAT[0]) & (s < CREAM_SAT[1]) & (v >= CREAM_V)
    return dict(channel_clipped=float(chan.sum() / n), white_clipped=float(white.sum() / n), clipped_pale=float(pale.sum() / n),
                gold=float(gold.sum() / n), cream=float(cream.sum() / n), sky=float(sky.sum() / n),
                brightness=float(px.mean()), saturation_median=float(np.median(s)))


def analyze(rgb, subject=None, expect=None):
    """rgb: H×W×3 (0–255). מחזיר dict עם checks (E1–E4) ו-measures. בלי תיבת נושא – כל הפריים, עד WARN."""
    m = measure(rgb, subject)
    checks = []
    cap = subject is None
    def chk(cid, status, detail):
        if cap and status == 'FAIL': status = 'WARN'; detail += ' (לא הוצהר נושא – נמדד כל הפריים, עד WARN)'
        checks.append(dict(id=cid, status=status, detail=detail))
    where = 'מתיבת הנושא' if subject is not None else 'מן הפריים'
    c = m['channel_clipped']
    st1 = 'FAIL' if c >= E1_FAIL else 'WARN' if c >= E1_WARN else 'PASS'
    chk('E1', st1, 'ערוץ שרוף (≥ 250) ב-%.1f%% %s (WARN %d%%, FAIL %d%%)' % (c * 100, where, E1_WARN * 100, E1_FAIL * 100))
    w = m['white_clipped']
    chk('E2', 'FAIL' if w >= E2_FAIL else 'WARN' if w >= E2_WARN else 'PASS',
        'לבן שרוף (שלושת הערוצים ≥ 250) ב-%.1f%% %s (WARN %d%%, FAIL %d%%)' % (w * 100, where, E2_WARN * 100, E2_FAIL * 100))
    p = m['clipped_pale']
    st3 = 'WARN' if p >= E3_WARN else 'PASS'
    if st1 == 'FAIL' and st3 == 'WARN': st3 = 'INFO'
    chk('E3', st3, 'שרוף וגם חיוור (רוויה < %.2f) ב-%.1f%% %s – הצבע אבד' % (PALE_SAT, p * 100, where) if p >= E3_WARN
        else 'שרוף וחיוור ב-%.1f%% %s' % (p * 100, where))
    if expect is None:
        chk('E4', 'INFO', 'לא הוצהר צבע לנושא ("expect": "gold") – לא נבדק')
    else:
        g, cr = m['gold'], m['cream']
        if cr >= E4_FAIL and cr > g: st4 = 'FAIL'
        elif cr >= E4_WARN or g < E4_MIN_GOLD: st4 = 'WARN'
        else: st4 = 'PASS'
        d = 'נושא מוזהב: נקרא זהב %.1f%%, נקרא שמנת %.1f%% %s' % (g * 100, cr * 100, where)
        if st4 == 'FAIL': d += ' – זהב שנקרא לבן'
        elif g < E4_MIN_GOLD: d += ' – כמעט אין זהב בתיבה'
        chk('E4', st4, d)
    return dict(checks=checks, measures={k: round(val, 4) for k, val in m.items()}, subject=subject, expect=expect)


def load_qa(src):
    """{שם קובץ: שורת visual_qa}. src – תיקייה (qa*.json) או קובץ json."""
    out = {}
    files = sorted(glob.glob(os.path.join(src, 'qa*.json'))) if os.path.isdir(src) else [src]
    for f in files:
        try: d = json.load(open(f, encoding='utf-8'))
        except (OSError, ValueError): continue
        for row in (d if isinstance(d, list) else d.get('frames', [d]) if isinstance(d, dict) else []):
            if isinstance(row, dict) and row.get('file'): out[os.path.basename(row['file'])] = row
    return out


def report_frame(path, qa=None, subject=None, expect=None):
    name = os.path.basename(path)
    try: rgb = load_rgb(path)
    except Exception as e:
        return dict(file=name, status='FAIL', checks=[dict(id='E0', status='FAIL', detail='התמונה לא נקראה: %s' % e)], measures=None,
                    subject=subject, expect=expect, passed_qa_but_burnt=False)
    r = analyze(rgb, subject, expect); r['file'] = name
    row = (qa or {}).get(name)
    if row is None: r['checks'].append(dict(id='E5', status='INFO', detail='אין שורת visual_qa לפריים'))
    else:
        r['visual_qa_ok'] = bool(row.get('ok'))
        r['checks'].append(dict(id='E5', status='INFO', detail='visual_qa: %s (שרוף בכל הפריים %s%%)' % (
            'עבר' if row.get('ok') else 'נכשל: ' + '; '.join(map(str, row.get('fail', []))), row.get('clipped'))))
    sts = [c['status'] for c in r['checks']]
    r['status'] = 'FAIL' if 'FAIL' in sts else 'WARN' if 'WARN' in sts else 'PASS'
    r['passed_qa_but_burnt'] = bool(r.get('visual_qa_ok')) and r['status'] == 'FAIL'
    return r


def check_expect(v, where):
    if v is None: return None
    if v not in EXPECT_OK: raise ValueError('%s: "expect" לא מוכר: %r (מוכר: %s)' % (where, v, ', '.join(EXPECT_OK)))
    return v


def expects_from(shot_files, extra_path):
    """{שם שוט: צבע מצופה} – מן השדה subject_box שבקובצי השוטים, ומן המפתח "expect" שבקובץ ההשלמה (קובץ השוטים גובר)."""
    out = {}
    if extra_path and os.path.isfile(extra_path):
        d = json.load(open(extra_path, encoding='utf-8'))
        ex = d.get('expect', {}) if isinstance(d, dict) else {}
        if not isinstance(ex, dict): raise ValueError('%s: "expect" צריך להיות מילון {שם שוט: צבע}' % extra_path)
        for k, v in ex.items():
            if not k.startswith('_'): out[k] = check_expect(v, 'קובץ ההשלמה: ' + k)
    for f in shot_files:
        d = json.load(open(f, encoding='utf-8'))
        for s in (d.get('shots') if isinstance(d, dict) else d) or []:
            sb = s.get('subject_box') if isinstance(s, dict) else None
            if isinstance(sb, dict) and sb.get('expect') is not None:
                out[str(s.get('name'))] = check_expect(sb['expect'], '%s: %s' % (os.path.basename(f), s.get('name')))
    return out


def usage_text():
    """הערת הפתיחה של הקובץ (מה נבדק, שימוש, קוד יציאה) – היא מסמך העזרה."""
    out = []
    for ln in open(os.path.abspath(__file__), encoding='utf-8').read().splitlines()[1:]:
        if not ln.startswith('#'): break
        out.append(ln[2:] if ln.startswith('# ') else ln[1:])
    return '\n'.join(out)


def main(argv):
    if '--help' in argv or '-h' in argv: print(usage_text()); return 0
    opts = {'--qa': None, '--subject': None, '--subjects': None, '--shots': None, '--expect': None, '--extra': None, '--out': None}
    ins = []; i = 0
    while i < len(argv):
        a = argv[i]
        if a in opts:
            if i + 1 >= len(argv): print('FAIL  לאפשרות %s חסר ערך' % a); return 2
            opts[a] = argv[i + 1]; i += 2; continue
        if a.startswith('--'): print('FAIL  אפשרות לא מוכרת: %s (ראה --help)' % a); return 2
        ins.append(a); i += 1
    if not ins: print(usage_text()); return 2
    files = []
    for p in ins:
        if os.path.isdir(p): files += sorted(f for f in glob.glob(os.path.join(p, '*')) if f.lower().endswith(('.jpg', '.jpeg', '.png')))
        else: files.append(p)
    if not files: print('FAIL  לא נמצאו תמונות ב-%s' % ', '.join(ins)); return 1
    qa = load_qa(opts['--qa'] or (ins[0] if os.path.isdir(ins[0]) else os.path.dirname(os.path.abspath(ins[0]))))
    extra_path = None if opts['--extra'] == 'none' else (opts['--extra'] or (EXTRA if os.path.isfile(EXTRA) else None))
    shot_files = [p for p in (opts['--shots'] or '').split(',') if p]
    try:
        subj_all = parse_box(opts['--subject']) if opts['--subject'] else None
        expect_all = check_expect(opts['--expect'], '--expect')
        subjects = {}
        if opts['--subjects']:
            subjects = {os.path.basename(k): parse_box(v) for k, v in json.load(open(opts['--subjects'], encoding='utf-8')).items()
                        if not k.startswith('_')}
        expects = expects_from(shot_files, extra_path)
    except (ValueError, OSError) as e:
        print('FAIL  %s' % e); return 2
    if shot_files:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import shot_subjects as _ss
        try:
            ex_ = _ss.load_extra(extra_path) if extra_path else {}
            from_shots, meta_ = _ss.build(shot_files, ex_)
        except _ss.SubjectError as e:
            print('FAIL  --shots: %s' % e); return 2
        for f in files:
            n_ = os.path.splitext(os.path.basename(f))[0] + '.jpg'
            if n_ in from_shots: subjects.setdefault(os.path.basename(f), from_shots[n_])
        print('--shots: %d שוטים, %d עם תיבת נושא; בלי: %s' % (meta_['shots'], meta_['declared'], ', '.join(meta_['missing']) or 'אין'))
    rows = []
    for f in files:
        base = os.path.basename(f)
        rows.append(report_frame(f, qa, subjects.get(base, subj_all), expects.get(os.path.splitext(base)[0], expect_all)))
    for r in rows:
        mark = '  ← עבר visual_qa – הנושא שרוף' if r['passed_qa_but_burnt'] else ''
        print('%-4s %s%s%s' % (r['status'], r['file'], '' if r.get('subject') else '  (לא הוצהר נושא)', mark))
        for c in r['checks']:
            if c['status'] in ('FAIL', 'WARN'): print('       %s %s – %s' % (c['status'], c['id'], c['detail']))
    summ = {s: sum(r['status'] == s for r in rows) for s in ('PASS', 'WARN', 'FAIL')}
    summ['passed_qa_but_burnt'] = [r['file'] for r in rows if r['passed_qa_but_burnt']]
    summ['no_subject_declared'] = sum(not r.get('subject') for r in rows)
    summ['no_color_declared'] = sum(not r.get('expect') for r in rows)
    print('subject_exposure_check: %d פריימים – PASS %d, WARN %d, FAIL %d; בלי נושא מוצהר: %d; בלי צבע מוצהר: %d (בדיקה נוספת – אינה תחליף ל-visual_qa)'
          % (len(rows), summ['PASS'], summ['WARN'], summ['FAIL'], summ['no_subject_declared'], summ['no_color_declared']))
    if opts['--out']:
        os.makedirs(os.path.dirname(os.path.abspath(opts['--out'])), exist_ok=True)
        json.dump(dict(tool='subject_exposure_check', task='T-1444', note='בדיקה נוספת, לא תחליף ל-visual_qa; אין טענה הלכתית',
                       thresholds=dict(clip=CLIP, e1=[E1_WARN, E1_FAIL], e2=[E2_WARN, E2_FAIL], e3_warn=E3_WARN, pale_sat=PALE_SAT,
                                       gold=dict(hue=GOLD_HUE, sat=GOLD_SAT, v=GOLD_V), cream=dict(hue=CREAM_HUE, sat=CREAM_SAT, v=CREAM_V),
                                       e4=[E4_WARN, E4_FAIL, E4_MIN_GOLD]),
                       summary=summ, frames=rows), open(opts['--out'], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 1 if summ['FAIL'] else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
