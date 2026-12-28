# v284 – סבב הענן 28.12.2026 12:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v284_bli_kav_katze.py work/model.blend [--test] [--out X.blend]
#
# ממצא 117 (בעין ב-V283b, ריצה 52277554772): אחרי v283 ההילה האפורה נעלמה, אבל במבט הנמוך נראה קו מתאר כהה ודק
#   בשולי סינר האפר של משכב הגחלים fire__ember_bed_T089, כמו מדבקה.
#   הסיבה: עקומת השקיפות v283_alpha_fade (0.64→0.72 על v279_rad) מאוחרת מדי – בחלק מן הקצה הרשת נגמרת לפני
#   שהאפר שקוף, וקצה הרשת האטום נראה כקו.
#   התיקון: חומר חדש ember_bed_v284 (עותק של ember_bed_v283; הקודמים נשארים בקובץ, לא נמחקו):
#   v283_alpha_fade ‏0.64→0.72 ← 0.54→0.66. נבחר ב-A/B מקומי 640x360/16 על V283b מתוך שלוש אפשרויות
#   (0.64–0.72 – הקו נשאר; 0.54–0.66 – אין קו; 0.54–0.66 עם אפר 0.68 – אפור יותר). פרמטר חזותי, לא מידה.
#   מקורות: משנה תמיד א,ד – "המאכלות הפנימיות"; רמב"ם תמידין ומוספין ב,יב – "הגחלים שנתאכלו בלב האש";
#   מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז. האפר הבהיר בקצה – הנחת מודל חזותית.
#   הקודקודים והפאות לא משתנים (assert).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v284' and not test: print('already v284'); sys.exit(0)
assert sc.get('model_version') == 'v283', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert me.users == 1 and len(ob.material_slots) == 1
assert ob.material_slots[0].material.name == 'ember_bed_v283'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v283']
m = D.materials.get('ember_bed_v284') or src.copy()
m.name = 'ember_bed_v284'
src.use_fake_user = True
af = m.node_tree.nodes['v283_alpha_fade']
af.inputs['From Min'].default_value = 0.54
af.inputs['From Max'].default_value = 0.66
m['v284'] = 'משכב גחלים: שקיפות הקצה 0.54–0.66, בלי קו מתאר (ממצא 117; מראה בלבד)'

ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v284'] = 'משכב הגחלים בחומר ember_bed_v284 (שקיפות קצה מוקדמת; מראה בלבד)'

if not test:
    sc['model_version'] = 'v284'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v284 ok', outp)
