#!/usr/bin/env python3
# figure_census.py – "מפקד הדמויות": כל כהן ולוי במודל – תחנה, כיוון פנים, גובה, רצפה וכלי שיר (הממציא, סבב לילה יב, 9.12.2026; T-334).
#
# מרחיב את שכבת הדמויות של מצפן הכיוונים (direction_check.py) מן הדמויות ששמן מזהה מקום (15) לכל 58 הדמויות במודל:
#   * תיוג station לכל דמות: שדה station במודל > הטבלה data/figure_stations.json (קריאה ידנית, עם נימוק) > הצעה לפי התחנה הקרובה
#     ב-data/avoda_path.json. direction_check קורא את הטבלה הזו כשאין station במודל (T-334).
#   * כיוון הפנים מן הסיבוב: הדמויות בנויות כשפניהן אל ‎-Y (העיניים והכלי שבידיים ב-y שלילי – נמדד בפרוטוטיפים), ולכן
#     פנים = (sin rz, ‎-cos rz) וימין = (‎-cos rz, ‎-sin rz). rz=90 – פניו מזרחה וימינו בדרום.
# בדיקות (כל אחת עם מקור; FAIL רק על טעות הלכתית או סטייה ממידה מחייבת):
#   F1  גובה 3.5 אמות לכל כהן ולוי – נמדד מן הגאומטריה (גובה הפרוטוטיפ × קנה המידה), לא מן התווית (החלטת מיכאל).
#   F2  הרגליים על הרצפה – floor_obj/stands_on: בתוך תיבת האובייקט ובגובהו (±0.15 אמה).
#   F3  לכל דמות תחנה בסדר העבודה (avoda_path) או נימוק למה אין (WARN – הצעה בלבד / אין תחנה).
#   F4  שכבת המצפן: דמות שהתחנה או השם מזהים מקום – בצד הנכון (direction_check.judge_point; אותה הכרעה, במחלוקת – הרמב"ם).
#   F5  החצוצרות – "באו ועמדו אצל בן ארזא, אחד מימינו ואחד משמאלו" (תמיד ז,ג – אומת): שתי חצוצרות, אחת לכל צד לפי כיוון פניו
#       של בן ארזא, לא לפניו ולא מאחוריו, ובטווח 2.5 אמות; והערת "לימינו/לשמאלו" שבדמות תואמת לחישוב.
#   F6  כלי השיר על הדוכן – ערכין ב,ג–ו ורמב"ם כלי המקדש ג,ג–ד (אומת, לילה יג): חצוצרות 2–120, נבלים 2–6, כינורות 9 ומעלה, צלצל אחד, לויים 12 ומעלה.
#   F7  הלויים והמנגנים – על הדוכן (מידות ב,ו; ערכין ב,ו "עומדים על הדוכן").
#   F8  שתי הכתות – "אלו הולכין דרך מזרח ואלו הולכין דרך מערב" (תמיד א,ג): הכת המזרחית במזרח המערבית ופניה למזרח, והמערבית – למערב.
#   F9  הכבש – העולה פניו לצפון (אל המזבח), היורד – לדרום (זבחים ו,ג; כיוון העלייה – הכבש בדרום המזבח, D09).
#   F10 מזרק – מקום הקבלה של תמיד של שחר בצפון-מערב (תמיד ד,א); מזרק בקרן מזרחית צפונית הוא מקום תמיד של בין הערביים – WARN.
#   F11 אין דמות בקודש הקדשים (כלים א,ט; יומא ה,א – רק כהן גדול ביום הכיפורים) – FAIL.
#   F12 עיגול הפייס – העומדים פניהם אל מרכז העיגול (יומא כה,א "מוקפין ועומדין כמין כוליאר" – אומת מול data/texts, לילה ל; הכיוון – הנחת מודל) – WARN.
#   F13 עצים ביד – רק בתחנת המערכות/הכבש (תמיד ב,ג שני גזירי עצים) – WARN.
#   F15 השוחט עומד במזרח הטלה ופניו למערב (תמיד ד,א) – כשבמודל tale_tamid ודמות ששמה shochet (T-320).
#   F16 לויים על הדוכן – פניהם למערב, אל המזבח וההיכל (T-357; הכרעת T-343, data/decision_t343.md: סוכה ה,ד; רמב"ם בית הבחירה ז,ד).
#       עובדה D30 ברשם: status=pending – WARN בלבד (המודל עד v45 – למזרח; הסיבוב ב-T-349 אחרי הבודק ההלכתי); מאושרת – FAIL; חסרה – INFO.
#   F17 מנין הלויים והכלים על הדוכן (T-380) – בתחום הדוכן בלבד: שרים 12 ומעלה (ערכין ב,ו "אין פוחתין משנים עשר" – מינימום),
#       כינורות 9 ומעלה, נבלים 2–6, צלצל אחד (ערכין ב,ג; ב,ה); ומה שרואים = מה ששומעים: מספר הכינורות/הנבלים/הצלצל = שכבת השיר
#       בפסקול (assets/audio/temp_track_v2_report.json, shir_layers; T-369/T8) – אי-התאמה WARN.
#   F18 (v51, T-405) העם (yisrael_am_/yisrael_hisht_) – כל הדמות (תיבת הגבול, גם המשתחווה השוכב) בעזרת ישראל או בעזרת נשים, לא בעזרת
#       כהנים (כלים א,ח – אומת: ישראל אינם נכנסים לעזרת כהנים אלא לצורך) – FAIL; לא בפרוטוטיפ של כהן/לוי – FAIL; בעזרת ישראל פניהם למערב – WARN.
#   F14 "בלי פנים מזוהות" – עיניים בפרוטוטיפים (נקודות קטנות) – INFO לבדיקה בתקריב (החלטת מיכאל).
#
# שימוש:
#   python3 -I tools/figure_census.py [--blend work/model.blend | --figures figs.json] [--out work/figure_census] [--dump-figures figs.json] [--no-png]
#   פלט: report.json, figure_stations.json (הטבלה המעודכנת – להעתיק ל-data/ אחרי עיון), census.svg/png (1920×1080), קוד יציאה 1 אם יש FAIL.
# המודל נפתח לקריאה בלבד ואינו נשמר.
import os, sys, re, json, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import direction_check as dc

