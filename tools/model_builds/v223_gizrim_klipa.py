# v223 – סבב הענן 24.12.2026 15:35. מראה בלבד בגזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (ממצא 64, בעין ב-V222a, ריצה 51587130277): הגזרים נראים כמנסרות בנות שבע פאות עם קצוות שטוחים, וכתמי הלהט נראים ככתמי צבע
#   כתום על פני העץ, ולא כגחלים.
# הסיבה: כל פאות הגזר שטוחות (sharp_face), אין לחומר מבנה פני שטח (אין bump), והלהט נדגם ברעש אחד על כל הגזר – גם בצד העליון המואר.
# התיקון (בלי לגעת בקודקודים):
#   1. הצללה חלקה בפאות הצד בלבד, והקצוות נשארים שטוחים (קצוות חדים בין הצד לקצה) – הגזר נראה עגול.
#   2. לכל גזר מסגרת מקומית (מרכז, ציר, רדיוס – תכונות נקודה, מחושבות מן הקודקודים) ותכונת פאה log_cap לקצוות.
#   3. בחומר (עותק maarachah_wood_embers_v223): קליפה – רעש מתוח לאורך הציר, כ-bump וכהכהיה בסדקים; בקצוות – טבעות עץ סביב הציר.
#   4. הלהט רק בסדקי הקליפה ובחצי התחתון של הגזר (שפונה אל האש), ובשולי הקצוות. הצד העליון של העץ אינו לוהט.
# מקור: צורת המערכה הגדולה (תמיד ב,ד) ומקום מערכת קיום האש (רמב"ם תמידין ומוספין ב,ד–ה) לא משתנים.
#   מראה הקליפה, הטבעות והגחלים – החלטת עיצוב, מראה בלבד (אין מקור למראה העצים).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v223_gizrim_klipa.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os, math
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v223' and not test: print('already v223'); sys.exit(0)
assert sc.get('model_version') == 'v222', sc.get('model_version')
OLD = bpy.data.materials['maarachah_wood_embers_v222']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v223'
nt = NEW.node_tree; N = nt.nodes; L = nt.links
bsdf = N['Principled BSDF']; tc = N['Texture Coordinate']; hsv = N['Hue/Saturation/Value']; mul = N['Math.002']; mre = N['Map Range.002']

def attr(name):
    a = N.new('ShaderNodeAttribute'); a.attribute_type = 'GEOMETRY'; a.attribute_name = name; return a
def vm(op, a=None, b=None):
    n = N.new('ShaderNodeVectorMath'); n.operation = op
    if a is not None: L.new(a, n.inputs[0])
    if b is not None: L.new(b, n.inputs[1])
    return n
