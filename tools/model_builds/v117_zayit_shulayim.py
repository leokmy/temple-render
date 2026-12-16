# v117 – סבב הענן, 16.12.2026 12:55. מראה בלבד; שום מידה ושום גאומטריה לא שונו. רק החומר zayit_alva_v97 (צמרות הזית).
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v117_zayit_shulayim.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 11 (המשך v110–v112): בבדיקת TP20 מראש הר הזיתים (1000,150) הצמרות נקראות כ"פטריות" – גושים חלקים
#   עם קו מתאר אטום, בלי חורים לשמיים. עץ זית אמיתי שקוף בשוליו: אשכולות עלים ורווחים ביניהם.
# התיקון: שקיפות (Alpha) בשולי הצמרת בלבד –
#   * שוליים = Layer Weight (Facing) – פאות שפונות הצידה מן המצלמה; במרכז הגוש (פונה אל המצלמה) הצמרת אטומה.
#   * חורים = רעש בקנה אשכולות (Noise 0.75 על קואורדינטות העצם – כ-1.3 אמה, רווחי אשכולות של זית בוגר; בקנה 2.2 החורים היו קטנים מפיקסל כבר ב-200 אמות), וסף שעולה מ-0 במרכז עד 0.60 בשוליים.
#   * אותה מסכה גם בצל – הצל נעשה מנומר. ההבלטה, הצבע והגאומטריה של v110–v112 לא נגעו.
#   הצמרת לא גדלה; רק מתמעטת בשוליה (הנפח הנראה קטן מעט).
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v117': print('already v117'); sys.exit(0)
assert sc.get('model_version') == 'v116', sc.get('model_version')
m = bpy.data.materials['zayit_alva_v97']; nt = m.node_tree; N = nt.nodes; L = nt.links
bsdf = N['Principled BSDF']; tc = N['Texture Coordinate']
assert not bsdf.inputs['Alpha'].is_linked

lw = N.new('ShaderNodeLayerWeight'); lw.name = 'v117_facing'; lw.inputs['Blend'].default_value = 0.5
mr = N.new('ShaderNodeMapRange'); mr.name = 'v117_shulayim'
mr.inputs['From Min'].default_value = 0.20; mr.inputs['From Max'].default_value = 0.80
mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 0.60
L.new(lw.outputs['Facing'], mr.inputs['Value'])

nz = N.new('ShaderNodeTexNoise'); nz.name = 'v117_ashkolot'
nz.inputs['Scale'].default_value = 0.75; nz.inputs['Detail'].default_value = 4.0; nz.inputs['Roughness'].default_value = 0.6
L.new(tc.outputs['Object'], nz.inputs['Vector'])

gt = N.new('ShaderNodeMath'); gt.name = 'v117_alpha'; gt.operation = 'GREATER_THAN'
L.new(nz.outputs['Fac'], gt.inputs[0]); L.new(mr.outputs['Result'], gt.inputs[1])
L.new(gt.outputs['Value'], bsdf.inputs['Alpha'])

sc['model_version'] = 'v117'
bpy.ops.wm.save_mainfile(filepath=f)
print('v117 ok')
