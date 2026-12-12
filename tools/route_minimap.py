#!/usr/bin/env python3
# route_minimap.py – "מפת המסלול המונפשת": מפה קטנה בפינת הסרט שבה הכהן "הולך" בעזרה בזמן הקריינות (הממציא, סבב 9.12.2026 לילה ח).
#
# שלושה שלבים:
#  1. אפייה (bpy, קריאה בלבד): קרני ray_cast אנכיות כל חצי אמה מעל העזרה וההיכל → תמונת-על אמיתית של המודל
#     (צבע מתוך שם החומר "__m_RRGGBB_", הצללה לפי גובה) + מפת מכשולים להליכה. בהיכל ובאולם – חתך מתחת לתקרה.
#     נשמר ב-work/route_minimap/grid.npz; ריצה בלי --blend משתמשת במטמון.
#  2. מסלול: בין כל שתי תחנות (data/avoda_path.json) – חיפוש A* על רצפת העזרה סביב המזבח, הכבש והבניין, ואז:
#     • אל ראש המזבח – רק דרך הכבש (שמות כ,כג; מידות ג,ג): עולה בחציו המזרחי ויורד בחציו המערבי – "עולה בימין… ויורד בשמאל" (M037, זבחים ו,ג);
#     • אל ההיכל – רק דרך פתח האולם (20, M132) ושער ההיכל, ולא לפני תחנת פתיחת השער (תמיד ג,ז); אף נקודה אינה בקודש הקדשים.
#     הזמנים – מתסריט הצילום (data/tamid_film_plan.json), או `--timing suggested` – לפי זמני המסך שהציע narration_sync.
#  3. פלט: פריימים שקופים (PNG) + webm עם ערוץ שקיפות לשילוב באנימטיק, `--composite in.mp4 --composite-out out.mp4`,
#     גיליון תחנות (sheet.png), `data/route_track_tamid.json` (למפה בסיור בדפדפן – `--publish`) ודוח בדיקות.
#
# בדיקות (קוד יציאה 1 על FAIL): R1 סדר התחנות; R2 אין נקודה בקודש הקדשים; R3 אין כניסה להיכל לפני פתיחת השער;
# R4 עלייה למזבח רק בכבש, בימין, וירידה בשמאל; R5 ההליכה על הרצפה אינה חוצה מכשול; R6 תחנה בלי דימוי (הזריקה) – בלי סמן ובלי זמן;
# R7 כל תחנה מוצגת – הסמן מגיע אליה בתוך חלון הזמן שלה; R8 סנכרון קול-מפה (המפה מראה את התחנה של כל משפט קריינות כשהוא מתחיל – WARN);
# R9 הכניסה לאולם בתוך רוחב פתחו (M132). בהיכל – סמן "מקום" בלי דמות.
#
# שימוש:
#   python3 -I tools/route_minimap.py --blend work/model.blend            # אפייה + מסלול + פריימים + webm + גיליון
#   python3 -I tools/route_minimap.py --check                              # בדיקות בלבד (מן המטמון)
#   python3 -I tools/route_minimap.py --composite work/animatic.mp4 --composite-out work/animatic_map.mp4 [--offset 0]
#   אפשרויות: --out DIR --fps 12 --panel 400 --fonts work/fonts --timing plan|suggested --publish --no-video
# גופן הכותרות: BA Vilna מתוך --fonts (פרטי – לא במאגר!), ריווח 0.2; בלעדיו – FreeSerif עם אזהרה.
import os, sys, json, math, heapq, re, glob, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[1:]
def arg(k, d=None): return a[a.index(k) + 1] if k in a else d
OUT = arg('--out', os.path.join(ROOT, 'work', 'route_minimap'))
PLAN = arg('--plan', os.path.join(ROOT, 'data', 'tamid_film_plan.json'))
PATH = arg('--path', os.path.join(ROOT, 'data', 'avoda_path.json'))
SCHED = arg('--schedule', os.path.join(ROOT, 'data', 'narration_schedule_tamid_v1.json'))
CATP = os.path.join(ROOT, 'data', 'measures.json')
FPS = float(arg('--fps', 12)); PANEL = int(arg('--panel', 400)); FONTS = arg('--fonts', os.path.join(ROOT, 'work', 'fonts'))
TIMING = arg('--timing', 'plan')
GRID = arg('--grid', os.path.join(ROOT, 'work', 'route_minimap', 'grid.npz'))
STEP = 0.5
X0, X1, Y0, Y1 = -232.0, -20.0, -42.0, 132.0          # מערב←מזרח, דרום←צפון (באמות; x מזרח +, y צפון +)

CAT = {m['id']: m for m in json.load(open(CATP, encoding='utf-8'))}
def mv(i): return float(CAT[i]['value_amot'])

# ---------------------------------------------------------------- 1. אפייה
FIG = re.compile(r'^(body_|ketonet|avnet|migbaat|mitznefet|hair_|eye_|kohen|levi|L_|K_|smoke|fire|part_|log|menorah_flames|rf_cam|archv|archived|city|har__|today|ground)')
def bake(blend):
    import numpy as np, bpy
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=blend)
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    def box(pre, contains=''):
        for o in sorted(bpy.data.objects, key=lambda o: o.name):
            if o.type == 'MESH' and not o.hide_render and o.name.startswith(pre) and contains in o.name:
                bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
                return [[min(v[i] for v in bb) for i in range(3)], [max(v[i] for v in bb) for i in range(3)]]
        return None
    B = dict(yesod=box('yesod__'), kevesh=box('kevesh__'), ulamFloor=box('ulamFloor'), heichal=box('heichal__m_ffffff'),
             ulam=box('ulam__m_ffffff'), maalot=box('maalotUlam__'), kiyor=box('kiyor__'), moked=box('moked__m_ffffff', '0.90'),
             gazit=box('gazit__m_ffffff'), ezratKohanim=box('ezratKohanim__'), ezratIsr=box('ezratIsr__'), duchan=box('duchan__'),
             menorah=box('menorah__'), mzahav=box('mzahav__'), shulchan=box('shulchan__'), mitbach=box('mitbach__'))
    nx, ny = int(round((X1 - X0) / STEP)), int(round((Y1 - Y0) / STEP))
    Z = np.full((ny, nx), -1.0, np.float32); C = np.zeros((ny, nx, 3), np.uint8); CUT = np.zeros((ny, nx), bool)
    ZT = np.full((ny, nx), -1.0, np.float32)
    down = Vector((0, 0, -1)); cache = {}
    def col(name):
        if name not in cache:
            m = re.search(r'__m_([0-9a-fA-F]{6})_', name)
            cache[name] = tuple(int(m.group(1)[i:i + 2], 16) for i in (0, 2, 4)) if m else (200, 190, 170)
        return cache[name]
    def first(o):
        for _ in range(30):
            ok, loc, n, i, ob, mtx = sc.ray_cast(dg, o, down)
            if not ok: return None
            if not ob.hide_render and not FIG.match(ob.name): return ob.name, loc.z
            o = loc + down * 1e-3
        return None
    hb, ub = B['heichal'], B['ulamFloor']
    def interior(x, y):
        return (hb and hb[0][0] <= x <= hb[1][0] and hb[0][1] <= y <= hb[1][1]) or (ub and ub[0][0] <= x <= ub[1][0] and ub[0][1] <= y <= ub[1][1])
    for j in range(ny):
        y = Y0 + (j + 0.5) * STEP
        for i in range(nx):
            x = X0 + (i + 0.5) * STEP
            h = first(Vector((x, y, 400.0)))
            if h: ZT[j, i] = h[1]
            if interior(x, y):          # חתך: מתחת לתקרת ההיכל/האולם (הרצפה 22, גובה פנים 40 – M055)
                h2 = first(Vector((x, y, 22.0 + 39.0)))
                if h2: h = h2; CUT[j, i] = True
            if h: Z[j, i] = h[1]; C[j, i] = col(h[0])
    os.makedirs(os.path.dirname(os.path.abspath(GRID)), exist_ok=True)
    np.savez_compressed(GRID, Z=Z, ZT=ZT, C=C, CUT=CUT, boxes=json.dumps(B), model=open(os.path.join(ROOT, 'models', 'VERSION')).read().strip())
    print('אפייה: %dx%d תאים → %s' % (nx, ny, GRID))

