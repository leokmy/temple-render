# v289 – סבב הענן 28.12.2026 17:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v289_rochav_hatabaat.py work/model.blend [--test] [--out X.blend]
#        [--wscale 3] [--wamp 0.24] [--gdetail 3] [--gscale 70] [--rdetail 3] [--bump 0.25]
#
# ממצא 122 (ב) = 121 (ד) (בעין ב-V288a/b, ריצה 52317551054; הערת הבודק 2 ב-data/checker_2026-12-28_v288_gvul.md):
#   סינר האפר סביב משכב הגחלים נראה כצמר או לבד (שערות דקות), ורוחב הטבעת אחיד מסביב.
#   הסיבה: (1) רוחב הטבעת נקבע רק ברעש v280_rim_noise בקנה 6 עם פירוט 10 – רעש דק, בלי שינוי בקנה גדול;
#          (2) גרגר האפר v286_grain בקנה 110 עם פירוט 12, ובליטה 0.5 – מראה סיבי; (3) פירוט 10 ברעש הקצה עושה "שערות" בשקיפות.
#   התיקון, בחומר חדש ember_bed_v289 (עותק של ember_bed_v288; הקודמים נשארים, עם fake user):
#   (1) רעש בקנה נמוך v289_width_noise (קנה wscale, פירוט 1) מוסף לרדיוס שקובע את תחילת דעיכת הצבע (v285_rad):
#       ±wamp/2 – הטבעת רחבה בצד אחד וצרה בצד אחר. גבול השקיפות (v287_arad, v288_edge) לא משתנה.
#   (2) v286_grain: פירוט 12 ← gdetail, קנה 110 ← gscale; בליטה v286_bump ‏0.5 ← bump – אפר גרגרי ולא סיבי.
#   (3) v280_rim_noise: פירוט 10 ← rdetail – פחות "שערות" בשפה.
#   ערכי ברירת המחדל נבחרו ב-A/B מקומי 640x360/16 (קנה 1.6/±0.09/פירוט 5 מול 3/±0.12/3): בשני הטבעת רחבה יותר בצד אחד.
#   הקודקודים והפאות לא משתנים (assert).
#   מקורות: משנה תמיד א,ד – "המאכלות הפנימיות"; רמב"ם תמידין ומוספין ב,יב – "הגחלים שנתאכלו בלב האש";
#   מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז. גוון האפר, רוחב הטבעת ומרקמה – הנחת מודל חזותית.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
WS = arg('--wscale', 3.0); WA = arg('--wamp', 0.24); GD = arg('--gdetail', 3); GS = arg('--gscale', 70)
RD = arg('--rdetail', 3); BUMP = arg('--bump', 0.25)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v289' and not test: print('already v289'); sys.exit(0)
assert sc.get('model_version') == 'v288', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert len(ob.material_slots) == 1 and ob.material_slots[0].material.name == 'ember_bed_v288'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v288']
m = D.materials.get('ember_bed_v289') or src.copy()
m.name = 'ember_bed_v289'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes; L = nt.links
coord = N['v276_coord']; r285 = N['v285_rad']; cf = N['v283_color_fade']
assert r285.outputs['Value'].links[0].to_node == cf

# (1) רוחב טבעת משתנה
wn = N.get('v289_width_noise') or N.new('ShaderNodeTexNoise'); wn.name = 'v289_width_noise'
wn.inputs['Scale'].default_value = WS; wn.inputs['Detail'].default_value = 1.0
wn.inputs['Roughness'].default_value = 0.5
L.new(coord.outputs['Object'], wn.inputs['Vector'])
wk = N.get('v289_width_k') or N.new('ShaderNodeMath'); wk.name = 'v289_width_k'
wk.operation = 'MULTIPLY_ADD'; wk.inputs[1].default_value = WA; wk.inputs[2].default_value = -WA / 2
L.new(wn.outputs['Fac'], wk.inputs[0])
wadd = N.get('v289_rad') or N.new('ShaderNodeMath'); wadd.name = 'v289_rad'
wadd.operation = 'ADD'
L.new(r285.outputs['Value'], wadd.inputs[0]); L.new(wk.outputs['Value'], wadd.inputs[1])
L.new(wadd.outputs['Value'], cf.inputs['Value'])
assert cf.inputs['Value'].links[0].from_node.name == 'v289_rad'

# (2) גרגר האפר
g = N['v286_grain']; g.inputs['Detail'].default_value = GD; g.inputs['Scale'].default_value = GS
N['v286_bump'].inputs['Strength'].default_value = BUMP
# (3) פירוט רעש הקצה
N['v280_rim_noise'].inputs['Detail'].default_value = RD

m['v289'] = f'סינר האפר: רוחב טבעת משתנה (קנה {WS}, ±{WA/2}), גרגר {GS}/{GD}, בליטה {BUMP}, פירוט קצה {RD} (ממצא 122 ב; מראה בלבד)'
ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v289'] = 'משכב הגחלים בחומר ember_bed_v289 (רוחב טבעת האפר משתנה, אפר גרגרי; מראה בלבד)'

if not test:
    sc['model_version'] = 'v289'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v289 ok', outp, WS, WA, GS, GD, BUMP, RD)
