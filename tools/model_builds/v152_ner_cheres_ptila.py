# v152 – סבב הענן, 19.12.2026 22:34. מראה בלבד: שום מידה ושום קודקוד קיים לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v152_ner_cheres_ptila.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 38, הבדיקה מקרוב (ריצה 50533873970, CK2): נר החרס בראש המעלות (mesiba_v61_ner_rosh; תמיד א,א 'והנרות דולקין')
#   נראה כקערה לבנה-ורדרדה בעלת צלעות חדות, והלהבה חרוט לבן חלק בלי פתילה ובלי מעבר צבע.
# הסיבה: (א) ner_cheres_v60 (0.55,0.33,0.20) בהיר מדי מול אור 300W שצמוד אליו – נשרף לוורוד; צללה שטוחה (flat).
#   (ב) ner_flame_v60 – פליטה אחידה 25, שנשרפת ללבן ב-AgX; אין פתילה.
# התיקון (חומרים חדשים רק לשני העצמים האלה; ner_cheres_v60 ו-ner_flame_v60 נשארים לשאר המשתמשים):
#   ner_cheres_v152 – חרס כהה (0.13–0.22, גוון אדמדם), חספוס 0.85, רעש עדין בגוון ובליטה; צללה חלקה בדפנות.
#   ner_flame_v152 – מעבר לפי הגובה (Generated Z): בסיס צהוב-לבן → כתום → קצה אדמדם ושקוף, פליטה 3→1 (חשיפת הלשכה 1.5).
#   ner_shemen_v152 – שמן כהה ומבריק בפני הנר (במקום חרס בהיר בפאה העליונה).
#   mesiba_v152_ner_ptila – פתילה כהה קטנה (רדיוס 0.006, גובה 0.03 אמה) בבסיס הלהבה. עצם חדש, לא מידה.
import bpy, bmesh, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v152' and not test: print('already v152'); sys.exit(0)
assert sc.get('model_version') == 'v151', sc.get('model_version')

ner = bpy.data.objects['mesiba_v61_ner_rosh']
leh = bpy.data.objects['mesiba_v61_ner_rosh_lehava']

# --- חרס ---
m = bpy.data.materials.new('ner_cheres_v152'); m.use_nodes = True
N = m.node_tree.nodes; L = m.node_tree.links
b = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
b.inputs['Roughness'].default_value = 0.85
tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise')
nz.inputs['Scale'].default_value = 60.0; nz.inputs['Detail'].default_value = 6.0
L.new(tc.outputs['Object'], nz.inputs['Vector'])
cr = N.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (0.13, 0.055, 0.028, 1)
cr.color_ramp.elements[1].position = 0.70; cr.color_ramp.elements[1].color = (0.22, 0.10, 0.05, 1)
L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], b.inputs['Base Color'])
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.002
L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
ner.material_slots[0].material = m
# שמן בפני הנר (הנחת מודל – המשנה אינה אומרת מה השמן בנרות המסיבה): הפאה העליונה מקבלת חומר שמן כהה ומבריק (חומר שני בעצם)
om = bpy.data.materials.new('ner_shemen_v152'); om.use_nodes = True
ob = [n for n in om.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
ob.inputs['Base Color'].default_value = (0.05, 0.035, 0.012, 1); ob.inputs['Roughness'].default_value = 0.12
ner.data.materials.append(om)
ztop = max((ner.matrix_world @ v.co).z for v in ner.data.vertices)
for p in ner.data.polygons:
    p.use_smooth = abs(p.normal.z) < 0.7   # דפנות חלקות, השפה והתחתית שטוחות
    if p.normal.z > 0.7 and (ner.matrix_world @ p.center).z > ztop - 0.005: p.material_index = 1

# --- להבה ---
fm = bpy.data.materials.new('ner_flame_v152'); fm.use_nodes = True
N = fm.node_tree.nodes; L = fm.node_tree.links
for n in list(N):
    if n.type != 'OUTPUT_MATERIAL': N.remove(n)
out = N[0]
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
L.new(tc.outputs['Generated'], sep.inputs['Vector'])
cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
e[0].position = 0.0; e[0].color = (1.0, 0.82, 0.50, 1)
e.new(0.45).color = (1.0, 0.48, 0.10, 1)
e[-1].position = 1.0; e[-1].color = (0.75, 0.18, 0.02, 1)
L.new(sep.outputs['Z'], cr.inputs['Fac'])
em = N.new('ShaderNodeEmission'); L.new(cr.outputs['Color'], em.inputs['Color'])
k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'
k.inputs[1].default_value = -2.0; k.inputs[2].default_value = 3.0
L.new(sep.outputs['Z'], k.inputs[0]); L.new(k.outputs['Value'], em.inputs['Strength'])
a = N.new('ShaderNodeMath'); a.operation = 'POWER'; a.inputs[1].default_value = 2.0
L.new(sep.outputs['Z'], a.inputs[0])
a2 = N.new('ShaderNodeMath'); a2.operation = 'MULTIPLY'; a2.inputs[1].default_value = 0.65; a2.use_clamp = True
L.new(a.outputs['Value'], a2.inputs[0])
tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
L.new(a2.outputs['Value'], mx.inputs['Fac']); L.new(em.outputs['Emission'], mx.inputs[1]); L.new(tr.outputs['BSDF'], mx.inputs[2])
L.new(mx.outputs['Shader'], out.inputs['Surface'])
leh.material_slots[0].material = fm
for p in leh.data.polygons: p.use_smooth = True

# --- פתילה ---
vs = [leh.matrix_world @ v.co for v in leh.data.vertices]
zmin = min(v.z for v in vs); cx = sum(v.x for v in vs) / len(vs); cy = sum(v.y for v in vs) / len(vs)
me = bpy.data.meshes.new('mesiba_v152_ner_ptila'); bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.006, radius2=0.004, depth=0.03)
bm.to_mesh(me); bm.free()
pt = bpy.data.objects.new('mesiba_v152_ner_ptila', me)
pt.location = (cx, cy, zmin + 0.003)
for c in leh.users_collection: c.objects.link(pt)
wm = bpy.data.materials.new('ner_ptila_v152'); wm.use_nodes = True
wb = [n for n in wm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
wb.inputs['Base Color'].default_value = (0.03, 0.02, 0.015, 1); wb.inputs['Roughness'].default_value = 1.0
me.materials.append(wm)
for p in me.polygons: p.use_smooth = True

sc['model_version'] = 'v152'
bpy.ops.wm.save_mainfile(filepath=f)
print('v152 saved', f, 'ptila at', tuple(round(x, 3) for x in pt.location))
