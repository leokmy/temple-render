# T-218 (סוכן ה – הממציא, 8.12.2026): בודק אחידות – מצליב שלושה מקורות אמת:
#   1. data/measures.json  (קטלוג המידות – Mxxx)
#   2. המודל               (מידות נמדדות ב-bpy, פלט measure_guard, ובדיקות-עצמאיות בקרני ray_cast)
#   3. entries/*.json      (מספרים בתקציר/בהרחבה, מזהי M, אובייקטים במודל, קישורים בין ערכים)
# ומוצא: מספר בערך שאינו תואם את המידה שהוא מפנה אליה, מזהי M שאינם בקטלוג, ערך שמפנה לאובייקט שאינו במודל,
# בדיקת guard_check שאינה רצה או שיעדה שונה מן הקטלוג, מידה שהמודל סוטה ממנה, ומידות בלי שום בדיקה אוטומטית.
#
# שימוש:  python3 -I tools/consistency_check.py [--blend work/model.blend] [--out work/consistency]
#                                               [--guard-log work/measure_guard.log] [--no-model]
# פלט: <out>/report.json, <out>/report.html. קוד יציאה 1 אם יש "סתירה" (contradiction); אזהרות אינן מעכבות.
# המודל נפתח לקריאה בלבד – הכלי אינו שומר דבר בקובץ המודל ואינו משנה קבצים של אחרים.
import argparse, glob, html, json, os, re, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('--blend', default=os.path.join(ROOT, 'work', 'model.blend'))
ap.add_argument('--out', default=os.path.join(ROOT, 'work', 'consistency'))
ap.add_argument('--guard-log', default=None, help='פלט measure_guard קיים (אחרת מריצים אותו)')
ap.add_argument('--no-model', action='store_true', help='בלי bpy: רק קטלוג וערכים')
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)

SEV_HE = {'contradiction': 'סתירה', 'warning': 'אזהרה', 'info': 'מידע'}
KIND_HE = {
    'unknown_measure_id': 'מזהה M שאינו בקטלוג',
    'number_vs_cited_measure': 'מספר בערך ≠ המידה שהוא מפנה אליה',
    'number_not_in_catalog': 'מספר עם יחידת מידה שאינו בקטלוג',
    'number_other_measure': 'מספר שתואם מידה שאינה ברשימת הערך',
    'cited_measure_not_listed': 'M בטקסט שאינו ברשימת measures של הערך',
    'model_object_missing': 'ערך מפנה לאובייקט שאינו במודל',
    'model_object_substring_only': 'שם אובייקט נמצא רק כתת-מחרוזת',
    'broken_entry_link': 'קישור לערך שאינו קיים',
    'guard_check_not_running': 'guard_check בקטלוג שאינו רץ ב-measure_guard',
    'guard_fail': 'measure_guard נכשל',
    'guard_label_drift': 'שם הבדיקה בקטלוג ≠ השורה ב-measure_guard',
    'guard_target_differs': 'יעד measure_guard ≠ ערך הקטלוג',
    'guard_without_catalog': 'בדיקת measure_guard בלי מזהה בקטלוג',
    'model_vs_catalog': 'המודל ≠ הקטלוג (מדידה עצמאית)',
    'model_matches_variant': 'המודל לפי שיטה אחרת מערך הקטלוג',
    'no_automatic_check': 'מידה מספרית בלי שום בדיקה אוטומטית',
    'not_in_model': 'מידה שאין לה אובייקט במודל',
    'duplicate_measure': 'שני מזהים לאותה מידה',
}
findings = []
def add(sev, kind, where, msg, **kw):
    findings.append(dict(severity=sev, kind=kind, where=where, message=msg, **kw))

def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)
def near(a, b, tol=0.02):
    return a is not None and b is not None and abs(a - b) <= tol
def f3(v):
    return None if v is None else round(float(v), 3)

# ---------------------------------------------------------------- 1. הקטלוג
CAT = json.load(open(os.path.join(ROOT, 'data', 'measures.json'), encoding='utf-8'))
M = {m['id']: m for m in CAT}
VALUES = sorted({float(m['value_amot']) for m in CAT if num(m['value_amot'])})

groups = {}
for m in CAT:
    if m['guard_check']:
        groups.setdefault(m['guard_check'], []).append(m['id'])
for g, ids in groups.items():
    if len(ids) > 1:
        vs = {f3(M[i]['value_amot']) for i in ids}
        if len(vs) > 1:
            add('contradiction', 'duplicate_measure', ','.join(ids), 'אותה בדיקה (%s) אבל ערכים שונים: %s' % (g, sorted(vs, key=str)))
        else:
            add('info', 'duplicate_measure', ','.join(ids), 'שני מזהים לאותה בדיקה ולאותו ערך (%s) – מומלץ לאחד או להפנות זה לזה' % g)

# ---------------------------------------------------------------- 2. measure_guard
TOOLS_SRC = {}
for f in glob.glob(os.path.join(ROOT, 'tools', '*.py')):
    if os.path.basename(f) in ('consistency_check.py', 'measure_guard.py', 'measures_catalog.py'):
        continue
    TOOLS_SRC[os.path.basename(f)] = open(f, encoding='utf-8').read()
