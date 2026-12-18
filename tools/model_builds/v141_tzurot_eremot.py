# v141 – סבב הענן, 18.12.2026 03:35. מראה בלבד: שום קודקוד ושום מידה קיימים לא שונו; נוספו עצמים חדשים בתוך לשכת העצים בלבד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v141_tzurot_eremot.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 45 (ענן 02:35, TP24e): בלשכת העצים כל אחת עשרה הערימות (v132, v140) באותו פרופיל משולש ובאותו גובה, ולכן נראות
#   כהעתק אחד שחוזר. התיקון: שלוש ערימות בצורות אחרות, עצמים חדשים בלבד:
#   (א) ערימה מוצלבת (שכבות מתחלפות בכיוון, כמו "מערכה" של עצים) בפינה הדרומית-מערבית שבין שתי ערימות v140;
#   (ב) ערמה רפויה שקרסה – גזרים שנפלו זה על זה בזוויות שונות (הצבה ב"הפלה": כל גזר נח על מה שמתחתיו, לפי הטלת קרניים);
#   (ג) ערימה נמוכה ורחבה של גזרים קצרים (3 שורות), לפני הכותל המערבי, צפונית לפתח.
# מקור: מידות ב,ה ("לשכת דיר העצים, ששם הכהנים בעלי מומין מתליעין את העצים"); סוגי העצים – תמיד ב,ג ("תאנה ואגוז ועץ שמן").
#   צורת הערימה וגודל הגזר אינם במקור – מראה בלבד (גזרים עד 3 אמות, כמו v132/v140).
import bpy, bmesh, sys, random, math
from mathutils import Vector, Matrix
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v141' and not test: print('already v141'); sys.exit(0)
assert sc.get('model_version') == 'v140', sc.get('model_version')
R = random.Random(141)
FLOOR = 6.0
col = bpy.data.collections.new('v141_tzurot_eremot'); sc.collection.children.link(col)
M_KLIPA = [bpy.data.materials[n] for n in ('v132_klipa_teena', 'v132_klipa_egoz', 'v132_klipa_shemen')]
M_GZIRA = bpy.data.materials['v132_chatach_etz']
n = 0

def log(loc, length, r, yaw, pitch=0.0):
    """גזר: ציר ב-x המקומי; pitch – הטיית הציר מעל האופק, yaw – סיבוב סביב z."""
    global n
    name = 'v141_etz_%03d' % n; n += 1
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
    o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(-pitch, 4, 'Y')
    return o

# (א) ערימה מוצלבת: 7 שכבות, 6 גזרים בשכבה, אורך 2.8; מרכז (70.6, 76.3) – בין הכותל המערבי (68) והדרומי (73.5)
#     לבין ערימות v140 (מערבית מ-y 79, דרומית מ-x 73.2).
CX, CY, L = 70.6, 76.3, 2.8
for layer in range(7):
    for i in range(6):
        r = R.uniform(0.17, 0.23)
        off = -1.25 + i * 0.5 + R.uniform(-0.04, 0.04)
        z = FLOOR + 0.22 + layer * 0.41
        if layer % 2 == 0:
            log(Vector((CX + R.uniform(-0.1, 0.1), CY + off, z)), L * R.uniform(0.92, 1.03), r, R.uniform(-0.05, 0.05))
        else:
            log(Vector((CX + off, CY + R.uniform(-0.1, 0.1), z)), L * R.uniform(0.92, 1.03), r, math.pi / 2 + R.uniform(-0.05, 0.05))

# (ג) ערימה נמוכה ורחבה של גזרים קצרים: 3 שורות במדרג, ציר הגזר ב-x, לאורך y 99..106.5 (ערימות הצפון מ-108.2).
for row in range(3):
    for i in range(16 - row):
        r = R.uniform(0.15, 0.22)
        log(Vector((76.5 + R.uniform(-0.15, 0.15), 99.0 + (i + row * 0.5) * 0.46, FLOOR + 0.21 + row * 0.38)),
            2.0 * R.uniform(0.85, 1.1), r, R.uniform(-0.08, 0.08))

# (ב) ערמה רפויה: 34 גזרים מוצבים בזה אחר זה; כל גזר "נופל" על מה שכבר מתחתיו (קרקע או גזר v141) – הטלת קרניים
#     במרכז ובשני הקצוות, ומשם הגובה וההטיה (עד 22°). אזור: x 95.5..100, y 80..86 (ערימות המזרח מ-x 102.7, הדרום עד y 77.3).
HX, HY = 97.8, 83.0
mine = set()
def top_z(x, y):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, nn, i, ob, m = sc.ray_cast(dg, Vector((x, y, 20)), Vector((0, 0, -1)))
    if hit and ob is not None and ob.name in mine: return loc.z
    return FLOOR
for k in range(34):
    a = R.uniform(0, 2 * math.pi); d = 1.9 * math.sqrt(R.random())
    x, y = HX + d * math.cos(a) * 1.15, HY + d * math.sin(a)
    yaw = R.uniform(0, math.pi); L = R.uniform(1.8, 2.9); r = R.uniform(0.15, 0.23)
    ux, uy = math.cos(yaw) * L * 0.45, math.sin(yaw) * L * 0.45
    bpy.context.view_layer.update()
    z1, zc, z2 = top_z(x - ux, y - uy), top_z(x, y), top_z(x + ux, y + uy)
    pitch = max(-0.38, min(0.38, math.atan2(z2 - z1, L * 0.9)))
    zb = max(zc, (z1 + z2) / 2)
    o = log(Vector((x, y, zb + r * 0.92)), L, r, yaw, pitch)
    mine.add(o.name)

# בדיקת חפיפה עם עצמים קיימים: קרן כלפי מטה מעל מרכז כל גזר חדש פוגעת קודם בגזר v141 (לא בעצם קיים)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
bad = 0
for o in col.objects:
    p = o.matrix_world.translation
    hit, loc, nn, i, ob, m = sc.ray_cast(dg, Vector((p.x, p.y, 20)), Vector((0, 0, -1)))
    if hit and ob is not None and not ob.name.startswith('v141_etz_'): bad += 1; print('occluded by', ob.name, tuple(round(c, 2) for c in p))
assert bad == 0, bad
hmax = max(max((o.matrix_world @ Vector(c)).z for c in o.bound_box) for o in col.objects) - FLOOR
print('v141 logs', n, 'objects', len(col.objects), 'max height above floor %.2f' % hmax)
if not test:
    sc['model_version'] = 'v141'
bpy.ops.wm.save_mainfile(filepath=f)
print('v141 ok', sc.get('model_version'))
