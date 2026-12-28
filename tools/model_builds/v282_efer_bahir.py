# v282 – סבב הענן 28.12.2026 11:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v282_efer_bahir.py work/model.blend [--test] [--out X.blend]
#
# ממצא 115 (בעין ב-V281a/b, ריצה 52258716240; הערת הבודק 1 של v281): הקצה הדועך של משכב הגחלים fire__ember_bed_T089
#   נראה כהילה אפורה-כהה מטושטשת, כמו פיח, ולא כאפר בהיר.
#   הסיבה: האפר בקצה (0.56,0.54,0.51) כהה בהרבה מן הסיד שעל הגג, והוא מעורב רק עד 85%.
#   התיקון: חומר חדש ember_bed_v282 (עותק של ember_bed_v281; הקודמים נשארים בקובץ, לא נמחקו):
#   (א) גוון אפר הקצה 0.56→0.74 (חם מעט: 0.74,0.72,0.68).
#   (ב) מקדם הערבוב בקצה v281_fade_k ‏0.85→1.0 – בקצה עצמו הצבע אפר בלבד, בלי שארית פחם.
#   הדעיכה מחושבת על הרדיוס המעוות של v279 (v279_rad), ‏0.58→0.72 – פרמטר חזותי, לא מידה (הערת הבודק 3 של v281).
#   מקורות (כל לשון למקורה, הערת הבודק 2 של v281): משנה תמיד א,ד – "המאכלות הפנימיות";
#   רמב"ם תמידין ומוספין ב,יב – "הגחלים שנתאכלו בלב האש"; מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז.
#   המקורות מעידים על הגחלים הפנימיות; האפר הבהיר בקצה הוא הנחת מודל חזותית.
#   הקודקודים והפאות לא משתנים (assert).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v282' and not test: print('already v282'); sys.exit(0)
assert sc.get('model_version') == 'v281', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert me.users == 1 and len(ob.material_slots) == 1
assert ob.material_slots[0].material.name == 'ember_bed_v281'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v281']
m = D.materials.get('ember_bed_v282') or src.copy()
m.name = 'ember_bed_v282'
src.use_fake_user = True
N = m.node_tree.nodes
N['v281_edge_ash'].inputs['B'].default_value = (0.74, 0.72, 0.68, 1.0)
N['v281_fade_k'].inputs[1].default_value = 1.0
m['v282'] = 'משכב גחלים: אפר הקצה בהיר (0.74) ומלא בקצה (מקדם 1.0) (ממצא 115; מראה בלבד)'

ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v282'] = 'משכב הגחלים בחומר ember_bed_v282 (אפר קצה בהיר; מראה בלבד)'

if not test:
    sc['model_version'] = 'v282'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v282 ok', outp)
