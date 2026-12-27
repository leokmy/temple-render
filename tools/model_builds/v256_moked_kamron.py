# v256 – סבב הענן 27.12.2026 09:35. מראה בלבד, בלי מידה חדשה ובלי שינוי מידה.
# ממצא 90 חלק ב: בתוך בית המוקד התקרה שמחוץ לפתח הכיפה שטוחה (תחתית לוח התקרה של גוף הבית, z 37.5).
#   המשנה: "בית המוקד כפה" (תמיד א,א; מידות א,ח), וברטנורא שם: "לא היתה עליה אלא כפה... עשויה בארץ" (ומכאן, לפי פירושנו, שהבית מקורה בבנין קמור).
#   ורמב"ם בפירוש המשניות לתמיד א,א: "וכיפה היא ידועה שגגה דומה למקצת עגולה" – כלומר קשת מקטעית (בודק: data/checker_2026-12-27_v256_kamron.md).
#   התיקון: קמרון חבית שטוח (קשת מקטעית) מאבן גזית מתחת ללוח התקרה, על כל האולם (תוכנית הצלב שבין ארבע הקיטונות),
#   ציר הקמרון צפון-דרום (y), והוא נושא מן הכתלים המזרחי והמערבי. בפתח הכיפה (רדיוס 7.6, v251) הקמרון פתוח, ושפת הפתח
#   נסגרת בדופן אנכית עד הלוח, כך שמן האולם רואים קמרון רציף שעולה אל חלל הכיפה.
#   גבולות גוף הבית, הכיפה והקיטונות לא השתנו (assert), והקמרון כולו בתוך החלל הפנימי – בדיקות measure_guard של v38 לא משתנות.
#   הנחת מודל חזותית (אין לה מקור, ואינה מידה של הדגם): רגל הקשת בגובה 34.5 על הכתלים (x ±11 מן המרכז), שיא 37.2 בציר,
#   עובי 0.25. בקטעי הקצה (בין הקיטונות, |x|<=6) אותו חתך, ולכן הוא נשען על דפנות הקיטונות בגובה 36.4 בערך.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v256_moked_kamron.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os, math, random
from mathutils import Vector as V
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v256' and not test: print('already v256'); sys.exit(0)
assert sc.get('model_version') == 'v255', sc.get('model_version')
def bbox(ob):
    return tuple(tuple(round(fn(v[i] for v in [ob.matrix_world @ V(c) for c in ob.bound_box]), 3) for i in range(3)) for fn in (min, max))

BODY = 'moked__m_ffffff_0.00_0.90_tex'
assert bbox(bpy.data.objects[BODY]) == ((-182.0, 103.5, 6.0), (-158.0, 126.5, 40.0))
for k, b in (('tlaim', ((-182.25, 103.25, 16.0), (-176.0, 108.5, 43.0))), ('lechem', ((-164.0, 103.25, 16.0), (-157.75, 108.5, 43.0))),
             ('tevila', ((-182.25, 121.5, 6.0), (-176.0, 126.75, 43.0))), ('avanim', ((-164.0, 121.5, 6.0), (-157.75, 126.75, 43.0)))):
    assert bbox(bpy.data.objects['moked_lishka_' + k]) == b, k
assert bpy.data.objects.get('moked_kamron_v256') is None

CX, CY, R_OPEN = -170.0, 115.0, 7.6
X_IN, Y0, Y1, YL0, YL1, XL = 11.0, 104.5, 125.5, 108.5, 121.5, 6.0   # פנים גוף הבית; קווי הקיטונות
Z_SPR, Z_TOP, Z_SLAB, TH = 34.5, 37.2, 37.5, 0.25   # העובי נגמר מתחת ללוח (37.45), כדי שלא יחפוף לדופן הפתח של v251
S = Z_TOP - Z_SPR; RAD = (X_IN ** 2 + S ** 2) / (2 * S)
def zf(dx): return Z_TOP - (RAD - math.sqrt(RAD * RAD - dx * dx))
def inside(x, y):   # תוכנית הצלב: האולם בין הכתלים, בלי ארבע הקיטונות
    dx = abs(x - CX)
    if not (Y0 <= y <= Y1 and dx <= X_IN): return False
    return dx <= XL or YL0 <= y <= YL1

# רשת: קווי x ו-y כוללים את קווי הקיטונות, כדי שהשפות יהיו ישרות
xs = sorted(set([CX + X_IN * (i / 22.0) * 2 - X_IN for i in range(23)] + [CX - XL, CX + XL]))
ys = sorted(set([Y0 + (Y1 - Y0) * i / 42.0 for i in range(43)] + [YL0, YL1]))
bm = bmesh.new(); vid = {}
def vert(i, j):
    if (i, j) not in vid: x, y = xs[i], ys[j]; vid[(i, j)] = bm.verts.new((x, y, zf(x - CX)))
    return vid[(i, j)]
