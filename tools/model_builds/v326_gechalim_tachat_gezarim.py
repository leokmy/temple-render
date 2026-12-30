# v326 – סבב הענן 30.12.2026 10:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום עצם קיים לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v326_gechalim_tachat_gezarim.py work/model.blend [--test] [--out X.blend]
#
# ממצא 110 ג (הערה 4 של בודק v274 ושל בודק v277): משכב הגחלים (fire__ember_bed_T089) שוכב על רצפה לבנה ליד גזרי
#   המערכה הגדולה, ותחת הגזרים הרצפה נקייה וסיד לבן (V325a). אבל הכהן חותה "מן המאכלות הפנימיות" – מן הגחלים שבלב
#   האש – והעצים מסודרים על האש הדולקת. התיקון: עצם חדש fire__ember_under_logs_v326 – שכבה דקה ושטוחה של גחלים
#   ואפר מתחת לגזרי המערכה הגדולה (כל טביעת הגזרים ועוד כ-0.1–0.3 אמה סביב), גובה 24.836 (מעל הרצפה 24.833 ומתחת
#   למשכב 24.84). הגבול לא סדיר ונמוג בשקיפות (תכונה v326_edge, 0 בגבול ו-1 מ-0.4 אמה פנימה). חומר חדש
#   ember_under_logs_v326: פחם כהה ואפר אפור בכתמים, וסדקים כתומים חלשים רק בפנים, תחת הגזרים.
#   בדיקות: כל קודקוד בתוך משטח ראש המזבח (קרן כלפי מטה פוגעת ב-mizbeach, או בבסיס התפוח שעליו, בגובה 24.833±0.01); אין קודקוד מעל 24.84;
#   השכבה בתוך טביעת הגזרים ±0.4 אמה; שום עצם קיים לא זז.
#   מקורות: משנה תמיד א,ד ("חתה מן המאכלות הפנימיות"); רמב"ם תמידין ומוספין ב,יב ("וחותה מן הגחלים שנתאכלו בלב האש");
#   (בודק v326, הערה 1: תמיד א,ד ורמב"ם ב,יב הם אש הלילה; בצהריים הראיה הישירה – "אש תמיד תוקד על המזבח לא תכבה" (ויקרא ו,ו) ורמב"ם ב,יג.)
#   מקום המערכה הגדולה: תמיד ב,ד ("סדר המערכה גדולה מזרחה"); רמב"ם תמידין ומוספין ב,ז. צורת השכבה והחומר – הנחת מודל חזותית.
import bpy, bmesh, sys, math
import numpy as np
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v326test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v326' and not test: print('already v326'); sys.exit(0)
assert sc.get('model_version') == 'v325', sc.get('model_version')
assert 'fire__ember_under_logs_v326' not in D.objects

def snap():
    return {o.name: tuple(round(c, 5) for c in o.matrix_world.translation) for o in D.objects}
s0 = snap()

# טביעת הגזרים של המערכה הגדולה, מן הרשת עצמה
lg = D.objects['fire__logs_T084']; mw = lg.matrix_world
P = np.array([tuple(mw @ v.co) for v in lg.data.vertices])
g = P[(P[:, 0] > -70.5) & (P[:, 1] > 31.5) & (P[:, 1] < 40.5)]
x0, y0 = g[:, :2].min(0); x1, y1 = g[:, :2].max(0)
cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
MARG = 0.12
rx, ry = (x1 - x0) / 2 + MARG, (y1 - y0) / 2 + MARG
PW = 6.0; Z = 24.836; FADE = 0.4
print('footprint', round(x0, 2), round(x1, 2), round(y0, 2), round(y1, 2))

def rscale(a):  # גבול לא סדיר
    return 1.0 + 0.02 * math.sin(3 * a + 1.1) + 0.015 * math.sin(7 * a + 2.3) + 0.01 * math.sin(13 * a + 0.4)
def inside(x, y):  # מרחק משוער פנימה מן הגבול, באמות (שלילי בחוץ)
    dx, dy = x - cx, y - cy; a = math.atan2(dy / ry, dx / rx); k = rscale(a)
    q = (abs(dx / (rx * k)) ** PW + abs(dy / (ry * k)) ** PW) ** (1 / PW)
    return (1 - q) * min(rx, ry) * k

STEP = 0.1
nx = int(math.ceil(2 * rx * 1.08 / STEP)) + 1; ny = int(math.ceil(2 * ry * 1.08 / STEP)) + 1
xs = cx - rx * 1.08 + np.arange(nx) * STEP; ys = cy - ry * 1.08 + np.arange(ny) * STEP
bm = bmesh.new(); vid = {}
lay = bm.verts.layers.float.new('v326_edge')
rng = np.random.default_rng(326)
for i, x in enumerate(xs):
    for j, y in enumerate(ys):
        d = inside(x, y)
        if d < -0.01: continue
        v = bm.verts.new((x, y, Z)); v[lay] = max(0.0, min(1.0, d / FADE)); vid[(i, j)] = v
