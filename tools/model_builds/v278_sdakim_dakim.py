# v278 – סבב הענן 28.12.2026 07:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v278_sdakim_dakim.py work/model.blend [--test] [--out X.blend]
#
# הערת הבודק 4 של v276 (וגם בעין ב-V277a/b, ריצה 52225682288): משכב הגחלים fire__ember_bed_T089 נראה בשמש הצהריים
#   כפח חלוד – כתמי חום-כתום עמומים בין כתמי האפר, ולא גחלים.
#   הסיבה: בחומר ember_bed_v276 הזוהר נלקח מ-Voronoi F1 (המרחק מן הנקודה הקרובה) בסף 0.60–0.92, כלומר כתמים רחבים
#   בפינות התאים; רוב השטח המאיר הוא בגוון האמצעי (0.62, 0.12, 0.008) בעוצמה 1.3 – אדום-חום כהה שבשמש נקרא כחלודה.
#   הבסיס (0.020, 0.017, 0.015) מעט חום.
#   התיקון: חומר חדש ember_bed_v278 (עותק של ember_bed_v276; שני הקודמים נשארים בקובץ, לא נמחקו):
#   (א) הזוהר רק בסדקים דקים – צומת Voronoi חדש v278_cracks במאפיין Distance to Edge (קנה 14, בקואורדינטות העצם):
#       עד 0.010 כתום חם (1.0, 0.45, 0.08), עד 0.028 אדום עמוק (0.55, 0.08, 0.01), ומ-0.05 שחור; עוצמה 2.2.
#       הקואורדינטות מעוותות ברעש (קנה 3, 0.12), כדי שלא ייראו כפסיפס סדיר (A/B: בלי עיוות – רשת משושים);
#       ומסכה שוברת (Noise קנה 5, סף 0.45–0.62) מאירה את הסדקים רק בחלק מן המשטח.
#       A/B מקומי 640x360/16: בקנה 45 – גרגירי, כחצץ; בקנה 14 בלי עיוות – פסיפס סדיר; נבחר קנה 14 עם עיוות ומסכה.
#   (ב) פחם ניטרלי – בסיס (0.020, 0.019, 0.018), בלי נטייה לחום.
#   (ג) מסכת האפר של v276 נשארת: תחת האפר הזוהר מתעמם.
#   המקור לגחלים שנתאכלו: תמיד א,ד; רמב"ם תמידין ומוספין ב,יב ("מן הגחלים שנתאכלו בלב האש"). מקום המערכה: תמיד ב,ד;
#   רמב"ם תמידין ומוספין ב,ז. הגוון ומראה הסדקים – הנחת מודל חזותית.
#   הקודקודים והפאות לא משתנים (assert).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v278' and not test: print('already v278'); sys.exit(0)
assert sc.get('model_version') == 'v277', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert me.users == 1 and len(ob.material_slots) == 1
assert ob.material_slots[0].material.name == 'ember_bed_v276'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v276']
m = D.materials.get('ember_bed_v278') or src.copy()
m.name = 'ember_bed_v278'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes; L = nt.links
p = N['Principled BSDF']
p.inputs['Emission Strength'].default_value = 2.2
N['v276_base'].inputs[6].default_value = (0.020, 0.019, 0.018, 1.0)

tc = N['v276_coord']
vc = N.get('v278_cracks') or N.new('ShaderNodeTexVoronoi'); vc.name = 'v278_cracks'
vc.feature = 'DISTANCE_TO_EDGE'
vc.inputs["Scale"].default_value = 14.0
# עיוות הקואורדינטות ברעש, כדי שהסדקים לא ייראו כפסיפס סדיר
dn = N.get('v278_warp_noise') or N.new('ShaderNodeTexNoise'); dn.name = 'v278_warp_noise'
dn.inputs['Scale'].default_value = 3.0; dn.inputs['Detail'].default_value = 4.0
L.new(tc.outputs['Object'], dn.inputs['Vector'])
wm = N.get('v278_warp') or N.new('ShaderNodeVectorMath'); wm.name = 'v278_warp'
wm.operation = 'MULTIPLY_ADD'; wm.inputs[1].default_value = (0.12, 0.12, 0.12)
L.new(dn.outputs['Color'], wm.inputs[0]); L.new(tc.outputs['Object'], wm.inputs[2])
L.new(wm.outputs['Vector'], vc.inputs['Vector'])
rp = N.get('v278_crack_ramp') or N.new('ShaderNodeValToRGB'); rp.name = 'v278_crack_ramp'
el = rp.color_ramp.elements
while len(el) > 2: el.remove(el[-1])
el[0].position = 0.010; el[0].color = (1.0, 0.45, 0.08, 1.0)
el[1].position = 0.05; el[1].color = (0.0, 0.0, 0.0, 1.0)
mid = el.new(0.028); mid.color = (0.55, 0.08, 0.01, 1.0)
L.new(vc.outputs['Distance'], rp.inputs['Fac'])
# מסכה שוברת: הסדקים מאירים רק בחלק מן המשטח
bn = N.get('v278_break_noise') or N.new('ShaderNodeTexNoise'); bn.name = 'v278_break_noise'
bn.inputs['Scale'].default_value = 5.0; bn.inputs['Detail'].default_value = 3.0
L.new(tc.outputs['Object'], bn.inputs['Vector'])
bk = N.get('v278_break') or N.new('ShaderNodeValToRGB'); bk.name = 'v278_break'
bk.color_ramp.elements[0].position = 0.45; bk.color_ramp.elements[1].position = 0.62
L.new(bn.outputs['Fac'], bk.inputs['Fac'])
gm = N.get('v278_glow_mask') or N.new('ShaderNodeMix'); gm.name = 'v278_glow_mask'
gm.data_type = 'RGBA'; gm.blend_type = 'MULTIPLY'; gm.inputs['Factor'].default_value = 1.0
L.new(rp.outputs['Color'], gm.inputs[6]); L.new(bk.outputs['Color'], gm.inputs[7])
L.new(gm.outputs[2], N['v276_glow'].inputs[6])
m['v278'] = 'משכב גחלים: זוהר בסדקים דקים בלבד, פחם ניטרלי (הערת הבודק 4 של v276; מראה בלבד)'

ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v278'] = 'משכב הגחלים בחומר ember_bed_v278 (סדקים דקים; מראה בלבד)'

if not test:
    sc['model_version'] = 'v278'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v278 ok', outp)
