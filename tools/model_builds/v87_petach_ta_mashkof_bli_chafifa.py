# v87 – סוכן א, סבב תחנה 14 (התחנה הביתית), 14.12.2026. תיקון רשת קטן בעצם אחד; שום מידה חיצונית, מקום, חומר או שם לא שונו; לא נוספו פוליגונים.
# שימוש: python3 -I tools/model_builds/v87_petach_ta_mashkof_bli_chafifa.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# T-1552 (סוכן א, תחנה 14): בפריים K66a_petach_ta_baheichal של v86 נראו שני ריבועים שחורים בשני קצות המשקוף של מסגרת הפתח מן התא
#   להיכל (heichal_ta_petach_v66). הסיבה: המסגרת בנויה משלוש תיבות – שתי מזוזות (גובה 22.01..26.3) ומשקוף (25.95..26.3, לכל הרוחב) –
#   והמזוזות עלו עד ראש המשקוף, כך שבקצות המשקוף פאות המזוזה ופאות המשקוף היו באותו מישור זו על זו (חפיפה בתוך אותו עצם; coplanar_check
#   בודק רק זוגות של שני עצמים). ב-Cycles החפיפה נצבעה שחור. עד v85 המסגרת הייתה שיש לבן והכתם לא נראה בפריימים.
#   התיקון: שמונת קודקודי ראש המזוזות הונמכו מ-26.3 אל תחתית המשקוף (25.95). המשקוף מונח על המזוזות; אין עוד פאות חופפות.
#   המידות החיצוניות של המסגרת (x ‎-137.3..‎-134.7, y 54.7..55.07, גובה 22.01..26.3), החומר (gold – T-1525) ומספר הפוליגונים (18) – כמקודם.
#   מקור לפתח: מידות ד,ג ("ואחד להיכל"); לזהב: מידות ד,א ("שכל הבית טוח בזהב חוץ מאחר הדלתות"). התיקון עצמו – תיקון רינדור, בלי שינוי מידה.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v87': print('already v87'); sys.exit(0)
assert sc.get('model_version') == 'v86', sc.get('model_version')
o = bpy.data.objects['heichal_ta_petach_v66']; me = o.data
assert me.users == 1 and len(me.polygons) == 18 and [s.material.name for s in o.material_slots] == ['gold']
jv = set(vi for pi in range(12) for vi in me.polygons[pi].vertices)        # שתי המזוזות (פוליגונים 0..11)
lv = set(vi for pi in range(12, 18) for vi in me.polygons[pi].vertices)    # המשקוף (12..17)
assert not (jv & lv) and len(jv) == 16 and len(lv) == 8
top = max(v.co.z for v in me.vertices); lb = min(me.vertices[vi].co.z for vi in lv)
bb0 = [tuple(round(x, 4) for x in c) for c in o.bound_box]
n = 0
for vi in jv:
    if abs(me.vertices[vi].co.z - top) < 1e-4: me.vertices[vi].co.z = lb; n += 1
assert n == 8, n
me.update()
assert [tuple(round(x, 4) for x in c) for c in o.bound_box] == bb0          # המידות החיצוניות לא השתנו
o['v87'] = 'T-1552: ראשי המזוזות הונמכו אל תחתית המשקוף (25.95) – אין פאות חופפות בין המזוזות למשקוף; המידות החיצוניות, החומר ומספר הפוליגונים כמקודם'
sc['model_version'] = 'v87'
sc['v87_note'] = ('T-1552 heichal_ta_petach_v66: jamb tops lowered to the lintel underside (no coplanar overlap inside the object; black squares at the lintel ends gone). '
                  'Outer size, place, material and polygon count unchanged; no measure changed.')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v87: moved', n, 'verts to', round(lb, 3))
