# v219 – סבב הענן 24.12.2026 11:35. מראה (חומר) בלבד: שום קודקוד, מידה או מקום לא השתנו.
# הממצא (ממצא 61, בעין, V218a_tapuach_karov/tzafon, 1280x720/64, ריצה 51548631116): פירורי הפחם של v218 אחידים בגודל
#   ובצפיפות, וגם רחוק מן הערמה נראים כטרצו (נקודות שוות על כל הגג). קו המגע בין הערמה לסיד עדיין חד, בעיקר בצפון.
# הסיבה: (א) רעש אחד (קנה 55) בסף קבוע, ודעיכה רכה עד R0+1.8 – אין אשכולות ואין שינוי גודל;
#   (ב) רצועת האפר של v218 כהה (0.20) ודקה ביחס לבהירות הערמה (0.27–0.5), ולכן אין "חצאית" בגוון הערמה עצמה בשוליים.
# התיקון (בתוך altar_lime_plaster, אחרי v218_crumb_mix, אותו מסנן גג של v212):
#   (א) פירורים: מסכת אשכולות ברעש קנה גדול (1.3, סף 0.40–0.58) – יש מקומות בלי פירורים כלל; שני קני פירור (55 ו-22) – פירורים בגדלים שונים;
#       דעיכה מהירה (בריבוע) עד R0+1.4 במקום R0+1.8. מחליף את מקדם v218_crumb_mix (הצמתים של v218 נשארים בקובץ).
#   (ב) חצאית אפר בגוון הערמה (0.22,0.21,0.195 – כהה מאמצע הרמפה של ash_T089_tapuach_v213, כי שכבת האבק שאחרי ה-Base Color מבהירה; נבדק ברינדור אבחון מקומי, שבו צבע החצאית הוחלף זמנית לצבע בולט; המודל לא שונה בזה), כמעט מלאה מ-R0-0.15 ודועכת עד
#       R0+0.7, בשפה משוננת דקה (±0.3) – הערמה "נשפכת" אל הגג במקום לעמוד עליו בקו.
#   מקור: "החלו מעלין באפר על גבי התפוח. ותפוח היה באמצע המזבח" (תמיד ב,ב); וכן רמב"ם תמידין ומוספין ב,יג (הדשן נגרף מכל צדדי המזבח אל התפוח). הלובן של שאר הגג נשאר (מידות ג,ד).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v219_pirurim_tzvirim.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v219' and not test: print('already v219'); sys.exit(0)
assert sc.get('model_version') == 'v218', sc.get('model_version')

o = bpy.data.objects['tapuach_ash_mound']; c = [o.matrix_world @ Vector(v) for v in o.bound_box]
mn = [min(v[i] for v in c) for i in range(3)]; mx = [max(v[i] for v in c) for i in range(3)]
CX, CY = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
R0 = min(mx[0] - mn[0], mx[1] - mn[1]) / 2
m = bpy.data.materials['altar_lime_plaster']; T = m.node_tree; N = T.nodes; L = T.links
assert 'v219_skirt_mix' not in N
p = N['Principled BSDF']; prev = N['v218_crumb_mix']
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
def noise(name, x, y, scale, detail, rough=0.5):
    n = node('ShaderNodeTexNoise', name, x, y); L.new(geo.outputs['Position'], n.inputs['Vector'])
    n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    return n.outputs['Fac']
X0, Y0 = prev.location.x, prev.location.y - 1800
geo = N['v212_geo']; top = N['v212_top'].outputs[0]; r = N['v218_r'].outputs[0]
# (א) פירורים
clus = ss(noise('v219_clus_noise', X0 - 900, Y0, 1.3, 3), 0.40, 0.58, 'v219_clus', X0 - 700, Y0)
s1 = ss(noise('v219_crumb1', X0 - 900, Y0 - 200, 55.0, 2), 0.58, 0.62, 'v219_spk1', X0 - 700, Y0 - 200)
s2 = ss(noise('v219_crumb2', X0 - 900, Y0 - 400, 22.0, 2), 0.63, 0.67, 'v219_spk2', X0 - 700, Y0 - 400)
spk = math('MAXIMUM', 'v219_spk', X0 - 500, Y0 - 300, s1, s2)
crad = ss(r, R0 + 0.1, R0 + 1.4, 'v219_crumb_rad', X0 - 700, Y0 - 600, inv=True)
crad2 = math('MULTIPLY', 'v219_crumb_rad2', X0 - 500, Y0 - 600, crad, crad)
cf = math('MULTIPLY', 'v219_crumb_f', X0 - 100, Y0 - 300,
          math('MULTIPLY', 'v219_crumb_a', X0 - 300, Y0 - 300, spk, math('MULTIPLY', 'v219_crumb_c', X0 - 300, Y0 - 500, clus, crad2)),
          math('MULTIPLY', 'v219_crumb_b', X0 - 300, Y0 - 700, top, 0.85))
fac = sk(prev.inputs, 'Factor')
for l in list(fac.links): L.remove(l)
L.new(cf, fac)
# (ב) חצאית
jn = noise('v219_skirt_jag_n', X0 - 900, Y0 + 300, 2.4, 4, 0.6)
rj = math('ADD', 'v219_skirt_rj', X0 - 500, Y0 + 300, r, math('MULTIPLY', 'v219_skirt_jag', X0 - 700, Y0 + 300,
          math('SUBTRACT', 'v219_skirt_j0', X0 - 800, Y0 + 300, jn, 0.5), 0.6))
skirt = ss(rj, R0 - 0.15, R0 + 0.7, 'v219_skirt_rad', X0 - 300, Y0 + 300, inv=True)
sf = math('MULTIPLY', 'v219_skirt_f', X0 - 100, Y0 + 300, skirt, math('MULTIPLY', 'v219_skirt_b', X0 - 300, Y0 + 450, top, 0.95))
c3 = node('ShaderNodeMix', 'v219_skirt_mix', prev.location.x + 200, prev.location.y, data_type='RGBA', blend_type='MIX', clamp_factor=True)
L.new(sk(prev.outputs, 'Result'), sk(c3.inputs, 'A')); L.new(sf, sk(c3.inputs, 'Factor'))
sk(c3.inputs, 'B').default_value = (0.22, 0.21, 0.195, 1)
L.new(sk(c3.outputs, 'Result'), p.inputs['Base Color'])
m['v219'] = 'פירורים באשכולות ובשני גדלים, דעיכה בריבוע עד %.2f; חצאית אפר בגוון הערמה עד %.2f; מראה בלבד (תמיד ב,ב; מידות ג,ד)' % (R0 + 1.4, R0 + 0.7)
if not test:
    sc['model_version'] = 'v219'
    sc['v219_note'] = 'altar_lime_plaster: clustered two-size charcoal crumbs with squared falloff; ash skirt in mound tone at the tapuach base. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v219', outp)
