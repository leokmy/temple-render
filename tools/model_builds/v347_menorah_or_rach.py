# v347 – סבב הענן 1.1.2027 13:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום עצם ושום קודקוד לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v347_menorah_or_rach.py work/model.blend [--test] [--out X.blend]
#
# ממצא "כתמי האור בכותלי הזהב" (TP10s/TP10t, בתוך ההיכל, לעת ערב): כתם עגול בהיר בכותל הדרומי ליד המנורה,
#   וכתם תאום בכותל הצפוני מול השולחן.
#   אבחון (A/B מקומי מ-TP10, 1024x512/24, סבב 1.1 13:35): הטלת קרן מן המצלמה פוגעת בכותל הדרום ב-(‎-158.7, 35.1, 25.2);
#   ההשתקפות המראתית משם מובילה בדיוק לאור העזר L_menorah (‎-160.7, 37.5, 25.3; 300 W, רדיוס 0.3).
#   הכתמים הם השתקפות של אור העזר הזה בזהב המבריק – אור שאין לו מקור נראה (הוא מדמה את הזוהר הכללי של המנורה).
#   ב-Cycles אין ל-specular_factor של אור השפעה (נבדק: 0 הבדל בפיקסלים); מה שקובע הוא visible_glossy של עצם האור.
#   התיקון: L_menorah.visible_glossy = False. האור ממשיך להאיר את הסביבה (diffuse) כמו קודם.
#   שבעת הנרות (L_ner_1..7) והלהבות (menorah_flames_n1..7) לא נגעים: השתקפות קטנה ורכה שלהם בזהב – אמיתית.
#   תאורה – הנחת מודל חזותית, בלי מקור למידה. אין כאן ציטוט חדש.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v347test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v347' and not test: print('already v347'); sys.exit(0)
assert sc.get('model_version') == 'v346', sc.get('model_version')
def snap():
    return {o.name: tuple(round(c, 5) for r in o.matrix_world for c in r) for o in D.objects}
s0 = snap()
L = D.objects['L_menorah']
assert L.type == 'LIGHT' and L.data.type == 'POINT' and abs(L.data.energy - 300) < 1e-3 and L.visible_glossy
L.visible_glossy = False
for i in range(1, 8):
    assert D.objects['L_ner_%d' % i].visible_glossy and D.objects['menorah_flames_n%d' % i].visible_glossy
assert snap() == s0, 'עצם זז'
L['v347'] = 'אור העזר של המנורה אינו נראה בהשתקפות (visible_glossy=False) – בלי כתמים עגולים בכותלי הזהב; מראה בלבד'
if not test: sc['model_version'] = 'v347'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v347 OK ->', outp)
