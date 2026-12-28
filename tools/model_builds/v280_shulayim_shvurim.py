# v280 – סבב הענן 28.12.2026 09:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v280_shulayim_shvurim.py work/model.blend [--test] [--out X.blend]
#
# ממצא 113 (בעין ב-V279a/b, ריצה 52241386710): שולי משכב הגחלים fire__ember_bed_T089 – פס אפור אחיד ורחב סביב
#   הפחם, כשלולית או כטבעת צבועה, ולא כאפר שנתפזר בשולי הגחלים.
#   הסיבה: ב-v279 גורם האפר בשוליים = 0.35×(1-שוליים), בלי שום רעש, ומסכת השוליים (0.40→0.72 מ') רחבה.
#   התיקון: חומר חדש ember_bed_v280 (עותק של ember_bed_v279; הקודמים נשארים בקובץ, לא נמחקו):
#   (א) השוליים צרים יותר: מסכת השוליים 0.50→0.74 מ' מן המרכז.
#   (ב) האפר בשוליים נשבר ברעש: 0.35×(1-שוליים) מוכפל ב-Noise (קנה 6, פרט 6) שממופה 0.40–0.62 → 0.30–1.00 –
#       כתמי אפר וביניהם פחם כהה, ולא טבעת אחידה.
#   (ג) הזוהר בלב המשכב חזק מעט: עוצמת הפליטה 2.2 → 2.6 (בשוליים הזוהר עדיין כבה במסכה של v279).
#   המקור לגחלים שנתאכלו: תמיד א,ד; רמב"ם תמידין ומוספין ב,יב. מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז.
#   הגוון, הסדקים והשוליים – הנחת מודל חזותית.
#   הקודקודים והפאות לא משתנים (assert).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v280' and not test: print('already v280'); sys.exit(0)
assert sc.get('model_version') == 'v279', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert me.users == 1 and len(ob.material_slots) == 1
assert ob.material_slots[0].material.name == 'ember_bed_v279'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v279']
m = D.materials.get('ember_bed_v280') or src.copy()
m.name = 'ember_bed_v280'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes; L = nt.links
def node(name, kind):
    n = N.get(name) or N.new(kind); n.name = name; return n

# (א) שוליים צרים
edge = N['v279_edge']
edge.inputs['From Min'].default_value = 0.50; edge.inputs['From Max'].default_value = 0.74

# (ב) אפר שבור בשוליים
rn = node('v280_rim_noise', 'ShaderNodeTexNoise')
rn.inputs['Scale'].default_value = 6.0; rn.inputs['Detail'].default_value = 6.0
rn.inputs['Roughness'].default_value = 0.6
L.new(N['v276_coord'].outputs['Object'], rn.inputs['Vector'])
rr = node('v280_rim_break', 'ShaderNodeMapRange'); rr.clamp = True
rr.inputs['From Min'].default_value = 0.40; rr.inputs['From Max'].default_value = 0.62
rr.inputs['To Min'].default_value = 0.30; rr.inputs['To Max'].default_value = 1.0
L.new(rn.outputs['Fac'], rr.inputs['Value'])
mul = node('v280_rim_mul', 'ShaderNodeMath'); mul.operation = 'MULTIPLY'
L.new(N['v279_rim'].outputs['Value'], mul.inputs[0]); L.new(rr.outputs['Result'], mul.inputs[1])
L.new(mul.outputs['Value'], N['v279_ash_rim'].inputs[1])

# (ג) זוהר הלב
N['Principled BSDF'].inputs['Emission Strength'].default_value = 2.6
m['v280'] = 'משכב גחלים: שוליים צרים, אפר שבור ברעש, זוהר הלב 2.6 (ממצא 113; מראה בלבד)'

ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v280'] = 'משכב הגחלים בחומר ember_bed_v280 (שוליים צרים ואפר שבור; מראה בלבד)'

if not test:
    sc['model_version'] = 'v280'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v280 ok', outp)
