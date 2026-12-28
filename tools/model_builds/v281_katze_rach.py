# v281 – סבב הענן 28.12.2026 10:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v281_katze_rach.py work/model.blend [--test] [--out X.blend]
#
# ממצא 114 (בעין ב-V280b, ריצה 52250159588; הערת הבודק 1 של v280): במבט נמוך קו מתאר כהה ודק סביב כל משכב הגחלים
#   fire__ember_bed_T089, כאילו הוא משטח מודבק על הגג הלבן; והזוהר כמעט לא ניכר מן הצד.
#   הסיבה: בקצה (רדיוס > 0.74 מ') גורם האפר מוגבל ל-0.35×רעש, ולכן הצבע שם קרוב לפחם (כ-0.1) – פס כהה מול הסיד.
#   התיקון: חומר חדש ember_bed_v281 (עותק של ember_bed_v280; הקודמים נשארים בקובץ, לא נמחקו):
#   (א) רצועת דעיכה בקצה: Map Range (Smoother Step) על הרדיוס המעוות של v279, ‏0.58→0.72 מ' → 0→1.
#       הצבע מתערבב שם עם אפר בהיר (0.56,0.54,0.51) עד 85%, כך שהקצה עובר מפחם לאפר ולא לקו כהה.
#   (ב) שקיפות בקצה: Alpha = 1 − 0.9×דעיכה – הגג מבצבץ מבעד לאפר הדק, והקצה נמס בו.
#   (ג) הזוהר באיים: עוצמת הפליטה 2.6 → 3.4 (בשוליים הוא עדיין כבה במסכה של v279).
#   המקור לגחלים שנתאכלו: תמיד א,ד; רמב"ם תמידין ומוספין ב,יב. מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז.
#   הגוון, השקיפות והדעיכה – הנחת מודל חזותית.
#   הקודקודים והפאות לא משתנים (assert).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v281' and not test: print('already v281'); sys.exit(0)
assert sc.get('model_version') == 'v280', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert me.users == 1 and len(ob.material_slots) == 1
assert ob.material_slots[0].material.name == 'ember_bed_v280'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v280']
m = D.materials.get('ember_bed_v281') or src.copy()
m.name = 'ember_bed_v281'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes; L = nt.links
def node(name, kind):
    n = N.get(name) or N.new(kind); n.name = name; return n
P = N['Principled BSDF']

# (א) רצועת דעיכה
fade = node('v281_fade', 'ShaderNodeMapRange'); fade.clamp = True
fade.interpolation_type = 'SMOOTHERSTEP'
fade.inputs['From Min'].default_value = 0.58; fade.inputs['From Max'].default_value = 0.72
fade.inputs['To Min'].default_value = 0.0; fade.inputs['To Max'].default_value = 1.0
L.new(N['v279_rad'].outputs['Value'], fade.inputs['Value'])
fk = node('v281_fade_k', 'ShaderNodeMath'); fk.operation = 'MULTIPLY'
fk.inputs[1].default_value = 0.85
L.new(fade.outputs['Result'], fk.inputs[0])
mix = node('v281_edge_ash', 'ShaderNodeMix'); mix.data_type = 'RGBA'
mix.inputs['B'].default_value = (0.56, 0.54, 0.51, 1.0)
L.new(fk.outputs['Value'], mix.inputs['Factor'])
L.new(N['v276_base'].outputs['Result'], mix.inputs['A'])
L.new(mix.outputs['Result'], P.inputs['Base Color'])

# (ב) שקיפות בקצה
al = node('v281_alpha', 'ShaderNodeMath'); al.operation = 'MULTIPLY_ADD'
al.inputs[1].default_value = -0.9; al.inputs[2].default_value = 1.0
L.new(fade.outputs['Result'], al.inputs[0])
L.new(al.outputs['Value'], P.inputs['Alpha'])

# (ג) זוהר האיים
P.inputs['Emission Strength'].default_value = 3.4
m['v281'] = 'משכב גחלים: קצה דועך לאפר בהיר ושקוף (0.58–0.72 מטר), זוהר 3.4 (ממצא 114; מראה בלבד)'

ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v281'] = 'משכב הגחלים בחומר ember_bed_v281 (קצה דועך ושקוף; מראה בלבד)'

if not test:
    sc['model_version'] = 'v281'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v281 ok', outp)
