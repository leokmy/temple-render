# v150 – סבב הענן, 19.12.2026 19:34. מראה בלבד: שום מידה ושום קודקוד קיים לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v150_mikve_metzoraim.py work/model.blend [--test]  (שומר במקומו)
#
# המשך ממצא 39: לשכת המצורעים (metzoraim, x ‎-28..12, y 72.5..112.5, הפינה הצפונית-מערבית של עזרת הנשים) הייתה ריקה – בלי מקווה.
# המקור: "צפונית מערבית, היא היתה לשכת מצרעים" (מידות ב,ה); ברטנורא שם: "לשכת מצרעים. ששם המצרעים טובלים בשמיני לטהרתן
#   כשבא להכניס ידו בפנים למתן בהונות" (אומת מול data/texts/Bartenura_on_Mishnah_Middot.json).
# שיעור המקווה: ארבעים סאה – "אמה על אמה ברום שלש אמות" (רמב"ם מקואות ד,א; כמו המקווה של v60 בבית הטבילה).
# התוספת (הנחת מודל – המקור אינו נותן מידות למקווה; הבור גדול מן השיעור, כדרך המקוואות החצובים מימי הבית):
#   א. בור חצוב ברצפה: פתח 8x6 אמות סביב (‎-12,100), עומק 3.25 אמות מן הרצפה (z 6 → 2.75), בטנה של אבן.
#      הפתח נעשה במודיפייר Boolean (לא מוחל) ברצפת עזרת הנשים (en 0.70) ובגוף החיל שמתחתיה – הקודקודים המקוריים לא זזים,
#      ו-measure_guard קורא את הקודקודים המקוריים.
#   ב. שש מדרגות ירידה ברוחב הבור, מן המערב (צד שער ניקנור, שאליו יוצא המצורע אחרי הטבילה; וכך נראות המדרגות מן התחנה שבמזרח) – רום 0.54 אמה, שלח 0.6.
#   ג. מים עד גובה 4.8 (1.2 אמה מתחת לרצפה): שתי המדרגות העליונות יבשות, השאר במים.
#   ד. נדבך שפה של אבן סביב הפתח, בגובה הרצפה (פס אבנים 0.5 אמה), כדי שהשפה תיראה כאבן ולא כחתך.
#   בלי דמויות ובלי דם.
import bpy, bmesh, sys, random
from mathutils import Vector, Matrix
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v150' and not test: print('already v150'); sys.exit(0)
assert sc.get('model_version') == 'v149', sc.get('model_version')
R = random.Random(150)
FLOOR = 6.0
CX, CY, LX, LY = -12.0, 100.0, 8.0, 6.0
X0, X1, Y0, Y1 = CX - LX / 2, CX + LX / 2, CY - LY / 2, CY + LY / 2
G = 0.03            # הבטנה נכנסת 0.03 פנימה מדופן החותך (נגד פאות חופפות עם דופן החור בחיל)
T = 0.35            # עובי הבטנה
ZB = 2.75           # קרקעית (לא בכפולה של 0.5 – גוף החיל שמתחת עשוי משטחים כל חצי אמה; נגד פאות חופפות)
ZW = 4.8            # פני המים
col = bpy.data.collections.new('v150_mikve_metzoraim'); sc.collection.children.link(col)
M = bpy.data.materials
M_EVEN = M['limestone_ashlar'].copy(); M_EVEN.name = 'v150_even_mikve'
_b = [n for n in M_EVEN.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
M_MAYIM = M['mayim_v60']

def obj(name, bm, m, smooth=False, props=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); o.data.materials.append(m); col.objects.link(o)
    for k, v in (props or {}).items(): o[k] = v
    return o

def box(bm, a, b):
    c = [(a[i] + b[i]) / 2 for i in range(3)]; s = [abs(b[i] - a[i]) for i in range(3)]
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((s[0], s[1], s[2], 1)))

