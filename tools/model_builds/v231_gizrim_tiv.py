# v231 – סבב הענן 24.12.2026 21:35. מראה בלבד בגזרי המערכה (ממצא 72, בעין ב-V230a_gizrim_darom / _maarav_midarom, ריצה 51646415413).
# הממצא: הגזרים גלילים ישרים לגמרי ובעובי אחיד לכל אורכם – נראים כצינורות או כמוטות מחורטים.
# הסיבה: v230 בנה כל גזר מגליל אחד בין שתי טבעות קצה בלבד.
# התיקון (גאומטריה, בלי לשנות מקום, ציר, אורך, קצוות או מספר של שום גזר):
#   1. טבעות ביניים לאורך הגזר (בערך כל 0.35 אמה, לפחות 6 מקטעים).
#   2. עיקום קל לרוחב (אופקי, ניצב לציר): עד 1.2% מן האורך, ולא יותר מ-35% מן המרווח לגזר השכן באותה שכבה,
#      במעטפת sin(pi t) – כך ששתי טבעות הקצה לא זזות (מגע התפוח, תמיד ב,ד; פתח המזרח – לא משתנים).
#   3. עובי משתנה לאורך הגזר: x0.92–x1.03 (הגדלה רק כשהמרווח לשכן > 0.03 אמה), גם הוא 1 בקצוות.
#   4. בליטות קשר מעטות (0–2 בגזר, עד 0.022 אמה), רק בצד הפונה לשכן הרחוק ורק כשהמרווח > 0.06 אמה.
#   5. הזוג שבמרווח הקטן ביותר (הערת הבודק ל-v230: 0.003 אמה) מוצר ב-3%, כדי שיהיה "רווח בין הגזרים".
#   התכונות log_c ו-log_r נעשות תכונות נקודה שעוקבות אחרי העיקום והעובי, כדי שהקליפה והטבעות בחומר לא יתעוותו.
#   הרשת הישנה נשמרת בקובץ (fake user, שם ..._archived_v230) – לא מוחקים.
# מקור: צורת המערכה הגדולה ורווח בין הגזרים (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז), מערכת קיום האש (רמב"ם תמידין ומוספין ב,ד–ה) – לא משתנות.
#   עיקום, עובי וקשרים – החלטת עיצוב, מראה בלבד ("גזרין", תמיד ב,ג – אין בזה מידה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v231_gizrim_tiv.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os, math
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
NS = 24
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v231' and not test: print('already v231'); sys.exit(0)
assert sc.get('model_version') == 'v230', sc.get('model_version')
Z = Vector((0, 0, 1))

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

def hsh(*xs):  # מספר פסבדו-אקראי קבוע בין 0 ל-1
    v = math.sin(sum(x * k for x, k in zip(xs, (12.9898, 78.233, 37.719, 4.581)))) * 43758.5453
    return v - math.floor(v)

