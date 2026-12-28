# v285 – סבב הענן 28.12.2026 13:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v285_aefer_bekhetamim.py work/model.blend [--test] [--out X.blend]
#        [--k 0.24] [--c0 0.38] [--c1 0.54]
#
# ממצא 118 (בעין ב-V284a, ריצה 52279546572; הערת הבודק 1 ו-2 ב-data/checker_2026-12-28_v283_v284_katze.md):
#   המעבר מן הגחלים הכהים אל האפר הבהיר בשולי משכב הגחלים fire__ember_bed_T089 חד ורציף, כמו אי גזור,
#   ובתחתיתו טבעת חומה מרוחה.
#   הסיבה: עקומת הצבע v283_color_fade נשענת על v279_rad בלבד (רדיוס עם תנודה רכה בקנה מידה גדול), ולכן קו
#   הצבע עגול וחלק; והשקיפות (0.54) מתחילה לפני שהצבע מלא (0.62) – גחלים כהים שקופים למחצה על הרצפה הבהירה
#   הם הטבעת החומה.
#   התיקון: חומר חדש ember_bed_v285 (עותק של ember_bed_v284; הקודמים נשארים בקובץ, לא נמחקו):
#   (א) קו הצבע נשבר ברעש: v285_rad = v279_rad + (v280_rim_noise − 0.5)·k, והוא נכנס ל-v283_color_fade במקום v279_rad –
#       האפר נכנס לשולי הגחלים בכתמים ובלשונות. השקיפות נשארת על v279_rad (0.54–0.66), כדי שלא יחזור קו המתאר (ממצא 117).
#   (ב) עקומת הצבע הוקדמה (0.45→0.62 ← c0→c1), כך שהאפר מלא בצבע לפני שהשקיפות מתחילה (הערת הבודק 2).
#   הערכים (k=0.24, צבע 0.38–0.54) נבחרו ב-A/B מקומי 640x360/16 על V284a מתוך שתיים (k=0.16 עם 0.40–0.56 – לשונות מעטות; k=0.24 – כתמים ולשונות טבעיים). פרמטרים חזותיים, לא מידה.
#   מקורות: משנה תמיד א,ד – "המאכלות הפנימיות"; רמב"ם תמידין ומוספין ב,יב – "הגחלים שנתאכלו בלב האש";
#   מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז. האפר הבהיר בקצה – הנחת מודל חזותית.
#   הקודקודים והפאות לא משתנים (assert).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
K = arg('--k', 0.24); C0 = arg('--c0', 0.38); C1 = arg('--c1', 0.54)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v285' and not test: print('already v285'); sys.exit(0)
assert sc.get('model_version') == 'v284', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert me.users == 1 and len(ob.material_slots) == 1
assert ob.material_slots[0].material.name == 'ember_bed_v284'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v284']
m = D.materials.get('ember_bed_v285') or src.copy()
m.name = 'ember_bed_v285'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes
rad = N['v279_rad']; noise = N['v280_rim_noise']; cf = N['v283_color_fade']
for l in list(nt.links):
    if l.to_node == cf and l.to_socket.name == 'Value':
        nt.links.remove(l)
off = N.get('v285_noise_off') or N.new('ShaderNodeMath'); off.name = 'v285_noise_off'
off.operation = 'MULTIPLY_ADD'
off.inputs[1].default_value = K; off.inputs[2].default_value = -0.5 * K
nt.links.new(noise.outputs['Fac'], off.inputs[0])
r2 = N.get('v285_rad') or N.new('ShaderNodeMath'); r2.name = 'v285_rad'
r2.operation = 'ADD'
nt.links.new(rad.outputs['Value'], r2.inputs[0]); nt.links.new(off.outputs['Value'], r2.inputs[1])
nt.links.new(r2.outputs['Value'], cf.inputs['Value'])
cf.inputs['From Min'].default_value = C0
cf.inputs['From Max'].default_value = C1
m['v285'] = f'משכב גחלים: קו הצבע של האפר נשבר ברעש (k={K}), עקומת הצבע {C0}–{C1} לפני השקיפות (ממצא 118; מראה בלבד)'

ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v285'] = 'משכב הגחלים בחומר ember_bed_v285 (אפר בכתמים בשולי הגחלים; מראה בלבד)'

if not test:
    sc['model_version'] = 'v285'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v285 ok', outp, K, C0, C1)
