# v248 – סבב הענן 26.12.2026 22:35. הערת הבודק בבדיקה החוזרת של v247 (data/checker_2026-12-26_v246_moked.md, "הערות לא מעכבות" 1):
#   ב-v247 סף הפשפש היה בגובה רצפת הבית (16.5) והמשקוף ב-20, ולכן המעבר הפנוי היה 3.5 אמות בלבד – בדיוק גובה כהן במודל,
#   בעוד ש-v39 קבע לפשפש 4 אמות "מעט מעל גובה כהן".
# התיקון (בלי מידה חדשה): מדרגה פנימית בתוך עובי הקיר. רצפת המעבר בפשפש (y 103.5..104.5, x ‎-171..-169) יורדת ל-16,
#   גובה רצפת העזרה ותחתית דלת הפשפש של v39. המעבר הפנוי חוזר ל-4 אמות (16..20), ומן הבית יורדים חצי אמה אל המעבר.
#   רצפת הבית (16.5), הדלת, הקיר והרובד – בלי שינוי.
# תיקון תיאור: בהערת v247 (שורה 7) נכתב "שתי אמות מכל צד"; הרווח בין קטעי הרובד הוא x ‎-172..-168 – אמה פנויה מכל צד של פשפש ברוחב 2.
# מקור: תמיד א,ג ("פתח את הפשפש ונכנס מבית המוקד לעזרה"); מידות א,ז; רמב"ם בית הבחירה ח,יא. מידת הפשפש – v39 (הנחת מודל).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v248_moked_saf_pishpash.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os
from mathutils import Vector as V
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v248' and not test: print('already v248'); sys.exit(0)
assert sc.get('model_version') == 'v247', sc.get('model_version')
def bbox(ob):
    return tuple(tuple(round(fn(v[i] for v in [ob.matrix_world @ V(c) for c in ob.bound_box]), 4) for i in range(3)) for fn in (min, max))
o = bpy.data.objects['moked__m_ffffff_0.00_0.90_tex']; me = o.data; bb0 = bbox(o)
assert o.matrix_world.is_identity or all(abs(o.matrix_world[i][j] - (1 if i == j else 0)) < 1e-6 for i in range(4) for j in range(4)), 'expects identity matrix'
door = bpy.data.objects['moked_door_azara']; db = bbox(door)
DX0, DX1, DZ0, DZ1 = db[0][0], db[1][0], db[0][2], db[1][2]
assert (DX0, DX1, DZ0, DZ1) == (-171.0, -169.0, 16.0, 20.0), db
OLD, NEW = 16.5, 16.0
arc = o.copy(); arc.data = me.copy(); arc.name = arc.data.name = 'archv247_moked__m_ffffff_0.00_0.90_tex'
col = bpy.data.collections.get('archive_v247') or bpy.data.collections.new('archive_v247')
if col.name not in sc.collection.children: sc.collection.children.link(col)
col.objects.link(arc); arc.hide_render = arc.hide_viewport = True
bm = bmesh.new(); bm.from_mesh(me); E = 1e-3
def fb(fc):
    vs = [v.co for v in fc.verts]
    return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
def inpass(m, M):  # face lies inside the wicket passage footprint (x DX0..DX1, y 103.5..104.5)
    return m[0] > DX0 - E and M[0] < DX1 + E and m[1] > 103.5 - E and M[1] < 104.5 + E
moved = {'jamb': 0, 'sill': 0, 'outer_low': 0}; sill_faces = []
for fc in bm.faces:
    m, M = fb(fc)
    if not inpass(m, M): continue
    n = fc.normal
    if abs(n.x) > 0.9 and abs(m[2] - OLD) < E and abs(M[2] - DZ1) < E and (abs(m[0] - DX0) < E or abs(m[0] - DX1) < E):
        k = 'jamb'
    elif n.z > 0.9 and abs(m[2] - OLD) < E and abs(M[2] - OLD) < E:
        k = 'sill'
    elif abs(n.y) > 0.9 and n.y < 0 and abs(m[1] - 103.5) < E and abs(M[1] - 103.5) < E and abs(M[2] - OLD) < E:
        k = 'outer_low'
    else:
        continue
    if k == 'sill': sill_faces.append(fc)
    else:
        for v in fc.verts:
            if abs(v.co.z - OLD) < E: v.co.z = NEW
    moved[k] += 1