covered = {}   # Mid -> [מקורות בדיקה]
for mid in M:
    for fn, s in TOOLS_SRC.items():
        if re.search(r"['\"]%s['\"]" % mid, s):
            covered.setdefault(mid, []).append(fn)

guard_lines = []
guard_src = 'none'
if A.guard_log and os.path.exists(A.guard_log):
    guard_lines = open(A.guard_log, encoding='utf-8', errors='replace').read().splitlines(); guard_src = A.guard_log
elif not A.no_model and os.path.exists(A.blend):
    t0 = time.time()
    p = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'measure_guard.py'), A.blend],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    guard_lines = (p.stdout + '\n' + p.stderr).splitlines(); guard_src = 'measure_guard.py (הורץ עכשיו, %.1f שנ\')' % (time.time() - t0)
    open(os.path.join(A.out, 'measure_guard.log'), 'w', encoding='utf-8').write('\n'.join(guard_lines))
GUARD_SRC = open(os.path.join(ROOT, 'tools', 'measure_guard.py'), encoding='utf-8').read()
GL = [l for l in guard_lines if re.match(r'^(PASS|FAIL) ', l)]
used_lines = set()

def label_rx(gc):
    lab = re.sub(r'^measure_guard v\d+:\s*', '', gc).split(' | ')[0].strip()
    parts = [re.escape(x.strip()) for x in lab.split('%s')]
    return lab, re.compile(r'^(PASS|FAIL) ' + r'\s*.+?\s*'.join(parts))

guard_result = {}
for m in CAT:
    gc = m['guard_check']
    if not gc or not GL:
        continue
    lab, rx = label_rx(gc)
    hits = [(i, l) for i, l in enumerate(GL) if rx.search(l)]
    if not hits:
        if GUARD_SRC and rx.pattern[len('^(PASS|FAIL) '):] and re.search(rx.pattern[len('^(PASS|FAIL) '):].replace('\\ ', ' ').split('\\s*.+?\\s*')[0], GUARD_SRC):
            covered.setdefault(m['id'], []).insert(0, 'measure_guard (שקט)')
            add('info', 'guard_check_not_running', m['id'], 'guard_check="%s" קיים בקוד measure_guard אך אינו מדפיס שורת PASS (מדפיס רק בכישלון, או שהאובייקט חסר) – לא ניתן לאמת שרץ' % lab, component=m['component'])
            continue
        stem = lab.split('(')[0].replace('%s', '').strip()
        drift = [l for l in GL if len(stem) > 8 and l[5:].startswith(stem)]
        if drift:
            for i, l in enumerate(GL):
                if l in drift: used_lines.add(i)
            covered.setdefault(m['id'], []).insert(0, 'measure_guard')
            add('warning', 'guard_label_drift', m['id'], 'guard_check="%s" בקטלוג, ובפלט measure_guard השורה היא "%s" – לעדכן את הקטלוג' % (lab, drift[0][5:].split(' | ')[0][:90]), component=m['component'])
            continue
        add('contradiction', 'guard_check_not_running', m['id'],
            'בקטלוג guard_check="%s" אבל אין שורה כזו בפלט measure_guard – הבדיקה המוצהרת אינה רצה (או ששמה השתנה)' % lab,
            component=m['component'])
        continue
    for i, _ in hits:
        used_lines.add(i)
    fails = [l for _, l in hits if l.startswith('FAIL')]
    wants = sorted({float(w) for _, l in hits for w in re.findall(r'\bwant (-?\d+(?:\.\d+)?)(?![\d.]*-\d)', l)})
    rngs = [(float(a), float(b)) for _, l in hits for a, b in re.findall(r'\bwant (\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)', l)]
    v0 = m['value_amot']
    if num(v0) and rngs and all(a - 1e-9 <= v0 <= b + 1e-9 for a, b in rngs) and not wants:
        guard_result[m['id']] = dict(lines=len(hits), fails=len(fails), ranges=rngs)
    guard_result[m['id']] = dict(lines=len(hits), fails=len(fails), wants=wants)
    covered.setdefault(m['id'], []).insert(0, 'measure_guard')
    if fails:
        add('contradiction', 'guard_fail', m['id'], 'measure_guard: ' + fails[0][:200], component=m['component'])
    v = m['value_amot']
    if num(v) and wants and not any(near(w, v, 0.01) for w in wants):
        loc = 'מיקום' in (m['axis_or_kind'] or '') or 'אורך היסוד' in (m['axis_or_kind'] or '')
        add('info' if loc else 'warning', 'guard_target_differs', m['id'],
            'בקטלוג %s, ב-measure_guard היעד %s%s' % (f3(v), ', '.join(str(f3(w)) for w in wants),
                                                    ' (קואורדינטה/מיקום – צפוי שיהיה שונה)' if loc else ' – יש לנמק בהערת המידה או לתקן'),
            component=m['component'], catalog=f3(v), guard=[f3(w) for w in wants])
