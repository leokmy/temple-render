# v112 – סבב הענן, 16.12.2026 09:00. מראה בלבד; שום מידה ושום גאומטריה לא שונו. רק חומר עלוות הזית (zayit_alva_v97) של העצים על ההרים.
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v112_zayit_alva.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 11 (הר הזיתים), בדיקת ענן 08:45 (640x360 ממורד הר הזיתים): צמרות v110 נראות בשמש כסלעים בז' מחוררים ("כדור גולף"),
#   לא כעלווה. הסיבה: הבליטה היא Voronoi בקנה 1.6 (תאים של ~0.6 מ'), מרחק 0.4, עוצמה 1 – מכתשים גדולים; והגוון אחיד ובהיר.
# התיקון: (א) בליטה בקנה עלים – Voronoi בקנה 7 (מרחק 0.06) ועוד רעש גושים בקנה 0.9 (מרחק 0.15);
#   (ב) צבע: תערובת נקודות של צד עליון ירוק-כהה (0.055,0.075,0.045) וצד תחתון כסוף (0.20,0.21,0.17) לפי רעש עדין בקנה 9 –
#   עלי זית מתהפכים ברוח; (ג) הכהיה עד 55% ברווחים שבין אשכולות העלים (Voronoi F1 קטן = מרכז אשכול, גדול = רווח) – "חורים" כהים בצמרת.
#   חספוס 0.75. הצורה (v110) והגזעים (v111) לא נגעו.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v112': print('already v112'); sys.exit(0)
assert sc.get('model_version') == 'v111', sc.get('model_version')
m = bpy.data.materials['zayit_alva_v97']; nt = m.node_tree; N = nt.nodes; L = nt.links
bs = N['Principled BSDF']; tc = N['Texture Coordinate']; vo = N['Voronoi Texture']; bu = N['Bump']
assert abs(vo.inputs['Scale'].default_value - 1.6) < 1e-3
# (א) בליטה
vo.inputs['Scale'].default_value = 7.0
bu.inputs['Distance'].default_value = 0.06; bu.inputs['Strength'].default_value = 0.8
gn = N.new('ShaderNodeTexNoise'); gn.name = 'v112_gushim'; gn.inputs['Scale'].default_value = 0.9; gn.inputs['Detail'].default_value = 4.0
L.new(tc.outputs['Object'], gn.inputs['Vector'])
bu2 = N.new('ShaderNodeBump'); bu2.name = 'v112_bump_gushim'; bu2.inputs['Distance'].default_value = 0.15; bu2.inputs['Strength'].default_value = 0.6
L.new(gn.outputs['Fac'], bu2.inputs['Height']); L.new(bu2.outputs['Normal'], bu.inputs['Normal'])
# (ב) צבע עלים: עליון כהה / תחתון כסוף
fn = N.new('ShaderNodeTexNoise'); fn.name = 'v112_hipuch'; fn.inputs['Scale'].default_value = 9.0; fn.inputs['Detail'].default_value = 2.0
L.new(tc.outputs['Object'], fn.inputs['Vector'])
cr = N.new('ShaderNodeValToRGB'); cr.name = 'v112_tzeva_ale'
cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[0].color = (0.055, 0.075, 0.045, 1)
cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (0.20, 0.21, 0.17, 1)
L.new(fn.outputs['Fac'], cr.inputs['Fac'])
# גיוון בין עצים (הישן, v97) – מכפלה עדינה
old = N['v97_zayit_var']
mix1 = N.new('ShaderNodeMix'); mix1.data_type = 'RGBA'; mix1.blend_type = 'MULTIPLY'; mix1.name = 'v112_givun'
mix1.inputs['Factor'].default_value = 0.35
L.new(cr.outputs['Color'], mix1.inputs['A']); L.new(old.outputs['Color'], mix1.inputs['B'])
# (ג) הכהיה ברווחים בין אשכולות
gap = N.new('ShaderNodeMapRange'); gap.name = 'v112_revachim'
gap.inputs['From Min'].default_value = 0.25; gap.inputs['From Max'].default_value = 0.55
gap.inputs['To Min'].default_value = 1.0; gap.inputs['To Max'].default_value = 0.45
L.new(vo.outputs['Distance'], gap.inputs['Value'])
mix2 = N.new('ShaderNodeMix'); mix2.data_type = 'RGBA'; mix2.blend_type = 'MULTIPLY'; mix2.name = 'v112_hachhaya'
mix2.inputs['Factor'].default_value = 1.0
L.new(mix1.outputs['Result'], mix2.inputs['A'])
cg = N.new('ShaderNodeCombineColor'); cg.name = 'v112_gap_rgb'
for s in ('Red', 'Green', 'Blue'): L.new(gap.outputs['Result'], cg.inputs[s])
L.new(cg.outputs['Color'], mix2.inputs['B'])
L.new(mix2.outputs['Result'], bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value = 0.75
bpy.data.objects['city_zayit_tzameret_v97']['v112'] = 'finding 11: foliage material – leaf-scale bump, dark/silver leaf speckle, darker gaps; look only'
sc['model_version'] = 'v112'
bpy.ops.wm.save_mainfile(filepath=f)
print('v112 saved')
