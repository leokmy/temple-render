# v159 – סבב הענן 20.12.2026 06:34. מראה בלבד: שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v159_lehavot_kztzot_rakot.py work/model.blend [--test] [--out X.blend]
#
# ממצא 38, המשך (הבא בתור מ-v158; TP23j עבר בעין): 41 הלשונות של v153 עדיין נגמרות בחוד חד, ונראות כלהבים
#   או קוצים אטומים מעל הגחלים ולא כלשונות אש.
# התיקון (חומר וצללה בלבד):
#   (א) בחומר moked_medura_tongue_v153 (השם נבדק ב-measure_guard – לכן עודכן במקומו; המקור כבר שמור כ-moked_medura_tongue_v153_makor):
#       האטימות מוכפלת ב-(1 - smoothstep(h, 0.05, 0.85)) – הלשון דועכת בהדרגה מן הבסיס, ונעלמת לגמרי ב-85% מגובהה, כך שהקצה נמוג ולא חד.
#   (ב) הצללה רכה (shade smooth) על fire__moked_medura_lehavot_v153 – בלי קפלים חדים בין הפאות. הקודקודים לא זזו.
#   מקור למקום כמו v153–v158: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); מידות א,ו ופירוש המשניות לרמב"ם שם.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v159' and not test: print('already v159'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v158', sc.get('model_version')
assert 'moked_medura_tongue_v153_makor' in D.materials

m = D.materials['moked_medura_tongue_v153']; nt = m.node_tree; Lk = nt.links
assert 'v159_top' not in nt.nodes
mx = [n for n in nt.nodes if n.type == 'MIX_SHADER'][0]
h = [n for n in nt.nodes if n.type == 'ATTRIBUTE'][0].outputs['Fac']
old = mx.inputs['Fac'].links[0].from_socket
top = nt.nodes.new('ShaderNodeMapRange'); top.name = 'v159_top'; top.interpolation_type = 'SMOOTHSTEP'
top.inputs['From Min'].default_value = 0.05; top.inputs['From Max'].default_value = 0.85
top.inputs['To Min'].default_value = 1.0; top.inputs['To Max'].default_value = 0.0
Lk.new(h, top.inputs['Value'])
mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.name = 'v159_mul'
Lk.new(old, mul.inputs[0]); Lk.new(top.outputs['Result'], mul.inputs[1])
Lk.new(mul.outputs['Value'], mx.inputs['Fac'])
m['v159'] = 'ממצא 38: האטימות דועכת מן הבסיס ונעלמת ב-85% מן הגובה (smoothstep 0.05–0.85) – קצה הלשון נמוג ולא חד'

tg = D.objects['fire__moked_medura_lehavot_v153']
for p in tg.data.polygons: p.use_smooth = True
tg['v159'] = 'הצללה רכה; החומר עודכן במקומו – מראה בלבד, הקודקודים לא זזו'
if not test:
    sc['model_version'] = 'v159'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v159 ok', outp)
