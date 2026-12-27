# v258 – סבב הענן 27.12.2026 11:35. מראה בלבד בתפוח: לא משתנים מקום, גובה מרבי, תיבה (קצות הערמה), חומר או טבעת הבסיס (z=0).
# הממצא (ממצא 63, בעין, V257b_tapuach_karov / V257b_tapuach_tzafon, ריצה 52089090014): במערב הבוהן של v221 רכה, אבל בדרום
#   ובצפון קו המגע עם הגג עדיין נראה כשפת כרית – כתף קמורה ואחריה דופן תלולה עד הגג.
# הסיבה (במספרים, רשת tapuach_ash_mound לפני Subsurf): בדרום r1.6 0.55, r1.9 0.45, r2.1 0.09, r2.2 0 – ירידה של כ-0.36 אמה
#   ב-0.2 אמה (כ-61°) מיד לפני הבסיס, ומעליה "שולחן" כמעט שטוח. v221 הנמיך רק את הטבעות r1.8–2.2.
# התיקון: פרופיל יעד קעור לשוליים, Zt(r)=h1*((2.2-r)/0.8)^1.6 בין r1.4 ל-2.2 (h1 – הגובה המרבי של הערמה ב-r1.2–1.6 בטווח
#   ±25°), והקודקוד יורד אל min(z, Zt) – אף קודקוד לא עולה. המשקל לפי המרחק האופקי מן הגזרים (fire__logs_T084): 0 עד 0.30,
#   מלא מ-0.60. כך מגע ראשי הגזרים (תמיד ב,ד) נשמר: בגזרה ±60° ממזרח רק שלושה קודקודים רחוקים מן הגזרים ירדו (עד 0.086; בודק 27.12). קודקודים מתחת ל-0.03 לא זזים, ואף קודקוד לא
#   יורד מתחת ל-0.03 (T-413: פאות כמעט מישוריות עם הגג).
# מקור: "החלו מעלין באפר על גבי התפוח" (תמיד ב,ב); "ומעלין אותו ערמה על גבי התפוח" (רמב"ם תמידין ומוספין ב,יג).
#   צורת הערמה – החלטת עיצוב (M073).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v258_bohen_tapuach_saviv.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os, math
from mathutils import Vector, kdtree
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
R0, R1, P = 1.4, 2.2, 1.6
D0, D1 = 0.30, 0.60
ZMIN = 0.03
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v258' and not test: print('already v258'); sys.exit(0)
assert sc.get('model_version') == 'v257', sc.get('model_version')
o = bpy.data.objects['tapuach_ash_mound']; me = o.data; M = o.matrix_world
zmax0 = max(v.co.z for v in me.vertices)
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; box0 = (min(xs), max(xs), min(ys), max(ys))
base0 = sorted((round(v.co.x, 6), round(v.co.y, 6)) for v in me.vertices if v.co.z <= 1e-4)
c = M.translation
dg = bpy.context.evaluated_depsgraph_get()
L = bpy.data.objects['fire__logs_T084']; Le = L.evaluated_get(dg); lm = Le.to_mesh(); LM = L.matrix_world
pts = [LM @ v.co for v in lm.vertices]; pts = [p for p in pts if abs(p.x - c.x) < 4 and abs(p.y - c.y) < 4]
Le.to_mesh_clear()
assert len(pts) > 100, len(pts)
kd = kdtree.KDTree(len(pts))
for i, p in enumerate(pts): kd.insert(Vector((p.x, p.y, 0)), i)
kd.balance()
def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
# h1 לפי זווית: הגובה המרבי של קודקודי הרצועה r1.2–1.6 בטווח ±25° (הרשת דלילה)
band = [(math.atan2(v.co.y, v.co.x), v.co.z) for v in me.vertices if 1.2 <= math.hypot(v.co.x, v.co.y) <= 1.6]
assert len(band) >= 8, len(band)
def h1(a):
    return max((z for b, z in band if abs((b - a + math.pi) % (2 * math.pi) - math.pi) <= math.radians(25)), default=0.0)
n = 0; drop = 0.0
for v in me.vertices:
    if v.co.z < ZMIN: continue
    r = math.hypot(v.co.x, v.co.y)
    if not (R0 < r < R1): continue
    w0 = M @ v.co; _, _, dist = kd.find(Vector((w0.x, w0.y, 0)))
    w = smooth((dist - D0) / (D1 - D0))
    if w <= 0: continue
    h = h1(math.atan2(v.co.y, v.co.x))
    if h <= 0: continue
    zt = max(ZMIN, h * ((R1 - r) / (R1 - R0)) ** P)
    if zt >= v.co.z: continue
    znew = v.co.z * (1 - w) + zt * w
    drop = max(drop, v.co.z - znew); v.co.z = znew; n += 1
me.update()
assert n >= 10, n
assert abs(max(v.co.z for v in me.vertices) - zmax0) < 1e-6
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
assert (min(xs), max(xs), min(ys), max(ys)) == box0
assert sorted((round(v.co.x, 6), round(v.co.y, 6)) for v in me.vertices if v.co.z <= 1e-4) == base0
print('lowered', n, 'max drop %.3f' % drop)
o['v258'] = 'בוהן קעורה סביב התפוח (פרופיל ((2.2-r)/0.8)^1.6 מ-r1.4), בלי תחום מגע הגזרים – בלי שפת כרית בדרום ובצפון; מראה בלבד (תמיד ב,ב)'
if not test:
    sc['model_version'] = 'v258'
    sc['v258_note'] = 'tapuach_ash_mound: concave foot profile r1.4-2.2 (exp 1.6) where >0.6 from fire__logs_T084 (fade from 0.3); base ring, box, max height and log contact untouched. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v258', outp)
