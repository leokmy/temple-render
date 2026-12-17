# v139 – סבב הענן, 18.12.2026 01:34. מראה בלבד: שום קודקוד ושום מידה לא שונו; רק צומתי חומר בשלושת חומרי הקליפה (v132_klipa_*).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v139_givun_gezarim.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 41, המשך (ענן 21:35, TP24c): מרחוק הבקיעים דקים וסדירים – כל הגזרים מאותו מין נראים כהעתק אחד (אותו גודל תאים, אותה פאזה, אותו גוון).
# התיקון: לכל גזר (כל גזר עצם נפרד, v132_etz_*) ערך אקראי מ-Object Info › Random:
#   א. קנה המידה של הבקיעים × (0.70..1.35) – גזרים צעירים בבקיעים צפופים, זקנים ברחבים;
#   ב. היסט אקראי של קואורדינטת המרקם (0..17 בכל ציר) – אין שני גזרים באותה פאזה;
#   ג. גוון הקליפה × (0.86..1.10) – גזרים יבשים יותר וטריים יותר.
# מקור סוגי העצים: "תאנה ואגוז ועץ שמן" (תמיד ב,ג); לשכת דיר העצים (מידות ב,ה). לגיוון עצמו אין מידה במקור.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v139' and not test: print('already v139'); sys.exit(0)
assert sc.get('model_version') == 'v138', sc.get('model_version')
S_MIN, S_MAX, OFF, C_MIN, C_MAX = 0.70, 1.35, 17.0, 0.86, 1.10
for n in ('v132_klipa_egoz', 'v132_klipa_shemen', 'v132_klipa_teena'):
    m = bpy.data.materials[n]; T = m.node_tree; N = T.nodes; L = T.links
    mp = [x for x in N if x.type == 'MAPPING'][0]            # המיפוי של v135 לפני ה-Voronoi
    src = mp.inputs['Vector'].links[0].from_socket            # קואורדינטת העצם + עיוות
    oi = N.new('ShaderNodeObjectInfo')
    # קנה מידה: rand -> S_MIN..S_MAX
    rs = N.new('ShaderNodeMapRange'); rs.inputs['To Min'].default_value = S_MIN; rs.inputs['To Max'].default_value = S_MAX
    L.new(oi.outputs['Random'], rs.inputs['Value'])
    vs = N.new('ShaderNodeVectorMath'); vs.operation = 'SCALE'
    L.new(src, vs.inputs[0]); L.new(rs.outputs['Result'], vs.inputs['Scale'])
    # היסט: rand*OFF בכל ציר (שלושה ערכים שונים מאותו rand: ×1, ×1.7, ×2.3)
    cx = N.new('ShaderNodeCombineXYZ')
    for i, k in enumerate((1.0, 1.7, 2.3)):
        mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = OFF * k
        L.new(oi.outputs['Random'], mm.inputs[0]); L.new(mm.outputs[0], cx.inputs[i])
    va = N.new('ShaderNodeVectorMath'); va.operation = 'ADD'
    L.new(vs.outputs['Vector'], va.inputs[0]); L.new(cx.outputs['Vector'], va.inputs[1])
    L.new(va.outputs['Vector'], mp.inputs['Vector'])
    # גוון: הסקלר שמזין את SCALE של הצבע × C_MIN..C_MAX
    vm = [x for x in N if x.type == 'VECT_MATH' and x.operation == 'SCALE' and x.inputs['Scale'].is_linked
          and x.outputs['Vector'].is_linked and x not in (vs,)][0]
    s_src = vm.inputs['Scale'].links[0].from_socket
    rc = N.new('ShaderNodeMapRange'); rc.inputs['To Min'].default_value = C_MIN; rc.inputs['To Max'].default_value = C_MAX
    oi2 = oi.outputs['Random']
    # rand2 = fract(rand*7.31) – לא תלוי בקנה המידה
    f7 = N.new('ShaderNodeMath'); f7.operation = 'MULTIPLY'; f7.inputs[1].default_value = 7.31
    L.new(oi2, f7.inputs[0])
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(f7.outputs[0], fr.inputs[0])
    L.new(fr.outputs[0], rc.inputs['Value'])
    mc = N.new('ShaderNodeMath'); mc.operation = 'MULTIPLY'
    L.new(s_src, mc.inputs[0]); L.new(rc.outputs['Result'], mc.inputs[1])
    L.new(mc.outputs[0], vm.inputs['Scale'])
    print(n, 'ok; color-scale node', vm.name)
if not test:
    sc['model_version'] = 'v139'
bpy.ops.wm.save_mainfile(filepath=f)
print('v139 ok', sc.get('model_version'))
