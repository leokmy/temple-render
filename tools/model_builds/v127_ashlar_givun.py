# v127 – סבב הענן, 17.12.2026 06:35. מראה בלבד; שום מידה ושום גאומטריה לא שונו.
# שימוש: python3 -I tools/model_builds/v127_ashlar_givun.py work/model.blend [--test LO HI] [--par 0|1]  (שומר במקומו)
#
# ממצא 31, המשך: אותו גוון לכל אבן כמו v126 (limestone_warm), עכשיו בחומר limestone_ashlar – כותל הר הבית (hbwall),
#   בית השער המזרחי של עזרת הנשים (engate), שערי העזרה ומעלותיהם, הלשכות שבפינות עזרת הנשים, בית המוקד, האכסדראות,
#   הסטיו, הדוכן, המעלות ושערי הר הבית. אותו מיפוי (herod_map בקנה 0.2222 – אותו אריח T-056, הטלת BOX),
#   אותו טווח 0.88–1.06 ואותה רמפת גוון; par 0 כמו ב-v126 (נבדק שם בטווח מוגזם, ונבדק כאן שוב בכותל הר הבית ובבית השער).
#   חדש: בפאות אנכיות שאינן מיושרות לצירים (עמודי הסטיו – פאות הגליל) הציר האופקי מתחלף בין x ל-y מפאה לפאה, ובבדיקה
#   המוגזמת נראו פסים אנכיים לאורך כל עמוד. לכן לכל רשת נשמרת תכונת פאה v127_isl (מספר האי המחובר; שום קודקוד לא זז),
#   ובפאה שאינה מיושרת (max(|nx|,|ny|) < 0.98) עמודת האבן היא האי – גוון אחד לכל תוף, שורות לפי z כמו בכותל.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
test = '--test' in args
if sc.get('model_version') == 'v127' and not test: print('already v127'); sys.exit(0)
assert sc.get('model_version') == 'v126', sc.get('model_version')
LO, HI = 0.88, 1.06
if test: LO, HI = float(args[args.index('--test') + 1]), float(args[args.index('--test') + 2])
PAR = int(args[args.index('--par') + 1]) if '--par' in args else 0
T = bpy.data.materials['limestone_ashlar'].node_tree; N = T.nodes; L = T.links
S = 0.2222222
assert abs(N['herod_map'].inputs['Scale'].default_value[0] - S) < 1e-3
def node(t, name, x, y, **kw):
    n = N.new(t); n.name = n.label = name; n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math(name, op, x, y, a=None, b=None, c=None):
    n = node('ShaderNodeMath', name, x, y, operation=op)
    for i, v in enumerate((a, b, c)):
        if v is not None: n.inputs[i].default_value = v
    return n
def mix(name, x, y, fac, a, b):  # float mix: fac ? b : a
    n = node('ShaderNodeMix', name, x, y, data_type='FLOAT')
    L.new(fac, n.inputs['Factor']); L.new(a, n.inputs['A']); L.new(b, n.inputs['B'])
    return n.outputs['Result']
geo = N['Geometry']
import bmesh
for o in bpy.data.objects:
    if o.type != 'MESH' or not any(sl.material and sl.material.name == 'limestone_ashlar' for sl in o.material_slots): continue
    me = o.data
    if 'v127_isl' in me.attributes: continue
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    isl = [0] * len(bm.faces); seen = [False] * len(bm.faces); k = 0
    for f0 in bm.faces:
        if seen[f0.index]: continue
        k += 1; st = [f0]; seen[f0.index] = True
        while st:
            fc = st.pop(); isl[fc.index] = k
            for e in fc.edges:
                for g in e.link_faces:
                    if not seen[g.index]: seen[g.index] = True; st.append(g)
    bm.free()
    a = me.attributes.new('v127_isl', 'FLOAT', 'FACE'); a.data.foreach_set('value', [float(v) for v in isl])
