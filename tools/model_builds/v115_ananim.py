# v115 – סבב הענן, 16.12.2026 10:45. מראה בלבד; שום מידה ושום גאומטריה לא שונו. רק עולם השמיים (world 'sky'), קרני מצלמה בלבד.
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v115_ananim.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 23 (TP11g, ריצה 49746629096, v114): העננים נראים ככתמים חומים-אפורים מלוכלכים, כהים מן השמיים הכחולים שסביבם.
# הסיבה: צבע הענן במיקס (Mix B) קבוע (1.6,1.5,1.4) כפול עוצמת הרקע 0.1 = קרינה 0.16 – פחות מן השמיים של Sky Texture
#   בבוקר, ולכן הענן "כהה" ולא מואר. אין תלות בשמש: גם בשקיעה ובבוקר אותו אפור.
# התיקון: צבע הענן נגזר מן השמיים עצמם – צבע Sky Texture בהסרת רוויה (0.12) כפול 2.4 (ענן מואר בהיר מן השמיים, ובשקיעה
#   מתחמם ומתכהה עם השמיים), ובליבות העבות (צפיפות גבוהה) הכהיה עד 30% (תחתית ענן אפורה). המסכה (רעש, גבול האופק,
#   Is Camera Ray) לא שונתה – התאורה של הסצנה לא משתנה.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v115': print('already v115'); sys.exit(0)
assert sc.get('model_version') == 'v114', sc.get('model_version')
nt = bpy.data.worlds['sky'].node_tree; N = nt.nodes; L = nt.links
sky = N['Sky Texture']; mix = N['Mix']; mr = N['Map Range']
B = [i for i in mix.inputs if i.name == 'B' and i.type == 'RGBA'][0]
assert not B.is_linked
hs = N.new('ShaderNodeHueSaturation'); hs.name = 'v115_anan_desat'
hs.inputs['Saturation'].default_value = 0.12; hs.inputs['Value'].default_value = 1.0
L.new(sky.outputs['Color'], hs.inputs['Color'])
g = N.new('ShaderNodeVectorMath'); g.name = 'v115_anan_gain'; g.operation = 'SCALE'
g.inputs['Scale'].default_value = 2.4
L.new(hs.outputs['Color'], g.inputs[0])
# הכהיה בליבה: k = 1 - 0.3*density
k = N.new('ShaderNodeMath'); k.name = 'v115_anan_core'; k.operation = 'MULTIPLY_ADD'
L.new(mr.outputs['Result'], k.inputs[0]); k.inputs[1].default_value = -0.3; k.inputs[2].default_value = 1.0
s2 = N.new('ShaderNodeVectorMath'); s2.name = 'v115_anan_shade'; s2.operation = 'SCALE'
L.new(g.outputs['Vector'], s2.inputs[0]); L.new(k.outputs['Value'], s2.inputs['Scale'])
L.new(s2.outputs['Vector'], B)
sc['model_version'] = 'v115'
bpy.ops.wm.save_mainfile(filepath=f)
print('v115 ok')
