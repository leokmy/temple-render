# v251 – סבב הענן 27.12.2026 03:35. מראה בלבד, בלי מידה חדשה ובלי שינוי מידה.
# ממצא 89: בפנורמה TP36 (בתוך בית המוקד) התקרה נראית שטוחה, ואילו המשנה אומרת "בית המוקד כפה" (תמיד א,א; מידות א,ח),
#   ובברטנורא שם: "לא היתה עליה אלא כפה... עשויה בארץ" (הערת הבודק 1). הסיבה: הכיפה של v38 (moked__m_ffffff_0.00_0.60_tex, חצי כדור ברדיוס 8 על הגג בגובה 40)
#   יושבת על גבי לוח תקרה אטום (37.5–40) של גוף הבית, ובבסיסה תוף סגור (תיבה 40–40.6), ולכן מבפנים אין לה זכר.
#   התיקון: פתח עגול בלוח התקרה ובתוף, ברדיוס 7.6, במרכז הכיפה – כך שמן האולם רואים את חלל הכיפה מלמטה.
#   גבולות גוף הבית ושל הכיפה לא השתנו (assert), ולכן גם בדיקות measure_guard של v38 (מידה, חצי בקודש וחצי בחול, הכיפה מעל האולם) לא השתנו.
#   הנחת מודל חזותית (אין לה מקור, ואינה מידה של הדגם): רדיוס הפתח 7.6, כדי שיישאר מן התוף שפה של 0.4–0.8 שעליה הכיפה נשענת.
#   קו כותל העזרה (y 112.5–117.5) שעובר באולם עד 33.5 לא נגע (azara__*): הוא נשאר כקורה שמתחת לכיפה, כמו ב-v246.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v251_moked_kippa_mibifnim.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os
from mathutils import Vector as V
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v251' and not test: print('already v251'); sys.exit(0)
assert sc.get('model_version') == 'v250', sc.get('model_version')
def bbox(ob):
    return tuple(tuple(round(fn(v[i] for v in [ob.matrix_world @ V(c) for c in ob.bound_box]), 4) for i in range(3)) for fn in (min, max))

col = bpy.data.collections.get('archive_v250') or bpy.data.collections.new('archive_v250')
if col.name not in sc.collection.children: sc.collection.children.link(col)

BODY, DOME = 'moked__m_ffffff_0.00_0.90_tex', 'moked__m_ffffff_0.00_0.60_tex'
CX, CY, R_OPEN = -170.0, 115.0, 7.6
body, dome = bpy.data.objects[BODY], bpy.data.objects[DOME]
bb_body, bb_dome = bbox(body), bbox(dome)
assert bb_body == ((-182.0, 103.5, 6.0), (-158.0, 126.5, 40.0)), bb_body
assert abs((bb_dome[0][0] + bb_dome[1][0]) / 2 - CX) < 1e-3 and abs((bb_dome[0][1] + bb_dome[1][1]) / 2 - CY) < 1e-3, bb_dome

def cyl(z0, z1):
    me = bpy.data.meshes.new('v251_cut'); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=R_OPEN, radius2=R_OPEN, depth=z1 - z0)
    for v in bm.verts: v.co += V((CX, CY, (z0 + z1) / 2))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('v251_cut', me); sc.collection.objects.link(ob); return ob

def archive(o):
    arc = o.copy(); arc.data = o.data.copy(); arc.name = arc.data.name = 'archv250_' + o.name
    for c in list(arc.users_collection): c.objects.unlink(arc)
    col.objects.link(arc); arc.hide_render = arc.hide_viewport = True

