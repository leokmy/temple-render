# v249 – סבב הענן 26.12.2026 23:35. מראה בלבד, בלי מידה חדשה ובלי שינוי מידה.
# (1) ממצא 87: דלת הפשפש (וכל דלתות העץ שבחומר milat_wood) נראתה בגלים אופקיים, כבד גלי. הסיבה: מרקם הבסיס
#     T-056_millet_wood_gpt_v1.jpg הוא עצמו פסים גליים אופקיים, ומפת הנורמלים oak_wood_planks_nor_gl_2k.jpg שטוחה לגמרי (צבע אחיד).
#     התיקון: חומר חדש milat_wood_delet_v249, פרוצדורלי, לארבע הדלתות בלבד (שתי דלתות בית המוקד ושתי דלתות לשכת הגזית):
#     לוחות אנכיים ברוחב חצי אמה עם חריץ כהה ביניהם, סיבים לאורך הלוח (רעש מתוח בציר z), גוון שונה מעט לכל לוח, ובליטה (bump) מן החריצים והסיבים.
#     רוחב הלוח הוא עניין חזותי בלבד (אין לו מקור ואינו מידה של הדגם). milat_wood עצמו לא השתנה (משמש גם לקורות malterah).
# (3) הפס השחור בבסיס הדלת (V249a, הערת הבודק 4): ברצפת המעבר נראתה הפאה התחתונה של גוף הבית (נורמל כלפי מטה, ב-16) – נמחקת, ורצפת העזרה נראית.
# (2) הערת הבודק על v248 (data/checker_2026-12-26_v248_pishpash.md, הערה 1): פאה בשטח אפס על y=103.5 בתוך רוחב הפשפש
#     (x ‎-171..-169, z 16..16) – נמחקת. הרשת הקודמת נשמרת ב-archive_v248.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v249_moked_delet_etz.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os
from mathutils import Vector as V
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v249' and not test: print('already v249'); sys.exit(0)
assert sc.get('model_version') == 'v248', sc.get('model_version')
def bbox(ob):
    return tuple(tuple(round(fn(v[i] for v in [ob.matrix_world @ V(c) for c in ob.bound_box]), 4) for i in range(3)) for fn in (min, max))

# ---- (2) zero-area face behind the wicket door
o = bpy.data.objects['moked__m_ffffff_0.00_0.90_tex']; me = o.data; bb0 = bbox(o)
arc = o.copy(); arc.data = me.copy(); arc.name = arc.data.name = 'archv248_moked__m_ffffff_0.00_0.90_tex'
col = bpy.data.collections.get('archive_v248') or bpy.data.collections.new('archive_v248')
if col.name not in sc.collection.children: sc.collection.children.link(col)
col.objects.link(arc); arc.hide_render = arc.hide_viewport = True
bm = bmesh.new(); bm.from_mesh(me); E = 1e-3
zero = []
for fc in bm.faces:
    vs = [v.co for v in fc.verts]
    m = [min(v[i] for v in vs) for i in range(3)]; M = [max(v[i] for v in vs) for i in range(3)]
    if m[0] > -171 - E and M[0] < -169 + E and abs(m[1] - 103.5) < E and abs(M[1] - 103.5) < E and fc.calc_area() < 1e-6:
        zero.append(fc)
assert len(zero) == 1, len(zero)
# (3) the black band at the foot of the door (V249a, checker note 4): inside the passage the visible floor at 16 was the underside of the
#     wall body (normal down, coplanar with the azara floor) – rendered black. It is removed, so the azara floor (z 16) shows.
#     Elsewhere this face lies under the house floor (16.5) and is never seen; the v248 mesh is kept in archive_v248.
under = []
for fc in bm.faces:
    vs = [v.co for v in fc.verts]
    m = [min(v[i] for v in vs) for i in range(3)]; M = [max(v[i] for v in vs) for i in range(3)]
    if fc.normal.z < -0.9 and abs(m[2] - 16) < E and abs(M[2] - 16) < E and m[0] < -171 + E and M[0] > -169 - E and m[1] < 103.5 + E and M[1] > 104.5 - E:  # covers the passage footprint (in v248: one face x -176.37..-158, y 103.5..112.5, hidden elsewhere under the house floor 16.5)
        under.append(fc)
