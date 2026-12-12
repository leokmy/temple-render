#!/usr/bin/env python3
# shot_occlusion_report.py – T-1256: "שוט חסום" (הממציא, סבב תחנה 5, 12.12.2026). בלי bpy – רק numpy ו-PIL (או cv2).
#
# למה: בסבב תחנה 4 הפריים V78_azara_ashan_wide_b עבר visual_qa (בהירות, ניגוד, אדום, מנורה – הכול תקין) כשחציו התחתון
# מכוסה בגג קרוב. visual_qa בודק את איכות התמונה, לא את השאלה אם רואים את מה שהשוט בא להראות.
# הכלי הזה הוא בדיקה נוספת – לא תחליף ל-visual_qa ולא משנה אותו.
#
# מה נבדק בכל פריים (על עותק מוקטן 320×180):
#   O1 גוש חוסם – הרכיב הקשיר הגדול של "משטח אחיד" (סטיית תקן מקומית < FLAT_STD, לא שמיים) שנוגע בשולי הפריים.
#      FAIL: שטח ≥ 30% מן הפריים וגם מכסה ≥ 50% מאחת הצלעות.   WARN: שטח ≥ 10% וגם ≥ 25% מצלע.
#      (קיר או דלת אחידים בלב הפריים שאינם נוגעים בשוליים – אינם גוש חוסם.)
#      אם יש מפת עומק (<שם>_depth.npy): גוש שעומקו החציוני אינו קרוב מחציון הפריים – יורד מ-FAIL ל-WARN ("רחוק – כנראה רקע").
#   O2 הנושא המוצהר מכוסה – כשניתנה תיבת נושא (--subject x0,y0,x1,y1 ביחידות 0–1, או --subjects קובץ JSON {"שם קובץ": [x0,y0,x1,y1]}):
#      FAIL אם ≥ 50% מן התיבה בתוך גוש אחיד שנוגע בשוליים.
#   O3 הנושא המוצהר אינו נראה – FAIL אם בתיבת הנושא אין פרטים (סטיית תקן מקומית ממוצעת < FLAT_STD) או שהיא חשוכה (ממוצע < 12).
#      בלי תיבת נושא: O2 ו-O3 מדווחות INFO "לא הוצהר נושא" – לא PASS.
#   O4 משטח אחד – WARN אם ≥ 85% מן הפריים בגוון אחד (פריים שמראה קיר בלבד). זו התרעה בלבד: תקריב מכוון לדלת הוא לגיטימי.
#   O5 מפת ה-QA – הכלי מצרף את שורת visual_qa של הפריים (qa_*.json באותה תיקייה או --qa). פריים ש-visual_qa העביר והכלי הזה
#      מכשיל מסומן "עבר visual_qa – חסום". אם אין שורת QA – INFO.
# הגבולות נקבעו על תשעת פריימי v78 (ריצה 49018045449) ועל תמונות סינתטיות (tools/test_shot_occlusion_report.py). אין כאן טענה הלכתית.
#
# שימוש: python3 -I tools/shot_occlusion_report.py <תיקייה או קובצי jpg/png> [--qa <תיקייה או קובץ json>] [--subject x0,y0,x1,y1]
#                                                 [--subjects subjects.json] [--shots shots.json[,shots2.json]] [--out report.json]
#   --shots (T-1258, תחנה 7): תיבות הנושא נלקחות מן השדה "subject_box" שבקובצי השוטים (ומקובץ ההשלמה data/subject_boxes.json),
#     דרך tools/shot_subjects.py – בלי קובץ ביניים. --subjects (אם ניתן גם הוא) גובר על --shots לאותו פריים. שדה לא תקין – קוד 2.
# קוד יציאה: 1 אם יש FAIL, אחרת 0. קלט חסר או לא קריא – FAIL (לא דילוג).
import os, sys, json, glob
import numpy as np

W, H = 320, 180
FLAT_STD = 1.5          # סטיית תקן מקומית (חלון 7×7, סולם 0–255) שמתחתיה המשטח "אחיד"
WIN = 7
FAIL_AREA, FAIL_EDGE = 0.30, 0.50
WARN_AREA, WARN_EDGE = 0.10, 0.25
SUBJ_COVER = 0.50
SUBJ_DARK = 12.0
ONE_SURFACE = 0.85
SKY_MARGIN = 12         # כחול גבוה מאדום ביותר מזה – שמיים, לא גוש חוסם
EDGE_NAMES = dict(b='תחתונה', t='עליונה', l='שמאלית', r='ימנית')


