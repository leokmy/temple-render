# v218 – סבב הענן 24.12.2026 10:34. מראה (חומר) בלבד: שום קודקוד, מידה או מקום לא השתנו.
# הממצא (ממצא 60, בעין, V217a_tapuach_karov/tzafon, 1280x720/64, ריצה 51538190685): קו המגע של התפוח עם גג המזבח חד ונקי –
#   הערמה נראית כמונחת על סיד לבן, בלי אפר שנשפך ממנה אל הגג.
# הסיבה (נבדק ברינדור מקומי, כשצבע האפר של v212 הוחלף באדום): האפר של v212 קיים (רדיוס 5–11.5 סביב התפוח), אבל בשמש
#   הצהריים, בחשיפה הנעולה ובמיפוי AgX, ערבוב של כ-60% לאפור 0.3 על סיד בהיר נבלע באור, ומקרוב לא נראה. וגם אין בו מעבר
#   צמוד לשולי הערמה.
# התיקון (בתוך altar_lime_plaster, אחרי v212_wear_mix, רק על פני הגג – אותו מסנן z ונורמל של v212):
#   (א) רצועת מעבר: אפר בגוון שולי התפוח, כמעט מלא בשולי הערמה (רדיוס הבסיס R0, נמדד מן התיבה), דועך עד R0+1.1 אמה;
#       השפה החיצונה משוננת ברעש, כדי שלא תיראה טבעת.
#   (ב) פירורי פחם דקים ומפוזרים עד R0+1.8 – אפר ופחם שנשרו מן הערמה ("החלו מעלין באפר על גבי התפוח. ותפוח היה
#       באמצע המזבח" – תמיד ב,ב; הלשון אומתה מול data/texts/Mishnah_Tamid.json).
#   הלובן של שאר הגג נשאר ("ומלבנים אותן פעמים בשנה" – מידות ג,ד).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v218_maavar_efer.py work/model.blend [--test] [--ring 0.9] [--crumbs 0.8] [--out X.blend]
import bpy, sys, os
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
RING, CRUMBS = opt('--ring', 0.9), opt('--crumbs', 0.8)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v218' and not test: print('already v218'); sys.exit(0)
assert sc.get('model_version') == 'v217', sc.get('model_version')

o = bpy.data.objects['tapuach_ash_mound']; c = [o.matrix_world @ Vector(v) for v in o.bound_box]
mn = [min(v[i] for v in c) for i in range(3)]; mx = [max(v[i] for v in c) for i in range(3)]
CX, CY = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
R0 = min(mx[0] - mn[0], mx[1] - mn[1]) / 2          # רדיוס בסיס הערמה
roof = bpy.data.objects['mizbeach__m_ffffff_0.00_1.00_tex']
TOPZ = max((roof.matrix_world @ Vector(v)).z for v in roof.bound_box)
assert abs(mn[2] - TOPZ) < 1e-3, (mn[2], TOPZ)      # v217: הערמה יושבת על הגג
print('tapuach', round(CX, 2), round(CY, 2), 'R0', round(R0, 2), 'roof', round(TOPZ, 3))

