# v73 – הגפן כגפן אחת שופעת (T-1001), hide_except לאוספי הפייס והכיתות (T-1003).
# סוכן א, לילה מו, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v73_gefen_shofaat.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-1001 (מידות ג,ח "וגפן של זהב היתה עומדת על פתחו של היכל ומדלה על גבי כלונסות"; תוספות יום טוב שם – "כעין דלית"):
#   עד v72 הגפן נראתה ככתמים על הדלית: קו זהב עם כדורים (gefen__m) ועליו עלים ואשכולות. נוספו:
#   (א) gefen_v73_geza – גזע מתפתל אחד לכל רוחב הפתח מעל המשקוף (y 35.6–53.6), עבה באמצע (0.17 אמה) ודק לקצוות,
#       עם שני חוטי קליפה השזורים סביבו (סליל) – "גפן אחת", לא כדורים;
#   (ב) gefen_v73_sarigim – 15 שריגים רציפים ומתפתלים, כל אחד יוצא מן הגזע, עולה בין הכותל לכלונס הדלית הראשון
#       (בלי לחתוך אותו) ונמשך על גבי שבעת כלונסות הדלית עד קצה הדלית במזרח (x ‎-117.4);
#   (ג) gefen_v73_alim – עלים בצפיפות כפולה ליד הגזע (בתוך 1.6 אמה מן הכותל) ולאורך השריגים החדשים;
#   (ד) gefen_v73_knokanot – קנוקנות (סלילים קטנים) על השריגים.
#   הכול בזהב המרוקע zahav_mrukka_v72, ובתוך מעטפת הגפן של v71 (sc['gefen_envelope_v71']) – מקום הגפן ומידותיה לא שונו;
#   אף קודקוד אינו בתוך כלונס דלית או כלונס ארז. measure_guard בודק את שני התנאים. הצורה – הנחת עיצוב.
# T-1003 (תמיד א,ב–ג; ג,א; ה,ב): תכונת hide_except (רשימת scene_time) – kitot_v41 (שתי הכיתות באבוקות) ‎['night'];
#   payis_v42 (הפייס בלשכת הגזית) ‎['night','dawn','morning']. render_frames מסתיר אותם בשוט שזמנו אחר.
import bpy, bmesh, sys, math, random
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v73': print('already v73'); sys.exit(0)
assert sc.get('model_version') == 'v72', sc.get('model_version')
rng = random.Random(73)
env = list(sc['gefen_envelope_v71']); env0, env1 = env[:3], env[3:]
zm = D.materials['zahav_mrukka_v72']
gcol = D.objects['gefen_v72_alim'].users_collection[0]


def bbw(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(c[i] for c in cs) for i in range(3)], [max(c[i] for c in cs) for i in range(3)]


POLES = [bbw(D.objects['klonsaot_dalit_%d' % i]) for i in range(1, 8)] + [bbw(D.objects['klonsaot_arez_S']), bbw(D.objects['klonsaot_arez_N'])]


def inside_env(p, m=0.015):
    return all(env0[i] + m <= p[i] <= env1[i] - m for i in range(3))


def in_pole(p, m=0.004):
    return any(all(a[i] - m <= p[i] <= b[i] + m for i in range(3)) for a, b in POLES)


def ok_pt(p):
    return inside_env(p) and not in_pole(p)


