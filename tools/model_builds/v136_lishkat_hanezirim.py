# v136 – סבב הענן, 17.12.2026 22:35. מראה בלבד: שום מידה ושום קודקוד קיים לא שונו; נוספו עצמים חדשים בתוך לשכת הנזירים בלבד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v136_lishkat_hanezirim.py work/model.blend [--test]  (שומר במקומו)
#
# המשך ממצא 39 (ענן 18:35): בלשכת הנזירים (nezirim, 67..107 / ‎-22.5..17.5, חצר 40x40 אמה בלי תקרה – מידות ב,ה) היו רק
#   שני כירים קטנים (קוטר 2.2) ודודים – אבודים בחצר, ולכן לא נבחרה תחנה.
# המקור: "דרומית מזרחית, היא היתה לשכת הנזירים, ששם הנזירים מבשלין את שלמיהן, ומגלחין את שערן, ומשלחים תחת הדוד" (מידות ב,ה; אומת מול data/texts/Mishnah_Middot.json).
#   (שריפת השיער תחת הדוד – משנה נזיר ו,ח; אין ב-data/texts טקסט של נזיר, ולכן לא מצוטט כאן.)
# התוספת (מראה בלבד; מידות הפריטים אינן במקור, לפי גודל אדם – כהן 3.5 אמות):
#   א. כירה בנויה ארוכה של אבן לאורך הכותל הדרומי (y נמוך): 9 אמות על 2, גובה 1.3, ובה שלושה פתחי הסקה בחזית (כהים, אפר)
#      ושלושה דודי נחושת עליה – מקום בישול השלמים לכמה נזירים בבת אחת.
#   ב. ערימת עצים קטנה ליד כל כירה (גזרים קצרים, אותם חומרי קליפה של לשכת העצים – תמיד ב,ג: תאנה ואגוז ועץ שמן).
#   ג. ספסל אבן לאורך הכותל המערבי (x נמוך) – לנזירים היושבים לגלח (בלי שיער ובלי דמויות; הסיור בלי דמויות).
#   בלי אש דולקת ובלי דם: האפר כהה, אין פליטה.
import bpy, bmesh, sys, random, math
from mathutils import Vector, Matrix
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v136' and not test: print('already v136'); sys.exit(0)
assert sc.get('model_version') == 'v135', sc.get('model_version')
R = random.Random(136)
FLOOR = 6.0
X0, X1, Y0, Y1 = 67.0, 107.0, -22.5, 17.5
W = 1.0
col = bpy.data.collections.new('v136_lishkat_hanezirim'); sc.collection.children.link(col)
M = bpy.data.materials
M_EVEN, M_NECH, M_EFER = M['v132_kirayim_even'], M['v132_dud_nechoshet'], M['v132_efer']
M_KLIPA = [M['v132_klipa_teena'], M['v132_klipa_egoz'], M['v132_klipa_shemen']]
M_GZIRA = M['v132_chatach_etz']
# אבן הכירה: עותק כהה של אבן הכירים מ-v132, ופיח כהה כלפי מעלה (Gradient בציר z של העצם – הכירה מתחילה ב-FLOOR)
M_KIRA = M_EVEN.copy(); M_KIRA.name = 'v136_even_kira'
_b = [n for n in M_KIRA.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
_t = M_KIRA.node_tree
_lin = _b.inputs['Base Color'].links
if _lin:
    _src = _lin[0].from_socket
    _mx = _t.nodes.new('ShaderNodeMix'); _mx.data_type = 'RGBA'; _mx.blend_type = 'MULTIPLY'
    _mx.inputs['Factor'].default_value = 1.0; _mx.inputs['B'].default_value = (0.62, 0.58, 0.54, 1)
    _t.links.new(_src, _mx.inputs['A']); _t.links.new(_mx.outputs['Result'], _b.inputs['Base Color'])
else:
    _b.inputs['Base Color'].default_value = (0.40, 0.37, 0.33, 1)

def obj(name, bm, m, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); o.data.materials.append(m); col.objects.link(o); return o

def stones(bm, cx, cy, cz, sx, sy, sz, nx, nz, axis='x'):
    """קיר אבנים: נדבכים של אבנים לא אחידות (במקום קופסה חלקה)."""
    h = sz / nz
    for k in range(nz):
        off = 0.5 if k % 2 else 0.0
        L = (sx if axis == 'x' else sy)
        n = nx; w = L / n
        for i in range(n + (1 if off else 0)):
            a = -L / 2 + (i - off) * w; b = a + w
            a = max(a, -L / 2); b = min(b, L / 2)
            if b - a < 0.05: continue
            c = (a + b) / 2; ln = (b - a) - 0.04
            d = (sy if axis == 'x' else sx) * R.uniform(0.96, 1.0)
            hh = h - 0.035 * R.uniform(0.6, 1.4)
            jd = R.uniform(-0.04, 0.04); rz = Matrix.Rotation(R.uniform(-0.03, 0.03), 4, 'Z')
            if axis == 'x':
                m4 = Matrix.Translation((cx + c, cy + jd, cz + k * h + h / 2)) @ rz @ Matrix.Diagonal((ln, d, hh, 1))
            else:
                m4 = Matrix.Translation((cx + jd, cy + c, cz + k * h + h / 2)) @ rz @ Matrix.Diagonal((d, ln, hh, 1))
            bmesh.ops.create_cube(bm, size=1.0, matrix=m4)

def dud(name, cx, cy, z0, r):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r)
    for v in [v for v in bm.verts if v.co.z > 0.3 * r]: bm.verts.remove(v)
    for v in bm.verts: v.co.z *= 1.1
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(cx, cy, z0 + r * 1.05))
    o = obj(name, bm, M_NECH)
    sol = o.modifiers.new('v136_ovi', 'SOLIDIFY'); sol.thickness = 0.05
    return o

