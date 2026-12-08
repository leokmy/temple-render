#!/usr/bin/env python3
# sightline_mishcha.py – T-209: קו הראייה מראש הר המשחה אל פתח ההיכל, נמדד בקרניים מן המודל (הממציא, 8.12.2026).
#
# המקור: מידות ב,ד – "כל הכתלים שהיו שם היו גבוהים חוץ מכותל המזרחי, שהכהן השורף את הפרה עומד בראש הר המשחה
#   ומתכון ורואה בפתחו של היכל בשעת הזאת הדם" (במודל ובסרט – בלי דם; החלטת מיכאל). ההזאה כנגד פתח ההיכל – במדבר יט,ד;
#   רמב"ם פרה אדומה ג–ד; יומא טז,א (הסוגיה על המשנה). פתח ההיכל 20 × 10 – מידות ד,א.
#
# מה הכלי עושה (המודל נפתח לקריאה בלבד – אין save):
#  1. פרופיל הקרקע (ground_terrain) לאורך ציר הבית מזרחה; "ראש הר המשחה" = הנקודה הגבוהה ביותר בציר ממזרח לכותל המזרחי.
#     המיקום והגובה הם של פני השטח במודל – הנחת מודל (המשנה אומרת רק "בראש הר המשחה"). עין הכהן: 3.5 אמות (החלטת מיכאל) פחות 0.25.
#  2. רשת 11×21 נקודות מטרה במישור פתח ההיכל (חצי אמה פנימה מפני הכותל) – מכל אחת קרן אל עין הכהן; נרשם החוסם הראשון.
#  3. "מה אילו": אותה רשת כשמדלגים על קבוצת חוסמים (הכותל המזרחי, שער עזרת נשים, שער ניקנור, המזבח, האולם) – כדי לבודד
#     איזו חסימה נובעת ממה. לכל חוסם מצוין אם גובהו ממקור (מידות/רמב"ם) או מידת מודל.
#  4. סריקת גובה העין: מאיזה גובה (מעל ראש ההר) נפתח קו כלשהו, ובאיזה נפתח כל הפתח.
#  5. חתך אורך (SVG + PNG): לוח א בקנה מידה אחיד מן ההיכל עד ההר; לוח ב – הבית בהגדלת גובה ×3, עם קווי הראייה והחוסמים.
#  6. דוח JSON.
#
# שימוש:
#   python3 -I tools/sightline_mishcha.py --blend work/model.blend --out work/inventor/T-209_sightline_mishcha --json X.json
#          [--eye 3.25] [--x-stand X] (ברירת מחדל: ראש ההר בציר)
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import Catalog, Checks, SVG, COL, f2, open_model, model_version, argv_get, ROOT

a = sys.argv[1:]
OUT = argv_get(a, '--out', os.path.join(ROOT, 'work', 'inventor', 'T-209_sightline_mishcha'))
JS = argv_get(a, '--json')
EYE = float(argv_get(a, '--eye', '3.25'))
CAT = Catalog(argv_get(a, '--catalog'))
M, MODE = open_model(argv_get(a, '--blend', os.path.join(ROOT, 'work', 'model.blend')))
if MODE != 'model':
    sys.exit('נדרש --blend (הכלי מודד בקרניים)')
V = M.V; sc, dg, bpy = M.sc, M.dg, M.bpy

# עצמים שאינם חוסמים קו ראייה: אנשים, כלים קטנים, אש ועשן, חלקיקים, פרוכות (בתוך ההיכל – מאחורי המטרה)
SKIP = ('body_', 'ketonet', 'avnet', 'migbaat', 'hair_', 'eye_', 'log', 'smoke', 'part_', 'part__', 'fire', 't164', 't166', 'archived',
        'tapuach', 'rf_cam')
