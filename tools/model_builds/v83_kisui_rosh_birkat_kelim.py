# v83 – סוכן א, סבב תחנה 9, 13.12.2026. תוספת עצמים בלבד; שום מידה, מקום, רשת או שם של עצם קיים לא שונו.
# שימוש: python3 -I tools/model_builds/v83_kisui_rosh_birkat_kelim.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# (א) החלטת מיכאל מ-13.12.2026 (אחרי תמונות R26 ו-R31 עם לויים וישראלים גלויי ראש): "כולם על כיסויי ראש כיפות וכדו'".
#     אין במודל דמות גלוית ראש. הכהנים – במגבעת (migbaat_*; נבדק כאן שלכל אב-טיפוס של כהן יש). ללויים, לישראלים ולישנים
#     שבבית המוקד נוסף כיסוי ראש: כיפה גדולה של בד רך עם שפה כרוכה (כעין סודר), מכסה את כל הקרקפת – מן המצח עד העורף.
#     הצורה והצבע – בחירת סוכן א (מיכאל לא קבע): גוון בד טבעי, לא לבן – שלא יתחלף במגבעת הכהונה.
#       kisui_rosh_levi            – אוספי levi_shar, levi_kinor, levi_nevel, levi_tziltzal (עצם אחד משותף); חומר kisui_rosh_levi (חום-גמל)
#       kisui_rosh_yisrael_A / _B  – אוספי yisrael_A / yisrael_B; חומרים kisui_rosh_yisrael_A (פשתן טבעי בהיר), kisui_rosh_yisrael_B (אפור-חום)
#       kisui_rosh_yisrael_hisht_A / _B – המשתחווים (אותה רשת, בהעתקה הקשיחה של הראש)
#       kisui_rosh_yashen_*        – תשעת הישנים בבית המוקד (חומר kisui_rosh_levi)
#     כל המופעים של האוספים מקבלים את הכיסוי. 240 פוליגונים לכל רשת כיסוי, חומר Principled בלי מרקם.
# (ב) T-1354 (data/decision_t1341.md): חמשת הכלים מונחים על המעלה לרגלי חמשת הכהנים בשעת ברכת כהנים – אוסף birkat_kelim_v83,
#     מוסתר כברירת מחדל (hide_render + hide_viewport); שוט הברכה מציג אותו ב-"show": ["birkat_kli_"]. הכלים – עותקים מקושרים של
#     רשתות קיימות (כף וכיסויה, בזך, מחתה בלי גחלים, כוז) וטני חדש (סל זהב, צורה – הנחת מודל). מקום ההנחה – הכרעת מודל (אין מקור).
#     מקור: תמיד ז,ב; ו,ב–ג; רמב"ם תפלה ונשיאת כפים יד,ט; תמידין ומוספין ו,ה.
import bpy, bmesh, sys, math, json
import numpy as np
from mathutils import Vector, Matrix
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v83': print('already v83'); sys.exit(0)
assert sc.get('model_version') == 'v82', sc.get('model_version')

SEGS, RINGS, K_TILT, BAND = 24, 7, -0.40, 1.09


def cap_verts(R, cut0):
    """כיפה במערכת הראש (מרכז הראש בראשית, הפנים אל ‎-y, הקודקוד אל ‎+z): אליפסואיד R, חתוך במישור נטוי z = cut0 + K_TILT*y
    (גבוה במצח, נמוך בעורף), ובשוליו שפה כרוכה. מחזיר (קודקודים, פאות)."""
    def P(th, ph, s=1.0): return Vector((s * R[0] * math.sin(th) * math.cos(ph), s * R[1] * math.sin(th) * math.sin(ph), s * R[2] * math.cos(th)))
    vs = [Vector((0, 0, R[2]))]; fs = []
    for i in range(SEGS):
        ph = 2 * math.pi * i / SEGS
        lo, hi = 0.2, 2.7
        for _ in range(40):
            mid = (lo + hi) / 2; p = P(mid, ph)
            if p.z - (cut0 + K_TILT * p.y) > 0: lo = mid
            else: hi = mid
        tm = lo
        for j in range(1, RINGS + 1): vs.append(P(tm * j / RINGS, ph))
        vs += [P(tm, ph, BAND), P(tm + 0.13, ph, BAND), P(tm + 0.13, ph, 1.0)]
    n = RINGS + 3
    for i in range(SEGS):
        a = 1 + i * n; b = 1 + ((i + 1) % SEGS) * n
        fs.append((0, a, b))
        for j in range(n - 1): fs.append((a + j, a + j + 1, b + j + 1, b + j))
    return vs, fs


