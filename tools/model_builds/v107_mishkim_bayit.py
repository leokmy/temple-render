# v107 – סבב הענן, 16.12.2026 04:35. מראה בלבד; שום מידה ושום גאומטריה לא שונו – רק החומר bayit_marble_white.
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v107_mishkim_bayit.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 21 (המשך מ-v106): בשיש כותלי הבית והאולם יש רק נדבכים אופקיים (כל 2 אמות, מתמונת T-133), ואין מישקים אנכיים –
#   הכותל נראה כלוחות פס ארוכים ולא כבניין אבנים. אבנים יש להן ראשים, וכל בניין גזית נבנה בחילוף מישקים.
# התיקון: מישקים אנכיים בכל נדבך, אורך אבן 6 אמות, בחילוף חצי אבן בין נדבך לנדבך; עובי מישק 0.08 אמה בגוון המישקים
#   של התמונה; וגיוון גוון קל לכל אבן (±3%). הציר האופקי נבחר לפי הנורמל (X לכותל שפניו לצפון/דרום, Y לכותל
#   שפניו למזרח/מערב); בפאות אופקיות (נורמל Z) אין מישקים.
# אורך האבן – מראה בלבד, בלי מקור במשנה (בבא בתרא ד,א: "בנין הורדוס... באבני שיש" – לא נמסר אורך). הצבע לא שונה.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v107': print('already v107'); sys.exit(0)
assert sc.get('model_version') == 'v106', sc.get('model_version')
m = bpy.data.materials['bayit_marble_white']; nt = m.node_tree; N = nt.nodes; L = nt.links
STONE_L, ROW_H, JOINT_W, ROW_PHASE = 6.0, 2.0, 0.08, 0.06
JOINT_COL = (0.50, 0.50, 0.51, 1.0)

def node(t, x, y, **kw):
    n = N.new(t); n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math(op, x, y, a=None, b=None):
    n = node('ShaderNodeMath', x, y, operation=op)
    if a is not None: n.inputs[0].default_value = a
    if b is not None: n.inputs[1].default_value = b
    return n

geo = N['Geometry']
sep_p = node('ShaderNodeSeparateXYZ', -1400, -900); L.new(geo.outputs['Position'], sep_p.inputs[0])
sep_n = node('ShaderNodeSeparateXYZ', -1400, -1100); L.new(geo.outputs['Normal'], sep_n.inputs[0])
ax = math('ABSOLUTE', -1200, -1100); L.new(sep_n.outputs[0], ax.inputs[0])
ay = math('ABSOLUTE', -1200, -1180); L.new(sep_n.outputs[1], ay.inputs[0])
az = math('ABSOLUTE', -1200, -1260); L.new(sep_n.outputs[2], az.inputs[0])
use_y = math('GREATER_THAN', -1000, -1100); L.new(ax.outputs[0], use_y.inputs[0]); L.new(ay.outputs[0], use_y.inputs[1])
# u = mix(X, Y, use_y)
mixu = node('ShaderNodeMix', -800, -900, data_type='FLOAT')
L.new(use_y.outputs[0], mixu.inputs['Factor']); L.new(sep_p.outputs[0], mixu.inputs[2]); L.new(sep_p.outputs[1], mixu.inputs[3])
# row = floor((z - phase)/ROW_H)
zr = math('SUBTRACT', -1000, -800, b=ROW_PHASE); L.new(sep_p.outputs[2], zr.inputs[0])
zd = math('DIVIDE', -850, -800, b=ROW_H); L.new(zr.outputs[0], zd.inputs[0])
row = math('FLOOR', -700, -800); L.new(zd.outputs[0], row.inputs[0])
par = math('FLOORED_MODULO', -550, -800, b=2.0)  # זוגיות הנדבך (0/1)
L.new(row.outputs[0], par.inputs[0])
off = math('MULTIPLY', -400, -800, b=STONE_L / 2); L.new(par.outputs[0], off.inputs[0])
us = math('ADD', -600, -950); L.new(mixu.outputs[0], us.inputs[0]); L.new(off.outputs[0], us.inputs[1])
d = math('FLOORED_MODULO', -400, -950, b=STONE_L); L.new(us.outputs[0], d.inputs[0])
j = math('LESS_THAN', -250, -950, b=JOINT_W); L.new(d.outputs[0], j.inputs[0])
notflat = math('LESS_THAN', -250, -1150, b=0.5); L.new(az.outputs[0], notflat.inputs[0])
jm = math('MULTIPLY', -100, -1000); L.new(j.outputs[0], jm.inputs[0]); L.new(notflat.outputs[0], jm.inputs[1])
# per-stone tone: white noise on (stone index, row)
sid = math('DIVIDE', -400, -1250, b=STONE_L); L.new(us.outputs[0], sid.inputs[0])
sidf = math('FLOOR', -250, -1250); L.new(sid.outputs[0], sidf.inputs[0])
comb = node('ShaderNodeCombineXYZ', -100, -1250); L.new(sidf.outputs[0], comb.inputs[0]); L.new(row.outputs[0], comb.inputs[1])
L.new(use_y.outputs[0], comb.inputs[2])
wn = node('ShaderNodeTexWhiteNoise', 50, -1250, noise_dimensions='3D'); L.new(comb.outputs[0], wn.inputs['Vector'])
tone = node('ShaderNodeMapRange', 200, -1250); tone.inputs['To Min'].default_value = 0.97; tone.inputs['To Max'].default_value = 1.03
L.new(wn.outputs['Value'], tone.inputs['Value'])
toned = node('ShaderNodeMix', 400, -900, data_type='RGBA', blend_type='MULTIPLY')
toned.inputs['Factor'].default_value = 1.0
src = N['Mix.001']
bsdf_in = N['Principled BSDF'].inputs['Base Color']
for l in list(bsdf_in.links): L.remove(l)
L.new(src.outputs['Result'], toned.inputs[6])
L.new(tone.outputs['Result'], toned.inputs[7])
joint = node('ShaderNodeMix', 600, -900, data_type='RGBA', blend_type='MIX')
L.new(jm.outputs[0], joint.inputs['Factor']); L.new(toned.outputs[2], joint.inputs[6]); joint.inputs[7].default_value = JOINT_COL
L.new(joint.outputs[2], bsdf_in)
sc['model_version'] = 'v107'
bpy.ops.wm.save_mainfile(filepath=f)
print('v107 saved')
