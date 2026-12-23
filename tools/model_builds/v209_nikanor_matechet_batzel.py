# v209 – סבב הענן 23.12.2026 20:34. מראה (חומר) בלבד: שום קודקוד, מידה או מקום לא השתנו.
# הממצא (בעין, V208n_nikanor_N_mimizrach, 1280x720/64, ריצה 51399832671): ממזרח, כשהכנף הצפונית של דלתות ניקנור בצל,
#   היא נראית כקרש אורן: לוח כתום-בהיר שטוח עם פסים אנכיים דקים, בלי שום השתקפות של הסביבה.
# הסיבה: (1) מיפוי ההברשה v93_brush_map מתוח פי 24 לאורך z (6,6,0.25), והחספוס משתנה לפיו – פסים אנכיים ארוכים, כמו סיבי עץ;
#   (2) בחספוס 0.45–0.60 (שנדרש כדי שהבהק השמש ממערב לא יישרף) מתכת בצל מחזירה רק אור שמיים מפוזר, ונראית כצבע מט.
# התיקון: (1) מיפוי ההברשה 6,6,0.25 → 6,6,1.5 (הפסים מתקצרים לכתמי ליטוש, בלי "סיב"); (2) צבע הבסיס כהה מעט
#   (honey 0.80/0.58/0.26–0.88/0.65/0.31 → 0.74/0.52/0.22–0.82/0.59/0.27), כדי שהגוון לא ייראה כאורן בהיר.
#   הנחושת נשארת "נחשתן מצהיב" (מידות ב,ג); "נחושתן מוצהבת היתה" (יומא לח,א); "מצפה נחשת דומה לזהב" (רמב"ם בית הבחירה ה,ה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v209_nikanor_matechet_batzel.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v209' and not test: print('already v209'); sys.exit(0)
assert sc.get('model_version') == 'v208', sc.get('model_version')
m = bpy.data.materials['corinthian_bronze']
users = sorted(o.name for o in bpy.data.objects if o.type == 'MESH' and m.name in [s.name for s in o.data.materials if s])
assert users == ['nikanor_door_N', 'nikanor_door_S'], users
N = m.node_tree.nodes
bm = N['v93_brush_map'].inputs['Scale']
assert abs(bm.default_value[2] - 0.25) < 1e-4, tuple(bm.default_value)
bm.default_value = (6.0, 6.0, 1.5)
h = N['v93_honey']
a, b = h.inputs[6], h.inputs[7]
assert abs(a.default_value[0] - 0.80) < 1e-3 and abs(b.default_value[0] - 0.88) < 1e-3
a.default_value = (0.74, 0.52, 0.22, 1.0)
b.default_value = (0.82, 0.59, 0.27, 1.0)
# נוסתה גם שכבת ליטוש (Coat 0.35/0.18, ו-0.25/0.35): ב-A/B מקומי 640x360/16 ממערב 3.4% ו-3.3% שרוף (v208: 2.6%), ולכן לא נכנסה.
#   בלעדיה: 1.6% שרוף ממערב; ממזרח הסיבים נעלמו, והכנף עדיין מט – ממצא פתוח (מתכת חלקה בצל מחזירה סביבה אחידה).
m['v209'] = 'ממזרח בצל הכנף נראתה כקרש: הברשה 6,6,1.5, צבע כהה מעט; מראה בלבד'
if not test:
    sc['model_version'] = 'v209'
    sc['v209_note'] = 'corinthian_bronze: brush map z 0.25->1.5 (no wood grain), base a bit darker. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v209', outp)
