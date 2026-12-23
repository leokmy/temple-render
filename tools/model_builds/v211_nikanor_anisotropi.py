# v211 – סבב הענן 23.12.2026 22:35. מראה (חומר) בלבד: שום קודקוד, מידה או מקום לא השתנו.
# הממצא (בעין, V209n_nikanor_N_mimizrach, 1280x720/64, ריצה 51410311989): ממזרח, בצל, הכנף הצפונית של דלתות ניקנור
#   נחושת מט לגמרי – לוח כתום אחיד בלי ברק, כמו צבע.
# הסיבה: החספוס 0.45–0.60 אחיד ואיזוטרופי (נדרש כדי שהבהק השמש ממערב לא יישרף); v210 (ברק בגומות) נדחה.
# התיקון: הברקה אנאיזוטרופית (Anisotropic) – כמו מתכת שלוטשה בתנועה אופקית. ההחזר נמתח לפס ארוך:
#   בצל נראה מעבר בהירות לאורך הכנף (ברק מתכת), והבהק השמש ממערב מתפזר על פס במקום כתם מרוכז.
#   אופציה: --rmin/--rmax לחספוס (ברירת מחדל: בלי שינוי 0.45–0.60).
#   הנחושת נשארת "נחשתן מצהיב" (מידות ב,ג); "נחושתן מוצהבת היתה" (יומא לח,א); "מצפה נחשת דומה לזהב" (רמב"ם בית הבחירה ה,ה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v211_nikanor_anisotropi.py work/model.blend [--test] [--aniso 0.7] [--rot 0.0] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
AN, ROT = opt('--aniso', 0.7), opt('--rot', 0.0)
RMIN, RMAX = opt('--rmin', 0.45), opt('--rmax', 0.60)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v211' and not test: print('already v211'); sys.exit(0)
assert sc.get('model_version') == 'v209', sc.get('model_version')
m = bpy.data.materials['corinthian_bronze']
users = sorted(o.name for o in bpy.data.objects if o.type == 'MESH' and m.name in [s.name for s in o.data.materials if s])
assert users == ['nikanor_door_N', 'nikanor_door_S'], users
N = m.node_tree.nodes
p = N['Principled BSDF']; rough = N['v93_rough']
assert p.inputs['Anisotropic'].default_value == 0.0
p.inputs['Anisotropic'].default_value = AN
p.inputs['Anisotropic Rotation'].default_value = ROT
rough.inputs['To Min'].default_value = RMIN; rough.inputs['To Max'].default_value = RMAX
m['v211'] = 'הברקה אנאיזוטרופית %.2f (סיבוב %.2f), חספוס %.2f–%.2f; מראה בלבד' % (AN, ROT, RMIN, RMAX)
if not test:
    sc['model_version'] = 'v211'
    sc['v211_note'] = 'corinthian_bronze: anisotropic %.2f rot %.2f, roughness %.2f-%.2f (metal sheen in shade). Look only.' % (AN, ROT, RMIN, RMAX)
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v211', outp)
