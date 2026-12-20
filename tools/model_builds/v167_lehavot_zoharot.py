# v167 – סבב הענן 20.12.2026 13:35. מראה בלבד: חומר לשונות האש בלבד (moked_medura_tongue_v153, עדכון במקום – השם נבדק ב-measure_guard).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v167_lehavot_zoharot.py work/model.blend [--test] [--out X.blend]
#
# ממצא בעין (TP23q, v166, אותו סבב): הלשונות מקובצות ומעטות, אבל נראות כקונוסים אטומים בצבע שמנת – כמו נטיפים, לא כאש.
#   הסיבה: (1) הרמפה צהובה-חיוורת, ופליטה ×0.55 (v165) – הלשון בהירה בערך כמו הכתלים, ו-AgX מחוויר אותה לשמנת;
#   (2) שולי הלשון (קו המתאר) אטומים כמו מרכזה – והקונוס נראה כגוף מוצק עם קצה חד.
# התיקון:
#   (א) רמפה רוויה יותר: ליבה צהובה-כתומה, אמצע כתום, שוליים אדומים-כהים.
#   (ב) פליטה ×0.55 → ×0.9 (v165_em) – האש בהירה מן הכתלים שהיא מאירה.
#   (ג) שוליים שקופים: Mix Factor *= 1 - smoothstep(Facing, 0.25, 0.75) – הלשון נמוגה לעבר קו המתאר, כמו להבה.
#   מקור למקום ולקיום המדורה כמו v153–v166: משנה שבת א,יא; תמיד א,א כפירוש המשניות לרמב"ם מידות א,ו ותמיד ג,ג.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v167' and not test: print('already v167'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v166', sc.get('model_version')

t = D.materials['moked_medura_tongue_v153']; nt = t.node_tree; tn = nt.nodes
assert 'v167' not in t
tr = tn['Color Ramp'].color_ramp
cols = [(0.0, (1.0, 0.62, 0.14, 1)), (0.12, (1.0, 0.46, 0.05, 1)), (0.35, (1.0, 0.28, 0.02, 1)),
        (0.7, (0.75, 0.10, 0.0, 1)), (1.0, (0.35, 0.03, 0.0, 1))]
for e, (p, c) in zip(tr.elements, cols): e.position = p; e.color = c
tn['v165_em'].inputs[1].default_value = 0.9
lw = tn['Layer Weight']; mm = tn['v165_mul']; mixs = tn['Mix Shader']
ed = tn.new('ShaderNodeMapRange'); ed.name = 'v167_edge'; ed.interpolation_type = 'SMOOTHSTEP'
ed.inputs['From Min'].default_value = 0.25; ed.inputs['From Max'].default_value = 0.75
ed.inputs['To Min'].default_value = 1.0; ed.inputs['To Max'].default_value = 0.0
nt.links.new(lw.outputs['Facing'], ed.inputs['Value'])
m2 = tn.new('ShaderNodeMath'); m2.name = 'v167_mul'; m2.operation = 'MULTIPLY'
nt.links.new(mm.outputs[0], m2.inputs[0]); nt.links.new(ed.outputs['Result'], m2.inputs[1])
nt.links.new(m2.outputs[0], mixs.inputs[0])
t['v167'] = 'ממצא TP23q: רמפה רוויה, פליטה ×0.9, שוליים שקופים לפי Facing – הלשונות זוהרות ולא קונוסים אטומים – מראה בלבד'
if not test:
    sc['model_version'] = 'v167'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v167 ok', outp)
