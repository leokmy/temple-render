# v192 – סבב הענן 22.12.2026 08:35. מראה בלבד; שום מידה, מקום, רשת או שם של עצם לא זזו.
# הממצא (V191b, ריצה 50983166654): ציפוי הזהב בחזית האולם (gold_ulam_chazit_v79) נראה מקרוב כצבע צהוב שטוח – בלי ברק של מתכת
#   ובלי השתקפות שמים.
# הסיבה: מתכתיות 1.0 כבר הייתה. אבל (א) החספוס 0.22–0.38 מטשטש את השמים לאור אחיד; (ב) כל הלוחות באותו מישור מדויק, ולכן כל
#   החזית "רואה" אותה נקודה בשמים ונצבעת בגוון אחד; (ג) צבע הבסיס (0.64,0.32,0.022) כתום-כהה ורווי, רחוק מזהב אמיתי.
# התיקון (בחומר בלבד):
#   1. חספוס 0.22–0.38 → 0.14–0.26 (זהב מלוטש; ההבדל העדין בין לוח ללוח של v85 נשאר).
#   2. הטיה זעירה וקבועה לכל לוח (עד כ-0.6°): רעש לבן לפי מספר הלוח (אותה רשת של 5 אמות, v79_luchot) מוסף לנורמל. כך כל לוח
#      משקף חלק אחר של השמים, כמו ציפוי אמיתי שאינו מישור אחד. בלי שינוי ברשת.
#   3. צבע הבסיס לא שונה: measure_guard נועל אותו (v85, ‏0.64/0.32/0.022). ניסיון ל-(0.86,0.58,0.16), קרוב יותר לזהב אמיתי, נכשל
#      בבדיקה ולא נכנס. שינוי כזה רק באישור מיכאל (נרשם כשאלה).
# ועוד, לפי הבודק של v191: בתכונה tikra_ulam_v190 ההפניה 'הגג ב-112 (M166)' מוחלפת ב-(M164 מעזיבה, M049 גובה הבית). M166 הוא המעקה.
# A/B מקומי (V191b, ‏480x270/16): הטיה 0.05 וחספוס 0.10–0.20 – לוח שחמט וגוון ירקרק; 0.012/0.17–0.30 – כמעט כמו קודם;
#   נבחר 0.02/0.14–0.26 – ברק עדין, מעבר מבהיר למעלה לכהה למטה, הבדל קטן בין לוחות.
# מקור לציפוי: מידות ד,א ("שכל הבית טוח בזהב חוץ מאחר הדלתות"); כלל הפרויקט "ציפוי הזהב בחזית האולם נשאר".
# מוכנות ל-VR: בלי פוליגונים ובלי מרקמי תמונה חדשים (צמתים פרוצדורליים בלבד).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v192_zahav_chazit_barak.py work/model.blend [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v192': print('already v192'); sys.exit(0)
assert sc.get('model_version') == 'v191', sc.get('model_version')

# פרמטרים (משתני סביבה – רק לבדיקות A/B; ברירת המחדל היא הגרסה)
R_MIN = float(os.environ.get('V192_RMIN', '0.14')); R_MAX = float(os.environ.get('V192_RMAX', '0.26'))
TILT = float(os.environ.get('V192_TILT', '0.02'))
BASE = tuple(float(x) for x in os.environ.get('V192_BASE', '0.64,0.32,0.022').split(','))

m = bpy.data.materials['gold_ulam_chazit_v79']; nt = m.node_tree; N = nt.nodes; L = nt.links
p = N['Principled BSDF']; br = N['v79_luchot']; mr = N['Map Range']; rgb = N['v85_zahav_basis']
assert abs(p.inputs['Metallic'].default_value - 1.0) < 1e-6
assert abs(mr.inputs['To Min'].default_value - 0.22) < 1e-6 and abs(mr.inputs['To Max'].default_value - 0.38) < 1e-6
assert br.offset == 0.0
# 1. חספוס
mr.inputs['To Min'].default_value = R_MIN; mr.inputs['To Max'].default_value = R_MAX
# 3. צבע בסיס
rgb.outputs[0].default_value = (*BASE, 1.0)
# 2. הטיה לכל לוח: cell = floor(V * scale), V = הקלט של v79_luchot (x+y, z, 0)
vin = br.inputs['Vector'].links[0].from_socket
scl = br.inputs['Scale'].default_value
mul = N.new('ShaderNodeVectorMath'); mul.name = 'v192_cell_scale'; mul.operation = 'SCALE'; mul.inputs['Scale'].default_value = scl
fl = N.new('ShaderNodeVectorMath'); fl.name = 'v192_cell_floor'; fl.operation = 'FLOOR'
wn = N.new('ShaderNodeTexWhiteNoise'); wn.name = 'v192_cell_rnd'; wn.noise_dimensions = '3D'
sub = N.new('ShaderNodeVectorMath'); sub.name = 'v192_rnd_center'; sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0.5)
tl = N.new('ShaderNodeVectorMath'); tl.name = 'v192_tilt'; tl.operation = 'SCALE'; tl.inputs['Scale'].default_value = TILT
add = N.new('ShaderNodeVectorMath'); add.name = 'v192_normal_add'; add.operation = 'ADD'
nrm = N.new('ShaderNodeVectorMath'); nrm.name = 'v192_normal_norm'; nrm.operation = 'NORMALIZE'
L.new(vin, mul.inputs[0]); L.new(mul.outputs[0], fl.inputs[0]); L.new(fl.outputs[0], wn.inputs['Vector'])
L.new(wn.outputs['Color'], sub.inputs[0]); L.new(sub.outputs[0], tl.inputs[0])
bumpN = p.inputs['Normal'].links[0].from_socket
L.new(bumpN, add.inputs[0]); L.new(tl.outputs[0], add.inputs[1]); L.new(add.outputs[0], nrm.inputs[0])
L.new(nrm.outputs[0], p.inputs['Normal'])
U = bpy.data.objects['ulam__m_ffffff_0.00_0.60_tex']
t = U['tikra_ulam_v190']; assert '(M166)' in t
U['tikra_ulam_v190'] = t.replace('הגג עצמו ב-112 (M166).', 'הגג עצמו ב-112 (M164 מעזיבה; M049 גובה הבית 100). המעקה מעליו – M166.')
m['v192'] = 'חספוס %.2f–%.2f, הטיה לכל לוח %.3f, בסיס %s – מראה בלבד' % (R_MIN, R_MAX, TILT, BASE)

sc['model_version'] = 'v192'
bpy.ops.wm.save_mainfile(filepath=outp)
print('saved v192', outp)