assert moved == {'jamb': 2, 'sill': 1, 'outer_low': 1}, moved
# riser of the step on the inner face (y 104.5, z 16..16.5): in v247 the inner face had no part below the sill
mat = sill_faces[0].material_index
# the passage floor at 16 is the azara floor itself (ezratKohanim, z 16, runs under the wall); the old sill face is removed, not lowered,
# so that two coplanar floors do not overlap (T-413). The v247 mesh is kept in archive_v247.
bmesh.ops.delete(bm, geom=sill_faces, context='FACES_ONLY')
has_riser = any(abs(fc.normal.y - 1) < 0.1 and inpass(*fb(fc)) and abs(fb(fc)[0][1] - 104.5) < E and fb(fc)[0][2] < NEW + E and fb(fc)[1][2] > OLD - E for fc in bm.faces)
if not has_riser:
    vs = [bm.verts.new(V(p)) for p in ((DX0, 104.5, NEW), (DX1, 104.5, NEW), (DX1, 104.5, OLD), (DX0, 104.5, OLD))]
    fc = bm.faces.new(vs); fc.normal_update()
    if fc.normal.y < 0: fc.normal_flip()
    fc.material_index = mat; moved['riser'] = 1
bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
assert bbox(o) == bb0
o['version'] = 'v248'
o['v248'] = 'מדרגה פנימית בפשפש לעזרה: רצפת המעבר בתוך עובי הקיר ב-16 (רצפת העזרה), המעבר הפנוי 4 אמות כמידת v39. תמיד א,ג; מידות א,ז; רמב"ם בית הבחירה ח,יא.'
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
# inside the passage, the floor is now at 16
for yy in (103.55, 104.0, 104.45):
    h = sc.ray_cast(dg, V((-170, yy, 19)), V((0, 0, -1)))
    assert h[0] and abs(h[1].z - NEW) < 0.02, (yy, h[0] and h[4].name, h[0] and tuple(h[1]))
# the step: from inside the passage at z 16.25, looking into the house (+y), the riser closes the step at y 104.5; at z 16.7 from the house the ray reaches the door leaf
h = sc.ray_cast(dg, V((-170, 103.9, 16.25)), V((0, 1, 0)))
assert h[0] and abs(h[1].y - 104.5) < 0.02 and h[2].y > 0.9, (h[0] and h[4].name, h[0] and tuple(h[1]), h[0] and tuple(h[2]))
h = sc.ray_cast(dg, V((-170, 108.0, 16.7)), V((0, -1, 0)))
assert h[0] and h[4].name == 'moked_door_azara', (h[0] and h[4].name, h[0] and tuple(h[1]))
# free height in the passage: from 16 up to the lintel at 20
h = sc.ray_cast(dg, V((-170, 104.0, 16.05)), V((0, 0, 1)))
assert h[0] and abs(h[1].z - DZ1) < 0.02, (h[0] and h[4].name, h[0] and tuple(h[1]))
# room floor unchanged
h = sc.ray_cast(dg, V((-170, 106.0, 19)), V((0, 0, -1)))
assert h[0] and abs(h[1].z - OLD) < 0.02, (h[0] and h[4].name, h[0] and tuple(h[1]))
if not test:
    sc['model_version'] = 'v248'
    sc['v248_note'] = 'beit hamoked: inner step in the azara wicket - passage floor inside the wall thickness lowered to 16 (azara floor), free height back to 4 (v39). No measure changed. Tamid 1,3; Middot 1,7; Rambam BH 8,11.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v248' if not test else 'test', outp, moved)
