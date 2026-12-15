# v102 – סבב הענן, 16.12.2026 00:35. מראה בלבד; שום מידה ושום גאומטריה לא שונו – רק החומר altar_lime_plaster.
# שימוש: python3 -I tools/model_builds/v102_sid_mizbeach.py work/model.blend   (שומר את הקובץ במקומו)
# ממצא 17: הסיד על המזבח, על הכבש ועל היסוד (altar_lime_plaster, 17 עצמים) נראה כפלסטיק לבן חלק (TP06e, ובדיקה
#   בענן 16.12 00:45). הסיבה: שני מרקמי הצבע (T-132 טיח, T-041 אבני שדה) כמעט אחידים – סטיית תקן 4.6 ו-5.1 מתוך 240,
#   והבליטה מן מפת הגובה חלשה (0.25). הלבן עצמו נכון (מידות ג,ד: "ומסיידין אותו פעמיים בשנה"; אבנים שלמות – מידות ג,ד),
#   לכן נוסף רק גיוון עדין בתוך הלבן: כתמיות רחבה של שכבות סיד (רעש בקנה 0.12 לאמה, ‎-14%..+3%), כתמים בינוניים (קנה 0.7, ‎-7%..+2%) וגרגיר דק (קנה 2.5),
#   חספוס משתנה בעקבות הכתמים, ובליטה דקה של טיח מוחלק בכף (רעש קנה 9, עוצמה 0.2) בשרשרת עם הבליטות הקיימות.
#   אין דם, אין פיח מומצא – רק מרקם הטיח.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v102': print('already v102'); sys.exit(0)
assert sc.get('model_version') == 'v101', sc.get('model_version')
m = bpy.data.materials['altar_lime_plaster']
nt = m.node_tree; N = nt.nodes; L = nt.links
bsdf = N['Principled BSDF']; geo = N['Geometry']; mix1 = N['Mix.001']; rmap = N['Map Range']; bump = N['Bump']
assert bsdf.inputs['Base Color'].links[0].from_node == mix1
assert bsdf.inputs['Roughness'].links[0].from_node == rmap

def noise(name, scale, detail, rough):
    n = N.new('ShaderNodeTexNoise'); n.name = name
    n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough
    L.new(geo.outputs['Position'], n.inputs['Vector']); return n

def mrange(name, src, a, b, lo=0.3, hi=0.7):
    r = N.new('ShaderNodeMapRange'); r.name = name; r.clamp = True
    r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi
    r.inputs['To Min'].default_value = a; r.inputs['To Max'].default_value = b
    L.new(src, r.inputs['Value']); return r

# כתמיות רחבה (שכבות סיד) וגרגיר דק – כופלים את הצבע הקיים
big = noise('v102_sid_big', 0.12, 4.0, 0.55); mid = noise('v102_sid_mid', 0.7, 5.0, 0.6); fine = noise('v102_sid_fine', 2.5, 3.0, 0.6)
big_r = mrange('v102_sid_big_r', big.outputs['Fac'], 0.86, 1.03)
mid_r = mrange('v102_sid_mid_r', mid.outputs['Fac'], 0.93, 1.02)
fine_r = mrange('v102_sid_fine_r', fine.outputs['Fac'], 0.95, 1.01)
mul = N.new('ShaderNodeMath'); mul.name = 'v102_sid_mul'; mul.operation = 'MULTIPLY'
L.new(big_r.outputs['Result'], mul.inputs[0]); L.new(mid_r.outputs['Result'], mul.inputs[1])
mul2 = N.new('ShaderNodeMath'); mul2.name = 'v102_sid_mul2'; mul2.operation = 'MULTIPLY'
L.new(mul.outputs['Value'], mul2.inputs[0]); L.new(fine_r.outputs['Result'], mul2.inputs[1])
cm = N.new('ShaderNodeMix'); cm.name = 'v102_sid_color'; cm.data_type = 'RGBA'; cm.blend_type = 'MULTIPLY'
cm.inputs['Factor'].default_value = 1.0
L.new(mix1.outputs['Result'], cm.inputs['A']); L.new(mul2.outputs['Value'], cm.inputs['B'])
L.new(cm.outputs['Result'], bsdf.inputs['Base Color'])

# חספוס: המקומות הבהירים (סיד טרי) מעט חלקים יותר
ra = N.new('ShaderNodeMath'); ra.name = 'v102_sid_rough'; ra.operation = 'ADD'
br = mrange('v102_sid_rough_r', big.outputs['Fac'], 0.06, -0.06)
L.new(rmap.outputs['Result'], ra.inputs[0]); L.new(br.outputs['Result'], ra.inputs[1])
L.new(ra.outputs['Value'], bsdf.inputs['Roughness'])

# בליטה דקה של טיח בכף, לפני הבליטות הקיימות
trowel = noise('v102_sid_trowel', 9.0, 6.0, 0.65)
tb = N.new('ShaderNodeBump'); tb.name = 'v102_sid_trowel_bump'
tb.inputs['Strength'].default_value = 0.2; tb.inputs['Distance'].default_value = 0.02
L.new(trowel.outputs['Fac'], tb.inputs['Height'])
vb = N['v93_avanim_bump']
L.new(tb.outputs['Normal'], vb.inputs['Normal'])
bump.inputs['Strength'].default_value = 0.4   # היה 0.25 – מפת הגובה של האבנים כמעט לא נראתה

sc['model_version'] = 'v102'
bpy.ops.wm.save_mainfile(filepath=f)
print('saved v102')