# --- א. החותך (מוסתר) והמודיפיירים
bm = bmesh.new(); box(bm, (X0, Y0, ZB - 0.1), (X1, Y1, FLOOR + 0.5))
me = bpy.data.meshes.new('v150_bor_chotech'); bm.to_mesh(me); bm.free()
cut = bpy.data.objects.new('v150_bor_chotech', me); col.objects.link(cut)
cut.hide_render = True; cut.hide_viewport = True; cut.display_type = 'BOUNDS'
for n in ('en__m_ffffff_0.00_0.70_tex', 'chel__m_ffffff_0.00_0.90_tex'):
    o = bpy.data.objects[n]
    md = o.modifiers.new('v150_bor_mikve', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    md.object = cut; md.use_hole_tolerant = True

# --- בטנה: קרקעית וארבעה כתלים, בנדבכים של אבנים (לא קופסה חלקה)
bm = bmesh.new()
X0, X1, Y0, Y1 = X0 + G, X1 - G, Y0 + G, Y1 - G
box(bm, (X0, Y0, ZB - 0.15), (X1, Y1, ZB))
def wall_x(y0, y1, x0, x1):   # כותל לאורך x
    h = 0.5; n = int(round((x1 - x0) / 1.6))
    for k in range(int((FLOOR - ZB) / h)):
        off = 0.5 if k % 2 else 0.0
        for i in range(n + 1):
            a = x0 + (i - off) * (x1 - x0) / n; b = a + (x1 - x0) / n
            a = max(a, x0); b = min(b, x1)
            if b - a < 0.1: continue
            d = R.uniform(-0.03, 0.02)
            box(bm, (a + 0.015, y0 + d, ZB + k * h + 0.012), (b - 0.015, y1 + d, ZB + (k + 1) * h - 0.012))
def wall_y(x0, x1, y0, y1):
    h = 0.5; n = int(round((y1 - y0) / 1.6))
    for k in range(int((FLOOR - ZB) / h)):
        off = 0.5 if k % 2 else 0.0
        for i in range(n + 1):
            a = y0 + (i - off) * (y1 - y0) / n; b = a + (y1 - y0) / n
            a = max(a, y0); b = min(b, y1)
            if b - a < 0.1: continue
            d = R.uniform(-0.03, 0.02)
            box(bm, (x0 + d, a + 0.015, ZB + k * h + 0.012), (x1 + d, b - 0.015, ZB + (k + 1) * h - 0.012))
wall_x(Y0, Y0 + T, X0, X1); wall_x(Y1 - T, Y1, X0, X1)
wall_y(X0, X0 + T, Y0 + T, Y1 - T); wall_y(X1 - T, X1, Y0 + T, Y1 - T)
# גב רציף מאחורי האבנים (שלא ייראו חרכים אל החלל שמתחת לרצפה)
for (a, b) in (((X0 - 0.05, Y0 - 0.05, ZB), (X1 + 0.05, Y0, FLOOR - 0.02)), ((X0 - 0.05, Y1, ZB), (X1 + 0.05, Y1 + 0.05, FLOOR - 0.02)),
               ((X0 - 0.05, Y0, ZB), (X0, Y1, FLOOR - 0.02)), ((X1, Y0, ZB), (X1 + 0.05, Y1, FLOOR - 0.02))):
    box(bm, a, b)
obj('v150_mikve_bitana', bm, M_EVEN, props={'source': 'מידות ב,ה; ברטנורא שם "ששם המצרעים טובלים"; רמב"ם מקואות ד,א',
                                           'design': 'בור 8x6 עומק 3.25 אמות – גדול מן השיעור; הנחת מודל (v150)'})

# --- ב. מדרגות מן המערב, ברוחב הבור
bm = bmesh.new()
RISE, RUN = 0.54, 0.6
xi0, yi0, yi1 = X0 + T, Y0 + T, Y1 - T
for i in range(5):
    top = FLOOR - RISE * (i + 1)
    xa = xi0 + RUN * i
    box(bm, (xi0 if i == 0 else xa, yi0, ZB), (xa + RUN, yi1, top))
    # שלח קדמי קצת שבור – אבנים נפרדות לאורך המדרגה
for i in range(5):
    top = FLOOR - RISE * (i + 1); xa = xi0 + RUN * i
    y = yi0 + 0.02
    while y < yi1 - 0.1:
        w = min(R.uniform(1.1, 1.8), yi1 - 0.02 - y)
        box(bm, (xa + 0.02, y + 0.01, top - 0.02), (xa + RUN + 0.01, y + w - 0.01, top + 0.015))
        y += w
obj('v150_mikve_madregot', bm, M_EVEN, props={'design': 'שש מדרגות ירידה (הקרקעית היא השישית), רום 0.54 אמה; הנחת מודל'})

# --- ד. נדבך שפה סביב הפתח
bm = bmesh.new()
E = 0.5
X0, X1, Y0, Y1 = X0 - G - 0.02, X1 + G + 0.02, Y0 - G - 0.02, Y1 + G + 0.02   # השפה בולטת 0.02 אל מעל הבור
for (a, b) in (((X0 - E, Y0 - E, FLOOR - 0.27), (X1 + E, Y0, FLOOR + 0.03)), ((X0 - E, Y1, FLOOR - 0.27), (X1 + E, Y1 + E, FLOOR + 0.03)),
               ((X0 - E, Y0, FLOOR - 0.27), (X0, Y1, FLOOR + 0.03)), ((X1, Y0, FLOOR - 0.27), (X1 + E, Y1, FLOOR + 0.03))):
    # מחולק לאבנים
    L = max(b[0] - a[0], b[1] - a[1]); ax = 0 if (b[0] - a[0]) >= (b[1] - a[1]) else 1
    n = max(1, int(round(L / 1.5)))
    for i in range(n):
        aa = list(a); bb = list(b)
        aa[ax] = a[ax] + i * L / n + 0.012; bb[ax] = a[ax] + (i + 1) * L / n - 0.012
        bb[2] = FLOOR + R.uniform(0.015, 0.04)
        box(bm, aa, bb)
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.02, segments=1, affect='EDGES')
obj('v150_mikve_safa', bm, M_EVEN, props={'design': 'נדבך שפה – הנחת מודל'})

# --- ג. המים
X0, X1, Y0, Y1 = CX - LX / 2 + G, CX + LX / 2 - G, CY - LY / 2 + G, CY + LY / 2 - G
bm = bmesh.new(); box(bm, (X0 + T - 0.05, Y0 + T - 0.05, ZB + 0.1), (X1 - T + 0.05, Y1 - T + 0.05, ZW))   # נכנס 0.05 לתוך אבני הבטנה – בלי חרך ובלי פאות חופפות
obj('v150_mikve_mayim', bm, M_MAYIM, props={'design': 'מי המקווה, 1.2 אמה מתחת לרצפה'})

sc['model_version'] = 'v150'
if not test:
    bpy.ops.wm.save_mainfile(filepath=f, compress=False)
print('v150 ok', len(col.objects))