def cut(o, z0, z1):
    c = cyl(z0, z1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    md = o.modifiers.new('v251_cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c; md.solver = 'EXACT'; md.use_hole_tolerant = True
    bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.data.objects.remove(c, do_unlink=True)

archive(body); archive(dome)
cut(body, 37.4, 40.1)          # לוח התקרה של האולם
# בכיפה: רק התוף (התיבה 40–40.6) נחתך; קליפת חצי הכדור פתוחה מלמטה ואינה נוגעת בגליל עד 40.1 (z>=39.98)
# הקליפה פתוחה (לא סגורה), ולכן החיתוך הבוליאני נעשה על התוף לבדו: מפרידים את 6 פאות התוף לעצם זמני, חותכים, ומחברים בחזרה.
bm = bmesh.new(); bm.from_mesh(dome.data)
ring = [fc for fc in bm.faces if all(39.99 <= v.co.z <= 40.61 for v in fc.verts) and len(fc.verts) == 4
        and all(abs(abs(v.co.x - CX) - 8.4) < 1e-3 and abs(abs(v.co.y - CY) - 8.4) < 1e-3 for v in fc.verts)]
assert len(ring) == 6, len(ring)
rbm = bmesh.new(); vm = {}
for fc in ring:
    rbm.faces.new([vm.setdefault(v.index, rbm.verts.new(v.co)) for v in fc.verts])
bmesh.ops.delete(bm, geom=ring, context='FACES')
bm.to_mesh(dome.data); bm.free()
rme = bpy.data.meshes.new('v251_ring'); rbm.to_mesh(rme); rbm.free()
for m in dome.data.materials: rme.materials.append(m)
rob = bpy.data.objects.new('v251_ring', rme); sc.collection.objects.link(rob)
cut(rob, 39.9, 40.7)
bpy.ops.object.select_all(action='DESELECT')
rob.select_set(True); dome.select_set(True); bpy.context.view_layer.objects.active = dome
bpy.ops.object.join()
assert bbox(body) == bb_body, ('body bbox changed', bbox(body))
assert bbox(dome) == bb_dome, ('dome bbox changed', bbox(dome))
NOTE = 'ממצא 89: "בית המוקד כפה" (תמיד א,א) – פתח עגול ברדיוס 7.6 בתקרת האולם ובתוף, כדי שהכיפה תיראה מבפנים; רדיוס הפתח – הנחת מודל חזותית. הגבולות לא השתנו.'
for o in (body, dome): o['v251'] = NOTE; o['version'] = 'v251'

bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
# מן האולם, משני צדי קורת הכותל, מבט למעלה – פוגע בכיפה מבפנים (מעל 40), לא בתקרה השטוחה
for y in (108.8, 110.0, 120.0, 121.5):
    h = sc.ray_cast(dg, V((CX, y, 20.0)), V((0, 0, 1)))
    assert h[0] and h[4].name == DOME and h[1].z > 40.5, (y, h[0] and h[4].name, h[0] and tuple(h[1]))
# מחוץ לפתח התקרה נשארת 37.5
for p in ((-178.5, 110.0), (-161.5, 120.0), (-170.0, 106.0)):
    h = sc.ray_cast(dg, V((p[0], p[1], 20.0)), V((0, 0, 1)))
    assert h[0] and h[4].name == BODY and abs(h[1].z - 37.5) < 0.02, (p, h[0] and h[4].name, h[0] and tuple(h[1]))
# קורת הכותל באמצע לא נגעה
h = sc.ray_cast(dg, V((CX, CY, 20.0)), V((0, 0, 1)))
assert h[0] and h[4].name.startswith('azara') and abs(h[1].z - 33.5) < 0.02, (h[0] and h[4].name, h[0] and tuple(h[1]))
# מבחוץ, מלמעלה – הכיפה עצמה, ובשולי הגג – הגג ב-40
h = sc.ray_cast(dg, V((CX, CY, 80.0)), V((0, 0, -1)))
assert h[0] and h[4].name == DOME and abs(h[1].z - 48.0) < 0.05, (h[0] and h[4].name, h[0] and tuple(h[1]))
h = sc.ray_cast(dg, V((-170.0, 104.5, 80.0)), V((0, 0, -1)))
assert h[0] and abs(h[1].z - 40.0) < 0.02, (h[0] and h[4].name, h[0] and tuple(h[1]))
# אין סדק בין שפת התוף ללוח: קרן אופקית בגובה 40.3 מן הפתח החוצה פוגעת בתוף
h = sc.ray_cast(dg, V((CX, 108.0, 40.3)), V((-1, 0, 0)))
assert h[0] and h[4].name == DOME and abs(h[1].x - (CX - (R_OPEN**2 - 7.0**2) ** 0.5)) < 0.1, (h[0] and h[4].name, h[0] and tuple(h[1]))

if not test:
    sc['model_version'] = 'v251'
    sc['v251_note'] = 'appearance only: a round opening (r 7.6, model assumption) in the hall ceiling slab and the dome drum of beit hamoked, so the dome (v38) is seen from inside ("beit hamoked kippah", Tamid 1,1; finding 89). Outer bounds unchanged. No measure changed.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v251' if not test else 'test', outp)
