# v343 – סבב הענן 1.1.2027 08:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום עצם ושום קודקוד לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v343_amud_ashan_kipa.py work/model.blend [--test] [--out X.blend]
#
# ממצא 155 (המשך; TP12l, ריצה 53096441726): גם אחרי v342 ראש עמוד העשן נגמר מקרוב ב'כובע' שטוח.
#   הסיבה: דעיכת הראש (Map Range.002) תלויה רק בגובה Z (ועוד גל ±6), ולכן הנפח נחתך במישור אופקי כמעט –
#   כל רוחב העמוד נגמר באותו גובה; ומכפיל הראש ×3.5 (v336_up) נשאר מלא עד הדעיכה.
#   התיקון: (1) 'כיפה' – לדעיכה נכנס Z + גל + K·r (r = הרדיוס המנורמל, Math.009), כך שהשוליים נמוגים נמוך מן הציר והראש מתעגל;
#           (2) מכפיל הראש יורד ×3.5→×2.0 בין Z 135 ל-165 (צומת v343_up_dn).
#   A/B מקומי (tools/model_builds/ab_v343_ashan_kipa_nisayon.py; מ-TP12 35 מ"מ ומ-TP11 45 מ"מ, 360x480/64):
#     K=8 – מעט; K=20 – ראש מחודד כ'טיל'; נבחר K=12 עם ירידה ל-2.0 – ראש מעוגל ורך, ומרחוק העמוד עולה מעל הגג כמו v342 (בלי חזרת ממצא 154).
#   עוצמת העשן וצורתו – הנחת מודל חזותית, בלי מקור למידה ובלי טענה למידה. אין כאן ציטוט חדש.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
K, DN, Z0, Z1 = 12.0, 2.0, 135.0, 165.0
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v343test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v343' and not test: print('already v343'); sys.exit(0)
assert sc.get('model_version') == 'v342', sc.get('model_version')
def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     tuple(round(c, 5) for v in o.data.vertices for c in v.co) if o.type == 'MESH' and o.name.startswith('smoke') else 0)
            for o in D.objects}
s0 = snap()
m = D.materials['smoke_maarachah_T104']; T = m.node_tree; N = T.nodes
r2 = N['Map Range.002']; hj = N['v333_h_jit']; up = N['v336_up']; upm = N['v336_up_mul']; pv = N['Principled Volume']
assert 'v343_kipa' not in N and 'v343_up_dn' not in N
assert abs(up.inputs['To Max'].default_value - 3.5) < 1e-6
assert r2.inputs['Value'].links[0].from_node == hj
assert pv.inputs['Density'].links[0].from_node == upm
# (1) כיפה: Z_eff = r·K + (Z + גל)
kp = N.new('ShaderNodeMath'); kp.name = 'v343_kipa'; kp.operation = 'MULTIPLY_ADD'; kp.inputs[1].default_value = K
kp.location = (r2.location.x - 200, r2.location.y - 120)
T.links.new(N['Math.009'].outputs[0], kp.inputs[0]); T.links.new(hj.outputs[0], kp.inputs[2])
T.links.new(kp.outputs[0], r2.inputs['Value'])
# (2) מכפיל הראש יורד ל-DN מעל Z0
dn = N.new('ShaderNodeMapRange'); dn.name = 'v343_up_dn'
dn.inputs['From Min'].default_value = Z0; dn.inputs['From Max'].default_value = Z1
dn.inputs['To Min'].default_value = 1.0; dn.inputs['To Max'].default_value = DN / 3.5
T.links.new(N['Separate XYZ'].outputs['Z'], dn.inputs['Value'])
mm = N.new('ShaderNodeMath'); mm.name = 'v343_up_dn_mul'; mm.operation = 'MULTIPLY'
mm.location = (upm.location.x + 200, upm.location.y)
T.links.new(upm.outputs[0], mm.inputs[0]); T.links.new(dn.outputs['Result'], mm.inputs[1])
T.links.new(mm.outputs[0], pv.inputs['Density'])
assert snap() == s0, 'עצם זז'
m['v343'] = 'עמוד העשן: דעיכת הראש לפי Z+גל+%g·r (כיפה), ומכפיל הראש ×3.5→×%g בין Z %g ל-%g – ראש מעוגל ולא "כובע" (ממצא 155); מראה בלבד' % (K, DN, Z0, Z1)
if not test: sc['model_version'] = 'v343'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v343 OK ->', outp)
