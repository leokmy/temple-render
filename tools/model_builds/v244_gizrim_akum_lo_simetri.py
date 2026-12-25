# v244 – סבב הענן 25.12.2026 12:35. מראה בלבד בגזרי השכבות העליונות של המערכות (ממצא 74 חלק א, הבודק, V232a_gizrim_midarom_lemaala).
# הממצא: הגזר העליון השני מימין מעוקם כקשת אחידה, סימטרית, כמו מוט מכופף ולא כגזר עץ.
# הסיבה: v231 עיקם כל גזר במעטפת sin(pi t) בלבד – השיא תמיד באמצע, וכל העיקומים באותה צורה.
# התיקון: לכל גזר בשכבות העליונות (לא בשכבה התחתונה, שנמדדת מול התפוח והגג) מוסיפים לסטייה הרוחבית האופקית רכיב
#   לא סימטרי k * P * sin(2 pi t), כש-P היא הסטייה הגדולה הקיימת של הגזר מן הקו שבין קצותיו, ו-k בין 0.25 ל-0.45
#   בסימן מתחלף מגזר לגזר (פסבדו-אקראי קבוע). שתי טבעות הקצה והטבעת שבאמצע לא זזות, כך שהקצוות, האורך, הציר והמקום
#   של כל גזר לא משתנים. השיא זז מן האמצע אל שליש הגזר, והסטייה הגדולה גדלה לכל היותר פי 1.25 (מ-35% מן המרווח
#   לשכן ב-v231 – עד כ-44%, פחות מן המרווח גם כששני שכנים נוטים זה אל זה; נבדק ב-measure_guard).
#   התכונה log_c (מרכז הגזר בנקודה, לקליפה ולטבעות בחומר) זזה יחד עם הקודקודים.
#   הרשת הישנה נשמרת בקובץ (fake user, ..._archived_v243) – לא מוחקים.
# מקור: צורת המערכה הגדולה ורווח בין הגזרים (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז), מערכת קיום האש (רמב"ם תמידין ומוספין ב,ד–ה)
#   – לא משתנות. העיקום – החלטת עיצוב, מראה בלבד ("גזרין", תמיד ב,ג – אין בזה מידה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v244_gizrim_akum_lo_simetri.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os, math
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
NS = 24; Z = Vector((0, 0, 1))
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v244' and not test: print('already v244'); sys.exit(0)
assert sc.get('model_version') == 'v243', sc.get('model_version')

def islands(me):
    adj = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices; adj[a].append(b); adj[b].append(a)
    seen = [False] * len(me.vertices); out = []
    for s in range(len(me.vertices)):
        if seen[s]: continue
        st = [s]; seen[s] = True; isl = []
        while st:
            x = st.pop(); isl.append(x)
            for y in adj[x]:
                if not seen[y]: seen[y] = True; st.append(y)
        out.append(sorted(isl))
    return out

def hsh(*xs):
    v = math.sin(sum(x * k for x, k in zip(xs, (12.9898, 78.233, 37.719, 4.581)))) * 43758.5453
    return v - math.floor(v)

stats = []
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; old = o.data
    assert old.name.endswith('_v243'), old.name
    assert o.matrix_world.to_3x3().is_identity or abs(o.matrix_world.to_3x3().determinant() - 1) < 1e-6
    me = old.copy(); me.name = old.name[:-5] + '_v244'
    LC = me.attributes.get('log_c'); assert LC is not None and LC.domain == 'POINT', LC
    isls = islands(me)
    zall = min(v.co.z for v in me.vertices)
    nlog = 0; pmax = 0.0; dmax = 0.0
    for ii, isl in enumerate(isls):
        assert len(isl) % NS == 0 and isl == list(range(isl[0], isl[0] + len(isl))), name
        nr = len(isl) // NS
        if nr < 4: continue
        zc = sum(me.vertices[v].co.z for v in isl) / len(isl)
        if zc <= zall + 0.35: continue                     # השכבה התחתונה לא זזה
        C = [sum((me.vertices[v].co for v in isl[r * NS:(r + 1) * NS]), Vector()) / NS for r in range(nr)]
        a = C[-1] - C[0]; L = a.length; a = a / L
        n = Z.cross(a)
        if n.length < 1e-6: continue
        n.normalize()
        T = [(c - C[0]).dot(a) / L for c in C]
        O = [(c - C[0] - a * (T[r] * L)).dot(n) for r, c in enumerate(C)]
        P = max(O, key=abs)
        if abs(P) < 1e-4: continue
        k = (0.25 + 0.20 * hsh(ii, C[0].x, C[0].y)) * (1 if hsh(C[0].y, ii, 3.1) < 0.5 else -1)
        for r in range(nr):
            d = k * abs(P) * math.sin(2 * math.pi * T[r])
            if r in (0, nr - 1): d = 0.0
            dmax = max(dmax, abs(d))
            for v in isl[r * NS:(r + 1) * NS]:
                me.vertices[v].co += n * d
                LC.data[v].vector = Vector(LC.data[v].vector) + n * d
        nlog += 1; pmax = max(pmax, abs(P))
    me.update()
    old.name = old.name + '_archived_v243'; old.use_fake_user = True
    o.data = me
    o['v244'] = 'עיקום לא סימטרי בגזרי השכבות העליונות: השיא בשליש הגזר ולא באמצע; הקצוות, הציר והמקום לא זזו (מראה בלבד; ממצא 74 חלק א; תמיד ב,ג–ד)'
    stats.append((name, nlog, round(pmax, 4), round(dmax, 4)))
for s in stats: print('log', s)
if not test:
    sc['model_version'] = 'v244'
    sc['v244_note'] = 'maarachah upper-layer logs: asymmetric lateral bend added (k*|P|*sin(2 pi t), k 0.25-0.45 with alternating sign, P = existing peak offset), so the bend peak moves off the middle; end rings and the middle ring unchanged, log_c follows. Bottom layer unchanged. Old meshes kept as *_archived_v243 (fake user). Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v244' if not test else 'test', outp)
