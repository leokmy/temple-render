# v97 – סבב הענן, 15.12.2026 21:48. מראה בלבד; שום מידה של המקדש לא שונתה.
# שימוש: python3 -I tools/model_builds/v97_etzei_zayit.py work/model.blend   (שומר את הקובץ במקומו)
# הממצא (TP20 הר הזיתים, ממצא 11 ב-station_state): העצים על ההרים סביב נראים ככדורים לבנים ענקיים מרחפים.
# הבדיקה ב-v96: ברשת city__m_ffffff_0.00_0.95_ (חומר limestone_warm) יש 1500 איים של 61 קודקודים, ברוחב 10–14 אמות וגובה 8–10
#   (5–7 מטר – גודל של צמרת זית בוגר, ולכן הגודל לא שונה). הם בחומר האבן של העיר ובלי גזע, ולכן נראים כאבנים מרחפות.
# התיקון:
#   1. האיים האלה מופרדים לעצם חדש city_zayit_tzameret_v97, בחומר zayit_alva_v97: ירוק-אפור כסוף של עלי זית
#      (sRGB כ-95,105,80), שונות גוון בנויז גדול, bump של אשכולות עלים, חספוס 0.8, מעט העברת אור.
#   2. גזע לכל צמרת (עצם city_zayit_geza_v97, חומר zayit_geza_v97, עץ אפור-חום): גליל משושה ברדיוס 0.5 אמה מאמה אחת בתוך
#      הצמרת עד הקרקע (הטלת קרן מטה אל ground_terrain), כך שהצמרת לא מרחפת והצל יוצא מן הגזע.
# שאר רשת העיר (בתים, מגדלים) – לא נגעו.
import bpy, bmesh, sys, math
import numpy as np
from mathutils import Vector
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v97': print('already v97'); sys.exit(0)
assert sc.get('model_version') == 'v96', sc.get('model_version')

city = bpy.data.objects['city__m_ffffff_0.00_0.95_']
assert tuple(round(x, 4) for x in city.matrix_world.to_scale()) == (1, 1, 1)
me = city.data
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen = set(); tree_verts = []; canopies = []
co = np.array([v.co[:] for v in bm.verts])
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; comp = []; seen.add(v.index)
    while st:
        x = st.pop(); comp.append(x.index)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    if len(comp) == 61:
        p = co[comp]; ext = p.max(0) - p.min(0)
        if 6 < ext[0] < 20 and 6 < ext[1] < 20 and 4 < ext[2] < 16:
            tree_verts += comp; canopies.append((p.mean(0), p.min(0)[2], ext))
print('canopies', len(canopies))
assert 1400 <= len(canopies) <= 1600

# 1. הפרדת הצמרות לעצם חדש
tv = set(tree_verts)
bm2 = bmesh.new()
vmap = {}
for i in tree_verts:
    vmap[i] = bm2.verts.new(bm.verts[i].co)
for fc in bm.faces:
    if fc.verts[0].index in tv:
        bm2.faces.new([vmap[v.index] for v in fc.verts])
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in tree_verts], context='VERTS')
bm.to_mesh(me); me.update(); bm.free()
cm = bpy.data.meshes.new('city_zayit_tzameret_v97'); bm2.to_mesh(cm); bm2.free()
for p in cm.polygons: p.use_smooth = True
can = bpy.data.objects.new('city_zayit_tzameret_v97', cm)
for c in city.users_collection: c.objects.link(can)
can.matrix_world = city.matrix_world.copy()

def mat_alva():
    m = bpy.data.materials.new('zayit_alva_v97'); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.05; nz.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); ramp.name = 'v97_zayit_var'
    e = ramp.color_ramp.elements
    e[0].position = 0.3; e[0].color = (0.085, 0.105, 0.060, 1)   # sRGB כ-82,92,70
    e[1].position = 0.7; e[1].color = (0.150, 0.170, 0.115, 1)   # sRGB כ-108,115,95 (הצד הכסוף)
    L.new(nz.outputs['Fac'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.8
    b.inputs['Subsurface Weight'].default_value = 0.0
    if 'Transmission Weight' in b.inputs: b.inputs['Transmission Weight'].default_value = 0.0
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = 0.3
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1.6
    L.new(tc.outputs['Object'], vo.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.4
    L.new(vo.outputs['Distance'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
cm.materials.append(mat_alva())

# 2. גזעים
dg = bpy.context.evaluated_depsgraph_get()
ground = bpy.data.objects['ground_terrain']
gi = ground.matrix_world.inverted()
bm3 = bmesh.new(); R = 0.5; K = 6; miss = 0
for cen, zmin, ext in canopies:
    top = Vector((cen[0], cen[1], zmin + 1.0))
    o = gi @ top; d = (gi.to_3x3() @ Vector((0, 0, -1))).normalized()
    ok, loc, n, idx = ground.ray_cast(o, d)
    if ok: zg = (ground.matrix_world @ loc).z - 0.5
    else: zg = zmin - 3.0; miss += 1
    ring_b = [bm3.verts.new((cen[0] + R * math.cos(2 * math.pi * k / K), cen[1] + R * math.sin(2 * math.pi * k / K), zg)) for k in range(K)]
    ring_t = [bm3.verts.new((cen[0] + 0.7 * R * math.cos(2 * math.pi * k / K), cen[1] + 0.7 * R * math.sin(2 * math.pi * k / K), top.z)) for k in range(K)]
    for k in range(K):
        bm3.faces.new([ring_b[k], ring_b[(k + 1) % K], ring_t[(k + 1) % K], ring_t[k]])
print('trunks', len(canopies), 'ground miss', miss)
gm = bpy.data.meshes.new('city_zayit_geza_v97'); bm3.to_mesh(gm); bm3.free()
geza = bpy.data.objects.new('city_zayit_geza_v97', gm)
for c in city.users_collection: c.objects.link(geza)
mg = bpy.data.materials.new('zayit_geza_v97'); mg.use_nodes = True
bg = mg.node_tree.nodes['Principled BSDF']; bg.inputs['Base Color'].default_value = (0.11, 0.095, 0.08, 1); bg.inputs['Roughness'].default_value = 0.9
gm.materials.append(mg)

sc['model_version'] = 'v97'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v97')