# קבוצות חוסמים: (מפתח, שם, קידומות, מקור הגובה)
GROUPS = [
    ('east_wall', 'הכותל המזרחי ושער שושן', ('hbwall', 'shushan', 'stav'),
     'מידות ב,ד: "נמוך" – בלי מספר. 22 (M006) ומעקה/סטיו – מידת מודל'),
    ('en_gate', 'שער עזרת נשים (המזרחי)', ('engate', 'en__', 'gizuztra', 'chel'),
     'פתח 20×10 – מידות ב,ג (M005); בניין השער מעל המשקוף וכתלי העזרה – מידת מודל'),
    ('nikanor', 'שער ניקנור', ('nikanor', 'maalot15', 'ezratIsr', 'azara', 'g-'),
     'פתח 20×10 – מידות ב,ג (M013), מפתן 13.5 (M011); מעל המשקוף – מידת מודל'),
    ('altar', 'המזבח', ('mizbeach', 'kranot', 'yesod', 'sikra', 'kevesh', 'shitin'),
     'גובה 58 טפחים מעל 16 – רמב"ם בית הבחירה ב,ה–ו (M030, M020); מקומו בציר – רמב"ם ה,טו (M123)'),
    ('ulam', 'האולם, מעלותיו ופתחו', ('ulam', 'maalotUlam', 'malterah', 'gefen', 'ezratKohanim', 'duchan'),
     'פתח האולם 40×20 – מידות ג,ז (M043)'),
    ('heichal', 'פתח ההיכל (מזוזות ומשקוף)', ('heichal', 'bayit'), 'פתח ההיכל 20×10 – מידות ד,א'),
    ('terrain', 'פני השטח (הקדרון והמדרון)', ('ground', 'har__'), 'פני שטח – הנחת מודל'),
    ('city', 'העיר והעצים', ('city', 'etz', 'tree'), 'הנחת מודל'),
]
def group_of(name):
    for k, nm, pre, src in GROUPS:
        if name.startswith(pre): return k
    return 'other'
GNAME = {k: nm for k, nm, _, _ in GROUPS}; GNAME['other'] = 'אחר'
GSRC = {k: s for k, _, _, s in GROUPS}

def first_block(o, t, skip_groups=()):
    """קרן מ-o אל t. מחזיר (קבוצה, שם, נקודה) של החוסם הראשון, או None אם הקו פנוי."""
    o = V(o); t = V(t); d = (t - o); L = d.length; d.normalize(); p = o; run = 0.0
    for _ in range(80):
        ok, loc, n, i, ob, m = sc.ray_cast(dg, p, d, distance=max(L - run - 1e-3, 1e-4))
        if not ok: return None
        run = (loc - o).length
        if not ob.hide_render and not ob.name.startswith(SKIP):
            g = group_of(ob.name)
            if g not in skip_groups: return (g, ob.name, tuple(round(c, 2) for c in loc))
        p = loc + d * 1e-4
    return None

def ground_z(x, y):
    p = V((x, y, 600)); d = V((0, 0, -1))
    for _ in range(30):
        ok, loc, n, i, ob, m = sc.ray_cast(dg, p, d)
        if not ok: return None
        if ob.name.startswith('ground'): return loc.z
        p = loc + d * 1e-3
    return None

# ---------------- גיאומטריה מן הקטלוג ומן המודל ----------------
YC = CAT.v('M060') + CAT.v('M054') / 2                 # ציר הבית
X_W = CAT.v('M057'); X_HE = X_W + CAT.v('M053')        # פני ההיכל המזרחיים מבפנים
FL = CAT.v('M042')
hds = [M.box(o.name) for o in bpy.data.objects if o.name.startswith('heichalDoor__') and not o.hide_render]
X_DOOR = max(b[1][0] for b in hds if b) if any(hds) else X_HE + 6   # פני כותל ההיכל ממזרח (מישור הפתח)
X_T = X_DOOR - 0.5                                     # המטרה: חצי אמה בתוך עובי הפתח
OP_W, OP_H = 10.0, 20.0                                # מידות ד,א
hb = M.box('hbwall__m_ffffff_0.00_0.90_tex') or M.box(M.find('hbwall__') or '')
X_EW = hb[1][0] if hb else 250

# 1. פרופיל הקרקע וראש ההר
prof = []
for k in range(0, 1201):
    x = X_EW + 5 + k * 4.0
    z = ground_z(x, YC)
    if z is not None: prof.append((x, z))
x_peak, z_peak = max(prof, key=lambda p: p[1])
kidron = min((p for p in prof if p[0] < x_peak), key=lambda p: p[1])

# 2. הרשת על פתח ההיכל
NY, NZ = 11, 21
grid = [(X_T, YC - OP_W / 2 + OP_W * i / (NY - 1), FL + OP_H * j / (NZ - 1)) for j in range(NZ) for i in range(NY)]
for k in range(len(grid)):        # מרחיקים את שורות הקצה חמישית אמה מן המזוזות/המשקוף/המפתן
    x, y, z = grid[k]
    grid[k] = (x, min(max(y, YC - OP_W / 2 + 0.2), YC + OP_W / 2 - 0.2), min(max(z, FL + 0.2), FL + OP_H - 0.2))
