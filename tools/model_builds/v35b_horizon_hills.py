# v35b (T-134): קלף אופק רחוק – רכסי הרים בערפל בוקר, מתוך פנורמת השחר של GPT (T-134_dawn_hills_no_buildings_gpt_v2a.jpg, תיקייה 04),
# רק רצועת הרכסים (השמים שקופים – השמים הפיזיקליים של הסצנה נשארים). קשת ברדיוס 2600 אמה במערב (120°–240°), שלושה עותקים במראה.
# נראה רק לקרני המצלמה: לא מטיל צל, לא מאיר ולא משתקף – תאורת השמש (חשיפה ‎-4 נעולה) לא משתנה.
# עוצמה מונפשת: חלשה בשוט השחר S00 (פריימים 1–960), מלאה מ-S01. שם האובייקט מתחיל ב-ground – מחוץ לבדיקת הר הבית (קרקע/נוף).
import bpy, bmesh, math, sys
SRC = '/home/claude/temple-render/work/model.blend'; DST = sys.argv[-1]
TEX = '/home/claude/temple-render/work/tex/T134_horizon_hills_gpt_v2a.png'
STRENGTH = float(sys.argv[-2]) if len(sys.argv) > 2 and sys.argv[-2].replace('.', '').isdigit() else 6.0
bpy.ops.wm.open_mainfile(filepath=SRC)
R, A0, A1, N, Z0, H, COPIES = 2600.0, 120.0, 240.0, 96, -30.0, 220.0, 3
me = bpy.data.meshes.new('ground_horizon_hills_T134'); bm = bmesh.new(); uv = bm.loops.layers.uv.new()
cols = []
for i in range(N + 1):
    a = math.radians(A1 - (A1 - A0) * i / N)   # משמאל לימין למי שמביט מערבה
    cols.append((bm.verts.new((R * math.cos(a), R * math.sin(a), Z0)), bm.verts.new((R * math.cos(a), R * math.sin(a), Z0 + H)), i / N * COPIES))
for i in range(N):
    b0, t0, u0 = cols[i]; b1, t1, u1 = cols[i + 1]
    f = bm.faces.new((b0, b1, t1, t0))
    for l, (u, v) in zip(f.loops, ((u0, 0), (u1, 0), (u1, 1), (u0, 1))): l[uv].uv = (u, v)
bm.normal_update()
for f in bm.faces:   # פנים אל מרכז הר הבית
    c = f.calc_center_median()
    if f.normal.dot(c) > 0: f.normal_flip()
bm.to_mesh(me); bm.free()
o = bpy.data.objects.new('ground_horizon_hills_T134', me); bpy.context.scene.collection.objects.link(o)
for k in ('visible_shadow', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter'): setattr(o, k, False)
o['source'] = 'GPT T-134 v2a (Drive 04, id 1eDR7mC8XDN7jHV13WLVVxntIOAAdhHtl) – רצועת הרכסים בלבד'
m = bpy.data.materials.new('horizon_hills_T134'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
try: m.blend_method = 'BLEND'
except Exception: pass
img = bpy.data.images.load(TEX); tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.extension = 'MIRROR'; tx.interpolation = 'Cubic'
em = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); out = nt.nodes.new('ShaderNodeOutputMaterial')
hz = nt.nodes.new('ShaderNodeMix'); hz.data_type = 'RGBA'; hz.inputs['Factor'].default_value = 0.45   # אוויר רחוק: ערבוב לצבע אובך השמים
hz.inputs['B'].default_value = (0.72, 0.78, 0.88, 1.0)
nt.links.new(tx.outputs['Color'], hz.inputs['A']); nt.links.new(hz.outputs['Result'], em.inputs['Color']); nt.links.new(tx.outputs['Alpha'], mx.inputs[0])
nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
s = em.inputs['Strength']
s.default_value = STRENGTH * 0.08; s.keyframe_insert('default_value', frame=900)
s.default_value = STRENGTH; s.keyframe_insert('default_value', frame=961)
o.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=DST, compress=False)
print('BUILT', DST, 'strength', STRENGTH)