def make_mesh(name, vs, fs, mat):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); return me


def mk_mat(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*rgb, 1.0); b.inputs['Roughness'].default_value = 0.92; b.inputs['Metallic'].default_value = 0.0
    m.diffuse_color = (*rgb, 1.0); return m


M_LEVI = mk_mat('kisui_rosh_levi', (0.36, 0.25, 0.14))
M_YA = mk_mat('kisui_rosh_yisrael_A', (0.56, 0.48, 0.34))
M_YB = mk_mat('kisui_rosh_yisrael_B', (0.34, 0.31, 0.28))

# --- התאמת הכיפה לראש העומד (ראש אחד לכל האבות: body_*, hair_*) ---
def head_fit(body, hair):
    pts = [hair.matrix_basis @ v.co for v in hair.data.vertices] + [body.matrix_basis @ v.co for v in body.data.vertices if v.co.z > 3.0 and abs(v.co.x) < 0.3]
    cz = 3.20; cut0 = -0.015
    ys = [p.y for p in pts if p.z > cz]; cy = (min(ys) + max(ys)) / 2
    C = Vector((0.0, cy, cz))
    top = [p - C for p in pts if (p - C).z > cut0 + K_TILT * (p - C).y]
    R0 = (max(abs(p.x) for p in top), max(abs(p.y) for p in top), max(p.z for p in top))
    s = max(math.sqrt(sum((p[i] / R0[i]) ** 2 for i in range(3))) for p in top)
    R = tuple(r * min(s, 1.25) * 1.03 for r in R0)
    worst = max(math.sqrt(sum((p[i] / R[i]) ** 2 for i in range(3))) for p in top)
    return C, R, cut0, s, worst


PROTO = {'levi_shar': ('body_levi_shar', 'hair_kohen_A'), 'levi_kinor': ('body_levi_kinor', 'hair_kohen_B'),
         'yisrael_A': ('yisrael_A_body', 'yisrael_A_hair'), 'yisrael_B': ('yisrael_B_body', 'yisrael_B_hair')}
fits = {k: head_fit(bpy.data.objects[b], bpy.data.objects[h]) for k, (b, h) in PROTO.items()}
for k, (C, R, cut0, s, worst) in fits.items(): print('fit', k, 'C', [round(v, 3) for v in C], 'R', [round(v, 3) for v in R], 's %.3f worst %.3f top z %.3f' % (s, worst, C.z + R[2]))
# רדיוס אחד לכולם – המקסימום (אותו ראש)
C = fits['levi_shar'][0]; R = tuple(max(fits[k][1][i] for k in fits) for i in range(3)); cut0 = -0.015
assert all((fits[k][0] - C).length < 0.02 for k in fits), 'heads differ'
assert max(fits[k][4] for k in fits) <= 1.0 + 1e-6 or all(fits[k][3] <= 1.25 for k in fits), 'hair pokes through'
vs, fs = cap_verts(R, cut0)
vs = [v + C for v in vs]
made = {}


def add_obj(name, me, cols, mat=None):
    o = bpy.data.objects.new(name, me)
    for c in cols: bpy.data.collections[c].objects.link(o)
    if mat is not None: o.matrix_basis = mat
    o['kisui_rosh'] = 'v83 – החלטת מיכאל 13.12.2026: כולם בכיסוי ראש'
    made[name] = len(me.polygons); return o


me_l = make_mesh('kisui_rosh_levi', vs, fs, M_LEVI)
LEVI_COLS = ['levi_shar', 'levi_kinor', 'levi_nevel', 'levi_tziltzal']
add_obj('kisui_rosh_levi', me_l, LEVI_COLS)
me_a = make_mesh('kisui_rosh_yisrael_A', vs, fs, M_YA); add_obj('kisui_rosh_yisrael_A', me_a, ['yisrael_A'])
me_b = make_mesh('kisui_rosh_yisrael_B', vs, fs, M_YB); add_obj('kisui_rosh_yisrael_B', me_b, ['yisrael_B'])

