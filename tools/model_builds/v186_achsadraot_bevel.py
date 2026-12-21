# v186 – סבב הענן 21.12.2026 09:35. מראה בלבד: שום קודקוד ושום מידה לא השתנו.
#   מודיפייר Bevel (לא מוחל) על achsadraot_v65 – קצוות הזיזים המדורגים וקרני הגג מעוגלים מעט, כמו אבן מסותתת.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v186_achsadraot_bevel.py work/model.blend [--test] [--out X.blend] [--w 0.06] [--seg 2]
#
# ממצא בעין (TP30, ושוב ב-TP30c על v185, ריצה 50745419967): גג האכסדרה במערב וזיזיו המדורגים נראים כקוביות לגו –
#   קצוות חדים לגמרי (קופסאות בלי שום שבירה), בלי מעבר אור על הפינות.
# המידה: גובה האכסדרה (ראש בגובה z 25, הזיז הנמוך מעל כהן של 3.5 אמות עם אבוקה) הוא M160 – מידת מודל בלי מקור
#   (data/measures.json; measure_guard). לכן הגובה לא שונה: שינוי מידה קיימת רק באישור מיכאל, ואין מקור לגובה אחר.
#   הצורה כרמב"ם (בית הבחירה א,ט; תמיד כח: "אכסדראות של בנין" – גוף בולט מן הכותל, בלי עמודים ובלי עץ).
# התיקון: Bevel ברוחב W (ברירת מחדל 0.06 אמה, כ-3 ס"מ), SEG מקטעים, לפי זווית 30°, עם Harden Normals.
#   Bevel רק מקצץ פינות – תיבת הגבול וכל הקודקודים המקוריים נשארים, ולכן כל בדיקות measure_guard על העצם לא משתנות.
import bpy, sys, math

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(k, d): return float(args[args.index(k) + 1]) if k in args else d
W, SEG = arg('--w', 0.06), int(arg('--seg', 2))
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v186' and not test: print('already v186'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v185', sc.get('model_version')
a = D.objects['achsadraot_v65']
assert a.get('measure_id') == 'M160'
nv = len(a.data.vertices)
m = a.modifiers.get('v186_bevel') or a.modifiers.new('v186_bevel', 'BEVEL')
m.width = W; m.segments = SEG; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(30)
m.harden_normals = True; m.miter_outer = 'MITER_ARC'; m.use_clamp_overlap = True
assert len(a.data.vertices) == nv
a['v186'] = 'Bevel %.3f אמה, %d מקטעים (ממצא TP30: זיזי לגו); מראה בלבד, M160 לא שונה' % (W, SEG)
if not test: sc['model_version'] = 'v186'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v186 ok', outp, W, SEG)
