# v40 – T-226: שני הפשפשין של השער הגדול של ההיכל וסדר הפתיחה. סוכן א, 8.12.2026.
# שימוש: python3 -I tools/model_builds/v40_heichal_pishpashin.py work/model.blend   (שומר את הקובץ במקומו)
#
# מידות ד,ב – "שני פשפשין היו לו לשער הגדול, אחד בצפון ואחד בדרום. שבדרום לא נכנס בו אדם מעולם, ועליו הוא מפורש על ידי
#   יחזקאל (מד,ב): ויאמר אלי ה' השער הזה סגור יהיה לא יפתח... נטל את המפתח ופתח את הפשפש, נכנס להתא ומן התא להיכל"
#   (אומת מול data/texts, לילה ל: "נטל את המפתח ופתח את הפשפש, נכנס לתא, ומן התא אל ההיכל"). תמיד ג,ז – סדר הפתיחה: מי שזכה בדישון מזבח הפנימי נכנס בפשפש הצפוני, לתא ומן התא
#   להיכל, עד שהגיע לשער הגדול, ופתחו מבפנים; לא היו שוחטים עד ששמעו קול השער הגדול שנפתח (במילים שלנו; לשון המשנה אומת מול data/texts, לילה ל).
# במודל: השער הגדול 10×20 (מידות ד,א) – לא שונה; תויג בלבד (title_he, source, opening_order).
# הפשפשין נבנו כדלתות סגורות בפני הכותל המזרחי של ההיכל (פני הכותל הפונים לאולם), לפני התאים: הצפוני – מול התא הצפוני
#   (התא 6 אמות, מעבר לכותל ההיכל 6 – מידות ד,ז), הדרומי – מול התא הדרומי. התאים עצמם אינם חלולים במודל; לכן הפשפש הוא דלת
#   סגורה בלבד (ממילא הדרומי "לא נכנס בו אדם מעולם"). מידת הפשפש אינה מפורשת – הנחת מודל: 2×4 אמות (כפשפש בית המוקד, T-228):
#   גובה 4 מעל גובה כהן 3.5 (החלטת מיכאל), קטן בהרבה מן השער הגדול. מקומו בגובה – על רצפת ההיכל/האולם (22).
#   החומר – כחומר דלתות השער הגדול (הנחת מודל). משקוף ומזוזות – אבן, החלטת עיצוב בלי מקור.
import bpy, bmesh, sys
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene

def bbox(o):
    v = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]

def box(bm, a, b):
    vs = [bm.verts.new((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    def V(i, j, k): return vs[i * 4 + j * 2 + k]
    for q in ((V(0,0,0), V(0,1,0), V(1,1,0), V(1,0,0)), (V(0,0,1), V(1,0,1), V(1,1,1), V(0,1,1)),
              (V(0,0,0), V(1,0,0), V(1,0,1), V(0,0,1)), (V(0,1,0), V(0,1,1), V(1,1,1), V(1,1,0)),
              (V(0,0,0), V(0,0,1), V(0,1,1), V(0,1,0)), (V(1,0,0), V(1,1,0), V(1,1,1), V(1,0,1))):
        bm.faces.new(q)

def make(name, boxes, mat):
    bm = bmesh.new()
    for a, b in boxes: box(bm, a, b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = D.meshes.new(name + '_v40'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = D.objects.get(name)
    if o is None:
        o = D.objects.new(name, me); sc.collection.objects.link(o)
    else:
        o.data = me
    o.matrix_world = Matrix.Identity(4); o['version'] = 'v40'; o['T'] = 'T-226'
    return o

# פני הכותל הפונים לאולם – נמדד בקרן ray_cast מתוך האולם מערבה, בכל אחד משני מקומות הפשפשין
dg = bpy.context.evaluated_depsgraph_get()
gate_a, gate_b = bbox(D.objects['heichalDoor__m_ffffff_0.00_0.60_tex'])   # הכותל שמעל השער הגדול: x -131..-125
x_face_nom = gate_b[0]                                                       # ‎-125 – פני הכותל לצד האולם
door_mat = D.objects['heichal_door_out_N'].data.materials[0]
stone = D.objects['heichalDoor__m_ffffff_0.00_0.60_tex'].data.materials[0]
FLOOR = 22.0; W, H = 2.0, 4.0
heichal_y0, heichal_y1 = 35.0, 55.0          # תוך ההיכל 20 (מידות ד,ז)
SPOTS = {'N': heichal_y1 + 6 + 3, 'S': heichal_y0 - 6 - 3}   # אמצע התא: כותל ההיכל 6 + חצי התא 6 (מידות ד,ז)
made = {}
for side, yc in SPOTS.items():
    hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, Vector((x_face_nom + 6.0, yc, FLOOR + 2.0)), Vector((-1, 0, 0)))
    xf = loc.x if hit and abs(loc.x - x_face_nom) < 1.0 else x_face_nom
    print('wall face at y', yc, '->', round(xf, 3), ob.name if hit else None)
    nm = 'heichal_pishpash_' + side
    d = make(nm, [((xf, yc - W / 2, FLOOR), (xf + 0.12, yc + W / 2, FLOOR + H))], door_mat)
    fr = make(nm + '_frame', [((xf, yc - W / 2 - 0.3, FLOOR + H), (xf + 0.25, yc + W / 2 + 0.3, FLOOR + H + 0.4)),
                               ((xf, yc - W / 2 - 0.3, FLOOR), (xf + 0.2, yc - W / 2, FLOOR + H)),
                               ((xf, yc + W / 2, FLOOR), (xf + 0.2, yc + W / 2 + 0.3, FLOOR + H))], stone)
    fr['title_he'] = 'משקוף ומזוזות הפשפש'; fr['design'] = 'אבן – החלטת עיצוב, בלי מקור'
    d['design'] = '2×4 אמות – הנחת מודל: המידה אינה מפורשת; גובה 4 מעל גובה כהן 3.5, כפשפש בית המוקד (T-228)'
    d['note'] = 'מידה לא מפורשת במקורות – הנחת מודל (T-226). התא שמאחורי הפשפש אינו חלול במודל – הפשפש דלת סגורה'
    made[side] = d
made['N']['title_he'] = 'הפשפש הצפוני של השער הגדול – בו נכנסים לתא ומן התא להיכל'
made['N']['source'] = 'מידות ד,ב; תמיד ג,ז (אומת)'
made['S']['title_he'] = 'הפשפש הדרומי של השער הגדול – "השער הזה סגור יהיה, לא יפתח"'
made['S']['source'] = 'מידות ד,ב; יחזקאל מד,ב; תמיד ג,ז "שבדרום לא נכנס בו אדם מעולם" (אומת מול data/texts, לילה ל)'
for nm in ('heichal_door_out_N', 'heichal_door_out_S'):
    o = D.objects[nm]
    o['title_he'] = 'השער הגדול של ההיכל – ' + ('הדלת הצפונית' if nm.endswith('N') else 'הדלת הדרומית')
    o['source'] = 'מידות ד,א (פתחו של היכל גבהו עשרים אמה ורחבו עשר אמות); מידות ד,ב; תמיד ג,ז'
    o['opening_order'] = 'נפתח מבפנים: הנכנס בפשפש הצפוני לתא ומן התא להיכל, הגיע לשער הגדול ופתחו (תמיד ג,ז; מידות ד,ב – אומת)'
    o['T'] = 'T-226'
bpy.ops.wm.save_mainfile(filepath=f)
print('T-226 OK', {k: [round(v, 2) for v in bbox(o)[0] + bbox(o)[1]] for k, o in made.items()})
