# v213 – סבב הענן 24.12.2026 06:34. מראה (חומר) בלבד: שום קודקוד, מידה או מקום לא השתנו.
# הממצא (בעין, V212a_tapuach_efer, 1280x720/64, ריצה 51503707819): התפוח שבאמצע המזבח נראה ככיפה חלקה ואפורה,
#   כמו אבן ולא כערמת אפר.
# הסיבה: בחומר ash_T089 ה-Bump במרחק 0.001 (כמעט אין תבליט), הצבע אחיד וכהה, והצורה סימטרית (רשת מוחלקת).
# התיקון: עותק של החומר רק לתפוח (ash_T089_tapuach_v213). המגרפה והפסכתר (magrefa/pesachter_deshen_v72) נשארים ב-ash_T089.
#   (א) תבליט בשני קנים: גושים לא סדירים (~0.6 אמה) וגרגיר דק (~0.05 אמה). הגושים שוברים את הסימטריה בעין, בלי לגעת ברשת.
#   (ב) צבע: אפר בהיר אפור-לבנבן (אפר עצים שרוף כליל), עם כתמים כהים בקנה גדול ופירורי פחם קטנים (שיירי גזרים –
#       "והיו צוברין אותו על התפוח", תמיד ב,ב; "תפוח היה באמצע המזבח").
#   (ג) חספוס מלא, בלי ברק.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v213_tapuach_gargir.py work/model.blend [--test] [--lump 0.10] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
LUMP = opt('--lump', 0.10)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v213' and not test: print('already v213'); sys.exit(0)
assert sc.get('model_version') == 'v212', sc.get('model_version')

o = bpy.data.objects['tapuach_ash_mound']
src = bpy.data.materials['ash_T089']
assert len(o.data.materials) == 1 and o.data.materials[0] == src
m = src.copy(); m.name = 'ash_T089_tapuach_v213'   # השם מתחיל ב-ash_T089: measure_guard (checker r19 2.5)
o.data.materials[0] = m
T = m.node_tree; N = T.nodes; L = T.links
p = N['Principled BSDF']; tc = N['Texture Coordinate']
def node(t, name, x, y, **kw):
    n = N.new(t); n.name = n.label = name; n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def sk(socks, name): return [x for x in socks if x.name == name and x.enabled][0]
# (א) תבליט: גושים + גרגיר
lump = node('ShaderNodeTexNoise', 'v213_lump', -900, -700)
L.new(tc.outputs['Object'], lump.inputs['Vector'])
lump.inputs['Scale'].default_value = 1.6; lump.inputs['Detail'].default_value = 4; lump.inputs['Roughness'].default_value = 0.55
lump.inputs['Distortion'].default_value = 0.6
grain = N['Noise Texture.001']; grain.inputs['Scale'].default_value = 22.0
b1 = node('ShaderNodeBump', 'v213_bump_lump', -500, -700)
b1.inputs['Strength'].default_value = 1.0; b1.inputs['Distance'].default_value = LUMP
L.new(lump.outputs['Fac'], b1.inputs['Height'])
b2 = N['Bump']; b2.inputs['Strength'].default_value = 0.8; b2.inputs['Distance'].default_value = 0.02
L.new(b1.outputs['Normal'], b2.inputs['Normal'])           # הגרגיר יושב על הגושים
# (ב) צבע: בסיס בהיר יותר, כתמים בקנה הגושים, פירורי פחם
r0 = N['Color Ramp'].color_ramp
r0.elements[0].color = (0.27, 0.26, 0.245, 1); r0.elements[1].color = (0.50, 0.48, 0.45, 1)
vor = N['Voronoi Texture']; vor.inputs["Scale"].default_value = 26.0
r1 = N['Color Ramp.001'].color_ramp
r1.elements[0].color = (0.05, 0.045, 0.04, 1); r1.elements[1].position = 0.28; r1.elements[1].color = (1, 1, 1, 1)
mix = N['Mix']   # MULTIPLY: בסיס × פירורים (לבן = בלי שינוי)
patch = node('ShaderNodeMapRange', 'v213_patch', -500, 300)
L.new(lump.outputs['Fac'], patch.inputs['Value'])
patch.inputs['From Min'].default_value = 0.35; patch.inputs['From Max'].default_value = 0.65
patch.inputs['To Min'].default_value = 0.0; patch.inputs['To Max'].default_value = 1.0
pm = node('ShaderNodeMix', 'v213_patch_mix', 200, 300, data_type='RGBA', blend_type='MULTIPLY', clamp_factor=True)
L.new(sk(mix.outputs, 'Result'), sk(pm.inputs, 'A'))
inv = node('ShaderNodeMath', 'v213_patch_inv', -300, 300, operation='SUBTRACT'); inv.inputs[0].default_value = 1.0
L.new(patch.outputs['Result'], inv.inputs[1])
mul = node('ShaderNodeMath', 'v213_patch_amt', -150, 300, operation='MULTIPLY'); mul.inputs[1].default_value = 0.6
L.new(inv.outputs[0], mul.inputs[0]); L.new(mul.outputs[0], sk(pm.inputs, 'Factor'))
sk(pm.inputs, 'B').default_value = (0.50, 0.46, 0.41, 1)   # שקעים כהים מעט וחמים יותר
L.new(sk(pm.outputs, 'Result'), p.inputs['Base Color'])
p.inputs['Roughness'].default_value = 1.0
m['v213'] = 'תפוח: גושים (Bump %.2f, קנה 1.6) וגרגיר (0.02, קנה 22); אפר בהיר עם שקעים ופירורי פחם; מראה בלבד (תמיד ב,ב)' % LUMP
if not test:
    sc['model_version'] = 'v213'
    sc['v213_note'] = 'tapuach_ash_mound: own material ash_T089_tapuach_v213 – irregular lumps and grain bump, paler ash with charcoal flecks. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v213', outp)
