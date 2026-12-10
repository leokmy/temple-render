# v64 – ראשי פספסין בבית המוקד כרמב"ם (T-777), אב-טיפוס "אוחז" לששת האוחזים (T-769), תווית לשכת העץ = לשכת פרהדרין (T-774).
# סוכן א, לילה לז, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v64_pispasin_ochzim.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-777: מידות א,ו "שתים בקדש ושתים בחל, וראשי פספסין מבדילין בין הקדש ובין החל"; פירוש המשניות לרמב"ם שם – שבכות
#   (מחיצה מנוקבת) להבדיל בין הקרקעות; ברטנורא ותוספות יום טוב – ראשי קורות, ומצד החול בלבד (entries/beit_hamoked, מחלוקת).
#   ההכרעה – כרמב"ם: שבכה נמוכה מנוקבת של אבן (לא עץ – דברים טז,כא). במודל קו הקודש והחול עובר באמצע בית המוקד (y 115),
#   ושם עובר כותל העזרה (y 112.5–117.5, גוף בנוי). לכן השבכה עומדת על רצפת הטרקלין צמודה לפני הכותל מצד החול (y 117.5–117.75),
#   לכל רוחב הטרקלין בין הלשכות המערביות למזרחיות – והיא מסמנת את הקו. גובה אמה, עובי רבע אמה, נקבים מרובעים – הנחת מודל;
#   אין מידה במקורות ואין מידה חדשה ב-data/measures.json.
# T-769: kohen_omed עומד וידיו שלובות לפניו. נבנה אב-טיפוס חדש kohen_ochez (העתק של כל חלקי kohen_omed, רשת נפרדת):
#   גחון קל (15° מן המותניים; גובה הקומה 3.5 אמות, ובגחון ראש המגבעת ~3.43 – בסבולת 0.1 של figure_census), והאמות מושטות קדימה ומטה אל הטלה (סיבוב 55° סביב המרפק,
#   ופיסוק קל של הידיים). אין מגע בגוף הטלה (מרחק ≥ 0.1) – "לא היו כופתין, אלא מעקדין" (תמיד ד,א); אין פנים (הראש החלק נשאר),
#   יחפים, בגדי כהונה. ששת האוחזים (5–10) עוברים לאב-הטיפוס החדש; המקומות לא שונו.
# T-774: לשכת העץ (etz__*) – title_alt "לשכת כהן גדול – לשכת פרהדרין", entry_id=lishchot_haazara, וההפניה להכרעה
#   data/decision_t758.md. מקור: רמב"ם בית הבחירה ה,יז; פירוש המשניות מידות ה ("שלשכת העץ שבצפון שהיתה לשכת כה"ג גם כן
#   לשכת פרהדרין"); יומא יט,א. המקום לא שונה.
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v64': print('already v64'); sys.exit(0)
assert sc.get('model_version') == 'v63', sc.get('model_version')


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


# ---------------- T-774 ----------------
for o in D.objects:
    if o.get('info') == 'etz' and not o.name.startswith('archv'):
        o['title_alt'] = 'לשכת כהן גדול – לשכת פרהדרין'
        o['entry_id'] = 'lishchot_haazara'
        o['source_alt'] = ('פירוש המשניות לרמב"ם מידות ה "שלשכת העץ שבצפון שהיתה לשכת כה"ג גם כן לשכת פרהדרין"; '
                           'רמב"ם בית הבחירה ה,יז; יומא יט,א; הכרעה: data/decision_t758.md')
        o['T_v64'] = 'T-774: תווית בלבד – המקום והמידה לא שונו'
print('T-774 ok')

# ---------------- T-769 ----------------
src = D.collections['kohen_omed']
if 'kohen_ochez' in D.collections:
    D.collections.remove(D.collections['kohen_ochez'])
dst = D.collections.new('kohen_ochez')
for p in D.collections:
    if src.name in p.children: p.children.link(dst)
