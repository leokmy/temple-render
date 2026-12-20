# v165 – סבב הענן 20.12.2026 12:35. מראה בלבד: שום מידה לא שונתה. רק חומרים ומיקום הגחלים בתוך המשכב.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v165_gechalim_shkuim.py work/model.blend [--test] [--out X.blend]
#
# ממצא בעין (TP23o, סבב 11:35):
#   (1) הגחלים נראים כחלוקי אבן אפורים-חומים ש"צפים" על המשכב, ובין הגחלים נראה משטח בהיר.
#       הסיבה: 220 הגחלים (fire__moked_medura_gechalim_v154) יושבים מעל פני המשכב (תחתיתם 16.66, פני המשכב 16.68),
#       ופניהם העליונים מוארים ישירות מן האור הנקודתי שמעליהם (L_moked_medura, z 18.2) – צבע הבסיס 0.025 עם חספוס 0.9
#       נראה תחת אור כזה כאפור. הזוהר (רמפה מ-0.4) מופיע רק בסדקים הדקים.
#   (2) לשונות האש נראות מלמעלה כעלים ורדרדים-סלמון ולא כאש. הסיבה: הרמפה כתומה-אדומה כבר בבסיס, ובחשיפה 1.4 על רקע
#       הכתלים החמים הכתום הזה נקרא כוורוד; והבסיס האטום של הלשון נראה כעלה.
# התיקון:
#   (א) הגחלים שוקעים 1.5 ס"מ בתוך המשכב (תזוזה אנכית של כל הקודקודים; אין שינוי בצורה או במספר).
#   (ב) חומר גחלים חדש moked_gechalim_v165 (העתק של v157, שנשאר כמות שהוא): בסיס פחם שחור יותר (0.012),
#       ספקולר נמוך, פני גחל שפונים כלפי מעלה כהים יותר (Layer Weight › Facing לא משנה; משתמשים בנורמל Z),
#       ורמפת זוהר כתומה יותר באותם מקומות (0.4; ב-0.3 הסדקים התרחבו לרשת קלועה); הפנים העליונים שחורים כפחם.
#   (ג) משכב המדורה (moked_medura_bed_v161): צבע בסיס כהה יותר (0.02), זוהר רק בכתמים עמוקים (רמפה מ-0.78) ופליטה 1.0→0.35 –
#       ב-A/B (הסתרת עצמים) נמצא שכמעט כל שטח המשכב פלט כתום ונראה כמשטח ורדרד בהיר מתחת לגחלים.
#   (ד) לשונות (moked_medura_tongue_v153, עדכון במקום – השם נבדק ב-measure_guard): רמפה צהובה-זהובה בליבה ובבסיס,
#       כתומה באמצע ואדומה רק בשוליים ובקצה; והבסיס (h<0.12) נמוג לשקיפות, כדי שהלשון תצא מן הגחלים ולא תשב עליהם כעלה; ועוצמת הפליטה ×0.55, כי בחשיפה 1.4 הכתום נשרף ב-AgX לוורוד-לבן.
#   מקור למקום ולקיום המדורה כמו v153–v164: משנה שבת א,יא; תמיד א,א כפירוש המשניות לרמב"ם מידות א,ו ותמיד ג,ג.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v165' and not test: print('already v165'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v164', sc.get('model_version')

# (א) גחלים שוקעים
g = D.objects['fire__moked_medura_gechalim_v154']
assert 'v165' not in g
for v in g.data.vertices: v.co.z -= 0.015 / g.matrix_world.to_scale().z
g.data.update()