PT = ('log_var', 'log_c', 'log_a', 'log_u', 'log_w', 'log_r')
report = {}
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; old = o.data; A = old.attributes
    assert [mm.name for mm in old.materials] == ['maarachah_wood_embers_v229'], [mm.name for mm in old.materials]
    isls = islands(old)
    assert all(len(i) == 2 * NS for i in isls), set(len(i) for i in isls)
    L = []
    for isl in isls:
        g = lambda k: A[k].data[isl[0]].value if A[k].data_type == 'FLOAT' else Vector(A[k].data[isl[0]].vector)
        c, a, u, w = g('log_c'), g('log_a').normalized(), g('log_u').normalized(), g('log_w').normalized()
        r0 = [old.vertices[isl[j]].co for j in range(NS)]; r1 = [old.vertices[isl[NS + j]].co for j in range(NS)]
        t0 = (r0[0] - c).dot(a); t1 = (r1[0] - c).dot(a)
        rad = max(((p - c) - a * (p - c).dot(a)).length for p in r0 + r1)
        h = a.cross(Z); h = h.normalized() if h.length > 1e-6 else u
        L.append(dict(isl=isl, c=c, a=a, u=u, w=w, t0=t0, t1=t1, r0=r0, r1=r1, rad=rad, h=h, var=g('log_var'), vals={k: g(k) for k in PT}))
    # המרווח לשכנים: כל גזר אחר שקרוב לו (מרחק מקטע-מקטע פחות סכום הרדיוסים), לכל צד של h
    def seg(d):
        return d['c'] + d['a'] * d['t0'], d['c'] + d['a'] * d['t1']
    def segdist(p1, q1, p2, q2):
        best = 1e9
        for i in range(21):
            x = p1.lerp(q1, i / 20)
            d2 = q2 - p2; tt = max(0, min(1, (x - p2).dot(d2) / max(d2.length_squared, 1e-12)))
            y = p2 + d2 * tt; best = min(best, (x - y).length)
        return best
    for i, d in enumerate(L):
        d['gap'] = {1: 9.0, -1: 9.0}; d['gapmin'] = 9.0; d['nb'] = None
        for j, e in enumerate(L):
            if i == j: continue
            p1, q1 = seg(d); p2, q2 = seg(e)
            gp = segdist(p1, q1, p2, q2) - d['rad'] - e['rad']
            if abs(d['a'].dot(e['a'])) < 0.7: continue  # שכבה חוצה – נוגעת בכוונה
            if abs((e['c'] - d['c']).dot(Z)) > 0.25: continue
            side = 1 if (e['c'] - d['c']).dot(d['h']) > 0 else -1
            d['gap'][side] = min(d['gap'][side], gp)
            if gp < d['gapmin']: d['gapmin'] = gp; d['nb'] = j
    tight = sorted(range(len(L)), key=lambda i: L[i]['gapmin'])[:2] if name == 'fire__logs_T084' else []
    if tight: assert L[tight[0]]['gapmin'] < 0.01 and L[tight[0]]['nb'] == tight[1], [(i, L[i]['gapmin'], L[i]['nb']) for i in tight]
    verts = []; faces = []; ptv = {k: [] for k in PT}; fcap = []
    for li, d in enumerate(L):
        c, a, u, w, h, var = d['c'], d['a'], d['u'], d['w'], d['h'], d['var']
        ln = d['t1'] - d['t0']; nseg = max(6, int(round(abs(ln) / 0.35)))
        side = 1 if hsh(li, var, 1) > 0.5 else -1
        gs = d['gap'][side]
        amp = side * min(0.012 * abs(ln), 0.35 * max(gs, 0.0))
        amp2 = 0.25 * min(abs(amp), 0.35 * max(min(d['gap'].values()), 0.0)) * (1 if hsh(li, 2) > 0.5 else -1)
        grow = 0.03 if d['gapmin'] > 0.03 else 0.0
        shrink = 0.97 if li in tight else 1.0
        knots = []
        if d['gapmin'] > 0.06:
            far = 1 if d['gap'][1] >= d['gap'][-1] else -1
            for k in range(int(hsh(li, 3) * 3)):  # 0..2
                knots.append((0.18 + 0.64 * hsh(li, k, 4), far * h, 0.012 + 0.010 * hsh(li, k, 5)))
        ph = [6.2832 * hsh(li, m, 6) for m in range(3)]
        base = len(verts)
        for s in range(nseg + 1):
            q = s / nseg; env = math.sin(math.pi * q)
            t = d['t0'] + (d['t1'] - d['t0']) * q
            off = h * (amp * env + amp2 * math.sin(2 * math.pi * q + ph[0]) * env)
            nz = 0.5 * math.sin(2.3 * math.pi * q + ph[1]) + 0.3 * math.sin(5.1 * math.pi * q + ph[2]) + 0.2 * math.sin(9.7 * math.pi * q + ph[0])
            sc_r = 1 + env * (nz * (0.055 if nz < 0 else grow)) if s not in (0, nseg) else 1.0
            sc_r = max(0.92, sc_r)
            if s not in (0, nseg): sc_r *= shrink
            if s == 0: ring = d['r0']
            elif s == nseg: ring = d['r1']
            else:
                # צורת החתך – אינטרפולציה בין שתי טבעות הקצה (אי-העגילות של v230 נשמרת)
                ring = []
                for j in range(NS):
                    p0 = d['r0'][j] - c - a * d['t0']; p1 = d['r1'][j] - c - a * d['t1']
                    ring.append(c + a * t + p0.lerp(p1, q))
            cc = c + a * t
            for j, p in enumerate(ring):
                if s in (0, nseg): verts.append(p.copy())
                else:
                    rv = p - cc; extra = 0.0
                    for (kq, kd, kh) in knots:
                        dq = (q - kq) * abs(ln) / 0.12
                        cosang = rv.normalized().dot(kd)
                        if cosang > 0.6: extra += kh * math.exp(-dq * dq) * (cosang - 0.6) / 0.4
                    verts.append(cc + off + rv * sc_r + rv.normalized() * extra)
                for k in PT:
                    if k == 'log_c': ptv[k].append(c + (off if s not in (0, nseg) else Vector()))
                    elif k == 'log_r': ptv[k].append(d['vals']['log_r'] * sc_r)
                    else: ptv[k].append(d['vals'][k])
        for s in range(nseg):
            for j in range(NS):
                j2 = (j + 1) % NS; b0 = base + s * NS; b1 = base + (s + 1) * NS
                faces.append((b0 + j, b0 + j2, b1 + j2, b1 + j)); fcap.append(0.0)
        faces.append(tuple(base + j for j in reversed(range(NS)))); fcap.append(1.0)
        faces.append(tuple(base + nseg * NS + j for j in range(NS))); fcap.append(1.0)
        report.setdefault(name, []).append((li, round(abs(ln), 2), nseg, round(amp, 3), round(d['gapmin'], 3), len(knots), shrink))
    me = bpy.data.meshes.new(old.name.replace('_v230', '') + '_v231')
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate(); me.update()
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
    old.name = old.name + '_archived_v230'; old.use_fake_user = True
    o.data = me
    o['v231'] = 'טבעות ביניים, עיקום קל לרוחב, עובי משתנה וקשרים מעטים בכל גזר; הקצוות, הציר והמקום לא זזו (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה, ב,ז)'
    print(name, 'logs', len(isls), 'verts', len(me.vertices))
for nm, rows in report.items():
    for r in rows: print(nm, r)
if not test:
    sc['model_version'] = 'v231'
    sc['v231_note'] = 'maarachah logs: intermediate rings (~0.35 amah), slight lateral bend (<=1.2% of length, <=35% of gap to neighbour, zero at ends), thickness x0.92-1.03, 0-2 knots on the far side; tightest pair shrunk 3%; log_c/log_r follow the bend. End rings unchanged. Old meshes kept as *_archived_v230 (fake user). Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v231', outp)
