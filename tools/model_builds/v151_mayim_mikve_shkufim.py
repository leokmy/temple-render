# v151 – סבב הענן, 19.12.2026 21:34. מראה בלבד: שום מידה ושום קודקוד לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v151_mayim_mikve_shkufim.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 53 (TP29): מי המקווה בלשכת המצורעים נראו כמשטח ירוק-שחור אטום, בלי שקיפות אל המדרגות ובלי השתקפות.
# הסיבה: בחומר mayim_v60 צבע הבסיס (0.05,0.09,0.10) כמעט שחור, וב-Principled BSDF צבע הבסיס צובע גם את המעבר (Transmission) –
#   כל קרן שעוברת דרך המים נבלעת כמעט לגמרי.
# התיקון: חומר נפרד, mayim_v151_mikve, רק לעצם v150_mikve_mayim (המים בבית הטבילה, mesiba_v60_mayim, לא משתנים):
#   צבע בסיס בהיר (מעבר כמעט נקי), Transmission 1.0, IOR 1.33, Roughness 0.015, ובליעת נפח ירקרקה-כחלחלה עדינה,
#   כדי שהמדרגות שבתוך המים ייראו ויכהו מעט עם העומק. אדוות דקות מאוד (Noise → Bump 0.1) כדי שההשתקפות לא תהיה מראה מושלמת.
#   מים נקיים ושקטים במקווה – כדרך מים חיים/מכונסים; אין כאן מידה, רק מראה.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v151' and not test: print('already v151'); sys.exit(0)
assert sc.get('model_version') == 'v150', sc.get('model_version')

m = bpy.data.materials.new('mayim_v151_mikve'); m.use_nodes = True
nt = m.node_tree; N = nt.nodes; L = nt.links
b = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
b.inputs['Base Color'].default_value = (0.86, 0.95, 0.93, 1.0)
b.inputs['Transmission Weight'].default_value = 1.0
b.inputs['IOR'].default_value = 1.33
b.inputs['Roughness'].default_value = 0.015
b.inputs['Metallic'].default_value = 0.0
va = N.new('ShaderNodeVolumeAbsorption')
va.inputs['Color'].default_value = (0.62, 0.84, 0.80, 1.0)
va.inputs['Density'].default_value = 0.6
L.new(va.outputs['Volume'], out.inputs['Volume'])
tc = N.new('ShaderNodeTexCoord')
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 4.0
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.1; bp.inputs['Distance'].default_value = 0.02
L.new(tc.outputs['Object'], nz.inputs['Vector']); L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])

o = bpy.data.objects['v150_mikve_mayim']
o.data.materials.clear(); o.data.materials.append(m)
o['design'] = 'מי המקווה, 1.2 אמה מתחת לרצפה; v151: חומר שקוף (ממצא 53)'

sc['model_version'] = 'v151'
if not test:
    bpy.ops.wm.save_mainfile(filepath=f, compress=False)
print('v151 ok')