OFF = Vector((0.0, 0.0, -300.0))   # הפרוטוטיפ מוזז מן הראשית (בלי חפיפת פאות עם שאר הפרוטוטיפים – coplanar); המופעים לא משתנים
dst.instance_offset = src.instance_offset + OFF
dst['T'] = 'T-769'; dst['version'] = 'v64'
dst['design'] = ('אוחז: גחון קל 15° מן המותניים, האמות מושטות קדימה ומטה (55° סביב המרפק) – הנחת מודל לתנוחה; '
                 'גובה 3.5 אמות, יחפים, בגדי כהונה, בלי פנים מזוהות; בלי מגע של כפיתה (תמיד ד,א "מעקדין")')
dst['source'] = 'תמיד ד,א "לא היו כופתין את הטלה, אלא מעקדין אותו. מי שזכו באברים, אוחזים בו"; רמב"ם תמידין ומוספין ד,ו'

LEAN = math.radians(15.0); HIP = (0.0, 1.95)            # (y, z) – ציר הגחון
ARM = math.radians(55.0); ELB = (-0.32, 2.32)           # ציר המרפק; קדימה = ‎-y


def rot_fwd(y, z, py, pz, a):
    """סיבוב קדימה-מטה סביב ציר x: f = קדימה (‎-y)."""
    f = -(y - py); dz = z - pz
    f2 = f * math.cos(a) + dz * math.sin(a); dz2 = dz * math.cos(a) - f * math.sin(a)
    return py - f2, pz + dz2


def pose(co, arm_ok):
    x, y, z = co.x, co.y, co.z
    if arm_ok and 2.1 <= z <= 2.7:
        w = smooth(0.0, 0.08, -(y - ELB[0]))
        if w > 0:
            y2, z2 = rot_fwd(y, z, ELB[0], ELB[1], ARM * w)
            fwd = max(0.0, -(y - ELB[0]))
            x = x * (1.0 + 0.9 * w * min(1.0, fwd / 0.45)); y, z = y2, z2
    a = LEAN * smooth(1.7, 2.25, co.z)
    if a > 0:
        y, z = rot_fwd(y, z, HIP[0], HIP[1], a)
    return Vector((x, y, z))


for o in src.all_objects:
    n = o.copy()
    if o.data is not None: n.data = o.data.copy()
    n.name = o.name.split('.')[0].replace('kohen_B', 'kohen_ochez')
    dst.objects.link(n)
    n.location = o.location + OFF
    if n.type == 'MESH':
        arm_ok = n.name.startswith(('body_', 'ketonet_top_'))
        for v in n.data.vertices:
            v.co = pose(v.co, arm_ok)
        n.data.update()
bpy.context.view_layer.update()
zs = [(o.matrix_world @ v.co).z for o in dst.all_objects if o.type == 'MESH' for v in o.data.vertices]
print('kohen_ochez height', round(max(zs) - min(zs), 3))
assert abs(max(zs) - min(zs) - 3.5) < 0.08

grp = D.collections['tamid_shechita_v45']
och = [o for o in grp.all_objects if o.name.startswith('kohen_ochez_tamid_')]
assert len(och) == 6, [o.name for o in och]
for o in och:
    o.instance_collection = dst; o['T_v64'] = 'T-769: אב-טיפוס kohen_ochez (גחון קל, ידיים מושטות; בלי כפיתה) – המקום לא שונה'
bpy.context.view_layer.update()
# בדיקת מגע: נקודות הידיים (‎-y < ‎-0.55 בפרוטוטיפ) של כל אוחז – מרחק מגוף הטלה
dg = bpy.context.evaluated_depsgraph_get()
lamb = D.objects['tale_tamid']; lt = BVHTree.FromObject(lamb, dg)
body = [o for o in dst.all_objects if o.name.startswith('body_')][0]
hand = [v.co.copy() for v in body.data.vertices if v.co.y < -0.6 and 1.6 < v.co.z < 2.5]
for o in och:
    M = o.matrix_world @ Matrix.Translation(-dst.instance_offset) @ body.matrix_world
    dmin = min((lt.find_nearest(lamb.matrix_world.inverted() @ (M @ h))[3] or 9) for h in hand[::7])
    fy = max(-h.y for h in hand)
    print(o.name, 'hand-lamb min %.2f' % dmin, 'reach %.2f' % fy)
    assert dmin >= 0.1, o.name