def new_obj(name, bm, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(zm)
    for p in me.polygons: p.use_smooth = smooth
    o = D.objects.new(name, me); gcol.objects.link(o)
    return o


def tube(bm, pts, radii, sides=8):
    """צינור לאורך קו (נקודות ורדיוסים); מחזיר את קודקודי הטבעות"""
    rings = []; prev_n = None
    for k, p in enumerate(pts):
        t = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        n = (prev_n - t * prev_n.dot(t)) if prev_n is not None else t.orthogonal()
        if n.length < 1e-6: n = t.orthogonal()
        n.normalize(); b = t.cross(n); prev_n = n
        rings.append([bm.verts.new(p + radii[k] * (math.cos(2 * math.pi * s / sides) * n + math.sin(2 * math.pi * s / sides) * b)) for s in range(sides)])
    for r0, r1 in zip(rings, rings[1:]):
        for s in range(sides):
            bm.faces.new((r0[s], r0[(s + 1) % sides], r1[(s + 1) % sides], r1[s]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return rings


# ================= T-1001 (א): הגזע =================
XW = -124.80           # בין הכותל (x ‎-125) לכלונס הדלית הראשון (x ‎-124.74 ... ‎-124.46 בגובה 46.7) – הגזע נמוך ממנו
Y0, Y1, YC = 35.6, 53.6, 44.6
def geza_pt(y):
    u = (y - YC) / (Y1 - YC if y > YC else YC - Y0)
    z = 43.0 + 0.55 * math.sin(2.1 * y) + 1.2 * (1 - abs(u)) ** 1.5 + 0.35 * abs(u)
    x = XW + 0.06 * math.sin(3.3 * y)
    return Vector((x, y, z))
def geza_r(y):
    u = abs((y - YC) / (Y1 - YC if y > YC else YC - Y0))
    return 0.05 + 0.12 * (1 - u) ** 1.3
N = 240
ys = [Y0 + (Y1 - Y0) * k / (N - 1) for k in range(N)]
gp = [geza_pt(y) for y in ys]; gr = [geza_r(y) for y in ys]
bm = bmesh.new()
tube(bm, gp, gr, 10)
# שני חוטי קליפה שזורים סביב הגזע
for ph in (0.0, math.pi):
    hp = []; hr = []
    for k, y in enumerate(ys):
        a = ph + 9.0 * y; r = gr[k] * 0.92
        hp.append(gp[k] + Vector((r * math.cos(a) * 0.9, 0, r * math.sin(a))))
        hr.append(max(0.018, gr[k] * 0.28))
    tube(bm, hp, hr, 6)
geza = new_obj('gefen_v73_geza', bm)
geza['T'] = 'T-1001'; geza['version'] = 'v73'
geza['source'] = 'מידות ג,ח "וגפן של זהב היתה עומדת על פתחו של היכל ומדלה על גבי כלונסות"'
geza['design'] = 'גזע אחד מתפתל לכל רוחב הפתח, עבה באמצע ודק בקצוות, עם שני חוטי קליפה שזורים – הנחת עיצוב'

# ================= T-1001 (ב): שריגים רציפים על גבי הדלית =================
ZTOP = 47.115         # מרכז השריג מעל ראש כלונס הדלית (46.98); רדיוס עד 0.065 וגל 0.03 – נח עליו בלי לחתוך
XEND = -117.42
bm = bmesh.new(); shoots = []
starts = [35.9 + (53.3 - 35.9) * i / 14 for i in range(15)]
for i, y0 in enumerate(starts):
    y0 += rng.uniform(-0.25, 0.25); p0 = geza_pt(y0)
    pts = []; rad = []
    # עלייה מן הגזע אל ראש הדלית, בין הכותל לכלונס הראשון (x ‎-124.88)
    nr = 22
    for k in range(nr):
        t = k / (nr - 1)
        x = p0.x + (-124.885 - p0.x) * min(1, t * 2.5) + 0.0 * t
        z = p0.z + (ZTOP - p0.z) * (t * t * (3 - 2 * t))
        y = y0 + 0.18 * math.sin(math.pi * t) * (1 if i % 2 else -1)
        pts.append(Vector((x, y, z))); rad.append(0.075 - 0.01 * t)
    # מעבר מזרחה על גבי שבעת הכלונסות, מתפתל בצד
    amp = rng.uniform(0.35, 0.7); fr = rng.uniform(0.9, 1.5); ph = rng.uniform(0, 6.28)
    ylo, yhi = 35.4, 54.0
    nx = 150; yb = pts[-1].y
    for k in range(1, nx + 1):
        t = k / nx; x = -124.885 + (XEND - (-124.885)) * t
        y = yb + amp * math.sin(fr * (x + 124.885) * 2.0 + ph) * min(1, t * 4)
        y = min(yhi, max(ylo, y))
        z = ZTOP + 0.03 * math.sin(7.0 * x + ph)
        pts.append(Vector((x, y, z))); rad.append(0.065 - 0.03 * t)
    shoots.append(pts)
    tube(bm, pts, rad, 7)
sar = new_obj('gefen_v73_sarigim', bm)
sar['T'] = 'T-1001'; sar['version'] = 'v73'; sar['count'] = len(shoots)
sar['source'] = 'מידות ג,ח "ומדלה על גבי כלונסות"; תוספות יום טוב שם ("כעין דלית")'
sar['design'] = '%d שריגים רציפים מן הגזע עד קצה הדלית, מתפתלים, נחים על גבי כלונסות הדלית – הנחת עיצוב' % len(shoots)

# ================= T-1001 (ג): עלים – צפיפות כפולה ליד הגזע =================
def leaf(bm, p, s, rot):
    pts = []
    for k in range(25):
        th = 2 * math.pi * k / 25
        r = s * (0.55 + 0.45 * abs(math.cos(2.5 * th))) * (0.75 if 1.2 < th < 1.95 else 1.0)
        lx, ly = r * math.cos(th), r * math.sin(th) + s * 0.55
        pts.append(Vector((lx, ly, -0.25 * (lx * lx + (ly - s * 0.55) ** 2) / max(s, 1e-3))))
    wp = [p + rot @ q for q in pts]
    if not all(ok_pt(q) and q.x > -124.985 for q in wp): return False
    c = bm.verts.new(p + rot @ Vector((0, s * 0.55, 0.02 * s)))
    vs = [bm.verts.new(q) for q in wp]
    for k in range(25): bm.faces.new((c, vs[k], vs[(k + 1) % 25]))
    return True
old_near = sum(1 for n in ('gefen_v59_alim', 'gefen_v72_alim') for v in D.objects[n].data.vertices
               if (D.objects[n].matrix_world @ v.co).x < -123.2) // 26  # בערך מספר העלים הקיימים ליד הגזע
bm = bmesh.new(); n_near = 0; n_far = 0; tries = 0
near_target = max(220, 2 * old_near)
while (n_near < near_target or n_far < 340) and tries < 20000:
    tries += 1
    near = n_near < near_target and (n_far >= 340 or rng.random() < 0.45)
    if near:
        if rng.random() < 0.55:
            y = rng.uniform(Y0, Y1); base = geza_pt(y) + Vector((rng.uniform(0.0, 0.25), 0, rng.uniform(-0.1, 0.25)))
        else:
            sh = rng.choice(shoots); base = sh[rng.randrange(0, 40)]
    else:
        sh = rng.choice(shoots); base = sh[rng.randrange(22, len(sh))]
    p = base + Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.12, 0.12), rng.uniform(-0.16, 0.0) if near else rng.uniform(-0.42, -0.02)))
    s = rng.uniform(0.17, 0.29)
    rot = Matrix.Rotation(rng.uniform(0, 2 * math.pi), 3, 'Z') @ Matrix.Rotation(rng.uniform(0.5, 1.45), 3, 'X')
    if not leaf(bm, p, s, rot): continue
    if near: n_near += 1
    else: n_far += 1