p = node('ShaderNodeSeparateXYZ', 'v127_p', -1600, -1300); L.new(geo.outputs['Position'], p.inputs[0])
nn = node('ShaderNodeSeparateXYZ', 'v127_n', -1600, -1500); L.new(geo.outputs['Normal'], nn.inputs[0])
ax = math('v127_ax', 'ABSOLUTE', -1450, -1450); L.new(nn.outputs['X'], ax.inputs[0])
ay = math('v127_ay', 'ABSOLUTE', -1450, -1550); L.new(nn.outputs['Y'], ay.inputs[0])
az = math('v127_az', 'ABSOLUTE', -1450, -1650); L.new(nn.outputs['Z'], az.inputs[0])
fx = math('v127_fx', 'GREATER_THAN', -1300, -1450); L.new(ax.outputs[0], fx.inputs[0]); L.new(ay.outputs[0], fx.inputs[1])
mh = math('v127_mh', 'MAXIMUM', -1300, -1550); L.new(ax.outputs[0], mh.inputs[0]); L.new(ay.outputs[0], mh.inputs[1])
top = math('v127_top', 'GREATER_THAN', -1150, -1600); L.new(az.outputs[0], top.inputs[0]); L.new(mh.outputs[0], top.inputs[1])
# vertical faces
h = mix('v127_h', -1150, -1400, fx.outputs[0], p.outputs['X'], p.outputs['Y'])
vz = mix('v127_v', -1000, -1300, top.outputs[0], p.outputs['Z'], p.outputs['X'])        # row coordinate
hv = node('ShaderNodeMath', 'v127_hneg', -1000, -1500, operation='MULTIPLY'); hv.inputs[1].default_value = -1.0; L.new(p.outputs['Y'], hv.inputs[0])
hh = mix('v127_hh', -850, -1450, top.outputs[0], h, hv.outputs[0])                       # column coordinate
ry = math('v127_ry', 'MULTIPLY', -850, -1300, b=2 * S); L.new(vz, ry.inputs[0])
row = math('v127_row', 'FLOOR', -700, -1300); L.new(ry.outputs[0], row.inputs[0])
par = math('v127_par', 'FLOORED_MODULO', -550, -1300, b=2.0); L.new(row.outputs[0], par.inputs[0])
off = math('v127_off', 'MULTIPLY_ADD', -400, -1300, b=(-0.5 if PAR == 0 else 0.5), c=(0.5 if PAR == 0 else 0.0)); L.new(par.outputs[0], off.inputs[0])
cx = math('v127_cx', 'MULTIPLY_ADD', -400, -1450, b=2 * S); L.new(hh, cx.inputs[0]); L.new(off.outputs[0], cx.inputs[2])
col = math('v127_col', 'FLOOR', -250, -1450); L.new(cx.outputs[0], col.inputs[0])
attr = node('ShaderNodeAttribute', 'v127_isl_attr', -400, -1650, attribute_type='GEOMETRY', attribute_name='v127_isl')
na0 = math('v127_na0', 'LESS_THAN', -250, -1600, b=0.98); L.new(mh.outputs[0], na0.inputs[0])
na = math('v127_na', 'MULTIPLY', -150, -1600); L.new(na0.outputs[0], na.inputs[0])
nt = math('v127_nottop', 'SUBTRACT', -250, -1700, a=1.0); L.new(top.outputs[0], nt.inputs[1]); L.new(nt.outputs[0], na.inputs[1])
isl = math('v127_islc', 'MULTIPLY_ADD', -250, -1750, b=7.31, c=5000.0); L.new(attr.outputs['Fac'], isl.inputs[0])
colf = mix('v127_colf', -100, -1500, na.outputs[0], col.outputs[0], isl.outputs[0])
fz = mix('v127_fz', -100, -1560, na.outputs[0], fx.outputs[0], isl.outputs[0])
cmb = node('ShaderNodeCombineXYZ', 'v127_cell', 0, -1380)
L.new(colf, cmb.inputs['X']); L.new(row.outputs[0], cmb.inputs['Y']); L.new(fz, cmb.inputs['Z'])
wn = node('ShaderNodeTexWhiteNoise', 'v127_white', 50, -1380, noise_dimensions='3D'); L.new(cmb.outputs[0], wn.inputs['Vector'])
bri = node('ShaderNodeMapRange', 'v127_bri', 220, -1300); bri.inputs['To Min'].default_value = LO; bri.inputs['To Max'].default_value = HI
L.new(wn.outputs['Value'], bri.inputs['Value'])
sepc = node('ShaderNodeSeparateColor', 'v127_sepc', 220, -1500); L.new(wn.outputs['Color'], sepc.inputs[0])
ramp = node('ShaderNodeValToRGB', 'v127_tint_ramp', 380, -1500)
e = ramp.color_ramp.elements
e[0].position = 0.0; e[0].color = (0.97, 1.0, 1.03, 1)
e[1].position = 1.0; e[1].color = (1.04, 1.0, 0.94, 1)
L.new(sepc.outputs[0], ramp.inputs['Fac'])
m1 = node('ShaderNodeVectorMath', 'v127_tint_bri', 600, -1400, operation='SCALE')
L.new(ramp.outputs['Color'], m1.inputs[0]); L.new(bri.outputs['Result'], m1.inputs['Scale'])
base = [l for l in L if l.to_node.name == 'Principled BSDF' and l.to_socket.name == 'Base Color'][0]
src = base.from_socket; L.remove(base)
mm = node('ShaderNodeMix', 'v127_mul', 800, -1200, data_type='RGBA', blend_type='MULTIPLY')
mm.inputs['Factor'].default_value = 1.0
L.new(src, mm.inputs[6]); L.new(m1.outputs[0], mm.inputs[7])
L.new(mm.outputs[2], N['Principled BSDF'].inputs['Base Color'])
if test:
    bpy.ops.wm.save_mainfile(filepath=f.replace('.blend', '_test%d.blend' % PAR)); print('test saved'); sys.exit(0)
sc['model_version'] = 'v127'
bpy.ops.wm.save_mainfile(filepath=f)
print('v127 ok')
