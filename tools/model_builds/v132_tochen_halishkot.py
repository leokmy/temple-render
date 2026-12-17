# v132 – סבב הענן, 17.12.2026 18:35. מראה בלבד: שום מידה ושום קודקוד קיים לא שונו; נוספו עצמים חדשים בתוך הלשכות בלבד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v132_tochen_halishkot.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 39 (ענן 17:35): ארבע הלשכות שבמקצועות עזרת הנשים (nezirim, etzim, shmanya, metzoraim; 40x40 אמה, כתלים 12, בלי תקרה –
#   מידות ב,ה "ושאינן מקורות"; רמב"ם בית הבחירה ה,ז) הן חצרות ריקות. בפנורמה מתוכן נראות כקופסאות טיח.
# התוכן לפי המשנה (מידות ב,ה), כל פריט במקורו:
#   לשכת העצים (צפון-מזרח? – במודל etzim, 67..107 / 72.5..112.5): "ששם הכהנים בעלי מומין מתליעין את העצים, וכל עץ שנמצאת בו
#     תולעת פסול מעל גבי המזבח" – ערימות גזרי עצים לאורך הכתלים, ובמרכז גזרים מפוזרים לבדיקה.
#     סוגי העצים: "כל העצים כשרים למערכה חוץ משל זית ושל גפן... תאנה ואגוז ועץ שמן" (תמיד ב,ג) – גוני קליפה שונים.
#   לשכת הנזירים (nezirim, 67..107 / ‎-22.5..17.5): "ששם הנזירים מבשלין את שלמיהם ומגלחין את שערן ומשליחין תחת הדוד" –
#     שני כירים של אבן ועליהם דודי נחושת, אפר וגחלים מתחת (ביום – בלי פליטה).
#   לשכת בית שמניה (shmanya, ‎-28..12 / ‎-22.5..17.5): "ששם נותנין יין ושמן" (רמב"ם שם: "ששם נותנין היין והשמן") –
#     שורות כדי חרס (קנקנים) לאורך הכתלים.
#   לשכת המצורעים (metzoraim): "ששם מצורעים טובלין" – מקווה; דורש חפירה ברצפה (שינוי גאומטריה של הרצפה) – לא בסבב הזה.
# המידות של הפריטים עצמם אינן במקור; נבחרו לפי גודל אדם (כהן 3.5 אמות): גזר עץ עד 3 אמות, דוד בקוטר 1.6, כד בגובה 1.4.
import bpy, bmesh, sys, random, math
from mathutils import Vector, Matrix
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v132' and not test: print('already v132'); sys.exit(0)
assert sc.get('model_version') == 'v131', sc.get('model_version')
R = random.Random(132)
FLOOR = 6.0
col = bpy.data.collections.new('v132_tochen_halishkot'); sc.collection.children.link(col)

