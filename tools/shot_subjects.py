#!/usr/bin/env python3
# shot_subjects.py – T-1258 (החלק שאינו bpy; הממציא, סבב תחנה 7, 13.12.2026): מן השדה "subject_box" שבקובצי השוטים אל קובץ
# ה-"--subjects" של tools/shot_occlusion_report.py. בלי bpy, בלי numpy – JSON בלבד.
#
# למה: shot_occlusion_report בודק אם הנושא של השוט מכוסה (O2) או אינו נראה (O3) רק כשהוצהרה תיבת נושא. בלי הצהרה הוא מדווח
# "לא הוצהר נושא" – וכך עבר ב-v78 שוט שמראה כותל בלבד. ההצהרה שייכת לשוט עצמו, לא לשורת הפקודה.
#
# השדה בקובץ השוטים (shots/*.json – רשימת שוטים, או {"shots": [...]}), רשות לכל שוט:
#   "subject_box": [x0, y0, x1, y1]                      – שברי הפריים 0–1 (x משמאל, y מלמעלה), x0 < x1, y0 < y1
#   "subject_box": {"box": [x0, y0, x1, y1], "what": "..."} – אותו דבר, עם תיאור הנושא (לדוח בלבד)
# render_frames מתעלם משדות שאינו מכיר, ולכן השדה אינו משנה את הרינדור.
# קובץ השלמה (--extra, ברירת המחדל data/subject_boxes.json אם קיים): {"boxes": {"<שם השוט>": [..] או {"box": [..], "what": ..}}} –
#   לשוטים שבקובצי השוטים שלהם עוד אין השדה. השדה שבקובץ השוטים גובר על קובץ ההשלמה.
#
# הפלט (--out, או stdout): {"<שם השוט>.jpg": [x0, y0, x1, y1], ..., "_meta": {...}} – מפתחות שמתחילים ב-"_" אינם נקראים כתיבות
#   ב-shot_occlusion_report. ב-"_meta": מקור כל תיבה (shots / extra), התיאורים, והשוטים שאין להם תיבה (missing).
#
# כשל (קוד 1, בלי לכתוב פלט): תיבה שאינה ארבעה מספרים 0–1 בסדר הנכון, שוט בלי "name", שם שוט כפול עם תיבות שונות,
#   קובץ שוטים שאינו נקרא; ועם --require – גם שוט בלי תיבה. תיבה בקובץ ההשלמה לשוט שאינו בקובצי השוטים – אזהרה (לא כשל).
# אין כאן טענה הלכתית: התיבה אומרת רק היכן בפריים נמצא מה שהשוט בא להראות.
#
# שימוש: python3 -I tools/shot_subjects.py shots/v80_station6.json [עוד קובצי שוטים] [--extra data/subject_boxes.json | --extra none]
#                                            [--ext .jpg] [--out work/out/subjects_v80.json] [--require]
#        ואז: python3 -I tools/shot_occlusion_report.py <תיקיית הפריימים> --subjects work/out/subjects_v80.json
#        או בצעד אחד: python3 -I tools/shot_occlusion_report.py <תיקיית הפריימים> --shots shots/v80_station6.json
import os, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXTRA = os.path.join(ROOT, 'data', 'subject_boxes.json')


class SubjectError(ValueError):
    pass


def parse_subject(v, where=''):
    """שדה subject_box ← (תיבה [x0,y0,x1,y1], תיאור או None). SubjectError אם אינו תקין."""
    what = None
    if isinstance(v, dict):
        what = v.get('what'); v = v.get('box')
    if isinstance(v, str):
        try: v = [float(t) for t in v.split(',')]
        except ValueError: raise SubjectError('%s: subject_box אינו מספרים: %r' % (where, v))
    if not isinstance(v, (list, tuple)) or len(v) != 4 or any(isinstance(t, bool) or not isinstance(t, (int, float)) for t in v):
        raise SubjectError('%s: subject_box צריך ארבעה מספרים [x0, y0, x1, y1], התקבל %r' % (where, v))
    b = [float(t) for t in v]
    if not (0 <= b[0] < b[2] <= 1 and 0 <= b[1] < b[3] <= 1):
        raise SubjectError('%s: subject_box מחוץ ל-0–1 או בסדר הפוך: %r' % (where, v))
    return b, (str(what) if what else None)


def load_shots(path):
    """רשימת השוטים שבקובץ (רשימה, או {"shots": [...]})."""
    try: d = json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError) as e: raise SubjectError('קובץ השוטים לא נקרא: %s (%s)' % (path, e))
    sh = d.get('shots') if isinstance(d, dict) else d
    if not isinstance(sh, list): raise SubjectError('%s: אין רשימת שוטים' % path)
    return sh


