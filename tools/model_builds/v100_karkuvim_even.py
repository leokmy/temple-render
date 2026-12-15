# v100 – סבב הענן, 15.12.2026 23:35. מראה בלבד; שום מידה ושום גאומטריה לא שונו – רק החומר.
# שימוש: python3 -I tools/model_builds/v100_karkuvim_even.py work/model.blend   (שומר את הקובץ במקומו)
# ממצא 15: הכרכובים בראש כותלי העזרה (azara), ניקנור (nikanor) ועזרת הנשים (en) – רצועות בגובה 1.2 אמות
#   בחומר 'gold' (צבע המקור e0a82a הועתק לזהב, כמו גגות הלשכות שתוקנו ב-v99). אין מקור לכרכוב מצופה זהב:
#   הזהב במקורות – בשערים (מידות ב,ג: "כל השערים שהיו שם נשתנו להיות של זהב חוץ משערי ניקנור"),
#   בחזית האולם ובהיכל מבפנים. השאלה נשאלה בלוח התיאום (15.12 22:50) ולא נענתה; לפי ההודעה שם – לאבן.
#   השערים (g-*), הבית (bayit, ראש הבית/כלה עורב) והעיר לא נגעו.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v100': print('already v100'); sys.exit(0)
assert sc.get('model_version') == 'v99', sc.get('model_version')
stone = bpy.data.materials['limestone_warm']
n = 0
for k in ['azara', 'nikanor', 'en']:
    ob = bpy.data.objects[k + '__m_e0a82a_0.90_0.24_']
    assert abs(ob.dimensions.z - 1.2) < 0.05, (k, ob.dimensions)
    for s in ob.material_slots:
        assert s.material.name == 'gold', (k, s.material.name)
        s.material = stone
    n += 1
print('cornices', n); assert n == 3
sc['model_version'] = 'v100'
bpy.ops.wm.save_mainfile(filepath=f)
print('saved v100')
