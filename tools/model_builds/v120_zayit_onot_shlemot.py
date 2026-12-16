# v120 – סבב הענן, 16.12.2026 15:45. מראה בלבד; שום מידה ושום גאומטריה לא שונו. רק החומר zayit_alva_v97 (צמרות הזית).
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v120_zayit_onot_shlemot.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 27 (TP20i, ריצה 49799474845): מסכת האונות של v119 מנתקת לעתים אונה קטנה מן הצמרת – שבר מרחף בשולי העץ הקרוב;
#   ובעץ השמאלי חריצים כהים (פנים הצמרת בצל נראה דרך החתך).
#   הסיבה: לרעש האונות (v119_onot) Detail 2 – הקומות הדקות שלו יוצרות "איים" קטנים מעל הסף בתוך אזור חתוך,
#   והסף המרבי 0.85 בטבעת השוליים חותך כמעט עד הליבה, כך שהחתך עמוק ונפתח אל פנים הגוש.
#   התיקון: סף מרבי 0.85 → 0.60 (חתך רדוד יותר – האונה נשארת מחוברת לגוש), ו-Translucent 0.18 → 0.24
#   (פנים הצמרת שנחשף בחתך מואר מעט מאחור, לא שחור). הצל משתמש באותה מסכה – לא שונה בנפרד.
#   נדחה (A/B 1024x512 מ-TP20): Detail 0 – בלי הקומות הדקות הסף יוצר "קרניים" חלקות וחדות וחריץ שחור עמוק,
#   ובעצים משמאל יותר גושים מנותקים. Detail נשאר 2.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v120': print('already v120'); sys.exit(0)
assert sc.get('model_version') == 'v119', sc.get('model_version')
N = bpy.data.materials['zayit_alva_v97'].node_tree.nodes
N['v119_taba_rechava'].inputs['To Max'].default_value = 0.60
N['v119_mix_translucent'].inputs['Fac'].default_value = 0.24
sc['model_version'] = 'v120'
bpy.ops.wm.save_mainfile(filepath=f)
print('v120 ok')
