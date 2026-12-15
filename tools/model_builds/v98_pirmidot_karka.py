# v98 – סבב הענן, 15.12.2026 22:34. מראה בלבד; שום מידה של המקדש לא שונתה.
# שימוש: python3 -I tools/model_builds/v98_pirmidot_karka.py work/model.blend   (שומר את הקובץ במקומו)
# הממצא (TP20b הר הזיתים, ממצא 11): "פירמידה מרחפת קטנה" בשמים ו"קונוס לבן גבוה" על ההר.
# הבדיקה בהטלת קרניים מן המצלמה של TP20b:
#   - הפירמידה: ברשת part__m_ffffff_0.00_0.90_tex (105 קודקודים, 3 פירמידות על בסיס, 14–19 אמות, על ההרים סביב).
#     בסיסן גבוה מן הקרקע ב-75–100 אמות – מרחפות. התיקון: כל פירמידה יורדת אנכית עד שבסיסה שוקע 0.3 אמה בקרקע (ground_terrain), בלי שינוי צורה.
#   - הקונוס: איון של 18 קודקודים ברשת city (בסיס 4.8 אמות, גובה 13.8), בסיסו כ-2 אמות מעל הקרקע. יורד עד הקרקע.
import bpy, bmesh, sys
import numpy as np
from mathutils import Vector
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v98': print('already v98'); sys.exit(0)
assert sc.get('model_version') == 'v97', sc.get('model_version')
dg = bpy.context.evaluated_depsgraph_get()
terrain = bpy.data.objects['ground_terrain']
tinv = terrain.matrix_world.inverted()

def ground_z(x, y):
    o = tinv @ Vector((x, y, 2000)); d = (tinv.to_3x3() @ Vector((0, 0, -1))).normalized()
    hit, loc, n, i = terrain.ray_cast(o, d)
    assert hit, (x, y)
    return (terrain.matrix_world @ loc).z

def islands(bm):
    seen = set(); out = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; c = [v]; seen.add(v.index)
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y); c.append(y)
        out.append(c)
    return out

def drop(obname, select):
    ob = bpy.data.objects[obname]; mw = ob.matrix_world
    assert tuple(round(x, 4) for x in mw.to_scale()) == (1, 1, 1) and mw.to_translation().length < 1e-6
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    # מאחדים איים שחולקים אותה תיבה בציר xy (פירמידה + בסיסה)
    groups = {}
    for c in islands(bm):
        p = np.array([v.co[:] for v in c])
        if not select(p): continue
        key = tuple(np.round(np.r_[p.min(0)[:2], p.max(0)[:2]], 1))
        groups.setdefault(key, []).extend(c)
    n = 0
    for key, vs in groups.items():
        p = np.array([v.co[:] for v in vs]); zmin = p.min(0)[2]
        cx, cy = p.mean(0)[:2]
        g = min(ground_z(x, y) for x, y in [(cx, cy)] + [(p[i, 0], p[i, 1]) for i in range(0, len(p), 3)])
        dz = g - zmin - 0.3   # שוקע 0.3 אמה בקרקע: בלי פאות חופפות לקרקע (measure_guard T-413)
        if abs(dz) < 0.2: continue
        for v in vs: v.co.z += dz
        print(obname, 'xy', round(cx, 1), round(cy, 1), 'zmin', round(zmin, 1), '->', round(g, 1), 'dz', round(dz, 1)); n += 1
    bm.to_mesh(ob.data); ob.data.update(); bm.free()
    return n

n1 = drop('part__m_ffffff_0.00_0.90_tex', lambda p: p.min(0)[0] > 600 and len(p) in (17, 18))
n2 = drop('city__m_ffffff_0.00_0.95_', lambda p: len(p) == 18 and abs(p.mean(0)[0] - 1051.4) < 3 and abs(p.mean(0)[1] - 14.2) < 3)
print('dropped', n1, n2)
assert n1 == 3 and n2 == 1
sc['model_version'] = 'v98'
bpy.ops.wm.save_mainfile(filepath=f)
print('saved v98')
