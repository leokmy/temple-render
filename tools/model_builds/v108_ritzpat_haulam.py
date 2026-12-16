# v108 – סבב הענן, 16.12.2026 05:35. מראה בלבד; שום מידה, קודקוד או מקום לא שונו – רק שיבוץ חומר לפאה העליונה של רצפת האולם.
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v108_ritzpat_haulam.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 22 (חלק ב', TP09c, ריצה 49703660272): רצפת האולם וההיכל היא הפאה העליונה של גוש היסוד של הבית (bayit__…, פאות 2 ו-3,
#   שתיים חופפות, x ‎-209..-109, y 10..80, z 22) בחומר bayit_marble_white – ב-v107 המישקים רק בפאות אנכיות, ולכן הרצפה
#   משטח לבן אחיד בלי לוחות ובלי מישקים, נראה כפלסטיק ולא כרצפת אבן. (ulamFloor__ הוא רק דפנות היסוד, בלי פאה עליונה.) רצפת העזרה (azara_pavement_slabs,
#   v91: לוחות 3x2 אמות במרחב העולם, מישק אבק-אבן מט, רק בפאות שפניהן למעלה) כבר עברה בעין.
# התיקון: שתי הפאות העליונות של היסוד מקבלות את azara_pavement_slabs (משבצת חומר רביעית); שאר הפאות לא שונו.
#   אין מקור לחומר שונה לרצפת האולם; גודל הלוחות – מראה בלבד, כמו בעזרה.
# (ניסיון נפרד לממצא 22 חלק א' – צבע דלתות ההיכל החיצונות – נעצר: measure_guard נועל אותן לצבע gold, T-1459/T-1530; לא שונה.)
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v108': print('already v108'); sys.exit(0)
assert sc.get('model_version') == 'v107', sc.get('model_version')
o = bpy.data.objects['bayit__m_ffffff_0.00_0.60_tex']
pav = bpy.data.materials['azara_pavement_slabs']
names = [s_.material.name for s_ in o.material_slots]
assert names == ['bayit_marble_white', 'bayit_pnim_mat_v68', 'bayit_marble_achar_hadlatot_v78'], names
o.data.materials.append(pav)
mw = o.matrix_world; mw3 = mw.to_3x3()
top = [p for p in o.data.polygons if (mw3 @ p.normal).normalized().z > 0.99 and abs((mw @ p.center).z - 22) < 0.05 and p.area > 1000]
assert sorted(p.index for p in top) == [2, 3], [p.index for p in top]
for p in top: assert p.material_index == 0; p.material_index = 3
o['v108'] = 'finding 22b: top face -> azara_pavement_slabs (look only, no source for a different floor)'
sc['model_version'] = 'v108'
bpy.ops.wm.save_mainfile(filepath=f)
print('v108 saved; faces', [p.index for p in top])
