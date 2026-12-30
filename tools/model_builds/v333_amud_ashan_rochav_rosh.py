# v333 – סבב הענן 30.12.2026 19:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום קודקוד ושום עצם לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v333_amud_ashan_rochav_rosh.py work/model.blend [--test] [--out X.blend]
#        [--wlo 0.76 --whi 1.10 --wsc 0.05 --h0 106 --h1 172 --hj 30]   (פרמטרים ל-A/B בלבד; ברירות המחדל הן הנוסח שנבחר)
#
# ממצא 152 (ב) (V332a, ריצה 52794654992): מקרוב עמוד העשן עדיין רצועה חלקה ברוחב אחיד; ובהערה 5 של הבודק
#   (data/checker_2026-12-30_v332_ashan.md): הראש נגמר בכיפה מעוגלת וחדה בסוף הרשת.
#   האבחנה: בחומר smoke_maarachah_T104 הרדיוס המנורמל תלוי בגובה רק דרך שיפוע קבוע (Math.008 = 1 + 0.0026·Δz),
#     ולכן הרוחב גדל באחידות; ודעיכת הראש (Map Range.002, z 110→173) ליניארית ואחידה בכל החתך, ולכן הקצה הוא כיפה.
#   התיקון, בחומר בלבד:
#     (1) גלי רוחב איטיים בגובה: רעש חד-ממדי בציר z (קנה 0.05, ~20 אמות לגל) ממופה לתחום 0.76–1.10 ומוכפל בנרמול –
#         העמוד מתעבה ומתדקק לאורכו. רק הרוחב; הציר לא זז ואין הטיה.
#     (2) ראש נמוג: הדעיכה בגובה 106→172 (במקום 110→173) ב-SMOOTHSTEP, והגובה שנכנס אליה מוזז ב‎±(גל השפה × 30) –
#         הקצה העליון נקרע בגלים ואינו כיפה.
#   A/B מקומי 400x600/16 (work/ab_0..2): 0.86–1.10 בקנה 0.035 עם דעיכה 96→171 – הגלים כמעט אינם נראים והראש דק כמחט;
#     0.76–1.10 בקנה 0.05 עם דעיכה 106→172 – העמוד מתעבה ומתדקק לאורכו והראש נמוג (נבחר).
#   בדיקה בסקריפט: גם ברוחב המרבי (×1.10) השפה הרחוקה ביותר בתוך החרוט (כמו ב-v332).
#   לפי הערה 3 של הבודק – הרעש הדק (--wisp) וגל השפה (--bill) של v332 לא הוגדלו: העשן "דאזיל ואתי כדיקלי,
#   ואבדורי לא הוה מיבדר" (יומא כא,ב) – נע כדקל ואינו מתפזר; הגלים כאן ברוחב בלבד, בלי פתילים נפרדים.
#   גבול להמשך (בודק v333, הערה 1): לא להוריד את --wlo מתחת ל-0.76 ולא להעלות את --hj מעל 30 – אחרת העמוד ייראה נקטע או מתפזר.
#   העמוד אינו מוטה ("ולא נצחה הרוח את עמוד העשן", אבות ה,ה; ובברייתא ביומא כא,א: "אין מזיזות אותו ממקומו").
#   הרוחב, הגלים וגובה הדעיכה – הנחות מודל חזותיות, בלי מקור למידה ובלי טענה למידה (data/measures.json: אין גובה ואין רוחב לעמוד במקור).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
def arg(k, d): return float(args[args.index(k) + 1]) if k in args else d
WLO, WHI, WSC = arg('--wlo', 0.76), arg('--whi', 1.10), arg('--wsc', 0.05)
H0, H1, HJ = arg('--h0', 106.0), arg('--h1', 172.0), arg('--hj', 30.0)
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v333test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v333' and not test: print('already v333'); sys.exit(0)
assert sc.get('model_version') == 'v332', sc.get('model_version')

def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     len(o.data.vertices) if o.type == 'MESH' else 0) for o in D.objects}
s0 = snap()
m = D.materials['smoke_maarachah_T104']; T = m.node_tree; N = T.nodes; L = T.links
assert 'v333_w_noise' not in N
sep = N['Separate XYZ']; norm = N['Math.008']; div = N['Math.009']
assert norm.operation == 'ADD' and div.operation == 'DIVIDE'
assert div.inputs[1].links and div.inputs[1].links[0].from_node == norm
hmap = N['Map Range.002']
assert abs(hmap.inputs['From Min'].default_value - 110.0) < 1e-4 and abs(hmap.inputs['From Max'].default_value - 173.0) < 1e-4
assert hmap.inputs['Value'].links[0].from_node == sep
bsub = N['v60_b_sub']; assert bsub.operation == 'SUBTRACT'
# (1) גלי רוחב בגובה
wn = N.new('ShaderNodeTexNoise'); wn.name = 'v333_w_noise'; wn.noise_dimensions = '1D'
wn.inputs['Scale'].default_value = WSC; wn.inputs['Detail'].default_value = 1.0; wn.inputs['Roughness'].default_value = 0.4
L.new(sep.outputs['Z'], wn.inputs['W'])
wr = N.new('ShaderNodeMapRange'); wr.name = 'v333_w_range'; wr.clamp = True
wr.inputs['From Min'].default_value = 0.32; wr.inputs['From Max'].default_value = 0.68
wr.inputs['To Min'].default_value = WLO; wr.inputs['To Max'].default_value = WHI
L.new(wn.outputs['Fac'], wr.inputs['Value'])
wm = N.new('ShaderNodeMath'); wm.name = 'v333_w_mul'; wm.operation = 'MULTIPLY'
L.new(norm.outputs[0], wm.inputs[0]); L.new(wr.outputs['Result'], wm.inputs[1])
L.new(wm.outputs[0], div.inputs[1])
# (2) ראש נמוג וקרוע
hj = N.new('ShaderNodeMath'); hj.name = 'v333_h_jit'; hj.operation = 'MULTIPLY_ADD'
L.new(bsub.outputs[0], hj.inputs[0]); hj.inputs[1].default_value = HJ
L.new(sep.outputs['Z'], hj.inputs[2])
L.new(hj.outputs[0], hmap.inputs['Value'])
hmap.interpolation_type = 'SMOOTHSTEP'
hmap.inputs['From Min'].default_value = H0; hmap.inputs['From Max'].default_value = H1
# בדיקה: גם ברוחב המרבי השפה הרחוקה בתוך החרוט
K1 = N['Map Range'].inputs['From Max'].default_value; BILL = -N['v60_b_mul'].inputs[1].default_value
GROW = N['Math.007'].inputs[1].default_value
for z in (26.0, 60.0, 100.0, 140.0, 174.0):
    wall = 2.6 + (z - 25.6) / 148.9
    edge = (K1 + 0.3 * BILL / 1.4) * (1 + GROW * (z + 0.5 - 26.133)) * WHI
    assert edge < wall, ('העשן נוגע בדופן', z, edge, wall)
assert snap() == s0, 'עצם זז'
m['v333'] = 'עמוד העשן: גלי רוחב איטיים בגובה ×0.76–1.10, וראש נמוג וקרוע 106→172 (ממצא 152 ב); מראה בלבד'
if not test: sc['model_version'] = 'v333'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v333 OK ->', outp, WLO, WHI, WSC, H0, H1, HJ)
