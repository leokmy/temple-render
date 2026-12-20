# v171 – סבב הענן 20.12.2026 17:35. מראה בלבד: אור עמום וחם באולם הגדול של בית המוקד (בלי גאומטריה, בלי מידה, בלי עצם נראה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v171_or_haulam.py work/model.blend [--test] [--out X.blend] [--w 120]
#
# ממצא בעין (TP23t מול TP23u, סבב 16:34; ושחזור מקומי 512/16 בסבב הזה): בחשיפה 0 הלשכה כלילה, אבל האולם הגדול שמאחורי המצלמה
#   שחור לגמרי (14.3% פיקסלים שחורים, visual_qa נכשל). הסיבה: המדורה בגומחה (מערב האולם), ואור הנקודה שלה (L_moked_medura) כמעט
#   אינו יוצא מן הגומחה אל האולם – Cycles מחזיר מעט מדי אור מן הקירות המוארים.
# התיקון: אור שטח רך, עמום וחם (Area 10x10 אמות, ‎~1900K) גבוה במרכז האולם, פונה מטה – השלמת החזר אור המדורה אל האולם.
#   נוסח א (3.5x4 בפתח הגומחה, פונה מזרחה) נוסה ב-A/B ונפסל: האיר רק את העמודים שליד המצלמה, והאולם נשאר שחור.
#   אינו נראה במצלמה (visible_camera=False) ואינו עצם בבניין; אין טענה למקור אור חדש. כך אפשר לרנדר את TP23 בחשיפה ~0.
# מקור למקום המדורה ולקיומה כמו v153–v170: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); פירוש המשניות לרמב"ם, מידות א,ו.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
W = float(args[args.index('--w') + 1]) if '--w' in args else 600.0
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v171' and not test: print('already v171'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v170', sc.get('model_version')
assert 'L_moked_haulam_v171' not in D.objects

src = D.objects['L_moked_medura']
ld = D.lights.new('L_moked_haulam_v171', 'AREA')
ld.shape = 'RECTANGLE'; ld.size = 10.0; ld.size_y = 10.0
ld.energy = W
ld.color = (1.0, 0.52, 0.22)          # כתום-חם כאור המדורה (~1900K)
ld['v171'] = 'השלמת החזר אור המדורה מן הגומחה אל האולם הגדול – מראה בלבד, לא מקור אור חדש'
o = D.objects.new('L_moked_haulam_v171', ld)
for c in src.users_collection: c.objects.link(o)
o.location = (-169.0, 116.0, 25.0)    # מרכז האולם הגדול (x ‎-176..‎-158, y 103.5..126.5; רצפה ~16.5), 8.5 אמות מעל הרצפה
o.rotation_euler = (0.0, 0.0, 0.0)    # פונה מטה
o.visible_camera = False
o.visible_glossy = False
if not test:
    sc['model_version'] = 'v171'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v171 ok', outp, W)
