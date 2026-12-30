# v331 – סבב הענן 30.12.2026 16:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום קודקוד ושום עצם לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v331_efer_gvul_lo_yashar.py work/model.blend [--test] [--out X.blend]
#
# ממצא 151 (א) (V330b, ריצה 52752563722; הערה 1 של בודק v330):
#   אחרי שלושה ניסיונות ברעש החומר (v328–v330) שפת שכבת הגחלים והאפר (fire__ember_under_logs_v326) עדיין יורדת
#   באלכסון ישר מימין V330b. האבחנה: הגבול עצמו – התכונה v326_edge – נבנה ב-v326 מאליפסה-על (מעריך 6) עם אדוות
#   של ‎±2% בלבד, כלומר כמעט מלבן. הצד המזרחי (x≈-60.2) הוא קו ישר באורך כ-8.6 אמות, וכל רעש בחומר רק מתפתל סביבו.
#   התיקון (כהצעת הסבב הקודם – לשנות את צורת הגבול, לא את הרעש): מחשבים מחדש את v326_edge.
#     d    = מרחק הקודקוד אל שפת הרשת (KD-tree על קודקודי השפה), באמות;
#     off  = הסגה פנימה של 0–0.65 אמה, משדה חלק של שישה גלי סינוס בכיוונים שונים (אורך גל 0.9–3.1 אמות),
#            דרך smoothstep 0.48–0.88 – מפרצים רק בחלק מן השפה, ובשאר השפה נשארת במקומה (A/B ראשון: הסגה רציפה
#            הרחיקה את כל השפה אל הגזרים והשאירה סיד נקי);
#     new  = clamp((d − off) / 0.4), ו-v326_edge = min(הישן, new) – פנימה בלבד: אין אפר מחוץ לגבול v326,
#            וקודקודי השפה נשארים 0.
#   כך השפה נסוגה במפרצים ובלשונות לא סדירים לאורך הצד, במקום קו ישר. לב השכבה (תחת הגזרים) נשאר 1.
#   מקורות לשכבה: ויקרא ו,ו; משנה תמיד א,ד; ב,ד; רמב"ם תמידין ומוספין ב,א; ב,ו; ב,יב–יג.
#   צורת השפה, עומק ההסגה ואורכי הגל – הנחות מודל חזותיות, בלי מקור למידה ובלי טענה למידה.
import bpy, sys, math
from mathutils import kdtree
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v331test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v331' and not test: print('already v331'); sys.exit(0)
assert sc.get('model_version') == 'v330', sc.get('model_version')

def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     len(o.data.vertices) if o.type == 'MESH' else 0) for o in D.objects}
s0 = snap()
ob = D.objects['fire__ember_under_logs_v326']; me = ob.data; mw = ob.matrix_world
co0 = [tuple(v.co) for v in me.vertices]

# שפת הרשת
import bmesh
bm = bmesh.new(); bm.from_mesh(me)
bnd = [i for i, v in enumerate(bm.verts) if v.is_boundary]
bm.free()
P = [mw @ v.co for v in me.vertices]
kd = kdtree.KDTree(len(bnd))
for k, i in enumerate(bnd): kd.insert(P[i], k)
kd.balance()

# שדה הסגה חלק (מספרים קבועים – תוצאה זהה בכל ריצה)
W = [(0.90, 0.31, 2.20, 1.0), (1.35, 1.27, 1.60, 0.0), (1.85, 2.11, 1.15, 2.4),
     (2.40, 0.77, 0.95, 4.1), (3.10, 2.68, 0.60, 5.3), (1.10, 1.83, 1.40, 3.3)]  # (אורך גל, כיוון, משקל, מופע)
SW = sum(w[2] for w in W)
def field(x, y):
    s = sum(a * math.sin(2 * math.pi * (x * math.cos(t) + y * math.sin(t)) / lam + ph) for lam, t, a, ph in W)
    return 0.5 + 0.5 * s / SW * 1.9          # בערך 0..1, רוב הערכים באמצע
OFF = 0.65; FADE = 0.4
attr = me.attributes['v326_edge']
old = [d.value for d in attr.data]
new = []
for i, p in enumerate(P):
    d = kd.find(p)[2]
    u = min(1.0, max(0.0, field(p.x, p.y)))
    t = min(1.0, max(0.0, (u - 0.48) / 0.40)); off = OFF * t * t * (3 - 2 * t)   # מפרצים רק במקומות
    new.append(min(old[i], max(0.0, min(1.0, (d - off) / FADE))))
for i, v in enumerate(new): attr.data[i].value = v
assert all(new[i] <= old[i] + 1e-7 for i in range(len(new))), 'v326_edge עלה – אסור'
assert all(new[i] == 0.0 for i in bnd), 'קודקוד שפה אינו 0'
full0 = sum(1 for v in old if v >= 1.0); full1 = sum(1 for v in new if v >= 1.0)
print('v326_edge: מלא', full0, '->', full1, 'מתוך', len(new))
assert full1 > 0.6 * full0, 'השכבה התכווצה יותר מדי'

assert [tuple(v.co) for v in me.vertices] == co0, 'קודקוד זז'
assert snap() == s0, 'עצם זז'
ob['v331'] = 'גבול v326_edge לא ישר: הסגה פנימה 0–0.65 אמה בשדה גלים (ממצא 151 א); מראה בלבד'
if not test: sc['model_version'] = 'v331'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v331 OK ->', outp)