def m(op, a=None, b=None, clamp=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n
def mr(x, a, b, c=0.0, d=1.0):
    n = N.new('ShaderNodeMapRange'); n.clamp = True
    n.inputs['From Min'].default_value = a; n.inputs['From Max'].default_value = b
    n.inputs['To Min'].default_value = c; n.inputs['To Max'].default_value = d
    L.new(x, n.inputs['Value']); return n

aC, aA, aU, aW, aR, aCap, aVar = attr('log_c'), attr('log_a'), attr('log_u'), attr('log_w'), attr('log_r'), attr('log_cap'), attr('log_var')
d = vm('SUBTRACT', tc.outputs['Object'], aC.outputs['Vector'])
along = vm('DOT_PRODUCT', d.outputs['Vector'], aA.outputs['Vector'])
du = vm('DOT_PRODUCT', d.outputs['Vector'], aU.outputs['Vector'])
dw = vm('DOT_PRODUCT', d.outputs['Vector'], aW.outputs['Vector'])
rad = m('DIVIDE', m('SQRT', m('ADD', m('MULTIPLY', du.outputs['Value'], du.outputs['Value']).outputs[0],
                              m('MULTIPLY', dw.outputs['Value'], dw.outputs['Value']).outputs[0]).outputs[0]).outputs[0], aR.outputs['Fac'])
# קליפה: רעש מתוח לאורך הציר (סיבים וסדקים אורכיים)
cx = N.new('ShaderNodeCombineXYZ')
L.new(m('MULTIPLY', along.outputs['Value'], 0.9).outputs[0], cx.inputs['X'])
L.new(m('MULTIPLY', du.outputs['Value'], 7.0).outputs[0], cx.inputs['Y'])
L.new(m('MULTIPLY', dw.outputs['Value'], 7.0).outputs[0], cx.inputs['Z'])
off = vm('SCALE', None, aVar.outputs['Fac']); off.inputs[0].default_value = (31.1, 17.3, 9.7)
L.new(aVar.outputs['Fac'], off.inputs['Scale'])
bc = vm('ADD', cx.outputs['Vector'], off.outputs['Vector'])
bark = N.new('ShaderNodeTexNoise'); bark.inputs['Scale'].default_value = 3.2; bark.inputs['Detail'].default_value = 7.0
bark.inputs['Roughness'].default_value = 0.62; bark.inputs['Distortion'].default_value = 0.25
L.new(bc.outputs['Vector'], bark.inputs['Vector'])
crack = mr(bark.outputs['Fac'], 0.45, 0.33)          # 1 בסדק, 0 על הקליפה
# טבעות בקצה
rn = N.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value = 6.0; rn.inputs['Detail'].default_value = 3.0
L.new(bc.outputs['Vector'], rn.inputs['Vector'])
ringph = m('ADD', m('MULTIPLY', rad.outputs[0], 2 * math.pi * 9.0).outputs[0], m('MULTIPLY', rn.outputs['Fac'], 2.5).outputs[0])
ring = m('MULTIPLY', m('ADD', m('SINE', ringph.outputs[0]).outputs[0], 1.0).outputs[0], 0.5)
cap = aCap.outputs['Fac']
side = m('SUBTRACT', 1.0, cap)
# גובה ל-bump: קליפה בצד, טבעות בקצה
hb = m('MULTIPLY', bark.outputs['Fac'], side.outputs[0])
hr = m('MULTIPLY', m('MULTIPLY', ring.outputs[0], 0.35).outputs[0], cap)
h = m('ADD', hb.outputs[0], hr.outputs[0])
bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 1.0; bump.inputs['Distance'].default_value = 0.03
L.new(h.outputs[0], bump.inputs['Height']); L.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
# צבע: הכהיה בסדקים; קצה בהיר יותר עם טבעות (עץ חרוך פחות)
dark = mr(crack.outputs['Result'], 0.0, 1.0, 1.0, 0.22)
capl = m('ADD', 1.0, m('MULTIPLY', m('MULTIPLY', m('ADD', ring.outputs[0], 1.0).outputs[0], 0.3).outputs[0], cap).outputs[0])
fac = m('MULTIPLY', dark.outputs['Result'], capl.outputs[0])
cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.blend_type = 'MULTIPLY'; cm.inputs['Factor'].default_value = 1.0
L.new(hsv.outputs['Color'], cm.inputs['A'])
cc = N.new('ShaderNodeCombineColor')
for k in ('Red', 'Green', 'Blue'): L.new(fac.outputs[0], cc.inputs[k])
L.new(cc.outputs['Color'], cm.inputs['B'])
L.new(cm.outputs['Result'], bsdf.inputs['Base Color'])
# להט: סדקים בחצי התחתון, ושולי הקצה בתחתית
sep = N.new('ShaderNodeSeparateXYZ'); L.new(d.outputs['Vector'], sep.inputs['Vector'])
zn = m('DIVIDE', sep.outputs['Z'], aR.outputs['Fac'])
bottom = mr(zn.outputs[0], 0.15, -0.75)
gside = m('MULTIPLY', m('MULTIPLY', crack.outputs['Result'], bottom.outputs['Result']).outputs[0], side.outputs[0])
rim = mr(rad.outputs[0], 0.72, 0.95)
gcap = m('MULTIPLY', m('MULTIPLY', m('MULTIPLY', rim.outputs['Result'], bottom.outputs['Result']).outputs[0], cap).outputs[0], 0.6)
glow = m('MULTIPLY', m('ADD', gside.outputs[0], gcap.outputs[0]).outputs[0], 6.0)
L.new(glow.outputs[0], mul.inputs[0])
for nd in N:
    if nd.bl_idname == 'ShaderNodeMath' and nd.name == 'Math':  # הלהט הישן (רעש אחד על כל הגזר) – מנותק
        for l in list(nd.outputs[0].links): nt.links.remove(l)

tot = 0
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; me = o.data
    assert tuple(o.rotation_euler) == (0, 0, 0) and tuple(o.scale) == (1, 1, 1)
    pos0 = [tuple(v.co) for v in me.vertices]
    assert [mm.name for mm in me.materials] == ['maarachah_wood_embers_v222'], [mm.name for mm in me.materials]
    # איים
    adj = {i: [] for i in range(len(me.vertices))}
    for e in me.edges: a, b = e.vertices; adj[a].append(b); adj[b].append(a)
    isl = {}; k = 0
    for s in range(len(me.vertices)):
        if s in isl: continue
        st = [s]
        while st:
            x = st.pop()
            if x in isl: continue
            isl[x] = k; st.extend(adj[x])
        k += 1
    caps = {}
    for p in me.polygons:
        if len(p.vertices) > 4: caps.setdefault(isl[p.vertices[0]], []).append(p)
    fr = {}
    for j in range(k):
        cp = caps.get(j, [])
        assert len(cp) == 2, (name, j, len(cp))
        c0 = sum((me.vertices[i].co for i in cp[0].vertices), Vector()) / len(cp[0].vertices)
        c1 = sum((me.vertices[i].co for i in cp[1].vertices), Vector()) / len(cp[1].vertices)
        ax = (c1 - c0).normalized(); ctr = (c0 + c1) / 2
        u = ax.cross(Vector((0, 0, 1)))
        if u.length < 1e-4: u = ax.cross(Vector((1, 0, 0)))
        u.normalize(); w = ax.cross(u).normalized()
        r = sum(((me.vertices[i].co - c0) - ax * (me.vertices[i].co - c0).dot(ax)).length for i in cp[0].vertices) / len(cp[0].vertices)
        fr[j] = (ctr, ax, u, w, r)
    def put(an, typ, dom, vals):
        if an in me.attributes: me.attributes.remove(me.attributes[an])
        a = me.attributes.new(an, typ, dom)
        a.data.foreach_set('vector' if typ == 'FLOAT_VECTOR' else 'value', vals)
    n = len(me.vertices)
    for an, ix in (('log_c', 0), ('log_a', 1), ('log_u', 2), ('log_w', 3)):
        put(an, 'FLOAT_VECTOR', 'POINT', [c for i in range(n) for c in fr[isl[i]][ix]])
    put('log_r', 'FLOAT', 'POINT', [fr[isl[i]][4] for i in range(n)])
    capf = [1.0 if len(p.vertices) > 4 else 0.0 for p in me.polygons]
    put('log_cap', 'FLOAT', 'FACE', capf)
    # הצללה חלקה בצדדים, קצוות שטוחים, קצוות חדים ביניהם
    me.polygons.foreach_set('use_smooth', [c == 0.0 for c in capf])
    capedges = set()
    for p in me.polygons:
        if len(p.vertices) > 4: capedges.update(p.edge_keys)
    for e in me.edges: e.use_edge_sharp = tuple(sorted(e.vertices)) in capedges
    me.materials[0] = NEW
    me.update()
    assert [tuple(v.co) for v in me.vertices] == pos0
    print(name, 'logs', k, 'r', round(min(v[4] for v in fr.values()), 3), round(max(v[4] for v in fr.values()), 3)); tot += k
    o['v223'] = 'קליפה, טבעות בקצוות, הצללה חלקה ולהט רק בסדקים ובתחתית (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה)'
assert tot >= 20, tot
if not test:
    sc['model_version'] = 'v223'
    sc['v223_note'] = 'maarachah logs (T084, T089_kiyum): smooth side shading + sharp cap edges, per-log frame attrs (log_c/a/u/w/r, log_cap), bark bump + crack darkening, end-grain rings, emission only in cracks on the lower half and cap rims (material copy maarachah_wood_embers_v223). Geometry untouched. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v223', outp)
