# v145 – סבב הענן, 18.12.2026 08:35. מראה בלבד: שום קודקוד, שום עצם ושום מידה לא שונו.
#   נוסף חומר חדש v145_gazit_ezrot (עותק של limestone_warm), והוא הוצב רק בכותלים הגבוהים של עזרת הנשים ושל העזרה:
#   en__m_ffffff_0.00_0.90_tex (72 פאות) ו-azara__m_ffffff_0.00_0.90_tex (217 פאות). limestone_warm עצמו (עוד 26 עצמים:
#   רצפות, כרכובים, גגות הלשכות, החיל, ההיכל, העיר) לא שונה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v145_gazit_ezrot.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 48 (ענן 07:35, TP24i/TP27c): הכותל הגבוה של עזרת הנשים שמאחורי הלשכות חלק ובגוון אחיד – נקרא כבטון לעומת
#   כותלי הלשכות (v144) שלפניו. הסיבה: ב-limestone_warm יש גיוון לכל אבן 0.88–1.06 (v126) אבל אין שוליים מסותתים.
#   התיקון (בעותק בלבד), כמו v144 אבל על רשת v126 (אבן 2.25 אמות): גיוון 0.82–1.07 (מתון מ-v144, כי הכותל נראה מרחוק
#   ובשמש), שוליים מסותתים ברוחב 0.13 אמה – שקועים (Bump 0.6), כהים ב-8% ומחוספסים יותר; בפאה העליונה בלי מסגרת.
# מקור: מידות ב,ה; רמב"ם בית הבחירה א,ח ("בונין באבנים גדולות... ומסתתין אותן מבחוץ"). צורת הסיתות – מראה בלבד, לפי שרידי הכותל.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v145' and not test: print('already v145'); sys.exit(0)
assert sc.get('model_version') == 'v144', sc.get('model_version')

OBJS = {'en__m_ffffff_0.00_0.90_tex': 72, 'azara__m_ffffff_0.00_0.90_tex': 217}
src = bpy.data.materials['limestone_warm']
m = src.copy(); m.name = 'v145_gazit_ezrot'
for on, npoly in OBJS.items():
    ob = bpy.data.objects[on]
    assert len(ob.data.polygons) == npoly, on
    for s in ob.material_slots:
        assert s.material == src, (on, s.material)
        s.material = m
T = m.node_tree; N = T.nodes; L = T.links
# (1) גיוון חזק יותר
N['v126_bri'].inputs['To Min'].default_value = 0.82
N['v126_bri'].inputs['To Max'].default_value = 1.07

def node(t, name, x, y, **kw):
    n = N.new(t); n.name = n.label = name; n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math(name, op, x, y, a=None, b=None, c=None):
    n = node('ShaderNodeMath', name, x, y, operation=op)
    for i, v in enumerate((a, b, c)):
        if v is not None: n.inputs[i].default_value = v
    return n
# (2) שוליים: מרחק מגבול התא, ביחידות אבן (תא = 2.25 אמות). ry ו-cx הם הקואורדינטות לפני floor.
W = 0.13 / 2.25
fv = math('v145_fv', 'FRACT', -100, -1700); L.new(N['v126_ry'].outputs[0], fv.inputs[0])
fu = math('v145_fu', 'FRACT', -100, -1850); L.new(N['v126_cx'].outputs[0], fu.inputs[0])
def edge(nm, fr, y):
    a = math(nm + '_inv', 'SUBTRACT', 50, y, a=1.0); L.new(fr.outputs[0], a.inputs[1])
    b = math(nm + '_min', 'MINIMUM', 200, y); L.new(fr.outputs[0], b.inputs[0]); L.new(a.outputs[0], b.inputs[1])
    return b
ev = edge('v145_ev', fv, -1700); eu = edge('v145_eu', fu, -1850)
ed = math('v145_edge', 'MINIMUM', 350, -1780); L.new(ev.outputs[0], ed.inputs[0]); L.new(eu.outputs[0], ed.inputs[1])
# בפאה אופקית (ראש הכותל) אין עמודה אמינה – שם בלי מסגרת
mr = node('ShaderNodeMapRange', 'v145_margin', 500, -1780, interpolation_type='SMOOTHSTEP')
mr.inputs['From Min'].default_value = W * 0.55; mr.inputs['From Max'].default_value = W
mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
L.new(ed.outputs[0], mr.inputs['Value'])
nt = math('v145_nottop', 'SUBTRACT', 500, -1950, a=1.0); L.new(N['v126_top'].outputs[0], nt.inputs[1])
mk = math('v145_mask', 'MULTIPLY', 680, -1850); L.new(mr.outputs['Result'], mk.inputs[0]); L.new(nt.outputs[0], mk.inputs[1])
# צבע: כהה ב-8% במסגרת (ב-A/B הראשון 12% ו-Bump 0.8 נראו בשמש כפוגות אריחים – הוחלש)
dk = math('v145_dark', 'MULTIPLY_ADD', 850, -1850, b=-0.08, c=1.0); L.new(mk.outputs[0], dk.inputs[0])
mul2 = node('ShaderNodeVectorMath', 'v145_mul_dark', 1000, -1500, operation='SCALE')
bc = [l for l in L if l.to_node.name == 'Principled BSDF' and l.to_socket.name == 'Base Color'][0]
s0 = bc.from_socket; L.remove(bc)
L.new(s0, mul2.inputs[0]); L.new(dk.outputs[0], mul2.inputs['Scale'])
L.new(mul2.outputs[0], N['Principled BSDF'].inputs['Base Color'])
# חספוס: +0.12 במסגרת
rl = [l for l in L if l.to_node.name == 'Principled BSDF' and l.to_socket.name == 'Roughness'][0]
r0 = rl.from_socket; L.remove(rl)
ra = math('v145_rough', 'MULTIPLY_ADD', 1000, -2000, b=0.12); L.new(mk.outputs[0], ra.inputs[0]); L.new(r0, ra.inputs[2])
rc = math('v145_rough_clamp', 'MINIMUM', 1150, -2000, b=1.0); L.new(ra.outputs[0], rc.inputs[0])
L.new(rc.outputs[0], N['Principled BSDF'].inputs['Roughness'])
# שקע: Bump נוסף בין herod_bump ל-Bump
bl = [l for l in L if l.from_node.name == 'herod_bump' and l.to_node.name == 'Bump'][0]
L.remove(bl)
nb = node('ShaderNodeBump', 'v145_bump', 850, -2150)
nb.inputs['Strength'].default_value = 0.6; nb.inputs['Distance'].default_value = 0.04
neg = math('v145_neg', 'MULTIPLY', 700, -2150, b=-1.0); L.new(mk.outputs[0], neg.inputs[0])
L.new(neg.outputs[0], nb.inputs['Height']); L.new(N['herod_bump'].outputs['Normal'], nb.inputs['Normal'])
L.new(nb.outputs['Normal'], N['Bump'].inputs['Normal'])
if test:
    bpy.ops.wm.save_mainfile(filepath=f.replace('.blend', '_test.blend')); print('test saved'); sys.exit(0)
sc['model_version'] = 'v145'
bpy.ops.wm.save_mainfile(filepath=f)
print('v145 ok')
