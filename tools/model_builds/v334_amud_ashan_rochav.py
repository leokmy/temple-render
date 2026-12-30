# v334 – סבב הענן 30.12.2026 22:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום עצם בנוי לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v334_amud_ashan_rochav.py work/model.blend [--test] [--out X.blend]
#        [--grow 0.006 --rtop 5.0]   (פרמטרים ל-A/B בלבד; ברירות המחדל הן הנוסח שנבחר)
#
# ממצאים 153+154 (TP11o, ריצה 52825059232; V333a): מקרוב העמוד דק כשובל, ומרחוק (מבט על מן המזרח) הוא תפר דק על זהב
#   האולם ונעלם מעליו. A/B קודמים (סבבי 20:34, 21:35): צפיפות הליבה וגוון העשן כמעט אינם משנים – רק הרוחב.
#   האבחנה: העמוד מתרחב לאורכו רק ×1.39 (שיפוע הנרמול 0.0026 ב-Math.007), ורשת החרוט (smoke_column_T104) כולאת אותו
#     ברדיוס 3.6 בראשה, כך שאי אפשר להרחיב את הראש בחומר לבד.
#   התיקון: (1) השיפוע 0.0026→0.006 – הבסיס לא משתנה (באותו רוחב על המערכה), והעמוד מתרחב בהדרגה ×1.89 עד ראשו;
#     (2) הטבעת העליונה של רשת החרוט (רשת עזר שקופה, נפח העשן בלבד) מורחבת רדיאלית מ-3.6 ל-5.0 סביב אותו ציר
#     (-65.2, 36); הטבעת התחתונה, הציר והגובה לא זזים. בדיקה: גם ברוחב המרבי (×1.10 של v333) השפה בתוך החרוט.
#   העמוד זקוף – "אין מזיזות אותו ממקומו" (יומא כא,א), "ולא נצחה הרוח את עמוד העשן" (אבות ה,ה) – ואינו מתפזר:
#     "ואבדורי לא הוה מיבדר" (יומא כא,ב). הרחבה מתונה, בלי פתילים נפרדים;
#     (בודק 30.12 22:35: "מתמר ועולה כמקל" ביומא לח,א; נג,א הוא בעשן הקטורת, לא בעשן המערכה – לא לייחס ליומא כא,ב); גבולות v333 (wlo≥0.76, hj≤30) נשמרים.
#   הרוחב – הנחת מודל חזותית, בלי מקור למידה ובלי טענה למידה (data/measures.json: אין גובה ואין רוחב לעמוד במקור).
import bpy, sys, math
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
def arg(k, d): return float(args[args.index(k) + 1]) if k in args else d
GROW, RTOP = arg('--grow', 0.006), arg('--rtop', 5.0)
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v334test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v334' and not test: print('already v334'); sys.exit(0)
assert sc.get('model_version') == 'v333', sc.get('model_version')
CX, CY = -65.2, 36.0
def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     len(o.data.vertices) if o.type == 'MESH' else 0) for o in D.objects}
s0 = snap()
cone = D.objects['smoke_column_T104']; me = cone.data
assert tuple(cone.matrix_world.translation) == (0.0, 0.0, -0.5) and len(me.vertices) == 48
zs = sorted({round((cone.matrix_world @ v.co).z, 3) for v in me.vertices}); assert len(zs) == 2, zs
ztop = zs[1]; zbot = zs[0]
base_before = [tuple(round(c, 5) for c in v.co) for v in me.vertices if abs((cone.matrix_world @ v.co).z - zbot) < 1e-3]
for v in me.vertices:
    w = cone.matrix_world @ v.co
    if abs(w.z - ztop) < 1e-3:
        r = math.hypot(w.x - CX, w.y - CY); assert abs(r - 3.6) < 0.05, r
        k = RTOP / r
        v.co.x = CX + (w.x - CX) * k - cone.matrix_world.translation.x
        v.co.y = CY + (w.y - CY) * k - cone.matrix_world.translation.y
me.update()
assert base_before == [tuple(round(c, 5) for c in v.co) for v in me.vertices if abs((cone.matrix_world @ v.co).z - zbot) < 1e-3]
m = D.materials['smoke_maarachah_T104']; N = m.node_tree.nodes
g = N['Math.007']; assert g.operation == 'MULTIPLY' and abs(g.inputs[1].default_value - 0.0026) < 1e-6
g.inputs[1].default_value = GROW
K1 = N['Map Range'].inputs['From Max'].default_value; BILL = -N['v60_b_mul'].inputs[1].default_value
WHI = N['v333_w_range'].inputs['To Max'].default_value
for z in (26.0, 60.0, 100.0, 140.0, 174.0):
    wall = 2.6 + (RTOP - 2.6) * (z - zbot) / (ztop - zbot)
    edge = (K1 + 0.3 * BILL / 1.4) * (1 + GROW * (z + 0.5 - 26.133)) * WHI
    assert edge < wall, ('העשן נוגע בדופן', z, edge, wall)
s1 = snap(); s0['smoke_column_T104'] = s1['smoke_column_T104']
assert s1 == s0, 'עצם זז'
m['v334'] = 'עמוד העשן: הרחבה הדרגתית ×1.89 עד ראשו (שיפוע 0.006, טבעת עליונה 5.0) – ממצאים 153+154; מראה בלבד'
if not test: sc['model_version'] = 'v334'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v334 OK ->', outp, GROW, RTOP)
