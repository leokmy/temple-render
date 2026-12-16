# v118 – סבב הענן, 16.12.2026 13:55. מראה בלבד; שום מידה ושום גאומטריה לא שונו. רק החומרים zayit_alva_v97 (צמרות) ו-zayit_geza_v97 (גזעים).
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v118_zayit_achor.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 25 (TP20g, ריצה 49778006653): בשולי הצמרת הקרובה "שברים כהים מרחפים". הסיבה: דרך חורי v117 (Alpha בשוליים)
#   הקרן מגיעה לפאה האחורית (Backfacing) של אותו גוש – פנים הגוש בצל מוחלט, ולכן כתם שחור.
#   התיקון: בקרני מצלמה בלבד, פאה אחורית שקופה (Alpha 0) – החור נפתח באמת אל מה שמאחור (שמיים, גושים אחרים).
#   בקרני צל ואור מוחזר – בלי שינוי (הצל של v117 נשאר).
#   במרכז הגוש הפאה הקדמית אטומה ומסתירה את האחורית, ולכן שם אין שינוי.
# ממצא 26 (אותו פריים): הגזעים נקראים כמקלות לבנים-גיר בשמש הבוקר שמאחורי המצלמה. אלבדו הקליפה היה 0.17 (ליניארי) אחיד.
#   קליפת זית בוגר אפורה-חומה כהה ומנומרת; אלבדו ~0.08–0.12. עכשיו בסיס 0.085–0.125 ברעש (קנה 1.5, נקודות חזזית
#   בהירות מעט), חספוס 0.95 כמקודם. הבליטה של v111 לא נגעה.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v118': print('already v118'); sys.exit(0)
assert sc.get('model_version') == 'v117', sc.get('model_version')

# --- ממצא 25: צמרות ---
m = bpy.data.materials['zayit_alva_v97']; N = m.node_tree.nodes; L = m.node_tree.links
bsdf = N['Principled BSDF']; al = N['v117_alpha']
assert bsdf.inputs['Alpha'].is_linked
geo = N.new('ShaderNodeNewGeometry'); geo.name = 'v118_geo'
lp = N.new('ShaderNodeLightPath'); lp.name = 'v118_lightpath'
mul = N.new('ShaderNodeMath'); mul.name = 'v118_achor_cam'; mul.operation = 'MULTIPLY'
L.new(geo.outputs['Backfacing'], mul.inputs[0]); L.new(lp.outputs['Is Camera Ray'], mul.inputs[1])
inv = N.new('ShaderNodeMath'); inv.name = 'v118_lo_achor'; inv.operation = 'SUBTRACT'
inv.inputs[0].default_value = 1.0; L.new(mul.outputs['Value'], inv.inputs[1])
fin = N.new('ShaderNodeMath'); fin.name = 'v118_alpha'; fin.operation = 'MULTIPLY'
L.new(al.outputs['Value'], fin.inputs[0]); L.new(inv.outputs['Value'], fin.inputs[1])
L.new(fin.outputs['Value'], bsdf.inputs['Alpha'])

# --- ממצא 26: גזעים ---
g = bpy.data.materials['zayit_geza_v97']; GN = g.node_tree.nodes; GL = g.node_tree.links
gb = GN['Principled BSDF']; assert not gb.inputs['Base Color'].is_linked
tc = GN.new('ShaderNodeTexCoord'); tc.name = 'v118_tc'
nz = GN.new('ShaderNodeTexNoise'); nz.name = 'v118_klipa_tzeva'
nz.inputs['Scale'].default_value = 1.5; nz.inputs['Detail'].default_value = 6.0; nz.inputs['Roughness'].default_value = 0.6
GL.new(tc.outputs['Object'], nz.inputs['Vector'])
rp = GN.new('ShaderNodeValToRGB'); rp.name = 'v118_klipa_ramp'
e = rp.color_ramp.elements
e[0].position = 0.35; e[0].color = (0.085, 0.078, 0.065, 1.0)
e[1].position = 0.70; e[1].color = (0.125, 0.122, 0.110, 1.0)
GL.new(nz.outputs['Fac'], rp.inputs['Fac'])
GL.new(rp.outputs['Color'], gb.inputs['Base Color'])

sc['model_version'] = 'v118'
bpy.ops.wm.save_mainfile(filepath=f)
print('v118 ok')
