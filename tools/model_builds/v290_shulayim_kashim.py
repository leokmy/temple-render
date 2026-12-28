# v290 – סבב הענן 28.12.2026 18:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v290_shulayim_kashim.py work/model.blend [--test] [--out X.blend]
#        [--a0 0.585] [--a1 0.615] [--gscale 38] [--gamp 0.05] [--wamp 0.40]
#
# ממצא 123 (בעין ב-V289a/b, ריצה 52328433298; הערת הבודק 3 ב-data/checker_2026-12-28_v289_rochav.md):
#   השוליים החיצוניים של סינר האפר רכים ונוצתיים ("פרוותיים"), בעיקר ב-V289b.
#   הסיבה: השקיפות דועכת (v283_alpha_fade, SMOOTHERSTEP) על פס רחב 0.54→0.66 ברדיוס, והרינדור הוא Dithered –
#          בפס הרחב כל פיקסל שקוף בהסתברות חלקית, ונראה כשערות.
#   התיקון, בחומר חדש ember_bed_v290 (עותק של ember_bed_v289; הקודמים נשארים, עם fake user):
#   (1) פס השקיפות צר: 0.54→0.66 ← a0→a1 (ברירת מחדל 0.585→0.615) – כמעט סף קשה.
#   (2) גרגרים בשפה: רעש Voronoi (F1, קנה gscale) מוסף לרדיוס השקיפות v287_arad, ±gamp/2 – השפה שבורה בגרגרי אפר
#       ולא בשערות.
#   (3) הערת הבודק 2 של v289: משרעת רוחב הטבעת (v289_width_k) 0.24 ← wamp, כי Fac של Noise בפירוט 1 מתרכז סביב 0.5.
#   (4) ob.visible_shadow = False למשכב בלבד: ב-A/B המקומי, עם שפה קשה, המשכב הטיל צל כהה בשפה הקדמית (שפה כהה
#       מתחת לאפר, כמו ב-V283b). שכבת אפר דקה אינה מטילה צל כזה. אפשר להחזיר עם --shadow.
#   v288_edge_fac (שקיפות 0 בגבול הרשת) לא משתנה – ember_edge_check צריך לעבור.
#   הקודקודים והפאות לא משתנים (assert).
#   מקורות: משנה תמיד א,ד – "המאכלות הפנימיות"; רמב"ם תמידין ומוספין ב,יב – "הגחלים שנתאכלו בלב האש";
#   מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז. גוון האפר, רוחב הטבעת ומרקמה – הנחת מודל חזותית.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
A0 = arg('--a0', 0.585); A1 = arg('--a1', 0.615); GS = arg('--gscale', 38); GA = arg('--gamp', 0.05)
WA = arg('--wamp', 0.40); SHADOW = '--shadow' in args
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v290' and not test: print('already v290'); sys.exit(0)
assert sc.get('model_version') == 'v289', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert len(ob.material_slots) == 1 and ob.material_slots[0].material.name == 'ember_bed_v289'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v289']
m = D.materials.get('ember_bed_v290') or src.copy()
m.name = 'ember_bed_v290'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes; L = nt.links
coord = N['v276_coord']; arad = N['v287_arad']; af = N['v283_alpha_fade']
assert arad.outputs['Value'].links[0].to_node == af

# (1) פס שקיפות צר
af.inputs['From Min'].default_value = A0; af.inputs['From Max'].default_value = A1

# (2) גרגרים בשפה
gv = N.get('v290_grain_vor') or N.new('ShaderNodeTexVoronoi'); gv.name = 'v290_grain_vor'
gv.feature = 'F1'; gv.inputs['Scale'].default_value = GS; gv.inputs['Randomness'].default_value = 1.0
L.new(coord.outputs['Object'], gv.inputs['Vector'])
gk = N.get('v290_grain_k') or N.new('ShaderNodeMath'); gk.name = 'v290_grain_k'
gk.operation = 'MULTIPLY_ADD'; gk.inputs[1].default_value = GA; gk.inputs[2].default_value = -GA / 2
L.new(gv.outputs['Distance'], gk.inputs[0])
ga = N.get('v290_arad') or N.new('ShaderNodeMath'); ga.name = 'v290_arad'; ga.operation = 'ADD'
L.new(arad.outputs['Value'], ga.inputs[0]); L.new(gk.outputs['Value'], ga.inputs[1])
L.new(ga.outputs['Value'], af.inputs['Value'])
assert af.inputs['Value'].links[0].from_node.name == 'v290_arad'

# (3) משרעת רוחב הטבעת
wk = N['v289_width_k']; wk.inputs[1].default_value = WA; wk.inputs[2].default_value = -WA / 2

ob.visible_shadow = SHADOW
m['v290'] = f'סינר האפר: פס שקיפות {A0}→{A1}, גרגרי שפה Voronoi קנה {GS} ±{GA/2}, רוחב טבעת ±{WA/2}, צל {SHADOW} (ממצא 123; מראה בלבד)'
ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v290'] = 'משכב הגחלים בחומר ember_bed_v290 (שפת אפר צרה וגרגרית; מראה בלבד)'

if not test:
    sc['model_version'] = 'v290'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v290 ok', outp, A0, A1, GS, GA, WA)