print('T-769 ok', len(hand))

# ---------------- T-777 ----------------
X0, X1, Y0, T, Z0, H = -180.75, -159.25, 117.52, 0.25, 16.502, 0.998   # 0.02/0.002 מן הכותל והרצפה – בלי פאות חופפות
CELL, BAR = 0.25, 0.07
bm = bmesh.new()


def box(x0, x1, y0, y1, z0, z1):
    vs = [bm.verts.new((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[i] for i in q])


box(X0, X1, Y0, Y0 + T, Z0, Z0 + 0.15)                 # אדן תחתון
box(X0, X1, Y0, Y0 + T, Z0 + H - 0.12, Z0 + H)         # מעקה עליון
nx = int((X1 - X0) / CELL)
for i in range(nx + 1):                                # מוטות אנכיים
    x = X0 + i * (X1 - X0) / nx
    box(x - BAR / 2, x + BAR / 2, Y0 + 0.06, Y0 + T - 0.06, Z0 + 0.15, Z0 + H - 0.12)
for j in (1, 2):                                       # שני פסים אופקיים – נקבים מרובעים
    z = Z0 + 0.15 + j * (H - 0.27) / 3
    box(X0, X1, Y0 + 0.06, Y0 + T - 0.06, z - BAR / 2, z + BAR / 2)
me = D.meshes.new('moked_pispasin_v64'); bm.to_mesh(me); bm.free()
ps = D.objects.get('moked_pispasin_v64')
if ps is None:
    ps = D.objects.new('moked_pispasin_v64', me); sc.collection.objects.link(ps)
else:
    ps.data = me
mat = D.materials.get('limestone_ashlar'); me.materials.append(mat)
ps['T'] = 'T-777'; ps['version'] = 'v64'; ps['entry_id'] = 'beit_hamoked'; ps['title_he'] = 'ראשי פספסין'
ps['source'] = ('מידות א,ו "וראשי פספסין מבדילין בין הקדש ובין החל"; פירוש המשניות לרמב"ם שם – שבכות להבדיל בין הקרקעות '
                '(הדעה האחרת: ברטנורא ותוספות יום טוב – ראשי קורות מצד החול; entries/beit_hamoked)')
ps['design'] = ('שבכה נמוכה מנוקבת של אבן (לא עץ – דברים טז,כא) לאורך קו הקודש והחול; במודל הקו עובר בתוך כותל העזרה '
                '(y 112.5–117.5), והשבכה צמודה לפניו מצד החול, על רצפת הטרקלין, לכל רוחבו. גובה אמה, עובי רבע, נקבים – הנחת מודל, '
                'בלי מידה במקורות')
bpy.context.view_layer.update()
# לא חוסמת: בלי חפיפה עם המדורה, הרובדין, הישנים, הלשכות והטבלא
dg = bpy.context.evaluated_depsgraph_get(); pt = BVHTree.FromObject(ps, dg); hit = []
for o in D.objects:
    if o.type != 'MESH' or o.hide_render or o is ps or o.name.startswith('archv'): continue
    if not any(k in o.name for k in ('moked_', 'fire__moked', 'yashen', 'mesiba', 'rovdin')): continue
    if o.name.startswith('moked__'): continue
    if pt.overlap(BVHTree.FromObject(o, dg)): hit.append(o.name)
print('pispasin overlaps', hit); assert not hit, hit

sc['model_version'] = 'v64'
sc['v64_note'] = ('T-777: ראשי פספסין – שבכת אבן נמוכה מנוקבת בקו הקודש והחול בבית המוקד (מידות א,ו; פיה"מ לרמב"ם); '
                  'T-769: אב-טיפוס kohen_ochez לששת האוחזים (תמיד ד,א; רמב"ם תמידין ומוספין ד,ו); '
                  'T-774: לשכת העץ = לשכת כהן גדול – לשכת פרהדרין (פיה"מ מידות ה; data/decision_t758.md)')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v64')
