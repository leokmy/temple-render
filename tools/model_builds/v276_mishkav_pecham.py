# v276 – סבב הענן 28.12.2026 05:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v276_mishkav_pecham.py work/model.blend [--test] [--out X.blend]
#
# ממצא 111 (ענן 28.12 04:35, V275a/b): משכב הגחלים fire__ember_bed_T089 עצמו נראה בשמש כחול חום-כתום מנומר
#   ולא כגחלים. הסיבה: החומר ember_bed_T089 – בסיס 0.06 בחספוס 1.0 (בשמש אפור-חום), והזוהר הכתום בקנה 22
#   ובסף נמוך (0.45–0.62) מכסה כמחצית מן המשטח בכתמים רחבים.
#   המקור לגחלים שנתאכלו: תמיד א,ד; רמב"ם תמידין ומוספין ב,יב ("מן הגחלים שנתאכלו בלב האש"). תמיד ב,ב ורמב"ם ב,יג
#   עוסקים בגריפת הדשן אל התפוח בבוקר; האפר על המשכב בצהריים והגוון – הנחת מודל חזותית (הערות הבודק 1).
#   התיקון: חומר חדש ember_bed_v276 (המקורי נשאר בקובץ, לא נמחק):
#   (א) פחם כהה – בסיס 0.02, חספוס 0.75;
#   (ב) זוהר רק בסדקים – Voronoi בקנה 45 בקואורדינטות העצם, סף 0.60–0.92, עוצמה 1.3;
#   (ג) כתמי אפר אפור-לבן רכים (Noise בקנה 9, פירוט 8, סף 0.55–0.75, עד 80%): הבסיס עובר לאפור והזוהר מתעמם תחת האפר – גחלת שאוכלה.
#   (ד) הצללה חלקה (use_smooth; כבר כך מ-v263, אין שינוי בפועל).
#   הקודקודים והפאות לא משתנים (assert).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v276' and not test: print('already v276'); sys.exit(0)
assert sc.get('model_version') == 'v275', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert me.users == 1 and not ob.modifiers and len(ob.material_slots) == 1
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_T089']
m = D.materials.get('ember_bed_v276') or src.copy()
m.name = 'ember_bed_v276'
nt = m.node_tree; N = nt.nodes; L = nt.links
p = N['Principled BSDF']
coal = (0.020, 0.017, 0.015, 1.0)
ashc = (0.30, 0.29, 0.27, 1.0)
p.inputs['Roughness'].default_value = 0.75
p.inputs['Emission Strength'].default_value = 1.3

tc = N.get('v276_coord') or N.new('ShaderNodeTexCoord'); tc.name = 'v276_coord'
vor = N['Voronoi Texture']; vor.inputs['Scale'].default_value = 45.0
L.new(tc.outputs['Object'], vor.inputs['Vector'])
cr = N['Color Ramp'].color_ramp
cr.elements[1].position = 0.60
cr.elements[2].position = 0.76; cr.elements[2].color = (0.62, 0.12, 0.008, 1.0)
cr.elements[3].position = 0.92

# (ג) מסכת האפר
nz = N.get('v276_ash_noise') or N.new('ShaderNodeTexNoise'); nz.name = 'v276_ash_noise'
nz.inputs['Scale'].default_value = 9.0; nz.inputs['Detail'].default_value = 8.0; nz.inputs['Roughness'].default_value = 0.65
L.new(tc.outputs['Object'], nz.inputs['Vector'])
mk = N.get('v276_ash_mask') or N.new('ShaderNodeValToRGB'); mk.name = 'v276_ash_mask'
mk.color_ramp.elements[0].position = 0.55; mk.color_ramp.elements[1].position = 0.75
mk.color_ramp.elements[1].color = (0.8, 0.8, 0.8, 1.0)
L.new(nz.outputs['Fac'], mk.inputs['Fac'])
base = N.get('v276_base') or N.new('ShaderNodeMix'); base.name = 'v276_base'
base.data_type = 'RGBA'
base.inputs[6].default_value = coal; base.inputs[7].default_value = ashc
L.new(mk.outputs['Color'], base.inputs['Factor'])
L.new(base.outputs[2], p.inputs['Base Color'])
glow = N.get('v276_glow') or N.new('ShaderNodeMix'); glow.name = 'v276_glow'
glow.data_type = 'RGBA'
L.new(N['Color Ramp'].outputs['Color'], glow.inputs[6])
glow.inputs[7].default_value = (0.0, 0.0, 0.0, 1.0)
L.new(mk.outputs['Color'], glow.inputs['Factor'])
L.new(glow.outputs[2], p.inputs['Emission Color'])
m['v276'] = 'משכב גחלים: פחם כהה, זוהר בסדקים, כתמי אפר (ממצא 111; מראה בלבד)'

ob.material_slots[0].material = m
for pg in me.polygons: pg.use_smooth = True
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v276'] = 'משכב הגחלים בחומר ember_bed_v276 (ממצא 111; מראה בלבד)'

if not test:
    sc['model_version'] = 'v276'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v276 ok', outp)
