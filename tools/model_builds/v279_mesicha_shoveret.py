# v279 – סבב הענן 28.12.2026 08:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v279_mesicha_shoveret.py work/model.blend [--test] [--out X.blend]
#
# ממצא 112 (הערת הבודק 1 של v278, ובעין ב-V278a/b, ריצה 52233557696): רשת הסדקים הזוהרים פרושה כמעט אחיד על כל
#   משכב הגחלים fire__ember_bed_T089 ונראית בצהריים כזיגוג סדוק או כעורקי שיש, ולא כגחלים לוחשות; וקו המתאר של
#   המשכב – כתם כהה וחד על הרצפה הלבנה.
#   הסיבה: המסכה השוברת של v278 (Noise קנה 5, סף 0.45–0.62) משאירה פתוח כמעט את כל המשטח; ואין שום הבדל בין הלב לשוליים.
#   התיקון: חומר חדש ember_bed_v279 (עותק של ember_bed_v278; הקודמים נשארים בקובץ, לא נמחקו):
#   (א) המסכה השוברת צרה יותר – סף 0.50–0.66: הסדקים מאירים רק באיים.
#   (ב) שוליים כבים: מרחק אופקי ממרכז המשכב (בקואורדינטות העצם, מעוות ברעש של v278 כדי שהקו לא יהיה עיגול),
#       מ-0.40 מ' הזוהר נחלש ומ-0.72 מ' הוא כבה (קו המתאר במרחק 0.45–0.83 מ', חציון 0.65). הזוהר מוכפל במסכה הזאת.
#   (ג) השוליים אפורים: גורם האפר בבסיס = המקסימום בין מסכת האפר של v276 ובין 0.35×(1-שוליים) – הפחם בשוליים
#       מאפיר, והמעבר אל הרצפה הלבנה רך יותר.
#   המקור לגחלים שנתאכלו: תמיד א,ד; רמב"ם תמידין ומוספין ב,יב. מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז.
#   הגוון, הסדקים והשוליים – הנחת מודל חזותית.
#   הקודקודים והפאות לא משתנים (assert).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v279' and not test: print('already v279'); sys.exit(0)
assert sc.get('model_version') == 'v278', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert me.users == 1 and len(ob.material_slots) == 1
assert ob.material_slots[0].material.name == 'ember_bed_v278'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2

src = D.materials['ember_bed_v278']
m = D.materials.get('ember_bed_v279') or src.copy()
m.name = 'ember_bed_v279'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes; L = nt.links

# (א) מסכה שוברת צרה יותר
bk = N['v278_break']
bk.color_ramp.elements[0].position = 0.50; bk.color_ramp.elements[1].position = 0.66

# (ב) מסכת שוליים
tc = N['v276_coord']
def node(name, kind):
    n = N.get(name) or N.new(kind); n.name = name; return n
sub = node('v279_center', 'ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'
sub.inputs[1].default_value = (cx, cy, 0.0)
L.new(tc.outputs['Object'], sub.inputs[0])
flat = node('v279_flat', 'ShaderNodeVectorMath'); flat.operation = 'MULTIPLY'
flat.inputs[1].default_value = (1.0, 1.0, 0.0)
L.new(sub.outputs['Vector'], flat.inputs[0])
ln = node('v279_len', 'ShaderNodeVectorMath'); ln.operation = 'LENGTH'
L.new(flat.outputs['Vector'], ln.inputs[0])
wob = node('v279_wobble', 'ShaderNodeMath'); wob.operation = 'MULTIPLY_ADD'
L.new(N['v278_warp_noise'].outputs['Fac'], wob.inputs[0])
wob.inputs[1].default_value = 0.18; wob.inputs[2].default_value = -0.09
rad = node('v279_rad', 'ShaderNodeMath'); rad.operation = 'ADD'
L.new(ln.outputs['Value'], rad.inputs[0]); L.new(wob.outputs['Value'], rad.inputs[1])
edge = node('v279_edge', 'ShaderNodeMapRange')
edge.inputs['From Min'].default_value = 0.40; edge.inputs['From Max'].default_value = 0.72
edge.inputs['To Min'].default_value = 1.0; edge.inputs['To Max'].default_value = 0.0
edge.clamp = True
L.new(rad.outputs['Value'], edge.inputs['Value'])
gm2 = node('v279_glow_edge', 'ShaderNodeMix')
gm2.data_type = 'RGBA'; gm2.blend_type = 'MULTIPLY'; gm2.inputs['Factor'].default_value = 1.0
L.new(N['v278_glow_mask'].outputs[2], gm2.inputs[6]); L.new(edge.outputs['Result'], gm2.inputs[7])
L.new(gm2.outputs[2], N['v276_glow'].inputs[6])

# (ג) שוליים אפורים
inv = node('v279_rim', 'ShaderNodeMath'); inv.operation = 'MULTIPLY_ADD'
L.new(edge.outputs['Result'], inv.inputs[0])
inv.inputs[1].default_value = -0.35; inv.inputs[2].default_value = 0.35
mx = node('v279_ash_rim', 'ShaderNodeMath'); mx.operation = 'MAXIMUM'
L.new(N['v276_ash_mask'].outputs['Color'], mx.inputs[0]); L.new(inv.outputs['Value'], mx.inputs[1])
L.new(mx.outputs['Value'], N['v276_base'].inputs['Factor'])
m['v279'] = 'משכב גחלים: מסכה שוברת צרה, שוליים כבים ומאפירים (ממצא 112; מראה בלבד)'

ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v279'] = 'משכב הגחלים בחומר ember_bed_v279 (מסכה שוברת צרה ושוליים כבים; מראה בלבד)'

if not test:
    sc['model_version'] = 'v279'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v279 ok', outp, round(cx, 3), round(cy, 3))
