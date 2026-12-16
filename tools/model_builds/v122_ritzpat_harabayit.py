# v122 – סבב הענן, 16.12.2026 21:35. מראה בלבד; שום מידה ושום גאומטריה לא שונו.
# שימוש: python3 -I tools/model_builds/v122_ritzpat_harabayit.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 11 ברחבה (TP17d, TP01e; ריצות 49848402666, 49861770911): רחבת הר הבית נראית כרצפה מלאכותית –
#   כל הלוחות באותו גוון בדיוק, והאריח (T-056, 4.5 אמות: שתי שורות של לוחות 2.25 אמות בחילוף חצי לוח)
#   חוזר על עצמו בלי שום הבדל עד האופק.
#   הסיבה: הפאות העליונות של har__m_ffffff_0.00_0.90_tex (z 0) בחומר limestone_warm, המשותף ל-23 עצמים
#   (כתלים, מעלות); הגיוון היחיד בו הוא רעש בקנה ~17 אמות בטווח 0.90–1.0.
#   התיקון: חומר נפרד har_ritzpa_v122 (עותק של limestone_warm) לפאות העליונות של הר הבית בלבד, ובו:
#   (1) גוון אקראי לכל לוח – מזהה הלוח מחושב מאותו מיפוי של T-056 (שורה = floor(2y·0.222),
#       עמודה = floor(2x·0.222 + חצי בשורות הזוגיות)), כך שגבול הגוון נופל בדיוק על המישק; בהירות 0.90–1.06
#       וגוון חם/קר קל; (2) שחיקה ואבק בקנה גדול (~30 אמות) – כתמים חמים-אפורים עד 18%;
#   (3) חספוס מעט גבוה יותר בכתמי השחיקה. הכתלים והמעלות נשארו ב-limestone_warm.
#   אין מקור לגוון אבני הרחבה; זה מראה בלבד (אבן מקומית, ריצוף – פסחים סד,ב "עזרה... מרוצפת" לעזרה בלבד).
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v122': print('already v122'); sys.exit(0)
assert sc.get('model_version') == 'v121', sc.get('model_version')

src = bpy.data.materials['limestone_warm']
m = src.copy(); m.name = 'har_ritzpa_v122'
T = m.node_tree; N = T.nodes; L = T.links
S = 0.2222222  # herod_map scale (4.5 amot per tile)
assert abs(N['herod_map'].inputs['Scale'].default_value[0] - S) < 1e-3

def node(t, name, x, y, **kw):
    n = N.new(t); n.name = name; n.label = name; n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math(name, op, x, y, a=None, b=None):
    n = node('ShaderNodeMath', name, x, y, operation=op)
    if a is not None: n.inputs[0].default_value = a
    if b is not None: n.inputs[1].default_value = b
    return n

