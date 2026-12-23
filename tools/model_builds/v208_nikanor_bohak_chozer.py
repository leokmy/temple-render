# v208 – סבב הענן 23.12.2026 19:34. מראה (חומר) בלבד: שום קודקוד, מידה או מקום לא השתנו.
# הממצא (בעין ו-visual_qa, V207n, 1280x720/64, ריצה 51397325187): ב-v207 החספוס הונמך ל-0.24–0.55, ובמבט ממערב
#   (V207n_nikanor_N_mimaarav) הבהק השמש חזר ונשרף בראש הכנף הצפונית – 3.8% פיקסלים שרופים (visual_qa נכשל; ב-V205n היו 0%).
#   ממזרח (V207n_nikanor_N_mimizrach) סיבי העץ כמעט נעלמו, אבל הכנף עדיין שטוחה וכתומה.
# התיקון: v93_rough חוזר ל-0.45–0.60 (ערכי v205). נשארים מ-v207: ניגוד גווני ההברשה הקטן ו-bump הריקוע 0.20,
#   שמראה מתכת מרוקעת ממערב. בנוסף v93_hammer_bump 0.20→0.28, כדי ששבירת המשטח תיראה גם בחספוס הגבוה.
#   הנחושת נשארת "נחשתן מצהיב" (מידות ב,ג); "נחושתן מוצהבת היתה" (יומא לח,א); "מצפה נחשת דומה לזהב" (רמב"ם בית הבחירה ה,ה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v208_nikanor_bohak_chozer.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v208' and not test: print('already v208'); sys.exit(0)
assert sc.get('model_version') == 'v207', sc.get('model_version')
m = bpy.data.materials['corinthian_bronze']
users = sorted(o.name for o in bpy.data.objects if o.type == 'MESH' and m.name in [s.name for s in o.data.materials if s])
assert users == ['nikanor_door_N', 'nikanor_door_S'], users
N = m.node_tree.nodes
r = N['v93_rough']
assert abs(r.inputs['To Min'].default_value - 0.24) < 1e-4 and abs(r.inputs['To Max'].default_value - 0.55) < 1e-4
r.inputs['To Min'].default_value = 0.45
r.inputs['To Max'].default_value = 0.60
hb = N['v93_hammer_bump']; assert abs(hb.inputs['Strength'].default_value - 0.20) < 1e-4
hb.inputs['Strength'].default_value = 0.28
m['v208'] = 'הבהק ממערב חזר ב-v207 (3.8% שרוף): חספוס חזר ל-0.45–0.60, ריקוע 0.28; מראה בלבד'
if not test:
    sc['model_version'] = 'v208'
    sc['v208_note'] = 'corinthian_bronze roughness back to 0.45-0.60 (v207 glare burnt 3.8% from the west), hammer bump 0.28. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v208', outp)
