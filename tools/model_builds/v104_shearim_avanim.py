# v104 – סבב הענן, 16.12.2026 01:35. מראה בלבד; שום מידה ושום גאומטריה לא שונו – רק חומרים.
# שימוש: python3 -I tools/model_builds/v104_shearim_avanim.py work/model.blend   (שומר את הקובץ במקומו)
#
# (א) ממצא 19 (TP06g, ריצה 49665920785): כנפי השערים בכותלי העזרה (g-50/65/80/90/165/170__m_e0a82a, לוחות 20x0.3x20)
#     נראות בחלקן העליון ירוקות-אפורות. הסיבה: חומר 'gold' מתכתי בחספוס 0.14–0.36 מחזיר את השמיים הכחולים כמראה,
#     וזהב כפול כחול נותן ירקרק. הזהב עצמו נכון (מידות ב,ג: "כל השערים שהיו שם נשתנו להיות של זהב חוץ משערי ניקנור").
#     התיקון: חומר נפרד לששת לוחות השערים בלבד (gold_shearim_v104) – העתק של 'gold' בחספוס 0.38–0.56 (זהב מרוקע על עץ,
#     לא מראה) וגיוון חספוס עדין. הכלים שבהיכל (מנורה, שולחן וכו') נשארים ב-'gold' בלי שינוי.
# (ב) ממצא 17 (המשך): הסיד על הכבש ועל המזבח עדיין נקרא כמשטח חלק ב-TP06g – הגיוון של v102 (‎-14%) לא נראה בצל
#     ובפנורמה 2048. מתחת לסיד יש אבנים שלמות (מידות ג,ד: "אבני הכבש והמזבח מבקעת בית כרם... ואבנים שלמות"),
#     והוורונוי של v93 (v93_avanim_shlemot, אבן כאמה) כבר קיים – אבל בליטתו 0.05, כמעט אפס.
#     התיקון: בליטת האבנים 0.05→0.4, והכהיה של עד 13% במישקים שבין האבנים (הסיד שוקע בהם). הלבן נשאר.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v104': print('already v104'); sys.exit(0)
assert sc.get('model_version') == 'v103', sc.get('model_version')

# (א) זהב השערים
g = bpy.data.materials['gold']
gs = g.copy(); gs.name = 'gold_shearim_v104'
N = gs.node_tree.nodes; L = gs.node_tree.links
mr = N['Map Range']
mr.inputs['To Min'].default_value = 0.38
mr.inputs['To Max'].default_value = 0.56
geo = N['Geometry']
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v104_shaar_rough_noise'
nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 3.0
L.new(geo.outputs['Position'], nz.inputs['Vector'])
nzr = N.new('ShaderNodeMapRange'); nzr.name = 'v104_shaar_rough_r'; nzr.clamp = True
nzr.inputs['From Min'].default_value = 0.3; nzr.inputs['From Max'].default_value = 0.7
nzr.inputs['To Min'].default_value = -0.05; nzr.inputs['To Max'].default_value = 0.06
L.new(nz.outputs['Fac'], nzr.inputs['Value'])
add = N.new('ShaderNodeMath'); add.name = 'v104_shaar_rough_add'; add.operation = 'ADD'; add.use_clamp = True
L.new(mr.outputs['Result'], add.inputs[0]); L.new(nzr.outputs['Result'], add.inputs[1])
L.new(add.outputs['Value'], N['Principled BSDF'].inputs['Roughness'])
n_sw = 0
for o in bpy.data.objects:
    if o.name.startswith('g-') and '__m_e0a82a' in o.name:
        for s in o.material_slots:
            if s.material == g: s.material = gs; n_sw += 1
assert n_sw == 6, n_sw

# (ב) אבני השדה מתחת לסיד
m = bpy.data.materials['altar_lime_plaster']
N = m.node_tree.nodes; L = m.node_tree.links
N['v93_avanim_bump'].inputs['Strength'].default_value = 0.4
vor = N['v93_avanim_shlemot']
jr = N.new('ShaderNodeMapRange'); jr.name = 'v104_mishkim_r'; jr.clamp = True
jr.inputs['From Min'].default_value = 0.0; jr.inputs['From Max'].default_value = 0.08
jr.inputs['To Min'].default_value = 0.87; jr.inputs['To Max'].default_value = 1.0
L.new(vor.outputs['Distance'], jr.inputs['Value'])
mul2 = N['v102_sid_mul2']
jm = N.new('ShaderNodeMath'); jm.name = 'v104_mishkim_mul'; jm.operation = 'MULTIPLY'
# מכפילים את מקדם הגיוון של v102 בהכהיית המישקים
out_links = [(l.to_node, l.to_socket) for l in mul2.outputs['Value'].links]
assert out_links, 'v102_sid_mul2 not linked'
L.new(mul2.outputs['Value'], jm.inputs[0]); L.new(jr.outputs['Result'], jm.inputs[1])
for tn, ts in out_links:
    L.new(jm.outputs['Value'], ts)

sc['model_version'] = 'v104'
bpy.ops.wm.save_mainfile(filepath=f)
print('saved v104; gates switched', n_sw)
