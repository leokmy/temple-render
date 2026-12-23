# v210 – סבב הענן 23.12.2026 21:34. מראה (חומר) בלבד: שום קודקוד, מידה או מקום לא השתנו.
# *** נדחה בסבב עצמו (A/B מקומי 640x360/16, לא נכנס לדגם): ברק 0.26/רדיוס 0.30 – בלי הבדל נראה ממזרח, ממערב 1.82% שרוף (v209: 1.59%);
#     ברק 0.12/רדיוס 0.50 – ממזרח נקודות כהות כמו פצעים (הגומות החלקות מחזירות סביבה כהה), ממערב 2.87% שרוף. נשמר כתיעוד בלבד.
# הממצא (בעין, V209n_nikanor_N_mimizrach, 1280x720/64, ריצה 51410311989): ממזרח, בצל, הכנף הצפונית של דלתות ניקנור
#   כבר בלי סיבי עץ, אבל נחושת מט לגמרי – בלי שום ברק, כמו צבע.
# הסיבה: החספוס 0.45–0.60 אחיד על כל הכנף (נדרש כדי שהבהק השמש ממערב לא יישרף). מתכת מחוספסת כולה בצל מחזירה רק אור מפוזר.
# התיקון: ברק רק במרכזי גומות הריקוע (v93_hammer, Voronoi F1): שם החספוס יורד עד 0.26, ובשאר הכנף נשאר 0.45–0.60.
#   כך נוצרים ניצוצות קטנים של השתקפות השמיים בצל, והבהק השמש ממערב מתפרק לנקודות קטנות במקום כתם שרוף.
#   הנחושת נשארת "נחשתן מצהיב" (מידות ב,ג); "נחושתן מוצהבת היתה" (יומא לח,א); "מצפה נחשת דומה לזהב" (רמב"ם בית הבחירה ה,ה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v210_nikanor_barak_batzel.py work/model.blend [--test] [--glint 0.26] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
GL = float(args[args.index('--glint') + 1]) if '--glint' in args else 0.26
EDGE = float(args[args.index('--edge') + 1]) if '--edge' in args else 0.30
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v210' and not test: print('already v210'); sys.exit(0)
assert sc.get('model_version') == 'v209', sc.get('model_version')
m = bpy.data.materials['corinthian_bronze']
users = sorted(o.name for o in bpy.data.objects if o.type == 'MESH' and m.name in [s.name for s in o.data.materials if s])
assert users == ['nikanor_door_N', 'nikanor_door_S'], users
T = m.node_tree; N = T.nodes; L = T.links
assert 'v210_glint_mask' not in N
ham, rough, mix1 = N['v93_hammer'], N['v93_rough'], N['Mix.001']
assert abs(rough.inputs['To Min'].default_value - 0.45) < 1e-3
# מסכה: 1 במרכז הגומה (מרחק 0), 0 מ-EDGE והלאה
mk = N.new('ShaderNodeMapRange'); mk.name = 'v210_glint_mask'; mk.location = (ham.location.x + 250, ham.location.y - 200)
mk.interpolation_type = 'SMOOTHSTEP'
mk.inputs['From Min'].default_value = 0.0; mk.inputs['From Max'].default_value = EDGE
mk.inputs['To Min'].default_value = 1.0; mk.inputs['To Max'].default_value = 0.0
L.new(ham.outputs['Distance'], mk.inputs['Value'])
mx = N.new('ShaderNodeMix'); mx.name = 'v210_glint_rough'; mx.data_type = 'FLOAT'; mx.location = (rough.location.x + 200, rough.location.y - 150)
L.new(mk.outputs['Result'], mx.inputs[0])
L.new(rough.outputs['Result'], mx.inputs[2])
mx.inputs[3].default_value = GL
for l in list(L):
    if l.from_node == rough and l.to_node == mix1: L.remove(l)
L.new(mx.outputs['Result'], mix1.inputs[2])
m['v210'] = 'ברק בצל: חספוס %.2f במרכזי גומות הריקוע (רדיוס %.2f); מראה בלבד' % (GL, EDGE)
if not test:
    sc['model_version'] = 'v210'
    sc['v210_note'] = 'corinthian_bronze: roughness %.2f at hammer-dimple centres (glints in shade). Look only.' % GL
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v210', outp)