VILNA = "'BAW Vilna', 'BA Vilna', 'FreeSerif', serif"
HEIGHT = 3.5
TABLE = os.path.join(ROOT, 'data', 'figure_stations.json')
# ערכין ב,ג–ו ורמב"ם כלי המקדש ג,ג–ד (אומת בלילה יג – data/lashon_verified.json): [מינימום, מקסימום או None]
# החצוצרות: במשנה 'מוסיפין עד לעולם'; התקרה 120 – רמב"ם ג,ד (דה"ב ה,יב; ערכין יג,ב)
INSTR = {'chatzotzra': ('חצוצרות', 2, 120, 'ערכין ב,ה; 120 – רמב"ם כלי המקדש ג,ד'), 'nevel': ('נבלים', 2, 6, 'ערכין ב,ג'), 'kinor': ('כינורות', 9, None, 'ערכין ב,ה'),
         'tziltzal': ('צלצל', 1, 1, 'ערכין ב,ה "והצלצל לבד"'), 'shar': ('לויים עומדים על הדוכן (שרים)', 12, None, 'ערכין ב,ו')}


# ---------------- איסוף ----------------
def face_relief(o, off):
    """T-346: תבליט הפנים – בפס הראש (0.45–0.05 מתחת לראש הגוף), בחצי הקדמי (‎-y): ביצה לפי תיבת הראש, והפרש האחוזונים 95–10
    של הרדיוס המנורמל. פנים מפוסלים (אף, גבות, פה) – ‎≥0.15; ראש חלק (v47) – ‎<0.1."""
    import math as _m
    vs = [o.matrix_world @ v.co - off for v in o.data.vertices]
    if not vs: return None
    zt = max(v.z for v in vs); band = [v for v in vs if zt - 0.45 <= v.z <= zt - 0.05]
    if len(band) < 20: return None
    lo = [min(v[i] for v in band) for i in range(3)]; hi = [max(v[i] for v in band) for i in range(3)]
    c = [(a + b) / 2 for a, b in zip(lo, hi)]; r = [max(1e-4, (b - a) / 2) for a, b in zip(lo, hi)]
    rn = sorted(_m.sqrt(sum(((v[i] - c[i]) / r[i]) ** 2 for i in range(3))) for v in band if v.y < c[1] - 0.3 * r[1] and abs(v.z - c[2]) < 0.6 * r[2])
    if len(rn) < 10: return None
    return round(rn[int(0.95 * (len(rn) - 1))] - rn[int(0.10 * (len(rn) - 1))], 3)


def gather_bpy(blend):
    """פותח את המודל לקריאה בלבד ומחזיר {'bounds': {בסיס: [x0,x1,y0,y1,z0,z1]}, 'figures': [...], 'protos': {...}}."""
    import bpy
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
    bounds = {}
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render: continue
        if any(c.name.startswith('archive') for c in o.users_collection): continue
        base = o.name.split('__')[0]
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        b = [min(v.x for v in bb), max(v.x for v in bb), min(v.y for v in bb), max(v.y for v in bb), min(v.z for v in bb), max(v.z for v in bb)]
        if base in bounds:
            a = bounds[base]; bounds[base] = [min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3]), min(a[4], b[4]), max(a[5], b[5])]
        else: bounds[base] = b
    protos = {}
    for c in bpy.data.collections:
        if not c.name.startswith(('kohen_', 'levi_')): continue
        off = c.instance_offset; zs = []; items = []; eyes = 0; relief = None
        for o in c.all_objects:
            if o.type != 'MESH': continue
            if o.name.startswith('body_') and relief is None: relief = face_relief(o, off)
            bb = [o.matrix_world @ Vector(v) - off for v in o.bound_box]
            if o.name.startswith('eye_'): eyes += 1
            held = o.name.startswith(('t164_', 't166_', 'log', 'avuka_'))
            if not held: zs += [p.z for p in bb]          # הגובה – בלי הכלי שבידיים (האבוקה מתנשאת מעל הראש)
            if held:
                items.append(dict(name=o.name.split('.')[0], y=round(sum(p.y for p in bb) / 8, 3), x=round(sum(p.x for p in bb) / 8, 3)))
        if zs: protos[c.name] = dict(z0=round(min(zs), 3), z1=round(max(zs), 3), items=items, eyes=eyes, face_relief=relief)
    figs = []
    for o in bpy.data.objects:
        if o.type == 'EMPTY' and o.instance_collection and o.name.startswith(('kohen_', 'levi_')) and not o.hide_render:
            e = o.matrix_world.to_euler(); sc = o.matrix_world.to_scale()
            figs.append(dict(name=o.name, col=o.instance_collection.name, loc=[round(v, 3) for v in o.matrix_world.translation],
                             rz=round(math.degrees(e.z), 2), sz=round(sc.z, 4), props={k: str(o[k]) for k in o.keys() if not k.startswith('_')}))
    # F18 (v51, T-405): העם – דמויות ישראל (yisrael_am_/yisrael_hisht_), גם המוסתרות כברירת מחדל (המשתחווים מוצגים בשדה show של שוט)
    am = []
    for o in bpy.data.objects:
        if o.type == 'EMPTY' and o.instance_collection and o.name.startswith('yisrael_'):
            vs = [v for ob in o.instance_collection.all_objects if ob.type == 'MESH' for v in (o.matrix_world @ (ob.matrix_world @ Vector(c)) for c in ob.bound_box)]
            am.append(dict(name=o.name, col=o.instance_collection.name, loc=[round(v, 3) for v in o.matrix_world.translation],
                           rz=round(math.degrees(o.matrix_world.to_euler().z), 2), hidden=bool(o.hide_render),
                           bbox=[round(min(v.x for v in vs), 3), round(max(v.x for v in vs), 3), round(min(v.y for v in vs), 3), round(max(v.y for v in vs), 3)] if vs else None))
    return dict(bounds={k: [round(v, 3) for v in b] for k, b in bounds.items()}, figures=sorted(figs, key=lambda f: f['name']), protos=protos,
                am=sorted(am, key=lambda f: f['name']))


# ---------------- גאומטריה ----------------
def facing(rz):
    r = math.radians(rz); return (math.sin(r), -math.cos(r))


