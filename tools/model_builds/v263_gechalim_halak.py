# v263 – סבב הענן 27.12.2026 15:34. מראה בלבד: שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v263_gechalim_halak.py work/model.blend [--test] [--emit X] [--out X.blend]
#
# ממצא 95 (ענן 27.12 10:35, V257a): משכב הגחלים במזבח (fire__ember_bed_T089) נראה בצהריים כחול-אפר בהיר ושטוח, בלי זוהר
# בסדקים, ובאמצעו מעוין כהה. בדיקה ב-bpy: 80 פאות, 0 מהן בהצללה חלקה (המעוין הוא פאה בהצללה שטוחה); Specular IOR Level 0.5
# על בסיס כמעט שחור (0.06) – הברק מחזיר את השמיים הכחולים, ולכן המשכב נראה כחלחל ובהיר; פליטה 1.0 בסדקים חלשה מול שמש הצהריים.
# התיקון: (א) הצללה חלקה לכל פאות המשכב (use_smooth בלבד, הקודקודים לא זזים); (ב) Specular IOR Level 0.5 -> 0.15 (פחם ואפר
# אינם מבריקים); (ג) פליטה בסדקים 1.0 -> ‏EMIT (ברירת מחדל 1.6, אחרי A/B מקומי). צבע הבסיס ורמפת הסדקים של v257 נשארים.
# מקור לגחלים ולמקום המערכה, ללא שינוי: תמיד א,ד ("ופנה את הגחלים הילך והילך"); ב,ד; רמב"ם תמידין ומוספין ב,ו–ח, יב.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
EMIT = float(args[args.index('--emit') + 1]) if '--emit' in args else 1.6
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v263' and not test: print('already v263'); sys.exit(0)
assert sc.get('model_version') == 'v262', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert len(me.polygons) == 80 and ob.material_slots[0].material.name == 'ember_bed_T089'
assert me.users == 1, me.users
co0 = [tuple(v.co) for v in me.vertices]
for p in me.polygons: p.use_smooth = True
assert [tuple(v.co) for v in me.vertices] == co0
m = D.materials['ember_bed_T089']
bs = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
assert round(bs.inputs['Emission Strength'].default_value, 2) == 1.0
assert round(bs.inputs['Specular IOR Level'].default_value, 2) == 0.5
bs.inputs['Specular IOR Level'].default_value = 0.15
bs.inputs['Emission Strength'].default_value = EMIT
m['v263'] = 'ממצא 95: הצללה חלקה למשכב, Specular IOR Level 0.5 -> 0.15, פליטה בסדקים 1.0 -> %.2g' % EMIT
ob['v263'] = 'use_smooth לכל 80 הפאות (המעוין הכהה); הקודקודים לא זזו'

if not test:
    sc['model_version'] = 'v263'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v263 ok', outp, EMIT)
