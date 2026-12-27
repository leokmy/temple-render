# v269 – סבב הענן 27.12.2026 22:34. מראה בלבד: שום מידה שב-measure_guard לא שונתה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v269_reviit_erez.py work/model.blend [--test] [--out X.blend]
#
# ממצא 105: על שמונת העמודים הננסים שבבית המטבחיים עמדו "רביעין של ארז על גביהן" (מידות ג,ה; תמיד ג,ה).
#   בדגם הקורות הישרות שעל הננסים (nanasim__m_ffffff_0.00_0.80_tex, שמונה תיבות 3.2x0.6x0.4, z 20–20.4) היו בחומר limestone_ashlar – אבן ולא ארז.
#   הרמב"ם בפירוש המשנה (תמיד ג,ה): "ורביעית של ארז – אדנים של ארז, רוצה לומר עצים עגולות" – עגול; עץ נפרד לכל עמוד הוא הסקת הדגם מן הרמב"ם (מול "מתוחה מעמוד זה לעמוד זה").
#   הדעה האחרת (מלאכת שלמה שם, "יש לומר"): רביעית "מתוחה מעמוד זה לעמוד זה". הדגם הולך כרמב"ם: עץ עגול נפרד על כל ננס.
#   התיקון: כל תיבה מוחלפת בגליל עגול באורכה (3.2), בקוטר 0.4 (גובה התיבה), במרכז התיבה ובתוכה; חומר ארז cedar_reviit_v269
#   (עותק של milat_wood בגוון אדמדם). הננסים (nanasim__m_ffffff_0.00_0.70_tex, ש-measure_guard מודד) והאונקליות לא זזו (assert).
#   קוטר העץ וגוונו – הנחת מודל חזותית, אין להם שיעור במקורות.
import bpy, bmesh, sys
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v269' and not test: print('already v269'); sys.exit(0)
assert sc.get('model_version') == 'v268', sc.get('model_version')

def snap(n):
    o = D.objects[n]; return [tuple(o.matrix_world @ v.co) for v in o.data.vertices]
keep = {n: snap(n) for n in ('nanasim__m_ffffff_0.00_0.70_tex', 'nanasim__m_444444_0.60_0.50_')}

ob = D.objects['nanasim__m_ffffff_0.00_0.80_tex']
assert ob.data.users == 1 and [s.material.name for s in ob.material_slots] == ['limestone_ashlar']
mw = ob.matrix_world.copy(); inv = mw.inverted()
bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
W = [mw @ v.co for v in bm.verts]
ymin, ymax = min(v.y for v in W), max(v.y for v in W); zmin, zmax = min(v.z for v in W), max(v.z for v in W)
xs = sorted({round(v.x, 3) for v in W})
starts = xs[0::2]; ends = xs[1::2]
assert len(starts) == 8 and all(abs(e - s - 3.2) < 1e-3 for s, e in zip(starts, ends)), xs
bm.free()
r = (zmax - zmin) / 2; yc = (ymin + ymax) / 2; zc = (zmin + zmax) / 2
assert abs(r - 0.2) < 1e-3 and r <= (ymax - ymin) / 2
bm = bmesh.new()
uvl = bm.loops.layers.uv.new('UVMap')
for s, e in zip(starts, ends):
    L = e - s
    m = Matrix.Translation(((s + e) / 2, yc, zc)) @ Matrix.Rotation(1.5707963, 4, 'Y')
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r, radius2=r, depth=L, matrix=inv @ m, calc_uvs=True)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for fc in bm.faces: fc.smooth = len(fc.verts) == 4
me = ob.data
bm.to_mesh(me); bm.free()
Wn = [mw @ v.co for v in me.vertices]
assert min(v.x for v in Wn) >= xs[0] - 1e-4 and max(v.x for v in Wn) <= xs[-1] + 1e-4
assert min(v.y for v in Wn) >= ymin - 1e-4 and max(v.y for v in Wn) <= ymax + 1e-4
assert min(v.z for v in Wn) >= zmin - 1e-4 and max(v.z for v in Wn) <= zmax + 1e-4

src = D.materials['milat_wood']
mat = D.materials.get('cedar_reviit_v269') or src.copy()
mat.name = 'cedar_reviit_v269'
hsv = mat.node_tree.nodes['Hue/Saturation/Value']
hsv.inputs['Hue'].default_value = 0.47      # מעט לאדום – ארז
hsv.inputs['Saturation'].default_value = 1.15
hsv.inputs['Value'].default_value = 0.8
me.materials.clear(); me.materials.append(mat)
ob['v269'] = 'ממצא 105: רביעין של ארז (מידות ג,ה) – עצים עגולות כרמב"ם בפירוש המשנה תמיד ג,ה; חומר cedar_reviit_v269; מראה בלבד'
for n, v in keep.items(): assert snap(n) == v, n

if not test:
    sc['model_version'] = 'v269'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v269 ok', outp, len(me.polygons))
