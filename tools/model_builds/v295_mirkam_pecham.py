# v295 – סבב הענן 28.12.2026 23:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v295_mirkam_pecham.py work/model.blend [--test] [--out X.blend]
#        [--bump 0.5] [--scale 140]
#
# ממצא 129 (ענן 28.12 22:35, V294a/b): אחרי v294 פירורי הגחלים סביב המשכב כהים וחלקים מדי, ונראים כאבנים כהות ולא כפחם.
#   הסיבה: החומר ember_crumbs_v275 אחיד – צבע בסיס קבוע, חספוס 0.72 קבוע, ואין נורמל (אין מרקם פני שטח).
#   התיקון: חומר חדש ember_crumbs_v295 (עותק; המקור נשאר בקובץ):
#   (1) Bump מסדקי Voronoi (Distance to Edge, קנה --scale בקואורדינטות העצם) ומרעש עדין – פחם שבור ומבוקע;
#   (2) חספוס משתנה 0.80–0.96 לפי רעש – מט, בלי ברק של אבן מלוטשת;
#   (3) צבע הבסיס מתערבב (עד 35%) באפור-אפר דק לפי רעש – אבק אפר על הפחם. הזוהר (Emission) נשאר כמו שהוא.
#   מקורות: גחלים ואפר על המערכה – תמיד א,ד; ב,ב; רמב"ם תמידין ומוספין ב,יב–יג. מרקם הפחם – הנחת מודל חזותית.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
BUMP = arg('--bump', 0.5); SC = arg('--scale', 140.0)
assert 0 < BUMP <= 1 and 20 <= SC <= 400
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v295' and not test: print('already v295'); sys.exit(0)
assert sc.get('model_version') == 'v294', sc.get('model_version')

ob = D.objects['fire__ember_crumbs_v274']
me = ob.data
assert [s.material.name for s in ob.material_slots] == ['ember_crumbs_v275', 'ash_crumbs_v294']
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]

src = D.materials['ember_crumbs_v275']
m = D.materials.get('ember_crumbs_v295') or src.copy()
m.name = 'ember_crumbs_v295'
nt = m.node_tree; N = nt.nodes; L = nt.links
for n in [n for n in N if n.name.startswith('v295_')]: N.remove(n)
bsdf = N['Principled BSDF']; tc = N['v275_coord']
assert not bsdf.inputs['Normal'].is_linked and not bsdf.inputs['Roughness'].is_linked and not bsdf.inputs['Base Color'].is_linked
base = tuple(bsdf.inputs['Base Color'].default_value)

def node(t, name, x, y):
    n = N.new(t); n.name = name; n.label = name; n.location = (x, y); return n

vor = node('ShaderNodeTexVoronoi', 'v295_sedek', -700, -300)
vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = SC
L.new(tc.outputs['Object'], vor.inputs['Vector'])
cr = node('ShaderNodeMapRange', 'v295_sedek_ramp', -500, -300)
cr.inputs['From Min'].default_value = 0.0; cr.inputs['From Max'].default_value = 0.06
L.new(vor.outputs['Distance'], cr.inputs['Value'])
nz = node('ShaderNodeTexNoise', 'v295_raash', -700, -550)
nz.inputs['Scale'].default_value = SC * 0.6; nz.inputs['Detail'].default_value = 6.0
L.new(tc.outputs['Object'], nz.inputs['Vector'])
mx = node('ShaderNodeMath', 'v295_gova', -300, -350); mx.operation = 'MULTIPLY_ADD'
L.new(nz.outputs['Fac'], mx.inputs[0]); mx.inputs[1].default_value = 0.35
L.new(cr.outputs['Result'], mx.inputs[2])
bump = node('ShaderNodeBump', 'v295_bump', -100, -350)
bump.inputs['Strength'].default_value = BUMP; bump.inputs['Distance'].default_value = 0.002
L.new(mx.outputs['Value'], bump.inputs['Height'])
L.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

nz2 = node('ShaderNodeTexNoise', 'v295_raash_gas', -700, -800)
nz2.inputs['Scale'].default_value = SC * 0.15; nz2.inputs['Detail'].default_value = 3.0
L.new(tc.outputs['Object'], nz2.inputs['Vector'])
rr = node('ShaderNodeMapRange', 'v295_chispus', -300, -650)
rr.inputs['To Min'].default_value = 0.80; rr.inputs['To Max'].default_value = 0.96
L.new(nz2.outputs['Fac'], rr.inputs['Value'])
L.new(rr.outputs['Result'], bsdf.inputs['Roughness'])

am = node('ShaderNodeMapRange', 'v295_avak_mask', -300, -900)
am.inputs['From Min'].default_value = 0.45; am.inputs['From Max'].default_value = 0.75
am.inputs['To Max'].default_value = 0.35
L.new(nz2.outputs['Fac'], am.inputs['Value'])
mix = node('ShaderNodeMix', 'v295_avak', -100, -700); mix.data_type = 'RGBA'
mix.inputs[6].default_value = base; mix.inputs[7].default_value = (0.16, 0.155, 0.15, 1)
L.new(am.outputs['Result'], mix.inputs['Factor'])
L.new(mix.outputs[2], bsdf.inputs['Base Color'])

m['v295'] = f'מרקם פחם: סדקי Voronoi (קנה {SC}) ב-Bump {BUMP}, חספוס 0.80–0.96, אבק אפר עד 35% (ממצא 129; מראה בלבד)'
ob.material_slots[0].material = m
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v295'] = 'פירורי הגחלים: מרקם פחם שבור ומט (ember_crumbs_v295); מראה בלבד'

if not test:
    sc['model_version'] = 'v295'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v295 ok', outp, base, BUMP, SC)