if '--blend' in a: bake(arg('--blend'))
import numpy as np
# T-1243 (הממציא, תחנה 6): קובץ האפייה נאפה מן המודל (--blend, bpy) ואינו במאגר. כשהוא חסר או פגום הכלי קרס ב-Traceback
# ולא כתב report.json לתיקיית ה---out – ומי שקרא את הדוח קיבל FileNotFoundError בלי הסבר. עכשיו: דוח עם R0=FAIL, הודעה ברורה, קוד 3.
# זו אינה הקלה: בלי קובץ אפייה שום בדיקת מסלול אינה רצה, והדוח אומר זאת במפורש (FAIL, לא PASS ולא דילוג שקט).
try:
    G = np.load(GRID, allow_pickle=False); _need = [G[k] for k in ('Z', 'ZT', 'C', 'CUT', 'boxes', 'model')]
except Exception as e:
    msg = 'קובץ האפייה %s: %s' % ('חסר' if not os.path.isfile(GRID) else 'אינו קריא (%s)' % type(e).__name__, GRID)
    how = 'לאפות: python3 -I tools/route_minimap.py --blend <model.blend> (bpy – סוכן א בלבד), או --grid <נתיב ל-grid.npz קיים>'
    print('FAIL  R0   %s\n           %s\n           בדיקות המסלול R1–R12 לא רצו.' % (msg, how))
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(tool='route_minimap', model=None, timing=TIMING, summary={'FAIL': 1}, not_run='R1–R12',
                   checks=[dict(id='R0', name='קובץ האפייה של המפה (grid.npz)', status='FAIL', detail=msg + ' – ' + how, source='טכני')]),
              open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(3)
Z, ZT, CMAP, CUT = G['Z'], G['ZT'], G['C'], G['CUT']; BX = json.loads(str(G['boxes'])); MODEL = str(G['model'])
NY, NX = Z.shape
def cell(x, y): return int((y - Y0) / STEP), int((x - X0) / STEP)
def world(j, i): return (X0 + (i + 0.5) * STEP, Y0 + (j + 0.5) * STEP)

# גאומטריה
HB, UB, YB, KB = BX['heichal'], BX['ulamFloor'], BX['yesod'], BX['kevesh']
HX0, HX1 = HB[0][0], HB[1][0]; DVIR_X1 = HX0 + 20.0                 # קודש הקדשים 20 אמה (מידות ד,ז)
AXIS_Y = (HB[0][1] + HB[1][1]) / 2.0
ULAM_E = UB[1][0]; ULAM_DOOR = mv('M132')                            # פתח האולם 20 (מידות ג,ז)
KX0, KX1, KY0, KY1 = KB[0][0], KB[1][0], KB[0][1], KB[1][1]
K_EAST = KX1 - (KX1 - KX0) / 4.0; K_WEST = KX0 + (KX1 - KX0) / 4.0  # חצי מזרחי / מערבי של הכבש
def in_dvir(x, y): return HX0 - 1 <= x <= DVIR_X1 and HB[0][1] - 1 <= y <= HB[1][1] + 1
def in_building(x, y):
    return (UB[0][0] <= x <= UB[1][0] + 0.01 and UB[0][1] <= y <= UB[1][1]) or (HX0 - 30 <= x <= HX1 and HB[0][1] - 25 <= y <= HB[1][1] + 25)

# מפת מכשולים להליכה על הרצפה: גבוה מ-23.5 (מעל הרצפה ומעלות האולם), המזבח והכבש, והבניין
BLOCK = (ZT > 23.5)
for b, m in ((YB, 1.0), (KB, 1.0)):
    j0, i0 = cell(b[0][0] - m, b[0][1] - m); j1, i1 = cell(b[1][0] + m, b[1][1] + m); BLOCK[max(j0, 0):j1 + 1, max(i0, 0):i1 + 1] = True
BLOCK |= (ZT < 0)
FREE = ~BLOCK

def free_pt(x, y):
    j, i = cell(x, y)
    return 0 <= j < NY and 0 <= i < NX and FREE[j, i]
def snap(x, y):
    j, i = cell(x, y)
    for r in range(0, 80):
        best = None
        for dj in range(-r, r + 1):
            for di in range(-r, r + 1):
                if max(abs(dj), abs(di)) != r: continue
                jj, ii = j + dj, i + di
                if 0 <= jj < NY and 0 <= ii < NX and FREE[jj, ii]:
                    d = dj * dj + di * di
                    if best is None or d < best[0]: best = (d, jj, ii)
        if best: return world(best[1], best[2])
    return (x, y)
def los(p, q):
    n = int(math.hypot(q[0] - p[0], q[1] - p[1]) / (STEP * 0.5)) + 1
    for k in range(n + 1):
        t = k / n
        if not free_pt(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t): return False
    return True
def astar(p, q):
    s, g = cell(*p), cell(*q)
    if s == g: return [p, q]
    openh = [(0, s)]; came = {s: None}; cost = {s: 0}
    nb = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
    while openh:
        _, c = heapq.heappop(openh)
        if c == g: break
        for dj, di, w in nb:
            n = (c[0] + dj, c[1] + di)
            if not (0 <= n[0] < NY and 0 <= n[1] < NX) or not FREE[n]: continue
            nc = cost[c] + w
            if nc < cost.get(n, 1e18):
                cost[n] = nc; came[n] = c
                heapq.heappush(openh, (nc + math.hypot(g[0] - n[0], g[1] - n[1]), n))
    if g not in came: return None
    cells = []; c = g
    while c: cells.append(c); c = came[c]
    pts = [p] + [world(*c) for c in reversed(cells[1:-1])] + [q]
    out = [pts[0]]; k = 0                                  # יישור (string pulling)
    while k < len(pts) - 1:
        m = len(pts) - 1
        while m > k + 1 and not los(pts[k], pts[m]): m -= 1
        out.append(pts[m]); k = m
    return out