def right_of(rz):
    r = math.radians(rz); return (-math.cos(r), -math.sin(r))


def dirname(v):
    """שם הרוח לווקטור (8 רוחות)."""
    a = math.degrees(math.atan2(v[1], v[0])) % 360
    names = ['מזרח', 'צפון-מזרח', 'צפון', 'צפון-מערב', 'מערב', 'דרום-מערב', 'דרום', 'דרום-מזרח']
    return names[int((a + 22.5) // 45) % 8]


def local(fig, pt):
    """(קדימה, ימינה) של נקודה ביחס לדמות."""
    dx, dy = pt[0] - fig['loc'][0], pt[1] - fig['loc'][1]
    f = facing(fig['rz']); r = right_of(fig['rz'])
    return dx * f[0] + dy * f[1], dx * r[0] + dy * r[1]


def inside(b, x, y, m=0.0): return b[0] - m <= x <= b[1] + m and b[2] - m <= y <= b[3] + m


def kind(f):
    """סוג הדמות לכלי השיר: chatzotzra/nevel/kinor/tziltzal/shar/kohen/levi."""
    c = f['col']
    for k in ('chatzotzra', 'nevel', 'kinor', 'tziltzal'):
        if c.endswith(k): return k
    if c == 'levi_shar': return 'shar'
    return 'levi' if c.startswith('levi') else 'kohen'


# ---------------- תחנות ----------------
def load_table(path=TABLE):
    try: return json.load(open(path, encoding='utf-8'))
    except Exception: return {'figures': {}}


def assign_stations(figs, stations, table):
    """לכל דמות: (station, via, note). via: model / table / nearest / none."""
    out = {}
    tf = table.get('figures', {})
    for f in figs:
        st = f['props'].get('station')
        if st: out[f['name']] = (st, 'model', ''); continue
        if f['name'] in tf:
            t = tf[f['name']]; out[f['name']] = (t.get('station'), 'table', t.get('why', '')); continue
        best = None
        for k, p in stations.items():
            d = math.hypot(p[0] - f['loc'][0], p[1] - f['loc'][1])
            if best is None or d < best[1]: best = (k, d)
        if best and best[1] <= 10: out[f['name']] = (best[0], 'nearest', 'התחנה הקרובה (%.1f אמה)' % best[1])
        else: out[f['name']] = (None, 'none', 'אין תחנה בטווח 10 אמות')
    return out


# ---------------- בדיקות ----------------
AUDIO_REPORT = os.path.join(ROOT, 'assets', 'audio', 'temp_track_v2_report.json')


def audio_layers(path=None):
    """F17: מספר הכלים בכל שכבה של השיר בפסקול הזמני (shir_layers) – {'קול': 12, 'כינור': 9, ...}; None אם אין דוח."""
    try: r = json.load(open(path or AUDIO_REPORT, encoding='utf-8'))
    except Exception: return None
    out = {}
    for blk in r.get('shir_layers') or []:
        for l in blk.get('layers', []): out[l['layer']] = max(out.get(l['layer'], 0), int(l.get('n', 0)))
        break
    return out or None


F16_FACT = 'D30'
F16_KINDS = ('shar', 'nevel', 'kinor', 'tziltzal', 'levi', 'chatzotzra')


def f16_check(figs, B, reg):
    """F16 – "לויים על הדוכן – פניהם למערב" (T-357). מחזיר (id, status, name, detail, source) או None אם אין דמויות שיר.
    הדמויות: כל לוי/מנגן בתחום הדוכן, וכן הכהנים בחצוצרות שאצל בן ארזא (תמיד ז,ג). למערב = רכיב x של כיוון הפנים < ‎-0.7.
    המצב לפי עובדה D30 ברשם: חסרה – INFO; status=pending (ממתינה לבודק ההלכתי) – WARN; מאושרת – FAIL."""
    du = B.get('duchan')
    grp = [f for f in figs if kind(f) in F16_KINDS and (kind(f) == 'chatzotzra' or (du and inside(du, f['loc'][0], f['loc'][1], 0.6)))]
    if not grp: return None
    fact = next((f for f in reg.get('facts', []) if f.get('id') == F16_FACT), None)
    west = [f for f in grp if facing(f['rz'])[0] < -0.7]
    east = [f for f in grp if facing(f['rz'])[0] > 0.7]
    other = [f for f in grp if f not in west and f not in east]
    det = '%d דמויות בשיר (לויים, מנגנים, בן ארזא, חצוצרות): למערב %d, למזרח %d, לצד %d' % (len(grp), len(west), len(east), len(other))
    src = 'הכרעת מודל T-343 (data/decision_t343.md): סוכה ה,ד; רמב"ם בית הבחירה ז,ד – אין מפנים עורף להיכל; אין מקור מפורש לכיוון הלויים'
    if len(west) == len(grp):
        return ('F16', 'PASS', 'לויים על הדוכן – פניהם למערב', det + '. לבדוק ש-F5 ("לימינו" של בן ארזא שפניו למערב – בצפון) עבר', src)
    bad = ', '.join(f['name'] for f in (east + other)[:5]) + ('…' if len(east) + len(other) > 5 else '')
    if not fact:
        return ('F16', 'INFO', 'לויים על הדוכן – פניהם למערב', det + '; אין עובדה %s ברשם – מידע בלבד' % F16_FACT, src)
    pend = fact.get('status') == 'pending'
    tail = '; לא למערב: %s' % bad
    if pend:
        return ('F16', 'WARN', 'לויים על הדוכן – פניהם למערב (ממתין)', det + tail + '; %s ממתינה לבודק ההלכתי – לסיבוב במודל: %s' % (
            F16_FACT, fact.get('pending_task', 'T-349')), src)
    return ('F16', 'FAIL', 'לויים על הדוכן – פניהם למערב', det + tail + '; %s אושרה – לסובב במודל 180°' % F16_FACT, src)


def checks(data, stations, table, reg):
    B = data['bounds']; figs = data['figures']; P = data.get('protos', {})
    B2 = {k: v[:4] for k, v in B.items()}
    res = []
    def add(cid, status, name, detail, src, who=None, pos=None):
        res.append(dict(id=cid, status=status, name=name, detail=detail, source=src, figure=who, pos=pos))
    byname = {f['name']: f for f in figs}
    # F1 גובה
    bad = []
    for f in figs:
        p = P.get(f['col'])
        if not p: bad.append('%s (אין פרוטוטיפ)' % f['name']); continue
        h = (p['z1'] - p['z0']) * f['sz']
        if abs(h - HEIGHT) > 0.1: bad.append('%s %.2f' % (f['name'], h))
        if f['props'].get('height_amot') and abs(float(f['props']['height_amot']) - HEIGHT) > 1e-6: bad.append('%s תווית %s' % (f['name'], f['props']['height_amot']))
    add('F1', 'FAIL' if bad else 'PASS', 'גובה 3.5 אמות לכל הדמויות', ('חורגים: ' + ', '.join(bad[:6])) if bad else
        '%d דמויות, נמדד מן הגאומטריה (פרוטוטיפ × קנה מידה)' % len(figs), 'החלטת מיכאל (3.5 אמות)')
    # F2 רצפה
    bad = []; n = 0
    for f in figs:
        fo = (f['props'].get('floor_obj') or f['props'].get('stands_on') or '').split('__')[0]
        if not fo: continue
        n += 1; b = B.get(fo); p = P.get(f['col'], {'z0': 0})
        feet = f['loc'][2] + p['z0'] * f['sz']
        if not b: bad.append('%s: אין %s' % (f['name'], fo)); continue
        if not inside(b, f['loc'][0], f['loc'][1], 0.5) or not (b[4] - 0.15 <= feet <= b[5] + 0.15):
            bad.append('%s: רגליים ב-%.2f, %s בגובה %.2f–%.2f' % (f['name'], feet, fo, b[4], b[5]))
    add('F2', 'WARN' if bad else 'PASS', 'הרגליים על הרצפה שבתווית', ('; '.join(bad[:4])) if bad else '%d דמויות עם floor_obj/stands_on – כולן בתוך התיבה ובגובהה' % n,
        'תוויות המודל (floor_obj, stands_on)')
    # F3 תחנות
    sta = assign_stations(figs, stations, table)
    by_via = {}
    for nm, (st, via, why) in sta.items(): by_via.setdefault(via, []).append(nm)
    for nm in by_via.get('nearest', []):
        add('F3', 'WARN', 'תחנה – הצעה בלבד', '%s ← %s (%s); להוסיף לטבלה או לשדה station' % (nm, sta[nm][0], sta[nm][2]), 'data/avoda_path.json', nm, byname[nm]['loc'][:2])
    for nm in by_via.get('none', []):
        add('F3', 'WARN', 'דמות בלי תחנה', '%s – %s' % (nm, sta[nm][2]), 'data/avoda_path.json', nm, byname[nm]['loc'][:2])
    nul = [nm for nm in by_via.get('table', []) if not sta[nm][0]]
    add('F3', 'PASS' if not by_via.get('nearest') and not by_via.get('none') else 'WARN', 'תחנה לכל דמות',
        'במודל %d, בטבלה %d (מהן %d בלי תחנה בנימוק), הצעה %d, בלי %d' % (len(by_via.get('model', [])), len(by_via.get('table', [])), len(nul),
                                                                       len(by_via.get('nearest', [])), len(by_via.get('none', []))), 'data/figure_stations.json')
    # F4 מצפן
    nf = 0
    for f in figs:
        st = sta[f['name']][0]
        hits = dc.shot_hits(f['name'], reg)
        for h in (dc.shot_hits(f['name'], reg, st) if st else []):
            if (h[0].get('fact'), h[0].get('rule')) not in [(x[0].get('fact'), x[0].get('rule')) for x in hits]: hits.append(h)
        multi = len({sk.get('fact') or sk.get('rule') for sk, _ in hits}) > 1
        for sk, _ in hits:
            s, got, want, txt, mc = dc.judge_point(reg, B2, sk, f['loc'], f['name'])
            if s == 'FAIL' and multi: s = 'WARN'
            nf += 1
            if s != 'OK':
                add('F4', s, 'מצפן – %s' % (sk.get('fact') or sk.get('rule')), '%s: נמצא %s, מחייב %s; %s' % (f['name'], got, want, txt), 'data/directions.json', f['name'], f['loc'][:2])
    add('F4', 'PASS', 'מצפן הכיוונים – כל הדמויות', '%d בדיקות צד (שם + תחנה)' % nf, 'data/directions.json')
    # F5 החצוצרות ובן ארזא
    ba = [f for f in figs if kind(f) == 'tziltzal']; tr = [f for f in figs if kind(f) == 'chatzotzra']
    if len(ba) != 1 or len(tr) != 2:
        add('F5', 'FAIL', 'שתי חצוצרות אצל בן ארזא', 'צלצל: %d, חצוצרות: %d' % (len(ba), len(tr)), 'תמיד ז,ג (אומת)')
    else:
        b = ba[0]; sides = []; det = []; bad = False
        for t in tr:
            fw, rt = local(b, t['loc']); d = math.hypot(fw, rt)
            side = 'ימין' if rt > 0.3 else 'שמאל' if rt < -0.3 else 'באמצע'
            sides.append(side)
            note = t['props'].get('note', '')
            said = 'ימין' if 'לימינו' in note else 'שמאל' if 'לשמאלו' in note else None
            if said and said != side: bad = True; det.append('%s: בהערה "%s" אבל בפועל %s' % (t['name'], said, side))
            if abs(fw) > 1.0 or d > 2.5: bad = True; det.append('%s: %.1f קדימה, %.1f אמה ממנו' % (t['name'], fw, d))
            det.append('%s – %s (%.2f אמה, %s)' % (t['name'], side, abs(rt), dirname(right_of(b['rz']) if rt > 0 else (-right_of(b['rz'])[0], -right_of(b['rz'])[1]))))
        ok = sorted(sides) == ['ימין', 'שמאל'] and not bad
        add('F5', 'PASS' if ok else 'FAIL', 'אחד מימינו ואחד משמאלו של בן ארזא',
            'פני בן ארזא ל%s; ' % dirname(facing(b['rz'])) + '; '.join(det), 'תמיד ז,ג (אומת): "באו ועמדו אצל בן ארזא, אחד מימינו ואחד משמאלו"', b['name'], b['loc'][:2])
    # F15 השוחט – "השוחט עומד במזרח ופניו למערב" (תמיד ד,א)
    lamb = B2.get('tale_tamid')
    for f in figs:
        if 'shochet' not in f['name']: continue
        if not lamb:
            add('F15', 'WARN', 'השוחט – במזרח ופניו למערב', '%s: אין tale_tamid במודל' % f['name'], 'תמיד ד,א', f['name'], f['loc'][:2]); continue
        lc = dc.center(lamb); fv = facing(f['rz'])
        ok = f['loc'][0] > lamb[1] - 0.2 and fv[0] < -0.7
        add('F15', 'PASS' if ok else 'FAIL', 'השוחט – במזרח הטלה ופניו למערב', '%s ב-x=%.2f, הטלה %.2f–%.2f (מרכז %.1f, %.1f); פניו ל%s' % (
            f['name'], f['loc'][0], lamb[0], lamb[1], lc[0], lc[1], dirname(fv)), 'תמיד ד,א (אומת: "השוחט עומד במזרח ופניו למערב")', f['name'], f['loc'][:2])
    # F16 פני הלויים על הדוכן (T-357; הכרעת T-343 – data/decision_t343.md; ברשם D30)
    r16 = f16_check(figs, B, reg)
    if r16: add(*r16)
    # F6 כלי השיר
    cnt = {}
    for f in figs: cnt[kind(f)] = cnt.get(kind(f), 0) + 1
    bad = []; det = []
    for k, (he, lo, hi, src) in INSTR.items():
        c = cnt.get(k, 0); det.append('%s %d' % (he, c))
        if c < lo or (hi is not None and c > hi): bad.append('%s: %d (%s%s; %s)' % (he, c, lo, ('–%d' % hi) if hi is not None else ' ומעלה', src))
    add('F6', 'FAIL' if bad else 'PASS', 'מספר כלי השיר והלויים', ('; '.join(bad)) if bad else ', '.join(det), 'ערכין ב,ג–ו; רמב"ם כלי המקדש ג,ג–ד (אומת)')
    # F17 מנין הלויים והכלים על הדוכן (T-380) ומה ששומעים בפסקול (T8)
    du17 = B.get('duchan')
    if du17:
        on = [f for f in figs if kind(f) in ('shar', 'kinor', 'nevel', 'tziltzal') and inside(du17, f['loc'][0], f['loc'][1], 0.6)]
        c17 = {k: sum(1 for f in on if kind(f) == k) for k in ('shar', 'kinor', 'nevel', 'tziltzal')}
        bad = []
        if c17['shar'] < 12: bad.append('שרים %d < 12 (ערכין ב,ו)' % c17['shar'])
        if c17['kinor'] < 9: bad.append('כינורות %d < 9 (ערכין ב,ה)' % c17['kinor'])
        if not 2 <= c17['nevel'] <= 6: bad.append('נבלים %d – לא 2–6 (ערכין ב,ג)' % c17['nevel'])
        if c17['tziltzal'] != 1: bad.append('צלצל %d – לא אחד (ערכין ב,ה "והצלצל לבד")' % c17['tziltzal'])
        det = 'על הדוכן: %d שרים, %d כינורות, %d נבלים, %d צלצל (סה"כ %d לויים)' % (c17['shar'], c17['kinor'], c17['nevel'], c17['tziltzal'], len(on))
        st = 'FAIL' if bad else 'PASS'
        snd = audio_layers()
        if snd and not bad:
            mis = [(he, c17[k], snd.get(he)) for k, he in (('kinor', 'כינור'), ('nevel', 'נבל'), ('tziltzal', 'צלצל')) if snd.get(he) is not None and snd.get(he) != c17[k]]
            if mis: st = 'WARN'; det += '; לא תואם לפסקול: ' + ', '.join('%s – במודל %d, בשמע %d' % m for m in mis)
            else: det += '; תואם לשכבת השיר בפסקול (%s)' % ', '.join('%s %d' % kv for kv in snd.items())
        add('F17', st, 'מנין הלויים והכלים על הדוכן', ('; '.join(bad) + '. ' + det) if bad else det,
            'ערכין ב,ג; ב,ה; ב,ו; מידות ב,ו (הדוכן); רמב"ם כלי המקדש ג,ג (אומת)')
    # F7 על הדוכן
    du = B.get('duchan'); bad = []
    musicians = [f for f in figs if kind(f) in ('nevel', 'kinor', 'tziltzal', 'shar', 'levi')]
    for f in musicians:
        if not du or not inside(du, f['loc'][0], f['loc'][1], 0.6): bad.append(f['name'])
    add('F7', 'FAIL' if bad else 'PASS', 'הלויים והמנגנים על הדוכן', ('מחוץ לדוכן: ' + ', '.join(bad[:6])) if bad else '%d לויים ומנגנים בתוך תחום הדוכן' % len(musicians),
        'מידות ב,ו; ערכין ב,ו "עומדים על הדוכן"')
    # F8 הכתות
    E = [f for f in figs if f['name'].startswith('kohen_kita_E')]; W = [f for f in figs if f['name'].startswith('kohen_kita_W')]
    if E and W:
        ex = sum(f['loc'][0] for f in E) / len(E); wx = sum(f['loc'][0] for f in W) / len(W)
        bad = [f['name'] for f in E if facing(f['rz'])[0] < 0.7] + [f['name'] for f in W if facing(f['rz'])[0] > -0.7]
        ok = ex > wx and not bad
        add('F8', 'PASS' if ok else 'FAIL', 'שתי הכתות – זו למזרח וזו למערב', 'מזרחית x=%.1f, מערבית x=%.1f; פנים לא לכיוון הכת: %s' % (ex, wx, ', '.join(bad) or 'אין'),
            'תמיד א,ג (אומת מול data/texts, לילה ל): "אלו הולכים באכסדרא דרך המזרח, ואלו הולכים באכסדרא דרך המערב"')
    # F9 הכבש – כיוון הפנים
    bad = []; n = 0
    for f in figs:
        up = 'kevesh_up' in f['name']; down = 'kevesh_down' in f['name']
        if not (up or down): continue
        n += 1; fy = facing(f['rz'])[1]
        if (up and fy < 0.7) or (down and fy > -0.7): bad.append('%s פניו ל%s' % (f['name'], dirname(facing(f['rz']))))
    add('F9', 'FAIL' if bad else 'PASS', 'בכבש – העולה פניו לצפון והיורד לדרום', '; '.join(bad) if bad else '%d דמויות על הכבש' % n,
        'זבחים ו,ג; הכבש בדרום המזבח (D09)')
    # F10 מזרק
    ac = dc.center(B2['mizbeach']) if 'mizbeach' in B2 else dc.FRAME_FALLBACK['altar']
    for f in figs:
        if 'mizrak' not in f['col'] and 'mizrak' not in f['props'].get('holds', ''): continue
        cr = dc.corner_of(f['loc'], ac)
        if dc.same_dirs(cr, ['מזרח', 'צפון']):
            add('F10', 'WARN', 'מזרק בקרן מזרחית צפונית', '%s ב-(%.1f, %.1f) – מקום תמיד של בין הערביים; בשוטי "תמיד של שחר" להסתיר או להעביר לצפון-מערב' % (
                f['name'], f['loc'][0], f['loc'][1]), 'תמיד ד,א (אומת): של שחר – קרן צפונית מערבית; של בין הערביים – קרן מזרחית צפונית', f['name'], f['loc'][:2])
        else: add('F10', 'PASS', 'מזרק – לא במקום של בין הערביים', '%s: %s' % (f['name'], ' '.join(cr)), 'תמיד ד,א', f['name'])
    # F18 העם רק בעזרת ישראל או בעזרת נשים, לא בעזרת כהנים (כלים א,ח – אומת); לא בבגדי כהונה; בעזרת ישראל – פניהם למערב, אל המזבח
    am = data.get('am')
    if am is None or not am:
        add('F18', 'INFO', 'העם בעזרת ישראל', 'אין במודל דמויות ישראל (yisrael_*)', 'כלים א,ח')
    else:
        ei = B.get('ezratIsr'); en = B.get('en'); ek = B.get('ezratKohanim')
        bad = []; west = []; priestly = []
        for f in am:
            bx = f.get('bbox') or [f['loc'][0]] * 2 + [f['loc'][1]] * 2
            def within(b, m=0.05): return b and bx[0] >= b[0] - m and bx[1] <= b[1] + m and bx[2] >= b[2] - m and bx[3] <= b[3] + m
            if not (within(ei) or within(en)): bad.append('%s x %.2f–%.2f' % (f['name'], bx[0], bx[1]))
            elif ek and not within(ei) and bx[0] < ek[1] - 0.05: bad.append('%s בעזרת כהנים' % f['name'])
            if f['col'].startswith(('kohen_', 'levi_')): priestly.append(f['name'])
            if within(ei) and abs(((f['rz'] + 90 + 180) % 360) - 180) > 20: west.append('%s rz=%.0f' % (f['name'], f['rz']))
        st = 'FAIL' if bad or priestly else ('WARN' if west else 'PASS')
        nh = sum(1 for f in am if f.get('hidden'))
        det = '; '.join(x for x in (('מחוץ לעזרת ישראל/נשים: ' + ', '.join(bad[:5])) if bad else '', ('בבגדי כהונה: ' + ', '.join(priestly[:5])) if priestly else '',
                                    ('לא פונים למערב: ' + ', '.join(west[:5])) if west else '') if x) or \
            '%d דמויות (%d עומדים, %d משתחווים – מוסתרים כברירת מחדל), כולן בתחום עזרת ישראל (x %.1f–%.1f), פניהן למערב' % (
                len(am), len(am) - nh, nh, ei[0] if ei else 0, ei[1] if ei else 0)
        add('F18', st, 'העם רק בעזרת ישראל ובעזרת נשים, לא בעזרת כהנים', det, 'כלים א,ח; תמיד ז,ג (והשתחוו העם); החלטת מיכאל: בלי פנים מזוהות')
    # F11 קודש הקדשים
    hb = B2.get('heichal'); dv = B2.get('dvir')
    bad = []
    if hb and dv:
        for f in figs:
            if f['loc'][0] < dv[1] and hb[2] <= f['loc'][1] <= hb[3] and f['loc'][0] > dv[1] - 25: bad.append(f['name'])
    add('F11', 'FAIL' if bad else 'PASS', 'אין דמות בקודש הקדשים', ', '.join(bad) if bad else 'ממערב לפרוכת (x<%.1f) – אף דמות' % (dv[1] if dv else 0),
        'כלים א,ט; יומא ה,א')
    # F12 עיגול הפייס
    ring = [f for f in figs if re.match(r'kohen_payis_\d+$', f['name'])]
    if ring:
        cx = sum(f['loc'][0] for f in ring) / len(ring); cy = sum(f['loc'][1] for f in ring) / len(ring)
        bad = []
        for f in ring:
            fv = facing(f['rz']); dx, dy = cx - f['loc'][0], cy - f['loc'][1]; L = math.hypot(dx, dy) or 1
            if (fv[0] * dx + fv[1] * dy) / L < 0.5: bad.append(f['name'])
        add('F12', 'WARN' if bad else 'PASS', 'עיגול הפייס – פנים אל המרכז', ('פונים החוצה: ' + ', '.join(bad)) if bad else '%d כהנים סביב (%.1f, %.1f)' % (len(ring), cx, cy),
            'יומא כה,א "מוקפין ועומדין כמין כוליאר" (אומת מול data/texts, לילה ל; הכיוון – הנחת מודל)')
    # F13 עצים ביד
    for f in figs:
        p = P.get(f['col'], {})
        if not any(i['name'].startswith('log') for i in p.get('items', [])): continue
        st = sta[f['name']][0]
        if st not in ('maarachot', 'trumat_hadeshen', 'evarim_mizbeach') and 'kevesh' not in f['name']:
            add('F13', 'WARN', 'עצים ביד מחוץ למערכה', '%s (תחנה %s) נושא גזירי עצים (פרוטוטיפ %s)' % (f['name'], st, f['col']),
                'תמיד ב,ג (שני גזירי עצים למערכה); הנחת מודל', f['name'], f['loc'][:2])
    # F14 עיניים
    eyes = sorted(k for k, p in P.items() if p.get('eyes'))
    used = sorted({f['col'] for f in figs if f['col'] in eyes})
    usedc = sorted({f['col'] for f in figs})
    rel = {k: P[k].get('face_relief') for k in usedc if P.get(k, {}).get('face_relief') is not None}
    sculpt = sorted(k for k, v in rel.items() if v >= 0.15)
    if rel:   # T-346: בדיקת גאומטריה – תבליט הפנים בגוף אב-הטיפוס
        add('F14', 'FAIL' if sculpt else 'PASS', 'בלי פנים מזוהות – ראש חלק',
            ('פנים מפוסלים (תבליט ‎≥0.15): ' + ', '.join('%s %.2f' % (k, rel[k]) for k in sculpt)) if sculpt else
            'תבליט הפנים ‎<0.15 בכל %d אבות-הטיפוס (מרבי %.2f)' % (len(rel), max(rel.values())), 'החלטת מיכאל (בלי פנים מזוהות); T-346')
    else:
        add('F14', 'INFO' if used else 'PASS', 'בלי פנים מזוהות', ('עיניים נקודתיות ב-%d פרוטוטיפים (%s) – לבדוק בתקריב' % (len(used), ', '.join(used[:4]) + ('…' if len(used) > 4 else ''))) if used else 'אין עיניים',
            'החלטת מיכאל (בלי פנים מזוהות)')
    return res, sta


def table_out(figs, sta, old):
    tf = dict(old.get('figures', {}))
    for f in figs:
        st, via, why = sta[f['name']]
        if via == 'nearest': tf.setdefault(f['name'], dict(station=st, why='הצעה: ' + why, by='figure_census'))
    return dict(tool='figure_census', task='T-334', about=old.get('about', ''), figures=dict(sorted(tf.items())))


# ---------------- ציור ----------------
def draw(data, res, sta, ver, out_svg):
    from drawlib import SVG, COL, esc, legend_checks
    B = data['bounds']; figs = data['figures']
    W, H = 1920, 1080
    sv = SVG(W, H); sv.ff = VILNA
    X0, X1, Y0, Y1 = -190.0, -36.0, -14.0, 128.0
    s = min(1020 / (X1 - X0), 900 / (Y1 - Y0)); ox, oy = 30, 150
    def P(x, y): return ox + (x - X0) * s, oy + (Y1 - y) * s
    def R(b, **k):
        b = [max(b[0], X0), min(b[1], X1), max(b[2], Y0), min(b[3], Y1)]
        if b[0] >= b[1] or b[2] >= b[3]: return
        x1, y1 = P(b[0], b[3]); x2, y2 = P(b[1], b[2]); sv.rect(x1, y1, x2 - x1, y2 - y1, **k)
    INK, GOLD = COL['ink'], COL['gold']
    sv.add('<text x="%d" y="72" font-size="56" fill="%s" text-anchor="middle" direction="rtl" font-family="%s" letter-spacing="0.2em">%s</text>' % (
        W / 2, INK, esc(VILNA), esc('מפקד הדמויות')))
    sv.text(W / 2, 114, 'כל %d הכהנים והלויים במודל %s – תחנה, כיוון פנים, גובה ומקום · חץ = כיוון הפנים · אין דם' % (len(figs), ver), 21, COL['grey'], 'middle')
    sv.rect(*P(X0, Y1), (X1 - X0) * s, (Y1 - Y0) * s, fill=COL['paper'], stroke=COL['grey'], sw=1)
    for k, fill, lab in [('ulam', COL['stone2'], 'האולם'), ('heichal', COL['stone2'], 'ההיכל'), ('maalotUlam', '#e4d9c2', 'מעלות האולם'), ('mitbach', '#e4d9c2', 'בית המטבחיים'),
                         ('moked', COL['stone2'], 'בית המוקד'), ('gazit', COL['stone2'], 'לשכת הגזית'), ('yesod', COL['stone'], ''), ('mizbeach', '#cbb991', 'המזבח'),
                         ('kevesh', '#d9c8a0', 'הכבש'), ('duchan', '#e0cf9f', 'הדוכן')]:
        if k not in B: continue
        R(B[k], fill=fill, stroke=COL['grey'], sw=1.2)
        if lab:
            b = B[k]; cx, cy = P((max(b[0], X0) + min(b[1], X1)) / 2, min(b[3], Y1))
            sv.text(cx, cy + 20, lab, 16, COL['grey'], 'middle', 'bold')
    stat = {}
    for r in res:
        if r.get('figure') and r['status'] in ('FAIL', 'WARN'):
            stat[r['figure']] = 'FAIL' if r['status'] == 'FAIL' or stat.get(r['figure']) == 'FAIL' else 'WARN'
    colr = {'FAIL': COL['red'], 'WARN': '#d9822b'}
    for f in figs:
        x, y = P(f['loc'][0], f['loc'][1]); fv = facing(f['rz'])
        st = stat.get(f['name'])
        c = colr.get(st, GOLD if f['name'].startswith('kohen') else '#f8f4ea')
        L = 11; tip = (x + fv[0] * L, y - fv[1] * L); bl = (x - fv[0] * 4 + fv[1] * 5.5, y + fv[1] * 4 + fv[0] * 5.5); br = (x - fv[0] * 4 - fv[1] * 5.5, y + fv[1] * 4 - fv[0] * 5.5)
        sv.add('<g data-fig="%s">' % esc(f['name'])); sv.poly([tip, bl, br], c, INK, 1.2); sv.add('</g>')
        if st:
            sv.add('<circle cx="%.1f" cy="%.1f" r="17" fill="none" stroke="%s" stroke-width="2.5"/>' % (x, y, colr[st]))
            sv.add('<text x="%.1f" y="%.1f" font-size="13" fill="%s" font-weight="bold" direction="ltr" font-family="DejaVu Sans">%s</text>' % (
                x - 18, y + 32, colr[st], esc(f['name'].replace('kohen_', ''))))
    # תקריב הדוכן: בן ארזא והחצוצרות
    ba = next((f for f in figs if kind(f) == 'tziltzal'), None)
    if ba:
        zx, zy, zw, zh = 1100, 668, 780, 340; zs = 40.0
        sv.rect(zx, zy, zw, zh, fill=COL['paper'], stroke=INK, sw=1.5)
        sv.text(zx + zw, zy - 14, 'תקריב הדוכן: "באו ועמדו אצל בן ארזא, אחד מימינו ואחד משמאלו" (תמיד ז,ג)', 19, INK, 'right', 'bold')
        cxz, cyz = zx + zw * 0.42, zy + zh / 2
        def Z(px, py): return cxz - (py - ba['loc'][1]) * zs, cyz - (px - ba['loc'][0]) * zs   # מסובב: מזרח למעלה, צפון משמאל
        for f in figs:
            dxy = (f['loc'][1] - ba['loc'][1], f['loc'][0] - ba['loc'][0])
            if abs(dxy[0]) > 8.5 or abs(dxy[1]) > 3.6: continue
            x, y = Z(f['loc'][0], f['loc'][1]); fv = facing(f['rz']); k = kind(f)
            c = GOLD if k == 'chatzotzra' else COL['bronze'] if k == 'tziltzal' else '#f8f4ea'
            sx, sy = -fv[1], -fv[0]           # כיוון הפנים במסך המסובב
            L = 18; tip = (x + sx * L, y + sy * L); bl = (x - sx * 7 - sy * 9, y - sy * 7 + sx * 9); br = (x - sx * 7 + sy * 9, y - sy * 7 - sx * 9)
            sv.poly([tip, bl, br], c, INK, 1.5)
            if k in ('chatzotzra', 'tziltzal'):
                lab = 'בן ארזא – צלצל' if k == 'tziltzal' else ('מימינו' if local(ba, f['loc'])[1] > 0 else 'משמאלו')
                ly = y - 36 if k != 'tziltzal' else y - 70
                if k == 'tziltzal': sv.line(x, y - 22, x, ly + 6, INK, 1.2)
                sv.text(x, ly, lab, 16, INK, 'middle', 'bold')
        sv.text(zx + zw - 16, zy + 30, 'מזרח ↑ (פני בן ארזא ל%s)' % dirname(facing(ba['rz'])), 16, INK, 'right', 'bold')
        sv.text(zx + 16, zy + zh / 2, 'צפון', 16, INK, 'left', 'bold'); sv.text(zx + zw - 16, zy + zh / 2, 'דרום', 16, INK, 'right', 'bold')
        sv.text(zx + zw / 2, zy + zh - 14, 'למעלה – החצוצרות, בן ארזא והמנגנים (x=%.2f); באמצע – שנים עשר הלויים השרים; למטה – כהן בעזרה שפניו למזבח' % ba['loc'][0], 15, COL['grey'], 'middle')
    # שושנת רוחות
    rx, ry = 85, 1000
    sv.line(rx, ry - 36, rx, ry + 36, INK, 2); sv.line(rx - 36, ry, rx + 36, ry, INK, 2)
    for t, x, y in [('צפון', rx, ry - 44), ('דרום', rx, ry + 58), ('מזרח', rx + 64, ry + 6), ('מערב', rx - 64, ry + 6)]: sv.text(x, y, t, 15, INK, 'middle', 'bold')
    # לוח הבדיקות
    xr = W - 36; y = 190
    sv.text(xr, y, 'הבדיקות', 30, INK, 'right', 'bold'); y += 40
    summary = [r for r in res if not r.get('figure') or r['id'] in ('F5',)]
    y = legend_checks(sv, summary, xr, y, 840, size=15)
    y += 14
    sv.text(xr, y, 'ממצאים לדמויות', 22, INK, 'right', 'bold'); y += 30
    y = legend_checks(sv, [r for r in res if r.get('figure') and r['status'] in ('FAIL', 'WARN') and r['id'] != 'F5'][:5], xr, y, 840, size=14)
    sv.text(W / 2, H - 20, 'זהב – כהן · לבן – לוי · כתום – לבדיקה · אדום – טעות · כלי: tools/figure_census.py · תחנות: data/figure_stations.json · המודל לקריאה בלבד', 17, COL['grey'], 'middle')
    sv.save(out_svg, None)
    return open(out_svg, encoding='utf-8').read()


def run(data, table=None, reg=None):
    reg = reg or dc.load_registry()
    stations = {s['key']: s['pos'] for s in json.load(open(os.path.join(ROOT, 'data', 'avoda_path.json'), encoding='utf-8'))['stations'] if s.get('pos')}
    table = table if table is not None else load_table()
    return checks(data, stations, table, reg)


def main(a):
    def arg(k, d=None): return a[a.index(k) + 1] if k in a else d
    out = arg('--out', os.path.join(ROOT, 'work', 'figure_census')); os.makedirs(out, exist_ok=True)
    if arg('--figures'): data = json.load(open(arg('--figures'), encoding='utf-8'))
    else: data = gather_bpy(arg('--blend', os.path.join(ROOT, 'work', 'model.blend')))
    if arg('--dump-figures'): json.dump(data, open(arg('--dump-figures'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    table = load_table(arg('--table', TABLE))
    res, sta = run(data, table)
    ver = open(os.path.join(ROOT, 'models', 'VERSION')).read().strip() if os.path.exists(os.path.join(ROOT, 'models', 'VERSION')) else '?'
    json.dump(table_out(data['figures'], sta, table), open(os.path.join(out, 'figure_stations.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    figrows = [dict(name=f['name'], col=f['col'], pos=f['loc'], facing=dirname(facing(f['rz'])), rz=f['rz'], station=sta[f['name']][0], via=sta[f['name']][1]) for f in data['figures']]
    json.dump(dict(tool='figure_census', model=ver, checks=res, figures=figrows), open(os.path.join(out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if '--no-png' not in a:
        from drawlib import to_png
        svg_p = os.path.join(out, 'census.svg'); draw(data, res, sta, ver, svg_p); to_png(svg_p, os.path.join(out, 'census.png'))
    for r in res:
        if r['status'] != 'PASS' or not r.get('figure'): print(r['status'], r['id'], r['name'], '|', r['detail'][:150], '|', r['source'])
    fails = sum(r['status'] == 'FAIL' for r in res)
    print('FAIL:', fails, '→', out)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
