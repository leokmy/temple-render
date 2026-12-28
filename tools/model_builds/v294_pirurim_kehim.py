# v294 – סבב הענן 28.12.2026 22:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v294_pirurim_kehim.py work/model.blend [--test] [--out X.blend]
#        [--k 0.55] [--bevel 0.0035]
#
# ממצא 127 (ענן 28.12 20:35, V291c; נראה גם ב-V293a/b): כמה מפירורי הגחלים סביב המשכב אפורים-בהירים וחדי פאות, ונראים כחצץ.
#   הסיבה: 9 מ-40 הפירורים (v275, "גחלת שאוכלה") בחומר האפר הכללי ash_T089 (בסיס עד 0.8 – לבן כאבן גיר בשמש נמוכה),
#   ורשת דלה (20 פאות לפירור) – הפאות החדות מטילות קווי אור וצל של אבן שבורה.
#   התיקון:
#   (1) חומר חדש ash_crumbs_v294 (עותק של ash_T089; המקור, המשמש גם עצמים אחרים, לא משתנה) – צבעי שני ה-Color Ramp
#       מוכפלים ב-k (ברירת מחדל 0.55): פירור מכוסה אפר אפור, לא לבן.
#   (2) מתאם Bevel (רוחב bevel, שני מקטעים, לפי זווית 0.5 רד') – הפאות מתעגלות מעט; הקודקודים ברשת עצמה לא משתנים (assert).
#   במבחן מקומי: Subdivision עיגל את הפירורים לחלוקי נחל – נדחה; Bevel משאיר אותם שבורים אך לא חדים.
#   מקורות: גחלים ואפר על המערכה – תמיד א,ד; ב,ב ("החלו מעלין באפר על גבי התפוח"); רמב"ם תמידין ומוספין ב,יב–יג.
#   גוון האפר וצורת הפירורים – הנחת מודל חזותית.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
K = arg('--k', 0.55); BW = arg('--bevel', 0.0035)
assert 0.3 <= K < 1 and 0 < BW < 0.01
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v294' and not test: print('already v294'); sys.exit(0)
assert sc.get('model_version') == 'v293', sc.get('model_version')

ob = D.objects['fire__ember_crumbs_v274']
me = ob.data
assert [s.material.name for s in ob.material_slots] == ['ember_crumbs_v275', 'ash_T089']
assert not ob.modifiers
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ash_T089']
m = D.materials.get('ash_crumbs_v294') or src.copy()
m.name = 'ash_crumbs_v294'
ramps = [n for n in m.node_tree.nodes if n.type == 'VALTORGB']
assert len(ramps) == 2, len(ramps)
for n in ramps:
    for e in n.color_ramp.elements:
        c = e.color; e.color = (c[0] * K, c[1] * K, c[2] * K, c[3])
m['v294'] = f'אפר לפירורים: צבעי ash_T089 כפול {K} (ממצא 127; מראה בלבד)'
ob.material_slots[1].material = m

md = ob.modifiers.new('v294_bevel', 'BEVEL')
md.width = BW; md.segments = 2; md.limit_method = 'ANGLE'; md.angle_limit = 0.5
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v294'] = f'פירורי הגחלים: אפר אפור (ash_crumbs_v294) ופאות מעוגלות (Bevel {BW}); מראה בלבד'

if not test:
    sc['model_version'] = 'v294'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v294 ok', outp, K, BW)
