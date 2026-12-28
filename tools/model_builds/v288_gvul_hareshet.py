# v288 – סבב הענן 28.12.2026 16:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v288_gvul_hareshet.py work/model.blend [--test] [--out X.blend]
#        [--band 0.6] [--bn 0.6] [--dist 0.7] [--spot 0.22]
#
# ממצא 121 (בעין ב-V287a/b, ריצה 52307120597; הערות הבודק 1, 3, 4 ב-data/checker_2026-12-28_v287_shakuf.md):
#   (א) קו גבול ה-mesh של משכב הגחלים fire__ember_bed_T089 עדיין נראה: 25 מתוך 36 קודקודי הגבול
#       קרובים ל-v279_center פחות מ-0.66 (הקרוב 0.45), ולכן השקיפות הרדיאלית אינה מגיעה ל-0 בגבול.
#   (ב) עיוות 1.5 ברעש הקצה v280_rim_noise נותן מראה פרווה עם פסים רדיאליים.
#   (ג) כתמי האפר על הגחלים (v276_base, B ‏0.30) לבנים מן הסינר.
#   התיקון: חומר חדש ember_bed_v288 (עותק של ember_bed_v287; הקודמים נשארים בקובץ, עם fake user):
#   (א) תכונת קודקוד v288_edge (FLOAT, POINT): 0 בכל קודקודי הגבול (קצה שיש לו פאה אחת), 1 בשאר.
#       בחומר: v288_edge_fac = clamp(attr·(1/band + (v280_rim_noise−0.5)·bn) − 0.08) – 0 בדיוק בגבול,
#       ונשבר ברעש בפס הטבעת החיצונה (כ-0.1 יחידות). השקיפות הסופית = v281_alpha × v288_edge_fac.
#       כך השקיפות בגבול הרשת 0, בלי קשר למרכז הרדיאלי (זה התיקון שהבודק הציע כשלישי).
#   (ב) עיוות dist (ברירת מחדל 0.7) ב-v280_rim_noise.
#   (ג) גוון כתמי האפר v276_base B ‏0.30 ← spot (0.22) – קרוב לממוצע רמפת הסינר 0.16–0.40.
#   הקודקודים והפאות לא משתנים (assert); נוספת רק תכונה.
#   מקורות: משנה תמיד א,ד – "המאכלות הפנימיות"; רמב"ם תמידין ומוספין ב,יב – "הגחלים שנתאכלו בלב האש";
#   מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז. גוון האפר וצורת קצהו – הנחת מודל חזותית.
import bpy, sys
from collections import Counter

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
BAND = arg('--band', 0.6); BN = arg('--bn', 0.6); DIST = arg('--dist', 0.7); SPOT = arg('--spot', 0.22)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v288' and not test: print('already v288'); sys.exit(0)
assert sc.get('model_version') == 'v287', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert me.users == 1 and len(ob.material_slots) == 1
assert ob.material_slots[0].material.name == 'ember_bed_v287'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

# (א) תכונת גבול
ec = Counter(k for p in me.polygons for k in p.edge_keys)
bv = {i for k, c in ec.items() if c == 1 for i in k}
assert len(bv) >= 8, len(bv)
at = me.attributes.get('v288_edge') or me.attributes.new('v288_edge', 'FLOAT', 'POINT')
for i, d in enumerate(at.data):
    d.value = 0.0 if i in bv else 1.0

src = D.materials['ember_bed_v287']
m = D.materials.get('ember_bed_v288') or src.copy()
m.name = 'ember_bed_v288'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes; L = nt.links
al = N['v281_alpha']; rn = N['v280_rim_noise']; base = N['v276_base']
bsdf = al.outputs['Value'].links[0].to_node
assert bsdf.bl_idname == 'ShaderNodeBsdfPrincipled'

an = N.get('v288_attr') or N.new('ShaderNodeAttribute'); an.name = 'v288_attr'
an.attribute_type = 'GEOMETRY'; an.attribute_name = 'v288_edge'
k = N.get('v288_noise_k') or N.new('ShaderNodeMath'); k.name = 'v288_noise_k'
k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = BN; k.inputs[2].default_value = 1.0 / BAND - BN / 2
L.new(rn.outputs['Fac'], k.inputs[0])
ef = N.get('v288_edge_fac') or N.new('ShaderNodeMath'); ef.name = 'v288_edge_fac'
ef.operation = 'MULTIPLY_ADD'; ef.use_clamp = True; ef.inputs[2].default_value = -0.08
L.new(an.outputs['Fac'], ef.inputs[0]); L.new(k.outputs['Value'], ef.inputs[1])
mul = N.get('v288_alpha') or N.new('ShaderNodeMath'); mul.name = 'v288_alpha'
mul.operation = 'MULTIPLY'; mul.use_clamp = True
L.new(al.outputs['Value'], mul.inputs[0]); L.new(ef.outputs['Value'], mul.inputs[1])
L.new(mul.outputs['Value'], bsdf.inputs['Alpha'])
assert bsdf.inputs['Alpha'].links[0].from_node.name == 'v288_alpha'

# (ב) עיוות
rn.inputs['Distortion'].default_value = DIST
# (ג) גוון כתמי האפר
bB = [s for s in base.inputs if s.name == 'B' and s.type == 'RGBA'][0]
bB.default_value = (SPOT, SPOT * 0.97, SPOT * 0.9, 1)

m['v288'] = f'משכב גחלים: שקיפות 0 בגבול הרשת (תכונה v288_edge, פס {BAND}, רעש {BN}), עיוות {DIST}, כתמי אפר {SPOT} (ממצא 121; מראה בלבד)'
ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v288'] = 'משכב הגחלים בחומר ember_bed_v288 (שקיפות 0 בגבול הרשת; מראה בלבד)'

if not test:
    sc['model_version'] = 'v288'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v288 ok', outp, len(bv), BAND, BN, DIST, SPOT)
