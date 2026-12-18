# v146 – סבב הענן, 18.12.2026 10:35. מראה בלבד: שום קודקוד, שום עצם ושום מידה לא שונו.
#   שונה רק החומר v145_gazit_ezrot (הכותלים הגבוהים של עזרת הנשים והעזרה: en__/azara__ 0.90).
# ממצא 49 (ענן 09:35, TP18e): מקרוב רואים שתי רשתות – קווי המישק הכהים שבמרקם התמונה (herod_tex, הטלת BOX)
#   ומסגרות השוליים של v145 (רשת v126, אבן 2.25 אמות), שאינן חופפות להם; האבנים נראות כלוחות עם מסגרת כפולה.
#   התיקון: (1) קווי המישק של המרקם מוחלשים – herod_mul 0.85→0.30 (הכתמים נשארים מן השיש, v92 ו-v126),
#   herod_bump 0.55→0.12; (2) מישק דק וכהה (כ-2 ס"מ) בדיוק על גבול התא של v126, במרכז השוליים המסותתים –
#   כך שנשארת רשת אחת: מישק, סביבו שוליים מסותתים, ובאמצע פני האבן.
# מקור: מידות ב,ה; רמב"ם בית הבחירה א,ח. צורת הסיתות והמישק – מראה בלבד, לפי שרידי הכותל.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v146' and not test: print('already v146'); sys.exit(0)
assert sc.get('model_version') == 'v145', sc.get('model_version')
m = bpy.data.materials['v145_gazit_ezrot']
users = [o.name for o in bpy.data.objects if any(s.material == m for s in o.material_slots)]
assert sorted(users) == ['azara__m_ffffff_0.00_0.90_tex', 'en__m_ffffff_0.00_0.90_tex'], users
T = m.node_tree; N = T.nodes; L = T.links
[i for i in N['herod_mul'].inputs if i.identifier == 'Factor_Float'][0].default_value = 0.30
N['herod_bump'].inputs['Strength'].default_value = 0.12
def node(t, name, x, y, **kw):
    n = N.new(t); n.name = n.label = name; n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math(name, op, x, y, a=None, b=None, c=None):
    n = node('ShaderNodeMath', name, x, y, operation=op)
    for i, v in enumerate((a, b, c)):
        if v is not None: n.inputs[i].default_value = v
    return n
J = 0.045 / 2.25   # חצי רוחב המישק ביחידות אבן (מישק כ-0.09 אמה ≈ 4 ס"מ, החלק הכהה כ-2 ס"מ)
jr = node('ShaderNodeMapRange', 'v146_joint', 500, -2300, interpolation_type='SMOOTHSTEP')
jr.inputs['From Min'].default_value = J * 0.4; jr.inputs['From Max'].default_value = J
jr.inputs['To Min'].default_value = 1.0; jr.inputs['To Max'].default_value = 0.0
L.new(N['v145_edge'].outputs[0], jr.inputs['Value'])
jm = math('v146_jmask', 'MULTIPLY', 680, -2300); L.new(jr.outputs['Result'], jm.inputs[0]); L.new(N['v145_nottop'].outputs[0], jm.inputs[1])
jd = math('v146_jdark', 'MULTIPLY_ADD', 850, -2300, b=-0.35, c=1.0); L.new(jm.outputs[0], jd.inputs[0])
jmul = node('ShaderNodeVectorMath', 'v146_mul_joint', 1150, -1500, operation='SCALE')
out = N['v145_mul_dark'].outputs[0]
bc = [l for l in L if l.from_socket == out][0]; L.remove(bc)
L.new(out, jmul.inputs[0]); L.new(jd.outputs[0], jmul.inputs['Scale'])
L.new(jmul.outputs[0], N['Principled BSDF'].inputs['Base Color'])
# שקע המישק: מוסיפים לגובה של v145_bump
hs = math('v146_h', 'MULTIPLY_ADD', 700, -2450, b=-1.5); L.new(jm.outputs[0], hs.inputs[0])
hl = [l for l in L if l.to_node.name == 'v145_bump' and l.to_socket.name == 'Height'][0]
h0 = hl.from_socket; L.remove(hl); L.new(h0, hs.inputs[2]); L.new(hs.outputs[0], N['v145_bump'].inputs['Height'])
if test:
    bpy.ops.wm.save_mainfile(filepath=f.replace('.blend', '_test.blend')); print('test saved'); sys.exit(0)
sc['model_version'] = 'v146'
bpy.ops.wm.save_mainfile(filepath=f)
print('v146 ok')