orph = {}
for i, l in enumerate(GL):
    if i not in used_lines:
        lab = re.split(r' -?\d| \[| \||\(|:', l[5:], maxsplit=1)[0].strip()
        lab = re.sub(r'\s+', ' ', re.sub(r'\S*_\S*', '', lab)).strip()
        orph.setdefault(lab, 0); orph[lab] += 1
for lab, n in sorted(orph.items()):
    add('info', 'guard_without_catalog', 'measure_guard', '%s (%d שורות) – בדיקה רצה בלי מזהה M בקטלוג' % (lab, n))

# ---------------------------------------------------------------- 3. המודל – בדיקות עצמאיות
probes = []
OBJ_NAMES = []
if not A.no_model and os.path.exists(A.blend):
    import bpy
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=A.blend)
    OBJ_NAMES = [o.name for o in bpy.data.objects]
    dg = bpy.context.evaluated_depsgraph_get(); SC = bpy.context.scene
    def find(pre):
        for o in bpy.data.objects:
            if o.name.startswith(pre) and o.type == 'MESH' and not o.name.startswith('arch'):
                return o
    def bb(o):
        v = [o.matrix_world @ Vector(c) for c in o.bound_box]
        return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]
    SKIP = ('_door_', 'cladding', 'person', 'kohen', 'levi', 'body_', 'part__m_f4f1ea', 'smoke', 'ground_')
    def hidden(o):
        return o.hide_render or any(c.hide_render for c in o.users_collection)
    def ray(org, d, maxd=400.0, only=None):
        """קרן בסצנה; מדלגת על דלתות פתוחות, חיפוי, דמויות ואובייקטים שאינם מרונדרים. מחזירה (נקודה, שם) או (None, None)."""
        o = Vector(org); d = Vector(d).normalized(); left = maxd
        for _ in range(40):
            hit, loc, nrm, idx, ob, mat = SC.ray_cast(dg, o, d, distance=left)
            if not hit:
                return None, None
            if any(k in ob.name for k in SKIP) or hidden(ob) or (only and not ob.name.startswith(only)):
                left -= (loc - o).length + 1e-3; o = loc + d * 1e-3; continue
            return loc, ob.name
        return None, None
    def probe(mid, label, measured, expected=None, tol=0.05, how='', variant=None):
        exp = M[mid]['value_amot'] if expected is None else expected
        st = 'NA' if measured is None else ('PASS' if near(measured, exp, tol) else 'FAIL')
        if st == 'FAIL' and variant and near(measured, variant[0], tol):
            st = 'VARIANT'
        probes.append(dict(id=mid, label=label, measured=f3(measured), expected=f3(exp), status=st, how=how,
                           variant=None if not variant else dict(value=f3(variant[0]), why=variant[1])))
        covered.setdefault(mid, []).append('consistency_check')
        if st == 'FAIL':
            add('contradiction', 'model_vs_catalog', mid, '%s: במודל %s, בקטלוג %s (%s)' % (label, f3(measured), f3(exp), how), component=M[mid]['component'])
        elif st == 'VARIANT':
            add('warning', 'model_matches_variant', mid, '%s: במודל %s = %s; בקטלוג %s – הערך בקטלוג אינו מה שהמודל בונה' % (label, f3(measured), variant[1], f3(exp)),
                component=M[mid]['component'])
        elif st == 'NA':
            add('warning', 'not_in_model', mid, '%s: לא נמצא במודל (%s)' % (label, how), component=M[mid]['component'])
    def sweep(org_fn, d, ts, passes, first=False):
        """רצף ערכי t שבהם הקרן "עוברת" (פתח). מחזיר (t_min, t_max) של הקטע הארוך ביותר."""
        best = None; cur = None
        for t in ts:
            loc, nm = ray(org_fn(t), d)
            ok = passes(loc)
            if ok:
                cur = [t, t] if cur is None else [cur[0], t]
                if best is None or cur[1] - cur[0] > best[1] - best[0]:
                    best = list(cur)
            else:
                if first and best:
                    return best
                cur = None
        return best
    def frange(a, b, s):
        n = int(round(abs(b - a) / s)); sg = 1 if b >= a else -1; return [a + sg * i * s for i in range(n + 1)]
    STEP = 0.05
    # M003 החיל – 10 אמות מחוץ לחומת העזרה ועזרת הנשים, מכל צד
    ch = find('chel__m_ffffff_0.00_0.70'); az = find('azara__m_ffffff_0.00_0.90'); en = find('en__m_ffffff_0.00_0.90')
    if ch and az and en:
        c0, c1 = bb(ch); a0, a1 = bb(az); e0, e1 = bb(en)
        u0 = [min(a0[i], e0[i]) for i in range(2)]; u1 = [max(a1[i], e1[i]) for i in range(2)]
        sides = [u0[0] - c0[0], c1[0] - u1[0], u0[1] - c0[1], c1[1] - u1[1]]
        probe('M003', 'החיל – רוחב (המזערי מארבעת הצדדים)', min(sides), how='bbox החיל פחות bbox העזרה ועזרת הנשים; צדדים %s' % [f3(s) for s in sides])
    # M008 עזרת נשים 135×135
    o = find('en__m_ffffff_0.00_0.70')
    if o:
        b0, b1 = bb(o); probe('M008', 'עזרת נשים – אורך מזרח-מערב', b1[0] - b0[0], how='bbox רצפת עזרת נשים')
        probe('M008', 'עזרת נשים – רוחב צפון-דרום', b1[1] - b0[1], how='bbox רצפת עזרת נשים')
    # M115/M116 העזרה 187×135 – קרניים מן הפנים אל הכתלים
    wN, _ = ray((-215, 45, 20), (0, 1, 0)); wS, _ = ray((-215, 45, 20), (0, -1, 0))
    probe('M116', 'העזרה – רוחב צפון-דרום (פנים)', None if not (wN and wS) else wN.y - wS.y, how='קרניים מאחורי בית הכפורת (x=-215) צפונה ודרומה')
    gz = find('gazit__m_ffffff'); azw = find('azara__m_ffffff_0.00_0.90')
    if gz and azw:
        g0, g1 = bb(gz); inner = azw and wS
        if wS and g0[1] < wS.y < g1[1]:
            add('info', 'model_vs_catalog', 'M126', 'לשכת הגזית חוצה את כותל העזרה הדרומי: %s אמות בפנים, %s בחוץ – כמכוון ("חציה בקודש וחציה בחול", יומא כה,א)' % (f3(g1[1] - wS.y), f3((wS.y - 5) - g0[1])), component='לשכת הגזית')
        elif wN and g0[1] < wN.y < g1[1]:   # v43 (T-315): בצפון לפי הרמב"ם בית הבחירה ה,יז
            add('info', 'model_vs_catalog', 'M126', 'לשכת הגזית חוצה את כותל העזרה הצפוני (רמב"ם בית הבחירה ה,יז; בדפוס המשנה – בדרום): %s אמות בפנים, %s בחוץ – כמכוון ("חציה בקודש וחציה בחול", יומא כה,א)' % (f3(wN.y - g0[1]), f3(g1[1] - (wN.y + 5))), component='לשכת הגזית')
    wE, _ = ray((-38, 0, 15), (1, 0, 0)); wW, _ = ray((-215, 45, 20), (-1, 0, 0))
    probe('M115', 'העזרה – אורך מזרח-מערב (פנים, מכותל שער ניקנור עד הכותל המערבי)', None if not (wE and wW) else wE.x - wW.x,
          how='קרן מזרחה מעזרת ישראל וקרן מערבה מאחורי בית הכפורת')
    if wW:
        bt = find('bayit__m_ffffff_0.00_0.60'); ul = find('ulam__m_ffffff_0.00_0.60')
        if bt:
            probes.append(dict(id='M115', label='אחורי בית הכפורת (נגזר: מן הבית עד הכותל המערבי)', measured=f3(bb(bt)[0][0] - wW.x), expected=11.0,
                               status='PASS' if near(bb(bt)[0][0] - wW.x, 11, 0.05) else 'FAIL', how='מידות ה,א: 11 אחורי בית הכפורת', variant=None))
            if not near(bb(bt)[0][0] - wW.x, 11, 0.05):
                add('contradiction', 'model_vs_catalog', 'M115', 'אחורי בית הכפורת %s במקום 11 (מידות ה,א)' % f3(bb(bt)[0][0] - wW.x), component='עזרה')
    # M022/M027 מדרגות המזבח – לרמב"ם (M128) יסוד 30 ו-2 טפחים, סובב 28 ו-4 טפחים
    mz = find('mizbeach__m_ffffff_0.00_1.00'); kr = find('kranot__m_ffffff_0.00_1.00')
    if mz:
        b0, b1 = bb(mz)
        probe('M022', 'היסוד – הריבוע שמעליו (גוף המזבח)', b1[0] - b0[0], how='bbox גוף המזבח מזרח-מערב', variant=(30 + 2 / 6, 'לרמב"ם 30 ו-2 טפחים (M128)'))
    yo = find('yesod__m_ffffff_0.00_1.00')
    if kr and yo:
        probe('M030', 'גובה המזבח עד ראש הקרנות', bb(kr)[1][2] - bb(yo)[0][2], how='ראש הקרנות פחות תחתית היסוד',
              variant=(58 / 6, 'לרמב"ם ב,ו 58 טפחים (הערת M030)'))
    if kr:
        b0, b1 = bb(kr)
        probe('M027', 'הסובב – הריבוע שמעליו (קצות הקרנות)', b1[0] - b0[0], how='bbox הקרנות מזרח-מערב', variant=(28 + 4 / 6, 'לרמב"ם 28 ו-4 טפחים (M128)'))
    # M047 רוחב האולם 100; M046 עומקו 11; M051 כותל האולם 5
    ul = find('ulam__m_ffffff_0.00_0.60')
    if ul:
        b0, b1 = bb(ul); probe('M047', 'האולם – רוחב צפון-דרום', b1[1] - b0[1], how='bbox האולם')
        OW = ('ulam__m_ffffff', 'bayit__m_ffffff')   # רק הבנייה – בלי ציפוי הזהב שבחזית (ההחלטה: נשאר)
        e1, _ = ray((-100, 10, 50), (-1, 0, 0), only=OW)
        if e1:
            e2, _ = ray((e1.x - 0.01, 10, 50), (-1, 0, 0), only=OW)
            e3, _ = ray((e2.x - 0.01, 10, 50), (-1, 0, 0), only=OW) if e2 else (None, None)
            probe('M051', 'כותל האולם – עובי (הכותל המזרחי, y=10)', None if not e2 else e1.x - e2.x, how='שתי פגיעות קרן מערבה דרך הכותל')
            probe('M046', 'האולם – עומק פנים', None if not (e2 and e3) else e2.x - e3.x, how='מפני הכותל המזרחי מבפנים עד כותל ההיכל')
    # פתחים: M043/M132 פתח האולם 40×20, M130/M131 פתח ההיכל 20×10, M013/M131 שער ניקנור 20×10
    def opening(mid_h, mid_w, name, x0, z_floor, zc, yc, thr, wexp=None):
        w = sweep(lambda t: (x0, t, zc), (-1, 0, 0), frange(yc - 20, yc + 20, STEP), lambda L: L is None or L.x < thr)
        h = sweep(lambda t: (x0, yc, t), (-1, 0, 0), frange(z_floor + 0.1, z_floor + 70, STEP), lambda L: L is None or L.x < thr, first=True)
        probe(mid_w, name + ' – רוחב', None if not w else w[1] - w[0] + STEP, expected=wexp, tol=0.1, how='סריקת קרניים מערבה לאורך y, z=%s' % zc)
        probe(mid_h, name + ' – גובה', None if not h else h[1] - z_floor + STEP / 2, tol=0.1, how='סריקת קרניים מערבה לאורך z, y=%s' % yc)
    opening('M043', 'M132', 'פתח האולם', -100, 22.0, 40, 45, -116)
    opening('M130', 'M131', 'פתח ההיכל', -115, 22.0, 30, 45, -133)
    opening('M013', 'M131', 'שער ניקנור', -20, 13.5, 20, 45, -36)
    # M133/M134 רובדי מעלות האולם; M017 שלוש מעלות הדוכן – פרופיל קרניים על האובייקט עצמו בלבד
    def profile(o, xa, xb, y, step=0.02):
        inv = o.matrix_world.inverted(); pts = []
        for x in frange(xb, xa, step):
            org = inv @ Vector((x, y, 200)); d = (inv.to_3x3() @ Vector((0, 0, -1))).normalized()
            hit, loc, n, i = o.ray_cast(org, d)
            pts.append((x, (o.matrix_world @ loc).z if hit else None))
        segs = []
        for x, z in pts:
            if z is None: continue
            if segs and abs(segs[-1][2] - z) < 0.01:
                segs[-1][1] = x
            else:
                segs.append([x, x, z])
        return [(abs(s[1] - s[0]) + step, s[2]) for s in segs]
    mu = find('maalotUlam__m_ffffff')
    if mu:
        b0, b1 = bb(mu); segs = profile(mu, b0[0], b1[0], 45.0)
        treads = [round(w, 2) for w, z in segs]
        land = [w for w in treads if w > 2]
        # v52 (T-520): M133/M134 – דעת המשנה כנוסח ברטנורא, לא במודל (רמב"ם ו,ד: בלי רובדים). בודקים שאין רובדים ושכל מדרך חצי אמה.
        probe('M039', 'מעלות האולם – אין רובדים (רמב"ם ו,ד)', float(len(land)), expected=0.0, tol=0.01, how='פרופיל ray_cast ממזרח למערב: דריכות %s' % treads)
        small = [w for w in treads if w <= 2]
        probe('M039', 'מעלות האולם – שלח המדרך המרבי (חצי אמה)', max(small) if small else None, expected=0.5, tol=0.06, how='המדרך הרחב ביותר')
    du = find('duchan__m_ffffff')
    if du:
        b0, b1 = bb(du); segs = profile(du, b0[0] - 0.5, b1[0] + 0.5, 45.0)
        zs = [z for w, z in segs]
        rises = [round(zs[i + 1] - zs[i], 3) for i in range(len(zs) - 1)] if zs else []
        small = [r for r in rises if near(abs(r), 0.5, 0.03)]
        probe('M017', 'הדוכן – שלוש מעלות של חצי אמה (סכום)', sum(abs(r) for r in small) if small else None, tol=0.06,
              how='פרופיל ray_cast לרוחב הדוכן: הפרשי גובה %s' % rises)
    # M126 לשכת הגזית (מידת מודל)
    gz = find('gazit__m_ffffff')
    if gz:
        b0, b1 = bb(gz); probe('M126', 'לשכת הגזית – אורך מזרח-מערב', b1[0] - b0[0], how='bbox; ההערה בקטלוג: 20×18, גובה 25.5')
        probe('M126', 'לשכת הגזית – רוחב צפון-דרום', b1[1] - b0[1], expected=18.0, how='לפי הערת M126')
        probe('M126', 'לשכת הגזית – גובה', b1[2] - b0[2], expected=25.5, how='לפי הערת M126')
    # M062/M063 התאים – האם יש במודל אובייקט תאים
    if not any(re.match(r'(taim|ta_|tai_|ta\d)', n) for n in OBJ_NAMES):
        add('info', 'not_in_model', 'M062,M063', 'התאים (38, רוחב 6) אינם בנויים במודל כאובייקטים נפרדים – אין מה למדוד', component='תאים')
        covered.setdefault('M062', []).append('לא במודל'); covered.setdefault('M063', []).append('לא במודל')

