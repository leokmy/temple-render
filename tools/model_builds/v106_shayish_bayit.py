# v106 – סבב הענן, 16.12.2026 03:35. מראה בלבד; שום מידה ושום גאומטריה לא שונו – רק החומר bayit_marble_white.
# שימוש: python3 -I tools/model_builds/v106_shayish_bayit.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 21: כותלי הבית והאולם מבחוץ (bayit__/ulam__ ועוד 10 עצמים בחומר bayit_marble_white) נראו כטפט:
#   פסים אנכיים גליים וחוזרים כל ~5 אמות. הסיבה: צבע הבסיס הוא Wave Texture (BANDS X, עיוות 14) דרך Color Ramp
#   (0.84..0.92), ותמונת השיש T-133 (עם נדבכי 2 אמות) נכנסה רק ב-14% (Mix.001, MULTIPLY). על כותל במישור XZ
#   פסי X נראים כעורקים אנכיים מלאכותיים.
# התיקון: טווח ה-Color Ramp צומצם (0.87..0.905 – העורקים הפרוצדורליים כמעט נעלמים) ומשקל תמונת השיש עלה ל-0.35 –
#   עורקי שיש טבעיים ונדבכים נראים. הבהירות הממוצעת בבדיקה (960x540, גג לשכת הפרוה) 163→161.
# מקור לשיש לבן: "בנין הורדוס... באבני שיש" (בבא בתרא ד,א; סוכה נא,ב) – הצבע לא שונה.
# נשאר (לא בסבב זה): אין מישקים אנכיים בין האבנים (התמונה בנדבכים בלבד).
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v106': print('already v106'); sys.exit(0)
assert sc.get('model_version') == 'v105', sc.get('model_version')
m = bpy.data.materials['bayit_marble_white']; N = m.node_tree.nodes
e = N['Color Ramp'].color_ramp.elements
assert len(e) == 2
e[0].color = (0.87, 0.86, 0.84, 1.0)
e[1].color = (0.905, 0.895, 0.87, 1.0)
N['Mix.001'].inputs[0].default_value = 0.35
sc['model_version'] = 'v106'
bpy.ops.wm.save_mainfile(filepath=f)
print('v106 saved')
