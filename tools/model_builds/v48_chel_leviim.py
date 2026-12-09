# v48 – חומת החיל לפי הרמב"ם (T-366) והלויים על הדוכן פניהם למערב (T-349). סוכן א, לילה טו, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v48_chel_leviim.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-366 – עד v47 החיל נבנה כרש"י: רצועה (רוחב) 10 אמות בין ראש 12 מעלות החיל לחומות העזרה ועזרת נשים, בלי חומה.
#   רמב"ם בית הבחירה ה,ג: "החיל, גבהו עשר אמות" (נוסח he.chabad.org; ראה M003 ב-data/measures.json); וכן המאירי – חומה.
#   במחלוקת – הרמב"ם. דעת רש"י (והרא"ש) – רוחב 10 – נשארת כהערה, והרצועה שבמודל לא שונתה (אין שינוי מידה בלי מקור).
#   מה נבנה: chel_choma – חומה בגובה 10 אמות (z 6–16, מרצפת החיל) על השפה החיצונית של רצפת החיל (בראש 12 המעלות, מקביל
#   לסורג): x ‎-235..122, y ‎-37.5..127.5. עובי אמה אחת – מידת מודל בלי מקור (המשנה והרמב"ם אינם נותנים עובי).
#   פתחים (אין חומה לפני שער): כל בית שער של העזרה (שער הדלק, הבכורות, המים בדרום; הקרבן, הניצוץ בצפון) עומד בעצמו בקו
#   החיל – החומה נקטעת בו; בית המוקד (מידות א,ז "פתוחות לחיל") – נקטעת לכל רוחבו; שערי עזרת נשים – מזרח (y 40–50),
#   צפון ודרום (x 35–45) – פתח ברוחב 10 (M131) מול כל אחד. אין שער בחומת החיל בלי שער פנימי מולו (בלי מקור לשערים נוספים).
#   החומרים – של קירות העזרה (אבן). measure_guard: גובה 10, בסיס על רצפת החיל, ופתח מול כל שער.
# T-349 – הכרעת T-343 (data/decision_t343.md; סוכה ה,ד; רמב"ם בית הבחירה ז,ד): 25 הלויים והמנגנים על הדוכן, בן ארזא ושני
#   הכהנים בחצוצרות – סיבוב 180° סביב נקודת העמידה (rz 90° → ‎-90°): פניהם למערב, אל המזבח וההיכל. "לימינו" של בן ארזא
#   שפניו למערב – הצפון: kohen_chatzotzra_2 (צפון) "לימינו", kohen_chatzotzra_1 (דרום) "לשמאלו" (F5). הסיבוב הקודם – _v47_rz.
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v48': print('already v48'); sys.exit(0)

# ---------- T-366: חומת החיל ----------
X0, X1, Y0, Y1 = -235.0, 122.0, -37.5, 127.5     # שפת רצפת החיל (chel__m_ffffff_0.00_0.70_tex) – לא שונתה
T = 1.0                                          # עובי – מידת מודל בלי מקור
ZB, ZT = 6.0, 16.0                               # רצפת החיל 6 (מידות ב,ג: 12 × חצי אמה); גובה 10 – רמב"ם ה,ג
def gaps_x(side):
    """פתחים לאורך החומה הדרומית/הצפונית (טווחי x): בתי השערים שבקו החיל, בית המוקד, ושער עזרת נשים."""
    g = []
    for o in D.objects:
        if o.type != 'MESH' or not o.name.startswith('g-') or o.hide_render: continue
        v = [o.matrix_world @ Vector(c) for c in o.bound_box]
        ylo, yhi = min(p.y for p in v), max(p.y for p in v)
        if (side == 'S' and ylo <= Y0 + 0.01) or (side == 'N' and yhi >= Y1 - 0.01):
            g.append((min(p.x for p in v), max(p.x for p in v)))
    if side == 'N':
        xs = [p.x for nm in ('moked__m_ffffff_0.00_0.90_tex', 'moked_lishka_tevila', 'moked_lishka_avanim')
              for p in (D.objects[nm].matrix_world @ Vector(c) for c in D.objects[nm].bound_box)]
        g.append((min(xs) - 0.25, max(xs) + 0.25))
    g.append((35.0, 45.0))                       # שער עזרת נשים (פתח בקיר en__ ב-x 35–45)
    return sorted(g)
def runs(a, b, gaps):
    out, x = [], a
    for g0, g1 in gaps:
        if g0 > x: out.append((x, min(g0, b)))
        x = max(x, g1)
    if x < b: out.append((x, b))
    return [(p, q) for p, q in out if q - p > 0.05]

boxes = []
boxes.append(((X0, Y0, ZB), (X0 + T, Y1, ZT)))                                   # מערב – רציפה (אין שער במערב)
for a, b in runs(Y0, Y1, [(40.0, 50.0)]): boxes.append(((X1 - T, a, ZB), (X1, b, ZT)))   # מזרח – פתח מול שער עזרת נשים
for a, b in runs(X0 + T, X1 - T, gaps_x('S')): boxes.append(((a, Y0, ZB), (b, Y0 + T, ZT)))
for a, b in runs(X0 + T, X1 - T, gaps_x('N')): boxes.append(((a, Y1 - T, ZB), (b, Y1, ZT)))