# ---------------------------------------------------------------- 2. התחנות, הזמנים והמסלול
AP = json.load(open(PATH, encoding='utf-8')); STN = {s['n']: s for s in AP['stations']}
PL = json.load(open(PLAN, encoding='utf-8'))
SC = json.load(open(SCHED, encoding='utf-8')) if os.path.exists(SCHED) else None
WIN = {}                                                     # n -> [start, end, [rows]]
for r in PL['rows']:
    w = WIN.setdefault(r['station_n'], [r['start'], r['end'], []]); w[0] = min(w[0], r['start']); w[1] = max(w[1], r['end']); w[2].append(r)
if TIMING == 'suggested' and SC:
    sug = {x['station']: x['film_seconds_suggested'] for x in SC['suggested_timing']['stations']}
    t = 0.0
    for n in sorted(WIN):
        d0 = WIN[n][1] - WIN[n][0]; d = sug.get(n, d0); k = d / d0 if d0 else 1
        for r in WIN[n][2]: r['start'], r['end'] = t + (r['start'] - WIN[n][0]) * k, t + (r['end'] - WIN[n][0]) * k
        WIN[n][0], WIN[n][1] = t, t + d; t += d
FILM = max(w[1] for w in WIN.values())

def kind(s):
    z = s.get('zone') or ''
    if z in ('heichal', 'ulam') or (s.get('pos') and in_building(*s['pos'][:2])): return 'inside'
    if z in ('altar_top', 'kevesh'): return 'altar'
    return 'ground'
GATE_OUT = (ULAM_E + 3.0, AXIS_Y)                           # מזרחית לפתח האולם, על הציר
def up_kevesh(st):  # מן הקרקע אל תחנה על הכבש/המזבח – בחצי המזרחי ("עולה בימין")
    x, y = st['pos'][:2]; foot = (K_EAST, KY0 - 1.5)
    if y <= KY1: return foot, [(K_EAST, y), (x, y)]
    return foot, [(K_EAST, KY1), (K_EAST, YB[0][1] + 2.5), (x, y)]
def down_kevesh(st):  # מן המזבח אל הקרקע – בחצי המערבי ("ויורד בשמאל")
    x, y = st['pos'][:2]; foot = (K_WEST, KY0 - 1.5)
    if y <= KY1: return [(x, y), (K_WEST, y)], foot
    return [(x, y), (K_WEST, YB[0][1] + 2.5), (K_WEST, KY1)], foot
# T-302: זבחים ו,ג – "חוץ מן העולה לשלשה דברים… שהיו עולין וחוזרין על עקביהן": ניסוך המים, נסכי היין ועולת העוף כשרבתה
#   במזרח. הנסכים בקרן מערבית דרומית (סוכה ד,ט) – עולה בכבש וחוזר על עקביו באותו צד, בלי סיבוב המזבח. איזה חצי של הכבש –
#   אינו מפורש במשנה; במודל: החצי המערבי, הקרוב לקרן מערבית דרומית (הנחת מודל – אין לה מקור מפורש).
#   לילה מז (סוכן ג, T-399): הלשון נבדקה מול data/texts – זבחים ו,ג בנוסח ספריא "שהיו עולים וחוזרים לעקב"; סוכה ד,ט "עלה בכבש ופנה לשמאלו".
HEELS = {'nesachim', 'nisuch_hamayim'}
def up_heels(st):   # עלייה בחצי המערבי עד הקרן – היפוך מדויק של הירידה (down_kevesh)
    pts, foot = down_kevesh(st); return foot, list(reversed(pts))
def into(st): x, y = st['pos'][:2]; return GATE_OUT, [(ULAM_E - 0.5, AXIS_Y), (HX1 + 0.5, AXIS_Y) if x < HX1 else (x, AXIS_Y), (x, y)] if x < HX1 else [(ULAM_E - 0.5, AXIS_Y), (x, AXIS_Y), (x, y)]
def outof(st): x, y = st['pos'][:2]; return [(x, y), (x, AXIS_Y), (HX1 + 0.5, AXIS_Y), (ULAM_E - 0.5, AXIS_Y)] if x < HX1 else [(x, y), (x, AXIS_Y), (ULAM_E - 0.5, AXIS_Y)], GATE_OUT

def leg(p, q):
    """מסלול מתחנה p לתחנה q: רשימת קטעים (נקודות, סוג)."""
    kp, kq = kind(p), kind(q)
    if kq == 'altar' and q.get('key') in HEELS:               # T-302: אל הנסכים – לא על גג המזבח מן התחנה הקודמת, אלא עלייה נפרדת
        segs = []
        if kp == 'altar': pts, g0 = down_kevesh(p); segs.append((pts + [g0], 'kevesh_down'))
        elif kp == 'inside': pts, g0 = outof(p); segs.append((pts, 'inside'))
        else: g0 = snap(*p['pos'][:2])
        g1, tail = up_heels(q)
        if math.hypot(g0[0] - g1[0], g0[1] - g1[1]) > 1e-6:
            gp = astar(snap(*g0), snap(*g1)) or [g0, g1]; segs.append(([g0] + gp[1:-1] + [g1], 'ground'))
        segs.append(([g1] + tail, 'kevesh_up_heels')); return segs
    if kp == 'altar' and p.get('key') in HEELS:               # T-302: חוזר על עקביו – יורד באותו חצי שעלה בו
        pts, g0 = down_kevesh(p); segs = [(pts + [g0], 'kevesh_down_heels')]
        if kq == 'altar': g1, tail = up_kevesh(q); tail_kind = 'kevesh_up'
        elif kq == 'inside': g1, tail = into(q); tail_kind = 'inside'
        else: g1, tail, tail_kind = snap(*q['pos'][:2]), [], None
        gp = astar(snap(*g0), snap(*g1)) or [g0, g1]; segs.append(([g0] + gp[1:-1] + [g1], 'ground'))
        if tail: segs.append(([g1] + tail, tail_kind))
        return segs
    if kp == kq and kp in ('inside', 'altar'):
        return [([tuple(p['pos'][:2]), tuple(q['pos'][:2])], kp)]
    segs = []
    if kp == 'inside': pts, g0 = outof(p); segs.append((pts, 'inside'))
    elif kp == 'altar': pts, g0 = down_kevesh(p); segs.append((pts + [g0], 'kevesh_down'))
    else: g0 = snap(*p['pos'][:2])
    if kq == 'inside': g1, tail = into(q); tail_kind = 'inside'
    elif kq == 'altar': g1, tail = up_kevesh(q); tail_kind = 'kevesh_up'
    else: g1, tail, tail_kind = snap(*q['pos'][:2]), [], None
    gp = astar(snap(*g0), snap(*g1))
    if gp is None: gp = [g0, g1]
    segs.append(([g0] + gp[1:-1] + [g1], 'ground'))
    if tail: segs.append(([g1] + tail, tail_kind))
    return segs