def log(name, loc, length, r, yaw, pitch=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=r * R.uniform(0.85, 1.0), depth=length,
                          matrix=Matrix.Rotation(math.pi / 2, 4, 'Y'))
    for v in bm.verts:
        k = 1 + R.uniform(-0.08, 0.08); v.co.y *= k; v.co.z *= k
    o = obj(name, bm, R.choice(M_KLIPA))
    o.data.materials.append(M_GZIRA)
    for p in o.data.polygons:
        if len(p.vertices) > 4: p.material_index = 1
    o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y')
    return o

# --- א. כירה בנויה לאורך הכותל הדרומי
KL, KD, KH = 9.0, 2.0, 1.3
kcx, kcy = 87.0, Y0 + W + 0.4 + KD / 2
bm = bmesh.new()
# A/B ראשון (22:35): הגב והחזית היו הפוכים (הפתחים פנו אל הכותל), והאבנים נראו כלבנים לבנות קטנות – הוגדלו והוכהו.
stones(bm, kcx, kcy - KD / 2 + 0.25, FLOOR, KL, 0.5, KH, 5, 3, 'x')          # גב – אל הכותל הדרומי (y נמוך)
stones(bm, kcx, kcy + KD / 2 - 0.25, FLOOR, KL, 0.5, 0.45, 5, 1, 'x')        # חזית תחתונה, אל החצר (מתחת לפתחים: נדבך אחד)
for i in range(4):                                                         # עמודי אבן בין הפתחים
    x = kcx - KL / 2 + 0.3 + i * (KL - 0.6) / 3
    stones(bm, x, kcy + KD / 2 - 0.25, FLOOR + 0.45, 0.6, 0.5, KH - 0.45 - 0.25, 1, 2, 'x')
for sx in (-1, 1):                                                         # צדדים
    stones(bm, kcx + sx * (KL / 2 - 0.25), kcy, FLOOR, 0.5, KD, KH, 2, 3, 'y')