def scan(eye, skip=()):
    res = [first_block(eye, t, skip) for t in grid]
    vis = sum(1 for r in res if r is None)
    by = {}
    for r in res:
        if r: by[r[0]] = by.get(r[0], 0) + 1
    return res, vis, by
# 2א. "ומתכון": סריקת נקודות העמידה במדרון המערבי של ההר, מן הקדרון עד הראש – מאיזו נקודה נראה הפתח
center = (X_T, YC, FL + OP_H / 2)
stand_scan = []
for x, z in prof:
    if kidron[0] <= x <= x_peak + 1e-6 and int(round(x - kidron[0])) % 12 == 0:
        _, v, by = scan((x, YC, z + EYE)); _, vc, _ = scan((x, YC, z + EYE), ('city',)) if by.get('city') else (None, v, None)
        stand_scan.append(dict(x=round(x, 1), ground=round(z, 2), visible=v, blockers=by, visible_without_city=vc))
_, v_peak, by_peak = scan((x_peak, YC, z_peak + EYE))
_, v_peak_nc, by_peak_nc = scan((x_peak, YC, z_peak + EYE), ('city',))
vis_st = [r for r in stand_scan if r['visible'] > 0]
best = max(vis_st, key=lambda r: (r['ground'], r['visible'])) if vis_st else None
X_ST = float(argv_get(a, '--x-stand', best['x'] if best else x_peak))
Z_GR = ground_z(X_ST, YC)
EYE_P = (X_ST, YC, Z_GR + EYE)
base, vis0, by0 = scan(EYE_P)
first_hit = {}
for r in base:
    if r and r[0] not in first_hit: first_hit[r[0]] = r

# 3. "מה אילו"
WHATIF = [('בלי הכותל המזרחי', ('east_wall',)), ('בלי שער עזרת נשים', ('en_gate',)), ('בלי שער ניקנור', ('nikanor',)),
          ('בלי המזבח', ('altar',)), ('בלי שני השערים', ('en_gate', 'nikanor')),
          ('בלי השערים והמזבח', ('en_gate', 'nikanor', 'altar')),
          ('בלי הכותל, השערים והמזבח', ('east_wall', 'en_gate', 'nikanor', 'altar'))]
whatif = []
for lab, sk in WHATIF:
    _, v, by = scan(EYE_P, sk)
    whatif.append(dict(label=lab, skip=list(sk), visible=v, blockers=by))

# 4. סריקת גובה העין מעל ראש ההר (קרן אחת למרכז הפתח, ואחר כך כל הרשת)
def frac(eyez):
    _, v, by = scan((x_peak, YC, eyez)); return v, by
hsweep = []
for dh in [0, 5, 10, 15, 20, 30, 40, 60, 100, 200]:
    v, by = frac(z_peak + EYE + dh); hsweep.append(dict(above_eye=dh, eye_z=round(Z_GR + EYE + dh, 1), visible=v, blockers=by))

