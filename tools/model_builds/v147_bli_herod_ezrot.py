# v147 – סבב הענן, 18.12.2026 11:34. מראה בלבד: שום קודקוד, שום עצם ושום מידה לא שונו.
#   שונה רק החומר v145_gazit_ezrot (הכותלים הגבוהים של עזרת הנשים והעזרה: en__/azara__ 0.90).
# ממצא 49 ב (ענן 10:35, TP18f): גם אחרי v146 (herod_mul 0.30, herod_bump 0.12) נראים מקרוב באמצע האבנים קווי המישק
#   שבתמונת המרקם T-056 (herod_tex, הטלת BOX, רשת משלה שאינה רשת v126).
#   בבדיקת A/B התברר שגם בלי herod_tex ובלי מישק v146 הקווים נשארים: המקור העיקרי הוא תמונת השיש marble_01
#   (צבע, חספוס, בליטה) – תמונה של לוחות מרובעים עם מישקים משלה (ארבעה נדבכים בכל חזרה, הטלת BOX בקנה 0.2).
#   התיקון (1): כל אבן ברשת v126 דוגמת את שלוש תמונות השיש מתוך לוח אחד בלבד בתמונה (אחד מארבעה לוחות גדולים,
#   נבחר באקראי לכל אבן לפי v126_white), בהטלה שטוחה לפי הקואורדינטות המקומיות שבתא (v145_fu/fv) – שום מישק
#   של התמונה אינו חוצה אבן. (2) תרומת herod_tex לחומר הזה מתאפסת – herod_mul 0.30→0, herod_bump 0.12→0. פני האבן נשארים עם השיש
#   (marble_01: צבע, חספוס ובליטה), גיוון הגוון לכל אבן (v126), השוליים המסותתים (v145) והמישק (v146) – רשת אחת בלבד.
#   חומרים אחרים שמשתמשים בתמונה T-056 לא שונו.
# מקור: מידות ב,ה; רמב"ם בית הבחירה א,ח. צורת הסיתות והמישק – מראה בלבד, לפי שרידי הכותל.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v147' and not test: print('already v147'); sys.exit(0)
assert sc.get('model_version') == 'v146', sc.get('model_version')
m = bpy.data.materials['v145_gazit_ezrot']
users = [o.name for o in bpy.data.objects if any(s.material == m for s in o.material_slots)]
assert sorted(users) == ['azara__m_ffffff_0.00_0.90_tex', 'en__m_ffffff_0.00_0.90_tex'], users
N = m.node_tree.nodes
[i for i in N['herod_mul'].inputs if i.identifier == 'Factor_Float'][0].default_value = 0.0
N['herod_bump'].inputs['Strength'].default_value = 0.0
T = m.node_tree; L = T.links
def node(t, name, x, y, **kw):
    n = N.new(t); n.name = n.label = name; n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
# ארבעה לוחות בתמונה (2048x2048, בתוך המישקים, עם שוליים פנימיים): (u0, v0, רוחב, גובה) ביחידות UV
TILES = [(0.040, 0.810, 0.280, 0.175), (0.075, 0.575, 0.370, 0.200),
         (0.325, 0.335, 0.245, 0.200), (0.335, 0.020, 0.215, 0.280)]
rp = node('ShaderNodeValToRGB', 'v147_tile_pick', 300, -2700)
cr = rp.color_ramp; cr.interpolation = 'CONSTANT'
while len(cr.elements) < 4: cr.elements.new(0.5)
for i, (e, t) in enumerate(zip(cr.elements, TILES)): e.position = i * 0.25; e.color = t
L.new(N['v126_white'].outputs['Value'], rp.inputs['Fac'])
sep = node('ShaderNodeSeparateColor', 'v147_tile_sep', 560, -2700)
L.new(rp.outputs['Color'], sep.inputs['Color'])
mu = node('ShaderNodeMath', 'v147_u', 760, -2650, operation='MULTIPLY_ADD')
L.new(N['v145_fu'].outputs[0], mu.inputs[0]); L.new(sep.outputs['Blue'], mu.inputs[1]); L.new(sep.outputs['Red'], mu.inputs[2])
mv = node('ShaderNodeMath', 'v147_v', 760, -2800, operation='MULTIPLY_ADD')
L.new(N['v145_fv'].outputs[0], mv.inputs[0]); L.new(rp.outputs['Alpha'], mv.inputs[1]); L.new(sep.outputs['Green'], mv.inputs[2])
uv = node('ShaderNodeCombineXYZ', 'v147_uv', 960, -2700)
L.new(mu.outputs[0], uv.inputs['X']); L.new(mv.outputs[0], uv.inputs['Y'])
for nm in ('Image Texture', 'Image Texture.001', 'Image Texture.002'):
    tx = N[nm]; assert 'marble_01' in tx.image.name, tx.image.name
    for l in [l for l in L if l.to_node == tx and l.to_socket.name == 'Vector']: L.remove(l)
    tx.projection = 'FLAT'; L.new(uv.outputs['Vector'], tx.inputs['Vector'])
if test:
    bpy.ops.wm.save_mainfile(filepath=f.replace('.blend', '_test.blend')); print('test saved'); sys.exit(0)
sc['model_version'] = 'v147'
bpy.ops.wm.save_mainfile(filepath=f)
print('v147 ok')
