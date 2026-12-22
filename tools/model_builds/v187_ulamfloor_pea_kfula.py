# v187 – סבב הענן 22.12.2026 03:35. מראה בלבד: שום קודקוד ושום מידה לא השתנו.
# ממצא בעין (תחנה חדשה TP31 – צפון הבית, תצוגה מקדימה מקומית): מלבן שחור גדול בבסיס כנף האולם הצפונית, ממערב.
# הסיבה (נבדק ברינדור A/B/C): הפאה המערבית של ulamFloor (x=-131, z 16–22, y -4.5..94.5) ופאת bayit__ באותו מישור בדיוק.
#   שתי פאות חופפות ב-Cycles נותנות שחור. כשמסתירים אחת מהן – כל אחת לבדה נראית תקין.
# התיקון: מסירים מ-ulamFloor רק את הפאה המערבית (הקודקודים נשארים, ולכן תיבת הגבול וכל בדיקות measure_guard לא משתנות).
#   פאת bayit__ באותו מקום ממשיכה להיראות (נבדק בקרניים על כל המישור לפני ההסרה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v187_ulamfloor_pea_kfula.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v187' and not test: print('already v187'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v186', sc.get('model_version')
o = D.objects['ulamFloor__m_ffffff_0.00_0.70_tex']
M = o.matrix_world; R = M.to_3x3()
west = [p.index for p in o.data.polygons if (R @ p.normal).normalized().x < -0.99 and abs((M @ p.center).x + 131.0) < 0.05]
assert len(west) == 1, west
# כיסוי: בלי ulamFloor, כל נקודה במישור הפאה (צד מערב) פוגעת ב-bayit__ ב-x=-131
hv_c = {c.name: c.hide_viewport for c in D.collections}; hv_o = {ob.name: ob.hide_viewport for ob in D.objects}
for c in D.collections: c.hide_viewport = c.hide_render
for ob in D.objects: ob.hide_viewport = ob.hide_render
o.hide_viewport = True
dg = bpy.context.evaluated_depsgraph_get()
bad = []
for y in [-4.0 + i * 2.0 for i in range(50)]:
    for z in [16.3, 17.5, 19.0, 20.5, 21.7]:
        r = sc.ray_cast(dg, Vector((-133.0, y, z)), Vector((1, 0, 0)))
        if not (r[0] and r[4].name.startswith('bayit__') and abs(r[1].x + 131.0) < 0.05): bad.append((y, z, r[4].name if r[0] else None))
o.hide_viewport = False
assert not bad, bad[:5]
bb0 = [tuple(M @ Vector(c)) for c in o.bound_box]; nv = len(o.data.vertices)
bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[west[0]]], context='FACES_ONLY')
bm.to_mesh(o.data); bm.free(); o.data.update()
assert len(o.data.vertices) == nv and [tuple(M @ Vector(c)) for c in o.bound_box] == bb0
o['v187'] = 'הוסרה הפאה המערבית החופפת לפאת bayit__ (שחור ב-Cycles; ממצא TP31); קודקודים ומידות לא שונו'
if not test: sc['model_version'] = 'v187'
for c in D.collections: c.hide_viewport = hv_c[c.name]  # נראות ה-viewport חוזרת כמו שהייתה
for ob in D.objects: ob.hide_viewport = hv_o[ob.name]
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v187 ok', outp)
