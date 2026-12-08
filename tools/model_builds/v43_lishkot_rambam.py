# v43 – T-315: שש הלשכות שבעזרה לפי הרמב"ם (בית הבחירה ה,יז). סוכן א, לילה י, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v43_lishkot_rambam.py work/model.blend   (שומר את הקובץ במקומו)
#
# המקור: הרמב"ם, בית הבחירה ה,יז – הגזית, הגולה והעץ בצפון; המלח, הפרווה והמדיחין בדרום (אומת ב-he.chabad.org, בודק לילה ו).
#   דפוס המשנה (מידות ה,ג–ד) – הפוך: המלח, הפרוה, המדיחין בצפון; העץ, הגולה, הגזית בדרום. תוספות יום טוב שם מביא נוסחא
#   "שבצפון" (והכי מייתי לה ביומא יט.). הכלל במחלוקת – הרמב"ם; דעת המשנה בדפוס נרשמת בהערה (M126, M137, הערך lishchot_haazara).
#
# מה השתנה: הלשכות שוקפו צפון↔דרום סביב ציר העזרה (y' = 90 − y; הכותל הצפוני 112.5–117.5, הדרומי ‎-27.5–‎-22.5) – כל לשכה
#   נשארת "חציה בקודש וחציה בחול" על הכותל, באותן מידות בדיוק (16×14, הגזית 20×18, גובה 6–31.5, גג זהב 31.5–32.5).
# למה לא שיקוף טהור: שיקוף בלבד היה מניח את הגזית (x ‎-55..‎-35) על שער הניצוץ (g-50, x ‎-60..‎-40 בכותל הצפוני) ואת המדיחין
#   (x ‎-108..‎-92) על שער הבכורות (g-90, x ‎-100..‎-80 בכותל הדרומי) – חוסם שערים. מקום הלשכות לאורך הכותל (מזרח-מערב) אינו
#   במקורות – מידת מודל. לכן הוחלפו ה"משבצות": כל קבוצה נכנסת לרצועת הכותל הפנויה שבצד החדש, באותו סדר ממערב למזרח כבמשנה/v42:
#     צפון: העץ ‎-152..‎-136, הגולה ‎-130..‎-114 (המשבצות של הפרוה והמלח), הגזית ‎-111..‎-91 (מזרחית ביותר, 0.5 מעטרת שער הקרבן).
#     דרום: הפרוה ‎-145..‎-129, המלח ‎-123..‎-107 (המשבצות של העץ והגולה), המדיחין ‎-53..‎-37 (מזרחית ביותר, במקום הגזית של v42).
#   שום מידה לא שונתה. דלתות הגזית (חול/קודש) ועיגול הפייס (v42) עוברים עם הלשכה; דלת הקודש ועיגול הפייס יורדים/עולים לרצפת
#   המקום החדש (עזרת כהנים 16, M020, במקום עזרת ישראל 13.5) – גובה הדלת (8) לא שונה.
# ארכיון: עותקים מוסתרים של כל גאומטריה שהוזזה – באוסף archive_v42.
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
YC = 45.0                                         # ציר העזרה: (112.5 + ‎-22.5)/2
def bbox(o):
    v = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]

arc = D.collections.get('archive_v42') or D.collections.new('archive_v42')
if arc.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(arc)
arc.hide_render = True; arc.hide_viewport = True
arc['note'] = 'v43 T-315: מקומות הלשכות של v42 (לפי דפוס המשנה) – לפני השיקוף לפי הרמב"ם'
def archive_copy(o):
    c = o.copy()
    if o.data is not None: c.data = o.data.copy()
    c.name = 'archv42_' + o.name
    for col in list(c.users_collection): col.objects.unlink(c)
    arc.objects.link(c); c.hide_render = True; c.hide_viewport = True; c['archived'] = 'v43 T-315: מקום v42 (דפוס המשנה)'
    return c

# שמאל: (מפתח, צד חדש, x-מרכז חדש) ; x-מרכז ישן מחושב מן הגוף
NEW = {'etz': ('צפון', -144.0), 'golah': ('צפון', -122.0), 'gazit': ('צפון', -101.0),
       'parvah': ('דרום', -137.0), 'melach': ('דרום', -115.0), 'madichin': ('דרום', -45.0)}
SRC = {
 'etz': 'רמב"ם בית הבחירה ה,יז (בצפון); מידות ה,ד בדפוס – בדרום',
 'golah': 'רמב"ם בית הבחירה ה,יז (בצפון); מידות ה,ד "שם היה בור הגולה והגלגל נתון עליו" – בדפוס בדרום',
 'gazit': 'רמב"ם בית הבחירה ה,יז (בצפון; "חצייה קודש וחצייה חול"); יומא כה.; מידות ה,ד בדפוס – בדרום (תוי"ט: נ"א "שבצפון")',
 'melach': 'רמב"ם בית הבחירה ה,יז (בדרום); מידות ה,ג בדפוס – בצפון',
 'parvah': 'רמב"ם בית הבחירה ה,יז (בדרום); מידות ה,ג בדפוס – בצפון',
 'madichin': 'רמב"ם בית הבחירה ה,יז (בדרום); מידות ה,ג בדפוס – בצפון',
}
dg = bpy.context.evaluated_depsgraph_get()
def floor_z(x, y, top=30.9):
    hit, loc, n, i, ob, mw = sc.ray_cast(dg, Vector((x, y, top)), Vector((0, 0, -1)))
    return (loc.z, ob.name) if hit else (None, None)

