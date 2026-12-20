# v157 – סבב הענן 20.12.2026 04:35. מראה בלבד: שום מידה, שום קודקוד ושום עצם קיים לא שונו – רק חומר חדש שהוצמד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v157_bsis_esh_adom.py work/model.blend [--test] [--out X.blend]
#
# ממצא 38, המשך (בדיקה בעין של TP23i, v156): בפנורמה בחשיפה 1.4 גוף האש שמתחת לגחלים (moked_bsis_esh_v155,
#   פליטה עד 1.9, צבע 1.0,0.36,0.05) זוהר ורוד-מנומר ושוטף את הגחלים הכהים. הסיבה: כתום בהיר נשרף לוורוד ב-AgX.
# התיקון (חומר בלבד; moked_bsis_esh_v155 נשאר בקובץ, לא מוחקים):
#   moked_bsis_esh_v157 (עותק של v155) על fire__moked_medura_bsis_v154:
#   (א) צבע הפליטה אדום עמוק (0.70,0.06,0.005) במקום כתום בהיר;
#   (ב) פליטה 0.4+1.5(1-h) → 0.12+0.55(1-h), כלומר עד 0.67 במקום 1.9;
#   (ג) אטימות 0.55 → 0.35, כדי שהגחלים ייראו דרכו;
#   (ד) moked_gechalim_v157 (עותק של v156): פליטת הגחלים 4.0 → 2.5 – כתום רווי במקום סלמון.
#   מקור למקום כמו v65/v153–v156: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); מידות א,ו ופירוש המשניות לרמב"ם שם.
#   צורת האש וגוונה – מראה בלבד, בלי מידה.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v157' and not test: print('already v157'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v156', sc.get('model_version')

bo = D.objects['fire__moked_medura_bsis_v154']
m = D.materials['moked_bsis_esh_v155'].copy(); m.name = 'moked_bsis_esh_v157'
nt = m.node_tree
em = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeEmission'][0]
em.inputs['Color'].default_value = (0.70, 0.06, 0.005, 1)                 # (א)
add = em.inputs['Strength'].links[0].from_node                             # ADD(0.4, MULT(1-h, 1.5))
assert add.operation == 'ADD' and abs(add.inputs[0].default_value - 0.4) < 1e-6
mul = add.inputs[1].links[0].from_node
k = [i for i in mul.inputs[:2] if not i.is_linked][0]
assert mul.operation == 'MULTIPLY' and abs(k.default_value - 1.5) < 1e-6
add.inputs[0].default_value = 0.12; k.default_value = 0.55       # (ב)
op = [i for n in nt.nodes if n.bl_idname == 'ShaderNodeMath' and n.operation == 'MULTIPLY'
      for i in n.inputs[:2] if n != mul and not i.is_linked and abs(i.default_value - 0.55) < 1e-6]
assert len(op) == 1, op
op[0].default_value = 0.35                                       # (ג)
m['v157'] = 'ממצא 38: גוף האש אדום עמוק, פליטה עד 0.67 (היה 1.9), אטימות 0.35 (היה 0.55)'
bo.data.materials[0] = m
bo['v157'] = 'חומר moked_bsis_esh_v157 (מראה בלבד)'
print(bo.name, '->', bo.data.materials[0].name)

# (ד) הגחלים: פליטה 4.0 -> 2.5 (A/B מקומי: בעוצמה 4.0 הכתום נשרף ב-AgX לסלמון-ורוד)
gc = D.objects['fire__moked_medura_gechalim_v154']
g = D.materials['moked_gechalim_v156'].copy(); g.name = 'moked_gechalim_v157'
gb = [n for n in g.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'][0]
assert abs(gb.inputs['Emission Strength'].default_value - 4.0) < 1e-6
gb.inputs['Emission Strength'].default_value = 2.5
g['v157'] = 'ממצא 38: פליטת הגחלים 4.0 -> 2.5'
gc.data.materials[0] = g
gc['v157'] = 'חומר moked_gechalim_v157 (מראה בלבד)'
print(gc.name, '->', gc.data.materials[0].name)
if not test:
    sc['model_version'] = 'v157'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v157 ok', outp)
