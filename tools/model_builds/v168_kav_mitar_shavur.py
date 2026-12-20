# v168 – סבב הענן 20.12.2026 14:35. מראה בלבד: חומר לשונות האש בלבד (moked_medura_tongue_v153, עדכון במקום – השם נבדק ב-measure_guard).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v168_kav_mitar_shavur.py work/model.blend [--test] [--out X.blend] [--k 0.45]
#
# ממצא בעין (TP23r, v167): הלשונות נראות כקונוסים חלקים בקצה חד.
#   הסיבה: לכל לשון צינור מתחדד אחד, וקו המתאר שלו חלק – גם כשהשוליים שקופים (v167), הצללית נשארת קונוס.
# התיקון: קו מתאר שבור ברעש באלפא. רעש חדש בקואורדינטות העצם, מתוח לאורך הציר האנכי (פסים עולים כמו להבה),
#   ומסכה = smoothstep(noise - (0.15 + K*h + 0.25*Facing)) (K=0.55, קנה רעש 40 – נבחר ב-A/B 640x360/16 מול 9/0.45 ו-70/0.7) – בבסיס ובמרכז הלשון אטומה, ולמעלה ובשוליים נקרעת לפסים ולשונות-משנה.
#   המסכה מוכפלת במקדם השקיפות הקיים (v167_mul). הגאומטריה והמידות לא משתנות.
#   מקור למקום ולקיום המדורה כמו v153–v167: משנה שבת א,יא; תמיד א,א כפירוש המשניות לרמב"ם מידות א,ו ותמיד ג,ג.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
K = float(args[args.index('--k') + 1]) if '--k' in args else 0.55
NS = float(args[args.index('--ns') + 1]) if '--ns' in args else 40.0
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v168' and not test: print('already v168'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v167', sc.get('model_version')

t = D.materials['moked_medura_tongue_v153']; nt = t.node_tree; tn = nt.nodes
assert 'v168' not in t
L = nt.links.new
tc = tn['Texture Coordinate']; att = tn['Attribute']; lw = tn['Layer Weight']; m167 = tn['v167_mul']; mixs = tn['Mix Shader']

mp = tn.new('ShaderNodeMapping'); mp.name = 'v168_map'
mp.inputs['Scale'].default_value = (1.0, 1.0, 0.35)  # פסים מתוחים לאורך Z
L(tc.outputs['Object'], mp.inputs['Vector'])
nz = tn.new('ShaderNodeTexNoise'); nz.name = 'v168_noise'
nz.inputs['Scale'].default_value = NS; nz.inputs['Detail'].default_value = 4.0
nz.inputs['Roughness'].default_value = 0.6; nz.inputs['Distortion'].default_value = 0.6
L(mp.outputs['Vector'], nz.inputs['Vector'])

def math(op, name, a=None, b=None):
    n = tn.new('ShaderNodeMath'); n.operation = op; n.name = name
    for i, v in ((0, a), (1, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L(v, n.inputs[i])
    return n

hk = math('MULTIPLY', 'v168_hk', att.outputs['Fac'], K)
fk = math('MULTIPLY', 'v168_fk', lw.outputs['Facing'], 0.25)
th = math('ADD', 'v168_th', hk.outputs[0], fk.outputs[0])
th2 = math('ADD', 'v168_th2', th.outputs[0], 0.15)
d = math('SUBTRACT', 'v168_d', nz.outputs['Fac'], th2.outputs[0])
mr = tn.new('ShaderNodeMapRange'); mr.name = 'v168_mask'; mr.interpolation_type = 'SMOOTHSTEP'
mr.inputs['From Min'].default_value = -0.06; mr.inputs['From Max'].default_value = 0.06
mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 1.0
L(d.outputs[0], mr.inputs['Value'])
mm = math('MULTIPLY', 'v168_mul', m167.outputs[0], mr.outputs['Result'])
L(mm.outputs[0], mixs.inputs[0])
t['v168'] = 'ממצא TP23r: קו מתאר שבור ברעש באלפא (פסים עולים, נקרע למעלה ובשוליים) – לא קונוסים חלקים – מראה בלבד; K=%.2f NS=%.0f' % (K, NS)
if not test:
    sc['model_version'] = 'v168'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v168 ok', outp)
