# v144 – סבב הענן, 18.12.2026 07:35. מראה בלבד: שום קודקוד, שום עצם ושום מידה לא שונו.
#   נוסף חומר חדש v144_gazit_lishkot (עותק של limestone_ashlar), והוא הוצב רק בכותלי ארבע לשכות עזרת הנשים:
#   etzim, shmanya, nezirim, metzoraim (48 פאות כל אחת). limestone_ashlar עצמו (עוד 68 עצמים) לא שונה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v144_gazit_lishkot.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 47 (ענן 06:35, TP24h/TP27b): כותלי הלשכות מבפנים חלקים, בגוון כמעט אחיד ובשתי אבן גדולה – נקראים כבטון.
#   הסיבה: הגיוון לכל אבן של v127 (0.88–1.06) חלש מכדי להיראות בצל ובמרחק, ואין שוליים מסותתים סביב האבן.
#   התיקון (בעותק בלבד): (1) גיוון לכל אבן 0.80–1.08 ורמפת גוון מעט רחבה יותר;
#   (2) שוליים מסותתים (מסגרת) ברוחב כ-0.13 אמה סביב כל אבן, לפי אותו רשת אבנים של v127 (שורה/עמודה, אבן 2.25 אמות):
#       המסגרת שקועה מעט (Bump נוסף אחרי herod_bump), כהה ב-12% ומחוספסת יותר – כמו בגזית ההרודיאנית בכותל.
# מקור: מידות ב,ה (ארבע לשכות במקצועות עזרת הנשים, "ולא היו מקורות"); בנין אבני גזית – מידות א,א ואילך; רמב"ם בית
#   הבחירה א,ח ("בונין באבנים גדולות... ומסתתין אותן מבחוץ ואחר כך מכניסין אותן לבנין"). צורת הסיתות עצמה אינה במקור – מראה בלבד, לפי שרידי הכותל.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v144' and not test: print('already v144'); sys.exit(0)
assert sc.get('model_version') == 'v143', sc.get('model_version')

OBJS = ['etzim__m_ffffff_0.00_0.90_tex', 'shmanya__m_ffffff_0.00_0.90_tex',
        'nezirim__m_ffffff_0.00_0.90_tex', 'metzoraim__m_ffffff_0.00_0.90_tex']
src = bpy.data.materials['limestone_ashlar']
m = src.copy(); m.name = 'v144_gazit_lishkot'
for on in OBJS:
    ob = bpy.data.objects[on]
    assert len(ob.data.polygons) == 48, on
    for s in ob.material_slots:
        assert s.material == src, (on, s.material)
        s.material = m
T = m.node_tree; N = T.nodes; L = T.links
# (1) גיוון חזק יותר
N['v127_bri'].inputs['To Min'].default_value = 0.80
N['v127_bri'].inputs['To Max'].default_value = 1.08
e = N['v127_tint_ramp'].color_ramp.elements
e[0].color = (0.95, 1.0, 1.05, 1); e[1].color = (1.06, 1.0, 0.92, 1)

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
fv = math('v144_fv', 'FRACT', -100, -1700); L.new(N['v127_ry'].outputs[0], fv.inputs[0])
fu = math('v144_fu', 'FRACT', -100, -1850); L.new(N['v127_cx'].outputs[0], fu.inputs[0])
def edge(nm, fr, y):
    a = math(nm + '_inv', 'SUBTRACT', 50, y, a=1.0); L.new(fr.outputs[0], a.inputs[1])
    b = math(nm + '_min', 'MINIMUM', 200, y); L.new(fr.outputs[0], b.inputs[0]); L.new(a.outputs[0], b.inputs[1])
    return b
ev = edge('v144_ev', fv, -1700); eu = edge('v144_eu', fu, -1850)
ed = math('v144_edge', 'MINIMUM', 350, -1780); L.new(ev.outputs[0], ed.inputs[0]); L.new(eu.outputs[0], ed.inputs[1])
# בפאה אופקית (ראש הכותל) אין עמודה אמינה – שם בלי מסגרת
mr = node('ShaderNodeMapRange', 'v144_margin', 500, -1780, interpolation_type='SMOOTHSTEP')
mr.inputs['From Min'].default_value = W * 0.55; mr.inputs['From Max'].default_value = W
mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
L.new(ed.outputs[0], mr.inputs['Value'])
nt = math('v144_nottop', 'SUBTRACT', 500, -1950, a=1.0); L.new(N['v127_top'].outputs[0], nt.inputs[1])
mk = math('v144_mask', 'MULTIPLY', 680, -1850); L.new(mr.outputs['Result'], mk.inputs[0]); L.new(nt.outputs[0], mk.inputs[1])
# צבע: כהה ב-12% במסגרת
dk = math('v144_dark', 'MULTIPLY_ADD', 850, -1850, b=-0.12, c=1.0); L.new(mk.outputs[0], dk.inputs[0])
mul2 = node('ShaderNodeVectorMath', 'v144_mul_dark', 1000, -1500, operation='SCALE')
bc = [l for l in L if l.to_node.name == 'Principled BSDF' and l.to_socket.name == 'Base Color'][0]
s0 = bc.from_socket; L.remove(bc)
L.new(s0, mul2.inputs[0]); L.new(dk.outputs[0], mul2.inputs['Scale'])
L.new(mul2.outputs[0], N['Principled BSDF'].inputs['Base Color'])
# חספוס: +0.12 במסגרת
rl = [l for l in L if l.to_node.name == 'Principled BSDF' and l.to_socket.name == 'Roughness'][0]
r0 = rl.from_socket; L.remove(rl)
ra = math('v144_rough', 'MULTIPLY_ADD', 1000, -2000, b=0.12); L.new(mk.outputs[0], ra.inputs[0]); L.new(r0, ra.inputs[2])
rc = math('v144_rough_clamp', 'MINIMUM', 1150, -2000, b=1.0); L.new(ra.outputs[0], rc.inputs[0])
L.new(rc.outputs[0], N['Principled BSDF'].inputs['Roughness'])
# שקע: Bump נוסף בין herod_bump ל-Bump
bl = [l for l in L if l.from_node.name == 'herod_bump' and l.to_node.name == 'Bump'][0]
L.remove(bl)
nb = node('ShaderNodeBump', 'v144_bump', 850, -2150)
nb.inputs['Strength'].default_value = 0.8; nb.inputs['Distance'].default_value = 0.04
neg = math('v144_neg', 'MULTIPLY', 700, -2150, b=-1.0); L.new(mk.outputs[0], neg.inputs[0])
L.new(neg.outputs[0], nb.inputs['Height']); L.new(N['herod_bump'].outputs['Normal'], nb.inputs['Normal'])
L.new(nb.outputs['Normal'], N['Bump'].inputs['Normal'])
if test:
    bpy.ops.wm.save_mainfile(filepath=f.replace('.blend', '_test.blend')); print('test saved'); sys.exit(0)
sc['model_version'] = 'v144'
bpy.ops.wm.save_mainfile(filepath=f)
print('v144 ok')
