# v114 – סבב הענן, 16.12.2026 09:50. מראה בלבד; שום מידה ושום גאומטריה לא שונו. רק חומר בתי העיר (city__m_ffffff_0.00_0.95_).
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v114_batei_hair.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 11/18 (הר הזיתים והעיר), בדיקת ענן 09:45 (640x360 ממורד הר הזיתים, (760,40,75) ו-(560,-120,60)): 8653 בתי העיר נראים
#   כלוחות לבנים בוהקים זהים (כמצבות) – כולם בחומר limestone_warm של כותלי המקדש, אותו גוון ואותה בהירות, והגג כמו הקיר.
# התיקון: חומר נפרד city_bayit_v114 (עותק של limestone_warm; המקדש לא נגע):
#   (א) גיוון לכל בית: תאי Voronoi בקנה 0.14 (כ-7 אמות – בית אחד) בקואורדינטות העולם → בהירות 0.55–0.95 וגוון בין גיר חם לאפור;
#   (ב) גגות שטוחים (נורמל z>0.75) בגוון טיח-אדמה כהה אפרפר-חום (אלבדו 0.11–0.20) (מעזיבה; מראה בלבד, בלי מקור לגוון) עם רעש כתמים;
#   (ג) חספוס 0.9. הצורה, הגובה והמיקום של הבתים לא שונו (הבתים נמוכים, חציון 3.8 אמות, ושקועים במדרון – זו מידה; לא כאן).
import bpy, sys
def CA(n): return [i for i in n.inputs if i.name == 'A' and i.type == 'RGBA'][0]
def CB(n): return [i for i in n.inputs if i.name == 'B' and i.type == 'RGBA'][0]
def CR(n): return [o for o in n.outputs if o.name == 'Result' and o.type == 'RGBA'][0]
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v114': print('already v114'); sys.exit(0)
assert sc.get('model_version') == 'v113', sc.get('model_version')
o = bpy.data.objects['city__m_ffffff_0.00_0.95_']
src = bpy.data.materials['limestone_warm']
assert o.material_slots[0].material == src
m = src.copy(); m.name = 'city_bayit_v114'
o.material_slots[0].material = m
nt = m.node_tree; N = nt.nodes; L = nt.links
bs = N['Principled BSDF']; geo = N['Geometry']; last = N['v92_var_mul']
# (א) גיוון לכל בית
vo = N.new('ShaderNodeTexVoronoi'); vo.name = 'v114_bayit_cell'; vo.inputs['Scale'].default_value = 0.14
L.new(geo.outputs['Position'], vo.inputs['Vector'])
cr = N.new('ShaderNodeValToRGB'); cr.name = 'v114_bayit_tint'
cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.55, 0.54, 0.52, 1)
cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (0.95, 0.90, 0.82, 1)
sep = N.new('ShaderNodeSeparateColor'); sep.name = 'v114_sep'
L.new(vo.outputs['Color'], sep.inputs['Color']); L.new(sep.outputs['Red'], cr.inputs['Fac'])
mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.name = 'v114_bayit_mul'
mul.inputs['Factor'].default_value = 1.0
L.new(CR(last), CA(mul)); L.new(cr.outputs['Color'], CB(mul))
# (ב) גגות
nz = N.new('ShaderNodeSeparateXYZ'); nz.name = 'v114_nz'; L.new(geo.outputs['Normal'], nz.inputs['Vector'])
rf = N.new('ShaderNodeMapRange'); rf.name = 'v114_roof_mask'
rf.inputs['From Min'].default_value = 0.70; rf.inputs['From Max'].default_value = 0.80
L.new(nz.outputs['Z'], rf.inputs['Value'])
rn = N.new('ShaderNodeTexNoise'); rn.name = 'v114_roof_noise'; rn.inputs['Scale'].default_value = 0.6; rn.inputs['Detail'].default_value = 6.0
L.new(geo.outputs['Position'], rn.inputs['Vector'])
rc = N.new('ShaderNodeValToRGB'); rc.name = 'v114_roof_col'
rc.color_ramp.elements[0].position = 0.35; rc.color_ramp.elements[0].color = (0.11, 0.095, 0.08, 1)
rc.color_ramp.elements[1].position = 0.65; rc.color_ramp.elements[1].color = (0.20, 0.18, 0.15, 1)
L.new(rn.outputs['Fac'], rc.inputs['Fac'])
rmul = N.new('ShaderNodeMix'); rmul.data_type = 'RGBA'; rmul.blend_type = 'MULTIPLY'; rmul.name = 'v114_roof_tint'
rmul.inputs['Factor'].default_value = 1.0
L.new(rc.outputs['Color'], CA(rmul)); L.new(cr.outputs['Color'], CB(rmul))
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'v114_roof_mix'
L.new(rf.outputs['Result'], mx.inputs['Factor']); L.new(CR(mul), CA(mx)); L.new(CR(rmul), CB(mx))
L.new(CR(mx), bs.inputs['Base Color'])
for l in list(L):
    if l.to_node == bs and l.to_socket.name == 'Roughness': L.remove(l)
bs.inputs['Roughness'].default_value = 0.9
o['v114'] = 'finding 11/18: separate house material – per-house tint, earthen flat roofs; look only'
sc['model_version'] = 'v114'
bpy.ops.wm.save_mainfile(filepath=f)
print('v114 saved')