# (ב) חומר גחלים חדש
m0 = D.materials['moked_gechalim_v157']
m = m0.copy(); m.name = 'moked_gechalim_v165'
nt = m.node_tree; N = nt.nodes; L = nt.links
P = N['Principled BSDF']
P.inputs['Base Color'].default_value = (0.012, 0.010, 0.009, 1)
P.inputs['Roughness'].default_value = 0.95
if 'Specular IOR Level' in P.inputs: P.inputs['Specular IOR Level'].default_value = 0.15
P.inputs['Emission Strength'].default_value = 1.2
cr = N['Color Ramp'].color_ramp
cr.elements[0].position = 0.40   # (0.30 ב-A/B: הסדקים התרחבו לרשת קלועה)
cr.elements[1].position = 0.62; cr.elements[1].color = (0.75, 0.16, 0.01, 1)
cr.elements[2].color = (1.0, 0.50, 0.12, 1)
# פני גחל עליונים: הבסיס מתכהה עוד יותר (אפר-פחם), הצדדים נשארים
geo = N.new('ShaderNodeNewGeometry')
sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
mix.inputs['A'].default_value = (0.012, 0.010, 0.009, 1)
mix.inputs['B'].default_value = (0.006, 0.005, 0.005, 1)
mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.4; mr.inputs['From Max'].default_value = 0.95
L.new(sep.outputs['Z'], mr.inputs['Value']); L.new(mr.outputs['Result'], mix.inputs['Factor'])
L.new(mix.outputs['Result'], P.inputs['Base Color'])
g.data.materials[0] = m
g['v165'] = 'ממצא TP23o: גחלים שוקעים 1.5 ס"מ במשכב, חומר moked_gechalim_v165 (פחם שחור, זוהר רחב בשוליים) – מראה בלבד'

# (ג) משכב
b = D.materials['moked_medura_bed_v161']
b.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.02, 0.018, 0.016, 1)
br = b.node_tree.nodes['Color Ramp'].color_ramp
# מרחק Voronoi F1 גדול מ-0.62 ברוב השטח – לכן כמעט כל המשכב פלט כתום ונראה כמשטח ורדרד בהיר. עכשיו רק כתמים עמוקים זוהרים.
for e, (pp, c) in zip(br.elements, [(0.0, (0, 0, 0, 1)), (0.78, (0, 0, 0, 1)), (0.92, (0.55, 0.09, 0.0, 1)), (1.0, (0.9, 0.32, 0.05, 1))]):
    e.position = pp; e.color = c
b.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.35
b['v165'] = 'משכב כהה יותר, זוהר צר ועמום יותר (רשת הזוהר נראתה כקליעה בהירה)'

# (ד) לשונות
t = D.materials['moked_medura_tongue_v153']; tn = t.node_tree.nodes
tr = tn['Color Ramp'].color_ramp
cols = [(0.0, (1.0, 0.78, 0.30, 1)), (0.12, (1.0, 0.62, 0.16, 1)), (0.35, (1.0, 0.40, 0.05, 1)),
        (0.7, (0.85, 0.16, 0.01, 1)), (1.0, (0.50, 0.05, 0.0, 1))]
for e, (p, c) in zip(tr.elements, cols): e.position = p; e.color = c
# בסיס נמוג: Mix Factor *= smoothstep(h, 0.0, 0.12)
att = tn['Attribute']; mulnode = tn['v159_mul']; mixs = tn['Mix Shader']
bm = tn.new('ShaderNodeMapRange'); bm.name = 'v165_base'; bm.interpolation_type = 'SMOOTHSTEP'
bm.inputs['From Min'].default_value = 0.0; bm.inputs['From Max'].default_value = 0.12
t.node_tree.links.new([s for s in att.outputs if s.name in ('Fac','Factor')][0], bm.inputs['Value'])
mm = tn.new('ShaderNodeMath'); mm.name = 'v165_mul'; mm.operation = 'MULTIPLY'
t.node_tree.links.new(mulnode.outputs[0], mm.inputs[0]); t.node_tree.links.new(bm.outputs['Result'], mm.inputs[1])
t.node_tree.links.new(mm.outputs[0], mixs.inputs[0])
# עוצמת הפליטה ×0.55: בחשיפה 1.4 הגוון נשרף ב-AgX לוורוד-לבן
em = tn['Emission']; src = em.inputs['Strength'].links[0].from_socket
ms = tn.new('ShaderNodeMath'); ms.name = 'v165_em'; ms.operation = 'MULTIPLY'; ms.inputs[1].default_value = 0.55
t.node_tree.links.new(src, ms.inputs[0]); t.node_tree.links.new(ms.outputs[0], em.inputs['Strength'])
t['v165'] = 'רמפה צהובה-זהובה בבסיס ובליבה, בסיס נמוג (h<0.12) – ממצא TP23o'

if not test:
    sc['model_version'] = 'v165'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v165 ok', outp)