def load_rgb(path):
    """תמונה ← מערך float32 H×W×3 (RGB, 0–255) בגודל 320×180."""
    try:
        from PIL import Image
        im = Image.open(path).convert('RGB').resize((W, H), Image.BOX)
        return np.asarray(im, dtype=np.float32)
    except ImportError:
        import cv2
        a = cv2.imdecode(np.fromfile(path, np.uint8), 1)
        if a is None: raise IOError('לא תמונה: ' + path)
        return cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32)


def box(a, k=WIN):
    """ממוצע נע k×k (שוליים משוכפלים) – numpy בלבד."""
    p = k // 2
    q = np.pad(a.astype(np.float64), p, mode='edge')
    c = np.cumsum(np.cumsum(q, 0), 1)
    c = np.pad(c, ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def local_std(g):
    m = box(g); return np.sqrt(np.maximum(box(g * g) - m * m, 0))


def components(mask):
    """תיוג רכיבים קשירים (4 שכנים). מחזיר (תוויות, מספר). scipy אם יש, אחרת מילוי פשוט."""
    try:
        from scipy import ndimage as ndi
        return ndi.label(mask)
    except ImportError:
        lab = np.zeros(mask.shape, np.int32); n = 0; hh, ww = mask.shape
        for y0, x0 in zip(*np.nonzero(mask)):
            if lab[y0, x0]: continue
            n += 1; lab[y0, x0] = n; st = [(y0, x0)]
            while st:
                y, x = st.pop()
                for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                    if 0 <= yy < hh and 0 <= xx < ww and mask[yy, xx] and not lab[yy, xx]:
                        lab[yy, xx] = n; st.append((yy, xx))
        return lab, n


def parse_box(s):
    v = [float(x) for x in (s.split(',') if isinstance(s, str) else s)]
    if len(v) != 4 or not (0 <= v[0] < v[2] <= 1 and 0 <= v[1] < v[3] <= 1): raise ValueError('תיבת נושא: x0,y0,x1,y1 בין 0 ל-1')
    return v


def analyze(rgb, subject=None, depth=None):
    """rgb: H×W×3 (0–255). מחזיר dict עם checks (O1–O4) ונתוני הגוש."""
    g = rgb.mean(2); sd = local_std(g); flat = sd < FLAT_STD
    sky = rgb[:, :, 2] > rgb[:, :, 0] + SKY_MARGIN
    lab, n = components(flat & ~sky)
    blobs = []
    for k in range(1, n + 1):
        c = lab == k; area = float(c.mean())
        if area < 0.02: continue
        e = dict(b=float(c[-1].mean()), t=float(c[0].mean()), l=float(c[:, 0].mean()), r=float(c[:, -1].mean()))
        if max(e.values()) <= 0: continue
        blobs.append(dict(area=area, edges=e, mask=c, mean=float(g[c].mean())))
    blobs.sort(key=lambda b: -b['area'])
    checks = []
    def chk(cid, status, detail): checks.append(dict(id=cid, status=status, detail=detail))
    border_mask = np.zeros(g.shape, bool)
    for b in blobs: border_mask |= b['mask']
    info = None
    if blobs:
        b = blobs[0]; ek, ev = max(b['edges'].items(), key=lambda kv: kv[1])
        ys, xs = np.nonzero(b['mask'])
        info = dict(area=round(b['area'], 3), edge=ek, edge_cover=round(ev, 2), brightness=round(b['mean'], 1),
                    box=[round(xs.min() / W, 2), round(ys.min() / H, 2), round((xs.max() + 1) / W, 2), round((ys.max() + 1) / H, 2)],
                    dark=b['mean'] < 40)
        st = 'FAIL' if b['area'] >= FAIL_AREA and ev >= FAIL_EDGE else 'WARN' if b['area'] >= WARN_AREA and ev >= WARN_EDGE else 'PASS'
        d = 'גוש אחיד%s: %d%% מן הפריים, מכסה %d%% מן הצלע ה%s' % (' כהה' if info['dark'] else '', round(b['area'] * 100), round(ev * 100), EDGE_NAMES[ek])
        if depth is not None and st != 'PASS':
            dm = np.asarray(depth, dtype=np.float64)
            if dm.shape != g.shape:   # דגימה לגודל העבודה (שכן קרוב)
                yi = (np.arange(H) * dm.shape[0] / H).astype(int); xi = (np.arange(W) * dm.shape[1] / W).astype(int); dm = dm[yi][:, xi]
            ok = np.isfinite(dm)
            if ok.any() and (ok & b['mask']).any():
                rel = float(np.median(dm[ok & b['mask']]) / max(np.median(dm[ok]), 1e-9)); info['depth_rel'] = round(rel, 2)
                if rel >= 1.0 and st == 'FAIL': st = 'WARN'; d += '; לפי מפת העומק הגוש רחוק (יחס %.2f) – כנראה רקע' % rel
                elif rel < 1.0: d += '; לפי מפת העומק הגוש קרוב (יחס %.2f)' % rel
        chk('O1', st, d)
    else:
        chk('O1', 'PASS', 'אין גוש אחיד שנוגע בשולי הפריים')
    if subject is None:
        chk('O2', 'INFO', 'לא הוצהר נושא (--subject / --subjects) – לא נבדק'); chk('O3', 'INFO', 'לא הוצהר נושא – לא נבדק')
    else:
        x0, y0, x1, y1 = subject
        sl = (slice(int(y0 * H), max(int(y0 * H) + 1, int(round(y1 * H)))), slice(int(x0 * W), max(int(x0 * W) + 1, int(round(x1 * W)))))
        cov = float(border_mask[sl].mean()); det = float(sd[sl].mean()); br = float(g[sl].mean())
        chk('O2', 'FAIL' if cov >= SUBJ_COVER else 'PASS', '%d%% מתיבת הנושא בתוך גוש אחיד שנוגע בשוליים' % round(cov * 100))
        bad = det < FLAT_STD or br < SUBJ_DARK
        chk('O3', 'FAIL' if bad else 'PASS', 'פרטים בתיבת הנושא: %.1f (סף %.1f); בהירות %.0f (סף %.0f)' % (det, FLAT_STD, br, SUBJ_DARK))
    # O4 – גוון אחד: היסטוגרמה גסה של צבע (8 רמות לערוץ) – חלק התא הגדול ושכניו
    q = (rgb // 32).astype(np.int32); key = q[:, :, 0] * 64 + q[:, :, 1] * 8 + q[:, :, 2]
    cnt = np.bincount(key.ravel(), minlength=512); top = int(np.argmax(cnt)); r0, g0, b0 = top // 64, (top // 8) % 8, top % 8
    near = sum(cnt[r * 64 + gg * 8 + bb] for r in range(max(0, r0 - 1), min(8, r0 + 2)) for gg in range(max(0, g0 - 1), min(8, g0 + 2))
               for bb in range(max(0, b0 - 1), min(8, b0 + 2))) / float(key.size)
    chk('O4', 'WARN' if near >= ONE_SURFACE else 'PASS', '%d%% מן הפריים בגוון אחד' % round(near * 100))
    return dict(checks=checks, blob=info, flat_share=round(float(flat.mean()), 2))


def load_qa(src):
    """{שם קובץ: שורת visual_qa}. src – תיקייה (qa*.json) או קובץ json; רשימה של שורות או שורה אחת."""
    out = {}
    files = sorted(glob.glob(os.path.join(src, 'qa*.json'))) if os.path.isdir(src) else [src]
    for f in files:
        try: d = json.load(open(f, encoding='utf-8'))
        except (OSError, ValueError): continue
        for row in (d if isinstance(d, list) else d.get('frames', [d]) if isinstance(d, dict) else []):
            if isinstance(row, dict) and row.get('file'): out[os.path.basename(row['file'])] = row
    return out


def report_frame(path, qa=None, subject=None):
    name = os.path.basename(path)
    try: rgb = load_rgb(path)
    except Exception as e:
        # T-1272: גם שורת "לא נקראה" נושאת את כל המפתחות שהסיכום קורא (קודם: KeyError על passed_qa_but_blocked)
        return dict(file=name, status='FAIL', checks=[dict(id='O0', status='FAIL', detail='התמונה לא נקראה: %s' % e)], blob=None,
                    depth_map=False, passed_qa_but_blocked=False)
    dp = os.path.splitext(path)[0] + '_depth.npy'; depth = None
    if os.path.isfile(dp):
        try: depth = np.load(dp)
        except Exception: depth = None
    r = analyze(rgb, subject, depth); r['file'] = name; r['depth_map'] = depth is not None
    row = (qa or {}).get(name)
    if row is None: r['checks'].append(dict(id='O5', status='INFO', detail='אין שורת visual_qa לפריים'))
    else:
        r['visual_qa_ok'] = bool(row.get('ok'))
        r['checks'].append(dict(id='O5', status='INFO', detail='visual_qa: %s (בהירות %s)' % ('עבר' if row.get('ok') else 'נכשל: ' + '; '.join(map(str, row.get('fail', []))), row.get('brightness'))))
    sts = [c['status'] for c in r['checks']]
    r['status'] = 'FAIL' if 'FAIL' in sts else 'WARN' if 'WARN' in sts else 'PASS'
    r['passed_qa_but_blocked'] = bool(r.get('visual_qa_ok')) and r['status'] == 'FAIL'
    return r


def usage_text():
    """הערת הפתיחה של הקובץ (מה נבדק, שימוש, קוד יציאה) – היא מסמך העזרה."""
    out = []
    for ln in open(os.path.abspath(__file__), encoding='utf-8').read().splitlines()[1:]:
        if not ln.startswith('#'): break
        out.append(ln[2:] if ln.startswith('# ') else ln[1:])
    return '\n'.join(out) or 'שימוש: shot_occlusion_report.py <תיקייה או תמונות> [--qa ..] [--subject ..] [--subjects ..] [--out ..]'


def main(argv):
    def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
    opts = ('--qa', '--subject', '--subjects', '--shots', '--out'); ins = []; i = 0
    if '--help' in argv or '-h' in argv: print(usage_text()); return 0      # T-1272: עזרה – קוד 0, בלי לנתח דבר
    while i < len(argv):
        if argv[i] in opts:
            if i + 1 >= len(argv): print('FAIL  לאפשרות %s חסר ערך' % argv[i]); return 2
            i += 2; continue
        if argv[i].startswith('--'): print('FAIL  אפשרות לא מוכרת: %s (ראה --help)' % argv[i]); return 2   # לא מתייחסים לאפשרות כאל שם קובץ
        ins.append(argv[i]); i += 1
    if not ins: print(usage_text()); return 1
    files = []
    for p in ins:
        if os.path.isdir(p): files += sorted(f for f in glob.glob(os.path.join(p, '*')) if f.lower().endswith(('.jpg', '.jpeg', '.png')))
        else: files.append(p)
    if not files: print('FAIL  לא נמצאו תמונות ב-%s' % ', '.join(ins)); return 1
    qa_src = arg('--qa') or (ins[0] if os.path.isdir(ins[0]) else os.path.dirname(os.path.abspath(ins[0])))
    qa = load_qa(qa_src)
    subj_all = parse_box(arg('--subject')) if arg('--subject') else None
    subjects = {os.path.basename(k): parse_box(v) for k, v in json.load(open(arg('--subjects'), encoding='utf-8')).items() if not k.startswith('_')} if arg('--subjects') else {}
    if arg('--shots'):                                   # T-1258: תיבות הנושא מקובצי השוטים
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import shot_subjects as _ss
        try:
            ex_ = _ss.load_extra(_ss.EXTRA) if os.path.isfile(_ss.EXTRA) else {}
            from_shots, meta_ = _ss.build([p for p in arg('--shots').split(',') if p], ex_)
        except _ss.SubjectError as e:
            print('FAIL  --shots: %s' % e); return 2
        for f in files:                                  # הפריים יכול להיות png או jpeg – ההתאמה לפי שם השוט
            n_ = os.path.splitext(os.path.basename(f))[0] + '.jpg'
            if n_ in from_shots: subjects.setdefault(os.path.basename(f), from_shots[n_])
        print('--shots: %d שוטים, %d עם תיבת נושא; בלי: %s' % (meta_['shots'], meta_['declared'], ', '.join(meta_['missing']) or 'אין'))
    rows = [report_frame(f, qa, subjects.get(os.path.basename(f), subj_all)) for f in files]
    for r in rows:
        mark = '  ← עבר visual_qa – חסום' if r['passed_qa_but_blocked'] else ''
        print('%-4s %s%s' % (r['status'], r['file'], mark))
        for c in r['checks']:
            if c['status'] in ('FAIL', 'WARN'): print('       %s %s – %s' % (c['status'], c['id'], c['detail']))
    summ = {s: sum(r['status'] == s for r in rows) for s in ('PASS', 'WARN', 'FAIL')}
    summ['passed_qa_but_blocked'] = [r['file'] for r in rows if r['passed_qa_but_blocked']]
    summ['no_subject_declared'] = sum(any(c['id'] == 'O2' and c['status'] == 'INFO' for c in r['checks']) for r in rows)
    print('shot_occlusion_report: %d פריימים – PASS %d, WARN %d, FAIL %d; בלי נושא מוצהר: %d (בדיקה נוספת – אינה תחליף ל-visual_qa)'
          % (len(rows), summ['PASS'], summ['WARN'], summ['FAIL'], summ['no_subject_declared']))
    if arg('--out'):
        os.makedirs(os.path.dirname(os.path.abspath(arg('--out'))), exist_ok=True)
        json.dump(dict(tool='shot_occlusion_report', task='T-1256', note='בדיקה נוספת, לא תחליף ל-visual_qa; אין טענה הלכתית',
                       thresholds=dict(flat_std=FLAT_STD, fail=[FAIL_AREA, FAIL_EDGE], warn=[WARN_AREA, WARN_EDGE], subject_cover=SUBJ_COVER, one_surface=ONE_SURFACE),
                       summary=summ, frames=rows), open(arg('--out'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 1 if summ['FAIL'] else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