# מידות מספריות בלי שום בדיקה
for m in CAT:
    if num(m['value_amot']) and not covered.get(m['id']):
        add('warning', 'no_automatic_check', m['id'], '%s = %s (%s) – אין בדיקה ב-measure_guard, בכלי השרטוט/הבקרה, ולא כאן' %
            (m['component'], f3(m['value_amot']), m['axis_or_kind']), component=m['component'])

# ---------------------------------------------------------------- 4. הערכים
ENT = {}
for f in sorted(glob.glob(os.path.join(ROOT, 'entries', '*.json'))):
    if os.path.basename(f) in ('schema.json', 'bundle.json'):
        continue
    ENT[os.path.basename(f)[:-5]] = json.load(open(f, encoding='utf-8'))
UNIT = {'אמה': 1, 'אמות': 1, 'אמת': 1, 'טפח': 1 / 6, 'טפחים': 1 / 6, 'אצבע': 1 / 24, 'אצבעות': 1 / 24}
RX_NUM = re.compile(r'(?<![\w.\-])(\d+(?:\.\d+)?)(?:\s*[×x]\s*(\d+(?:\.\d+)?))?\s*(אמות|אמה|אמת|טפחים|טפח|אצבעות|אצבע)(?:\s*ו-?\s*(\d+(?:\.\d+)?)\s*(טפחים|טפח|אצבעות|אצבע))?')
RX_M = re.compile(r'\bM(\d{3})\b')

