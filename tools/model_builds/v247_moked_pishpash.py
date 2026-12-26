# v247 – סבב הענן 26.12.2026 21:34. תיקון לפי הבודק ההלכתי (data/checker_2026-12-26_v246_moked.md, ממצא מעכב 3):
#   ב-v246 החלק הדרומי של בית המוקד נעשה פנים הבית, אבל הקיר הדרומי נשאר אטום מאחורי הפשפש לעזרה (moked_door_azara, v39),
#   והרובד הדרומי החדש עבר לפני הפשפש.
# התיקון (בלי מידה חדשה):
#   1. נחתך פתח הפשפש בקיר הדרומי (y 103.5..104.5), באותו רוחב ובאותו גובה כמו הפשפש של v39: x ‎-171..-169, עד z 20.
#      הסף בגובה רצפת הבית (16.5), חצי אמה מעל רצפת העזרה (16), כמו בהערת v53. דלת הפשפש (v39) נשארת על הפנים החיצוניות, סגורה.
#   2. הרובד הדרומי (v246) פוצל לשני קטעים משני צדי הפשפש: x ‎-176..-172 ו-‎-168..-164 (אמה פנויה מכל צד של הפשפש, רווח של 4 אמות).
#      הקטע הישן נשמר בארכיון. על הרובד שבחלק שבקודש אין מושיבים ואין משכיבים דמויות, כי "אין ישיבה בעזרה" (רמב"ם בית הבחירה ז,ו).
# מקור: תמיד א,ג ("פתח את הפשפש ונכנס מבית המוקד לעזרה"); מידות א,ז ("אחד פתוח לחיל ואחד פתוח לעזרה"); רמב"ם בית הבחירה ח,יא;
#   מידות א,ח; תמיד א,א ("בית גדול היה מוקף רובדין של אבן"); רמב"ם בית הבחירה ה,ט; ח,ה. מידת הפשפש – v39 (הנחת מודל).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v247_moked_pishpash.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os
from mathutils import Vector as V
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v247' and not test: print('already v247'); sys.exit(0)
assert sc.get('model_version') == 'v246', sc.get('model_version')
def bbox(ob):
    return tuple(tuple(round(fn(v[i] for v in [ob.matrix_world @ V(c) for c in ob.bound_box]), 4) for i in range(3)) for fn in (min, max))
o = bpy.data.objects['moked__m_ffffff_0.00_0.90_tex']; me = o.data; bb0 = bbox(o)
door = bpy.data.objects['moked_door_azara']; db = bbox(door)
DX0, DX1, DZ1 = db[0][0], db[1][0], db[1][2]
assert (DX0, DX1, DZ1) == (-171.0, -169.0, 20.0), db
SILL = 16.5
arc = o.copy(); arc.data = me.copy(); arc.name = arc.data.name = 'archv246_moked__m_ffffff_0.00_0.90_tex'
col = bpy.data.collections.get('archive_v246') or bpy.data.collections.new('archive_v246')
if col.name not in sc.collection.children: sc.collection.children.link(col)
col.objects.link(arc); arc.hide_render = arc.hide_viewport = True
bm = bmesh.new(); bm.from_mesh(me); E = 1e-3
def fb(fc):
    vs = [v.co for v in fc.verts]
    return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
def find(yv, ny):
    r = [fc for fc in bm.faces if abs(fb(fc)[0][1] - yv) < E and abs(fb(fc)[1][1] - yv) < E and fc.normal[1] * ny > 0.5
         and fb(fc)[0][0] < DX0 + E and fb(fc)[1][0] > DX1 - E and fb(fc)[0][2] < SILL + E and fb(fc)[1][2] > DZ1 - E]
    assert len(r) == 1, (yv, len(r)); return r[0]
fo = find(103.5, -1); fi = find(104.5, +1)
mo, Mo = fb(fo); mi, Mi = fb(fi); mat = fo.material_index
bmesh.ops.delete(bm, geom=[fo, fi], context='FACES_ONLY')
new = []
def rect(axis, val, a0, a1, b0, b1, want):
    o2 = [i for i in range(3) if i != axis]; pts = []
    for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)):
        p = [0, 0, 0]; p[axis] = val; p[o2[0]] = a; p[o2[1]] = b; pts.append(V(p))
    fc = bm.faces.new([bm.verts.new(p) for p in pts]); fc.normal_update()
    if fc.normal.dot(V(want)) < 0: fc.normal_flip()
    fc.material_index = mat; new.append(fc)
