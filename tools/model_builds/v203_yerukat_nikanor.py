# v203 – סבב הענן 23.12.2026 14:35. מראה (חומר) בלבד: שום קודקוד, מידה, מקום, שם עצם או שם חומר לא השתנו.
# הממצא (בעין, TP14 על v149; סבב הענן 23.12 13:34): הירוקת בתחתית דלתות ניקנור בולטת – כתמים ירוקים כהים רחבים בתחתית הכנפות.
#   זה סותר את עיקר התיאור: "נחשתן מצהיב" (מידות ב,ג), "מאירה כשל זהב" (יומא לח,א), "מצפה נחשת דומה לזהב" (רמב"ם בית הבחירה ה,ה).
#   הירוקת עצמה נוספה ב-v93 כפרט ריאליזם בלי מקור (רפרנס Gemini T08) – ולכן מחלישים אותה ולא מוסיפים.
# התיקון בחומר corinthian_bronze (הצמתים של v93):
#   1. רצועת התחתית צרה: v93_low From Min 0.16 → 0.07 (רק בשולי הכנף, שם מים ולכלוך נוגעים).
#   2. משקל הירוקת: כופל חדש v203_patina_gain (0.35) אחרי v93_patina_mask – אל הגוון, החספוס והמתכתיות יחד.
#   3. גוון הירוקת: (0.17,0.27,0.20) → (0.30,0.30,0.19) – כהות זיתית של נחושת מחומצנת, לא ירוק-טורקיז.
#   bronze_tex נשאר צומת התמונה הראשון (measure_guard: גוון 28–48°); שם החומר נשאר (M012).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v203_yerukat_nikanor.py work/model.blend [--test] [--out X.blend] [--gain 0.35]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
G = float(args[args.index('--gain') + 1]) if '--gain' in args else 0.35
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v203' and not test: print('already v203'); sys.exit(0)
assert sc.get('model_version') == 'v202', sc.get('model_version')
m = bpy.data.materials['corinthian_bronze']; nt = m.node_tree; N = nt.nodes; L = nt.links
assert 'v203_patina_gain' not in N
N['v93_low'].inputs['From Min'].default_value = 0.07
pm = N['v93_patina_mask']
outs = [(l.to_socket) for l in list(pm.outputs[0].links)]
assert len(outs) == 3, len(outs)          # גוון, חספוס, מתכתיות
for l in list(pm.outputs[0].links): L.remove(l)
g = N.new('ShaderNodeMath'); g.operation = 'MULTIPLY'; g.name = g.label = 'v203_patina_gain'
g.location = (pm.location.x + 160, pm.location.y - 120); g.inputs[1].default_value = G
L.new(pm.outputs[0], g.inputs[0])
for s in outs: L.new(g.outputs[0], s)
N['v93_patina_col'].inputs[7].default_value = (0.30, 0.30, 0.19, 1)
m['v203'] = ('ירוקת מוחלשת בדלתות ניקנור: רצועת תחתית 0.07 (היה 0.16), משקל %.2f, גוון זיתי (0.30,0.30,0.19); '
             'כדי שיישאר "נחשתן מצהיב" (מידות ב,ג; יומא לח,א; רמב"ם בית הבחירה ה,ה); מראה בלבד' % G)
if not test:
    sc['model_version'] = 'v203'
    sc['v203_note'] = 'corinthian_bronze patina weakened (low band 0.07, gain %.2f, olive tint). Look only.' % G
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v203', outp, G)
