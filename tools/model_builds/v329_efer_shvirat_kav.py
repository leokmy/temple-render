# v329 – סבב הענן 30.12.2026 13:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום קודקוד ושום עצם לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v329_efer_shvirat_kav.py work/model.blend [--test] [--out X.blend]
#
# ממצא 151 (הערות 2–3 של בודק v328; V328a/V328b, ריצה 52733100709):
#   (א) ב-V328b, מימין, שפת שכבת הגחלים והאפר (fire__ember_under_logs_v326) עוברת כפס כמעט ישר ואלכסוני.
#       הסיבה: רעש העיוות של v328 (קנה 2.2) מחזיר ערכים בתחום צר (בערך 0.35–0.65), ולכן העיוות בפועל קטן
#       מ-0.07 ביחידות בסיס – פחות מרוחב פס הדעיכה, וקו הרשת נשאר ישר.
#       התיקון: הרעש הגדול נמתח לתחום מלא 0..1 (Map Range מוגבל 0.36–0.64), קנה 1.3 במקום 2.2, עם עיוות פנימי
#       (Distortion 0.6), ומשקלו 0.50 במקום 0.22. העיוות עדיין פנימה בלבד (חיסור מן הבסיס), והשער שעל הבסיס
#       הגולמי נשאר – אין אפר נראה מחוץ לגבול המקורי.
#   (ב) ב-V328a הגחלת המרכזית נראית כאי כהה עגול בטבעת אפר בהירה וחדה.
#       בירור (A/B מקומי 800x450/16): האי הזה אינו השכבה הזאת, אלא משכב הגחלים fire__ember_bed_T089
#       (חומר ember_bed_v293) והסינר שלו – ראה ממצא 121 (ד). לכן (ב) נשאר פתוח לסבב הבא, בחומר ההוא.
#       כאן רק ריכוך כתמי הפחם בשכבה עצמה: ה-ColorRamp עובר מכהה לבהיר בתחום רחב יותר (0.36–0.70 במקום
#       0.47–0.55), עם עצירת ביניים אפורה-חמה ב-0.53.
#   מקורות לשכבה עצמה: ראה v326 (ויקרא ו,ו; משנה תמיד א,ד; רמב"ם תמידין ומוספין ב,א; ב,יב–יג; תמיד ב,ד).
#   קנה הרעש, עומק העיוות וצבעי המעבר – הנחות מודל חזותיות, בלי מקור למידה ובלי טענה למידה.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v329test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v329' and not test: print('already v329'); sys.exit(0)
assert sc.get('model_version') == 'v328', sc.get('model_version')

def snap():
    return {o.name: (tuple(round(c, 5) for c in o.matrix_world.translation), len(o.data.vertices) if o.type == 'MESH' else 0) for o in D.objects}
s0 = snap()
ob = D.objects['fire__ember_under_logs_v326']
co0 = [tuple(v.co) for v in ob.data.vertices]
mat = D.materials['ember_under_logs_v326']; nt = mat.node_tree; N = nt.nodes; L = nt.links
n1 = next(n for n in N if n.label == 'v328_ivut_gadol')
w1 = n1.outputs['Fac'].links[0].to_node
assert w1.type == 'MATH' and w1.operation == 'MULTIPLY', w1

# (א) עיוות גדול בתחום מלא
n1.inputs['Scale'].default_value = 1.3
n1.inputs['Distortion'].default_value = 0.6
mr = N.new('ShaderNodeMapRange'); mr.label = 'v329_ivut_tachum'; mr.clamp = True
mr.inputs['From Min'].default_value = 0.36; mr.inputs['From Max'].default_value = 0.64
mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 1.0
L.remove(n1.outputs['Fac'].links[0])
L.new(n1.outputs['Fac'], mr.inputs['Value']); L.new(mr.outputs['Result'], w1.inputs[0])
w1.inputs[1].default_value = 0.50

# (ב) מעבר רך מגחלת לאפר
cr = next(n for n in N if n.type == 'VALTORGB' and abs(n.color_ramp.elements[0].position - 0.47) < 1e-3)
el = cr.color_ramp.elements
el[0].position = 0.36; el[1].position = 0.70
mid = el.new(0.53); mid.color = (0.15, 0.135, 0.12, 1.0)

assert [tuple(v.co) for v in ob.data.vertices] == co0, 'קודקוד זז'
assert snap() == s0, 'עצם זז'
ob['v329'] = 'שפת השכבה מתפתלת בקנה גדול (עיוות בתחום מלא) ומעבר רך מגחלת לאפר (ממצא 151); מראה בלבד'
if not test: sc['model_version'] = 'v329'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v329 OK ->', outp)
