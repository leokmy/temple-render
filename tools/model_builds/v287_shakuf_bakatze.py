# v287 – סבב הענן 28.12.2026 15:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v287_shakuf_bakatze.py work/model.blend [--test] [--out X.blend]
#        [--amin 0.0] [--ka 0.2] [--dist 1.5] [--lo 0.16] [--hi 0.40] [--af0 0.54] [--af1 0.66]
#
# ממצא 120 (בעין ב-V286a/b, ריצה 52297079948; הערות הבודק 1–2 ב-data/checker_2026-12-28_v286_gargir.md):
#   סינר האפר בשולי משכב הגחלים fire__ember_bed_T089 עדיין לבן בעיקרו, בהיר מן הרצפה;
#   וב-V286b קו אלכסוני ישר למדי בקצה השמאלי של הסינר (בערך 480,345–530,305).
#   הסיבה: השקיפות v281_alpha יורדת רק עד 0.1 (1−0.9×דעיכה) – בקצה נשארת שכבה חלבית;
#   וקצה השקיפות (v283_alpha_fade) נשען על v279_rad בלבד, בלי רעש, ולכן קו המתאר שלו חלק וישר.
#   התיקון: חומר חדש ember_bed_v287 (עותק של ember_bed_v286; הקודמים נשארים בקובץ, לא נמחקו):
#   (א) v281_alpha: ‏1−(1−amin)×דעיכה – השקיפות יורדת עד amin (ברירת מחדל 0) בקצה.
#   (ב) רדיוס שקיפות רועש v287_arad = v279_rad + (v280_rim_noise − 0.5)·ka, אל v283_alpha_fade –
#       הקצה נשבר בלשונות, בעדינות (ka קטן מ-0.24 של הצבע, כדי לא להחזיר את קו המתאר של ממצא 117).
#   (ג) עיוות (Distortion) ברעש הקצה v280_rim_noise (הערת הבודק 1) – אופציונלי, dist.
#   (ד) רמפת האפר v286_ash_ramp: lo–hi (הערת הבודק 2 – אפור-לבן כהה מעט יותר).
#   (ה) עקומת השקיפות v283_alpha_fade: af0→af1 (היתה 0.54→0.66) – רוחב הסינר.
#   הערכים נבחרו ב-A/B מקומי 640x360/16 על V286a/b מתוך ארבע: A (רק שקיפות 0 ורעש ka 0.16) – כמעט אין שינוי, הסינר לבן;
#   B (ka 0.2, עיוות 1.5, אפר 0.28–0.60) – מעט אפור יותר, עדיין הילה לבנה; D (אפר 0.22–0.48, שקיפות 0.46–0.60) – צר אך שוליים לבנים;
#   C (ka 0.2, עיוות 1.5, אפר 0.16–0.40) – נבחר: טבעת אפר אפורה עם קצה שבור, לא לבנה מן הרצפה. פרמטרים חזותיים, לא מידה.
#   מקורות: משנה תמיד א,ד – "המאכלות הפנימיות"; רמב"ם תמידין ומוספין ב,יב – "הגחלים שנתאכלו בלב האש";
#   מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז. גוון האפר וצורת קצהו – הנחת מודל חזותית.
#   הקודקודים והפאות לא משתנים (assert).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
AMIN = arg('--amin', 0.0); KA = arg('--ka', 0.2); DIST = arg('--dist', 1.5); LO = arg('--lo', 0.16); HI = arg('--hi', 0.40)
AF0 = arg('--af0', 0.54); AF1 = arg('--af1', 0.66)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v287' and not test: print('already v287'); sys.exit(0)
assert sc.get('model_version') == 'v286', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert me.users == 1 and len(ob.material_slots) == 1
assert ob.material_slots[0].material.name == 'ember_bed_v286'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v286']
m = D.materials.get('ember_bed_v287') or src.copy()
m.name = 'ember_bed_v287'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes; L = nt.links
al = N['v281_alpha']; af = N['v283_alpha_fade']; rad = N['v279_rad']; rn = N['v280_rim_noise']; ramp = N['v286_ash_ramp']
assert al.operation == 'MULTIPLY_ADD'

# (א) שקיפות עד amin
al.inputs[1].default_value = -(1.0 - AMIN)
al.inputs[2].default_value = 1.0

# (ב) רדיוס שקיפות רועש
off = N.get('v287_alpha_off') or N.new('ShaderNodeMath'); off.name = 'v287_alpha_off'
off.operation = 'MULTIPLY_ADD'; off.inputs[1].default_value = KA; off.inputs[2].default_value = -KA / 2
L.new(rn.outputs['Fac'], off.inputs[0])
ar = N.get('v287_arad') or N.new('ShaderNodeMath'); ar.name = 'v287_arad'; ar.operation = 'ADD'
L.new(rad.outputs['Value'], ar.inputs[0]); L.new(off.outputs['Value'], ar.inputs[1])
L.new(ar.outputs['Value'], af.inputs['Value'])
af.inputs['From Min'].default_value = AF0; af.inputs['From Max'].default_value = AF1

# (ג) עיוות ברעש הקצה
rn.inputs['Distortion'].default_value = DIST

# (ד) רמפת האפר
e = ramp.color_ramp.elements
e[0].color = (LO, LO * 0.97, LO * 0.92, 1)
e[1].color = (HI, HI * 0.98, HI * 0.94, 1)

m['v287'] = f'משכב גחלים: שקיפות עד {AMIN} בקצה, רדיוס שקיפות רועש (ka {KA}), עיוות {DIST}, אפר {LO}–{HI}, שקיפות {AF0}–{AF1} (ממצא 120; מראה בלבד)'

ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v287'] = 'משכב הגחלים בחומר ember_bed_v287 (קצה שקוף לגמרי ושבור; מראה בלבד)'

if not test:
    sc['model_version'] = 'v287'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v287 ok', outp, AMIN, KA, DIST, LO, HI, AF0, AF1)
