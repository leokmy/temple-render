# v292 – סבב הענן 28.12.2026 21:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v292_shinayim_lo_achidot.py work/model.blend [--test] [--out X.blend]
#        [--gs2 17] [--mixscale 3.5] [--shiftscale 2.2] [--shift 0.024] [--detail 1.5]
#
# ממצא 126 (בעין ב-V291c, ריצה 52360136325): באור נמוך (el 17) השפה הקדמית של טבעת האפר נראית משוננת וסדירה,
#   כמו פרנזים של שטיח. הסיבה: גרגרי Voronoi בקנה אחד (38, v290_grain_vor) בפס שקיפות צר יוצרים שיניים בגודל אחיד.
#   התיקון, בחומר חדש ember_bed_v292 (עותק של ember_bed_v291; הקודמים נשארים, עם fake user):
#   (1) Voronoi שני בקנה gs2 (ברירת מחדל 17), ומרחק הגרגר הוא תערובת של השניים לפי רעש בקנה נמוך (mixscale):
#       במקום אחד השיניים דקות, במקום אחר גסות.
#   (2) ל-Voronoi הראשון detail (פרקטלי) – גודל השיניים משתנה גם בתוך האזור.
#   (3) סף השקיפות זז לאורך השפה ברעש בקנה נמוך (shiftscale), ±shift/2 – קו השפה עצמו מתפתל ואינו מקביל לשיניים.
#   משרעת הגרגר (v290_grain_k) לא משתנה. Alpha עדיין <- v291_alpha_out (ember_edge_check).
#   הקודקודים והפאות לא משתנים (assert).
#   מקורות: משנה תמיד א,ד – "המאכלות הפנימיות"; רמב"ם תמידין ומוספין ב,יב – "הגחלים שנתאכלו בלב האש";
#   מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז. צורת שפת האפר – הנחת מודל חזותית.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
GS2 = arg('--gs2', 17); MIXS = arg('--mixscale', 3.5); SHS = arg('--shiftscale', 2.2)
SH = arg('--shift', 0.024); DET = arg('--detail', 1.5)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v292' and not test: print('already v292'); sys.exit(0)
assert sc.get('model_version') == 'v291', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert len(ob.material_slots) == 1 and ob.material_slots[0].material.name == 'ember_bed_v291'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v291']
m = D.materials.get('ember_bed_v292') or src.copy()
m.name = 'ember_bed_v292'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes; L = nt.links
coord = N['v276_coord']; gv = N['v290_grain_vor']; gk = N['v290_grain_k']; ga = N['v290_arad']
bsdf = N['Principled BSDF']
assert gk.inputs[0].links[0].from_node == gv
assert bsdf.inputs['Alpha'].links[0].from_node.name == 'v291_alpha_out'

# (2) detail פרקטלי לגרגר הראשון
gv.inputs['Detail'].default_value = DET
gv.inputs['Roughness'].default_value = 0.55

# (1) גרגר שני ותערובת לפי רעש בקנה נמוך
gv2 = N.get('v292_grain_vor2') or N.new('ShaderNodeTexVoronoi'); gv2.name = 'v292_grain_vor2'
gv2.feature = 'F1'; gv2.inputs['Scale'].default_value = GS2; gv2.inputs['Randomness'].default_value = 1.0
L.new(coord.outputs['Object'], gv2.inputs['Vector'])
mn = N.get('v292_mix_noise') or N.new('ShaderNodeTexNoise'); mn.name = 'v292_mix_noise'
mn.inputs['Scale'].default_value = MIXS; mn.inputs['Detail'].default_value = 2.0
L.new(coord.outputs['Object'], mn.inputs['Vector'])
mr = N.get('v292_mix_fac') or N.new('ShaderNodeMapRange'); mr.name = 'v292_mix_fac'; mr.clamp = True
mr.inputs['From Min'].default_value = 0.38; mr.inputs['From Max'].default_value = 0.62
L.new(mn.outputs['Fac'], mr.inputs['Value'])
gm = N.get('v292_grain_mix') or N.new('ShaderNodeMix'); gm.name = 'v292_grain_mix'; gm.data_type = 'FLOAT'
L.new(mr.outputs['Result'], gm.inputs['Factor'])
L.new(gv.outputs['Distance'], gm.inputs['A']); L.new(gv2.outputs['Distance'], gm.inputs['B'])
L.new(gm.outputs['Result'], gk.inputs[0])

# (3) הזזת הסף ברעש בקנה נמוך: v290_arad + (noise-0.5)*SH
sn = N.get('v292_shift_noise') or N.new('ShaderNodeTexNoise'); sn.name = 'v292_shift_noise'
sn.inputs['Scale'].default_value = SHS; sn.inputs['Detail'].default_value = 1.0
L.new(coord.outputs['Object'], sn.inputs['Vector'])
sk = N.get('v292_shift_k') or N.new('ShaderNodeMath'); sk.name = 'v292_shift_k'; sk.operation = 'MULTIPLY_ADD'
sk.inputs[1].default_value = SH; sk.inputs[2].default_value = -SH / 2
L.new(sn.outputs['Fac'], sk.inputs[0])
af = ga.outputs['Value'].links[0].to_node
assert af.name == 'v283_alpha_fade', af.name
sa = N.get('v292_arad') or N.new('ShaderNodeMath'); sa.name = 'v292_arad'; sa.operation = 'ADD'
L.new(ga.outputs['Value'], sa.inputs[0]); L.new(sk.outputs['Value'], sa.inputs[1])
L.new(sa.outputs['Value'], af.inputs['Value'])
assert af.inputs['Value'].links[0].from_node.name == 'v292_arad'

m['v292'] = (f'שפת האפר: גרגר כפול (38 detail {DET} / {GS2}) בתערובת רעש {MIXS}, '
             f'סף זז ±{SH/2} ברעש {SHS} (ממצא 126; מראה בלבד)')
ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v292'] = 'משכב הגחלים בחומר ember_bed_v292 (שיניים לא אחידות בשפת האפר; מראה בלבד)'
sc['model_version'] = 'v292'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v292 saved', outp)