for i in range(len(xs) - 1):
    for j in range(len(ys) - 1):
        mx, my = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
        if not inside(mx, my): continue
        bm.faces.new((vert(i, j), vert(i, j + 1), vert(i + 1, j + 1), vert(i + 1, j)))   # נורמל כלפי מטה
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for fc in bm.faces:
    if fc.normal.z > 0: fc.normal_flip()
me = bpy.data.meshes.new('moked_kamron_v256'); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('moked_kamron_v256', me); sc.collection.objects.link(ob)
sd = ob.modifiers.new('th', 'SOLIDIFY'); sd.thickness = TH; sd.offset = -1.0   # כלפי מעלה (הנורמל פונה מטה)

# פתח הכיפה: חיתוך גליל ברדיוס 7.6
cm = bpy.data.meshes.new('v256_cut'); cb = bmesh.new()
bmesh.ops.create_cone(cb, cap_ends=True, segments=96, radius1=R_OPEN, radius2=R_OPEN, depth=6.0)
for v in cb.verts: v.co += V((CX, CY, 36.0))
cb.to_mesh(cm); cb.free(); cut = bpy.data.objects.new('v256_cut', cm); sc.collection.objects.link(cut)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.modifier_apply(modifier='th')
md = ob.modifiers.new('cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cut; md.solver = 'EXACT'
bpy.ops.object.modifier_apply(modifier='cut')
bpy.data.objects.remove(cut, do_unlink=True)

# דופן שפת הפתח: מן הקמרון עד הלוח (פונה פנימה, אל הציר)
bm = bmesh.new(); bm.from_mesh(ob.data); N = 96; ring = []
for k in range(N):
    a = 2 * math.pi * k / N; x, y = CX + R_OPEN * math.cos(a), CY + R_OPEN * math.sin(a)
    ring.append((bm.verts.new((x, y, zf(x - CX) - 0.02)), bm.verts.new((x, y, Z_SLAB))))
for k in range(N):
    a0, a1 = ring[k], ring[(k + 1) % N]
    fc = bm.faces.new((a0[0], a1[0], a1[1], a0[1])); fc.normal_update()
    c = fc.calc_center_median(); out = V((c.x - CX, c.y - CY, 0))
    if fc.normal.dot(out) > 0: fc.normal_flip()
bm.to_mesh(ob.data); bm.free()

body = bpy.data.objects[BODY]
# החומר של כותל העזרה (v145_gazit_ezrot, ממופה לפי מיקום העולם, עם מישקים גם בפאה הפונה מטה – v252).
ob.data.materials.clear()   # הבוליאני השאיר משבצת חומר ריקה
ob.data.materials.append(bpy.data.materials['v145_gazit_ezrot'])
for p in ob.data.polygons: p.material_index = 0
at = ob.data.attributes.new('v127_isl', 'FLOAT', 'FACE'); rnd = random.Random(256)
for d in at.data: d.value = rnd.random()
for p in ob.data.polygons: p.use_smooth = False
for c in list(ob.users_collection): c.objects.unlink(ob)
for c in body.users_collection: c.objects.link(ob)
ob['version'] = 'v256'
ob['v256'] = 'ממצא 90 חלק ב: קמרון חבית שטוח מאבן מתחת לתקרה השטוחה של אולם בית המוקד, פתוח אל הכיפה (בית המוקד כפה – תמיד א,א; ברטנורא). מראה בלבד; רגל 34.5 ושיא 37.2 הנחת מודל.'
bb = bbox(ob)
# העובי (Solidify) נכנס מעט לתוך הכתלים ולתוך הלוח (עד 0.2) – מוסתר בתוך הבנוי, ולא יוצא מגוף הבית
assert bb[0][0] >= -181.2 and bb[1][0] <= -158.8 and bb[0][1] >= Y0 - 1e-3 and bb[1][1] <= Y1 + 1e-3, bb
assert bb[0][2] >= Z_SPR - 0.05 and bb[1][2] <= Z_SLAB + 0.25, bb
assert bbox(body) == ((-182.0, 103.5, 6.0), (-158.0, 126.5, 40.0))
print('kamron bbox', bb, 'faces', len(ob.data.polygons), 'R', round(RAD, 3))
if not test:
    sc['model_version'] = 'v256'
    sc['v256_note'] = 'appearance only: shallow stone barrel vault (moked_kamron_v256) under the flat hall ceiling of beit hamoked, open to the dome (finding 90b). No measure changed; springing/crown are visual model assumptions.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v256' if not test else 'test', outp)
