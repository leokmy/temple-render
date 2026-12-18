# v142 – סבב הענן, 18.12.2026 04:35. מראה בלבד: שום קודקוד, שום עצם ושום מידה לא שונו; שונה רק עץ הצמתים של החומר
#   v132_chatach_etz (חתך הגזרים), ונוסף לכל גזר מאפיין מותאם r_gezer (רדיוס החתך, לחישוב בלבד).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v142_tabaot_chatach.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 46 (ענן 03:35, TP24f): מקרוב חתכי הגזרים נראים כמצולעים בהירים ושטוחים, בלי טבעות שנתיות ובלי שולי קליפה.
#   התיקון: בחומר החתך – (1) טבעות שנתיות (Wave › Rings סביב ציר הגזר, x המקומי, עם עיוות רעש ומרכז מוסט מעט);
#   (2) עץ צעיר בהיר בשוליים ושפת קליפה כהה (לפי מרחק יחסי d = רדיוס/r_gezer); (3) לב כהה; (4) 3–6 בקיעים רדיאליים
#   מן השפה פנימה (בקיעי ייבוש), במספר ובזווית שונים לכל גזר (Object Info › Random).
# מקור: מידות ב,ה (לשכת דיר העצים, "מתליעין את העצים"); תמיד ב,ג (תאנה ואגוז ועץ שמן). מראה החתך עצמו אינו במקור – מראה בלבד.
import bpy, sys, math
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v142' and not test: print('already v142'); sys.exit(0)
assert sc.get('model_version') == 'v141', sc.get('model_version')

m = bpy.data.materials['v132_chatach_etz']
users = [o for o in bpy.data.objects if o.type == 'MESH' and any(s.material == m for s in o.material_slots)]
for o in users:  # רדיוס החתך במערכת העצם (הציר ב-x); שום קודקוד לא זז
    o['r_gezer'] = max(math.hypot(v.co.y, v.co.z) for v in o.data.vertices)
print('logs', len(users))

nt = m.node_tree; N = nt.nodes; L = nt.links
bsdf = N['Principled BSDF']
old_col = bsdf.inputs['Base Color'].links[0].from_socket  # צבע העץ הקודם (רעש), נשמר כבסיס
X0 = -1400

def node(t, x, y, **kw):
    n = N.new(t); n.location = (X0 + x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math_(op, x, y, a=None, b=None, clamp=False):
    n = node('ShaderNodeMath', x, y, operation=op, use_clamp=clamp)
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]

tc = N['Texture Coordinate']; oi = N['Object Info']
attr = node('ShaderNodeAttribute', 0, -900, attribute_type='OBJECT', attribute_name='r_gezer')
sep = node('ShaderNodeSeparateXYZ', 0, -1000); L.new(tc.outputs['Object'], sep.inputs[0])
# מרכז מוסט מעט לכל גזר (הלב אינו תמיד באמצע)
rnd = oi.outputs['Random']
cy = math_('ADD', 200, -980, sep.outputs['Y'], math_('MULTIPLY', 150, -1100, math_('SUBTRACT', 100, -1100, rnd, 0.5), 0.05))
cz = math_('ADD', 200, -1060, sep.outputs['Z'], math_('MULTIPLY', 150, -1180, math_('SUBTRACT', 100, -1180, math_('FRACT', 50, -1180, math_('MULTIPLY', 0, -1180, rnd, 7.31)), 0.5), 0.04))
rad = math_('SQRT', 400, -1000, math_('ADD', 350, -1000, math_('MULTIPLY', 300, -960, cy, cy), math_('MULTIPLY', 300, -1040, cz, cz)))
d = math_('DIVIDE', 500, -1000, rad, math_('MAXIMUM', 450, -900, attr.outputs['Fac'], 0.05))  # 0 בלב, 1 בשפה

# (1) טבעות: Wave Rings סביב ציר x, מרווח כ-2 ס"מ, עיוות רעש קל; קווים כהים דקים (עץ קיץ)
comb = node('ShaderNodeCombineXYZ', 600, -1250)
L.new(cy, comb.inputs['Y']); L.new(cz, comb.inputs['Z'])
wave = node('ShaderNodeTexWave', 800, -1250, wave_type='RINGS', rings_direction='X', wave_profile='SAW')
L.new(comb.outputs[0], wave.inputs['Vector'])
wave.inputs['Scale'].default_value = 16.0
wave.inputs['Distortion'].default_value = 1.6
wave.inputs['Detail'].default_value = 2.0
wave.inputs['Detail Scale'].default_value = 1.5
ring = node('ShaderNodeMapRange', 1000, -1250)
ring.inputs['From Min'].default_value = 0.72; ring.inputs['From Max'].default_value = 1.0
ring.inputs['To Min'].default_value = 1.0; ring.inputs['To Max'].default_value = 0.55
L.new(wave.outputs['Fac'], ring.inputs['Value'])