CUT_L, CUT_MIN = 150.0, 2.5    # T-303: מעל 150 אמה (בית המוקד ← לשכת הגזית, 200) – מעבר-חתך במקום ריצה; משך המעבר לפחות 2.5 ש'
# לילה יח (סוכן א): תחנה עם route=false (ברקאי – הצופה על החומה המזרחית הוא אדם אחר, לא הכהן ההולך) אינה במסלול ההליכה
# לילה כ (סוכן ב, T-444): תחנה עם route=false נכנסת למסלול כ"צופה" (marker='watch') – סמן משלה, בלי רגל הליכה, והכהן ההולך נשאר
# בתחנה הקודמת; מקום מחוץ לגבולות המפה (ברקאי על החומה המזרחית, x=247) – נצמד לשפת המפה עם true_pos ו-offmap.
SHOWN = [n for n in sorted(STN) if STN[n].get('pos') and STN[n].get('show', True) and n in WIN and WIN[n][1] > WIN[n][0]]
TRACK = []
prev = None
for n in SHOWN:
    s = STN[n]; w0, w1 = WIN[n][0], WIN[n][1]
    if not s.get('route', True):
        x, y = s['pos'][:2]; cx, cy = min(max(x, X0 + 22), X1 - 10), min(max(y, Y0 + 14), Y1 - 10)   # בתוך חלון הציור (VX0..VX1)
        TRACK.append(dict(n=n, key=s['key'], title=s['title'], src=s['src'], zone=s.get('zone'), kind='watch', pos=[round(cx, 2), round(cy, 2)],
                          true_pos=[round(x, 2), round(y, 2)], offmap=(cx, cy) != (x, y), note=s.get('route_note'),
                          start=round(w0, 2), end=round(w1, 2), walk_end=round(w0, 2), walk_need=0.0, length=0.0, legs=[], poly=[],
                          minute=(WIN[n][2][0].get('minute') or [None])[0], scene_time=WIN[n][2][0].get('scene_time'), marker='watch', transition='none'))
        continue
    segs = leg(prev, s) if prev else []
    poly = []
    for pts, k in segs:
        for pt in pts:
            if not poly or math.hypot(pt[0] - poly[-1][0], pt[1] - poly[-1][1]) > 1e-6: poly.append((round(pt[0], 2), round(pt[1], 2)))
    L = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(poly, poly[1:]))
    need = 0.0 if not poly else max(0.8, L / 45.0)               # קצב הליכה במפה: 45 אמה לשנייה (מואץ)
    walk = min(need, 0.5 * (w1 - w0))
    cut = L > CUT_L                                              # T-303: הליכה ארוכה – מעבר-חתך: הקו נמתח, הסמן נעלם ומופיע ביעד
    if cut: need = 0.0; walk = min(0.5 * (w1 - w0), max(CUT_MIN, walk))
    TRACK.append(dict(n=n, key=s['key'], title=s['title'], src=s['src'], zone=s.get('zone'), kind=kind(s), pos=[round(v, 2) for v in s['pos'][:2]],
                      start=round(w0, 2), end=round(w1, 2), walk_end=round(w0 + walk, 2), walk_need=round(need, 2), length=round(L, 1),
                      legs=[dict(kind=k, pts=[[round(x, 2), round(y, 2)] for x, y in pts]) for pts, k in segs], poly=poly,
                      minute=(WIN[n][2][0].get('minute') or [None])[0], scene_time=WIN[n][2][0].get('scene_time'),
                      marker='place' if kind(s) == 'inside' else 'kohen', transition='cut' if cut else 'walk'))
    prev = s
TEXT_ONLY = [dict(n=o['station_n'], key=o['station_key'], title=o['title'], at=o['at'], dur=o['dur'], refs=o['refs']) for o in PL.get('overlays', [])]

def ease(t): return t * t * (3 - 2 * t)
def along(poly, f):
    if len(poly) < 2: return poly[-1] if poly else None
    seg = [math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(poly, poly[1:])]; L = sum(seg) or 1; d = f * L
    for (p, q), s in zip(zip(poly, poly[1:]), seg):
        if d <= s or s == seg[-1]:
            t = 0 if s == 0 else min(1, d / s); return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        d -= s
    return poly[-1]
def state(t):
    """(רשומת התחנה הנוכחית, מיקום, חלק ההליכה)."""
    cur = TRACK[0]
    for tr in TRACK:
        if tr['start'] <= t + 1e-6 and tr['marker'] != 'watch': cur = tr   # T-444: הצופה אינו מזיז את הכהן ההולך
    if t >= cur['walk_end'] or not cur['poly']: return cur, tuple(cur['pos']), 1.0
    f = ease((t - cur['start']) / max(cur['walk_end'] - cur['start'], 1e-6))
    if cur.get('transition') == 'cut': return cur, (cur['poly'][0] if f < 0.5 else cur['poly'][-1]), f
    return cur, along(cur['poly'], f), f

# ---------------------------------------------------------------- בדיקות
CH = []
def chk(cid, name, status, detail, src=''): CH.append(dict(id=cid, name=name, status=status, detail=detail, source=src))
order = [tr['n'] for tr in TRACK]
mm = ['%d: %s≠%s' % (n, STN[n]['key'], WIN[n][2][0].get('station_key')) for n in order if WIN[n][2][0].get('station_key', STN[n]['key']) != STN[n]['key']]
chk('R1', 'סדר התחנות – avoda_path ותסריט הצילום זהים', 'PASS' if order == sorted(order) and not mm else 'FAIL',
    ('אי-התאמה: ' + ', '.join(mm)) if mm else '%d תחנות מוצגות: %s' % (len(order), ' '.join(map(str, order))), AP.get('order_source', ''))
bad = [(tr['n'], p) for tr in TRACK for l in tr['legs'] for p in l['pts'] if in_dvir(*p)]
samp = []
for tr in TRACK:
    for k in range(0, 201): samp.append((tr['n'], along(tr['poly'], k / 200.0) if tr['poly'] else tuple(tr['pos'])))
bad += [(n, p) for n, p in samp if p and in_dvir(*p)]
chk('R2', 'אין נקודה במסלול בקודש הקדשים', 'FAIL' if bad else 'PASS',
    ('נמצאו: ' + ', '.join('%d@(%.1f,%.1f)' % (n, p[0], p[1]) for n, p in bad[:5])) if bad else '%d נקודות דגימה; גבול x<%.1f' % (len(samp), DVIR_X1), 'מידות ד,ז; כלים א,ט')
open_n = next((n for n in order if STN[n]['key'] == 'shaar_heichal'), None)
early = [n for n, p in samp if p and HX0 <= p[0] <= HX1 and HB[0][1] <= p[1] <= HB[1][1] and (open_n is None or n <= open_n)]
chk('R3', 'אין כניסה להיכל לפני פתיחת השער', 'FAIL' if early else 'PASS',
    ('תחנות %s' % sorted(set(early))) if early else 'הכניסה הראשונה להיכל – אחרי תחנה %s (פתיחת השער)' % open_n, 'תמיד ג,ז; מידות ד,ב')
