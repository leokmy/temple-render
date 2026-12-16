# v124 – סבב הענן, 17.12.2026 00:35. מראה בלבד; שום מידה ושום גאומטריה לא שונו.
# שימוש: python3 -I tools/model_builds/v124_ritzpa_mishkim.py work/model.blend [--test LO HI]  (שומר במקומו)
#
# ממצא 33 (TP01h על v123, ריצה 49923002088): גבולות הגוון בין לוחות רחבת הר הבית לא נופלים על המישקים –
#   כתמי גוון במדרגות חוצים לוחות; ויש לוחות ירקרקים-ורדרדים (פסטל).
#   הסיבה: v122 חישב את מזהה הלוח לפי (x,y), אבל המרקם T-056 (herod_tex) מוטל בהטלת BOX, ובפאה שפונה למעלה
#   Cycles משתמש ב-u = 1 - y, v = x (אחרי herod_map). השורות לאורך x, לא לאורך y. הגוון הירקרק – צבע
#   הרעש הלבן (RGB אקראי) ב-v122_tint.
#   התיקון: שורה = floor(2·x·S), עמודה = floor(-2·y·S + חצי בשורות הזוגיות); הגוון – רמפה אחת בין אפור-קריר
#   לחם-צהבהב (בלי ירוק וורוד), לפי אותו ערך רעש לכל לוח. הטווח 0.85–1.08 (v123) נשאר. הכתלים לא נגעו.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
test = '--test' in args
if sc.get('model_version') == 'v124' and not test: print('already v124'); sys.exit(0)
assert sc.get('model_version') == 'v123', sc.get('model_version')
T = bpy.data.materials['har_ritzpa_v122'].node_tree; N = T.nodes; L = T.links
S = 0.2222222
sep = N['v122_sep']; ry = N['v122_ry']; cx = N['v122_cx']
for l in list(L):
    if l.to_node in (ry, cx) and l.from_node == sep: L.remove(l)
L.new(sep.outputs['X'], ry.inputs[0])            # row along x
L.new(sep.outputs['Y'], cx.inputs[0])            # column along -y
cx.inputs[1].default_value = -2 * S
# tint: warm/cool ramp instead of random RGB
tint = N['v122_tint']; tint2 = N['v122_tint2']; wn = N['v122_white']
ramp = N.new('ShaderNodeValToRGB'); ramp.name = ramp.label = 'v124_tint_ramp'; ramp.location = (60, -1100)
e = ramp.color_ramp.elements
e[0].position = 0.0; e[0].color = (0.485, 0.50, 0.515, 1)
e[1].position = 1.0; e[1].color = (0.525, 0.50, 0.465, 1)
for l in list(L):
    if l.to_node == tint2: L.remove(l)
# decorrelate tint from brightness a little: use the white-noise colour's R channel via separate
sepc = N.new('ShaderNodeSeparateColor'); sepc.name = sepc.label = 'v124_sepc'; sepc.location = (-120, -1100)
L.new(wn.outputs['Color'], sepc.inputs[0]); L.new(sepc.outputs[0], ramp.inputs['Fac'])
L.new(ramp.outputs['Color'], tint2.inputs[0])
if test:
    b = N['v122_bri']; b.inputs['To Min'].default_value = float(args[args.index('--test') + 1]); b.inputs['To Max'].default_value = float(args[args.index('--test') + 2])
    for x in [n for n in N if n.name.startswith('v122_dust')]: pass
    bpy.ops.wm.save_mainfile(filepath=f.replace('.blend', '_test.blend')); print('test saved'); sys.exit(0)
sc['model_version'] = 'v124'
bpy.ops.wm.save_mainfile(filepath=f)
print('v124 ok')
