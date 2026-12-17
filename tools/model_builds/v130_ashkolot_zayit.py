# v130 – סבב הענן, 17.12.2026 11:35. מראה בלבד; שום קודקוד של המודל לא זז ושום מידה לא שונתה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v130_ashkolot_zayit.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 27 / 11 (TP20l): צמרות הזית (city_zayit_tzameret_v97, 5489 גושים ב-1500 עצים, רדיוס ממוצע 3.8 אמות) נקראות
#   מרחוק כגושי סלע כהים וחלקים. המסכות בחומר (v117–v120) הגיעו לגבולן, והצעד הבא שנרשם הוא אשכולות גאומטריים קטנים
#   בשולי כל צמרת, בתוך התיבה המקורית.
# התיקון: מודיפייר Geometry Nodes (לא מוחל, הקובץ לא גדל) על הצמרות בלבד:
#   (1) הגוש המקורי מוקטן פי CORE סביב מרכזו (Scale Elements לפי קבוצות מחוברות) – ליבה כהה שחוסמת אור כמו פנים צמרת;
#   (2) על פני הגוש המקורי מפוזרות נקודות (צפיפות DENS לאמה רבועה), ובכל אחת איקוסהדרון קטן ברדיוס R0–R1,
#       שמרכזו מוזז פנימה לאורך הנורמל ברדיוס שלו – הקצה החיצוני נוגע בפני הגוש המקורי, כך שהצמרת לא גדלה;
#   (3) אותו חומר (zayit_alva_v97, קואורדינטות Object – ההמשכיות של המרקם נשמרת אחרי Realize).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
test = '--test' in args
CORE, DENS, R0, R1 = 0.82, 0.07, 0.75, 1.35
if sc.get('model_version') == 'v130' and not test: print('already v130'); sys.exit(0)
assert sc.get('model_version') == 'v129', sc.get('model_version')
o = bpy.data.objects['city_zayit_tzameret_v97']
mat = bpy.data.materials['zayit_alva_v97']
g = bpy.data.node_groups.new('v130_ashkolot_zayit', 'GeometryNodeTree')
g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
N, L = g.nodes, g.links
gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
sca = N.new('GeometryNodeScaleElements'); sca.domain = 'FACE'; sca.inputs['Scale'].default_value = CORE
L.new(gi.outputs[0], sca.inputs['Geometry'])
dis = N.new('GeometryNodeDistributePointsOnFaces'); dis.distribute_method = 'RANDOM'
dis.inputs['Density'].default_value = DENS; dis.inputs['Seed'].default_value = 130
L.new(gi.outputs[0], dis.inputs['Mesh'])
rnd = N.new('FunctionNodeRandomValue'); rnd.data_type = 'FLOAT'
rnd.inputs['Min'].default_value = R0; rnd.inputs['Max'].default_value = R1; rnd.inputs['Seed'].default_value = 7
cap = N.new('GeometryNodeCaptureAttribute'); cap.domain = 'POINT'
cap.capture_items.new('FLOAT', 'r'); cap.capture_items.new('VECTOR', 'n')
L.new(dis.outputs['Points'], cap.inputs['Geometry'])
L.new(rnd.outputs[0], cap.inputs['r']); L.new(dis.outputs['Normal'], cap.inputs['n'])
neg = N.new('ShaderNodeVectorMath'); neg.operation = 'SCALE'
L.new(cap.outputs['n'], neg.inputs[0])
mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = -1.0
L.new(cap.outputs['r'], mul.inputs[0]); L.new(mul.outputs[0], neg.inputs['Scale'])
sp = N.new('GeometryNodeSetPosition'); L.new(cap.outputs[0], sp.inputs['Geometry']); L.new(neg.outputs[0], sp.inputs['Offset'])
ico = N.new('GeometryNodeMeshIcoSphere'); ico.inputs['Radius'].default_value = 1.0; ico.inputs['Subdivisions'].default_value = 1
sm = N.new('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = mat; L.new(ico.outputs[0], sm.inputs['Geometry'])
ss = N.new('GeometryNodeSetShadeSmooth'); L.new(sm.outputs[0], ss.inputs['Geometry'])
rr = N.new('FunctionNodeRandomValue'); rr.data_type = 'FLOAT_VECTOR'
rr.inputs[0].default_value = (0, 0, 0); rr.inputs[1].default_value = (6.283, 6.283, 6.283); rr.inputs['Seed'].default_value = 11
eu = N.new('FunctionNodeEulerToRotation'); L.new(rr.outputs[0], eu.inputs[0])
iop = N.new('GeometryNodeInstanceOnPoints')
L.new(sp.outputs[0], iop.inputs['Points']); L.new(ss.outputs[0], iop.inputs['Instance'])
L.new(cap.outputs['r'], iop.inputs['Scale']); L.new(eu.outputs[0], iop.inputs['Rotation'])
rea = N.new('GeometryNodeRealizeInstances'); L.new(iop.outputs[0], rea.inputs[0])
j = N.new('GeometryNodeJoinGeometry'); L.new(sca.outputs[0], j.inputs[0]); L.new(rea.outputs[0], j.inputs[0])
L.new(j.outputs[0], go.inputs[0])
mod = o.modifiers.new('v130_ashkolot', 'NODES'); mod.node_group = g
dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg)
print('faces before', len(o.data.polygons), 'after', len(ev.data.polygons))
if not test:
    sc['model_version'] = 'v130'
bpy.ops.wm.save_mainfile(filepath=f)
print('v130 ok', sc.get('model_version'))