for (yv, ny, m, M) in ((103.5, -1, mo, Mo), (104.5, +1, mi, Mi)):
    rect(1, yv, m[0], DX0, m[2], M[2], (0, ny, 0)); rect(1, yv, DX1, M[0], m[2], M[2], (0, ny, 0))
    rect(1, yv, DX0, DX1, m[2], SILL, (0, ny, 0)) if m[2] < SILL - E else None
    rect(1, yv, DX0, DX1, DZ1, M[2], (0, ny, 0))
rect(0, DX0, 103.5, 104.5, SILL, DZ1, (1, 0, 0)); rect(0, DX1, 103.5, 104.5, SILL, DZ1, (-1, 0, 0))
rect(2, DZ1, DX0, DX1, 103.5, 104.5, (0, 0, -1)); rect(2, SILL, DX0, DX1, 103.5, 104.5, (0, 0, 1))
bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
assert bbox(o) == bb0
o['version'] = 'v247'
o['v247'] = 'פתח הפשפש לעזרה נחתך בקיר הדרומי (x -171..-169, z 16.5..20, כמידת v39). תמיד א,ג; מידות א,ז; רמב"ם בית הבחירה ח,יא.'
# split the southern rovad around the wicket
r = bpy.data.objects['moked_rovdin_darom_v246']; rb = bbox(r)
assert rb == ((-176.0, 104.5, 16.5), (-164.0, 105.5, 17.5)), rb
for c in list(r.users_collection): c.objects.unlink(r)
col.objects.link(r); r.name = 'archv246_moked_rovdin_darom'; r.hide_render = r.hide_viewport = True
src = bpy.data.objects['moked_rovdin']
parts = []
for nm, x0, x1 in (('moked_rovdin_darom_maarav_v247', -176.0, -172.0), ('moked_rovdin_darom_mizrach_v247', -168.0, -164.0)):
    p = src.copy(); p.data = src.data.copy(); p.name = p.data.name = nm
    for c in src.users_collection: c.objects.link(p)
    p.hide_render = p.hide_viewport = False
    sb = bbox(src); sx = (x1 - x0) / (sb[1][0] - sb[0][0])
    p.scale = (src.scale[0] * sx, src.scale[1], src.scale[2]); bpy.context.view_layer.update()
    b = bbox(p); p.location = p.location + V((x0 - b[0][0], 104.5 - b[0][1], 0)); bpy.context.view_layer.update()
    assert bbox(p) == ((x0, 104.5, 16.5), (x1, 105.5, 17.5)), (nm, bbox(p))
    p['v247'] = 'רובד אבן לאורך הקיר הדרומי, משני צדי הפשפש – "מוקף רובדין של אבן" (מידות א,ח; תמיד א,א). בחלק שבקודש: בלי דמויות יושבות או ישנות (רמב"ם בית הבחירה ז,ו).'
    parts.append(p)
dg = bpy.context.evaluated_depsgraph_get()
h = sc.ray_cast(dg, V((-170, 108, 18)), V((0, -1, 0)))
assert h[0] and h[4].name == 'moked_door_azara', (h[0] and h[4].name, h[0] and tuple(h[1]))
for x in (-174, -166):
    h = sc.ray_cast(dg, V((x, 105.0, 19)), V((0, 0, -1)))
    assert h[0] and h[4].name.startswith('moked_rovdin_darom_') and abs(h[1].z - 17.5) < 0.02, (x, h[0] and h[4].name)
if not test:
    sc['model_version'] = 'v247'
    sc['v247_note'] = 'beit hamoked: wicket to the azara cut through the south wall (x -171..-169, z 16.5..20, v39 size); southern rovad split in two around it. No measure changed. Tamid 1,3; Middot 1,7; Rambam BH 8,11.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v247' if not test else 'test', outp, 'new faces', len(new))
