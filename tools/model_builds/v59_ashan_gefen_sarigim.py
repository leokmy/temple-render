# v59 – עמוד העשן (T-646) ושריגי הגפן המודלים על גבי הדלית (T-647, הערת הבודק).
# סוכן א, לילה לב, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v59_ashan_gefen_sarigim.py work/model.blend   (שומר את הקובץ במקומו)
#
# מקורות (נוסח data/texts, ספריא):
#  - מידות ג,ח: "גפן של זהב היתה עומדת על פתחו של היכל, ומדלה על גבי כלונסות. כל מי שהוא מתנדב עלה, או גרגיר, או אשכול,
#    מביא ותולה בה". תוספות יום טוב שם: "כעין דלית של גפן מגביהין אותה ע"ג עמודין של ארז".
#  - אבות ה,ה: "ולא נצחה הרוח את עמוד העשן"; יומא כא,ב – עמוד העשן זקוף כמקל.
#
# במודל:
#  1. gefen_v59_sarig_1..6 – שריגי זהב היוצאים מראש הגפן (z 46.0) צמוד לכותל ההיכל (x ‎-124.95, מערבית למוט הדלית הראשון),
#     עולים ונחים על גבי מוטות הדלית klonsaot_dalit_1..7 (פניהם העליונים z 46.98) ונמשכים מזרחה עד המוט האחרון (x ‎-117.4),
#     בגל קל ב-y. gefen_v59_alim – עלי גפן (חמש אונות) לאורך השריגים; gefen_v59_eshkolot – אשכולות קטנים התלויים בין המוטות
#     ("עלה, או גרגיר, או אשכול ... ותולה בה"). זהב (חומר gold של הגפן). מספר השריגים, צורתם וגודל העלים – הנחת מודל.
#     הגפן, הכלונסות ומוטות הדלית – לא זזו; אין שינוי במידה קיימת.
#  2. smoke_maarachah_T104: רעש הענן השני בקנה מידה 0.75 (במקום 0.22 – לא נראה מרחוק, T-646), טווח הצפיפות 0.06–1.25
#     וצפיפות בסיס ×0.7 – עמוד שקוף יותר בשוליו ועם גושי עשן נראים. בלי שינוי בגיאומטריה.
import bpy, bmesh, sys, math, random
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v59': print('already v59'); sys.exit(0)
assert sc.get('model_version') == 'v58', sc.get('model_version')

col = D.collections.get('v59_night32') or D.collections.new('v59_night32')
if col.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(col)
M_GOLD = D.objects['gefen__m_e0a82a_0.90_0.24_'].data.materials[0]
SRC = 'מידות ג,ח "ומדלה על גבי כלונסות"; תוספות יום טוב שם "כעין דלית של גפן"'
rnd = random.Random(59)


def obj(name, bm, props):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M_GOLD)
    for p in me.polygons: p.use_smooth = True
    o = D.objects.new(name, me); col.objects.link(o)
    for k, v in props.items(): o[k] = v
    o['version'] = 'v59'
    return o