def mat(name, base, rough, metal=0.0, noise=None, bump=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    T = m.node_tree; N = T.nodes; L = T.links
    b = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Base Color'].default_value = (*base, 1)
    tc = N.new('ShaderNodeTexCoord'); ob = N.new('ShaderNodeObjectInfo')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = noise or 4.0; nz.inputs['Detail'].default_value = 6.0
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    # גוון לכל עצם (Object Info › Random) ולכל נקודה (רעש)
    rmp = N.new('ShaderNodeMapRange'); rmp.inputs['To Min'].default_value = 0.72; rmp.inputs['To Max'].default_value = 1.12
    L.new(ob.outputs['Random'], rmp.inputs['Value'])
    rn = N.new('ShaderNodeMapRange'); rn.inputs['From Min'].default_value = 0.3; rn.inputs['From Max'].default_value = 0.7
    rn.inputs['To Min'].default_value = 0.78; rn.inputs['To Max'].default_value = 1.1
    L.new(nz.outputs['Fac'], rn.inputs['Value'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    L.new(rmp.outputs['Result'], mul.inputs[0]); L.new(rn.outputs['Result'], mul.inputs[1])
    # צבע × סקלר בווקטור (ShaderNodeMix: השקעים A/B הראשונים הם מספר ולא צבע – נמנע)
    sc_ = N.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; sc_.inputs[0].default_value = base
    L.new(mul.outputs[0], sc_.inputs['Scale']); L.new(sc_.outputs['Vector'], b.inputs['Base Color'])
    if bump:
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        nb = N.new('ShaderNodeTexNoise'); nb.inputs['Scale'].default_value = (noise or 4) * 6; nb.inputs['Detail'].default_value = 8
        L.new(tc.outputs['Object'], nb.inputs['Vector']); L.new(nb.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

M_KLIPA = [mat('v132_klipa_teena', (0.42, 0.36, 0.30), 0.85, noise=3, bump=0.6),     # תאנה – קליפה אפרפרה
           mat('v132_klipa_egoz', (0.30, 0.22, 0.16), 0.85, noise=3, bump=0.8),      # אגוז – חום כהה
           mat('v132_klipa_shemen', (0.36, 0.30, 0.22), 0.85, noise=3, bump=0.7)]    # עץ שמן
M_GZIRA = mat('v132_chatach_etz', (0.62, 0.48, 0.32), 0.75, noise=8, bump=0.2)
M_NECHOSHET = mat('v132_dud_nechoshet', (0.62, 0.36, 0.24), 0.38, metal=1.0, noise=5, bump=0.15)
M_EVEN = mat('v132_kirayim_even', (0.62, 0.58, 0.52), 0.9, noise=2.5, bump=0.5)
M_EFER = mat('v132_efer', (0.10, 0.09, 0.085), 0.95, noise=6, bump=0.3)
M_CHERES = mat('v132_kad_cheres', (0.62, 0.40, 0.27), 0.82, noise=4, bump=0.25)

def obj(name, bm, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); o.data.materials.append(m); col.objects.link(o); return o

def log(name, loc, length, r, yaw, pitch=0.0):
    """גזר עץ: גליל לאורך ציר x, מסובב."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=r * R.uniform(0.85, 1.0), depth=length,
                          matrix=Matrix.Rotation(math.pi / 2, 4, 'Y'))
    for v in bm.verts:  # קליפה לא עגולה לגמרי
        if abs(v.co.x) < length / 2 - 1e-4 or True:
            k = 1 + R.uniform(-0.08, 0.08); v.co.y *= k; v.co.z *= k
    o = obj(name, bm, R.choice(M_KLIPA))
    o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y')
    return o

n = 0
# --- לשכת העצים: ערימות לאורך הכותל הצפוני והמערבי (מבפנים), ומרכז פנוי לבדיקה
X0, X1, Y0, Y1 = 67.0, 107.0, 72.5, 112.5
W = 1.0  # עובי כותל משוער – מרחק בטוח מן הכותל
def stack(x0, y0, along_x, count_len, rows, length):
    global n
    for row in range(rows):
        k = count_len - row
        for i in range(k):
            r = R.uniform(0.16, 0.24)
            off = (i + row * 0.5) * 0.46
            z = FLOOR + 0.22 + row * 0.40
            if along_x:   # הגזרים ניצבים לכותל: ציר הגזר בכיוון y, הערימה מתפרסת לאורך x
                loc = Vector((x0 + off, y0, z)); yaw = math.pi / 2 + R.uniform(-0.06, 0.06)
            else:
                loc = Vector((x0, y0 + off, z)); yaw = R.uniform(-0.06, 0.06)
            log('v132_etz_%03d' % n, loc, length * R.uniform(0.9, 1.05), r, yaw); n += 1
for s in range(4):      # כותל צפוני (y גבוה)
    stack(X0 + 3 + s * 9, Y1 - W - 1.8, True, 15, 7, 3.0)
for s in range(3):      # כותל מזרחי (x גבוה)
    stack(X1 - W - 1.8, Y0 + 4 + s * 10, False, 15, 7, 3.0)
for i in range(14):     # גזרים מפוזרים לבדיקה (מתליעין)
    loc = Vector((R.uniform(X0 + 12, X0 + 28), R.uniform(Y0 + 10, Y0 + 24), FLOOR + 0.2))
    log('v132_etz_%03d' % n, loc, R.uniform(2.0, 3.0), R.uniform(0.15, 0.22), R.uniform(0, math.pi)); n += 1
# גזרים חתוכים (פאות קצה בהירות) – קצה הגליל מקבל את M_GZIRA דרך חומר שני
for o in [o for o in col.objects if o.name.startswith('v132_etz_')]:
    o.data.materials.append(M_GZIRA)
    for p in o.data.polygons:
        if len(p.vertices) > 4: p.material_index = 1

# --- לשכת הנזירים: שני כירים ודודים
def kirayim(cx, cy, tag):
    bm = bmesh.new()
    # כיריים: טבעת אבנים (12 אבנים) בקוטר 2.2
    for i in range(12):
        a = i / 12 * 2 * math.pi
        m4 = Matrix.Translation((cx + math.cos(a) * 1.0, cy + math.sin(a) * 1.0, FLOOR + 0.35)) @ Matrix.Rotation(a, 4, 'Z') @ \
             Matrix.Diagonal((0.32 * R.uniform(0.9, 1.1), 0.5, 0.7 * R.uniform(0.85, 1.05), 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m4)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.05, segments=2, affect='EDGES')
    obj('v132_kirayim_%s' % tag, bm, M_EVEN)
    bm = bmesh.new()   # אפר וגחלים
    bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=0.95,
                            matrix=Matrix.Translation((cx, cy, FLOOR + 0.04)))
    obj('v132_efer_%s' % tag, bm, M_EFER)
    bm = bmesh.new()   # דוד: חצי כדור מוארך עם שפה
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.85)
    for v in [v for v in bm.verts if v.co.z > 0.25]: bm.verts.remove(v)
    for v in bm.verts: v.co.z *= 1.15
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(cx, cy, FLOOR + 1.55))
    o = obj('v132_dud_%s' % tag, bm, M_NECHOSHET)
    sol = o.modifiers.new('v132_ovi', 'SOLIDIFY'); sol.thickness = 0.05
    return o
kirayim(80.0, -9.0, 'a'); kirayim(93.0, 4.0, 'b')

# --- לשכת בית שמניה: כדי יין ושמן בשורות
SX0, SX1, SY0, SY1 = -28.0, 12.0, -22.5, 17.5
def kad(name, x, y, h):
    bm = bmesh.new()
    prof = [(0.05, 0.0), (0.22, 0.05), (0.42, 0.35), (0.48, 0.65), (0.40, 0.95), (0.16, 1.12), (0.12, 1.2), (0.15, 1.28), (0.13, 1.30)]
    seg = 20; rings = []
    for (r, z) in prof:
        rings.append([bm.verts.new((x + r * h * math.cos(2 * math.pi * i / seg), y + r * h * math.sin(2 * math.pi * i / seg), FLOOR + z * h)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    obj(name, bm, M_CHERES)
k = 0
for row in range(3):        # לאורך הכותל הדרומי (y נמוך) ולאורך הכותל המערבי (x נמוך)
    for i in range(22):
        kad('v132_kad_%03d' % k, SX0 + 4 + i * 1.45 + (row % 2) * 0.7, SY0 + 1.9 + row * 1.35, R.uniform(1.2, 1.45)); k += 1
for row in range(2):
    for i in range(18):
        kad('v132_kad_%03d' % k, SX0 + 1.9 + row * 1.35, SY0 + 7 + i * 1.45 + (row % 2) * 0.7, R.uniform(1.2, 1.45)); k += 1

print('etzim', n, 'kadim', k, 'objects', len(col.objects))
if not test:
    sc['model_version'] = 'v132'
bpy.ops.wm.save_mainfile(filepath=f)
print('v132 ok', sc.get('model_version'))
