# v291 – סבב הענן 28.12.2026 19:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v291_tzel_hatel.py work/model.blend [--test] [--out X.blend]
#        [--c0 0.42] [--c1 0.52] [--ash0 0.11] [--ash1 0.30] [--noshadow]
#
# ממצא 124 (בעין ב-V290a/b, ריצה 52339162489) והערת הבודק 1 (data/checker_2026-12-28_v290_shulayim.md):
#   (א) ב-V290b תל הגחלים נראה "מרחף", בלי מגע עם הגג: ב-v290 כובה הצל לכל המשכב (visible_shadow=False),
#       גם לתל ולא רק לשכבת האפר הדקה שבשוליים.
#   (ב) שפת האפר על הגג הלבן חלשה בניגוד – האפר (v286_ash_ramp 0.16–0.40) בהיר כמעט כגג בשמש.
#   התיקון, בחומר חדש ember_bed_v291 (עותק של ember_bed_v290; הקודמים נשארים, עם fake user):
#   (1) ob.visible_shadow = True, ובחומר: לקרני צל (Light Path → Is Shadow Ray) השקיפות מוכפלת במסכת ליבה
#       (רדיוס v289_rad, 1 עד c0 ו-0 מ-c1). התל מטיל צל ונוגע בגג; שכבת האפר הדקה שבשוליים לא מטילה צל כהה.
#   (2) האפר כהה מעט: v286_ash_ramp 0.16/0.40 ← ash0/ash1 (ברירת מחדל 0.11/0.30) – אפר אפור על גג מסויד.
#   v288_edge_fac (שקיפות 0 בגבול הרשת) לא משתנה ונכנס ישירות לצומת השקיפות האחרון – לקרני המצלמה השקיפות זהה ל-v290, ו-ember_edge_check צריך לעבור.
#   הקודקודים והפאות לא משתנים (assert).
#   מקורות: משנה תמיד א,ד – "המאכלות הפנימיות"; רמב"ם תמידין ומוספין ב,יב – "הגחלים שנתאכלו בלב האש";
#   מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז. גוון האפר וצלו – הנחת מודל חזותית.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
C0 = arg('--c0', 0.42); C1 = arg('--c1', 0.52); ASH0 = arg('--ash0', 0.11); ASH1 = arg('--ash1', 0.30)
SHADOW = '--noshadow' not in args
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v291' and not test: print('already v291'); sys.exit(0)
assert sc.get('model_version') == 'v290', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert len(ob.material_slots) == 1 and ob.material_slots[0].material.name == 'ember_bed_v290'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v290']
m = D.materials.get('ember_bed_v291') or src.copy()
m.name = 'ember_bed_v291'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes; L = nt.links
bsdf = N['Principled BSDF']; alpha = N['v288_alpha']; rad = N['v289_rad']
a281 = N['v281_alpha']; efac = N['v288_edge_fac']
assert bsdf.inputs['Alpha'].links[0].from_node == alpha

# (1) צל לתל בלבד. המבנה נשמר לפי ember_edge_check: Alpha <- MULTIPLY מוגבל, שאחד מקלטיו v288_edge_fac.
#     Alpha = clamp( mix(v281_alpha, v281_alpha*core, IsShadowRay) * v288_edge_fac ). לקרני מצלמה – זהה ל-v290.
#     v288_alpha נשאר בחומר (לא מחובר), לא נמחק.
lp = N.get('v291_lightpath') or N.new('ShaderNodeLightPath'); lp.name = 'v291_lightpath'
core = N.get('v291_core') or N.new('ShaderNodeMapRange'); core.name = 'v291_core'
core.clamp = True
core.inputs['From Min'].default_value = C0; core.inputs['From Max'].default_value = C1
core.inputs['To Min'].default_value = 1.0; core.inputs['To Max'].default_value = 0.0
L.new(rad.outputs['Value'], core.inputs['Value'])
ac = N.get('v291_alpha_core') or N.new('ShaderNodeMath'); ac.name = 'v291_alpha_core'; ac.operation = 'MULTIPLY'
L.new(a281.outputs['Value'], ac.inputs[0]); L.new(core.outputs['Result'], ac.inputs[1])
mx = N.get('v291_alpha_mix') or N.new('ShaderNodeMix'); mx.name = 'v291_alpha_mix'; mx.data_type = 'FLOAT'
L.new(lp.outputs['Is Shadow Ray'], mx.inputs['Factor'])
L.new(a281.outputs['Value'], mx.inputs['A']); L.new(ac.outputs['Value'], mx.inputs['B'])
ao = N.get('v291_alpha_out') or N.new('ShaderNodeMath'); ao.name = 'v291_alpha_out'
ao.operation = 'MULTIPLY'; ao.use_clamp = True
L.new(mx.outputs['Result'], ao.inputs[0]); L.new(efac.outputs['Value'], ao.inputs[1])
L.new(ao.outputs['Value'], bsdf.inputs['Alpha'])
assert bsdf.inputs['Alpha'].links[0].from_node.name == 'v291_alpha_out'

# (2) אפר כהה מעט
ramp = N['v286_ash_ramp'].color_ramp.elements
assert len(ramp) == 2, len(ramp)  # הערת הבודק 4: הכהיה לפי ערוץ האדום, בסולם של שתי נקודות
for e, g in ((ramp[0], ASH0), (ramp[-1], ASH1)):
    old = e.color[:]
    k = g / old[0]
    e.color = (g, old[1] * k, old[2] * k, 1.0)

ob.visible_shadow = SHADOW
m['v291'] = f'צל לתל בלבד (ליבה {C0}→{C1}, Is Shadow Ray), אפר {ASH0}/{ASH1}, צל {SHADOW} (ממצא 124; מראה בלבד)'
ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v291'] = 'משכב הגחלים בחומר ember_bed_v291 (צל לתל בלבד, אפר כהה מעט; מראה בלבד)'

if not test:
    sc['model_version'] = 'v291'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v291 ok', outp, C0, C1, ASH0, ASH1, SHADOW)