assert len(under) >= 1, len(under)
nf0 = len(bm.faces)
bmesh.ops.delete(bm, geom=zero + under, context='FACES_ONLY')
assert len(bm.faces) == nf0 - 1 - len(under)
print('removed underside faces', len(under))
bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
assert bbox(o) == bb0

# ---- (1) procedural plank wood for the four doors
DOORS = ['moked_door_azara', 'moked_door_chel', 'gazit_door_kodesh', 'gazit_door_chol']
old = bpy.data.materials['milat_wood']
for n in DOORS:
    ob = bpy.data.objects[n]
    assert ob.data.materials[0] == old, (n, ob.data.materials[0].name)
mat = bpy.data.materials.get('milat_wood_delet_v249') or bpy.data.materials.new('milat_wood_delet_v249')
mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links
def node(t, x, y, **kw):
    n = N.new(t); n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
out = node('ShaderNodeOutputMaterial', 1400, 0)
bsdf = node('ShaderNodeBsdfPrincipled', 1100, 0); L.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
tc = node('ShaderNodeTexCoord', -1400, 0)
sep = node('ShaderNodeSeparateXYZ', -1200, 200); L.new(tc.outputs['Object'], sep.inputs[0])
# board coordinate along the wide axis (x for all four doors; the doors have identity matrices, so Object = world)
PW = 0.5
div = node('ShaderNodeMath', -1000, 300, operation='DIVIDE'); L.new(sep.outputs['X'], div.inputs[0]); div.inputs[1].default_value = PW
fr = node('ShaderNodeMath', -800, 300, operation='FRACT'); L.new(div.outputs[0], fr.inputs[0])
sub = node('ShaderNodeMath', -600, 300, operation='SUBTRACT'); L.new(fr.outputs[0], sub.inputs[0]); sub.inputs[1].default_value = 0.5
ab = node('ShaderNodeMath', -400, 300, operation='ABSOLUTE'); L.new(sub.outputs[0], ab.inputs[0])
seam = node('ShaderNodeMapRange', -200, 300, interpolation_type='SMOOTHSTEP'); L.new(ab.outputs[0], seam.inputs['Value'])
seam.inputs['From Min'].default_value = 0.472; seam.inputs['From Max'].default_value = 0.492   # 1 in the groove, 0 on the board
fl = node('ShaderNodeMath', -800, 500, operation='FLOOR'); L.new(div.outputs[0], fl.inputs[0])
cmb = node('ShaderNodeCombineXYZ', -600, 500); L.new(fl.outputs[0], cmb.inputs['X'])
wn = node('ShaderNodeTexWhiteNoise', -400, 500, noise_dimensions='3D'); L.new(cmb.outputs[0], wn.inputs['Vector'])
# grain: noise stretched along z (fibres run along the board), offset per board so neighbouring boards differ
add = node('ShaderNodeVectorMath', -400, 0, operation='ADD'); L.new(tc.outputs['Object'], add.inputs[0])
sc3 = node('ShaderNodeVectorMath', -800, 0, operation='SCALE'); L.new(wn.outputs['Color'], sc3.inputs[0]); sc3.inputs['Scale'].default_value = 37.0
L.new(sc3.outputs[0], add.inputs[1])
mp = node('ShaderNodeMapping', -200, 0); mp.inputs['Scale'].default_value = (9.0, 9.0, 0.45)
L.new(add.outputs[0], mp.inputs['Vector'])
grain = node('ShaderNodeTexNoise', 0, 0); L.new(mp.outputs[0], grain.inputs['Vector'])
grain.inputs['Scale'].default_value = 3.0; grain.inputs['Detail'].default_value = 9.0
grain.inputs['Roughness'].default_value = 0.62; grain.inputs['Distortion'].default_value = 0.35
ramp = node('ShaderNodeValToRGB', 200, 0); L.new(grain.outputs['Fac'], ramp.inputs['Fac'])
ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[0].color = (0.075, 0.04, 0.02, 1)
ramp.color_ramp.elements[1].position = 0.72; ramp.color_ramp.elements[1].color = (0.2, 0.115, 0.058, 1)
# per-board tone 0.8..1.15
tone = node('ShaderNodeMapRange', -200, 500); L.new(wn.outputs['Value'], tone.inputs['Value'])
tone.inputs['To Min'].default_value = 0.8; tone.inputs['To Max'].default_value = 1.15
mulc = node('ShaderNodeMix', 450, 100, data_type='RGBA', blend_type='MULTIPLY'); mulc.inputs['Factor'].default_value = 1.0
L.new(ramp.outputs['Color'], mulc.inputs['A'])
tcol = node('ShaderNodeCombineColor', 250, 400)
for k in ('Red', 'Green', 'Blue'): L.new(tone.outputs['Result'], tcol.inputs[k])
L.new(tcol.outputs['Color'], mulc.inputs['B'])
grv = node('ShaderNodeMix', 700, 100, data_type='RGBA', blend_type='MIX'); L.new(seam.outputs['Result'], grv.inputs['Factor'])
L.new(mulc.outputs['Result'], grv.inputs['A']); grv.inputs['B'].default_value = (0.02, 0.011, 0.006, 1)
L.new(grv.outputs['Result'], bsdf.inputs['Base Color'])
rr = node('ShaderNodeMapRange', 700, -150); L.new(grain.outputs['Fac'], rr.inputs['Value'])
rr.inputs['To Min'].default_value = 0.72; rr.inputs['To Max'].default_value = 0.52
L.new(rr.outputs['Result'], bsdf.inputs['Roughness'])
# height: grooves sink, grain adds fine relief
hsub = node('ShaderNodeMath', 500, -350, operation='MULTIPLY_ADD'); L.new(grain.outputs['Fac'], hsub.inputs[0])
hsub.inputs[1].default_value = 0.25; L.new(seam.outputs['Result'], hsub.inputs[2])
bump = node('ShaderNodeBump', 850, -350); bump.inputs['Strength'].default_value = 0.35; bump.inputs['Distance'].default_value = 0.02
bump.invert = True; L.new(hsub.outputs[0], bump.inputs['Height']); L.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
mat['v249'] = 'ממצא 87: לוחות עץ אנכיים פרוצדורליים במקום מרקם T-056 הגלי. רוחב לוח 0.5 – חזותי בלבד, לא מידה.'
for n in DOORS:
    ob = bpy.data.objects[n]; bb = bbox(ob)
    ob.data.materials[0] = mat
    ob['v249'] = 'חומר milat_wood_delet_v249 (ממצא 87)'
    assert bbox(ob) == bb
