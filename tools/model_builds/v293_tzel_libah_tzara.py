# v293 – סבב הענן 28.12.2026 22:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v293_tzel_libah_tzara.py work/model.blend [--test] [--out X.blend]
#        [--c0 0.20] [--c1 0.28]
#
# ממצא 128 (בעין ב-V292a, ריצה 52370586808; גם הערה 3 של בודק v292): מתחת לשפה הקדמית של טבעת האפר פס צל כהה, כמו מדף.
#   האבחון (רינדור מקומי 640x360/16, אותה מצלמה ושמש az ‎-70 el 17): כשהמשכב אינו מטיל צל כלל, הפס נעלם – הסיבה היא הצל,
#   לא גובה הרשת (קודקודי השפה כ-5 מ"מ מעל הגג). מסכת הליבה של v291 (v291_core, ‎0.42→0.52 על v289_rad) רחבה מדי:
#   החלק החיצוני של התל, שכבר יורד אל השפה, מטיל צל ארוך בשמש נמוכה אל הגג שמתחת לשפה השקופה.
#   התיקון, בחומר חדש ember_bed_v293 (עותק של ember_bed_v292; הקודמים נשארים, עם fake user):
#   מסכת הליבה לקרני צל מוצרת ל-c0→c1 (ברירת מחדל ‎0.20→0.28). במבחן: ב-‎0.30→0.38 נשאר שריד קטן, ב-‎0.20→0.28 הפס נעלם,
#   והתל עדיין נוגע בגג במבט מלמעלה (V292b). לקרני המצלמה השקיפות לא משתנה. Alpha עדיין <- v291_alpha_out (ember_edge_check).
#   הקודקודים והפאות לא משתנים (assert).
#   מקורות: משנה תמיד א,ד – "המאכלות הפנימיות"; רמב"ם תמידין ומוספין ב,יב – "הגחלים שנתאכלו בלב האש";
#   מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז. צל המשכב – הנחת מודל חזותית.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
C0 = arg('--c0', 0.20); C1 = arg('--c1', 0.28)
assert 0 < C0 < C1 < 0.52
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v293' and not test: print('already v293'); sys.exit(0)
assert sc.get('model_version') == 'v292', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert len(ob.material_slots) == 1 and ob.material_slots[0].material.name == 'ember_bed_v292'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v292']
m = D.materials.get('ember_bed_v293') or src.copy()
m.name = 'ember_bed_v293'
src.use_fake_user = True
N = m.node_tree.nodes
bsdf = N['Principled BSDF']
assert bsdf.inputs['Alpha'].links[0].from_node.name == 'v291_alpha_out'
core = N['v291_core']
old = (core.inputs['From Min'].default_value, core.inputs['From Max'].default_value)
core.inputs['From Min'].default_value = C0
core.inputs['From Max'].default_value = C1
assert ob.visible_shadow

m['v293'] = f'מסכת ליבה לקרני צל {old[0]:.2f}→{old[1]:.2f} ← {C0}→{C1} (ממצא 128; מראה בלבד)'
ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v293'] = 'משכב הגחלים בחומר ember_bed_v293 (צל מן הליבה בלבד, בלי פס צל מתחת לשפה; מראה בלבד)'

if not test:
    sc['model_version'] = 'v293'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v293 ok', outp, old, C0, C1)
