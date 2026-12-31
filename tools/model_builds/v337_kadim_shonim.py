# v337 – סבב הענן 31.12.2026 13:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודים קיימים אינם זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v337_kadim_shonim.py work/model.blend [--test] [--out X.blend]
#
# ממצא (TP25i, ריצה 52932590615): כדי היין והשמן בלשכת בית שמניה (v132; מידות ב,ה; רמב"ם בית הבחירה ה,ח) זהים בצורה
#   ובגוון ועומדים בשורה ישרה מדי – נראה כמופע אחד משוכפל.
# התיקון (102 הכדים v132_kad_*, דרך matrix_world בלבד – הרשת עצמה לא נגעה):
#   (1) צורה: כל כד מוקטן סביב מרכז בסיסו, ברוחב 0.88–1.0 ובגובה 0.86–1.0 (רק הקטנה – אין התנגשות עם השכן);
#   (2) נטייה קלה עד 1.5° וסיבוב סביב צירו; (3) הזזה קטנה (עד 0.10 אמה) בניצב לשורה בלבד – הרווח בין השורות 1.35;
#   (4) גוון: לכל כד גוון (±0.025) ורוויה (0.8–1.15) משלו, מעבר לבהירות שהייתה (Object Info › Random);
#   (5) כ-40% מן הכדים מקבלים מכסה חרס (פקק) – עצמים חדשים בלבד.
#   מספר הכדים, גודלם וסידורם – הנחת הדגם (כבר ב-v132), בלי מקור למידה ובלי טענה למידה.
import bpy, bmesh, sys, random, math
from mathutils import Vector, Matrix
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v337test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v337' and not test: print('already v337'); sys.exit(0)
assert sc.get('model_version') == 'v336', sc.get('model_version')
R = random.Random(337); FLOOR = 6.0
jars = sorted([o for o in D.objects if o.name.startswith('v132_kad_') and o.type == 'MESH'], key=lambda o: o.name)
assert len(jars) == 102, len(jars)
def snap():
    return {o.name: tuple(round(c, 5) for r in o.matrix_world for c in r) for o in D.objects if not o.name.startswith(('v132_kad_', 'v337_mikse_'))}
def verts():
    return {o.name: tuple(round(c, 5) for v in o.data.vertices for c in v.co) for o in jars}
s0, v0 = snap(), verts()
col = jars[0].users_collection[0]
M = D.materials['v132_kad_cheres']
for k, o in enumerate(jars):
    assert all(abs(c - (1.0 if i % 5 == 0 else 0.0)) < 1e-6 for i, c in enumerate(c for r in o.matrix_world for c in r)), o.name
    xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
    c = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, FLOOR)); h = max(zs) - FLOOR
    sxy = R.uniform(0.88, 1.0); sz = R.uniform(0.86, 1.0)
    tilt = math.radians(R.uniform(0, 1.5)); tdir = R.uniform(0, 2 * math.pi); yaw = R.uniform(0, 2 * math.pi)
    d = R.uniform(-0.10, 0.10)
    off = Vector((0, d, 0)) if k < 66 else Vector((d, 0, 0))   # 0–65 לאורך הכותל הדרומי, 66–101 לאורך המערבי (v132)
    axis = Vector((math.cos(tdir), math.sin(tdir), 0))
    o.matrix_world = (Matrix.Translation(c + off) @ Matrix.Rotation(tilt, 4, axis) @ Matrix.Rotation(yaw, 4, 'Z')
                      @ Matrix.Diagonal((sxy, sxy, sz, 1.0)) @ Matrix.Translation(-c))
    if R.random() < 0.4:   # מכסה חרס על פי הכד (צוואר ברדיוס 0.13h בגובה 1.30h – v132)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.15 * h / 1.30, radius2=0.11 * h / 1.30, depth=0.05 * h,
                              matrix=Matrix.Translation((c.x, c.y, FLOOR + h + 0.025 * h)))
        me = D.meshes.new('v337_mikse_%03d' % k); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        lid = D.objects.new('v337_mikse_%03d' % k, me); me.materials.append(M); col.objects.link(lid)
        lid.matrix_world = o.matrix_world.copy()
# גוון ורוויה לכל כד
T = M.node_tree; N = T.nodes; L = T.links
b = N['Principled BSDF']; vm = N['Vector Math']; ob = N['Object Info']
assert b.inputs['Base Color'].links[0].from_node == vm
r2 = N.new('ShaderNodeMath'); r2.operation = 'MULTIPLY'; r2.inputs[1].default_value = 7.31; r2.name = r2.label = 'v337_r2'
L.new(ob.outputs['Random'], r2.inputs[0])
fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; fr.name = fr.label = 'v337_fract'; L.new(r2.outputs[0], fr.inputs[0])
hm = N.new('ShaderNodeMapRange'); hm.name = hm.label = 'v337_hue'
hm.inputs['To Min'].default_value = 0.475; hm.inputs['To Max'].default_value = 0.525; L.new(fr.outputs[0], hm.inputs['Value'])
sm = N.new('ShaderNodeMapRange'); sm.name = sm.label = 'v337_sat'
sm.inputs['To Min'].default_value = 0.8; sm.inputs['To Max'].default_value = 1.15; L.new(ob.outputs['Random'], sm.inputs['Value'])
hs = N.new('ShaderNodeHueSaturation'); hs.name = hs.label = 'v337_hsv'
L.new(hm.outputs['Result'], hs.inputs['Hue']); L.new(sm.outputs['Result'], hs.inputs['Saturation'])
L.new(vm.outputs['Vector'], hs.inputs['Color']); L.new(hs.outputs['Color'], b.inputs['Base Color'])
assert snap() == s0, 'עצם אחר זז'
assert verts() == v0, 'קודקוד זז'
M['v337'] = 'כדי בית שמניה: צורה, נטייה, גוון ומכסים שונים לכל כד (ממצא TP25i); מראה בלבד'
if not test: sc['model_version'] = 'v337'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v337 OK ->', outp, 'lids', len([o for o in D.objects if o.name.startswith('v337_mikse_')]))
