# v116 – סבב הענן, 16.12.2026 11:50. מראה בלבד; שום מידה ושום גאומטריה לא שונו. רק החומר ground_earth (ground_terrain).
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v116_karka_aerial.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 11: קרקע ההרים היא תמונת rock_surface אדמדמה (אחרי v109 – חיוורת, אבל עדיין משטח אחיד בלי סלע ובלי צמחייה),
#   ומשתכפלת כל 12 אמות – מרחוק נקראת כחצץ אחיד.
# התיקון: מרקם CC0 חדש – Poly Haven 'aerial_grass_rock' (Rob Tuytel, CC0; צילום אווירי של סלע אפור ועשב, 15x15 מ'),
#   assets/tex/aerial_grass_rock_diff_2k.jpg. מתאים להרי יהודה: סלע גיר אפור עם כתמי עשב.
#   * קנה: אריח 32 אמות (כ-15 מ', כמו הצילום), ועוד דגימה שנייה בקנה 97 אמות בסיבוב 37°, מעורבבות לפי רעש
#     בקנה ~400 אמות – כדי שהאריח לא ייראה כמשבצות מרחוק.
#   * העשב בצילום ירוק-צהוב עז: רוויה 0.55, ומעט חימום לעבר הקש (סוף הקיץ/הסתיו – ההרים יבשים ברובם).
#   * כתמי בהירות גדולים (רעש ~250 אמות, 0.8–1.1) – טבע ולא משטח אחיד.
#   ה-Mix (הכפלה בגוון הגיר, 0.6) וה-avach_v89 נשארו.
import bpy, sys, math
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v116': print('already v116'); sys.exit(0)
assert sc.get('model_version') == 'v115', sc.get('model_version')
m = bpy.data.materials['ground_earth']; nt = m.node_tree; N = nt.nodes; L = nt.links
import os
texp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'tex', 'aerial_grass_rock_diff_2k.jpg')
img = bpy.data.images.load(os.path.abspath(texp), check_existing=True)
tc = N['Texture Coordinate']; mp = N['Mapping']; it = N['Image Texture']; hs = N['v109_gir']
it.image = img
s1 = 1.0 / 32.0
for i in range(3): mp.inputs['Scale'].default_value[i] = s1
# דגימה שנייה
mp2 = N.new('ShaderNodeMapping'); mp2.name = 'v116_map2'
mp2.inputs['Rotation'].default_value[2] = math.radians(37)
for i in range(3): mp2.inputs['Scale'].default_value[i] = 1.0 / 97.0
mp2.inputs['Location'].default_value[0] = 13.7
L.new(tc.outputs['Object'], mp2.inputs['Vector'])
it2 = N.new('ShaderNodeTexImage'); it2.name = 'v116_img2'; it2.image = img; it2.interpolation = it.interpolation
L.new(mp2.outputs['Vector'], it2.inputs['Vector'])
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v116_mix_noise'
nz.inputs['Scale'].default_value = 1.0 / 400.0; nz.inputs['Detail'].default_value = 3.0
L.new(tc.outputs['Object'], nz.inputs['Vector'])
mr = N.new('ShaderNodeMapRange'); mr.name = 'v116_mix_fac'
mr.inputs['From Min'].default_value = 0.40; mr.inputs['From Max'].default_value = 0.60
L.new(nz.outputs['Fac'], mr.inputs['Value'])
mx = N.new('ShaderNodeMix'); mx.name = 'v116_mix_ab'; mx.data_type = 'RGBA'
L.new(mr.outputs['Result'], mx.inputs['Factor'])
A = [i for i in mx.inputs if i.name == 'A' and i.type == 'RGBA'][0]
B = [i for i in mx.inputs if i.name == 'B' and i.type == 'RGBA'][0]
L.new(it.outputs['Color'], A); L.new(it2.outputs['Color'], B)
R = [o for o in mx.outputs if o.type == 'RGBA'][0]
L.new(R, hs.inputs['Color'])
hs.inputs['Hue'].default_value = 0.49      # מעט לעבר הצהוב (קש)
hs.inputs['Saturation'].default_value = 0.55
hs.inputs['Value'].default_value = 1.0
# כתמי בהירות גדולים
nz2 = N.new('ShaderNodeTexNoise'); nz2.name = 'v116_bright_noise'
nz2.inputs['Scale'].default_value = 1.0 / 250.0; nz2.inputs['Detail'].default_value = 2.0
L.new(tc.outputs['Object'], nz2.inputs['Vector'])
mr2 = N.new('ShaderNodeMapRange'); mr2.name = 'v116_bright'
mr2.inputs['To Min'].default_value = 0.8; mr2.inputs['To Max'].default_value = 1.1
L.new(nz2.outputs['Fac'], mr2.inputs['Value'])
gmix = N['Mix']
outlink = [l for l in L if l.from_node == gmix and l.to_node.name == 'Principled BSDF'][0]
to = outlink.to_socket; L.remove(outlink)
sc2 = N.new('ShaderNodeVectorMath'); sc2.name = 'v116_bright_scale'; sc2.operation = 'SCALE'
L.new([o for o in gmix.outputs if o.type == 'RGBA'][0], sc2.inputs[0]); L.new(mr2.outputs['Result'], sc2.inputs['Scale'])
L.new(sc2.outputs['Vector'], to)
sc['model_version'] = 'v116'
bpy.ops.wm.save_mainfile(filepath=f)
print('v116 ok')
