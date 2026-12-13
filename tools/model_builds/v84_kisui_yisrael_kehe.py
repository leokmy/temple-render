# v84 – סוכן א, סבב תחנה 11, 13.12.2026. שינוי חומר אחד בלבד; שום מידה, מקום, רשת או שם של עצם לא שונו.
# שימוש: python3 -I tools/model_builds/v84_kisui_yisrael_kehe.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# T-1454 / T-1456 (הבודק והמנהל, תחנה 10): בפריים K68b_axis הכיפה הבהירה של הישראלי (חומר kisui_rosh_yisrael_A, "פשתן טבעי
# בהיר" 0.56/0.48/0.34) נקראת באור השמש לבנה-שמנת – קרוב מדי למגבעת הכהונה. ההחלטה (מיכאל, 13.12.2026; data/decision_kisui_rosh.md):
# לכל דמות כיסוי ראש; הגוון – בחירת הסבב, ובלבד שלא יתחלף בלבן של בגדי הכהונה. כאן הגוון הוכהה לחום-זית (0.40/0.33/0.18) –
# כהה מן הקודם, ועדיין נבדל מכיפת הלויים (חום-גמל 0.36/0.25/0.14) ומגוון B (אפור-חום 0.34/0.31/0.28). מראה בלבד, אין מקור.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v84': print('already v84'); sys.exit(0)
assert sc.get('model_version') == 'v83', sc.get('model_version')
m = bpy.data.materials['kisui_rosh_yisrael_A']
pr = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
old = [round(x, 3) for x in pr.inputs['Base Color'].default_value]
pr.inputs['Base Color'].default_value = (0.40, 0.33, 0.18, 1.0)
m.diffuse_color = (0.40, 0.33, 0.18, 1.0)
m['v84'] = 'T-1454/T-1456: darkened from 0.56/0.48/0.34 so it never reads as white (migbaat); look only'
sc['model_version'] = 'v84'
sc['v84_note'] = 'T-1454/T-1456: kisui_rosh_yisrael_A darkened (0.40/0.33/0.18). Material only; no measure changed.'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v84', old, '->', [round(x, 3) for x in pr.inputs['Base Color'].default_value])
