# v148 – סבב הענן, 18.12.2026 12:35. מראה בלבד: שום קודקוד, שום עצם ושום מידה לא שונו.
#   שונה רק החומר v144_gazit_lishkot (כותלי ארבע הלשכות שבעזרת הנשים: etzim, shmanya, nezirim, metzoraim).
# ממצא 50 (ענן 12:35): אותה בעיה של ממצא 49 ב גם בחומר הלשכות – שלוש תמונות השיש marble_01 (צבע, חספוס, בליטה)
#   מוטלות ב-BOX, ולוחות התמונה עם מישקיהם חוצים את אבני רשת v127. התיקון כמו ב-v147:
#   (1) כל אבן ברשת v127 דוגמת את שלוש התמונות מתוך לוח אחד (אחד מארבעה, באקראי לפי v127_white) בהטלה שטוחה
#   לפי v144_fu/fv שבתא; (2) תרומת herod_tex לחומר הזה מתאפסת (herod_mul ו-herod_bump 0).
#   גיוון הגוון (v127) והשוליים המסותתים (v144) נשארים. חומרים אחרים לא שונו.
# מקור: מידות ב,ה; רמב"ם בית הבחירה א,ח. צורת הסיתות – מראה בלבד, לפי שרידי הכותל.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v148' and not test: print('already v148'); sys.exit(0)
assert sc.get('model_version') == 'v147', sc.get('model_version')
m = bpy.data.materials['v144_gazit_lishkot']
users = sorted(o.name.split('__')[0] for o in bpy.data.objects if any(s.material == m for s in o.material_slots))
assert users == ['etzim', 'metzoraim', 'nezirim', 'shmanya'], users
N = m.node_tree.nodes; L = m.node_tree.links
[i for i in N['herod_mul'].inputs if i.identifier == 'Factor_Float'][0].default_value = 0.0
N['herod_bump'].inputs['Strength'].default_value = 0.0
def node(t, name, x, y, **kw):
    n = N.new(t); n.name = n.label = name; n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
# אותם ארבעה לוחות כמו ב-v147 (תמונת marble_01, 2048x2048, בתוך המישקים): (u0, v0, רוחב, גובה)
TILES = [(0.040, 0.810, 0.280, 0.175), (0.075, 0.575, 0.370, 0.200),
         (0.325, 0.335, 0.245, 0.200), (0.335, 0.020, 0.215, 0.280)]
rp = node('ShaderNodeValToRGB', 'v148_tile_pick', 300, -2700)
cr = rp.color_ramp; cr.interpolation = 'CONSTANT'
while len(cr.elements) < 4: cr.elements.new(0.5)
for i, (e, t) in enumerate(zip(cr.elements, TILES)): e.position = i * 0.25; e.color = t
L.new(N['v127_white'].outputs['Value'], rp.inputs['Fac'])
sep = node('ShaderNodeSeparateColor', 'v148_tile_sep', 560, -2700)
L.new(rp.outputs['Color'], sep.inputs['Color'])
mu = node('ShaderNodeMath', 'v148_u', 760, -2650, operation='MULTIPLY_ADD')
L.new(N['v144_fu'].outputs[0], mu.inputs[0]); L.new(sep.outputs['Blue'], mu.inputs[1]); L.new(sep.outputs['Red'], mu.inputs[2])
mv = node('ShaderNodeMath', 'v148_v', 760, -2800, operation='MULTIPLY_ADD')
L.new(N['v144_fv'].outputs[0], mv.inputs[0]); L.new(rp.outputs['Alpha'], mv.inputs[1]); L.new(sep.outputs['Green'], mv.inputs[2])
uv = node('ShaderNodeCombineXYZ', 'v148_uv', 960, -2700)
L.new(mu.outputs[0], uv.inputs['X']); L.new(mv.outputs[0], uv.inputs['Y'])
for nm in ('Image Texture', 'Image Texture.001', 'Image Texture.002'):
    tx = N[nm]; assert 'marble_01' in tx.image.name, tx.image.name
    for l in [l for l in L if l.to_node == tx and l.to_socket.name == 'Vector']: L.remove(l)
    tx.projection = 'FLAT'; L.new(uv.outputs['Vector'], tx.inputs['Vector'])
if test:
    bpy.ops.wm.save_mainfile(filepath=f.replace('.blend', '_test.blend')); print('test saved'); sys.exit(0)
sc['model_version'] = 'v148'
bpy.ops.wm.save_mainfile(filepath=f)
print('v148 ok')