m = bpy.data.materials['altar_lime_plaster']; T = m.node_tree; N = T.nodes; L = T.links
assert 'v218_ring_mix' not in N
p = N['Principled BSDF']; prev = N['v212_wear_mix']
def sk(socks, name): return [x for x in socks if x.name == name and x.enabled][0]
assert p.inputs['Base Color'].links[0].from_node == prev
def node(t, name, x, y, **kw):
    n = N.new(t); n.name = n.label = name; n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math(op, name, x, y, a=None, b=None):
    n = node('ShaderNodeMath', name, x, y, operation=op)
    for i, v in ((0, a), (1, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
def ss(v, a, b, name, x, y, inv=False):
    n = node('ShaderNodeMapRange', name, x, y, interpolation_type='SMOOTHSTEP'); L.new(v, n.inputs['Value'])
    n.inputs['From Min'].default_value = a; n.inputs['From Max'].default_value = b
    n.inputs['To Min'].default_value = 1.0 if inv else 0.0; n.inputs['To Max'].default_value = 0.0 if inv else 1.0
    return n.outputs['Result']
X0, Y0 = prev.location.x, prev.location.y - 900
geo = N['v212_geo']; top = N['v212_top'].outputs[0]
sp = node('ShaderNodeSeparateXYZ', 'v218_pos', X0 - 1400, Y0); L.new(geo.outputs['Position'], sp.inputs[0])
dx = math('SUBTRACT', 'v218_dx', X0 - 1200, Y0, sp.outputs['X'], CX)
dy = math('SUBTRACT', 'v218_dy', X0 - 1200, Y0 - 80, sp.outputs['Y'], CY)
r = math('SQRT', 'v218_r', X0 - 1000, Y0, math('ADD', 'v218_r2', X0 - 1100, Y0,
         math('MULTIPLY', 'v218_dx2', X0 - 1150, Y0, dx, dx), math('MULTIPLY', 'v218_dy2', X0 - 1150, Y0 - 80, dy, dy)))
# שפה משוננת: רדיוס + רעש (±0.45 אמה)
jn = node('ShaderNodeTexNoise', 'v218_jag_noise', X0 - 1200, Y0 + 250); L.new(geo.outputs['Position'], jn.inputs['Vector'])
jn.inputs['Scale'].default_value = 1.6; jn.inputs['Detail'].default_value = 5; jn.inputs['Roughness'].default_value = 0.6
rj = math('ADD', 'v218_rj', X0 - 800, Y0, r, math('MULTIPLY', 'v218_jag', X0 - 950, Y0 + 250, math('SUBTRACT', 'v218_jag0', X0 - 1000, Y0 + 250, jn.outputs['Fac'], 0.5), 0.9))
ring = ss(rj, R0 - 0.1, R0 + 1.1, 'v218_ring_rad', X0 - 600, Y0, inv=True)
mot = node('ShaderNodeTexNoise', 'v218_mottle', X0 - 800, Y0 + 450); L.new(geo.outputs['Position'], mot.inputs['Vector'])
mot.inputs['Scale'].default_value = 6.0; mot.inputs['Detail'].default_value = 4
motr = node('ShaderNodeMapRange', 'v218_mottle_r', X0 - 600, Y0 + 450); L.new(mot.outputs['Fac'], motr.inputs['Value'])
motr.inputs['From Min'].default_value = 0.3; motr.inputs['From Max'].default_value = 0.7; motr.inputs['To Min'].default_value = 0.7; motr.inputs['To Max'].default_value = 1.0
ringf = math('MULTIPLY', 'v218_ring_f', X0 - 200, Y0, math('MULTIPLY', 'v218_ring_a', X0 - 400, Y0, ring, motr.outputs['Result']),
             math('MULTIPLY', 'v218_ring_b', X0 - 400, Y0 - 120, top, RING))
# פירורי פחם: רעש דק, סף גבוה, עד R0+1.8
cn = node('ShaderNodeTexNoise', 'v218_crumb_noise', X0 - 800, Y0 - 300); L.new(geo.outputs['Position'], cn.inputs['Vector'])
cn.inputs['Scale'].default_value = 55.0; cn.inputs['Detail'].default_value = 2; cn.inputs['Roughness'].default_value = 0.5
cspk = ss(cn.outputs['Fac'], 0.57, 0.61, 'v218_crumb_spk', X0 - 600, Y0 - 300)
crad = ss(r, R0 + 0.3, R0 + 1.8, 'v218_crumb_rad', X0 - 600, Y0 - 450, inv=True)
crumbf = math('MULTIPLY', 'v218_crumb_f', X0 - 200, Y0 - 300, math('MULTIPLY', 'v218_crumb_a', X0 - 400, Y0 - 300, cspk, crad),
              math('MULTIPLY', 'v218_crumb_b', X0 - 400, Y0 - 420, top, CRUMBS))
c1 = node('ShaderNodeMix', 'v218_ring_mix', X0 + 200, prev.location.y, data_type='RGBA', blend_type='MIX', clamp_factor=True)
L.new(sk(prev.outputs, 'Result'), sk(c1.inputs, 'A')); L.new(ringf, sk(c1.inputs, 'Factor'))
sk(c1.inputs, 'B').default_value = (0.20, 0.185, 0.17, 1)   # אפר אפור-חום; כהה, כי בשמש הצהריים ובחשיפה הנעולה סיד בהיר יושב בכתף של AgX
c2 = node('ShaderNodeMix', 'v218_crumb_mix', X0 + 400, prev.location.y, data_type='RGBA', blend_type='MIX', clamp_factor=True)
L.new(sk(c1.outputs, 'Result'), sk(c2.inputs, 'A')); L.new(crumbf, sk(c2.inputs, 'Factor'))
sk(c2.inputs, 'B').default_value = (0.06, 0.055, 0.05, 1)    # פחם
L.new(sk(c2.outputs, 'Result'), p.inputs['Base Color'])
m['v218'] = 'מעבר אפר צמוד לתפוח %.2f (רדיוס %.2f–%.2f) ופירורי פחם %.2f עד %.2f; מראה בלבד (תמיד ב,ב; מידות ג,ד)' % (RING, R0, R0 + 1.1, CRUMBS, R0 + 1.8)
if not test:
    sc['model_version'] = 'v218'
    sc['v218_note'] = 'altar_lime_plaster: ash transition ring hugging the tapuach base (jagged edge) and fine charcoal crumbs on the altar top. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v218', outp)
