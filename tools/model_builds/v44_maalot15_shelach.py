# v44 – חמש עשרה המעלות: שלח (עומק) כל מעלה חצי אמה. סוכן א, לילה יא, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v44_maalot15_shelach.py work/model.blend   (שומר את הקובץ במקומו)
#
# המקור: מידות ב,ג – "כל המעלות שהיו שם רום מעלה חצי אמה ושלחה חצי אמה חוץ משל אולם"; רמב"ם בית הבחירה ו,ב
#   (עולים מעזרת נשים לעזרת ישראל בחמש עשרה מעלות, רום כל אחת חצי אמה ושלחה חצי אמה). מידות ב,ה – "כחצי גורן עגולה".
# הממצא (סוכן ד, לילה י, הערך chamesh_esre_maalot): במודל עד v43 – חצאי עיגולים על ציר שער ניקנור (x=-28, y=45) ברדיוסים
#   5, 6, 7 ... 19 – כלומר שלח אמה אחת לכל מעלה. הגובה (15 × חצי אמה = 7.5, M009) היה נכון.
# התיקון: כל קודקוד ברדיוס r ≥ 5 מן הציר עובר לרדיוס 5 + (r − 5)/2 באותו כיוון. העליונה (רדיוס 5 = רוחב השער 10/2,
#   M-check "top Nikanor step spans the gate opening") והגבהים אינם זזים; התחתונה – רדיוס 12 במקום 19 (7 אמות של שלח
#   ל-14 מעלות + המשטח העליון שבפתח).
# ההנחה (מתועדת): המעלות יוצאות מן השער לתוך עזרת נשים (מזרחה, x > -28) – כמו במודל עד עתה; רצפת עזרת נשים (6, M-check
#   "Ezrat Nashim floor 6") ורצפת עזרת ישראל (13.5, M010) אינן משתנות; רק השטח שהמעלות תפסו בעזרת נשים קטן מ-19 ל-12 אמות.
#   שום עצם אחר אינו עומד על המעלות (נבדק: אין עצמים נראים ברדיוס 21 מזרחית לשער מתחת לגובה 14).
# נבדק גם: מעלות החיל (12, M004) – שלח 0.5 (רצועות 0.5 בכל צד) – תקין; הדוכן (M017) – שלח 0.5 – תקין; מעלות האולם –
#   "חוץ משל אולם" (מידות ג,ו – שלח אמה ורבדים, M039/M133/M134) – אינן בכלל.
# ארכיון: עותק מוסתר archv43_maalot15 באוסף archive_v43.
import bpy, sys, math
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
CX, CY, R0 = -28.0, 45.0, 5.0

arc = D.collections.get('archive_v43') or D.collections.new('archive_v43')
if arc.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(arc)
arc.hide_render = True; arc.hide_viewport = True
arc['note'] = 'v44: חמש עשרה המעלות של v43 (שלח אמה) – לפני התיקון לחצי אמה (מידות ב,ג)'

o = D.objects['maalot15__m_ffffff_0.00_0.70_tex']
if o.get('shelach') == 0.5:
    print('already v44'); sys.exit(0)
c = o.copy(); c.data = o.data.copy(); c.name = 'archv43_maalot15'
for col in list(c.users_collection): col.objects.unlink(c)
arc.objects.link(c); c.hide_render = True; c.hide_viewport = True; c['archived'] = 'v44: שלח אמה (בלי מקור)'

mw = o.matrix_world; mi = mw.inverted()
n = 0
for v in o.data.vertices:
    w = mw @ v.co
    dx, dy = w.x - CX, w.y - CY; r = math.hypot(dx, dy)
    if r >= R0 - 1e-6 and r > 1e-9:
        nr = R0 + (r - R0) * 0.5
        w2 = Vector((CX + dx / r * nr, CY + dy / r * nr, w.z))
        v.co = mi @ w2; n += 1
o.data.update()
o['shelach'] = 0.5
o['source'] = 'מידות ב,ג; ב,ה; רמב"ם בית הבחירה ו,ב (v44)'
sc['model_version'] = 'v44'
print('moved verts', n)
bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
print('saved', f)
