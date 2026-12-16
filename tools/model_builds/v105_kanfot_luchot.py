# v105 – סבב הענן, 16.12.2026 02:34. מראה בלבד; שום מידה ושום גאומטריה לא שונו – רק החומר gold_shearim_v104.
# שימוש: python3 -I tools/model_builds/v105_kanfot_luchot.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 19 (המשך): "כנפי השערים לוח שטוח אחד 20x0.3x20". בדיקה בהטלת קרניים (ענן 02:34) הראתה שאין זה לוח אחד:
#   כל עצם g-*__m_e0a82a הוא שתי רצועות זהב ברוחב 5 אמות וגובה 20 משני צדי פתח של 10 אמות (רחבן עשר, מידות ב,ג) –
#   כלומר שתי כנפות פתוחות, מקופלות אל פני הכותל. הן חלקות לגמרי, ולכן נקראות כטפט זהב ולא כדלתות.
# התיקון: בליטה (bump) של מסגרת דלת – שני מזוזות-אורך ברוחב ~0.45 אמה, ורצועות רוחב בראש, בתחתית, ב-5, 10 ו-15 אמות
#   (ארבעה פנלים בכל כנף), וחספוס מעט גבוה יותר בתוך הפנלים כדי שהמסגרת תבלוט באור. חלוקת הפנלים אינה מן המקורות
#   (המשנה אינה מתארת את פנים הכנפות) – היא מראה של דלת עץ מצופה זהב, ואינה משנה שום מידה.
# הקואורדינטות: Generated (0..1 על תיבת העצם), כפול 20 – אמות. כל ששת העצמים 20 אמות ב-x ו-20 ב-z (נבדק).
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v105': print('already v105'); sys.exit(0)
assert sc.get('model_version') == 'v104', sc.get('model_version')

m = bpy.data.materials['gold_shearim_v104']
N = m.node_tree.nodes; L = m.node_tree.links
bsdf = N['Principled BSDF']

def node(t, name, **kw):
    n = N.new(t); n.name = 'v105_' + name
    for k, v in kw.items(): setattr(n, k, v)
    return n

def math(name, op, a=None, b=None):
    n = node('ShaderNodeMath', name, operation=op)
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]

tc = node('ShaderNodeTexCoord', 'tc')
sep = node('ShaderNodeSeparateXYZ', 'sep')
L.new(tc.outputs['Generated'], sep.inputs[0])
X = math('X', 'MULTIPLY', sep.outputs['X'], 20.0)
Z = math('Z', 'MULTIPLY', sep.outputs['Z'], 20.0)
# מרחק אל קצה הכנף (כנף = 5 אמות): min(lx, 5-lx)
lx = math('lx', 'FLOORED_MODULO', X, 5.0)
dx = math('dx', 'MINIMUM', lx, math('5mlx', 'SUBTRACT', 5.0, lx))
# מרחק אל הרצועה הקרובה (כל 5 אמות בגובה): min(lz, 5-lz)
lz = math('lz', 'FLOORED_MODULO', Z, 5.0)
dz = math('dz', 'MINIMUM', lz, math('5mlz', 'SUBTRACT', 5.0, lz))
d = math('d', 'MINIMUM', dx, dz)
mr = node('ShaderNodeMapRange', 'frame', interpolation_type='SMOOTHSTEP')
L.new(d, mr.inputs['Value'])
mr.inputs['From Min'].default_value = 0.40; mr.inputs['From Max'].default_value = 0.52
mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
frame = mr.outputs['Result']   # 1 = מסגרת בולטת, 0 = פנל שקוע

bump = node('ShaderNodeBump', 'bump')
bump.inputs['Strength'].default_value = 0.6
bump.inputs['Distance'].default_value = 0.08
L.new(frame, bump.inputs['Height'])
old_n = bsdf.inputs['Normal'].links[0].from_socket if bsdf.inputs['Normal'].is_linked else None
if old_n is not None: L.new(old_n, bump.inputs['Normal'])
L.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

# חספוס: הפנלים +0.06 (המסגרת המשופשפת מבריקה מעט יותר)
r_old = bsdf.inputs['Roughness'].links[0].from_socket
panel = math('panel', 'SUBTRACT', 1.0, frame)
r_new = math('rough', 'MULTIPLY_ADD', panel, 0.06)
N['v105_rough'].inputs[2].default_value = 0.0
L.new(r_old, N['v105_rough'].inputs[2])
L.new(r_new, bsdf.inputs['Roughness'])

sc['model_version'] = 'v105'
bpy.ops.wm.save_mainfile(filepath=f)
print('v105 saved', f)