assert bbox(bpy.data.objects['moked_door_azara']) == ((-171.0, 103.19, 16.0), (-169.0, 103.52, 20.0))
o['version'] = 'v249'
o['v249'] = 'נמחקה פאה בשטח אפס מאחורי דלת הפשפש (הערת הבודק על v248).'
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
# the door is still what is seen from the house through the wicket; passage free height still 16..20
h = sc.ray_cast(dg, V((-170, 108.0, 17.5)), V((0, -1, 0)))
assert h[0] and h[4].name == 'moked_door_azara', (h[0] and h[4].name, h[0] and tuple(h[1]))
h = sc.ray_cast(dg, V((-170, 104.0, 16.05)), V((0, 0, 1)))
assert h[0] and abs(h[1].z - 20) < 0.02, (h[0] and h[4].name, h[0] and tuple(h[1]))
for xx, yy in ((-170, 104.0), (-170.8, 103.6), (-169.2, 104.4)):
    h = sc.ray_cast(dg, V((xx, yy, 19)), V((0, 0, -1)))
    assert h[0] and abs(h[1].z - 16) < 0.02 and h[2].z > 0.9, (xx, yy, h[0] and h[4].name, h[0] and tuple(h[1]), h[0] and tuple(h[2]))
if not test:
    sc['model_version'] = 'v249'
    sc['v249_note'] = 'appearance only: procedural vertical-plank wood (milat_wood_delet_v249) on the 4 doors of beit hamoked and lishkat hagazit (finding 87); zero-area face behind the azara wicket removed. No measure changed.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v249' if not test else 'test', outp)
