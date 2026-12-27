# v252 – סבב הענן 27.12.2026 04:34. מראה בלבד: שום קודקוד, שום עצם ושום מידה לא שונו. רק צומת בחומר v145_gazit_ezrot.
# ממצא 91 (TP35o, ריצה 52040146987): בתחתית קורת כותל העזרה שעוברת בתוך בית המוקד (פאה פונה מטה, z 33.5) נראים
#   כתמים מרובעים גדולים בגוונים שונים, בלי מישקים – נקרא כמרקם מפוקסל.
#   הסיבה (לא UV – החומר ממופה לפי מיקום העולם, v126): ב-v145/v146 השוליים המסותתים והמישקים מוכפלים ב-v145_nottop = 1 - top,
#   ו-top דולק בכל פאה אופקית – גם בפונה מעלה (ראש הכותל, שם בכוונה אין מסגרת) וגם בפונה מטה (תחתית קורה, משקוף, תקרת שער).
#   בפאה הפונה מטה נשאר רק הגיוון לכל אבן (0.82–1.07) בלי קו מישק, ולכן הוא נראה כמשבצות.
#   התיקון: top נחשב רק לפאה הפונה מעלה (top * [nz > 0]); בפאה הפונה מטה יש שוליים מסותתים ומישקים כבקירות.
#   ראשי הכתלים לא השתנו.
# מקור: רמב"ם בית הבחירה א,ח ("ומסתתין אותן מבחוץ"); צורת הסיתות – מראה בלבד, כמו ב-v145.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v252_gazit_soffit_joints.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v252' and not test: print('already v252'); sys.exit(0)
assert sc.get('model_version') == 'v251', sc.get('model_version')

m = bpy.data.materials['v145_gazit_ezrot']
T = m.node_tree; N = T.nodes; L = T.links
nt = N['v145_nottop']
src = [l for l in T.links if l.to_node == nt]
assert len(src) == 1 and src[0].from_node.name == 'v126_top' and src[0].to_socket == nt.inputs[1], [(l.from_node.name, l.to_socket.identifier) for l in src]
up = N.new('ShaderNodeMath'); up.name = up.label = 'v252_up'; up.operation = 'GREATER_THAN'; up.inputs[1].default_value = 0.0
up.location = (nt.location.x - 200, nt.location.y - 120)
L.new(N['v126_n'].outputs['Z'], up.inputs[0])
tu = N.new('ShaderNodeMath'); tu.name = tu.label = 'v252_top_up'; tu.operation = 'MULTIPLY'
tu.location = (nt.location.x - 100, nt.location.y - 60)
L.new(N['v126_top'].outputs[0], tu.inputs[0]); L.new(up.outputs[0], tu.inputs[1])
L.remove(src[0]); L.new(tu.outputs[0], nt.inputs[1])
# בדיקה: הקלט של nottop הוא top_up, ו-top עצמו עדיין מזין את שאר הצמתים כבעבר (v126_v, v126_hh)
assert [l.from_node.name for l in T.links if l.to_node == nt] == ['v252_top_up']
assert {l.to_node.name for l in T.links if l.from_node.name == 'v126_top'} == {'v126_v', 'v126_hh', 'v252_top_up'}, {l.to_node.name for l in T.links if l.from_node.name == 'v126_top'}
m['v252'] = 'ממצא 91: שוליים מסותתים ומישקים גם בפאה הפונה מטה (תחתית קורה/משקוף); ראשי הכתלים בלי שינוי. מראה בלבד.'

if not test:
    sc['model_version'] = 'v252'
    sc['v252_note'] = 'appearance only: material v145_gazit_ezrot now draws drafted margins and joints on downward-facing faces (beam soffits, lintels); upward wall tops unchanged (finding 91). No geometry, no measure changed.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v252' if not test else 'test', outp)
