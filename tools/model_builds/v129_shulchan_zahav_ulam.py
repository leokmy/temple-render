# v129 – סבב הענן, 17.12.2026 10:35. מראה בלבד; שום מידה ושום קודקוד לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v129_shulchan_zahav_ulam.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 36 (TP09f): באולם שני שולחנות על פתח הבית – מנחות יא,ז: "שני שלחנות היו באולם מבפנים על פתח הבית, אחד של שיש
#   ואחד של זהב". השולחן הצפוני (shulchan_zahav_ulam_v69, חומר zahav_shulchan_ulam_v69b) נראה בפנורמה כעץ חום-בהיר.
#   בבדיקה החומר הוא כבר זהב פיזיקלי (Base 0.94,0.70,0.30; Metallic 1; Roughness 0.22 אחיד), אבל התיבה חדה וחלקה:
#   היא מחזירה רק את כותלי השיש והרצפה הבהירים, בלי קו אור בשוליים, ולכן נקראת כעץ.
# התיקון בחומר בלבד: (1) צומת Bevel ברדיוס 0.03 אמה לנורמל – שוליים מעוגלים בשיידר בלבד, קו הברקה בכל פינה;
#   (2) חספוס משתנה 0.04–0.10 (זהב מלוטש) ברעש (קנה 6) – כתמי שפשוף; (3) צבע הבסיס נשאר F0 של זהב.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
test = '--test' in args
if sc.get('model_version') == 'v129' and not test: print('already v129'); sys.exit(0)
assert sc.get('model_version') == 'v128', sc.get('model_version')
m = bpy.data.materials['zahav_shulchan_ulam_v69b']
assert [o.name for o in bpy.data.objects if any(s.material == m for s in o.material_slots)] == ['shulchan_zahav_ulam_v69']
T = m.node_tree; N = T.nodes; L = T.links
bsdf = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
bev = N.new('ShaderNodeBevel'); bev.name = bev.label = 'v129_bevel'; bev.location = (-300, -300)
bev.samples = 8; bev.inputs['Radius'].default_value = 0.03
L.new(bev.outputs['Normal'], bsdf.inputs['Normal'])
noi = N.new('ShaderNodeTexNoise'); noi.name = noi.label = 'v129_shifshuf'; noi.location = (-600, 0)
noi.inputs['Scale'].default_value = 6.0; noi.inputs['Detail'].default_value = 3.0
mr = N.new('ShaderNodeMapRange'); mr.name = mr.label = 'v129_rough'; mr.location = (-350, 0)
mr.inputs['From Min'].default_value = 0.35; mr.inputs['From Max'].default_value = 0.65
mr.inputs['To Min'].default_value = 0.04; mr.inputs['To Max'].default_value = 0.10
L.new(noi.outputs['Fac'], mr.inputs['Value']); L.new(mr.outputs['Result'], bsdf.inputs['Roughness'])
if not test:
    sc['model_version'] = 'v129'
bpy.ops.wm.save_mainfile(filepath=f)
print('v129 ok', sc.get('model_version'))
# A/B (640x360, 32 דגימות, מ-(‎-117,46,25.2) אל השולחן): A – v128; B – רדיוס 0.025, חספוס 0.10–0.20 (הבדל קטן);
#   C – רדיוס 0.03, חספוס 0.04–0.10: קו הברקה לאורך שולי הטבלה והרגליים, נקרא כמתכת מלוטשת – נבחר.
