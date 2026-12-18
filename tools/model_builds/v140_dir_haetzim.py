# v140 – סבב הענן, 18.12.2026 02:35. מראה בלבד: שום קודקוד ושום מידה קיימים לא שונו; נוספו עצמים חדשים בתוך לשכת העצים בלבד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v140_dir_haetzim.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 44 (ענן 01:34, TP24d): לשכת העצים (etzim) נראית כחצר ריקה – v132 שם ערימות רק לאורך הכותל הצפוני והמזרחי;
#   הכותל המערבי (פנים x=68) והדרומי (פנים y=73.5) ריקים. מידות ב,ה: "מזרחית צפונית, היא היתה לשכת דיר העצים, ששם
#   הכהנים בעלי מומין מתליעין את העצים" – "דיר" (מחסן) מלא עצים.
# התיקון: ארבע ערימות חדשות באותה שיטה כמו v132 (גזרים ניצבים לכותל, שורות במדרג), גבוהות במעט (7–8 שורות, עד כ-3 אמות),
#   שתיים לאורך הכותל המערבי ושתיים לאורך הדרומי, מחוץ לפתחים (נמדדו בהטלת קרניים: מערבי y 89.25..95.25, דרומי x 83.75..89.75)
#   ובמרחק מן הערימות הקיימות. אותם חומרי קליפה (v132_klipa_*, כולל הגיוון של v139 לכל עצם) וחתך (v132_chatach_etz).
# מקור סוגי העצים: "תאנה ואגוז ועץ שמן" (תמיד ב,ג). גודל הגזר (עד 3 אמות) כמו v132 – אינו במקור; נבחר לפי כהן בגובה 3.5 אמות.
import bpy, bmesh, sys, random, math
from mathutils import Vector, Matrix
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v140' and not test: print('already v140'); sys.exit(0)
assert sc.get('model_version') == 'v139', sc.get('model_version')
R = random.Random(140)
FLOOR = 6.0
XW, YS = 68.0, 73.5           # פני הכותל המערבי והדרומי מבפנים (הטלת קרניים, 18.12)
GAP = 0.8                     # מרווח מן הכותל
col = bpy.data.collections.new('v140_dir_haetzim'); sc.collection.children.link(col)
M_KLIPA = [bpy.data.materials[n] for n in ('v132_klipa_teena', 'v132_klipa_egoz', 'v132_klipa_shemen')]
M_GZIRA = bpy.data.materials['v132_chatach_etz']

def log(name, loc, length, r, yaw):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=r * R.uniform(0.85, 1.0), depth=length,
                          matrix=Matrix.Rotation(math.pi / 2, 4, 'Y'))
    for v in bm.verts:
        k = 1 + R.uniform(-0.08, 0.08); v.co.y *= k; v.co.z *= k
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(R.choice(M_KLIPA)); me.materials.append(M_GZIRA)
    for p in me.polygons:
        p.use_smooth = True
        if len(p.vertices) > 4: p.material_index = 1
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, 'Z')
    return o

n = 0
def stack(x0, y0, along_x, count_len, rows, length):
    global n
    for row in range(rows):
        for i in range(count_len - row):
            r = R.uniform(0.16, 0.24)
            off = (i + row * 0.5) * 0.46
            z = FLOOR + 0.22 + row * 0.40
            if along_x:   # לאורך הכותל הדרומי: ציר הגזר ב-y
                loc = Vector((x0 + off, y0 + R.uniform(-0.12, 0.12), z)); yaw = math.pi / 2 + R.uniform(-0.06, 0.06)
            else:         # לאורך הכותל המערבי: ציר הגזר ב-x
                loc = Vector((x0 + R.uniform(-0.12, 0.12), y0 + off, z)); yaw = R.uniform(-0.06, 0.06)
            log('v140_etz_%03d' % n, loc, length * R.uniform(0.9, 1.05), r, yaw); n += 1

XC = XW + GAP + 1.5           # מרכז ערימה מערבית (גזרים x 68.8..71.8)
YC = YS + GAP + 1.5           # מרכז ערימה דרומית (גזרים y 74.3..77.3)
stack(XC, 79.0, False, 15, 8, 3.0)    # מערבי, דרומית לפתח (y 79..85.9; הפתח מ-89.25)
stack(XC, 98.0, False, 15, 7, 3.0)    # מערבי, צפונית לפתח (y 98..104.9; ערימות הצפון מ-108.2)
stack(73.2, YC, True, 15, 7, 3.0)     # דרומי, מערבית לפתח (x 73.2..79.9; הפתח מ-83.75)
stack(93.0, YC, True, 15, 8, 3.0)     # דרומי, מזרחית לפתח (x 93..99.9; ערימות המזרח מ-102.7)

# בדיקת חפיפה עם עצמים קיימים: מרכז כל גזר חדש אינו בתוך גוף אחר (הטלת קרן כלפי מטה מעל הגזר פוגעת קודם בגזר עצמו או בגזר חדש)
dg = bpy.context.evaluated_depsgraph_get()
bad = 0
for o in col.objects:
    p = o.matrix_world.translation
    hit, loc, nn, i, ob, m = sc.ray_cast(dg, Vector((p.x, p.y, 20)), Vector((0, 0, -1)))
    if hit and ob is not None and not ob.name.startswith('v140_etz_'): bad += 1; print('occluded by', ob.name, tuple(round(c, 2) for c in p))
assert bad == 0, bad
print('v140 logs', n, 'objects', len(col.objects))
if not test:
    sc['model_version'] = 'v140'
bpy.ops.wm.save_mainfile(filepath=f)
print('v140 ok', sc.get('model_version'))