def texts(e):
    yield 'summary', e.get('summary') or ''
    yield 'role', e.get('role') or ''
    for i, c in enumerate(e.get('chain') or []):
        yield 'chain[%d].point' % i, c.get('point') or ''
    for i, d in enumerate(e.get('disputes') or []):
        yield 'disputes[%d].question' % i, d.get('question') or ''
        for j, v in enumerate(d.get('views') or []):
            yield 'disputes[%d].views[%d]' % (i, j), v.get('view') or ''
        yield 'disputes[%d].model_decision' % i, d.get('model_decision') or ''
        yield 'disputes[%d].why' % i, d.get('why') or ''
    for i, h in enumerate(e.get('halachot') or []):
        yield 'halachot[%d].text' % i, h.get('text') or ''

def candidates(n, unit, n2=None, unit2=None):
    v = n * UNIT[unit] + (n2 * UNIT[unit2] if n2 is not None else 0)
    c = {v}
    if unit.startswith('טפח') and n2 is None:
        c.add(n / 5)                       # אמה בת 5 טפחים (כלים יז,י; M127)
    return c

def matches(cands, vals):
    return [x for x in vals if any(near(c, x, 0.011) for c in cands)]

entry_stats = {}
for eid, e in ENT.items():
    where0 = 'entries/%s.json' % eid
    listed = [x for x in (e.get('measures') or [])]
    st = dict(numbers=0, matched_listed=0, matched_other=0, unmatched=0, m_refs=0)
    for mid in listed:
        if mid not in M:
            add('contradiction', 'unknown_measure_id', where0 + ' › measures', '%s אינו קיים ב-data/measures.json' % mid, entry=eid)
    lv = sorted({float(M[x]['value_amot']) for x in listed if x in M and num(M[x]['value_amot'])})
    for field, txt in texts(e):
        if not txt:
            continue
        w = where0 + ' › ' + field
        for mm in RX_M.finditer(txt):
            mid = 'M' + mm.group(1); st['m_refs'] += 1
            if mid not in M:
                add('contradiction', 'unknown_measure_id', w, '%s מוזכר בטקסט ואינו קיים בקטלוג' % mid, entry=eid)
            elif mid not in listed:
                add('info', 'cited_measure_not_listed', w, '%s (%s) מוזכר בטקסט ואינו ברשימת measures של הערך' % (mid, M[mid]['component']), entry=eid)
        for clause in re.split(r'[;\n]|\.(?!\d)', txt):
            nums = list(RX_NUM.finditer(clause))
            refs = ['M' + x for x in RX_M.findall(clause) if 'M' + x in M and num(M['M' + x]['value_amot'])]
            nums = [nm for nm in nums if not re.search(r'(בת|בנות|של)\s*$', clause[:nm.start()])]
            for nm in nums:
                st['numbers'] += 1
                n1 = float(nm.group(1)); n2 = float(nm.group(2)) if nm.group(2) else None
                c = candidates(n1, nm.group(3), float(nm.group(4)) if nm.group(4) else None, nm.group(5))
                if n2 is not None:
                    c |= candidates(n2, nm.group(3))
                if matches(c, lv):
                    st['matched_listed'] += 1
                elif matches(c, VALUES):
                    st['matched_other'] += 1
                    ids = [m['id'] for m in CAT if num(m['value_amot']) and any(near(x, m['value_amot'], 0.011) for x in c)]
                    add('info', 'number_other_measure', w, '"%s" – תואם %s, שאינו ברשימת measures של הערך' % (nm.group(0), ', '.join(ids[:4])), entry=eid, text=clause.strip()[:160])
                else:
                    st['unmatched'] += 1
                    add('warning', 'number_not_in_catalog', w, '"%s" – אין מידה כזו ב-data/measures.json (גם לא באמה בת 5)' % nm.group(0), entry=eid, text=clause.strip()[:160])
            if len(refs) == 1 and len(nums) == 1:
                nm = nums[0]; rv = float(M[refs[0]]['value_amot'])
                c = candidates(float(nm.group(1)), nm.group(3), float(nm.group(4)) if nm.group(4) else None, nm.group(5))
                if nm.group(2):
                    c |= candidates(float(nm.group(2)), nm.group(3))
                if not matches(c, [rv]):
                    mt = ' '.join((M[x]['axis_or_kind'] or '') + ' ' + (M[x]['note'] or '') for x in set(refs + [y for y in listed if y in M]))
                    dg_ = re.sub(r'\D', '', nm.group(1))
                    expl = re.search(r'(?<!\d)%s(?!\d)' % dg_, mt) or ('58' == dg_ and 'שמונה וחמשים' in mt)
                    add('warning' if expl else 'contradiction', 'number_vs_cited_measure', w,
                        '"%s" בצמוד ל-%s, שערכו בקטלוג %s%s' % (nm.group(0), refs[0], f3(rv), ' – המספר מופיע רק בהערת המידה, לא בערכה' if expl else ''),
                        entry=eid, text=clause.strip()[:160])
    entry_stats[eid] = st
    # אובייקטים במודל
    if OBJ_NAMES:
        for on in e.get('model_objects') or []:
            if on in OBJ_NAMES or any(n.startswith(on) for n in OBJ_NAMES):
                continue
            sub = [n for n in OBJ_NAMES if on in n]
            if sub:
                add('warning', 'model_object_substring_only', where0 + ' › model_objects', '"%s" אינו שם ואינו קידומת; נמצא רק בתוך %s' % (on, ', '.join(sub[:3])), entry=eid)
            else:
                add('contradiction', 'model_object_missing', where0 + ' › model_objects', '"%s" – אין אובייקט כזה במודל' % on, entry=eid)
    # קישורים
    for r in e.get('related') or []:
        rid = r if isinstance(r, str) else r.get('id')
        if isinstance(r, str) and rid not in ENT:
            add('contradiction', 'broken_entry_link', where0 + ' › related', '"%s" – אין ערך כזה (ולא סומן "מתוכנן")' % rid, entry=eid)
    for h in e.get('halachot') or []:
        if h.get('entry_id') and h['entry_id'] not in ENT:
            add('warning', 'broken_entry_link', where0 + ' › halachot', '"%s" – תת-ערך שעוד לא נכתב' % h['entry_id'], entry=eid)

