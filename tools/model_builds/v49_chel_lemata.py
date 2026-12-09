# v49 – חומת החיל ברגלי 12 המעלות (T-375). סוכן א, לילה טז, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v49_chel_lemata.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-375 (מהבודק ההלכתי, לילה טו): רמב"ם בית הבחירה ו,א "ועולה מן החיל לעזרת הנשים בשתים עשרה מעלות" – המעלות לפנים מן
#   החיל. ב-v48 החומה (chel_choma, גובה 10 – רמב"ם ה,ג) עמדה בראש המעלות (z 6–16) – הנחת מודל שסותרת את ו,א.
#   מה שונה: החומה הועמדה ברגלי המעלות, על רצפת הר הבית (z 0–10, גובה 10 מרצפת הר הבית), צמודה מבחוץ לשפה התחתונה
#   של טבעת המעלות (chel__m_ffffff_0.00_0.90_tex: x ‎-241..128, y ‎-43.5..133.5), בין הסורג (‎-243.15..‎-242.85) לבינה.
#   סדר מבחוץ פנימה: הסורג (מידות ב,ג) ← חומת החיל (רמב"ם ה,ג) ← 12 מעלות (מידות ב,ג; רמב"ם ו,א) ← רצפה בגובה 6.
#   עובי 1 אמה – מידת מודל בלי מקור (כמו v48). פתחים – באותם טווחים כמו v48: מול כל בית שער של העזרה, בית המוקד
#   (מידות א,ז) ושלושת שערי עזרת נשים. שום מידה מספרית לא שונתה (10, 12×½, 6).
#   דעת רש"י והרא"ש (החיל רווח/רוחב 10 אמות): הרצועה ברוחב 10 שבמודל (רצפת chel__0.70 בגובה 6) לא שונתה – לפי
#   הרמב"ם זו רצפה שלפנים מן החיל, לפי רש"י – החיל עצמו. ראה data/decision_t375.md.
#   ארכיון: החומה של v48 – archv48_chel_choma באוסף archive_v48 (מוסתר).
import bpy, bmesh, sys
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v49': print('already v49'); sys.exit(0)
assert sc.get('model_version') == 'v48', sc.get('model_version')

NAME = 'chel_choma__m_ffffff_0.00_0.90_tex'
old = D.objects[NAME]
st = D.objects['chel__m_ffffff_0.00_0.90_tex']          # טבעת 12 המעלות (z 0–5.5; המעלה ה-12 – שפת הרצפה 6)
sv = [st.matrix_world @ v.co for v in st.data.vertices]
SX0, SX1 = min(v.x for v in sv), max(v.x for v in sv)
SY0, SY1 = min(v.y for v in sv), max(v.y for v in sv)
ZB = min(v.z for v in sv)                                 # רצפת הר הבית
T = 1.0
ZT = ZB + 10.0                                            # רמב"ם ה,ג "החיל, גבהו עשר אמות"
X0, X1, Y0, Y1 = SX0 - T, SX1 + T, SY0 - T, SY1 + T
so = D.objects['soreg__m_ffffff_0.00_0.90_tex']
sov = [so.matrix_world @ Vector(c) for c in so.bound_box]
assert min(p.x for p in sov) < X0 and max(p.x for p in sov) > X1 and min(p.y for p in sov) < Y0 and max(p.y for p in sov) > Y1

# הפתחים – אותם טווחי x/y שבחומת v48 (נגזרים מן הקופסאות שלה: היכן שהחומה נקטעה)
ov = [old.matrix_world @ v.co for v in old.data.vertices]
bx = [(Vector([min(p[i] for p in ov[k:k + 8]) for i in range(3)]), Vector([max(p[i] for p in ov[k:k + 8]) for i in range(3)]))
      for k in range(0, len(ov), 8)]
OX0, OX1 = min(p.x for p in ov), max(p.x for p in ov); OY0, OY1 = min(p.y for p in ov), max(p.y for p in ov)
def gaps(sel, lo, hi, axis):
    segs = sorted((a[axis], b[axis]) for a, b in bx if sel(a, b))
    out, x = [], lo
    for p, q in segs:
        if p > x + 0.05: out.append((x, p))
        x = max(x, q)
    if x < hi - 0.05: out.append((x, hi))
    return out