def remap_mesh(o, dx):
    """שיקוף y סביב YC והזזה ב-x, במרחב העולם; היפוך הפאות כדי שהנורמלים יישארו כלפי חוץ."""
    archive_copy(o)
    me = o.data.copy(); mw = o.matrix_world.copy()
    bm = bmesh.new(); bm.from_mesh(me)
    for v in bm.verts:
        w = mw @ v.co
        v.co = Vector((w.x + dx, 2 * YC - w.y, w.z))
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free(); me.name = o.name + '_v43'
    o.data = me; o.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()

log = []
olds = {}
for key, (side, ncx) in NEW.items():
    objs = [o for o in D.objects if o.name.startswith(key + '__') and not o.hide_render and o.type == 'MESH']
    assert objs, key
    body = [o for o in objs if '_ffffff_' in o.name][0]
    a1, a2 = bbox(body); ocx = (a1[0] + a2[0]) / 2; dx = ncx - ocx
    olds[key] = (a1, a2, dx)
    for o in objs:
        remap_mesh(o, dx)
        o['side'] = side; o['source'] = SRC[key]; o['version'] = 'v43'
        o['T315'] = 'v43: שוקף צפון↔דרום לפי הרמב"ם ה,יז; x הוזז %+.1f (משבצת פנויה, מידת מודל); מידות לא שונו' % dx
        o['note_mishna'] = 'דפוס המשנה (מידות ה,ג–ד): בצד ההפוך'
    b1, b2 = bbox(body)
    log.append((key, side, [round(a1[0], 1), round(a2[0], 1), round(a1[1], 1), round(a2[1], 1)], '->',
                [round(b1[0], 1), round(b2[0], 1), round(b1[1], 1), round(b2[1], 1)]))

# דלתות הגזית
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
gdx = olds['gazit'][2]
for nm, top in (('gazit_door_chol', 9.0), ('gazit_door_kodesh', 30.9)):
    o = D.objects[nm]; z_old = bbox(o)[0][2]
    remap_mesh(o, gdx)
    c1, c2 = bbox(o); cx_, cy_ = (c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2
    # רצפה בצד הנגדי של הדלת (מחוץ ללשכה): דלת החול – החיל (6), דלת הקודש – העזרה
    probe_y = cy_ + (1.0 if cy_ > 115 else -1.0)
    fz, fo = floor_z(cx_, probe_y, top)
    if fz is not None:
        dz = fz + 0.01 - c1[2]
        if abs(dz) > 1e-3:
            for v in o.data.vertices: v.co.z += dz
            o.data.update(); bpy.context.view_layer.update()
    o['version'] = 'v43'; o['T315'] = 'עברה עם לשכת הגזית לצפון; גובה 8 לא שונה; רצפה %s' % (fo,)
    log.append((nm, round(z_old, 2), '->', round(bbox(o)[0][2], 2), fo))

# עיגול הפייס (v42) – עובר עם הלשכה; עומדים על רצפת המקום החדש, פניהם אל המרכז
pc = D.collections.get('payis_v42')
if pc:
    ps = [o for o in pc.objects if o.name.startswith('kohen_payis_')]
    for o in ps:
        o.location.x += gdx; o.location.y = 2 * YC - o.location.y; o.location.z = -200.0   # מחוץ לדרך הקרן
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    ring = [o for o in ps if o.name != 'kohen_payis_memune']
    cx = sum(o.location.x for o in ring) / len(ring); cy = sum(o.location.y for o in ring) / len(ring)
    for o in ps:
        z, ob = floor_z(o.location.x, o.location.y, 30.0)
        o.location.z = z; o['floor_obj'] = ob or ''; o['version'] = 'v43'
        if o.name != 'kohen_payis_memune':
            o.rotation_euler[2] = math.atan2(cx - o.location.x, -(cy - o.location.y))
        else:
            o.rotation_euler[2] = math.atan2(-1, 0)
    pc['center'] = (cx, cy)
    pc['note'] = 'עיגול הפייס (יומא כה,א) – בחצי שבקודש של לשכת הגזית, שבצפון העזרה לפי הרמב"ם ה,יז (v43). מספר הכהנים – הנחת מודל.'
    log.append(('payis', round(cx, 2), round(cy, 2), sorted({round(o.location.z, 2) for o in ps})))

sc['model_version'] = 'v43'
for l in log: print('T315', l)
bpy.ops.wm.save_mainfile(filepath=f)
print('BUILT v43', f)