# ---------------------------------------------------------------- 5. פלט
order = {'contradiction': 0, 'warning': 1, 'info': 2}
findings.sort(key=lambda f: (order[f['severity']], f['kind'], f['where']))
cnt = {}
for f in findings:
    cnt.setdefault(f['severity'], {}).setdefault(f['kind'], 0); cnt[f['severity']][f['kind']] += 1
cov_n = sum(1 for m in CAT if num(m['value_amot']) and covered.get(m['id']))
rep = dict(tool='tools/consistency_check.py', task='T-218', generated=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
           model=None if A.no_model else os.path.relpath(A.blend, ROOT),
           model_version=(open(os.path.join(ROOT, 'models', 'VERSION')).read().strip() if os.path.exists(os.path.join(ROOT, 'models', 'VERSION')) else None),
           guard_source=guard_src,
           totals=dict(measures=len(CAT), numeric_measures=sum(1 for m in CAT if num(m['value_amot'])), numeric_covered=cov_n,
                       entries=len(ENT), probes=len(probes), contradictions=sum(cnt.get('contradiction', {}).values()),
                       warnings=sum(cnt.get('warning', {}).values()), info=sum(cnt.get('info', {}).values())),
           counts=cnt, probes=probes, coverage={k: v for k, v in sorted(covered.items())}, entry_stats=entry_stats, findings=findings)