def tube(bm, pts, r0, r1, segs=7):
    """צינור לאורך נקודות (רדיוס יורד מ-r0 ל-r1)."""
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.orthogonal().normalized(); b = t.cross(a).normalized()
        r = r0 + (r1 - r0) * i / (n - 1)
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / segs) + b * math.sin(2 * math.pi * k / segs)) * r) for k in range(segs)])
    for A, B in zip(rings[:-1], rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((A[k], A[j], B[j], B[k]))
    bm.faces.new(rings[-1][::-1])


# ---- 1. השריגים
X_WALL, X_END = -124.95, -117.35
Z_TOP_POLE = 46.98           # פני מוטות הדלית העליונים
R = 0.045
YS = [36.6, 39.4, 42.2, 47.6, 50.4, 53.2]   # בין הכלונסות (34.4–35.0, 55.0–55.6); באמצע – פתח ההיכל נשאר פתוח לעין
paths = []
sb = bmesh.new()
for i, y0 in enumerate(YS):
    pts = []
    # עלייה מראש הגפן צמוד לכותל (מערבית למוט 1, x ‎-124.74)
    for k in range(6):
        t = k / 5
        pts.append(Vector((X_WALL + 0.02 * math.sin(3 * t), y0 + 0.08 * math.sin(2 * t), 45.85 + t * (Z_TOP_POLE + R + 0.10 - 45.85))))
    # קשת מעל המוט הראשון ומשם מזרחה, נחה על כל מוט (z = פני המוט + R) ושוקעת מעט בין המוטות
    nseg = 48; amp = 0.35 + 0.1 * (i % 3); ph = rnd.uniform(0, math.pi)
    for k in range(1, nseg + 1):
        t = k / nseg
        x = X_WALL + t * (X_END - X_WALL)
        # מוטות ב-x = ‎-124.6 + 1.2j; שקיעה קטנה בין מוט למוט
        dj = ((x + 124.6) / 1.2) % 1.0
        sag = 0.06 * math.sin(math.pi * dj)
        z = Z_TOP_POLE + R + 0.005 - sag + (0.10 * (1 - t) ** 8)
        y = y0 + amp * math.sin(2.1 * math.pi * t + ph) * min(1, 4 * t)
        pts.append(Vector((x, y, z)))
    tube(sb, pts, R, R * 0.45)
    paths.append(pts)
sar = obj('gefen_v59_sarigim', sb, {'T': 'T-647', 'kind': 'sarig', 'source': SRC,
          'design': '6 שריגים מראש הגפן, עולים ונחים על מוטות הדלית; מספר וצורה – הנחת מודל'})


def leaf(bm, c, nrm, up, size):
    """עלה גפן שטוח בחמש אונות (מצולע 15 קודקודים) עם ציר מרכזי."""
    nrm = nrm.normalized(); up = (up - nrm * up.dot(nrm)).normalized(); side = nrm.cross(up)
    vs = []
    for k in range(15):
        a = 2 * math.pi * k / 15
        lobe = 0.62 + 0.38 * abs(math.cos(2.5 * a))
        r = size * lobe * (0.75 if math.sin(a) < -0.6 else 1.0)
        vs.append(bm.verts.new(c + (side * math.cos(a) + up * math.sin(a)) * r + nrm * (0.04 * size * math.cos(2 * a))))
    cv = bm.verts.new(c + nrm * 0.03 * size)
    for k in range(15):
        bm.faces.new((cv, vs[k], vs[(k + 1) % 15]))


lb = bmesh.new(); nleaf = 0
for pts in paths:
    for k in range(4, len(pts) - 2, 3):
        p = pts[k]; t = (pts[k + 1] - pts[k - 1]).normalized()
        sgn = 1 if (k // 3) % 2 else -1
        off = Vector((0, sgn * 0.22, 0.05))
        nrm = Vector((rnd.uniform(-.25, .25), sgn * rnd.uniform(.1, .4), 1.0))   # פונים מעלה, נוטים מעט הצידה
        leaf(lb, p + off + Vector((0, 0, 0.02)), nrm, t, rnd.uniform(0.22, 0.30)); nleaf += 1
alim = obj('gefen_v59_alim', lb, {'T': 'T-647', 'kind': 'alim', 'source': 'מידות ג,ח "כל מי שהוא מתנדב עלה ... מביא ותולה בה"',
           'design': '%d עלים בחמש אונות, 0.22–0.30 אמה – הנחת מודל' % nleaf})

eb = bmesh.new(); nesh = 0
for pi_, pts in enumerate(paths):
    for k in range(10, len(pts) - 4, 11):
        p = pts[k]
        dj = ((p.x + 124.6) / 1.2) % 1.0
        if not 0.25 < dj < 0.75: continue      # תלויים בין המוטות, לא דרכם
        for g in range(9):                      # גרגירים במבנה חרוט הפוך
            lvl = g // 3; ang = 2 * math.pi * (g % 3) / 3 + lvl
            rr = 0.07 * (1 - lvl * 0.3)
            c = p + Vector((rr * math.cos(ang), rr * math.sin(ang), -0.07 - 0.075 * lvl))
            bmesh.ops.create_icosphere(eb, subdivisions=1, radius=0.045, matrix=__import__('mathutils').Matrix.Translation(c))
        tube(eb, [p, p + Vector((0, 0, -0.06))], 0.01, 0.008, 5)
        nesh += 1
esh = obj('gefen_v59_eshkolot', eb, {'T': 'T-647', 'kind': 'eshkol', 'source': 'מידות ג,ח "עלה, או גרגיר, או אשכול, מביא ותולה בה"',
          'design': '%d אשכולות קטנים בין המוטות – הנחת מודל' % nesh})
gef = D.objects['gefen__m_e0a82a_0.90_0.24_']
gef['note_v59'] = 'שריגים/עלים/אשכולות מודלים על גבי מוטות הדלית: gefen_v59_* (מידות ג,ח; T-647); מקום הגפן לא שונה'

# ---- 2. עמוד העשן (T-646)
m = D.materials['smoke_maarachah_T104']; N = m.node_tree.nodes; L = m.node_tree.links
pv = next(n for n in N if n.type == 'PRINCIPLED_VOLUME')
if not m.get('v59'):
    nz = N['Noise Texture.001']; nz.inputs['Scale'].default_value = 0.75; nz.inputs['Detail'].default_value = 6.0
    mr = N['Map Range.003']; mr.inputs['To Min'].default_value = 0.06; mr.inputs['To Max'].default_value = 1.25
    lk = pv.inputs['Density'].links[0]; src = lk.from_socket
    base = N.new('ShaderNodeMath'); base.operation = 'MULTIPLY'; base.inputs[1].default_value = 0.7; base.name = 'v59_base_density'
    L.new(src, base.inputs[0]); L.new(base.outputs['Value'], pv.inputs['Density'])
    m['v59'] = 'T-646: רעש ענן Scale 0.75 Detail 6, טווח 0.06–1.25, צפיפות בסיס ×0.7; אבות ה,ה; יומא כא,ב'

sc['model_version'] = 'v59'
sc['v59_note'] = ('T-647: gefen_v59_sarigim/alim/eshkolot – שריגי הגפן נחים על klonsaot_dalit (מידות ג,ח; תוי"ט); '
                  'T-646: smoke_maarachah_T104 – רעש 0.75, צפיפות ×0.7')
print('leaves', nleaf, 'clusters', nesh)
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v59')
