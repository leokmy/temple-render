# v156 – סבב הענן 20.12.2026 03:35. מראה בלבד: שום מידה, שום קודקוד ושום עצם קיים לא שונו – רק חומר חדש שהוצמד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v156_sdakim_lo_sdirim.py work/model.blend [--test] [--out X.blend]
#
# ממצא 38, המשך (נשאר מ-v155, בדיקה בעין של CK1d ו-TP23h): סדקי הגחלים ברשת סדירה מדי, והגחלים בפנורמה נראים
#   כחלוקי אבן ורודים-סלמון ולא כגחלים לוחשים עם קרום כהה.
# התיקון (חומר בלבד; moked_gechalim_v155 נשאר בקובץ, לא מוחקים):
#   moked_gechalim_v156 (עותק של v155) על fire__moked_medura_gechalim_v154:
#   (א) עיוות הקואורדינטות של ה-Voronoi ברעש (Scale 6, עוצמה 0.035) – התאים לא מסודרים ברשת;
#   (ב) Voronoi שני גס (Scale 17) שנלקח במינימום עם הראשון – סדקים ראשיים רחבים לצד סדקים דקים;
#   (ג) רעש גדול (Scale 2.5) שמכבה חלק מן הסדקים – אזורים כהים ואזורים לוחשים, לא זוהר אחיד;
#   (ד) רמפה אדומה-כתומה רוויה ועמוקה יותר (פחות לבן-ורוד ב-AgX) ופליטה 5.0→4.0; צבע בסיס כהה – קרום פחם.
#   מקור למקום כמו v65/v153/v154/v155: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); מידות א,ו ופירוש המשניות לרמב"ם שם.
#   צורת האש וגוונה – מראה בלבד, בלי מידה.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v156' and not test: print('already v156'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v155', sc.get('model_version')


def mathnode(nt, op, a, b=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]


def node(nt, typ, **kw):
    return [n for n in nt.nodes if n.bl_idname == typ and all(getattr(n, k) == v for k, v in kw.items())]


gc = D.objects['fire__moked_medura_gechalim_v154']
m = D.materials['moked_gechalim_v155'].copy(); m.name = 'moked_gechalim_v156'
nt = m.node_tree; Lk = nt.links
tc = node(nt, 'ShaderNodeTexCoord')[0]
vo = node(nt, 'ShaderNodeTexVoronoi')[0]
bs = node(nt, 'ShaderNodeBsdfPrincipled')[0]
ramp = node(nt, 'ShaderNodeValToRGB')[0]
mul14 = vo.outputs['Distance'].links[0].to_node                       # Distance × 7 (v155)
assert mul14.operation == 'MULTIPLY'

# (א) עיוות הקואורדינטות
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6.0; nz.inputs['Detail'].default_value = 3.0
Lk.new(tc.outputs['Object'], nz.inputs['Vector'])
ctr = nt.nodes.new('ShaderNodeVectorMath'); ctr.operation = 'SUBTRACT'
Lk.new(nz.outputs['Color'], ctr.inputs[0]); ctr.inputs[1].default_value = (0.5, 0.5, 0.5)
sca = nt.nodes.new('ShaderNodeVectorMath'); sca.operation = 'SCALE'
Lk.new(ctr.outputs['Vector'], sca.inputs[0]); sca.inputs['Scale'].default_value = 0.035
add = nt.nodes.new('ShaderNodeVectorMath'); add.operation = 'ADD'
Lk.new(tc.outputs['Object'], add.inputs[0]); Lk.new(sca.outputs['Vector'], add.inputs[1])
Lk.new(add.outputs['Vector'], vo.inputs['Vector'])

# (ב) Voronoi גס, במינימום עם הדק
vo2 = nt.nodes.new('ShaderNodeTexVoronoi'); vo2.feature = 'DISTANCE_TO_EDGE'; vo2.inputs['Scale'].default_value = 17.0
Lk.new(add.outputs['Vector'], vo2.inputs['Vector'])
fine = mathnode(nt, 'MULTIPLY', vo.outputs['Distance'], 1.0)            # דק – רוחב סדק כמו v155 (מוכפל ב-7 בהמשך)
coarse = mathnode(nt, 'MULTIPLY', vo2.outputs["Distance"], 0.8)         # גס – סדקים ראשיים רחבים פי ~3
Lk.new(mathnode(nt, 'MINIMUM', fine, coarse), mul14.inputs[0])

# (ג) רעש גדול שמכבה חלק מן הסדקים
nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 2.5; nz2.inputs['Detail'].default_value = 2.0
Lk.new(tc.outputs['Object'], nz2.inputs['Vector'])
mr = nt.nodes.new('ShaderNodeMapRange')
mr.inputs['From Min'].default_value = 0.35; mr.inputs['From Max'].default_value = 0.62
mr.inputs['To Min'].default_value = 0.35; mr.inputs['To Max'].default_value = 1.0
Lk.new(nz2.outputs['Fac'], mr.inputs['Value'])
fac_in = ramp.inputs['Fac'].links[0].from_socket
Lk.new(mathnode(nt, 'MULTIPLY', fac_in, mr.outputs['Result']), ramp.inputs['Fac'])

# (ד) גוון ופליטה
els = ramp.color_ramp.elements
els[1].color = (0.55, 0.035, 0.0, 1)       # אדום עמוק (היה 0.45,0.04,0)
els[2].color = (1.0, 0.30, 0.03, 1)        # כתום רווי (היה 1.0,0.55,0.12 – נראה ורוד-לבן)
bs.inputs['Emission Strength'].default_value = 4.0
if not bs.inputs['Base Color'].is_linked:
    bs.inputs['Base Color'].default_value = (0.025, 0.020, 0.017, 1)   # קרום פחם

m['v156'] = 'ממצא 38: עיוות Voronoi ברעש, Voronoi גס במינימום, רעש מכבה סדקים, רמפה אדומה-כתומה, פליטה 4.0, בסיס פחם'
gc.data.materials[0] = m
gc['v156'] = 'חומר moked_gechalim_v156 (מראה בלבד)'
print(gc.name, '->', gc.data.materials[0].name)
if not test:
    sc['model_version'] = 'v156'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v156 ok', outp)