# --- המשתחווים: ההעתקה הקשיחה של השיער (Kabsch) מן העומד אל המשתחווה ---
def rigid(src, dst):
    A = np.array([list(src.matrix_basis @ v.co) for v in src.data.vertices]); B = np.array([list(dst.matrix_basis @ v.co) for v in dst.data.vertices])
    assert A.shape == B.shape
    ca, cb = A.mean(0), B.mean(0); H = (A - ca).T @ (B - cb); U, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T)); Rm = Vt.T @ np.diag([1, 1, d]) @ U.T; t = cb - Rm @ ca
    res = float(np.abs((A @ Rm.T + t) - B).max())
    M = Matrix.Identity(4)
    for i in range(3):
        for j in range(3): M[i][j] = float(Rm[i, j])
        M[i][3] = float(t[i])
    return M, res


for k, me in (('A', me_a), ('B', me_b)):
    M, res = rigid(bpy.data.objects['yisrael_%s_hair' % k], bpy.data.objects['yisrael_hisht_%s_hair' % k])
    print('hisht', k, 'rigid residual %.4f' % res); assert res < 0.01, res
    add_obj('kisui_rosh_yisrael_hisht_' + k, me, ['yisrael_hisht_' + k], M)

# --- הכהנים: לכל אב-טיפוס של כהן יש מגבעת ---
inst = {o.instance_collection.name for o in bpy.data.objects if o.type == 'EMPTY' and o.instance_collection}
for cn in sorted(inst):
    names = [o.name for o in bpy.data.collections[cn].all_objects]
    cov = [n for n in names if n.startswith('migbaat_kohen') or n.startswith('kisui_rosh_')]
    print('cover', cn, cov); assert cov, cn
    if cn.startswith('kohen_'): assert any(n.startswith('migbaat_kohen') for n in cov), cn

# --- הישנים בבית המוקד: כיפה על כל ראש (yashen_*_rosh) ---
for o in [o for o in bpy.data.objects if o.name.startswith('yashen_') and o.name.endswith('_rosh')]:
    base = o.name[:-5]; ks = bpy.data.objects[base + '_kesut']
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; c = sum(bb, Vector()) / 8
    r = max(max(p[i] for p in bb) - min(p[i] for p in bb) for i in range(3)) / 2 * 1.07
    kb = sum((ks.matrix_world @ Vector(q) for q in ks.bound_box), Vector()) / 8
    d = Vector((c.x - kb.x, c.y - kb.y, 0.0)).normalized()          # כיוון הקודקוד: מן הגוף אל הראש, אופקי
    yv = Vector((0, 0, -1)); xv = yv.cross(d)
    Mh = Matrix(((xv.x, yv.x, d.x, c.x), (xv.y, yv.y, d.y, c.y), (xv.z, yv.z, d.z, c.z), (0, 0, 0, 1)))
    v2, f2 = cap_verts((r, r, r), -0.2 * r)
    me = make_mesh('kisui_rosh_' + base, [Mh @ v for v in v2], f2, M_LEVI)
    add_obj('kisui_rosh_' + base, me, [o.users_collection[0].name])
    print('yashen', base, 'r %.3f crown %s' % (r, [round(v, 2) for v in d]))

sc['kisui_rosh_v83'] = json.dumps(dict(decision='מיכאל 13.12.2026: כולם על כיסויי ראש כיפות וכדו\'', objects=sorted(made), polys=made,
                                       materials=['kisui_rosh_levi', 'kisui_rosh_yisrael_A', 'kisui_rosh_yisrael_B'],
                                       levi_collections=LEVI_COLS), ensure_ascii=False)

# --- (ב) חמשת הכלים על המעלה, לרגלי החמישה (מוסתרים כברירת מחדל) ---
col = bpy.data.collections.new('birkat_kelim_v83'); sc.collection.children.link(col)
dg = bpy.context.evaluated_depsgraph_get()
def floor_z(x, y):
    h = sc.ray_cast(dg, Vector((x, y, 60.0)), Vector((0, 0, -1))); return h[1].z
