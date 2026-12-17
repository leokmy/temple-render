# v126 – סבב הענן, 17.12.2026 05:35. מראה בלבד; שום מידה ושום גאומטריה לא שונו.
# שימוש: python3 -I tools/model_builds/v126_kotel_givun.py work/model.blend [--test LO HI] [--par 0|1]  (שומר במקומו)
#
# ממצא 31: הכתלים בחומר limestone_warm (23 עצמים: כותלי העזרה, החיל, עזרת הנשים, הלשכות) נושאים את מרקם הגזית T-056
#   (herod_tex, הטלת BOX, אריח 4.5 אמות), אבל הגוון אחיד לכל האבנים, ומרחוק הכותל נקרא כמשטח חלק.
#   התיקון: בהירות אקראית לכל אבן (0.88–1.06) ורמפת גוון קלה אפור-קריר↔חם, לפי מזהה אבן מאותו מיפוי של T-056:
#   בפאה אנכית – נדבך = floor(2·z·S), אבן = floor(2·h·S + חצי בנדבכים לסירוגין), כאשר h הוא y בפאה שפונה ל-X
#   ו-x בפאה שפונה ל-Y (כמו בחירת הציר בהטלת BOX); בפאה אופקית – כמו v124 ברחבה (שורה לפי x, עמודה לפי ‎-y).
#   הסימן של h לא משנה את מקום הגבולות (חצאי שלמים סימטריים); רק זוגיות הנדבך שמקבלת את ההסטה – נבדק ב---par.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
test = '--test' in args
if sc.get('model_version') == 'v126' and not test: print('already v126'); sys.exit(0)
assert sc.get('model_version') == 'v125', sc.get('model_version')
LO, HI = 0.88, 1.06
if test: LO, HI = float(args[args.index('--test') + 1]), float(args[args.index('--test') + 2])
PAR = int(args[args.index('--par') + 1]) if '--par' in args else 0
T = bpy.data.materials['limestone_warm'].node_tree; N = T.nodes; L = T.links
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
p = node('ShaderNodeSeparateXYZ', 'v126_p', -1600, -1300); L.new(geo.outputs['Position'], p.inputs[0])
nn = node('ShaderNodeSeparateXYZ', 'v126_n', -1600, -1500); L.new(geo.outputs['Normal'], nn.inputs[0])
ax = math('v126_ax', 'ABSOLUTE', -1450, -1450); L.new(nn.outputs['X'], ax.inputs[0])
ay = math('v126_ay', 'ABSOLUTE', -1450, -1550); L.new(nn.outputs['Y'], ay.inputs[0])
az = math('v126_az', 'ABSOLUTE', -1450, -1650); L.new(nn.outputs['Z'], az.inputs[0])
fx = math('v126_fx', 'GREATER_THAN', -1300, -1450); L.new(ax.outputs[0], fx.inputs[0]); L.new(ay.outputs[0], fx.inputs[1])
mh = math('v126_mh', 'MAXIMUM', -1300, -1550); L.new(ax.outputs[0], mh.inputs[0]); L.new(ay.outputs[0], mh.inputs[1])
top = math('v126_top', 'GREATER_THAN', -1150, -1600); L.new(az.outputs[0], top.inputs[0]); L.new(mh.outputs[0], top.inputs[1])
# vertical faces
h = mix('v126_h', -1150, -1400, fx.outputs[0], p.outputs['X'], p.outputs['Y'])
vz = mix('v126_v', -1000, -1300, top.outputs[0], p.outputs['Z'], p.outputs['X'])        # row coordinate
hv = node('ShaderNodeMath', 'v126_hneg', -1000, -1500, operation='MULTIPLY'); hv.inputs[1].default_value = -1.0; L.new(p.outputs['Y'], hv.inputs[0])
hh = mix('v126_hh', -850, -1450, top.outputs[0], h, hv.outputs[0])                       # column coordinate
ry = math('v126_ry', 'MULTIPLY', -850, -1300, b=2 * S); L.new(vz, ry.inputs[0])
row = math('v126_row', 'FLOOR', -700, -1300); L.new(ry.outputs[0], row.inputs[0])
par = math('v126_par', 'FLOORED_MODULO', -550, -1300, b=2.0); L.new(row.outputs[0], par.inputs[0])
off = math('v126_off', 'MULTIPLY_ADD', -400, -1300, b=(-0.5 if PAR == 0 else 0.5), c=(0.5 if PAR == 0 else 0.0)); L.new(par.outputs[0], off.inputs[0])
cx = math('v126_cx', 'MULTIPLY_ADD', -400, -1450, b=2 * S); L.new(hh, cx.inputs[0]); L.new(off.outputs[0], cx.inputs[2])
col = math('v126_col', 'FLOOR', -250, -1450); L.new(cx.outputs[0], col.inputs[0])
cmb = node('ShaderNodeCombineXYZ', 'v126_cell', -100, -1380)
L.new(col.outputs[0], cmb.inputs['X']); L.new(row.outputs[0], cmb.inputs['Y']); L.new(fx.outputs[0], cmb.inputs['Z'])
wn = node('ShaderNodeTexWhiteNoise', 'v126_white', 50, -1380, noise_dimensions='3D'); L.new(cmb.outputs[0], wn.inputs['Vector'])
bri = node('ShaderNodeMapRange', 'v126_bri', 220, -1300); bri.inputs['To Min'].default_value = LO; bri.inputs['To Max'].default_value = HI
L.new(wn.outputs['Value'], bri.inputs['Value'])
sepc = node('ShaderNodeSeparateColor', 'v126_sepc', 220, -1500); L.new(wn.outputs['Color'], sepc.inputs[0])
ramp = node('ShaderNodeValToRGB', 'v126_tint_ramp', 380, -1500)
e = ramp.color_ramp.elements
e[0].position = 0.0; e[0].color = (0.97, 1.0, 1.03, 1)
e[1].position = 1.0; e[1].color = (1.04, 1.0, 0.94, 1)
L.new(sepc.outputs[0], ramp.inputs['Fac'])
m1 = node('ShaderNodeVectorMath', 'v126_tint_bri', 600, -1400, operation='SCALE')
L.new(ramp.outputs['Color'], m1.inputs[0]); L.new(bri.outputs['Result'], m1.inputs['Scale'])
base = [l for l in L if l.to_node.name == 'Principled BSDF' and l.to_socket.name == 'Base Color'][0]
src = base.from_socket; L.remove(base)
mm = node('ShaderNodeMix', 'v126_mul', 800, -1200, data_type='RGBA', blend_type='MULTIPLY')
mm.inputs['Factor'].default_value = 1.0
L.new(src, mm.inputs[6]); L.new(m1.outputs[0], mm.inputs[7])
L.new(mm.outputs[2], N['Principled BSDF'].inputs['Base Color'])
if test:
    bpy.ops.wm.save_mainfile(filepath=f.replace('.blend', '_test%d.blend' % PAR)); print('test saved'); sys.exit(0)
sc['model_version'] = 'v126'
bpy.ops.wm.save_mainfile(filepath=f)
print('v126 ok')