kv = []
for tr in TRACK:
    for l in tr['legs']:
        if l['kind'] == 'kevesh_up' and any(abs(p[0] - K_EAST) > 0.01 for p in l['pts'][:2]): kv.append('%d: עלייה שלא בחצי המזרחי' % tr['n'])
        if l['kind'] in ('kevesh_down', 'kevesh_down_heels') and any(abs(p[0] - K_WEST) > 0.01 for p in l['pts'][-2:]): kv.append('%d: ירידה שלא בחצי המערבי' % tr['n'])
        if l['kind'] == 'kevesh_up_heels' and tr['key'] not in HEELS: kv.append('%d: עלייה "על עקביו" שלא לנסכים' % tr['n'])
    if tr['kind'] == 'altar' and TRACK.index(tr) > 0 and TRACK[TRACK.index(tr) - 1]['kind'] != 'altar' and not any(l['kind'] in ('kevesh_up', 'kevesh_up_heels') for l in tr['legs']):
        kv.append('%d: עלייה למזבח שלא דרך הכבש' % tr['n'])
chk('R4', 'עלייה למזבח רק בכבש – בימין (מזרח), וירידה בשמאל (מערב)', 'FAIL' if kv else 'PASS', '; '.join(kv) or
    'עלייה x=%.1f, ירידה x=%.1f (הכבש %.0f–%.0f)' % (K_EAST, K_WEST, KX0, KX1), 'שמות כ,כג; מידות ג,ג; M037 זבחים ו,ג')
cross = []
for tr in TRACK:
    for l in tr['legs']:
        if l['kind'] != 'ground': continue
        for p, q in zip(l['pts'], l['pts'][1:]):
            if not los(snap(*p), snap(*q)): cross.append(tr['n'])
chk('R5', 'ההליכה על הרצפה אינה חוצה את המזבח, הכבש או הבניין', 'FAIL' if cross else 'PASS',
    ('תחנות %s' % sorted(set(cross))) if cross else 'A* על רשת %.1f אמה, %d תאים חסומים' % (STEP, int(BLOCK.sum())), 'מן המודל ' + MODEL)
z = [o for o in TEXT_ONLY if o['key'] == 'zrika']; zr = [tr for tr in TRACK if tr['key'] == 'zrika']
chk('R6', 'הזריקה – בלי סמן, בלי מסלול ובלי זמן במפה', 'FAIL' if zr else 'PASS',
    'תחנות טקסט בלבד: %s' % ', '.join('%d %s' % (o['n'], o['key']) for o in TEXT_ONLY), 'החלטת מיכאל (אין דם); תמיד ד,א')
hv = []
for k, tr in enumerate(TRACK):
    if tr['key'] not in HEELS: continue
    up = [l for l in tr['legs'] if l['kind'] == 'kevesh_up_heels']
    nx = TRACK[k + 1] if k + 1 < len(TRACK) else None
    dn = [l for l in (nx['legs'] if nx else []) if l['kind'] == 'kevesh_down_heels']
    if not up: hv.append('%d: אין עלייה נפרדת בכבש (הולך על גג המזבח מן התחנה הקודמת)' % tr['n']); continue
    if any(l['kind'] == 'altar' for l in tr['legs']): hv.append('%d: הליכה על גג המזבח (סיבוב)' % tr['n'])
    if nx and not dn: hv.append('%d: הירידה אחריו אינה "על עקביו"' % tr['n'])
    elif dn and [tuple(p) for p in dn[0]['pts'][:len(up[0]['pts'])]] != [tuple(p) for p in reversed(up[0]['pts'])]: hv.append('%d: הירידה אינה היפוך העלייה (צד אחר)' % tr['n'])
chk('R11', 'נסכים – עולה וחוזר על עקביו באותו צד, בלי סיבוב המזבח', 'FAIL' if hv else 'PASS', '; '.join(hv) or
    'תחנות %s: עלייה וירידה באותו מסלול, x=%.1f (החצי המערבי – הנחת מודל)' % ([tr['n'] for tr in TRACK if tr['key'] in HEELS], K_WEST), 'זבחים ו,ג; סוכה ד,ט')
cu = [tr for tr in TRACK if tr.get('transition') == 'cut']
chk('R12', 'הליכה ארוכה (מעל %.0f אמה) – מעבר-חתך, לא ריצה' % CUT_L, 'PASS',
    ', '.join('%d (%.0f אמה, מעבר %.1f ש\')' % (tr['n'], tr['length'], tr['walk_end'] - tr['start']) for tr in cu) or 'אין', 'T-303')
late = [tr['n'] for tr in TRACK if tr['walk_need'] > 0.5 * (tr['end'] - tr['start']) + 1e-6]
chk('R7', 'הסמן מגיע לכל תחנה בחצי הראשון של החלון שלה (45 אמה/ש\')', 'WARN' if late else 'PASS',
    ('חלון קצר להליכה – הסמן מואץ: %s' % ', '.join('%d (%.0f אמה ב-%.1f ש\')' % (tr['n'], tr['length'], tr['walk_end'] - tr['start']) for tr in TRACK if tr['n'] in late)) if late else 'הליכה ארוכה ביותר %.1f ש\' (%s)' % max((tr['walk_end'] - tr['start'], tr['key']) for tr in TRACK))
LEAD = 0.5                                                   # קול שמקדים את התמונה בחצי שנייה – מותר (J-cut)
def placed_schedule():
    """plan: זמני המשפטים כפי שהם; suggested: כל משפטי התחנה ברצף מתחילת חלונה החדש (אורך כל משפט נשמר)."""
    out = [dict(s) for s in SC['schedule']]
    if TIMING != 'suggested': return out
    by = {}
    for s in out: by.setdefault(s['station'], []).append(s)
    for n, ss in by.items():
        if n not in WIN: continue
        t = WIN[n][0]
        for s in ss: d = s['end'] - s['start']; s['start'], s['end'] = t, t + d; t += d + 0.35
    return out
if SC:
    mis = []
    for s in placed_schedule():
        if s['station'] not in STN or not STN[s['station']].get('pos') or not STN[s['station']].get('route', True): continue   # route=false – לא במסלול
        cur, _, _ = state(s['start'] + LEAD)
        if cur['n'] != s['station']: mis.append('תחנה %d משפט %d ב-%.1f ש\' – המפה בתחנה %d' % (s['station'], s['sentence'], s['start'], cur['n']))
        elif s['end'] > WIN[s['station']][1] + LEAD: mis.append('תחנה %d משפט %d נגמר ב-%.1f ש\' – אחרי סוף התחנה (%.1f)' % (s['station'], s['sentence'], s['end'], WIN[s['station']][1]))
    chk('R8', 'סנכרון קול-מפה: כשמשפט מתחיל, המפה בתחנה שלו', 'WARN' if mis else 'PASS',
        ('%d/%d: ' % (len(mis), len(SC['schedule'])) + '; '.join(mis[:4])) if mis else '%d משפטים' % len(SC['schedule']), 'data/narration_schedule_tamid_v1.json (timing=%s)' % TIMING)