# החלון האנכי בציר: לכל שיפוע – האם הקרן מן מרכז הפתח (בגובה z) עוברת מזרחה עד מעבר לכותל המזרחי
win = []
for j in range(NZ):
    z0 = grid[j * NY + NY // 2][2]
    ok_s = []
    for si in range(0, 241):
        s = -0.03 + si * 0.0005
        far = (X_EW + 30, YC, z0 + s * (X_EW + 30 - X_T))
        if first_block((X_T, YC, z0), far) is None: ok_s.append(s)
    win.append(dict(z=round(z0, 2), slopes=[round(min(ok_s), 4), round(max(ok_s), 4)] if ok_s else None))
need_slope = (EYE_P[2] - (FL + OP_H / 2)) / (X_ST - X_T)
open_rows = [w for w in win if w['slopes']]
s_max = max((w['slopes'][1] for w in open_rows), default=None)
z_need_peak = None if s_max is None else max((w['z'] + w['slopes'][1] * (X_ST - X_T)) for w in open_rows)

# ---------------- בדיקות / דוח ----------------
C = Checks('sightline_mishcha')
N = len(grid)
C.flag('S1', 'ראש הר המשחה במודל (בציר הבית)', True, 'x=%s, גובה הקרקע %s, עין %s; מרחק מפתח ההיכל %s אמה; הקדרון %s ב-x=%s' % (
    f2(X_ST), f2(Z_GR), f2(EYE_P[2]), f2(X_ST - X_T), f2(kidron[1]), f2(kidron[0])), None,
    'מידות ב,ד ("בראש הר המשחה"); הגובה והמרחק – הנחת מודל (פני השטח ground_terrain)', status='INFO')
C.flag('S2a', 'מן הנקודה הגבוהה ביותר עצמה', v_peak > 0, '%d/%d נראות מ-x=%s (גובה %s); חוסמים: %s' % (v_peak, N, f2(x_peak), f2(z_peak),
       ', '.join('%s %d' % (GNAME[k], v) for k, v in by_peak.items()) or '—'), None, 'הנחת מודל: צורת פסגת ההר', status='INFO')
nc = [r for r in stand_scan if r['visible'] == 0 and r['visible_without_city']]
C.flag('S2c', 'נקודות שבהן רק בתי העיר/העצים (הנחת מודל) חוסמים', True, '%d נקודות עמידה (x=%s); מן הפסגה בלי העיר: %d/%d, נותרו %s' % (
    len(nc), ', '.join(f2(r['x']) for r in nc[:8]) + ('…' if len(nc) > 8 else ''), v_peak_nc, N,
    ', '.join('%s %d' % (GNAME[k], v) for k, v in by_peak_nc.items()) or '—'), None, 'הנחת מודל (city)', status='INFO')
C.flag('S2b', '"ומתכון" – נקודות העמידה במדרון שמהן הפתח נראה', bool(vis_st), (
    'נראה מ-x=%s עד x=%s (גובה קרקע %s–%s); נבחרה הגבוהה: x=%s' % (f2(min(r['x'] for r in vis_st)), f2(max(r['x'] for r in vis_st)),
    f2(min(r['ground'] for r in vis_st)), f2(max(r['ground'] for r in vis_st)), f2(best['x']))) if vis_st else 'משום נקודה בציר',
    None, 'מידות ב,ד ("ומתכון ורואה")', status='PASS' if vis_st else 'WARN')
C.flag('S2', 'פתח ההיכל נראה מנקודת העמידה', vis0 > 0, '%d מתוך %d נקודות בפתח נראות; חוסמים: %s' % (
    vis0, N, ', '.join('%s %d' % (GNAME[k], v) for k, v in sorted(by0.items(), key=lambda kv: -kv[1])) or '—'), None,
    'מידות ב,ד; פתח 20×10 – מידות ד,א', status='PASS' if vis0 > 0 else 'WARN')
for w in whatif:
    C.flag('S3', 'מה אילו – ' + w['label'], w['visible'] > 0, '%d/%d נראות; נותרו: %s' % (w['visible'], N,
           ', '.join('%s %d' % (GNAME[k], v) for k, v in w['blockers'].items()) or '—'), None, 'ניסוי מחשבתי במודל', status='INFO')
C.flag('S4', 'החלון האנכי של הפתח מזרחה (בציר)', bool(open_rows), (
    'שיפוע מרבי שעובר את כל החוסמים: 1:%d (%s אמה לכל 100); הקו הזה מגיע לראש ההר בגובה %s – וראש ההר במודל %s. השיפוע הנדרש מן ההר: 1:%d' % (
        round(1 / s_max) if s_max and s_max > 0 else 0, f2(s_max * 100), f2(z_need_peak), f2(EYE_P[2]),
        round(1 / need_slope) if need_slope > 0 else 0)) if open_rows else 'אין שורה פתוחה', None, 'מידות ב,ד; ד,א', status='INFO')
lim_first = next((h for h in hsweep if h['visible'] > 0), None)
C.flag('S5', 'סריקת גובה העין', bool(lim_first), ('מן הנקודה הגבוהה עצמה: הפתח מתחיל להיראות כשהעין %s אמה מעל הקרקע+עין' % f2(lim_first['above_eye'])) if lim_first
       else 'גם 400 אמה מעל ההר – הפתח חסום', None, 'ניסוי מחשבתי', status='INFO')

# ---------------- ציור ----------------
W, H = 1920, 1440
S = SVG(W, H)
S.rect(0, 0, W, 104, COL['paper'])
S.text(W - 50, 62, 'קו הראייה מראש הר המשחה אל פתח ההיכל', 46, anchor='right', weight='bold', title=True)
S.text(W - 50, 92, 'מידות ב,ד · חתך אורך בציר הבית (y=%s), מבט צפונה: מזרח מימין · נמדד בקרניים מן המודל %s · באמות · בלי דם' % (
    f2(YC), model_version()), 17, anchor='right')

SOLID = ('mizbeach', 'yesod', 'kranot', 'kevesh', 'chel', 'en__', 'har__', 'maalot', 'ezrat', 'ulamFloor', 'duchan', 'sikra')
_ZM = {}
def zmin(nm):
    if nm not in _ZM: _ZM[nm] = M.box(nm)[0][2]
    return _ZM[nm]
def columns(x0, x1, step, zmax=130):
    """עמודות אנכיות לאורך הציר: מקטעים מוצקים (z_bottom, z_top, קבוצה) – לציור החתך."""
    out = []
    n = int((x1 - x0) / step)
    for k in range(n + 1):
        x = x0 + k * step; p = V((x, YC, zmax)); d = V((0, 0, -1)); inside = {}; segs = []; done = set()
        for _ in range(80):   # זוגיות לכל עצם: כניסה/יציאה מתחלפות (לא תלוי בכיוון הנורמלים)
            ok, loc, nn, i, ob, m = sc.ray_cast(dg, p, d)
            if not ok: break
            nm = ob.name
            if not ob.hide_render and not nm.startswith(SKIP) and not nm.startswith(('ground', 'city')):
                if nm.startswith(SOLID):       # גושים מלאים (רצפות, מזבח, מעלות): מן הפגיעה הראשונה עד תחתית העצם
                    if nm not in done: segs.append((zmin(nm), loc.z, group_of(nm))); done.add(nm)
                elif nm in inside: segs.append((loc.z, inside.pop(nm), group_of(nm)))
                else: inside[nm] = loc.z
            p = loc + d * 1e-3
        for nm, zt in inside.items(): segs.append((zt - 0.3, zt, group_of(nm)))
        out.append((x, segs))
    return out
GCOL = dict(east_wall=COL['stone'], en_gate='#c9b48a', nikanor=COL['bronze'], altar='#8f8473', ulam=COL['stone2'], heichal=COL['gold2'],
            other='#cfc4ad', terrain='#a7b07a', city='#bfae90')

# לוח א – קנה מידה אחיד
XA0, XA1 = X_W - 30, max(X_ST + 120, x_peak + 120)
ZA0, ZA1 = min(kidron[1], -30) - 10, max(z_peak, 120) + 40
ka = min((W - 100) / (XA1 - XA0), 330 / (ZA1 - ZA0))
ya_bot = 470
def A(x, z): return (W - 50 - (XA1 - x) * ka, ya_bot - (z - ZA0) * ka)
for r in stand_scan:
    S.circle(*A(r['x'], r['ground']), 2.5, COL['green'] if r['visible'] else COL['red'])
S.text(W - 50, 136, 'א. בקנה מידה אחיד – מן ההיכל עד ראש הר המשחה (%s אמה)' % f2(X_ST - X_T), 22, anchor='right', weight='bold')
pts = [A(prof[0][0], ZA0)] + [A(x, z) for x, z in prof if x <= XA1] + [A(min(prof[-1][0], XA1), ZA0)]
S.poly(pts, GCOL['terrain'], COL['ink'], 1)
for x, segs in columns(X_W - 5, X_EW + 6, 2.0):
    for z0, z1, g in segs:
        if z1 - z0 > 0.05: S.rect(A(x - 1, z1)[0], A(x, z1)[1], 2 * ka + 0.4, (z1 - z0) * ka, GCOL.get(g, GCOL['other']))
for k, r in enumerate(base):
    if k % 3: continue
    t = grid[k]
    S.line(*A(EYE_P[0], EYE_P[2]), *A(t[0], t[2]), COL['green'] if r is None else COL['red'], 0.6, None if r is None else '4,4')
S.circle(*A(EYE_P[0], EYE_P[2]), 6, COL['blue'], COL['ink'])
S.text(A(EYE_P[0], EYE_P[2])[0], A(EYE_P[0], EYE_P[2])[1] - 14, 'הכהן בראש הר המשחה, x=%s (עין %s)' % (f2(EYE_P[0]), f2(EYE_P[2])), 16, COL['blue'], 'middle', 'bold')
S.text(*A(kidron[0], kidron[1] - 8), 'נחל קדרון %s' % f2(kidron[1]), 14, anchor='middle')
S.text(*A(X_W + 10, 75), 'ההיכל', 16, anchor='middle', weight='bold')
for z in (0, 50, 100):
    S.line(A(XA0, z)[0] - 8, A(0, z)[1], A(XA0, z)[0], A(0, z)[1], COL['ink'], 1); S.text(A(XA0, z)[0] - 10, A(0, z)[1] + 5, '%d' % z, 13, anchor='left')

# לוח ב – הבית, גובה ×3
XB0, XB1 = X_DOOR - 8, X_EW + 12
kx = (W - 100) / (XB1 - XB0); kz = kx * 2
ZB0, ZB1 = -2, 47
yb_bot = 520 + (ZB1 - ZB0) * kz + 30
def B(x, z): return (W - 50 - (XB1 - x) * kx, yb_bot - (z - ZB0) * kz)
S.text(W - 50, 540, 'ב. בתוך הר הבית – הגובה מוגדל פי 2; ירוק = קו פנוי, אדום = חסום (קרניים מנקודות בפתח אל עין הכהן)', 20, anchor='right', weight='bold')
for x, segs in columns(XB0, XB1, 0.5, 60):
    for z0, z1, g in segs:
        z0c, z1c = max(z0, ZB0), min(z1, ZB1)
        if z1c - z0c > 0.02: S.rect(B(x - 0.25, z1c)[0], B(x, z1c)[1], 0.5 * kx + 0.3, (z1c - z0c) * kz, GCOL.get(g, GCOL['other']))
# פתח ההיכל
S.rect(B(X_DOOR - 6, FL + OP_H)[0], B(0, FL + OP_H)[1], 6 * kx, OP_H * kz, 'none', COL['gold'], 2.5, '6,3')
def zline(x0, z0, x1, z1):   # קו ישר בחתך – מגביל לטווח הלוח (מזרחה ולמעלה)
    for lim_x in (XB1, x0 + (ZB1 - z0) * (x1 - x0) / (z1 - z0) if z1 > ZB1 else XB1):
        if x1 > lim_x: z1 = z0 + (z1 - z0) * (lim_x - x0) / (x1 - x0); x1 = lim_x
    return B(x0, z0) + B(x1, z1)
mid = [k for k in range(len(grid)) if abs(grid[k][1] - YC) < 0.6]
for k in mid:
    t = grid[k]; r = base[k]
    if r is None:
        S.line(*zline(t[0], t[2], EYE_P[0], EYE_P[2]), COL['green'], 1.2)
    else:
        hx, hz = r[2][0], r[2][2]
        S.line(*B(t[0], t[2]), *B(min(hx, XB1), hz), COL['red'], 1.0, '5,3'); S.circle(*B(min(hx, XB1), hz), 3, COL['red'])
# החלון: הקו התלול ביותר שעובר
if open_rows:
    w = max(open_rows, key=lambda w: w['z'] + w['slopes'][1] * (X_ST - X_T))
    S.line(*zline(X_T, w['z'], X_ST, w['z'] + w['slopes'][1] * (X_ST - X_T)), COL['blue'], 2, '10,4')
    S.text(B(X_EW - 120, 0)[0], B(0, 44)[1], 'כחול: הקו התלול ביותר שעובר בין כל החוסמים (1:%d) – מגיע לראש ההר בגובה %s; ההר %s' % (
        round(1 / w['slopes'][1]) if w['slopes'][1] > 0 else 0, f2(z_need_peak), f2(EYE_P[2])), 15, COL['blue'], 'middle', 'bold')
labs = [(X_DOOR - 3, FL + OP_H + 2, 'פתח ההיכל 20×10'), (X_DOOR + 12, 30, 'האולם'), (-71, 28, 'המזבח'), (-30.5, 36, 'שער ניקנור'),
        (109.5, 33, 'שער עזרת נשים'), (X_EW - 2.5, 28, 'הכותל המזרחי %s' % f2(CAT.v('M006')))]
for x, z, s in labs:
    if XB0 < x < XB1: S.text(*B(x, z), s, 15, anchor='middle', weight='bold')
for z in (0, 6, 13.5, 16, 22, 42):
    S.line(B(XB0, z)[0] - 8, B(0, z)[1], B(XB0, z)[0], B(0, z)[1], COL['ink'], 1); S.text(B(XB0, z)[0] - 10, B(0, z)[1] + 5, f2(z), 13, anchor='left')
for xx in range(int(XB0 // 50 * 50) + 50, int(XB1) + 1, 50):
    S.line(B(xx, ZB0)[0], yb_bot + 4, B(xx, ZB0)[0], yb_bot + 12, COL['ink'], 1); S.text(B(xx, ZB0)[0], yb_bot + 28, '%d' % xx, 12, anchor='middle')

# לוח ג – הדוח
y0 = yb_bot + 50
S.rect(40, y0, W - 80, H - y0 - 20, COL['paper'])
lines = [('S2', next(c for c in C.items if c['id'] == 'S2'))]
yy = y0 + 32
S.text(W - 60, yy, 'פתח ההיכל מראש ההר: %d מתוך %d נקודות נראות. חוסם ראשון: %s' % (vis0, N, ', '.join('%s (%d)' % (GNAME[k], v)
       for k, v in sorted(by0.items(), key=lambda kv: -kv[1])) or 'אין'), 20, COL['green'] if vis0 else COL['red'], 'right', 'bold')
yy += 30
for w in whatif:
    S.text(W - 60, yy, '%s: %d/%d נראות%s' % (w['label'], w['visible'], N, ('; נשארו: ' + ', '.join('%s %d' % (GNAME[k], v) for k, v in w['blockers'].items()))
           if w['blockers'] else ''), 15, anchor='right'); yy += 22
yy += 4
src_blk = [k for k in by0 if k in ('east_wall', 'en_gate', 'nikanor', 'altar')]
S.text(W - 60, yy, 'מסקנה: %s' % ('הקו פנוי לגמרי' if not by0 else 'החוסמים: ' + ', '.join('%s – %s' % (GNAME[k], GSRC.get(k, '')) for k in by0)), 15,
       COL['blue'], 'right', 'bold'); yy += 24
S.text(W - 60, yy, 'מן הפסגה עצמה (x=%s), עין מוגבהת ← נקודות נראות: ' % f2(x_peak) + '' + ' · '.join('+%s: %d' % (f2(h['above_eye']), h['visible']) for h in hsweep), 15, anchor='right')
yy += 26
for k in ('east_wall', 'en_gate', 'nikanor', 'altar'):
    S.text(W - 60, yy, '%s – %s' % (GNAME[k], GSRC[k]), 14, COL['grey'], 'right'); yy += 20
S.text(W - 60, H - 8, 'tools/sightline_mishcha.py (T-209) · ראש ההר ומרחקו – פני השטח של המודל (הנחת מודל) · גופן: %s' % (
    'BA Vilna' if S.vilna else 'גופן מערכת (BA Vilna פרטי – לא במאגר)'), 13, COL['grey'], 'right')

png = S.save(OUT + '.svg', OUT + '.png')
C.printout()
rep = dict(tool='sightline_mishcha', task='T-209', model=model_version(), source='מידות ב,ד; ד,א; יומא טז,א', svg=OUT + '.svg', png=png,
           axis_y=YC, heichal_opening=dict(x_plane=X_DOOR, x_target=X_T, floor=FL, w=OP_W, h=OP_H),
           stand=dict(x=X_ST, ground=round(Z_GR, 2), eye=round(EYE_P[2], 2), eye_height=EYE, distance=round(X_ST - X_T, 1),
                      assumption='ראש ההר = הנקודה הגבוהה של ground_terrain בציר הבית – הנחת מודל'),
           terrain_profile=[(round(x, 1), round(z, 2)) for x, z in prof[::5]], kidron=[round(c, 1) for c in kidron],
           grid_points=N, visible=vis0, blockers=by0, first_hits={k: dict(object=v[1], at=v[2]) for k, v in first_hit.items()},
           peak=dict(x=round(x_peak, 1), ground=round(z_peak, 2), visible=v_peak, blockers=by_peak), stand_scan=stand_scan,
           whatif=whatif, eye_sweep=hsweep, window_axis=win, steepest_clear_slope=s_max, needed_slope=round(need_slope, 5),
           z_at_peak_of_steepest_clear=None if z_need_peak is None else round(z_need_peak, 2),
           group_sources=GSRC, summary=C.summary(), checks=C.items)
if JS: json.dump(rep, open(JS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('visible', vis0, '/', N, by0, '| whatif', [(w['label'], w['visible']) for w in whatif])
print('summary', rep['summary'], '| out', OUT + '.svg', png)