def load_extra(path):
    """קובץ ההשלמה ← {שם שוט: שדה}. מפתחות שמתחילים ב-"_" – הערות."""
    try: d = json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError) as e: raise SubjectError('קובץ ההשלמה לא נקרא: %s (%s)' % (path, e))
    b = d.get('boxes', d) if isinstance(d, dict) else None
    if not isinstance(b, dict): raise SubjectError('%s: אין "boxes"' % path)
    return {k: v for k, v in b.items() if not k.startswith('_')}


def build(shot_files, extra=None, ext='.jpg'):
    """מחזיר (subjects, meta). subjects: {"<שם><ext>": [x0,y0,x1,y1]}; meta: source, what, missing, extra_unused, shots, files."""
    subj, src, what, names = {}, {}, {}, []
    extra = dict(extra or {})
    for f in shot_files:
        for i, s in enumerate(load_shots(f)):
            if not isinstance(s, dict) or not s.get('name'):
                raise SubjectError('%s: שוט מספר %d בלי "name"' % (f, i + 1))
            n = str(s['name']); where = '%s: %s' % (os.path.basename(f), n)
            if n not in names: names.append(n)
            if s.get('subject_box') is not None:
                b, w = parse_subject(s['subject_box'], where); origin = 'shots'
            elif n in extra:
                b, w = parse_subject(extra[n], 'קובץ ההשלמה: ' + n); origin = 'extra'
            else:
                continue
            key = n + ext
            if key in subj:                                # אותו שם שוט בשני קבצים
                if src[key] == 'shots' and origin == 'extra': continue      # ההשלמה אינה גוברת על קובץ שוטים
                if src[key] == origin and subj[key] != b:
                    raise SubjectError('%s: שם השוט חוזר עם תיבת נושא אחרת (%r מול %r)' % (where, subj[key], b))
                what.pop(key, None)
            subj[key] = b; src[key] = origin
            if w: what[key] = w
    missing = [n for n in names if n + ext not in subj]
    unused = sorted(k for k in extra if k not in names)
    meta = dict(tool='shot_subjects', task='T-1258', files=[os.path.basename(f) for f in shot_files], shots=len(names),
                declared=len(subj), missing=missing, source=src, what=what, extra_unused=unused,
                note='תיבות נושא ביחידות 0–1; אין טענה הלכתית')
    return subj, meta


def main(argv):
    if '--help' in argv or '-h' in argv:
        for ln in open(os.path.abspath(__file__), encoding='utf-8').read().splitlines()[1:]:
            if not ln.startswith('#'): break
            print(ln[2:] if ln.startswith('# ') else ln[1:])
        return 0
    opts = {'--extra': None, '--ext': '.jpg', '--out': None}; files = []; require = False; i = 0
    while i < len(argv):
        a = argv[i]
        if a in opts:
            if i + 1 >= len(argv): print('FAIL  לאפשרות %s חסר ערך' % a); return 2
            opts[a] = argv[i + 1]; i += 2; continue
        if a == '--require': require = True; i += 1; continue
        if a.startswith('--'): print('FAIL  אפשרות לא מוכרת: %s (ראה --help)' % a); return 2
        files.append(a); i += 1
    if not files: print('FAIL  לא ניתן קובץ שוטים (ראה --help)'); return 2
    try:
        ex_path = opts['--extra'] if opts['--extra'] is not None else (EXTRA if os.path.isfile(EXTRA) else 'none')
        extra = {} if ex_path == 'none' else load_extra(ex_path)
        subj, meta = build(files, extra, opts['--ext'])
    except SubjectError as e:
        print('FAIL  %s' % e); return 1
    meta['extra_file'] = None if ex_path == 'none' else os.path.basename(ex_path)
    for k in sorted(subj):
        print('%-34s %s  [%s]%s' % (k, subj[k], meta['source'][k], ('  ' + meta['what'][k]) if k in meta['what'] else ''), file=sys.stderr)
    for n in meta['missing']: print('WARN  שוט בלי subject_box: %s' % n, file=sys.stderr)
    for n in meta['extra_unused']: print('WARN  בקובץ ההשלמה תיבה לשוט שאינו בקובצי השוטים: %s' % n, file=sys.stderr)
    print('shot_subjects: %d שוטים, %d עם תיבת נושא, %d בלי' % (meta['shots'], meta['declared'], len(meta['missing'])), file=sys.stderr)
    if require and meta['missing']:
        print('FAIL  --require: %d שוטים בלי תיבת נושא' % len(meta['missing'])); return 1
    out = dict(subj); out['_meta'] = meta
    txt = json.dumps(out, ensure_ascii=False, indent=1)
    if opts['--out']:
        os.makedirs(os.path.dirname(os.path.abspath(opts['--out'])), exist_ok=True)
        open(opts['--out'], 'w', encoding='utf-8').write(txt + '\n')
    else:
        print(txt)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
