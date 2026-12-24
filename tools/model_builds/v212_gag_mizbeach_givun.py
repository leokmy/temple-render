# v212 – סבב הענן 24.12.2026 05:34. מראה (חומר) בלבד: שום קודקוד, מידה או מקום לא השתנו.
# הממצא (בעין, V211a_gag_mizbeach_*, 1280x720/64, ריצה 51493031695): גג המזבח אינו שרוף, אבל הגוון אחיד לגמרי
#   (בצהריים סטיית תקן 4.4) – לבן "סטרילי", בלי סימן לאש תמיד ובלי סימן להילוך.
# הסיבה: בחומר altar_lime_plaster גיוון בהירות בלבד (v102), בלי גוון, בלי פיח ובלי שחיקה.
# התיקון (בתוך altar_lime_plaster, אחרי v102_sid_color):
#   (א) גיוון גוון עדין בכל הסיד – חם/קריר, בקנה מידה של כמה אמות (סיד שסויד ביד, לא צבע תעשייתי).
#   (ב) אפר ופיח רק על גג המזבח (פאה אופקית, z מעל 24.75), סביב התפוח שבאמצע ("תפוח היה באמצע המזבח" – תמיד ב,ב),
#       דועך עד שוליים; מנוקד ברעש. הלובן נשאר בשוליים ("ומלבנים אותן פעמים בשנה" – מידות ג,ד).
#   (ג) שחיקה קלה (אפרפר) ברצועת מקום הילוך רגלי הכהנים, אמה בתוך הקרנות (מידות ג,א; רמב"ם בית הבחירה ב,ח).
#   מרכז הגג (-71, 36) נמדד מן התיבה של mizbeach__ ושל tapuach_ash_mound, ולא קבוע.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v212_gag_mizbeach_givun.py work/model.blend [--test] [--soot 0.85] [--wear 0.6] [--hue 1.0] [--out X.blend]
import bpy, sys, os
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
SOOT, WEAR, HUE = opt('--soot', 0.85), opt('--wear', 0.6), opt('--hue', 1.0)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v212' and not test: print('already v212'); sys.exit(0)
assert sc.get('model_version') == 'v211', sc.get('model_version')

def bb(n):
    o = bpy.data.objects[n]; c = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return [min(v[i] for v in c) for i in range(3)], [max(v[i] for v in c) for i in range(3)]
mn, mx = bb('mizbeach__m_ffffff_0.00_1.00_tex'); kmn, kmx = bb('kranot__m_ffffff_0.00_1.00_tex')
tmn, tmx = bb('tapuach_ash_mound')
CX, CY = (tmn[0] + tmx[0]) / 2, (tmn[1] + tmx[1]) / 2   # התפוח באמצע (measure_guard בודק)
TOPZ = mx[2]                                            # גג המזבח
HALF = (kmx[0] - kmn[0]) / 2                            # חצי רוחב עד שפת הקרנות החיצונה
print('center', round(CX, 2), round(CY, 2), 'top', round(TOPZ, 2), 'half', round(HALF, 2))

m = bpy.data.materials['altar_lime_plaster']
T = m.node_tree; N = T.nodes; L = T.links
assert 'v212_soot' not in N
p = N['Principled BSDF']; sidc = N['v102_sid_color']
def sk(socks, name):  # ShaderNodeMix: כמה שקעים באותו שם (float/vector/rgba) – לוקחים את הפעיל
    return [x for x in socks if x.name == name and x.enabled][0]
