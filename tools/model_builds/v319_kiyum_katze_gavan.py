# v319 – סבב הענן 30.12.2026 03:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v319_kiyum_katze_gavan.py work/model.blend [--test] [--out X.blend]
#        [--val 0.14] [--hue 0.012] [--sat 0.10] [--ash 0.30]
#
# הערת בודק v317,2: פני הקצה של עצי מערכת הקיום (fire__logs_T089_kiyum, log_cap) כמעט אחידים בגוון ובבהירות –
#   כל קצות העצים נראים כחתוכים מאותו בול. התיקון: צומת Hue/Saturation/Value אחרי v314_chk_mix (הצבע הסופי)
#   ולפני Base Color, בעוצמה log_cap (כלומר בפני הקצה בלבד; צדי העץ לא משתנים). לכל עץ ערך אקראי אחד
#   (White Noise על log_c – מרכז העץ, קבוע לכל עץ), ועליו רעש רך בתוך הקצה (Noise בקואורדינטות האובייקט,
#   ±25% מן הטווח): בהירות 1±val, גוון 0.5±hue, רוויה 1±sat. אין פליטה, אין שינוי בבליטה ובקודקודים.
#   A/B מקומי 640x360/16: בקצה הכמעט שחור צומת ה-HSV לבדו כמעט לא נראה (הפרש ממוצע 0.2 רמות), ולכן נוסף ערבוב
#   לאפר אפור (0.30/0.28/0.26) בעוצמה 0..ash לפי אותו ערך (מעל 0.45) – בחלק מן העצים הקצה מאובק יותר, בחלק שחור.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד; ב,ה; ב,ט; משנה יומא ד,ו; בבלי יומא מה,א. עצי המערכה – משנה תמיד ב,ג.
#   גוון קצה העץ (שונה בין עץ לעץ) – הנחת מודל חזותית.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
assert not (test and '--out' not in args), '--test דורש --out (כדי לא לדרוס את הקלט)'
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
VAL = arg('--val', 0.14); HUE = arg('--hue', 0.012); SAT = arg('--sat', 0.10); ASH = arg('--ash', 0.30)
assert 0.0 < VAL <= 0.25 and 0.0 <= HUE <= 0.03 and 0.0 <= SAT <= 0.2 and 0.0 <= ASH <= 0.5
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v319' and not test: print('already v319'); sys.exit(0)
assert sc.get('model_version') == 'v318', sc.get('model_version')
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
mt = D.materials['maarachah_wood_embers_v301_kiyum']; nt = mt.node_tree; N = nt.nodes; L = nt.links
bsdf = N['Principled BSDF']; src = N['v314_chk_mix']
bc = bsdf.inputs['Base Color']
assert bc.is_linked and bc.links[0].from_node == src, bc.links[0].from_node.name
assert 'v319_hsv' not in N
out_sock = bc.links[0].from_socket
def node(t, name, x, y):
    n = N.new(t); n.name = n.label = name; n.location = (src.location.x + x, src.location.y + y); return n
def math(op, name, x, y, a=None, b=None):
    n = node('ShaderNodeMath', name, x, y); n.operation = op
    if a is not None: n.inputs[0].default_value = a
    if b is not None: n.inputs[1].default_value = b
    return n
cattr = node('ShaderNodeAttribute', 'v319_log_c', 0, -400); cattr.attribute_name = 'log_c'
capat = node('ShaderNodeAttribute', 'v319_cap', 0, -700); capat.attribute_name = 'log_cap'
wn = node('ShaderNodeTexWhiteNoise', 'v319_wn', 200, -400); wn.noise_dimensions = '3D'
L.new(cattr.outputs['Vector'], wn.inputs['Vector'])
tc = node('ShaderNodeTexCoord', 'v319_tc', 0, -550)
nz = node('ShaderNodeTexNoise', 'v319_noise', 200, -550)
nz.inputs['Scale'].default_value = 9.0; nz.inputs['Detail'].default_value = 2.0
L.new(tc.outputs['Object'], nz.inputs['Vector'])
# r = 0.75*wn + 0.25*noise  (0..1), c = r - 0.5
m1 = math('MULTIPLY', 'v319_m1', 400, -400, b=0.75); L.new(wn.outputs['Value'], m1.inputs[0])
m2 = math('MULTIPLY_ADD', 'v319_m2', 550, -450); L.new(nz.outputs['Fac'], m2.inputs[0]); m2.inputs[1].default_value = 0.25
L.new(m1.outputs[0], m2.inputs[2])
c = math('SUBTRACT', 'v319_c', 700, -450, b=0.5); L.new(m2.outputs[0], c.inputs[0])
def scaled(name, k, base, y):
    n = math('MULTIPLY_ADD', name, 850, y); L.new(c.outputs[0], n.inputs[0]); n.inputs[1].default_value = 2 * k; n.inputs[2].default_value = base; return n
hv = scaled('v319_val', VAL, 1.0, -350); hh = scaled('v319_hue', HUE, 0.5, -450); hs = scaled('v319_sat', SAT, 1.0, -550)
hsv = node('ShaderNodeHueSaturation', 'v319_hsv', 1050, 0)
L.new(hh.outputs[0], hsv.inputs['Hue']); L.new(hs.outputs[0], hsv.inputs['Saturation']); L.new(hv.outputs[0], hsv.inputs['Value'])
L.new(capat.outputs['Fac'], hsv.inputs['Fac'])
L.new(out_sock, hsv.inputs['Color'])
mr = node('ShaderNodeMapRange', 'v319_ash_mr', 850, -700); mr.clamp = True
mr.inputs['From Min'].default_value = 0.45; mr.inputs['From Max'].default_value = 1.0
mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = ASH
L.new(m2.outputs[0], mr.inputs['Value'])
af = math('MULTIPLY', 'v319_ash_f', 1000, -700); L.new(mr.outputs['Result'], af.inputs[0]); L.new(capat.outputs['Fac'], af.inputs[1])
mx = node('ShaderNodeMix', 'v319_ash_mix', 1250, 0); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
L.new(af.outputs[0], mx.inputs['Factor']); L.new(hsv.outputs['Color'], mx.inputs[6])
mx.inputs[7].default_value = (0.30, 0.28, 0.26, 1.0)
L.new(mx.outputs[2], bc)
assert bc.links[0].from_node == mx
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v319'] = f'עצי הקיום: גוון ובהירות שונים לכל קצה עץ (val ±{VAL}, hue ±{HUE}, sat ±{SAT}, אפר עד {ASH}; פני הקצה בלבד) – הערת בודק v317,2; מראה בלבד'
if not test:
    sc['model_version'] = 'v319'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v319 OK')
