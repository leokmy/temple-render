# v123 – סבב הענן, 17.12.2026 00:35. מראה בלבד; שום מידה ושום גאומטריה לא שונו.
# שימוש: python3 -I tools/model_builds/v123_ritzpa_givun.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 32 (TP01g, ריצה 49910956950, sun az -35 el 47): בשמש גבוהה הגיוון בין לוחות רחבת הר הבית (v122)
#   כמעט נעלם – הבהירות לכל לוח 0.90–1.06 (±8%) נבלעת באור החזק ובחשיפה.
#   התיקון: טווח הבהירות לכל לוח ב-har_ritzpa_v122 (צומת v122_bri) מורחב ל-0.85–1.08, והגוון החם/קר לכל לוח
#   מ-6% ל-8%. מזהה הלוח (מיפוי T-056) והשחיקה לא שונו; הכתלים והמעלות (limestone_warm) לא נגעו.
#   אין מקור לגוון אבני הרחבה; מראה בלבד (אבן מקומית).
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v123': print('already v123'); sys.exit(0)
assert sc.get('model_version') == 'v122', sc.get('model_version')
N = bpy.data.materials['har_ritzpa_v122'].node_tree.nodes
b = N['v122_bri']
assert abs(b.inputs['To Min'].default_value - 0.90) < 1e-3 and abs(b.inputs['To Max'].default_value - 1.06) < 1e-3
b.inputs['To Min'].default_value = 0.85
b.inputs['To Max'].default_value = 1.08
t = N['v122_tint']
assert abs(t.inputs['Factor'].default_value - 0.06) < 1e-3
t.inputs['Factor'].default_value = 0.08
sc['model_version'] = 'v123'
bpy.ops.wm.save_mainfile(filepath=f)
print('v123 ok')