geo = N['Geometry']
sep = node('ShaderNodeSeparateXYZ', 'v122_sep', -1400, -900)
L.new(geo.outputs['Position'], sep.inputs[0])
# row
ry = math('v122_ry', 'MULTIPLY', -1200, -800, b=2 * S); L.new(sep.outputs['Y'], ry.inputs[0])
row = math('v122_row', 'FLOOR', -1050, -800); L.new(ry.outputs[0], row.inputs[0])
par = math('v122_par', 'FLOORED_MODULO', -900, -800, b=2.0); L.new(row.outputs[0], par.inputs[0])
off = math('v122_off', 'MULTIPLY_ADD', -750, -800)  # (par * -0.5) + 0.5 -> 0.5 on even rows
off.inputs[1].default_value = -0.5; off.inputs[2].default_value = 0.5; L.new(par.outputs[0], off.inputs[0])
cx = math('v122_cx', 'MULTIPLY_ADD', -750, -950)
cx.inputs[1].default_value = 2 * S; L.new(sep.outputs['X'], cx.inputs[0]); L.new(off.outputs[0], cx.inputs[2])
col = math('v122_col', 'FLOOR', -600, -950); L.new(cx.outputs[0], col.inputs[0])
cmb = node('ShaderNodeCombineXYZ', 'v122_cell', -450, -880)
L.new(col.outputs[0], cmb.inputs['X']); L.new(row.outputs[0], cmb.inputs['Y'])
wn = node('ShaderNodeTexWhiteNoise', 'v122_white', -300, -880, noise_dimensions='3D')
L.new(cmb.outputs[0], wn.inputs['Vector'])
bri = node('ShaderNodeMapRange', 'v122_bri', -120, -800)
bri.inputs['To Min'].default_value = 0.90; bri.inputs['To Max'].default_value = 1.06
L.new(wn.outputs['Value'], bri.inputs['Value'])
# slight warm/cool per slab: white-noise colour pulled toward grey
tint = node('ShaderNodeMix', 'v122_tint', 60, -950, data_type='RGBA', blend_type='MIX')
tint.inputs['Factor'].default_value = 0.06
tint.inputs['A'].default_value = (0.5, 0.5, 0.5, 1)
L.new(wn.outputs['Color'], tint.inputs['B'])
tint2 = node('ShaderNodeVectorMath', 'v122_tint2', 230, -950, operation='SCALE')
tint2.inputs['Scale'].default_value = 2.0
L.new(tint.outputs['Result'], tint2.inputs[0])
# large-scale wear / dust
wear = node('ShaderNodeTexNoise', 'v122_wear', -300, -1150)
wear.inputs['Scale'].default_value = 0.033; wear.inputs['Detail'].default_value = 4.0
wear.inputs['Roughness'].default_value = 0.6
L.new(geo.outputs['Position'], wear.inputs['Vector'])
wr = node('ShaderNodeMapRange', 'v122_wear_r', -120, -1150)
wr.inputs['From Min'].default_value = 0.48; wr.inputs['From Max'].default_value = 0.70
wr.inputs['To Min'].default_value = 0.0; wr.inputs['To Max'].default_value = 0.18
L.new(wear.outputs['Fac'], wr.inputs['Value'])

# chain: old base colour -> * slab brightness -> * slab tint -> mix toward dust
base_link = [l for l in L if l.to_node.name == 'Principled BSDF' and l.to_socket.name == 'Base Color'][0]
old = base_link.from_socket; L.remove(base_link)
m1 = node('ShaderNodeMix', 'v122_mul_bri', 420, -700, data_type='RGBA', blend_type='MULTIPLY')
m1.inputs['Factor'].default_value = 1.0
L.new(old, m1.inputs['A']); L.new(bri.outputs['Result'], m1.inputs['B'])
m2 = node('ShaderNodeMix', 'v122_mul_tint', 600, -700, data_type='RGBA', blend_type='MULTIPLY')
m2.inputs['Factor'].default_value = 1.0
L.new(m1.outputs['Result'], m2.inputs['A']); L.new(tint2.outputs[0], m2.inputs['B'])
m3 = node('ShaderNodeMix', 'v122_dust', 780, -700, data_type='RGBA', blend_type='MIX')
m3.inputs['B'].default_value = (0.47, 0.42, 0.35, 1)
L.new(wr.outputs['Result'], m3.inputs['Factor'])
L.new(m2.outputs['Result'], m3.inputs['A'])
L.new(m3.outputs['Result'], N['Principled BSDF'].inputs['Base Color'])
# roughness: a bit rougher where dusty
rl = [l for l in L if l.to_node.name == 'Principled BSDF' and l.to_socket.name == 'Roughness'][0]
ro = rl.from_socket; L.remove(rl)
ra = math('v122_rough', 'ADD', 780, -1000); L.new(ro, ra.inputs[0]); L.new(wr.outputs['Result'], ra.inputs[1])
ra.use_clamp = True
L.new(ra.outputs[0], N['Principled BSDF'].inputs['Roughness'])

o = bpy.data.objects['har__m_ffffff_0.00_0.90_tex']
me = o.data
o.data.materials.append(m)
idx = len(o.data.materials) - 1
n = 0
for p in me.polygons:
    if p.normal.z > 0.9 and abs(p.center.z) < 0.05 and o.material_slots[p.material_index].material.name == 'limestone_warm':
        p.material_index = idx; n += 1
print('plaza faces', n)
assert n >= 10
sc['model_version'] = 'v122'
bpy.ops.wm.save_mainfile(filepath=f)
print('v122 ok')
