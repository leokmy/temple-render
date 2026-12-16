# v121 – סבב הענן, 16.12.2026 17:35. מראה בלבד; שום מידה ושום גאומטריה לא שונו – רק חומר הסיד של המזבח והכבש.
# שימוש: python3 -I tools/model_builds/v121_sid_mizbeach.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 28 (TP12b, TP04f, ריצות 49821795151, 49824257519): הסיד על דופן המזבח נראה כרשת מצולעים – פסיפס אבני שדה.
#   הסיבה: v104 העלה את בליטת אבני הוורונוי שמתחת לסיד (v93_avanim_bump) מ-0.05 ל-0.4, והכהה עד 13% במישקים.
#   אבל המזבח מסויד ("ומסיידין אותו פעמים בשנה" – מידות ג,ד), כך שהסיד ממלא את המישקים ומחליק את הפנים;
#   האבנים השלמות ניכרות מתחתיו רק כגלים רכים, לא כמישקים חדים.
#   התיקון: בליטה 0.4 → 0.15, והכהיית המישקים 13% → 5% (To Min 0.87 → 0.95). הגיוון של v102 והלבן נשארים.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v121': print('already v121'); sys.exit(0)
assert sc.get('model_version') == 'v120', sc.get('model_version')
N = bpy.data.materials['altar_lime_plaster'].node_tree.nodes
N['v93_avanim_bump'].inputs['Strength'].default_value = 0.15
N['v104_mishkim_r'].inputs['To Min'].default_value = 0.95
sc['model_version'] = 'v121'
bpy.ops.wm.save_mainfile(filepath=f)
print('v121 ok')