def box(bm, a, b):
    vs = [bm.verts.new((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    def V(i, j, k): return vs[i * 4 + j * 2 + k]
    for q in ((V(0,0,0), V(0,1,0), V(1,1,0), V(1,0,0)), (V(0,0,1), V(1,0,1), V(1,1,1), V(0,1,1)),
              (V(0,0,0), V(1,0,0), V(1,0,1), V(0,0,1)), (V(0,1,0), V(0,1,1), V(1,1,1), V(1,1,0)),
              (V(0,0,0), V(0,0,1), V(0,1,1), V(0,1,0)), (V(1,0,0), V(1,1,0), V(1,1,1), V(1,0,1))):
        bm.faces.new(q)
bm = bmesh.new()
for a, b in boxes: box(bm, a, b)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
NAME = 'chel_choma__m_ffffff_0.00_0.90_tex'
me = D.meshes.new(NAME); bm.to_mesh(me); bm.free()
for m in D.objects['azara__m_ffffff_0.00_0.90_tex'].data.materials: me.materials.append(m)
ob = D.objects.get(NAME) or D.objects.new(NAME, me); ob.data = me
if ob.name not in sc.collection.objects: sc.collection.objects.link(ob)
ob['info'] = 'chel'; ob['T'] = 'T-366'; ob['version'] = 'v48'; ob['title_he'] = 'חומת החיל'
ob['source'] = 'רמב"ם בית הבחירה ה,ג "החיל, גבהו עשר אמות"; המאירי – חומה. מידות ב,ג "החיל, עשר אמות" (בלי ציר)'
ob['note_other'] = 'לרש"י ולרא"ש החיל רווח (רוחב) 10 אמות בלי חומה – הרצועה שבמודל (רוחב 10) נשארה; במחלוקת – הרמב"ם'
ob['design'] = 'עובי 1 אמה – מידת מודל בלי מקור; מקום החומה – שפת רצפת החיל בראש 12 המעלות (הנחת מודל); פתחים מול כל שער פנימי'
ob['n_boxes'] = len(boxes)
print('CHEL WALL boxes', len(boxes), [(round(a[0], 1), round(a[1], 1), round(b[0], 1), round(b[1], 1)) for a, b in boxes])

# ---------- T-349: הלויים על הדוכן – פניהם למערב ----------
du = D.objects['duchan__m_ffffff_0.00_0.70_tex']
dv = [du.matrix_world @ Vector(c) for c in du.bound_box]
dx0, dx1 = min(p.x for p in dv) - 0.6, max(p.x for p in dv) + 0.6; dy0, dy1 = min(p.y for p in dv) - 0.6, max(p.y for p in dv) + 0.6
KINDS = ('levi_', 'kohen_chatzotzra')
rot = []
for o in D.objects:
    if o.type != 'EMPTY' or not o.instance_collection or not o.name.startswith(KINDS): continue
    x, y = o.location.x, o.location.y
    if not (o.name.startswith('kohen_chatzotzra') or (dx0 <= x <= dx1 and dy0 <= y <= dy1)): continue
    if '_v47_rz' not in o: o['_v47_rz'] = o.rotation_euler[2]
    o.rotation_euler[2] = math.radians(-90.0)     # פנים = (sin rz, ‎-cos rz) = מערב; ימין = (‎-cos rz, ‎-sin rz) = צפון
    o['facing'] = 'מערב – אל המזבח וההיכל (הכרעת מודל T-343; סוכה ה,ד; רמב"ם בית הבחירה ז,ד); עד v47 – מזרח'
    rot.append(o.name)
K1, K2 = D.objects['kohen_chatzotzra_1'], D.objects['kohen_chatzotzra_2']
tail = ' לפני כן עמדו על שולחן החלבים (שם תקעו והריעו ותקעו) – כאן הרגע שבזמן השיר'
for k in (K1, K2):
    side = 'לימינו (צפון, כשפניו מערבה)' if k.location.y > D.objects['levi_tziltzal_ben_arza'].location.y else 'לשמאלו (דרום, כשפניו מערבה)'
    k['note'] = 'כהן בבגדי כהונה, 3.5 אמות, יחף; עומד %s של בן ארזא (תמיד ז,ג).%s' % (side, tail)
print('ROTATED', len(rot), rot)
assert len(rot) == 27, len(rot)

sc['chel_choma'] = {'T': 'T-366', 'height': ZT - ZB, 'thick': T, 'boxes': len(boxes)}
sc['leviim_facing'] = {'T': 'T-349', 'n': len(rot), 'facing': 'west'}
sc['model_version'] = 'v48'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
print('saved v48', f)
