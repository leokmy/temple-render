# ניסוי A/B בלבד – לא הוחל על המודל (המודל נשאר v333). סבב הענן 30.12.2026 20:34.
# תוצאה (A/B מקומי 480x270/16 בשוט V333a, בלי מרקמים): ליבה ×1.8 ו-×2.4 (r 0.15→0.85) – כמעט אין הבדל, כי הליבה כבר רוויה;
#   אזור ביניים ×2.2 (r 0.7→1.7) – הרחבה קלה בלבד. מסקנה לממצא 153: הדקות באה מן הרוחב והבהירות, לא מן הצפיפות.
#   הבא: הגדלת 'Map Range' From Max (1.8) בתוך החרוט, או גוון אפור-חום לעשן עצים, ולא עוד צפיפות.
# מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום קודקוד ושום עצם לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/ab_v334_liba_nisayon.py work/model.blend --test [--out X.blend]
#        [--core 0.8 --r0 0.15 --r1 0.85]   (פרמטרים ל-A/B בלבד; ברירות המחדל הן הנוסח שנבחר)
#
# ממצא 153 (V333a, ריצה 52804766417): מקרוב עמוד העשן נראה דק ובהיר מדי, כשובל מטוס, ולא כעמוד שעולה מן המערכה.
#   האבחנה: אחרי v332–v333 הצפיפות בכל החתך ירדה (×0.56) והרוחב ×0.76–1.10; גם הליבה שקופה למחצה.
#   התיקון, בחומר smoke_maarachah_T104 בלבד, לפי הערה 3 של בודק v332 (לא ברעש ולא בגל):
#     מכפיל צפיפות לליבה בלבד: 1 + CORE·smoothstep(r1→r0) של הרדיוס המנורמל (v60_rad_add, אחרי גל השפה),
#     כך שבמרכז העמוד הצפיפות ×(1+CORE), והשוליים (r ≥ r1, בתוך הנרמול שבו השפה ב-1.8) נשארים כמו ב-v333.
#     השפה המתפתלת, גלי הרוחב והראש הנמוג של v332–v333 אינם משתנים.
#   העמוד אינו מוטה ואינו מתפזר ("ולא נצחה הרוח את עמוד העשן", אבות ה,ה; "אבדורי לא הוה מיבדר", יומא כא,ב).
#   הצפיפות – הנחת מודל חזותית, בלי מקור למידה ובלי טענה למידה.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = True  # ניסוי בלבד: תמיד --test, לעולם לא נשמר כגרסה
def arg(k, d): return float(args[args.index(k) + 1]) if k in args else d
CORE, R0, R1 = arg('--core', 0.8), arg('--r0', 0.15), arg('--r1', 0.85)
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v334test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v334' and not test: print('already v334'); sys.exit(0)
assert sc.get('model_version') == 'v333', sc.get('model_version')
def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     len(o.data.vertices) if o.type == 'MESH' else 0) for o in D.objects}
s0 = snap()
m = D.materials['smoke_maarachah_T104']; T = m.node_tree; N = T.nodes; L = T.links
assert 'v334_core_range' not in N
rad = N['v60_rad_add']; dens = N['v60_density']; pv = N['Principled Volume']
assert pv.inputs['Density'].links[0].from_node == dens
assert R1 < N['Map Range'].inputs['From Max'].default_value
cr = N.new('ShaderNodeMapRange'); cr.name = 'v334_core_range'; cr.clamp = True; cr.interpolation_type = 'SMOOTHSTEP'
cr.inputs['From Min'].default_value = R0; cr.inputs['From Max'].default_value = R1
cr.inputs['To Min'].default_value = 1.0 + CORE; cr.inputs['To Max'].default_value = 1.0
L.new(rad.outputs[0], cr.inputs['Value'])
cm = N.new('ShaderNodeMath'); cm.name = 'v334_core_mul'; cm.operation = 'MULTIPLY'
L.new(dens.outputs[0], cm.inputs[0]); L.new(cr.outputs['Result'], cm.inputs[1])
L.new(cm.outputs[0], pv.inputs['Density'])
assert snap() == s0, 'עצם זז'
m['v334'] = 'עמוד העשן: צפיפות ליבה ×%.2f, השוליים כמו v333 (ממצא 153); מראה בלבד' % (1 + CORE)
if not test: sc['model_version'] = 'v334'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v334 OK ->', outp, CORE, R0, R1)
