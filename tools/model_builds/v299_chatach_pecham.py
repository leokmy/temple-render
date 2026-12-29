# v299 – סבב הענן 29.12.2026 02:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v299_chatach_pecham.py work/model.blend [--test] [--out X.blend]
#        [--base 0.72] [--var 0.2] [--near 0.25] [--avak 0.35] [--spec_cut 0.42] [--bump_cut 0.75]
#
# ממצא 132 (ענן 29.12 01:35, V298a): בשמש נמוכה חתכי הקצה של הגזרים שבמערכה בהירים ונקיים כעץ שנחתך עכשיו,
#   עם טבעות שנה ברורות, גם בגזרים שבתוך האש.
#   הסיבה: ב-maarachah_wood_embers_v237 ההשחרה בחתך (cap_char_v237) היא log_cap × (0.4 + 0.35 × רעש) – כלומר
#   25%–60% מצבע העץ הטרי והטבעות נשארים.
#   התיקון: חומר חדש maarachah_wood_embers_v299 (עותק; הקודם נשאר בקובץ):
#   (1) השחרת החתך: log_cap × min(1, --base + --var × רעש + --near × קרבה לגחלים) – קרבה = 1 בגובה המשכב (z 24.9)
#       ו-0 בגובה 25.4 ומעלה (גובה עולמי, Geometry › Position). הטבעות נבלעות כמעט לגמרי בפחם.
#   (2) פיח ואבק אפר אפור דק על החתך: כתמים ברעש (קנה 9) עד --avak, בצבע אבק האפר של v298 (0.112) – פחם מאובק ולא שחור שטוח.
#   מקורות: עצי המערכה והגחלים – תמיד ב,ג–ה; ב,ב; רמב"ם תמידין ומוספין ב,ד–ה, יב–יג. הגוון – הנחת מודל חזותית.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
BASE = arg('--base', 0.72); VAR = arg('--var', 0.2); NEAR = arg('--near', 0.25); AVK = arg('--avak', 0.35)
assert 0.4 <= BASE <= 0.95 and 0 <= VAR <= 0.4 and 0 <= NEAR <= 0.5 and 0 <= AVK <= 0.6
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v299' and not test: print('already v299'); sys.exit(0)
assert sc.get('model_version') == 'v298', sc.get('model_version')
ob = D.objects['fire__logs_T084']; me = ob.data
assert [s.material.name for s in ob.material_slots] == ['maarachah_wood_embers_v237']
co0 = [tuple(round(c, 5) for c in v.co) for v in list(me.vertices)[::7]]
m = D.materials.get('maarachah_wood_embers_v299') or D.materials['maarachah_wood_embers_v237'].copy()
m.name = 'maarachah_wood_embers_v299'
nt = m.node_tree; N = nt.nodes; L = nt.links
cap = N['cap_char_v237']            # MULTIPLY: log_cap × (0.4 + 0.35 רעש)
mix = N['cap_char_mix_v237']        # MIX: A = הצבע שלפני, B = פחם כמעט שחור
noise_add = N['Math.104']           # 0.4 + (0.35 × רעש)
noise_mul = N['Math.103']
assert mix.inputs[0].links and mix.inputs[0].links[0].from_node == cap
# (1) מקדם ההשחרה החדש
noise_mul.inputs[1].default_value = VAR
noise_add.inputs[1].default_value = BASE
geo = N.new('ShaderNodeNewGeometry'); geo.name = 'v299_geo'
sep = N.new('ShaderNodeSeparateXYZ'); sep.name = 'v299_z'
near = N.new('ShaderNodeMapRange'); near.name = 'v299_karov'
near.inputs['From Min'].default_value = 25.4; near.inputs['From Max'].default_value = 24.9
near.inputs['To Min'].default_value = 0.0; near.inputs['To Max'].default_value = NEAR
near.clamp = True
L.new(geo.outputs['Position'], sep.inputs[0]); L.new(sep.outputs['Z'], near.inputs['Value'])
add = N.new('ShaderNodeMath'); add.name = 'v299_add'; add.operation = 'ADD'; add.use_clamp = True
L.new(noise_add.outputs[0], add.inputs[0]); L.new(near.outputs['Result'], add.inputs[1])
L.new(add.outputs[0], cap.inputs[1])
# (2) פיח ואבק אפר דק על החתך, מעל ההשחרה
tc = N.new('ShaderNodeTexCoord'); tc.name = 'v299_tc'
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v299_avak_noise'
nz.inputs['Scale'].default_value = 9.0; nz.inputs['Detail'].default_value = 4.0
L.new(tc.outputs['Object'], nz.inputs['Vector'])
mr = N.new('ShaderNodeMapRange'); mr.name = 'v299_avak_mask'
mr.inputs['From Min'].default_value = 0.5; mr.inputs['From Max'].default_value = 0.68
mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = AVK; mr.clamp = True
L.new(nz.outputs['Fac'], mr.inputs['Value'])
attr = N.new('ShaderNodeAttribute'); attr.name = 'v299_cap'; attr.attribute_name = 'log_cap'
mul = N.new('ShaderNodeMath'); mul.name = 'v299_avak_cap'; mul.operation = 'MULTIPLY'
L.new(mr.outputs['Result'], mul.inputs[0]); L.new(attr.outputs['Fac'], mul.inputs[1])
av = N.new('ShaderNodeMix'); av.name = 'v299_avak_mix'; av.data_type = 'RGBA'; av.blend_type = 'MIX'
av.inputs[7].default_value = (0.112, 0.1085, 0.105, 1)
bsdf = N['Principled BSDF']
L.new(mul.outputs[0], av.inputs[0]); L.new(mix.outputs[2], av.inputs[6])
L.new(av.outputs[2], bsdf.inputs['Base Color'])
# (3) גילוי ב-A/B מקומי: הצבע בחתך כבר כמעט שחור; הטבעות האפורות הן החזר השמיים והשמש הנמוכה מן ה-Bump של הטבעות.
#     לכן בחתך בלבד: Specular IOR Level 0.5 → 0.5 − --spec_cut × log_cap, חספוס עד 1, ועוצמת ה-Bump 0.8 → 1 − --bump_cut × log_cap.
SPC = arg('--spec_cut', 0.42); BMP = arg('--bump_cut', 0.75)
assert 0 <= SPC <= 0.5 and 0.2 <= BMP <= 0.9
sp = N.new('ShaderNodeMath'); sp.name = 'v299_spec'; sp.operation = 'MULTIPLY_ADD'
sp.inputs[1].default_value = -SPC; sp.inputs[2].default_value = 0.5
L.new(attr.outputs['Fac'], sp.inputs[0]); L.new(sp.outputs[0], bsdf.inputs['Specular IOR Level'])
rough_src = bsdf.inputs['Roughness'].links[0].from_socket
rg = N.new('ShaderNodeMath'); rg.name = 'v299_rough'; rg.operation = 'MAXIMUM'
L.new(rough_src, rg.inputs[0]); L.new(attr.outputs['Fac'], rg.inputs[1]); L.new(rg.outputs[0], bsdf.inputs['Roughness'])
assert N['Math.105'].operation == 'MULTIPLY'
N['Math.105'].inputs[1].default_value = BMP
m['v299'] = (f'השחרת החתך: log_cap × min(1, {BASE} + {VAR}×רעש + עד {NEAR} ליד הגחלים) (היה 0.4 + 0.35×רעש); '
             f'אבק אפר דק עד {AVK}; בחתך Specular 0.5−{SPC}, חספוס 1, Bump 1−{BMP} (ממצא 132; מראה בלבד)')
ob.material_slots[0].material = m
assert [tuple(round(c, 5) for c in v.co) for v in list(me.vertices)[::7]] == co0
ob['v299'] = 'חתכי הגזרים במערכה מפוחמים ומאובקים (maarachah_wood_embers_v299); מראה בלבד'
if not test:
    sc['model_version'] = 'v299'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v299 ok', outp, BASE, VAR, NEAR, AVK)