json.dump(rep, open(os.path.join(A.out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

E = html.escape
T = rep['totals']
rows = ''.join('<tr class="%s"><td>%s</td><td>%s</td><td dir="ltr">%s</td><td>%s</td></tr>' % (
    f['severity'], SEV_HE[f['severity']], E(KIND_HE.get(f['kind'], f['kind'])), E(f['where']), E(f['message']) + ('<div class="q">%s</div>' % E(f['text']) if f.get('text') else ''))
    for f in findings)
prow = ''.join('<tr class="p%s"><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td class="how">%s</td></tr>' % (
    p['status'], p['id'], E(p['label']), p['measured'], p['expected'], p['status'] + (' – ' + E(p['variant']['why']) if p['status'] == 'VARIANT' else ''), E(p['how'])) for p in probes)
crow = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (E(SEV_HE[s]), E(KIND_HE.get(k, k)), n) for s in ('contradiction', 'warning', 'info') for k, n in sorted(cnt.get(s, {}).items()))
page = '''<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>בודק אחידות</title><style>
:root{--bg:#faf8f3;--fg:#1e1b16;--mut:#6b6457;--line:#ddd5c4;--bad:#b3261e;--badbg:#fbe9e7;--warn:#8a5a00;--warnbg:#fff4dc;--ok:#2e6b30;--card:#fff}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#181612;--fg:#ece6da;--mut:#a59d8d;--line:#3a352c;--bad:#ff8a80;--badbg:#3a1d1a;--warn:#ffcc66;--warnbg:#352a12;--ok:#8fd18f;--card:#221f19}}
:root[data-theme="dark"]{--bg:#181612;--fg:#ece6da;--mut:#a59d8d;--line:#3a352c;--bad:#ff8a80;--badbg:#3a1d1a;--warn:#ffcc66;--warnbg:#352a12;--ok:#8fd18f;--card:#221f19}
body{background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,"Noto Sans Hebrew",Arial,sans-serif;margin:0;padding:16px;max-width:1200px;margin-inline:auto}
h1{font-size:22px;margin:0 0 4px}h2{font-size:17px;margin:22px 0 6px}.mut{color:var(--mut);font-size:13px}
.kp{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0}.kp div{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 12px}.kp b{font-size:20px;display:block}
.wrap{overflow-x:auto}table{border-collapse:collapse;width:100%%;font-size:13px;background:var(--card)}td,th{border-bottom:1px solid var(--line);padding:5px 7px;text-align:right;vertical-align:top}
tr.contradiction td:first-child,tr.pFAIL td:nth-child(5){color:var(--bad);font-weight:600}tr.contradiction{background:var(--badbg)}
tr.warning td:first-child,tr.pVARIANT td:nth-child(5),tr.pNA td:nth-child(5){color:var(--warn);font-weight:600}tr.pPASS td:nth-child(5){color:var(--ok)}
.q{color:var(--mut);font-size:12px;margin-top:2px}.how{color:var(--mut);font-size:12px;max-width:420px}
</style></head><body>
<h1>בודק אחידות – קטלוג ↔ מודל ↔ ערכים</h1>
<div class="mut">%s · מודל %s · %s · T-218</div>
<div class="kp"><div><b>%d</b>סתירות</div><div><b>%d</b>אזהרות</div><div><b>%d</b>מידע</div><div><b>%d/%d</b>מידות מספריות עם בדיקה</div><div><b>%d</b>ערכים</div><div><b>%d</b>מדידות עצמאיות</div></div>
<h2>סיכום לפי סוג</h2><div class="wrap"><table><tr><th>חומרה</th><th>סוג</th><th>מספר</th></tr>%s</table></div>
<h2>מדידות עצמאיות במודל</h2><div class="wrap"><table><tr><th>M</th><th>מה נמדד</th><th>במודל</th><th>בקטלוג</th><th>תוצאה</th><th>איך</th></tr>%s</table></div>
<h2>כל הממצאים</h2><div class="wrap"><table><tr><th>חומרה</th><th>סוג</th><th>מקום</th><th>פירוט</th></tr>%s</table></div>
<p class="mut">הכלי אינו מתקן דבר – רק רושם. סתירה = מספר/מזהה/אובייקט שאינו תואם; אזהרה = חסר בדיקה או מספר שאין לו מידה בקטלוג; מידע = כפילויות ובדיקות בלי מזהה.</p>
</body></html>''' % (rep['generated'], E(str(rep['model_version'])), E(guard_src), T['contradictions'], T['warnings'], T['info'], cov_n, T['numeric_measures'], T['entries'], T['probes'], crow, prow, rows)
open(os.path.join(A.out, 'report.html'), 'w', encoding='utf-8').write(page)
print('consistency_check: %d סתירות, %d אזהרות, %d מידע; מידות מספריות עם בדיקה %d/%d; %d מדידות עצמאיות -> %s' % (
    T['contradictions'], T['warnings'], T['info'], cov_n, T['numeric_measures'], T['probes'], A.out))
for s in ('contradiction', 'warning'):
    for k, n in sorted(cnt.get(s, {}).items()):
        print('  %s %-28s %d' % (SEV_HE[s], k, n))
sys.exit(1 if T['contradictions'] else 0)
