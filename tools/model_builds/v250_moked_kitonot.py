# v250 – סבב הענן 27.12.2026 01:35. מראה בלבד, בלי מידה חדשה ובלי שינוי מידה.
# ממצא 88: שתי הלשכות שבחלק הדרומי (שבקודש) של בית המוקד – לשכת טלאי קרבן (מערבית-דרומית) ולשכת לחם הפנים (דרומית-מזרחית) –
#   נראו בפנורמה TP35 כשני גושי אבן אטומים בתוך האולם, ולא "כקיטונות פתוחות לטרקלין" (מידות א,ו).
#   הסיבה: ב-v38 נבנו כתיבות מלאות (6 פאות); אחרי שהחלק הדרומי נחלל ב-v246 הן עומדות בתוך האולם כגושים.
#   התיקון: חלל פנימי לכל לשכה ופתח פתוח אל האולם, בקיר הפונה אל אמצע החלק הדרומי (הלשכות פתוחות זו מול זו, משני צדי הטרקלין).
#   בנייה שלישית (הערת הבודק 1, data/checker_2026-12-27_v250_kitonot.md): הפתח הוזז ל-y 105.6..107.6, כי הרובד הדרומי (עד y 105.5) נכנס לתחתית הפתח.
#   בנייה שנייה: בבנייה הראשונה הפתח היה בקיר הצפוני, ובפריים V250a לא נראה כלל – הוא מוסתר מאחורי קצות הפתח שבקו כותל העזרה.
#   הגבולות החיצוניים של שתי הלשכות לא השתנו (assert), ולכן גם בדיקות measure_guard (v38: הלשכה בזווית שלה) לא השתנו.
#   הנחות מודל, חזותיות בלבד (אין להן מקור, ואינן מידה של הדגם): עובי הקיר הפנימי חצי אמה; תקרת החלל 24 (7.5 אמות מעל הרצפה);
#   פתח ברוחב 2 אמות ובגובה 4 אמות (כמעבר הפשפש, v39), בלי דלת, ומקום הפתח – כולם הנחת מודל.
#   רצפת החלל היא רצפת הבית (16.5, פאה של moked__m_ffffff_0.00_0.90_tex). החלל נחתך 0.1 אל תוך קירות הבית ואל מתחת לרצפה,
#   כדי שלא יהיו פאות חופפות (T-413): הפאות הנראות בצד הקיר והרצפה הן של גוף הבית.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v250_moked_kitonot.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os
from mathutils import Vector as V
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v250' and not test: print('already v250'); sys.exit(0)
assert sc.get('model_version') == 'v249', sc.get('model_version')
def bbox(ob):
    return tuple(tuple(round(fn(v[i] for v in [ob.matrix_world @ V(c) for c in ob.bound_box]), 4) for i in range(3)) for fn in (min, max))

col = bpy.data.collections.get('archive_v249') or bpy.data.collections.new('archive_v249')
if col.name not in sc.collection.children: sc.collection.children.link(col)

FLOOR, CEIL = 16.5, 24.0
# (name, expected bbox, cavity (min,max), doorway (min,max), direction from the hall centre to the chamber in x)
K = [
    ('moked_lishka_tlaim', ((-182.25, 103.25, 16.0), (-176.0, 108.5, 43.0)),
     ((-181.1, 104.4, FLOOR - 0.1), (-176.5, 108.0, CEIL)),
     ((-176.6, 105.6, FLOOR - 0.1), (-175.9, 107.6, FLOOR + 4.0)), -1),
    ('moked_lishka_lechem', ((-164.0, 103.25, 16.0), (-157.75, 108.5, 43.0)),
     ((-163.5, 104.4, FLOOR - 0.1), (-158.9, 108.0, CEIL)),
     ((-164.1, 105.6, FLOOR - 0.1), (-163.4, 107.6, FLOOR + 4.0)), 1),
]
def cutter(a, b):
    me = bpy.data.meshes.new('v250_cut'); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = V(((a[0] if v.co.x < 0 else b[0]), (a[1] if v.co.y < 0 else b[1]), (a[2] if v.co.z < 0 else b[2])))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('v250_cut', me); sc.collection.objects.link(ob); return ob

