# v297 – סבב הענן 29.12.2026 00:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה. משתנה רק צורת 40 פירורי הגחלים והאפר
#   (fire__ember_crumbs_v274) – לכל פירור אין מידה במקורות; מקומו (מרכזו) ונקודת המגע שלו בגג נשארים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v297_tzurat_pirurim.py work/model.blend [--test] [--out X.blend]
#        [--long 1.5] [--jitter 0.18] [--seed 297]
#
# ממצא 130 (המשך): v296 (סדקים גסים בחומר) כמעט לא שינה את התמונה (הפרש ממוצע 0.13 מ-255 ב-V296a מול V295a):
#   הפירורים קטנים בפריים, ומה שנראה בהם הוא הצללית – איקוסהדרון קמור ומעוגל (Bevel 3.5 מ"מ, 2 מקטעים), כחלוק נחל.
#   התיקון: לכל פירור (12 קודקודים) –
#   (1) מתיחה לאורך ציר אופקי אקראי (פי --long) וכיווץ בניצב (1/--long), גובה פי 0.85 – פירור מוארך כשבב עץ שנשרף;
#   (2) הזזה אקראית של כל קודקוד עד --jitter מגודל הפירור – צללית שבורה ולא סימטרית;
#   (3) עיגון: הקודקוד הנמוך חוזר לגובה המקורי – הפירור נוגע בגג כמו קודם ואינו מרחף;
#   (4) Bevel 2 מ"מ במקטע אחד (היה 3.5 מ"מ, 2 מקטעים) – פאות חדות יותר של פחם שבור.
#   מקורות: גחלים ואפר על המערכה – תמיד א,ד; ב,ב; רמב"ם תמידין ומוספין ב,יב–יג. צורת הפירור – הנחת מודל חזותית.
import bpy, bmesh, sys, random, math
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
LONG = arg('--long', 1.5); JIT = arg('--jitter', 0.18); SEED = int(arg('--seed', 297))
assert 1 <= LONG <= 2.2 and 0 <= JIT <= 0.3
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v297' and not test: print('already v297'); sys.exit(0)
assert sc.get('model_version') == 'v296', sc.get('model_version')

ob = D.objects['fire__ember_crumbs_v274']
assert tuple(ob.scale) == (1.0, 1.0, 1.0)
bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
seen = set(); isl = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; g = []; seen.add(v.index)
    while st:
        a = st.pop(); g.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b.index not in seen: seen.add(b.index); st.append(b)
    isl.append(g)
assert len(isl) == 40 and all(len(g) == 12 for g in isl), (len(isl), set(len(g) for g in isl))
rnd = random.Random(SEED)
for g in isl:
    c = sum((v.co for v in g), Vector()) / len(g)
    z0 = min(v.co.z for v in g)
    size = max((v.co - c).length for v in g)
    th = rnd.uniform(0, math.pi)
    ax = Vector((math.cos(th), math.sin(th), 0)); ay = Vector((-ax.y, ax.x, 0))
    for v in g:
        d = v.co - c
        a, b, h = d.dot(ax), d.dot(ay), d.z
        v.co = c + ax * (a * LONG) + ay * (b / LONG) + Vector((0, 0, h * 0.85))
        v.co += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.5, 0.5))) * (JIT * size)
    dz = z0 - min(v.co.z for v in g)
    for v in g: v.co.z += dz
    assert abs(min(v.co.z for v in g) - z0) < 1e-6
    c2 = sum((v.co for v in g), Vector()) / len(g)
    assert (Vector((c2.x, c2.y)) - Vector((c.x, c.y))).length < 0.5 * size
bm.to_mesh(ob.data); bm.free(); ob.data.update()
bv = ob.modifiers['v294_bevel']; bv.width = 0.002; bv.segments = 1
ob['v297'] = f'צורת הפירורים: מוארכים (פי {LONG}), שבורים (הזזה עד {JIT:.0%}), Bevel 2 מ"מ; נקודת המגע בגג נשארת (ממצא 130; מראה בלבד)'
if not test:
    sc['model_version'] = 'v297'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v297 ok', outp, LONG, JIT, SEED)