assert p.inputs['Base Color'].links[0].from_node == sidc and p.inputs['Base Color'].links[0].from_socket == sk(sidc.outputs, 'Result')
def node(t, name, x, y, **kw):
    n = N.new(t); n.name = n.label = name; n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math(op, name, x, y, a=None, b=None):
    n = node('ShaderNodeMath', name, x, y, operation=op)
    for i, v in ((0, a), (1, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
X0, Y0 = sidc.location.x, sidc.location.y - 600
geo = node('ShaderNodeNewGeometry', 'v212_geo', X0 - 1400, Y0)
sp = node('ShaderNodeSeparateXYZ', 'v212_pos', X0 - 1200, Y0); L.new(geo.outputs['Position'], sp.inputs[0])
sn = node('ShaderNodeSeparateXYZ', 'v212_nrm', X0 - 1200, Y0 - 200); L.new(geo.outputs['Normal'], sn.inputs[0])
dx = math('SUBTRACT', 'v212_dx', X0 - 1000, Y0, sp.outputs['X'], CX)
dy = math('SUBTRACT', 'v212_dy', X0 - 1000, Y0 - 80, sp.outputs['Y'], CY)
r = math('SQRT', 'v212_r', X0 - 800, Y0, math('ADD', 'v212_r2', X0 - 900, Y0, math('MULTIPLY', 'v212_dx2', X0 - 950, Y0, dx, dx), math('MULTIPLY', 'v212_dy2', X0 - 950, Y0 - 80, dy, dy)))
cheb = math('MAXIMUM', 'v212_cheb', X0 - 800, Y0 - 120, math('ABSOLUTE', 'v212_adx', X0 - 900, Y0 - 120, dx), math('ABSOLUTE', 'v212_ady', X0 - 900, Y0 - 160, dy))
top = math('MULTIPLY', 'v212_top', X0 - 800, Y0 - 240,
           math('GREATER_THAN', 'v212_zt', X0 - 900, Y0 - 240, sp.outputs['Z'], TOPZ - 0.08),
           math('GREATER_THAN', 'v212_nz', X0 - 900, Y0 - 280, sn.outputs['Z'], 0.9))
def ss(v, a, b, name, x, y, inv=False):
    n = node('ShaderNodeMapRange', name, x, y, interpolation_type='SMOOTHSTEP')
    L.new(v, n.inputs['Value']); n.inputs['From Min'].default_value = a; n.inputs['From Max'].default_value = b
    n.inputs['To Min'].default_value = 1.0 if inv else 0.0; n.inputs['To Max'].default_value = 0.0 if inv else 1.0
    return n.outputs['Result']
def noise(scale, detail, rough, name, x, y, lo, hi):
    n = node('ShaderNodeTexNoise', name, x, y); L.new(geo.outputs['Position'], n.inputs['Vector'])
    n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    return ss(n.outputs['Fac'], 0.35, 0.65, name + '_r', x + 200, y) if (lo, hi) == (0, 1) else _rng(n.outputs['Fac'], lo, hi, name + '_r', x + 200, y)
def _rng(v, lo, hi, name, x, y):
    n = node('ShaderNodeMapRange', name, x, y); L.new(v, n.inputs['Value'])
    n.inputs['From Min'].default_value = 0.3; n.inputs['From Max'].default_value = 0.7
    n.inputs['To Min'].default_value = lo; n.inputs['To Max'].default_value = hi
    return n.outputs['Result']
# (ב) אפר ופיח: חזק עד רדיוס ~5 אמות סביב התפוח, דועך עד ~11; מנוקד (רעש 0.25–1)
R_IN, R_OUT = 0.35 * HALF, 0.80 * HALF
soot_rad = ss(r, R_IN, R_OUT, 'v212_soot_rad', X0 - 600, Y0, inv=True)
soot_n = noise(0.9, 6, 0.65, 'v212_soot_noise', X0 - 800, Y0 + 250, 0.45, 1.0)
soot = math('MULTIPLY', 'v212_soot', X0 - 200, Y0, math('MULTIPLY', 'v212_soot_a', X0 - 400, Y0, soot_rad, soot_n), top)
soot_f = math('MULTIPLY', 'v212_soot_f', X0 - 50, Y0, soot, SOOT)
# (ג) שחיקה במקום הילוך הכהנים: אמה בתוך הקרנות (HALF-2 .. HALF-1)
w_in = ss(cheb, HALF - 2.3, HALF - 1.9, 'v212_wear_in', X0 - 600, Y0 - 400)
w_out = ss(cheb, HALF - 1.15, HALF - 0.95, 'v212_wear_out', X0 - 600, Y0 - 520, inv=True)
wear_n = noise(3.0, 4, 0.6, 'v212_wear_noise', X0 - 800, Y0 - 650, 0.4, 1.0)
wear = math('MULTIPLY', 'v212_wear', X0 - 200, Y0 - 400, math('MULTIPLY', 'v212_wear_a', X0 - 400, Y0 - 400, w_in, w_out),
            math('MULTIPLY', 'v212_wear_b', X0 - 400, Y0 - 520, wear_n, top))
wear_f = math('MULTIPLY', 'v212_wear_f', X0 - 50, Y0 - 400, wear, WEAR)
# (א) גוון: חם (1.0,0.985,0.955) מול קריר (0.975,0.985,1.0), רעש בקנה ~4 אמות
hue_n = noise(0.22, 3, 0.5, 'v212_hue_noise', X0 - 800, Y0 + 500, 0, 1)
hue = node('ShaderNodeMix', 'v212_hue', X0 - 200, Y0 + 500, data_type='RGBA', blend_type='MIX')
L.new(hue_n, sk(hue.inputs, 'Factor')); sk(hue.inputs, 'A').default_value = (1.0, 0.985, 0.955, 1); sk(hue.inputs, 'B').default_value = (0.975, 0.985, 1.0, 1)
c1 = node('ShaderNodeMix', 'v212_hue_mul', X0 + 100, Y0 + 300, data_type='RGBA', blend_type='MULTIPLY', clamp_factor=True)
L.new(sk(sidc.outputs, 'Result'), sk(c1.inputs, 'A')); L.new(sk(hue.outputs, 'Result'), sk(c1.inputs, 'B')); sk(c1.inputs, 'Factor').default_value = HUE
c2 = node('ShaderNodeMix', 'v212_soot_mix', X0 + 300, Y0 + 300, data_type='RGBA', blend_type='MIX', clamp_factor=True)
L.new(sk(c1.outputs, 'Result'), sk(c2.inputs, 'A')); L.new(soot_f, sk(c2.inputs, 'Factor'))
sk(c2.inputs, 'B').default_value = (0.30, 0.28, 0.25, 1)   # אפר אפור-חום (לא שחור)
c3 = node('ShaderNodeMix', 'v212_wear_mix', X0 + 500, Y0 + 300, data_type='RGBA', blend_type='MULTIPLY', clamp_factor=True)
L.new(sk(c2.outputs, 'Result'), sk(c3.inputs, 'A')); L.new(wear_f, sk(c3.inputs, 'Factor'))
sk(c3.inputs, 'B').default_value = (0.86, 0.85, 0.83, 1)
L.new(sk(c3.outputs, 'Result'), p.inputs['Base Color'])
m['v212'] = 'גיוון גוון %.2f; אפר סביב התפוח %.2f (רדיוס %.1f–%.1f); שחיקה במקום הילוך הכהנים %.2f; מראה בלבד (תמיד ב,ב; מידות ג,א; ג,ד)' % (HUE, SOOT, R_IN, R_OUT, WEAR)
if not test:
    sc['model_version'] = 'v212'
    sc['v212_note'] = 'altar_lime_plaster: subtle hue variation, ash around the tapuach on the altar top, wear on the kohanim walkway. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v212', outp)