for i in range(nx - 1):
    for j in range(ny - 1):
        q = [vid.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
        if all(q): bm.faces.new(q)
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')  # קודקודים בודדים בתוך רשת חדשה שנבנית כאן – לא עצם קיים
for v in bm.verts:
    if v.is_boundary: v[lay] = 0.0
me = D.meshes.new('fire__ember_under_logs_v326'); bm.to_mesh(me); bm.free()
attr = me.attributes['v326_edge']
ob = D.objects.new('fire__ember_under_logs_v326', me); sc.collection.objects.link(ob)

# חומר
mat = D.materials.new('ember_under_logs_v326')
if not mat.node_tree: mat.use_nodes = True
mat.surface_render_method = 'DITHERED'
nt = mat.node_tree; N = nt.nodes; L = nt.links
bs = N['Principled BSDF']
tc = N.new('ShaderNodeTexCoord')
ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.6; ns.inputs['Detail'].default_value = 6
L.new(tc.outputs['Object'], ns.inputs['Vector'])
ramp = N.new('ShaderNodeValToRGB'); L.new(ns.outputs['Fac'], ramp.inputs['Fac'])
ramp.color_ramp.elements[0].position = 0.42; ramp.color_ramp.elements[0].color = (0.030, 0.027, 0.025, 1)
ramp.color_ramp.elements[1].position = 0.62; ramp.color_ramp.elements[1].color = (0.36, 0.35, 0.33, 1)
L.new(ramp.outputs['Color'], bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value = 0.95
vor = N.new('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 7.0
L.new(tc.outputs['Object'], vor.inputs['Vector'])
cr = N.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.0; cr.inputs['From Max'].default_value = 0.035
cr.inputs['To Min'].default_value = 1.0; cr.inputs['To Max'].default_value = 0.0
L.new(vor.outputs['Distance'], cr.inputs['Value'])
at = N.new('ShaderNodeAttribute'); at.attribute_name = 'v326_edge'
core = N.new('ShaderNodeMapRange'); core.inputs['From Min'].default_value = 0.6; core.inputs['From Max'].default_value = 1.0
L.new(at.outputs['Fac'], core.inputs['Value'])
dark = N.new('ShaderNodeMapRange'); dark.inputs['From Min'].default_value = 0.5; dark.inputs['From Max'].default_value = 0.42
L.new(ns.outputs['Fac'], dark.inputs['Value'])  # סדקים רק בפחם הכהה, לא באפר
m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L.new(cr.outputs['Result'], m1.inputs[0]); L.new(core.outputs['Result'], m1.inputs[1])
m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L.new(m1.outputs['Value'], m2.inputs[0]); L.new(dark.outputs['Result'], m2.inputs[1])
bs.inputs['Emission Color'].default_value = (1.0, 0.33, 0.06, 1)
m3 = N.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = 1.2
L.new(m2.outputs['Value'], m3.inputs[0]); L.new(m3.outputs['Value'], bs.inputs['Emission Strength'])
an = N.new('ShaderNodeTexNoise'); an.inputs['Scale'].default_value = 9.0; L.new(tc.outputs['Object'], an.inputs['Vector'])
af = N.new('ShaderNodeMath'); af.operation = 'MULTIPLY_ADD'
L.new(an.outputs['Fac'], af.inputs[0]); af.inputs[1].default_value = 0.5; af.inputs[2].default_value = -0.25
asum = N.new('ShaderNodeMath'); asum.operation = 'ADD'; asum.use_clamp = True
L.new(at.outputs['Fac'], asum.inputs[0]); L.new(af.outputs['Value'], asum.inputs[1])
L.new(asum.outputs['Value'], bs.inputs['Alpha'])
me.materials.append(mat)

# בדיקות
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
V = np.array([tuple(v.co) for v in me.vertices])
print('verts', len(V), 'faces', len(me.polygons), 'x', V[:, 0].min().round(2), V[:, 0].max().round(2), 'y', V[:, 1].min().round(2), V[:, 1].max().round(2))
assert len(me.polygons) > 3000
assert V[:, 2].max() <= 24.84 - 1e-4
fv = D.objects['fire__volume_T104_gedolah']; F = np.array([tuple(fv.matrix_world @ Vector(c)) for c in fv.bound_box])
assert (V[:, :2].min(0) >= np.array([x0, y0]) - 0.4).all() and (V[:, :2].max(0) <= np.array([x1, y1]) + 0.4).all(), (V[:, :2].min(0), F[:, :2].min(0), V[:, :2].max(0), F[:, :2].max(0))
ob.hide_set(True); bad = 0
bnd = [me.vertices[i].co for i, d in enumerate(attr.data) if d.value == 0.0]
for co in bnd[::3]:
    r = sc.ray_cast(dg, Vector((co.x, co.y, 24.9)), Vector((0, 0, -1)))
    # מעל לרצפה עשויים להיות גזרים/פירורים/משכב; מטילים מתחתיהם
    if not (r[0] and r[4].name.startswith(('mizbeach', 'tapuach_')) and abs(r[1].z - 24.833) < 0.01):
        r2 = sc.ray_cast(dg, Vector((co.x, co.y, 24.8345)), Vector((0, 0, -1)))
        if not (r2[0] and r2[4].name.startswith(('mizbeach', 'tapuach_')) and abs(r2[1].z - 24.833) < 0.01):
            bad += 1; print('off', round(co.x, 2), round(co.y, 2), r[4].name if r[0] else None, round(r[1].z, 3), r2[4].name if r2[0] else None, round(r2[1].z, 3))
ob.hide_set(False)
print('boundary checked', len(bnd[::3]), 'off-altar', bad)
assert bad == 0, 'השכבה יוצאת מראש המזבח'
s1 = snap(); s1.pop('fire__ember_under_logs_v326')
assert s0 == s1, 'עצם קיים זז'
ob['v326'] = 'שכבת גחלים ואפר מתחת לגזרי המערכה הגדולה (ממצא 110 ג); מראה בלבד'
if not test: sc['model_version'] = 'v326'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v326 OK ->', outp)
