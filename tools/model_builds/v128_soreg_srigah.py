# v128 – סבב הענן, 17.12.2026 07:35. מראה בלבד; שום מידה ושום קודקוד לא שונו.
# שימוש: /root/bpy313/bin/python tools/model_builds/v128_soreg_srigah.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 34 (TP19e): הפס החום-כהה בבסיס כותלי החיל, שנראה כקורת עץ אטומה, הוא הסורג (soreg__m_ffffff, חומר soreg_plain;
#   זוהה בהטלת קרניים מ-(‎-95,170,3.2) – פגיעות ב-y 135.65, z 0.4–1.25). הגאומטריה: 26 תיבות אטומות בעובי 0.3 ובגובה 1.7
#   (10 טפחים – מידות ב,ג; רמב"ם בית הבחירה ה,ג; measure_guard M002). ב-v96 החומר הוחלף לעץ, אבל התיבה נשארה מלאה.
# המקור לצורה: ברטנורא מידות ב,ג – "סורג. מחצה העשויה נקבים נקבים כמטה מסרגת בחבלים, והיא עשויה מדפי עץ ארכים וקצרים
#   שמרכיבין אותן זו על זו באלכסון" (data/texts/Bartenura_on_Mishnah_Middot.json).
# התיקון בחומר בלבד (אלפא, כמו מסכה): בפאות האנכיות סריגה אלכסונית ב-±45° – שליבה 0.085 אמה ופתח כ-0.2 אמה
#   (הצעת T12 ב-data/gpt_keyframes_review.md: שליבות כ-4 ס"מ ופתחים כ-10 ס"מ); עמודון מלא כל 4 אמות (רוחב 0.25 – מידת מודל
#   בלי מקור, מראה בלבד); מסגרת מלאה למטה (0.15) ולמעלה (מ-1.55); הפאות האופקיות (מכסה ותחתית) מלאות.
#   גוון לכל דף ±4% ואבק בתחתית (‎-12% ב-0.3 התחתונות). גובה הסורג, מקומו ועוביו – לא שונו.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
test = '--test' in args
if sc.get('model_version') == 'v128' and not test: print('already v128'); sys.exit(0)
assert sc.get('model_version') == 'v127', sc.get('model_version')
m = bpy.data.materials['soreg_plain']
assert [o.name for o in bpy.data.objects if any(s.material == m for s in o.material_slots)] == ['soreg__m_ffffff_0.00_0.90_tex']
T = m.node_tree; N = T.nodes; L = T.links
P, W = 0.285, 0.085          # פסיעה ורוחב שליבה (אמות)
POST, POSTW = 4.0, 0.25      # עמודון
RAIL_LO, RAIL_HI = 0.15, 1.55
def node(t, name, x, y, **kw):
    n = N.new(t); n.name = n.label = name; n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math(name, op, x, y, a=None, b=None):
    n = node('ShaderNodeMath', name, x, y, operation=op)
    for i, v in enumerate((a, b)):
        if v is not None: n.inputs[i].default_value = v
    return n
def lk(a, b): L.new(a, b)
geo = [n for n in N if n.type == 'NEW_GEOMETRY'][0]
sep = node('ShaderNodeSeparateXYZ', 'v128_pos', -900, -1200); lk(geo.outputs['Position'], sep.inputs[0])
sepn = node('ShaderNodeSeparateXYZ', 'v128_nrm', -900, -1400); lk(geo.outputs['Normal'], sepn.inputs[0])
anx = math('v128_anx', 'ABSOLUTE', -720, -1400); lk(sepn.outputs['X'], anx.inputs[0])
anz = math('v128_anz', 'ABSOLUTE', -720, -1480); lk(sepn.outputs['Z'], anz.inputs[0])
isx = math('v128_isx', 'GREATER_THAN', -560, -1400, b=0.5); lk(anx.outputs[0], isx.inputs[0])
horiz = math('v128_horiz', 'GREATER_THAN', -560, -1480, b=0.5); lk(anz.outputs[0], horiz.inputs[0])
hm = node('ShaderNodeMix', 'v128_h', -400, -1250, data_type='FLOAT')   # פאה שפונה ל-X: h = y, אחרת h = x
lk(isx.outputs[0], hm.inputs['Factor']); lk(sep.outputs['X'], hm.inputs['A']); lk(sep.outputs['Y'], hm.inputs['B'])
h = hm.outputs['Result']; z = sep.outputs['Z']
def slat(name, op, y):
    s = math(name + '_s', op, -220, y); lk(h, s.inputs[0]); lk(z, s.inputs[1])
    d = math(name + '_d', 'DIVIDE', -60, y, b=P); lk(s.outputs[0], d.inputs[0])
    fr = math(name + '_f', 'FRACT', 100, y); lk(d.outputs[0], fr.inputs[0])
    lt = math(name + '_lt', 'LESS_THAN', 260, y, b=W / P); lk(fr.outputs[0], lt.inputs[0])
    return lt, d
