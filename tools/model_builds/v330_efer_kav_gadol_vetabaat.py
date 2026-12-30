# v330 – סבב הענן 30.12.2026 14:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום קודקוד ושום עצם לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v330_efer_kav_gadol_vetabaat.py work/model.blend [--test] [--out X.blend]
#
# ממצא 151 (המשך; V329a/V329b, ריצה 52743244050; הערות 1–2 של בודק v329):
#   (א) ב-V329b, מימין, שפת שכבת הגחלים והאפר (fire__ember_under_logs_v326) שבורה יותר מבעבר, אבל כיוונה הכללי
#       עדיין אלכסוני – מן הגזר הימני אל הפינה הימנית התחתונה. הסיבה: גם בקנה 1.3 גל העיוות קצר מאורך השפה
#       (כ-1.5 אמה), ולכן השפה מתפתלת סביב קו ישר ואינה שוברת אותו.
#       התיקון (כהצעת הבודק): קנה רעש העיוות הגדול (v328_ivut_gadol) 1.3 → 0.65, ומשקלו 0.50 → 0.62. עדיין פנימה
#       בלבד (חיסור מן הבסיס, Map Range מוגבל), והשער שעל הבסיס הגולמי נשאר – אין אפר מחוץ לגבול v326.
#   (ב) ב-V329a משכב הגחלים fire__ember_bed_T089 (חומר ember_bed_v293) נראה כאי כהה עגול בתוך טבעת בהירה וחדה.
#       הסיבה: מעבר השקיפות בשפת המשכב (v283_alpha_fade) צר מאוד (0.585–0.615 ביחידות רדיוס), ואפר השפה שלו
#       כהה (v286_ash_ramp עד 0.30) מול האפר הבהיר של השכבה שמתחתיו – קו חד בין כהה לבהיר.
#       התיקון: מעבר שקיפות רחב (0.53–0.64); הגרגר (v290_grain_k) נכנס לרדיוס השקיפות פי 2.4 (‎±0.025 → ‎±0.06),
#       כך שהשפה נשברת לפירורים; ואפר השפה בהיר יותר (עד 0.42) – קרוב לאפר שמסביב. הגחלים בלב המשכב לא השתנו.
#   מקורות לשכבה ולמשכב: ויקרא ו,ו; משנה תמיד א,ד; רמב"ם תמידין ומוספין ב,א; ב,ו; ב,יב–יג; משנה תמיד ב,ד.
#   קנה הרעש, עומק העיוות, רוחב המעבר והגוונים – הנחות מודל חזותיות, בלי מקור למידה ובלי טענה למידה.
#   (הערה 3 של בודק v329:) snap משווה את matrix_world כולה, ולא רק את המיקום.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v330test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v330' and not test: print('already v330'); sys.exit(0)
assert sc.get('model_version') == 'v329', sc.get('model_version')

def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     len(o.data.vertices) if o.type == 'MESH' else 0) for o in D.objects}
s0 = snap()
co = {n: [tuple(v.co) for v in D.objects[n].data.vertices] for n in ('fire__ember_under_logs_v326', 'fire__ember_bed_T089')}

# (א) שכבת האפר: גל עיוות ארוך יותר
N = D.materials['ember_under_logs_v326'].node_tree.nodes
n1 = next(n for n in N if n.label == 'v328_ivut_gadol')
assert abs(n1.inputs['Scale'].default_value - 1.3) < 1e-4
n1.inputs['Scale'].default_value = 0.65
mr = next(n for n in N if n.label == 'v329_ivut_tachum')
w1 = mr.outputs['Result'].links[0].to_node
assert w1.type == 'MATH' and w1.operation == 'MULTIPLY' and abs(w1.inputs[1].default_value - 0.50) < 1e-4, w1
w1.inputs[1].default_value = 0.62

# (ב) משכב הגחלים: שפה רכה ומפוררת, אפר בהיר יותר
B = D.materials['ember_bed_v293'].node_tree.nodes
af = B['v283_alpha_fade']
assert abs(af.inputs['From Min'].default_value - 0.585) < 1e-4 and abs(af.inputs['From Max'].default_value - 0.615) < 1e-4
af.inputs['From Min'].default_value = 0.53; af.inputs['From Max'].default_value = 0.64
gk = B['v290_grain_k']
assert abs(gk.inputs[1].default_value - 0.05) < 1e-4 and abs(gk.inputs[2].default_value + 0.025) < 1e-4
gk.inputs[1].default_value = 0.12; gk.inputs[2].default_value = -0.06   # grain·0.12−0.06: ממורכז, משרעת פי 2.4
ar = B['v286_ash_ramp'].color_ramp.elements
assert abs(ar[1].color[0] - 0.30) < 0.01
ar[1].color = (0.42, 0.41, 0.39, 1.0)

for n, c in co.items():
    assert [tuple(v.co) for v in D.objects[n].data.vertices] == c, 'קודקוד זז: ' + n
assert snap() == s0, 'עצם זז'
D.objects['fire__ember_under_logs_v326']['v330'] = 'גל עיוות ארוך (קנה 0.65, משקל 0.62) – השפה אינה אלכסון ישר (ממצא 151 א); מראה בלבד'
D.objects['fire__ember_bed_T089']['v330'] = 'שפת המשכב רכה ומפוררת ואפרה בהיר – בלי טבעת חדה (ממצא 151 ב); מראה בלבד'
if not test: sc['model_version'] = 'v330'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v330 OK ->', outp)
