# v264 – סבב הענן 27.12.2026 16:34. מראה בלבד: שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v264_tavla_shayish_moked.py work/model.blend [--test] [--out X.blend]
#
# ממצא 86 (ענן 26.12 21:34): הטבלה ברצפת בית המוקד (moked_tavla_maftechot) לבנה ושטוחה מדי לעומת הרצפה – בתקריב
# (A/B מקומי 640x360/16, V264a/b) היא נראית כדף נייר מונח על הרצפה. בדיקה ב-bpy: החומר marble_tavla_v55 הוא Principled
# בלבד, בסיס 0.9/0.89/0.86 אחיד, בלי שום מרקם; הקופסה 1x1x0.1 בפינות חדות לגמרי.
# התיקון (רק לטבלה הזאת; החומר הישן נשאר לשאר המשתמשים בו):
#   (א) חומר חדש marble_tavla_moked_v264: שיש בגוון שנהב חם וכהה יותר (0.60–0.68), עורקים אפורים דקים (Wave מעוות ברעש),
#       עננות עדינה, ברק משתנה (חספוס 0.25–0.42), ולכלוך ושחיקה בשוליים ובחריץ שסביב הטבלה (לפי קואורדינטות Generated);
#   (ב) מגדיר Bevel ברוחב 0.008 (שלושה מקטעים) – הקצוות תופסים אור. הגבולות (תיבה 1x1, ראש ב-16.51) לא משתנים: assert.
# מקור לטבלה, ללא שינוי: מידות א,ט "ומקום היה שם, אמה על אמה, וטבלא של שיש וטבעת היתה קבועה בה" (M146).
# גוון השיש, העורקים והשחיקה – הנחת מודל חזותית (אין להם מקור, ואינם מידה של הדגם).
import bpy, sys, mathutils

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v264' and not test: print('already v264'); sys.exit(0)
assert sc.get('model_version') == 'v263', sc.get('model_version')

ob = D.objects['moked_tavla_maftechot']
assert len(ob.data.polygons) == 6 and ob.material_slots[0].material.name == 'marble_tavla_v55' and not ob.modifiers


def bbox(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg); m = e.to_mesh()
    vs = [o.matrix_world @ v.co for v in m.vertices]
    r = ([min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)])
    e.to_mesh_clear(); return r


b0 = bbox(ob); co0 = [tuple(v.co) for v in ob.data.vertices]

m = D.materials.new('marble_tavla_moked_v264'); m.use_nodes = True
nt = m.node_tree; N = nt.nodes; L = nt.links
bs = N['Principled BSDF']
tc = N.new('ShaderNodeTexCoord')
# עורקים: Wave בפסים, מעוות, בקואורדינטות העצם (קנה בעולם – הטבלה אמה על אמה)
wave = N.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'DIAGONAL'
wave.inputs['Scale'].default_value = 1.2; wave.inputs['Distortion'].default_value = 7.0
wave.inputs['Detail'].default_value = 6.0; wave.inputs['Detail Scale'].default_value = 1.4
wave.inputs['Detail Roughness'].default_value = 0.62
L.new(tc.outputs['Object'], wave.inputs['Vector'])
vr = N.new('ShaderNodeValToRGB'); vr.name = 'v264_veins'
vr.color_ramp.elements[0].position = 0.0; vr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1)
vr.color_ramp.elements[1].position = 0.05; vr.color_ramp.elements[1].color = (1, 1, 1, 1)
L.new(wave.outputs['Fac'], vr.inputs['Fac'])
# עננות
noi = N.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = 3.5; noi.inputs['Detail'].default_value = 5.0
noi.inputs['Roughness'].default_value = 0.6
L.new(tc.outputs['Object'], noi.inputs['Vector'])
cr = N.new('ShaderNodeValToRGB'); cr.name = 'v264_cloud'
cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (0.58, 0.54, 0.46, 1)
cr.color_ramp.elements[1].position = 0.70; cr.color_ramp.elements[1].color = (0.68, 0.645, 0.57, 1)
L.new(noi.outputs['Fac'], cr.inputs['Fac'])
mixv = N.new('ShaderNodeMix'); mixv.data_type = 'RGBA'; mixv.blend_type = 'MIX'
L.new(vr.outputs['Color'], mixv.inputs['Factor'])
mixv.inputs['A'].default_value = (0.50, 0.48, 0.44, 1)   # עורק אפור
L.new(cr.outputs['Color'], mixv.inputs['B'])
# שוליים: מרחק מן הקצה ב-xy של Generated (0..1 בתיבה)
sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs['Vector'])
def mth(op, a=None, b=None):
    n = N.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