al = new_obj('gefen_v73_alim', bm)
al['T'] = 'T-1001'; al['version'] = 'v73'; al['count'] = n_near + n_far; al['near_geza'] = n_near; al['old_near_estimate'] = old_near
al['source'] = 'מידות ג,ח "כל מי שהוא מתנדב עלה ... מביא ותולה בה"'
al['design'] = '%d עלים ליד הגזע (לפחות פי שניים מן הקיימים שם, כ-%d) ו-%d לאורך השריגים – הנחת עיצוב' % (n_near, old_near, n_far)

# ================= T-1001 (ד): קנוקנות =================
bm = bmesh.new(); nk = 0; tries = 0
while nk < 70 and tries < 3000:
    tries += 1
    sh = rng.choice(shoots); k0 = rng.randrange(25, len(sh) - 2); p0 = sh[k0]
    turns = rng.uniform(2.0, 3.2); R = rng.uniform(0.04, 0.07); L = rng.uniform(0.18, 0.3); a0 = rng.uniform(0, 6.28)
    pts = [p0 + Vector((R * math.cos(a0 + 2 * math.pi * turns * t) * t, R * math.sin(a0 + 2 * math.pi * turns * t) * t, -L * t))
           for t in [j / 30 for j in range(31)]]
    if not all(ok_pt(q) for q in pts[1:]): continue
    tube(bm, pts, [0.009] * len(pts), 5); nk += 1
kn = new_obj('gefen_v73_knokanot', bm)
kn['T'] = 'T-1001'; kn['version'] = 'v73'; kn['count'] = nk; kn['design'] = 'קנוקנות סליליות תלויות מן השריגים – עיצוב'
D.objects['gefen__m_e0a82a_0.90_0.24_']['T1001'] = 'v73: גזע, %d שריגים רציפים, %d עלים (%d ליד הגזע), %d קנוקנות; המקום לא שונה' % (len(shoots), n_near + n_far, n_near, nk)
print('T-1001 shoots', len(shoots), 'leaves near', n_near, 'far', n_far, 'old_near', old_near, 'tendrils', nk)

# ================= T-1003: hide_except =================
for cn, times, src in (('kitot_v41', ['night'], 'תמיד א,ג – שתי כיתות באבוקות, לפני עלות השחר'),
                       ('payis_v42', ['night', 'dawn', 'morning'], 'תמיד א,ב; ג,א; ה,ב – הפייסות בלילה, בשחר ואחרי השחיטה')):
    c = D.collections.get(cn)
    if c is not None:
        c['hide_except'] = times; c['T1003'] = 'v73: מוצג רק בשוטים שזמנם ' + ','.join(times) + ' – ' + src
print('T-1003 tagged')

sc['model_version'] = 'v73'
sc['v73_note'] = ('T-1001 gefen_v73_geza (one twisted trunk), gefen_v73_sarigim %d continuous shoots over the dalit, gefen_v73_alim %d '
                  '(%d near the trunk), gefen_v73_knokanot %d - all inside gefen_envelope_v71, no pole intersection; '
                  'T-1003 hide_except on kitot_v41 [night] and payis_v42 [night,dawn,morning]' % (len(shoots), n_near + n_far, n_near, nk))
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v73')
