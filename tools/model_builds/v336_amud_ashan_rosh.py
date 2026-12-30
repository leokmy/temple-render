# v336 – סבב הענן 31.12.2026 00:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום עצם ושום קודקוד לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v336_amud_ashan_rosh.py work/model.blend [--test] [--out X.blend] [--boost K] [--shift S]
#        (--boost/--shift לניסוי A/B בלבד; ברירת המחדל היא הנוסח שנבחר)
#
# ממצא 154 (TP11q, ריצה 52846739659): אחרי v335 (צפיפות הבסיס ×2) העמוד ברור על זהב האולם, אבל מעל הגג הוא מגורען,
#   מנוקד ונמוג. הסיבה: החרוט מתרחב (Math.007, v334) והצפיפות לאורך הקרן יורדת עם הגובה, ודעיכת הראש (Map Range.002,
#   106→172 בקואורדינטות העצם, ‏±15 מן הגל v333_h_jit) מתחילה כמעט בקו הגג – עשן דליל ב-64 דגימות נראה כגרגר.
#   התיקון: (1) מכפיל צפיפות בחלק העליון בלבד – v336_up: Map Range לינארי על Z של העצם, Z0→Z1 ⇠ 1→BOOST, מוכפל
#   אחרי v60_density; מתחת ל-Z0 שום דבר לא משתנה (העמוד מקרוב, V335a, נשאר כמו שהוא). (2) רשות: תחילת דעיכת הראש מאוחרת ב-SHIFT (סופה נשאר 172 – הרשת נגמרת ב-Z 175, ‏±15 מן הגל).
#   העמוד זקוף ואינו מתפזר – "ולא נצחה הרוח את עמוד העשן" (אבות ה,ה); "ואבדורי לא הוה מיבדר" (יומא כא,ב).
#   עוצמת העשן וגובהו בתמונה – הנחת מודל חזותית, בלי מקור למידה ובלי טענה למידה.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
BOOST = float(args[args.index('--boost') + 1]) if '--boost' in args else 2.0
SHIFT = float(args[args.index('--shift') + 1]) if '--shift' in args else 8.0
Z0, Z1 = 70.0, 120.0
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v336test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v336' and not test: print('already v336'); sys.exit(0)
assert sc.get('model_version') == 'v335', sc.get('model_version')
assert 1.0 <= BOOST <= 2.5 and 0 <= SHIFT <= 15, (BOOST, SHIFT)
def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     tuple(round(c, 5) for v in o.data.vertices for c in v.co) if o.type == 'MESH' and o.name.startswith('smoke') else 0)
            for o in D.objects}
s0 = snap()
m = D.materials['smoke_maarachah_T104']; T = m.node_tree; N = T.nodes
assert abs(N['v59_base_density'].inputs[1].default_value - 1.4) < 1e-6   # v335
dens = N['v60_density']; pv = N['Principled Volume']
assert pv.inputs['Density'].links[0].from_node == dens
zsrc = N['Separate XYZ'].outputs['Z']   # Z של העצם, כמו Map Range.001/.002
up = N.new('ShaderNodeMapRange'); up.name = up.label = 'v336_up'
up.clamp = True; up.inputs['From Min'].default_value = Z0; up.inputs['From Max'].default_value = Z1
up.inputs['To Min'].default_value = 1.0; up.inputs['To Max'].default_value = BOOST
T.links.new(zsrc, up.inputs['Value'])
mul = N.new('ShaderNodeMath'); mul.name = mul.label = 'v336_up_mul'; mul.operation = 'MULTIPLY'
T.links.new(dens.outputs[0], mul.inputs[0]); T.links.new(up.outputs['Result'], mul.inputs[1])
T.links.new(mul.outputs[0], pv.inputs['Density'])
h = N['Map Range.002']; assert abs(h.inputs['From Min'].default_value - 106) < 1e-6 and abs(h.inputs['From Max'].default_value - 172) < 1e-6
h.inputs['From Min'].default_value = 106 + SHIFT   # רק תחילת הדעיכה זזה; סופה נשאר 172, כדי שלא ייחתך העשן בקצה הרשת (Z 175)
assert snap() == s0, 'עצם זז'
m['v336'] = 'עמוד העשן: צפיפות ×%s בחלק העליון (Z %g→%g), דעיכת הראש +%g (ממצא 154); מראה בלבד' % (BOOST, Z0, Z1, SHIFT)
if not test: sc['model_version'] = 'v336'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v336 OK ->', outp, BOOST, SHIFT)
