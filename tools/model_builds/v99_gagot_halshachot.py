# v99 – סבב הענן, 15.12.2026 22:34. מראה בלבד; שום מידה ושום גאומטריה לא שונו – רק החומר.
# שימוש: python3 -I tools/model_builds/v99_gagot_halshachot.py work/model.blend   (שומר את הקובץ במקומו)
# הממצא (TP21b גג לשכת הפרוה, ריצה 49632215153): הגג שעליו עומדים נראה כמשטח זהב מבריק.
# הבדיקה: לוחות הגג של שש הלשכות (parvah, melach, golah, gazit, madichin, etz – לוח אמה אחת בעובי, z 31.5–32.5)
#   הם עצמים *__m_e0a82a_* בחומר 'gold' – צבע המקור (e0a82a) הועתק לחומר זהב. אין מקור לגג לשכה מצופה זהב:
#   הזהב במקורות הוא בשערים (מידות ב,ג), בחזית האולם ובהיכל מבפנים. התיקון: החומר של שישה לוחות הגג
#   מוחלף ל-limestone_warm (אבן העזרה). העתקי archv42_* (גנוזים, מוסתרים ברינדור) לא נגעו.
# הכרכובים בראש כותלי העזרה (azara/nikanor/en__m_e0a82a) נשארו בזהב – שאלה פתוחה, ממצא 15 ב-station_state.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v99': print('already v99'); sys.exit(0)
assert sc.get('model_version') == 'v98', sc.get('model_version')
stone = bpy.data.materials['limestone_warm']
n = 0
for k in ['parvah', 'melach', 'golah', 'gazit', 'madichin', 'etz']:
    ob = bpy.data.objects[k + '__m_e0a82a_0.90_0.24_']
    assert len(ob.data.polygons) == 12 and abs(ob.dimensions.z - 1.0) < 0.01, (k, ob.dimensions)
    for s in ob.material_slots:
        assert s.material.name == 'gold'
        s.material = stone
    n += 1
print('roofs', n); assert n == 6
sc['model_version'] = 'v99'
bpy.ops.wm.save_mainfile(filepath=f)
print('saved v99')
