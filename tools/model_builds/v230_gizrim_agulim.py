# v230 – סבב הענן 24.12.2026 20:35. מראה בלבד בגזרי המערכה (ממצא 71, בעין ב-V229a_gizrim_maarav, ריצה 51636954431).
# הממצא: לכל גזר רק שבע פאות (מנסרה בת שבע פאות), והן נראות במתאר ובקצה, אף שהדפנות מוחלקות.
# הסיבה: כל גזר נבנה כ-14 קודקודים בלבד (שתי טבעות של 7), וההחלקה אינה משנה את קו המתאר.
# התיקון (גאומטריה, בלי לשנות מקום, ציר, אורך, גובה או מספר של שום גזר):
#   כל אי (גזר) נבנה מחדש כגליל בן 24 פאות סביב אותו ציר (log_c, log_a, log_u, log_w).
#   הקצוות נשארים באותו מרחק לאורך הציר (מגע עם התפוח ופתח המזרח לא משתנים).
#   הרדיוס בכל קצה = רדיוס המעגל החוסם של המשושבע x0.965, ועליו אי-עגילות עדינה (הרמוניות 2 ו-3, עד 3%)
#   לפי log_var – כך שהגזר נשאר בתוך המעטפת הקודמת כמעט כולו, ואינו גליל מחורט.
#   כל התכונות (log_*) מועתקות לכל קודקוד; הקצוות n-גון עם log_cap=1 ופאה חדה, הדפנות חלקות.
#   הרשת הישנה נשמרת בקובץ (fake user, שם ..._archived_v229) – לא מוחקים.
# מקור: צורת המערכה הגדולה (תמיד ב,ד), מערכת קיום האש (רמב"ם תמידין ומוספין ב,ד–ה) – לא משתנות.
#   עגילות הגזר – החלטת עיצוב, מראה בלבד (עצי המערכה: "גזירין", תמיד ב,ג – אין בזה מידה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v230_gizrim_agulim.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os, math
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
NS = 24; K = 0.965
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v230' and not test: print('already v230'); sys.exit(0)
assert sc.get('model_version') == 'v229', sc.get('model_version')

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

PT = ('log_var', 'log_c', 'log_a', 'log_u', 'log_w', 'log_r')
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; old = o.data
    A = old.attributes
    assert [mm.name for mm in old.materials] == ['maarachah_wood_embers_v229'], [mm.name for mm in old.materials]
    isls = islands(old)
    assert all(len(i) == 14 for i in isls), set(len(i) for i in isls)
    verts = []; faces = []; ptv = {k: [] for k in PT}; fcap = []
    for isl in isls:
        g = lambda k: A[k].data[isl[0]].value if A[k].data_type == 'FLOAT' else Vector(A[k].data[isl[0]].vector)
        for k in PT:  # התכונות קבועות בכל גזר
            for i in isl:
                v = A[k].data[i].value if A[k].data_type == 'FLOAT' else Vector(A[k].data[i].vector)
                assert (abs(v - g(k)) < 1e-5) if A[k].data_type == 'FLOAT' else ((v - g(k)).length < 1e-5), (name, k)
        c, a, u, w = g('log_c'), g('log_a').normalized(), g('log_u').normalized(), g('log_w').normalized()
        var = g('log_var')
        ends = {}
        for i in isl:
            d = old.vertices[i].co - c
            t = d.dot(a)
            ends.setdefault(t > 0, []).append((math.hypot(d.dot(u), d.dot(w)), math.atan2(d.dot(w), d.dot(u)), t))
        assert len(ends) == 2 and all(len(v) == 7 for v in ends.values()), (name, {k: len(v) for k, v in ends.items()})
        base = len(verts); ts = [False, True]
        ph2 = var * 6.2832 * 1.7; ph3 = var * 6.2832 * 3.1
        for t in ts:
            R = max(e[0] for e in ends[t]); th0 = ends[t][0][1]
            # הקצה במרחק הקיצוני של הקצה הישן לאורך הציר (הפרש עד 0.0006 אמה), כדי שהמגע ופתח המזרח לא יזוזו פנימה
            tt = max(e[2] for e in ends[t]) if t else min(e[2] for e in ends[t])
            for j in range(NS):
                th = th0 + 2 * math.pi * j / NS
                rr = R * K * (1 + 0.018 * math.cos(2 * th + ph2) + 0.012 * math.cos(3 * th + ph3))
                verts.append(c + a * tt + u * (rr * math.cos(th)) + w * (rr * math.sin(th)))
                for k in PT: ptv[k].append(g(k))
        for j in range(NS):
            j2 = (j + 1) % NS
            faces.append((base + j, base + j2, base + NS + j2, base + NS + j)); fcap.append(0.0)
        faces.append(tuple(base + j for j in reversed(range(NS)))); fcap.append(1.0)
        faces.append(tuple(base + NS + j for j in range(NS))); fcap.append(1.0)
    me = bpy.data.meshes.new(old.name + '_v230')
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate(); me.update()
    # כיוון הנורמלים החוצה מן הציר
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for k in PT:
        dt = A[k].data_type
        at = me.attributes.new(k, dt, 'POINT')
        if dt == 'FLOAT': at.data.foreach_set('value', ptv[k])
        else: at.data.foreach_set('vector', [x for v in ptv[k] for x in v])
    ac = me.attributes.new('log_cap', 'FLOAT', 'FACE'); ac.data.foreach_set('value', fcap)
    for p in me.polygons: p.use_smooth = (fcap[p.index] == 0.0)
    se = me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
    capset = set()
    for p in me.polygons:
        if fcap[p.index] == 1.0: capset |= set(p.edge_keys)
    for e in me.edges: se.data[e.index].value = tuple(sorted(e.vertices)) in capset
    me.materials.append(old.materials[0])
    assert len(me.vertices) == len(isls) * 2 * NS
    old.name = old.name + '_archived_v229'; old.use_fake_user = True
    o.data = me
    o['v230'] = 'כל גזר גליל בן 24 פאות במקום מנסרה בת 7, באותו ציר, אורך ומקום (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה)'
    print(name, 'logs', len(isls), 'verts', len(me.vertices))
if not test:
    sc['model_version'] = 'v230'
    sc['v230_note'] = 'maarachah logs: every log rebuilt as a 24-sided cylinder on its own axis (log_c/a/u/w), same end positions along the axis, radius = heptagon circumradius x0.965 with slight out-of-round (harmonics 2,3 <=3% by log_var). Old meshes kept as *_archived_v229 (fake user). Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v230', outp)