a1, d1 = slat('v128_diag1', 'ADD', -1150)
a2, d2 = slat('v128_diag2', 'SUBTRACT', -1300)
pd = math('v128_post_d', 'DIVIDE', -60, -1450, b=POST); lk(h, pd.inputs[0])
pf = math('v128_post_f', 'FRACT', 100, -1450); lk(pd.outputs[0], pf.inputs[0])
pt = math('v128_post', 'LESS_THAN', 260, -1450, b=POSTW / POST); lk(pf.outputs[0], pt.inputs[0])
rl = math('v128_rail_lo', 'LESS_THAN', 260, -1550, b=RAIL_LO); lk(z, rl.inputs[0])
rh = math('v128_rail_hi', 'GREATER_THAN', 260, -1630, b=RAIL_HI); lk(z, rh.inputs[0])
acc = None
for s in (a1, a2, pt, rl, rh, horiz):
    if acc is None: acc = s.outputs[0]; continue
    mx = math('v128_max', 'MAXIMUM', 440, -1400); lk(acc, mx.inputs[0]); lk(s.outputs[0], mx.inputs[1]); acc = mx.outputs[0]
bsdf = N['Principled BSDF']
lk(acc, bsdf.inputs['Alpha'])
# גוון לכל דף: הדף העליון (אלכסון 1) קובע, ±4%
fl = math('v128_dap', 'FLOOR', 260, -1000); lk(d1.outputs[0], fl.inputs[0])
wn = node('ShaderNodeTexWhiteNoise', 'v128_white', 420, -1000, noise_dimensions='1D'); lk(fl.outputs[0], wn.inputs['W'])
br = node('ShaderNodeMapRange', 'v128_bri', 580, -1000); br.inputs['To Min'].default_value = 0.96; br.inputs['To Max'].default_value = 1.04
lk(wn.outputs['Value'], br.inputs['Value'])
du = node('ShaderNodeMapRange', 'v128_avak', 580, -1150); du.inputs['From Min'].default_value = 0.0; du.inputs['From Max'].default_value = 0.3
du.inputs['To Min'].default_value = 0.88; du.inputs['To Max'].default_value = 1.0; du.clamp = True; lk(z, du.inputs['Value'])
k = math('v128_k', 'MULTIPLY', 740, -1050); lk(br.outputs['Result'], k.inputs[0]); lk(du.outputs['Result'], k.inputs[1])
base = [l for l in L if l.to_node == bsdf and l.to_socket.name == 'Base Color'][0]
src = base.from_socket; L.remove(base)
sv = node('ShaderNodeVectorMath', 'v128_mul', 900, -900, operation='SCALE')
lk(src, sv.inputs[0]); lk(k.outputs[0], sv.inputs['Scale']); lk(sv.outputs[0], bsdf.inputs['Base Color'])
m.surface_render_method = 'DITHERED'
if test:
    bpy.ops.wm.save_mainfile(filepath=f.replace('.blend', '_test.blend')); print('test saved'); sys.exit(0)
sc['model_version'] = 'v128'
bpy.ops.wm.save_mainfile(filepath=f)
print('v128 ok')