door = []
for tr in TRACK:
    for l in tr['legs']:
        for p, q in zip(l['pts'], l['pts'][1:]):
            if (p[0] - ULAM_E) * (q[0] - ULAM_E) < 0:
                y = p[1] + (q[1] - p[1]) * (ULAM_E - p[0]) / (q[0] - p[0])
                if UB[0][1] <= y <= UB[1][1] and abs(y - AXIS_Y) > ULAM_DOOR / 2: door.append('%d (y=%.1f)' % (tr['n'], y))
chk('R9', 'כניסה לאולם ויציאה ממנו בתוך פתחו (20 אמה)', 'FAIL' if door else 'PASS', ', '.join(door) or 'ציר %.1f ± %.0f' % (AXIS_Y, ULAM_DOOR / 2), 'M132 מידות ג,ז')
inside = [tr['n'] for tr in TRACK if tr['kind'] == 'inside']
chk('R10', 'בהיכל ובאולם – סמן "מקום" בלי דמות', 'INFO', 'תחנות %s' % inside, 'החלטת מיכאל; M077')
SUM = {}
for c in CH: SUM[c['status']] = SUM.get(c['status'], 0) + 1
for c in CH: print('%-5s %-4s %s | %s | %s' % (c['status'], c['id'], c['name'], c['detail'], c['source']))
print('סיכום:', SUM, '| זמנים:', TIMING, '| אורך %.1f ש\'' % FILM)
os.makedirs(OUT, exist_ok=True)
REPORT = dict(tool='route_minimap', model=MODEL, timing=TIMING, film_seconds=FILM, fps=FPS, summary=SUM, checks=CH)
json.dump(REPORT, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if '--publish' in a:
    pub = dict(tool='route_minimap', title='מסלול הכהן – תמיד של שחר (מפה מונפשת)', model=MODEL, timing=TIMING, film_seconds=FILM,
               units='אמות; x מזרח +, y צפון +; זמנים בשניות הסרט', bounds=[X0, X1, Y0, Y1],
               rules='עלייה בכבש בימין וירידה בשמאל (זבחים ו,ג); להיכל רק דרך פתח האולם ואחרי פתיחת השער (תמיד ג,ז); אף נקודה בקודש הקדשים; הזריקה – טקסט בלבד',
               stations=[{k: v for k, v in tr.items() if k != 'poly'} for tr in TRACK], text_only=TEXT_ONLY, summary=SUM)
    json.dump(pub, open(os.path.join(ROOT, 'data', 'route_track_tamid.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('נכתב data/route_track_tamid.json')
if '--check' in a: sys.exit(1 if SUM.get('FAIL') else 0)

# ---------------------------------------------------------------- 3. ציור
from PIL import Image, ImageDraw, ImageFont, ImageFilter
def font_files():
    vil = sorted(glob.glob(os.path.join(FONTS, '*'))) if FONTS and os.path.isdir(FONTS) else []
    vil = [f for f in vil if 'vilna' in os.path.basename(f).lower() and f.lower().endswith(('.ttf', '.otf'))]
    bold = next((f for f in vil if 'bold' in f.lower()), None) or next((f for f in vil if 'medium' in f.lower()), None) or (vil[0] if vil else None)
    return bold, '/usr/share/fonts/truetype/freefont/FreeSerif.ttf', '/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf'
TF, BODY, BODYB = font_files()
if not TF: print('אזהרה: BA Vilna לא נמצא ב-%s – הכותרות ב-FreeSerif (לא לפרסום)' % FONTS, file=sys.stderr)
def F(path, size): return ImageFont.truetype(path, size)
MIRROR = {'(': ')', ')': '(', '[': ']', ']': '[', '<': '>', '>': '<'}
def title_text(d, xr, y, s, size, fill, spacing=0.2):
    """כותרת מימין לשמאל, אות-אות, ריווח 0.2 em (החלטת מיכאל). xr – הקצה הימני."""
    f = F(TF or BODYB, size); x = xr; tok = re.findall(r'\d+|.', s)
    for t in tok:
        t = MIRROR.get(t, t); w = d.textlength(t, font=f); x -= w
        d.text((x, y), t, font=f, fill=fill); x -= spacing * size if t != ' ' else spacing * size * 0.5
    return xr - x
def rtl(d, xr, y, s, size, fill, bold=False):
    f = F(BODYB if bold else BODY, size); w = d.textlength(s, font=f, direction='rtl')
    d.text((xr - w, y), s, font=f, fill=fill, direction='rtl'); return w

SS = 2                                                       # ציור בכפל רזולוציה
VX0, VX1, VY0, VY1 = -212.0, -28.0, -30.0, 124.0            # חלון המפה
MAPW = PANEL * SS; SCL = MAPW / (VX1 - VX0); MAPH = int((VY1 - VY0) * SCL)
HEAD = int(78 * SS * PANEL / 400); FOOT = int(30 * SS * PANEL / 400); PAD = int(10 * SS * PANEL / 400)
W_, H_ = MAPW + 2 * PAD, HEAD + MAPH + FOOT + 2 * PAD
def P(x, y): return (PAD + (x - VX0) * SCL, PAD + HEAD + (VY1 - y) * SCL)

def base_map():
    zz = Z.copy(); valid = zz >= 0; zz[~valid] = 0
    gy, gx = np.gradient(zz.astype(np.float64), STEP)
    shade = np.clip(0.82 + (-gx * 0.6 + gy * 0.6) * 0.18, 0.45, 1.15)
    hz = np.clip((zz - 6) / 40.0, 0, 1) * 0.12 + 0.9
    rgb = CMAP.astype(np.float64) / 255.0
    paper = np.array([0.93, 0.89, 0.81])
    white = rgb.min(axis=2) > 0.85                           # חומר לבן (אבן עם מרקם) – גוון לפי תפקיד
    floor = (ZT <= 23.5) | CUT
    rgb[white & floor] = np.array([0.90, 0.85, 0.75])         # רצפות ומעלות
    rgb[white & ~floor] = np.array([0.66, 0.60, 0.52])        # בניינים וגגות
    rgb = 0.6 * rgb + 0.4 * paper                            # גוני קלף – המפה משנית לתמונה
    rgb = np.clip(rgb * (shade * hz)[..., None], 0, 1)
    rgb[CUT] = np.clip(rgb[CUT] * 1.04 + np.array([0.02, 0.01, -0.02]), 0, 1)
    rgb[~valid] = paper * 0.9
    img = Image.fromarray((rgb[::-1] * 255).astype(np.uint8), 'RGB')      # שורה 0 = צפון
    # חיתוך לחלון
    i0, i1 = int((VX0 - X0) / STEP), int((VX1 - X0) / STEP); j0, j1 = int((Y1 - VY1) / STEP), int((Y1 - VY0) / STEP)
    img = img.crop((i0, j0, i1, j1)).resize((MAPW, MAPH), Image.LANCZOS)
    d = ImageDraw.Draw(img, 'RGBA')
    def rect(x0, y0, x1, y1, **k):
        p, q = P(x0, y1), P(x1, y0); d.rectangle([p[0] - PAD, p[1] - PAD - HEAD, q[0] - PAD, q[1] - PAD - HEAD], **k)
    rect(HX0, HB[0][1], DVIR_X1, HB[1][1], fill=(60, 40, 20, 70), outline=(90, 60, 30, 200), width=SS)   # קודש הקדשים – מוצל, לא נכנסים
    def lab(x, y, s, size=11):
        p = P(x, y); f = F(BODYB, size * SS); w = d.textlength(s, font=f, direction='rtl')
        d.text((p[0] - PAD - w / 2, p[1] - PAD - HEAD - size * SS * 0.6), s, font=f, fill=(52, 40, 28, 220), direction='rtl')
    lab(HX0 + 10, AXIS_Y, 'קה"ק', 10); lab((DVIR_X1 + HX1) / 2, HB[1][1] + 4, 'ההיכל'); lab((UB[0][0] + UB[1][0]) / 2, UB[1][1] - 6, 'האולם')
    lab((YB[0][0] + YB[1][0]) / 2, (YB[0][1] + YB[1][1]) / 2, 'המזבח'); lab((KX0 + KX1) / 2, KY0 + 4, 'הכבש', 9)
    if BX.get('moked'): m = BX['moked']; lab((m[0][0] + m[1][0]) / 2, (m[0][1] + m[1][1]) / 2, 'בית המוקד', 10)
    if BX.get('gazit'): m = BX['gazit']; lab((m[0][0] + m[1][0]) / 2, (m[0][1] + m[1][1]) / 2, 'הגזית', 10)
    return img
BASE = base_map()
TINT = {'night': (14, 22, 52, 120), 'dawn': (60, 40, 70, 55), 'morning': (0, 0, 0, 0), 'interior': (0, 0, 0, 0), 'noon': (0, 0, 0, 0)}
PH = {'night': 'לפני עלות השחר – לאור המערכה', 'dawn': 'האיר פני כל המזרח', 'morning': 'אחרי עלות השחר', 'interior': 'בהיכל', 'noon': ''}

def frame(t):
    cur, pos, f = state(t)
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im, 'RGBA')
    r = 14 * SS
    d.rounded_rectangle([0, 0, W_ - 1, H_ - 1], r, fill=(246, 240, 226, 232), outline=(120, 96, 60, 255), width=SS)
    im.paste(BASE, (PAD, PAD + HEAD))
    st_ = None
    for row in WIN[cur['n']][2]:
        if row['start'] <= t + 1e-6: st_ = row.get('scene_time')
    if TINT.get(st_ or '', (0, 0, 0, 0))[3]:
        ov = Image.new('RGBA', BASE.size, TINT[st_]); im.alpha_composite(ov, (PAD, PAD + HEAD)); d = ImageDraw.Draw(im, 'RGBA')
    # המסלול שנעשה
    done = []
    for tr in TRACK:
        if tr is cur: break
        done.append(tr)
    gold, ink = (176, 128, 30, 255), (52, 40, 28, 255)
    for tr in done:
        if len(tr['poly']) > 1: d.line([P(*p) for p in tr['poly']], fill=(176, 128, 30, 150), width=2 * SS, joint='curve')
    if len(cur['poly']) > 1 and cur.get('transition') == 'cut' and f < 1.0:   # T-303: מעבר-חתך – קו מקווקו נמתח, בלי סמן רץ
        part = [along(cur['poly'], k / 120.0 * f) for k in range(121)]
        for k in range(0, 120, 2): d.line([P(*part[k]), P(*part[k + 1])], fill=gold, width=3 * SS)
        lbl = '‹ %.0f אמה ›' % cur['length']; mx, my = P(*along(cur['poly'], 0.5))
        fL = F(BODYB, 12 * SS); wl = d.textlength(lbl, font=fL, direction='rtl')
        d.rounded_rectangle([mx - wl / 2 - 5 * SS, my - 9 * SS, mx + wl / 2 + 5 * SS, my + 9 * SS], 5 * SS, fill=(52, 40, 28, 200))
        d.text((mx - wl / 2, my - 8 * SS), lbl, font=fL, fill=(246, 240, 226, 255), direction='rtl')
    elif len(cur['poly']) > 1:
        seg = [cur['poly'][0]]; L = 0
        part = [along(cur['poly'], k / 60.0 * f) for k in range(61)]
        d.line([P(*p) for p in part], fill=gold, width=3 * SS, joint='curve')
    for tr in done:
        x, y = P(*tr['pos']); rr = 3.2 * SS; d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(250, 246, 236, 255), outline=ink, width=SS)
    # הסמן
    x, y = P(*pos)
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 0.8)
    if cur.get('transition') == 'cut' and f < 1.0 and abs(f - 0.5) < 0.38:
        pass                                                   # T-303: באמצע המעבר – בלי סמן (נעלם במוצא, מופיע ביעד)
    elif cur['marker'] == 'place':                              # בהיכל – מקום בלבד, בלי דמות
        rr = (7 + 2 * pulse) * SS; d.regular_polygon((x, y, rr), 4, rotation=45, outline=(150, 100, 10, 255), width=2 * SS)
        rr2 = 2.2 * SS; d.ellipse([x - rr2, y - rr2, x + rr2, y + rr2], fill=(150, 100, 10, 255))
    else:
        rr = (8 + 3 * pulse) * SS; d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(176, 128, 30, int(120 + 100 * (1 - pulse))), width=2 * SS)
        rr = 4.5 * SS; d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(250, 220, 120, 255), outline=ink, width=SS)
    # T-444: הצופה (route=false, ברקאי) – משולש בשפת המפה בזמן חלונו; הכהן ההולך נשאר במקומו
    for tw_ in TRACK:
        if tw_['marker'] == 'watch' and tw_['start'] <= t < tw_['end']:
            wx, wy = P(*tw_['pos']); rr = 7 * SS
            d.polygon([(wx + rr, wy), (wx - rr, wy - rr), (wx - rr, wy + rr)], fill=(233, 199, 122, 255), outline=ink)
            lbl = 'הצופה על החומה המזרחית →' if tw_.get('offmap') else 'הצופה'
            fL = F(BODYB, 11 * SS); wl = d.textlength(lbl, font=fL, direction='rtl')
            d.text((wx - rr - 4 * SS - wl, wy - 7 * SS), lbl, font=fL, fill=ink, direction='rtl')
    # כותרת
    xr = W_ - PAD - 2 * SS
    num = '%d' % cur['n']; fN = F(BODYB, 22 * SS); wN = d.textlength(num, font=fN)
    cx, cy = xr - 14 * SS, PAD + 17 * SS; d.ellipse([cx - 14 * SS, cy - 14 * SS, cx + 14 * SS, cy + 14 * SS], fill=(52, 40, 28, 255))
    d.text((cx - wN / 2, cy - 15 * SS), num, font=fN, fill=(246, 240, 226, 255))
    ttl = cur['title'].split(' – ')[0]
    def tw(s_, sz): fT = F(TF or BODYB, sz * SS); return sum(d.textlength(ch, font=fT) + 0.2 * sz * SS for ch in s_)
    room = W_ - 2 * PAD - 40 * SS; parts = ttl.split(',')
    while len(parts) > 1 and tw(','.join(parts), 16) > room: parts = parts[:-1]   # כותרת ארוכה – עד הפסיק שנכנס
    ttl = ','.join(parts); size = 23
    while size > 13 and tw(ttl, size) > room: size -= 1
    title_text(d, xr - 34 * SS, PAD + 3 * SS, ttl, size * SS, ink)
    refs = ' · '.join(cur['src'][:3])
    s2 = 15
    while s2 > 9 and d.textlength(refs, font=F(BODY, s2 * SS), direction='rtl') > W_ - 2 * PAD - 40 * SS: s2 -= 1
    rtl(d, xr - 34 * SS, PAD + 36 * SS, refs, s2 * SS, (100, 80, 56, 255))
    # שורה תחתונה: שעה משוערת
    m = cur.get('minute'); yb = H_ - PAD - FOOT + 6 * SS
    when = ('דקה %+d מעלות השחר (משוער)' % m).replace('+', '+‎') if m is not None else ''
    if m is not None and m < 0: when = '%d דק\' לפני עלות השחר (משוער)' % -m
    elif m is not None: when = '%d דק\' אחרי עלות השחר (משוער)' % m
    rtl(d, xr, yb, when, 12 * SS, (100, 80, 56, 255))
    ph = PH.get(st_ or '', '')
    if ph: d.text((PAD + 2 * SS, yb), ph, font=F(BODY, 12 * SS), fill=(100, 80, 56, 255), direction='rtl', anchor='la')
    # כתובית טקסט-בלבד (הכתות, ברקאי, הזריקה) – בלי סמן
    for o in TEXT_ONLY:
        if o['at'] <= t < o['at'] + o['dur']:
            bx0, by0 = PAD + 6 * SS, PAD + HEAD + 6 * SS
            s = o['title'].split(' – ')[0] if o['key'] != 'zrika' else 'זריקה – טקסט בלבד'
            fw = d.textlength(s, font=F(BODYB, 13 * SS), direction='rtl')
            d.rounded_rectangle([bx0, by0, bx0 + fw + 14 * SS, by0 + 22 * SS], 6 * SS, fill=(52, 40, 28, 210))
            d.text((bx0 + 7 * SS, by0 + 3 * SS), s, font=F(BODYB, 13 * SS), fill=(246, 240, 226, 255), direction='rtl')
    # מצפן וקנה מידה
    nx_, ny_ = W_ - PAD - 14 * SS, PAD + HEAD + 14 * SS
    d.polygon([(nx_, ny_ - 9 * SS), (nx_ - 5 * SS, ny_ + 5 * SS), (nx_ + 5 * SS, ny_ + 5 * SS)], fill=ink)
    d.text((nx_ - 4 * SS, ny_ + 6 * SS), 'צ', font=F(BODYB, 11 * SS), fill=ink)
    sx, sy = PAD + 8 * SS, PAD + HEAD + MAPH - 10 * SS
    d.rectangle([sx, sy, sx + 20 * SCL, sy + 3 * SS], fill=ink); d.text((sx, sy - 15 * SS), '20 אמה', font=F(BODY, 11 * SS), fill=ink, direction='rtl')
    return im.resize((W_ // SS, H_ // SS), Image.LANCZOS)

FR = os.path.join(OUT, 'frames'); os.makedirs(FR, exist_ok=True)
for old in glob.glob(os.path.join(FR, '*.png')): os.remove(old)
nfr = int(math.ceil(FILM * FPS))
if '--sheet-only' not in a:
    for k in range(nfr):
        frame(k / FPS).save(os.path.join(FR, '%05d.png' % k), optimize=False)
    print('פריימים: %d (%s fps, %dx%d)' % (nfr, FPS, W_ // SS, H_ // SS))
# גיליון: מצב המפה באמצע כל תחנה מוצגת
cells = [frame(min(tr['end'] - 0.05, max(tr['walk_end'] + 0.3, (tr['start'] + tr['end']) / 2))) for tr in TRACK]
cw, ch = cells[0].size; cols = 6; rows = (len(cells) + cols - 1) // cols; hd = 70
sheet = Image.new('RGB', (cols * cw + (cols + 1) * 12, rows * ch + (rows + 1) * 12 + hd), (236, 227, 207))
sd = ImageDraw.Draw(sheet)
title_text(sd, sheet.width - 20, 12, 'מסלול הכהן – תמיד של שחר', 34, (52, 40, 28))
rtl(sd, sheet.width - 20, 52 - 4, 'מפה מונפשת לאנימטיק · מודל %s · זמנים: %s · בדיקות: %s · עלייה בכבש בימין וירידה בשמאל (זבחים ו,ג) · להיכל רק אחרי פתיחת השער (תמיד ג,ז)' % (
    MODEL, 'תסריט הצילום' if TIMING == 'plan' else 'המוצעים לקריינות', ' '.join('%s %d' % kv for kv in SUM.items())), 14, (100, 80, 56))
for k, c in enumerate(cells):
    col = cols - 1 - (k % cols); row = k // cols                 # מימין לשמאל
    sheet.paste(c.convert('RGB'), (12 + col * (cw + 12), hd + 12 + row * (ch + 12)), c)
sheet.save(os.path.join(OUT, 'sheet.png')); print('גיליון:', os.path.join(OUT, 'sheet.png'))
if '--no-video' not in a and '--sheet-only' not in a and shutil.which('ffmpeg'):
    webm = os.path.join(OUT, 'route_minimap.webm')
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(FR, '%05d.png'),
                    '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '32', '-auto-alt-ref', '0', webm], check=True)
    print('וידאו שקוף:', webm, '%.1f MB' % (os.path.getsize(webm) / 1e6))
if '--composite' in a:
    src, dst = arg('--composite'), arg('--composite-out', os.path.join(OUT, 'composite.mp4')); off = float(arg('--offset', 0))
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(',')
    vw, vh = int(probe[0]), int(probe[1]); mw = int(vw * 0.26) // 2 * 2; m = int(vh * 0.035)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', src, '-itsoffset', str(off), '-framerate', str(FPS), '-i', os.path.join(FR, '%05d.png'),
                    '-filter_complex', '[1:v]scale=%d:-1:flags=lanczos,format=rgba[m];[0:v][m]overlay=%d:H-h-%d:eof_action=pass,format=yuv420p[v]' % (mw, m, m),
                    '-map', '[v]', '-map', '0:a?', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-c:a', 'copy', dst], check=True)
    print('שולב:', dst)
sys.exit(1 if SUM.get('FAIL') else 0)
