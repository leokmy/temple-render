# v113 – סבב הענן, 16.12.2026 09:05. תיקון רינדור בלבד (כמו v95, T-1552): פאות חופפות בין בתי השערים של עזרת הנשים (engate__…)
#   לכותל עזרת הנשים (en__…). שום מידה ממקור לא שונתה.
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v113_engate_coplanar.py work/model.blend   (שומר את הקובץ במקומו)
#
# נמצא בבדיקת ענן 08:55 (פנורמת בדיקה מדרום-מזרח להר הבית, (205,‎-95,3.2)): פס שחור אנכי בפינה הדרומית-מזרחית של עזרת הנשים.
#   הטלת קרניים: פאה 32/33 של engate (x 107–112, y ‎-27.5, z 6–31) באותו מישור בדיוק כמו פני הכותל en (פאות 68/69) – z-fighting.
#   coplanar_baseline: 'en | engate': 16 זוגות ידועים.
# התיקון: כל פאה של engate שמקבילה לציר וחופפת בשטח לפאה של en באותו מישור ובאותו כיוון – קודקודיה זזים 0.03 אמה פנימה (נגד הנורמל),
#   כך שפני הכותל en נראים במקומה (אותו גוון אבן). 0.03 אמה – מתחת לכל דיוק מידה במודל (measure_guard עוקב).
import bpy, sys
from mathutils import Vector
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v113': print('already v113'); sys.exit(0)
assert sc.get('model_version') == 'v112', sc.get('model_version')
G = bpy.data.objects['engate__m_ffffff_0.00_0.90_tex']; E = bpy.data.objects['en__m_ffffff_0.00_0.90_tex']
def rects(o):
    mw = o.matrix_world; out = []
    for p in o.data.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        if abs(n[ax]) < 0.999: continue
        vs = [mw @ o.data.vertices[i].co for i in p.vertices]
        o1, o2 = [i for i in range(3) if i != ax]
        out.append((p.index, ax, 1 if n[ax] > 0 else -1, sum(v[ax] for v in vs) / len(vs),
                    min(v[o1] for v in vs), max(v[o1] for v in vs), min(v[o2] for v in vs), max(v[o2] for v in vs)))
    return out
er = rects(E); hit = []
for g in rects(G):
    for e in er:
        if g[1] == e[1] and g[2] == e[2] and abs(g[3] - e[3]) < 0.01:
            a = max(0, min(g[5], e[5]) - max(g[4], e[4])) * max(0, min(g[7], e[7]) - max(g[6], e[6]))
            if a > 0.05: hit.append(g); break
print('engate faces coplanar with en:', len(hit))
assert 0 < len(hit) <= 16
off = {}
me = G.data; inv = G.matrix_world.inverted().to_3x3()
for (pi, ax, sg, *_ ) in hit:
    d = Vector((0, 0, 0)); d[ax] = -0.03 * sg
    for vi in me.polygons[pi].vertices:
        cur = off.setdefault(vi, Vector((0, 0, 0)))
        cur[ax] = d[ax]
for vi, d in off.items():
    me.vertices[vi].co += inv @ d
me.update()
G['v113'] = 'render fix: faces coplanar with en__ moved 0.03 inward (z-fighting black strip, SE corner of ezrat nashim)'
sc['model_version'] = 'v113'
bpy.ops.wm.save_mainfile(filepath=f)
print('v113 saved; moved verts', len(off))