# (2)+(3) רמפה רדיאלית: לב כהה, עץ לב, עץ צעיר בהיר, שפת קליפה כהה
ramp = node('ShaderNodeValToRGB', 700, -800)
cr = ramp.color_ramp; cr.interpolation = 'LINEAR'
stops = [(0.0, (0.55, 0.40, 0.26)), (0.07, (0.80, 0.68, 0.52)), (0.62, (1.0, 0.95, 0.88)), (0.80, (1.12, 1.08, 1.02)),
         (0.88, (0.95, 0.85, 0.72)), (0.92, (0.42, 0.30, 0.20)), (1.0, (0.30, 0.21, 0.14))]
cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
for p, c in stops[1:-1]:
    e = cr.elements.new(p); e.color = (*c, 1)
L.new(d, ramp.inputs['Fac'])

# (4) בקיעים רדיאליים: k = 3..6 לפי Random; פס צר בזווית, רוחבו גדל לכיוון השפה, רק ב-d > 0.3
ang = math_('ARCTAN2', 600, -1500, cz, cy)
k = math_('FLOOR', 650, -1600, math_('ADD', 600, -1600, math_('MULTIPLY', 550, -1600, math_('FRACT', 500, -1600, math_('MULTIPLY', 450, -1600, rnd, 13.7)), 3.99), 3.0))
u = math_('ADD', 800, -1500, math_('MULTIPLY', 750, -1500, ang, math_('DIVIDE', 700, -1600, k, 2 * math.pi)), rnd)
# רעש קטן בזווית, כדי שהבקיע לא יהיה קו ישר
nz = node('ShaderNodeTexNoise', 700, -1750); nz.inputs['Scale'].default_value = 30.0
L.new(comb.outputs[0], nz.inputs['Vector'])
u2 = math_('ADD', 900, -1550, u, math_('MULTIPLY', 850, -1750, math_('SUBTRACT', 800, -1750, nz.outputs['Fac'], 0.5), 0.12))
fu = math_('ABSOLUTE', 1050, -1550, math_('SUBTRACT', 1000, -1550, math_('FRACT', 950, -1550, u2), 0.5))  # 0.5 בבקיע
width = math_('MULTIPLY', 1050, -1700, math_('MAXIMUM', 1000, -1700, math_('SUBTRACT', 950, -1700, d, 0.3), 0.0), 0.035)
crack = math_('GREATER_THAN', 1150, -1600, fu, math_('SUBTRACT', 1100, -1700, 0.5, width))
crack_mul = math_('SUBTRACT', 1250, -1600, 1.0, math_('MULTIPLY', 1200, -1600, crack, 0.78))

# הרכבה: צבע ישן × רמפה × טבעות × בקיעים
mix1 = node('ShaderNodeMix', 1200, -700, data_type='RGBA', blend_type='MULTIPLY')
mix1.inputs['Factor'].default_value = 1.0
L.new(old_col, mix1.inputs[6]); L.new(ramp.outputs['Color'], mix1.inputs[7])
tot = math_('MULTIPLY', 1350, -1300, ring.outputs['Result'], crack_mul)
mix2 = node('ShaderNodeMix', 1400, -700, data_type='RGBA', blend_type='MULTIPLY')
mix2.inputs['Factor'].default_value = 1.0
L.new(mix1.outputs[2], mix2.inputs[6])
cval = node('ShaderNodeCombineColor', 1350, -1100)
for i in range(3): L.new(tot, cval.inputs[i])
L.new(cval.outputs[0], mix2.inputs[7])
L.new(mix2.outputs[2], bsdf.inputs['Base Color'])
# בקיעים: גם חספוס גבוה יותר ושקע קטן בבליטה
rough = math_('ADD', 1450, -1500, 0.75, math_('MULTIPLY', 1400, -1500, crack, 0.2))
L.new(rough, bsdf.inputs['Roughness'])

if not test:
    sc['model_version'] = 'v142'
bpy.ops.wm.save_mainfile(filepath=f)
print('v142 ok', sc.get('model_version'))
