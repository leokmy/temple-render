# v155 – סבב הענן 20.12.2026 02:35. מראה בלבד: שום מידה, שום קודקוד ושום עצם קיים לא שונו – רק חומרים חדשים שהוצמדו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v155_lehavot_shkufot_bsis.py work/model.blend [--test] [--out X.blend]
#
# ממצא 38, המשך (הבא בתור (1) מ-v154, TP23g/CK1c): 41 הלשונות של v153 נראות כלהבים נפרדים ואטומים, עם תחתית חדה
#   שננעצת בגוף האש; הגחלים זוהרים חלש מדי במרכז.
# התיקון (חומרים בלבד; הישנים נשארים בקובץ, לא מוחקים):
#   (א) החומר moked_medura_tongue_v153 עודכן במקומו (השם נבדק ב-measure_guard); המקור נשמר כ-moked_medura_tongue_v153_makor:
#       - שוליים שקופים יותר: edge בחזקה 1.6 במקום 0.8, וכל האטימות כפולה 0.6; גוון הגוף כתום רווי יותר (G 0.28→0.20);
#       - חיבור בבסיס: האטימות עולה מ-0 ל-1 ב-h 0–0.10 (smoothstep), כך שתחתית הלשון נבלעת בגוף האש של v154
#         ואין "שורש" חד; הגוון בבסיס – כתום גוף האש (1.0,0.36,0.05) ולא צהוב-לבן.
#   (ב) moked_gechalim_v155 (עותק של v154) על fire__moked_medura_gechalim_v154: עוצמת הפליטה 2.4→5.0, סדקים רחבים יותר (14→7),
#       והחום (hot) מוגבר במרכז (hot^0.7) – הגחלים במרכז זוהרים יותר, בשוליים כמעט כמו קודם.
#   (ג) moked_bsis_esh_v155 (עותק של v154) על fire__moked_medura_bsis_v154: הפליטה בבסיס 1.5→1.9, כדי שגוף האש ייראה
#       כמקור שממנו הלשונות יוצאות.
#   מקור למקום כמו v65/v153/v154: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); מידות א,ו ופירוש המשניות לרמב"ם שם.
#   צורת האש וגוונה – מראה בלבד, בלי מידה.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v155' and not test: print('already v155'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v154', sc.get('model_version')


def mathnode(nt, op, a, b=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]


def node(nt, typ, **kw):
    return [n for n in nt.nodes if n.bl_idname == typ and all(getattr(n, k) == v for k, v in kw.items())]


# ---- (א) הלשונות ----
tg = D.objects['fire__moked_medura_lehavot_v153']
# measure_guard (v153) דורש שהחומר על הלשונות ייקרא moked_medura_tongue_v153 – לכן משנים אותו במקומו,
# ושומרים עותק של המקור בשם moked_medura_tongue_v153_makor (use_fake_user – לא נמחק).
m = D.materials['moked_medura_tongue_v153']
if 'moked_medura_tongue_v153_makor' not in D.materials:
    _k = m.copy(); _k.name = 'moked_medura_tongue_v153_makor'; _k.use_fake_user = True
nt = m.node_tree; Lk = nt.links
mx = node(nt, 'ShaderNodeMixShader')[0]
lw = node(nt, 'ShaderNodeLayerWeight')[0]
h = node(nt, 'ShaderNodeAttribute')[0].outputs['Fac']
old_alpha = mx.inputs['Fac'].links[0].from_socket          # MINIMUM(MAXIMUM(alpha))
# שוליים: מחליפים את חזקת ה-edge (0.8) ב-1.6
for n in node(nt, 'ShaderNodeMath', operation='POWER'):
    if n.inputs[1].default_value == 0.8 and not n.inputs[1].is_linked:
        n.inputs[1].default_value = 1.6
# בסיס: smoothstep על h ב-0..0.10
base = nt.nodes.new('ShaderNodeMapRange'); base.interpolation_type = 'SMOOTHSTEP'
base.inputs['From Min'].default_value = 0.0; base.inputs['From Max'].default_value = 0.10
Lk.new(h, base.inputs['Value'])
a2 = mathnode(nt, 'MULTIPLY', mathnode(nt, 'MULTIPLY', old_alpha, base.outputs['Result']), 0.6)
Lk.new(a2, mx.inputs['Fac'])
ramp = node(nt, 'ShaderNodeValToRGB')[0]
ramp.color_ramp.elements[0].color = (1.0, 0.36, 0.05, 1)    # בסיס – כגוף האש
ramp.color_ramp.elements[1].color = (1.0, 0.20, 0.01, 1)   # גוף: כתום רווי יותר (היה 0.28) – פחות ורדרד ב-AgX
el = ramp.color_ramp.elements.new(0.12); el.color = (1.0, 0.62, 0.16, 1)   # ליבה צהובה מעט מעל הבסיס
m['v155'] = 'ממצא 38: שוליים שקופים יותר (edge^1.6, ×0.6), גוף כתום רווי יותר, אטימות עולה מן הבסיס (smoothstep h 0–0.10), בסיס בגוון גוף האש'
tg['v155'] = 'החומר moked_medura_tongue_v153 עודכן במקומו (מקור: moked_medura_tongue_v153_makor) – מראה בלבד'

# ---- (ב) הגחלים ----
gc = D.objects['fire__moked_medura_gechalim_v154']
m = D.materials['moked_gechalim_v154'].copy(); m.name = 'moked_gechalim_v155'
nt = m.node_tree
bs = node(nt, 'ShaderNodeBsdfPrincipled')[0]; bs.inputs['Emission Strength'].default_value = 5.0
for n in node(nt, 'ShaderNodeMath', operation='MULTIPLY'):          # סדקים רחבים יותר: 14 → 7
    if n.inputs[1].default_value == 14.0 and not n.inputs[1].is_linked: n.inputs[1].default_value = 7.0
at_ = node(nt, 'ShaderNodeAttribute')[0]
for lnk in list(at_.outputs['Fac'].links):
    dst = lnk.to_socket; nt.links.remove(lnk)
    nt.links.new(mathnode(nt, 'POWER', at_.outputs['Fac'], 0.7), dst)
m['v155'] = 'ממצא 38: פליטה 2.4→5.0, סדקים רחבים (14→7), חום hot^0.7 – זוהר חזק יותר במרכז הערימה'
gc.data.materials[0] = m
gc['v155'] = 'חומר moked_gechalim_v155 (מראה בלבד)'

# ---- (ג) גוף האש ----
bo = D.objects['fire__moked_medura_bsis_v154']
m = D.materials['moked_bsis_esh_v154'].copy(); m.name = 'moked_bsis_esh_v155'
nt = m.node_tree
em = node(nt, 'ShaderNodeEmission')[0]
src = em.inputs['Strength'].links[0].from_node            # ADD(0.4, MULT(1-h, 1.1))
mul = src.inputs[1].links[0].from_node
assert mul.operation == 'MULTIPLY' and abs(mul.inputs[1].default_value - 1.1) < 1e-6
mul.inputs[1].default_value = 1.5
m['v155'] = 'ממצא 38: פליטה בבסיס 1.5→1.9'
bo.data.materials[0] = m
bo['v155'] = 'חומר moked_bsis_esh_v155 (מראה בלבד)'

for o in (tg, gc, bo):
    print(o.name, '->', o.data.materials[0].name)
if not test:
    sc['model_version'] = 'v155'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v155 ok', outp)
