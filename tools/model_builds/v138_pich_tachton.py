# v138 – סבב הענן, 18.12.2026 00:34. מראה בלבד: שום מידה לא שונתה; רק שלושת מישורי הפיח של v137 (decal דקים, לא גוף) הוארכו כלפי מטה, וחומרם קיבל דעיכה גם בתחתית.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v138_pich_tachton.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 43 (ענן 23:35, TP26b): קצה הפיח התחתון על הכותל הדרומי חד – המישור מתחיל ב-z≈6.9, והכותל שמתחתיו (המרווח של 1.4 אמה בין הכירה לכותל) נקי.
#   והלשונות מעט מפוספסות אנכית.
# התיקון:
#   א. הקודקודים התחתונים של v137_pich_kotel_0..2 יורדים מ-z 6.9 אל z 6.03 (הרצפה ב-6.0). ה-UV נשמר באותו קנה מידה (v=0 נשאר ב-z 6.9, ובתחתית v≈-0.2),
#      כך שהלשון שמעל הכירה לא משתנה.
#   ב. בחומר v137_pich: מכפיל Alpha חדש – smoothstep על v מ-‎-0.2 (שקוף, ליד הרצפה) עד 0.08 (מלא, מעט מעל ראש הכירה). כך הפיח כהה במקום שהעשן יוצא, ודועך כלפי מטה בלי קו.
#   ג. רעש הכתמים מקבל Distortion 0.5 – שובר את הפסים האנכיים.
# מקור לבישול: מידות ב,ה ("ששם הנזירים מבשלין את שלמיהן... ומשלחים תחת הדוד"). לפיח עצמו אין מידה במקור.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v138' and not test: print('already v138'); sys.exit(0)
assert sc.get('model_version') == 'v137', sc.get('model_version')
FLOOR = 6.0
Z0_OLD, H_OLD = FLOOR + 1.3 - 0.4, 4.4
Z_BOT = FLOOR + 0.03
V_BOT = (Z_BOT - Z0_OLD) / H_OLD          # ≈ -0.198

for i in range(3):
    o = bpy.data.objects['v137_pich_kotel_%d' % i]
    me = o.data
    low = [v.index for v in me.vertices if abs(v.co.z - Z0_OLD) < 1e-4]
    assert len(low) == 2, (o.name, len(low))
    for vi in low: me.vertices[vi].co.z = Z_BOT
    uvl = me.uv_layers['UVMap']
    for lp in me.loops:
        if lp.vertex_index in low: uvl.data[lp.index].uv[1] = V_BOT
    me.update()

m = bpy.data.materials['v137_pich']
t = m.node_tree; N = t.nodes; L = t.links
b = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
sep = [n for n in N if n.type == 'SEPXYZ'][0]
nz = [n for n in N if n.type == 'TEX_NOISE'][0]
nz.inputs['Distortion'].default_value = 0.5
# ה-Alpha הקודם (a3, מוגבל 0..1) נכפל בדעיכה התחתונה
prev = b.inputs['Alpha'].links[0].from_socket
mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
mr.inputs['From Min'].default_value = V_BOT; mr.inputs['From Max'].default_value = 0.08
mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 1.0
L.new(sep.outputs['Y'], mr.inputs['Value'])
mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.use_clamp = True
L.new(prev, mul.inputs[0]); L.new(mr.outputs['Result'], mul.inputs[1])
L.new(mul.outputs[0], b.inputs['Alpha'])

if not test:
    sc['model_version'] = 'v138'
bpy.ops.wm.save_mainfile(filepath=f)
print('v138 ok', sc.get('model_version'))