# משטח עליון: לוחות אבן עם שלושה חורים (מקום הדודים) – ארבעה לוחות בין החורים ושני פסים לאורך
for i in range(4):
    x = kcx - KL / 2 + 0.3 + i * (KL - 0.6) / 3
    m4 = Matrix.Translation((x, kcy, FLOOR + KH - 0.12)) @ Matrix.Diagonal((0.7, KD, 0.24, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m4)
for sy in (-1, 1):
    m4 = Matrix.Translation((kcx, kcy + sy * (KD / 2 - 0.2), FLOOR + KH - 0.12)) @ Matrix.Diagonal((KL, 0.4, 0.24, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m4)
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.03, segments=1, affect='EDGES')
obj('v136_kira_bnuya', bm, M_KIRA, smooth=False)
bm = bmesh.new()   # אפר בתוך הכירה (רצפת תא האש)
m4 = Matrix.Translation((kcx, kcy, FLOOR + 0.03)) @ Matrix.Diagonal((KL - 1.0, KD - 1.0, 0.06, 1))
bmesh.ops.create_cube(bm, size=1.0, matrix=m4)
obj('v136_kira_efer', bm, M_EFER)
for i in range(3):
    x = kcx - KL / 2 + 0.3 + (i + 0.5) * (KL - 0.6) / 3
    dud('v136_dud_%d' % i, x, kcy, FLOOR + KH - 0.75, 0.95 * R.uniform(0.92, 1.05))
    for j in range(3):   # בולי עץ חצי בתוך פתח ההסקה
        log('v136_etz_peta_%d_%d' % (i, j), Vector((x + R.uniform(-0.6, 0.6), kcy + KD / 2 - 0.2, FLOOR + 0.2 + j * 0.05)),
            R.uniform(1.4, 1.9), R.uniform(0.10, 0.14), math.pi / 2 + R.uniform(-0.3, 0.3))

# --- ב. ערימות עצים ליד הכירות: ליד הכירה הבנויה ושתי הכירות מ-v132 ((80,-9), (93,4))
nlog = 0
def pile(x0, y0, yaw, rows, count, length):
    global nlog
    ca, sa = math.cos(yaw), math.sin(yaw)
    for row in range(rows):
        k = count - row
        for i in range(k):
            r = R.uniform(0.11, 0.16)
            off = (i - (k - 1) / 2) * 0.30
            loc = Vector((x0 - sa * off, y0 + ca * off, FLOOR + 0.15 + row * 0.27))
            log('v136_etz_%03d' % nlog, loc, length * R.uniform(0.85, 1.05), r, yaw + R.uniform(-0.07, 0.07)); nlog += 1
pile(kcx + KL / 2 + 1.6, kcy + 0.2, math.pi / 2, 5, 9, 1.8)
pile(77.2, -9.0, 0.0, 4, 7, 1.6)
pile(93.0, 7.0, math.pi / 2, 4, 7, 1.6)

# --- ג. ספסל אבן לאורך הכותל המערבי (y 3..15 – הפתח בכותל המערבי הוא y ‎-5.5..0.5, ובצפוני x 84..90)
bm = bmesh.new()
stones(bm, X0 + W + 0.55, 9.0, FLOOR, 1.0, 12.0, 0.9, 6, 2, "y")
m4 = Matrix.Translation((X0 + W + 0.6, 9.0, FLOOR + 0.95)) @ Matrix.Diagonal((1.2, 12.0, 0.14, 1))
bmesh.ops.create_cube(bm, size=1.0, matrix=m4)
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.03, segments=1, affect='EDGES')
obj('v136_safsal', bm, M_EVEN, smooth=False)

print('logs', nlog, 'objects', len(col.objects))
if not test:
    sc['model_version'] = 'v136'
bpy.ops.wm.save_mainfile(filepath=f)
print('v136 ok', sc.get('model_version'))
