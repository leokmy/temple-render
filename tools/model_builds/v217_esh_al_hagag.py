# v217 – סבב הענן 24.12.2026 09:34. מראה בלבד: כל מה שעל המערכה יורד חצי אמה אל גג המזבח האמיתי.
# הממצא (בעין, V216a_tapuach_karov, 1280x720/64, ריצה 51531393414): התפוח נראה צף, וצל רחב וחד מתחתיו – גם אחרי v214–v216.
# הסיבה: גג המזבח (mizbeach__…, ראש הגוף העליון) ב-z 24.833 – 53 טפחים כגובה הכבש (רמב"ם בית הבחירה ב,יג; measure_guard
#   "altar top = kevesh top"), והכהן על הגג (kohen_09_altar_top_walkway) עומד שם. אבל התפוח, הגזרים, הגחלים, נפחי האש,
#   עמוד העשן ואורות האש נשארו מן הגובה הישן (25.333) – 0.5 אמה באוויר. בשמש של 60° הרווח הזה הוא הצל הגדול מתחת לשפת התפוח.
#   (ray_cast מלמעלה 3 אמות מן התפוח פוגע בגג ב-24.833.) לכן v214–v216 טיפלו בצורת השפה ולא בסיבה.
# התיקון: הזזה של כל העצמים האלה ב-‎-0.5 בציר z בלבד. x,y, הצורה והחומרים לא משתנים, והיחס ביניהם נשמר (מגע הגזרים בתפוח, תמיד ב,ד).
#   המידות ההלכתיות (גובה המזבח, הקרנות, הכבש) לא נוגעות. מקום התפוח באמצע המזבח – תמיד ב,ב.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v217_esh_al_hagag.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v217' and not test: print('already v217'); sys.exit(0)
assert sc.get('model_version') == 'v216', sc.get('model_version')
def zmin(o): return min((o.matrix_world @ Vector(c)).z for c in o.bound_box)
roof = max((bpy.data.objects['mizbeach__m_ffffff_0.00_1.00_tex'].matrix_world @ Vector(c)).z for c in bpy.data.objects['mizbeach__m_ffffff_0.00_1.00_tex'].bound_box)
tap = bpy.data.objects['tapuach_ash_mound']
DZ = round(zmin(tap) - roof, 4)
assert 0.45 < DZ < 0.55, DZ
NAMES = ['tapuach_ash_mound', 'fire__ember_bed_T089', 'fire__volume_T104_gedolah', 'fire__volume_T104_ketoret', 'fire__volume_T104_kiyum',
         'fire__logs_T084', 'fire__logs_T089_kiyum', 'fire__flames_T081', 'smoke_column_T104', 'L_altar_fire', 'L_kiyum_fire']
for n in NAMES:
    o = bpy.data.objects[n]
    assert o.parent is None, n
    o.location.z -= DZ
    o['v217'] = 'ירד %.3f אמה אל גג המזבח (z %.3f); מראה בלבד' % (DZ, roof)
bpy.context.view_layer.update()
assert abs(zmin(tap) - roof) < 1e-3, zmin(tap)
print('lowered', len(NAMES), 'by', DZ, 'roof', roof)
if not test:
    sc['model_version'] = 'v217'
    sc['v217_note'] = 'altar fire set (tapuach, logs, embers, fire volumes, smoke, fire lights) lowered %.3f onto the real altar roof z %.3f; it floated since the roof was set to 53 tefachim. Look only.' % (DZ, roof)
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v217', outp)