gS = gaps(lambda a, b: a.y <= OY0 + 0.01 and b.y - a.y < 1.5 and b.x - a.x > 0, OX0 + T, OX1 - T, 0)
gN = gaps(lambda a, b: b.y >= OY1 - 0.01 and b.y - a.y < 1.5, OX0 + T, OX1 - T, 0)
gE = gaps(lambda a, b: b.x >= OX1 - 0.01 and b.x - a.x < 1.5, OY0, OY1, 1)
print('GAPS S', gS, 'N', gN, 'E', gE)
def runs(a, b, g):
    out, x = [], a
    for g0, g1 in sorted(g):
        if g0 > x: out.append((x, min(g0, b)))
        x = max(x, g1)
    if x < b: out.append((x, b))
    return [(p, q) for p, q in out if q - p > 0.05]

boxes = [((X0, Y0, ZB), (X0 + T, Y1, ZT))]                                              # מערב – רציפה
for a, b in runs(Y0, Y1, gE): boxes.append(((X1 - T, a, ZB), (X1, b, ZT)))             # מזרח
for a, b in runs(X0 + T, X1 - T, gS): boxes.append(((a, Y0, ZB), (b, Y0 + T, ZT)))     # דרום
for a, b in runs(X0 + T, X1 - T, gN): boxes.append(((a, Y1 - T, ZB), (b, Y1, ZT)))     # צפון

def box(bm, a, b):
    vs = [bm.verts.new((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    def V(i, j, k): return vs[i * 4 + j * 2 + k]
    for q in ((V(0,0,0), V(0,1,0), V(1,1,0), V(1,0,0)), (V(0,0,1), V(1,0,1), V(1,1,1), V(0,1,1)),
              (V(0,0,0), V(1,0,0), V(1,0,1), V(0,0,1)), (V(0,1,0), V(0,1,1), V(1,1,1), V(1,1,0)),
              (V(0,0,0), V(0,0,1), V(0,1,1), V(0,1,0)), (V(1,0,0), V(1,1,0), V(1,1,1), V(1,0,1))):
        bm.faces.new(q)

# ארכיון החומה של v48
arc = D.collections.get('archive_v48') or D.collections.new('archive_v48')
if arc.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(arc)
arc.hide_render = True; arc.hide_viewport = True
arc['note'] = 'v49: חומת החיל של v48 (בראש 12 המעלות, z 6–16) – לפני T-375 (רמב"ם ו,א: המעלות לפנים מן החיל)'
c = old.copy(); c.data = old.data.copy(); c.name = 'archv48_chel_choma'
for col in list(c.users_collection): col.objects.unlink(c)
arc.objects.link(c); c.hide_render = True; c.hide_viewport = True; c['archived'] = 'v49 (T-375): החומה עברה לרגלי המעלות'

bm = bmesh.new()
for a, b in boxes: box(bm, a, b)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = D.meshes.new(NAME + '_v49'); bm.to_mesh(me); bm.free()
for m in old.data.materials: me.materials.append(m)
old.data = me
old['T'] = 'T-366, T-375'; old['version'] = 'v49'
old['source'] = ('רמב"ם בית הבחירה ה,ג "החיל, גבהו עשר אמות"; ו,א "ועולה מן החיל לעזרת הנשים בשתים עשרה מעלות" '
                 '(המעלות לפנים מן החיל); המאירי – חומה. מידות ב,ג "החיל, עשר אמות" (בלי ציר)')
old['note_other'] = 'לרש"י ולרא"ש החיל רווח (רוחב) 10 אמות בלי חומה – הרצועה שבמודל (רוחב 10, רצפה בגובה 6) נשארה; במחלוקת – הרמב"ם'
old['design'] = ('עובי 1 אמה – מידת מודל בלי מקור; מקום: ברגלי 12 המעלות על רצפת הר הבית (z 0–10), צמודה מבחוץ לטבעת המעלות, '
                 'בין הסורג למעלות (T-375); פתחים מול כל שער פנימי. עד v48 – בראש המעלות (archive_v48)')
old['n_boxes'] = len(boxes)
print('CHEL WALL v49 boxes', len(boxes), (X0, Y0, ZB), (X1, Y1, ZT))
sc['chel_choma'] = {'T': 'T-366,T-375', 'height': ZT - ZB, 'thick': T, 'boxes': len(boxes), 'base': 'har_habayit', 'v': 'v49'}
sc['model_version'] = 'v49'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
print('saved v49', f)