def bbw(o, mw=None):
    mw = mw or o.matrix_basis; b = [mw @ Vector(c) for c in o.bound_box]
    return Vector((min(p.x for p in b), min(p.y for p in b), min(p.z for p in b))), Vector((max(p.x for p in b), max(p.y for p in b), max(p.z for p in b)))
# טני: סל זהב פתוח (צורה – הנחת מודל)
bm = bmesh.new(); n = 16; r0, r1, hh, th = 0.20, 0.27, 0.40, 0.02
ring = lambda r, z: [bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
a, b_, c_, d_ = ring(r0, 0), ring(r1, hh), ring(r1 - th, hh), ring(r0 - th, th)
for A, B in ((a, b_), (b_, c_), (c_, d_)):
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
bm.faces.new(list(reversed(a))); bm.faces.new(d_)
me_t = bpy.data.meshes.new('birkat_kli_teni_v83'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me_t); bm.free()
for p in me_t.polygons: p.use_smooth = True
me_t.materials.append(bpy.data.materials['gold'])
PLAN = [('kohen_01_ulam_front', 'kaf_vekisuya', ['t164_kaf_im_bazach_ketoret', 't164_bazach_kisui']),
        ('kohen_02_ulam_front_entering', 'machta', ['t164_machta_zahav']),
        ('kohen_03_ulam_front', 'bazach', ['t164_bazach_betoch_hakaf']),
        ('kohen_04_ulam_steps', 'teni', None),
        ('kohen_05_ulam_steps', 'kuz', ['kuz_v58_zahav'])]
kelim = {}
for kn, nm, srcs in PLAN:
    k = bpy.data.objects[kn]; kx, ky, kz = k.location
    ty = None
    for dy in (-0.8, 0.8):
        if abs(floor_z(kx, ky + dy) - kz) < 0.02: ty = ky + dy; break
    assert ty is not None, kn
    tgt = Vector((kx, ty, kz))
    if srcs is None:
        o = bpy.data.objects.new('birkat_kli_%s_v83' % nm, me_t); o.location = tgt; col.objects.link(o); objs = [o]
    else:
        s0 = bpy.data.objects[srcs[0]]; lo, hi = bbw(s0, s0.matrix_world if s0.users_scene else s0.matrix_basis)
        delta = Matrix.Translation(tgt - Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))); objs = []
        for i, sn in enumerate(srcs):
            s = bpy.data.objects[sn]; mw = s.matrix_world if s.users_scene else s.matrix_basis
            o = bpy.data.objects.new('birkat_kli_%s_v83' % (nm if i == 0 else nm + '_kisui'), s.data); o.matrix_basis = delta @ mw
            col.objects.link(o); objs.append(o)
    for o in objs:
        o.hide_render = True; o.hide_viewport = True
        o['source'] = 'תמיד ז,ב; רמב"ם תפלה ונשיאת כפים יד,ט – הכלים על המעלה בשעת הברכה: הכרעת מודל (data/decision_t1341.md)'
        o['le_raglei'] = kn
        kelim[o.name] = dict(kohen=kn, loc=[round(v, 3) for v in tgt], polys=len(o.data.polygons))
    print('kli', nm, kn, [round(v, 2) for v in tgt])
sc['birkat_kelim_v83'] = json.dumps(dict(objects=kelim, note='hidden by default; shown in the birkat kohanim shot (T-1354)'), ensure_ascii=False)
for x, y in ((-107.92, 62), (-107.92, 65), (-107.92, 68), (-107.92, 71)): print('floor', x, y, round(floor_z(x, y), 3))
sc['model_version'] = 'v83'
sc['v83_note'] = ('Head coverings for every non-kohen figure (Michael, 13.12.2026): kisui_rosh_levi, kisui_rosh_yisrael_A/B(+hisht), kisui_rosh_yashen_*; '
                  'kohanim keep the migbaat. T-1354: five vessels on the ulam step at the feet of the five kohanim (birkat_kelim_v83, hidden by default). No measure changed.')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v83', made)
