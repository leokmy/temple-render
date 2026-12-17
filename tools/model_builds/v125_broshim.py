# v125 – סבב הענן, 17.12.2026 04:35. מראה בלבד; שום מידה לא שונתה, שום קודקוד לא זז.
# שימוש: python3 -I tools/model_builds/v125_broshim.py work/model.blend [--test]   (שומר את הקובץ במקומו)
# הממצא (TP20k, הר הזיתים, משמאל): "קונוס לבן" שלא זוהה מאז TP20b.
# הבדיקה בהטלת קרניים מן המצלמה של TP20k (1000,150,132.2): az 238.5, el ‎-5 עד ‎-2 – פוגע ברשת city__m_ffffff_0.00_0.95_
# בנקודה (942,56,123–128). זה איון של 18 קודקודים: קונוס בן 8 פאות, קוטר 4.8 אמות, גובה 14.1.
# ברשת העיר יש 320 איונים כאלה (גובה 10–18, חציון 13.8), פזורים בין הבתים ועל ההרים – זו צורת העץ (ברוש) של מחולל העיר,
# אבל הם קיבלו את חומר הבתים city_bayit_v114, ולכן נראים כקונוסים של אבן לבנה.
# התיקון: חומר עלווה ירוק-כהה (brosh_alva_v125) לפאות של 320 האיונים בלבד. הגאומטריה לא השתנתה.
import bpy, bmesh, sys
f = [a for a in sys.argv if a.endswith('.blend')][-1]
test = '--test' in sys.argv
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v125' and not test: print('already v125'); sys.exit(0)
assert sc.get('model_version') == 'v124', sc.get('model_version')

ob = bpy.data.objects['city__m_ffffff_0.00_0.95_']
me = ob.data

m = bpy.data.materials.new('brosh_alva_v125'); m.use_nodes = True
nt = m.node_tree; N = nt.nodes; L = nt.links
bsdf = N['Principled BSDF']
bsdf.inputs['Roughness'].default_value = 0.85
bsdf.inputs['Specular IOR Level'].default_value = 0.3
tc = N.new('ShaderNodeTexCoord')
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v125_givun'
nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 6.0
L.new(tc.outputs['Object'], nz.inputs['Vector'])
ramp = N.new('ShaderNodeValToRGB'); ramp.name = 'v125_tzeva'
ramp.color_ramp.elements[0].color = (0.018, 0.032, 0.014, 1)   # ירוק-כהה של ברוש
ramp.color_ramp.elements[1].color = (0.055, 0.075, 0.032, 1)
L.new(nz.outputs['Fac'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
nz2 = N.new('ShaderNodeTexNoise'); nz2.name = 'v125_ale'
nz2.inputs['Scale'].default_value = 6.0; nz2.inputs['Detail'].default_value = 8.0
L.new(tc.outputs['Object'], nz2.inputs['Vector'])
bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; bump.inputs['Distance'].default_value = 0.4
L.new(nz2.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

me.materials.append(m)
slot = len(me.materials) - 1

bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
seen = set(); cones = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; c = [v]; seen.add(v.index)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y); c.append(y)
    if len(c) != 18: continue
    zs = [q.co.z for q in c]; xs = [q.co.x for q in c]; ys = [q.co.y for q in c]
    h = max(zs) - min(zs); w = max(xs) - min(xs)
    top = [q for q in c if q.co.z > max(zs) - 1e-3]
    # קונוס: קודקוד עליון אחד (במיקום אחד), בסיס צר וגבוה פי 2 לפחות
    if len({tuple(round(t, 3) for t in q.co) for q in top}) == 1 and h > 2 * w and w < 6:
        cones.append(c)
fids = set()
for c in cones:
    for q in c:
        for fc in q.link_faces: fids.add(fc.index)
for i in fids: bm.faces[i].material_index = slot
bm.to_mesh(me); bm.free()
print('cones', len(cones), 'faces', len(fids))
assert 300 <= len(cones) <= 340, len(cones)
sc['model_version'] = 'v125'
bpy.ops.wm.save_mainfile(filepath=f)
print('saved v125')
