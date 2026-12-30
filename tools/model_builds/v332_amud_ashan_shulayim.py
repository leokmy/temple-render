# v332 – סבב הענן 30.12.2026 18:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום קודקוד ושום עצם לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v332_amud_ashan_shulayim.py work/model.blend [--test] [--out X.blend]
#        [--k0 0 --k1 1.8 --grow 0.0026 --dens 0.7 --bill 2.2 --wisp 1.5]   (פרמטרים ל-A/B בלבד; ברירות המחדל הן הנוסח שנבחר)
#
# ממצא 152 (TP34p, ריצה 52782341631): עמוד העשן נראה כצינור לבן אטום ברוחב אחיד ובשוליים חדים – לא כעשן.
#   האבחנה: החומר smoke_maarachah_T104 ברשת smoke_column_T104 (חרוט, רדיוס 2.6 אמות למטה ו-3.6 למעלה, סביב ‎-65.2,36).
#     (1) צפיפות הליבה שטוחה: smoothstep 0.7→2.3 על הרדיוס המנורמל – עד 0.7 אמה הצפיפות מלאה, ומשם יורדת בבת אחת;
#     (2) הנרמול גדל עם הגובה ב-0.004 לאמה, מהר יותר מן החרוט (0.0026), ולכן מגובה ~100 העשן מגיע לדופן הרשת
#         ונחתך בה – שפה חדה כדופן צינור; גם למטה הגל (‎±0.3) נוגע בדופן 2.6;
#     (3) צפיפות כוללת גבוהה (עומק אופטי ~4 בליבה) – אטום.
#   התיקון: smoothstep 0→1.8 (צפיפות יורדת ברציפות מן הציר אל השוליים), נרמול 0.0026 כשיפוע החרוט, כך שגם עם הגל
#     (‎≤2.27) העשן נגמר לפני הדופן; מכפיל הצפיפות 1.25→0.7; גל השפה (v60_b_mul) 1.4→2.2 – השפה מתפתלת;
#     ניגוד הרעש הדק (Math.010/011) 0.45–1.35 → 0.15–1.65, באותו ממוצע – פתילים וחורים.
#   A/B מקומי 400x600/16 (work/ab*): צפיפות 0.8/0.55 בלי גל – עדיין צינור חלק; 0.7 עם גל 2.2 – שקוף למחצה ושפה
#     מתפתלת (נבחר); 0.6 עם גל 2.6 – דק מדי. העמוד אינו מוטה – הנטייה, הרוחב והגובה לא השתנו
#     ("ולא נצחה הרוח את עמוד העשן", אבות ה,ה; וביומא כא,א בלשון אחרת: "אין מזיזות אותו ממקומו";
#     יומא כא,ב: "דאזיל ואתי כדיקלי, ואבדורי לא הוה מיבדר" – נע כדקל ואינו מתפזר, ולכן הרעש לא יוגדל מעבר לנוסח הזה).
#   עוצמת העשן, הפרופיל והשפה – הנחות מודל חזותיות, בלי מקור למידה ובלי טענה למידה.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
def arg(k, d): return float(args[args.index(k) + 1]) if k in args else d
K0, K1, GROW, DENS = arg('--k0', 0.0), arg('--k1', 1.8), arg('--grow', 0.0026), arg('--dens', 0.7)
BILL, WISP = arg('--bill', 2.2), arg('--wisp', 1.5)
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v332test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v332' and not test: print('already v332'); sys.exit(0)
assert sc.get('model_version') == 'v331', sc.get('model_version')

def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     len(o.data.vertices) if o.type == 'MESH' else 0) for o in D.objects}
s0 = snap()
m = D.materials['smoke_maarachah_T104']; N = m.node_tree.nodes
rad = N['Map Range']; assert rad.interpolation_type == 'SMOOTHSTEP' and abs(rad.inputs['From Min'].default_value - 0.7) < 1e-4
grow = N['Math.007']; assert grow.operation == 'MULTIPLY' and abs(grow.inputs[1].default_value - 0.004) < 1e-6
dens = N['v59_base_density']; assert abs(dens.inputs[1].default_value - 1.25) < 1e-6
rad.inputs['From Min'].default_value = K0
rad.inputs['From Max'].default_value = K1
grow.inputs[1].default_value = GROW
dens.inputs[1].default_value = DENS
bm = N['v60_b_mul']; assert abs(bm.inputs[1].default_value + 1.4) < 1e-6
bm.inputs[1].default_value = -BILL                 # גלים גדולים בשפה (קנה 0.11, ~9 אמות)
w1 = N['Math.010']; w2 = N['Math.011']; assert abs(w1.inputs[1].default_value - 0.9) < 1e-6 and abs(w2.inputs[0].default_value - 0.45) < 1e-6
w1.inputs[1].default_value = WISP; w2.inputs[0].default_value = 0.9 - WISP / 2   # ממוצע 0.9 כמו קודם, ניגוד גדול יותר
# בדיקה: גם בשפה הרחוקה ביותר (K1 + גל ‎0.3 × BILL / 1.4 ≈ 0.47) העשן בתוך החרוט
for z in (26.0, 60.0, 100.0, 140.0, 174.0):
    wall = 2.6 + (z - 25.6) / 148.9
    edge = (K1 + 0.3 * BILL / 1.4) * (1 + GROW * (z + 0.5 - 26.133))
    assert edge < wall, ('העשן נוגע בדופן', z, edge, wall)
assert snap() == s0, 'עצם זז'
m['v332'] = 'עמוד העשן: צפיפות יורדת ברציפות אל השוליים, בתוך החרוט, ×0.56 (ממצא 152); מראה בלבד'
if not test: sc['model_version'] = 'v332'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v332 OK ->', outp, K0, K1, GROW, DENS)