for name, bb_exp, cav, door, sx in K:
    o = bpy.data.objects[name]
    assert bbox(o) == bb_exp, (name, bbox(o))
    assert len(o.data.polygons) == 6, (name, len(o.data.polygons))
    arc = o.copy(); arc.data = o.data.copy(); arc.name = arc.data.name = 'archv249_' + name
    for c in list(arc.users_collection): c.objects.unlink(arc)
    col.objects.link(arc); arc.hide_render = arc.hide_viewport = True
    cuts = [cutter(*cav), cutter(*door)]
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    for c in cuts:
        md = o.modifiers.new('v250_cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c; md.solver = 'EXACT'
        bpy.ops.object.modifier_apply(modifier=md.name)
    for c in cuts: bpy.data.objects.remove(c, do_unlink=True)
    assert bbox(o) == bb_exp, (name, 'bbox changed', bbox(o))
    o['v250'] = 'ממצא 88: קיטון פתוח לטרקלין (מידות א,ו) – חלל ופתח 2x4 בקיר הפונה אל אמצע האולם; עובי קיר 0.5 ותקרה 24 – הנחת מודל חזותית. הגבולות לא השתנו.'
    o['version'] = 'v250'

bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
for name, bb_exp, cav, door, sx in K:
    cy = (door[0][1] + door[1][1]) / 2; face = -176.0 if sx < 0 else -164.0; back = -181.0 if sx < 0 else -159.0
    ix = (cav[0][0] + cav[1][0]) / 2
    # from the middle of the hall, through the doorway, one sees the far wall of the house (inside the chamber), not the block
    h = sc.ray_cast(dg, V((-170.0, cy, 18.0)), V((sx, 0, 0)))
    assert h[0] and h[4].name == 'moked__m_ffffff_0.00_0.90_tex' and abs(h[1].x - back) < 0.02, (name, h[0] and h[4].name, h[0] and tuple(h[1]))
    # beside the doorway the chamber's inner wall still stands
    h = sc.ray_cast(dg, V((-170.0, 104.9, 18.0)), V((sx, 0, 0)))
    assert h[0] and h[4].name == name and abs(h[1].x - face) < 0.02, (name, 'wall', h[0] and h[4].name, h[0] and tuple(h[1]))
    # inside: floor is the house floor (16.5), ceiling of the chamber at 24
    h = sc.ray_cast(dg, V((ix, cy, 20.0)), V((0, 0, -1)))
    assert h[0] and abs(h[1].z - FLOOR) < 0.02 and h[2].z > 0.9, (name, 'floor', h[0] and h[4].name, h[0] and tuple(h[1]))
    h = sc.ray_cast(dg, V((ix, cy, 20.0)), V((0, 0, 1)))
    assert h[0] and h[4].name == name and abs(h[1].z - CEIL) < 0.02 and h[2].z < -0.9, (name, 'ceil', h[0] and h[4].name, h[0] and tuple(h[1]))
    # door lintel at 20.5
    h = sc.ray_cast(dg, V((face + 0.25 * sx, cy, 17.0)), V((0, 0, 1)))
    assert h[0] and h[4].name == name and abs(h[1].z - (FLOOR + 4.0)) < 0.02, (name, 'lintel', h[0] and h[4].name, h[0] and tuple(h[1]))
# the wicket and its door are untouched
h = sc.ray_cast(dg, V((-170, 108.0, 17.5)), V((0, -1, 0)))
assert h[0] and h[4].name == 'moked_door_azara', (h[0] and h[4].name)

if not test:
    sc['model_version'] = 'v250'
    sc['v250_note'] = 'appearance only: the two southern chambers of beit hamoked (tlaim, lechem hapanim) hollowed with an open doorway to the hall, as kitonot open to the triclinium (Middot 1,6; finding 88). Outer bounds unchanged; wall 0.5, ceiling 24, doorway 2x4 are visual model assumptions. No measure changed.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v250' if not test else 'test', outp)