dx = mth('MINIMUM', sep.outputs['X'], mth('SUBTRACT', 1.0, sep.outputs['X']))
dy = mth('MINIMUM', sep.outputs['Y'], mth('SUBTRACT', 1.0, sep.outputs['Y']))
d = mth('MINIMUM', dx, dy)
edge = N.new('ShaderNodeMapRange'); edge.interpolation_type = 'SMOOTHSTEP'; edge.name = 'v264_edge'
L.new(d, edge.inputs['Value']); edge.inputs['From Min'].default_value = 0.0; edge.inputs['From Max'].default_value = 0.06
edge.inputs['To Min'].default_value = 0.0; edge.inputs['To Max'].default_value = 1.0
# רעש לשוליים לא סדורים
en = N.new('ShaderNodeTexNoise'); en.inputs['Scale'].default_value = 14.0; en.inputs['Detail'].default_value = 3.0
L.new(tc.outputs['Object'], en.inputs['Vector'])
edgen = mth('MULTIPLY', edge.outputs['Result'], mth('ADD', 0.6, mth('MULTIPLY', en.outputs['Fac'], 0.8)))
edgec = mth('MINIMUM', edgen, 1.0)
grime = N.new('ShaderNodeMix'); grime.data_type = 'RGBA'; grime.blend_type = 'MULTIPLY'
L.new(mth('SUBTRACT', 1.0, edgec), grime.inputs['Factor'])
L.new(mixv.outputs['Result'], grime.inputs['A'])
grime.inputs['B'].default_value = (0.74, 0.70, 0.64, 1)
L.new(grime.outputs['Result'], bs.inputs['Base Color'])
# חספוס: 0.25–0.42 בעננות, 0.6 בשוליים
rr = N.new('ShaderNodeMapRange'); L.new(noi.outputs['Fac'], rr.inputs['Value'])
rr.inputs['From Min'].default_value = 0.3; rr.inputs['From Max'].default_value = 0.7
rr.inputs['To Min'].default_value = 0.25; rr.inputs['To Max'].default_value = 0.42
rough = N.new('ShaderNodeMix'); rough.data_type = 'FLOAT'
L.new(mth('SUBTRACT', 1.0, edgec), rough.inputs['Factor'])
L.new(rr.outputs['Result'], rough.inputs['A']); rough.inputs['B'].default_value = 0.6
L.new(rough.outputs['Result'], bs.inputs['Roughness'])
# שריטות שחיקה עדינות (בליטה חלשה)
bn = N.new('ShaderNodeTexNoise'); bn.inputs['Scale'].default_value = 40.0; bn.inputs['Detail'].default_value = 4.0
L.new(tc.outputs['Object'], bn.inputs['Vector'])
bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.04; bump.inputs['Distance'].default_value = 0.002
L.new(bn.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], bs.inputs['Normal'])
bs.inputs['Specular IOR Level'].default_value = 0.5
m['v264'] = 'ממצא 86: שיש שנהב חם עם עורקים, עננות, שוליים שחוקים ומלוכלכים; הנחת מודל חזותית'

ob.material_slots[0].material = m
bv = ob.modifiers.new('v264_bevel', 'BEVEL'); bv.width = 0.008; bv.segments = 3; bv.limit_method = 'ANGLE'
for p in ob.data.polygons: p.use_smooth = False
ob['v264'] = 'חומר marble_tavla_moked_v264 ו-Bevel 0.008 (מראה בלבד); הקודקודים והגבולות לא זזו'

b1 = bbox(ob)
assert [tuple(v.co) for v in ob.data.vertices] == co0
assert all(abs(a - b) < 1e-4 for a, b in zip(b0[0] + b0[1], b1[0] + b1[1])), (b0, b1)
print('bbox', [round(x, 3) for x in b1[0] + b1[1]])

if not test:
    sc['model_version'] = 'v264'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v264 ok', outp)
