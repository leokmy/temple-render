# v183 – סבב הענן 21.12.2026 05:35. מראה בלבד: שום מידה ושום קודקוד לא השתנו – רק צמתים בחומר moked_medura_tongue_v153,
#   ובחירה: מכפיל האטימות של moked_bsis_esh_v157 (Math.005).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v183_libat_esh.py work/model.blend [--test] [--out X.blend]
#        [--core 1.5] [--yel 0.6] [--bsis 0.35] [--h1 0.4]
#   נבנה בפועל: --core 5 --yel 1 --h1 0.6 --bsis 0.15 (A/B מקומי 640x360/16 בשישה נוסחים, מצלמה צמודה ממזרח).
#
# ממצא בעין (TP23ze על v180): בסיס האש עמום-אפרסקי ורך – חפיפת השכבות השקופות (הלשונות וגוף הבסיס האדום) בשליש התחתון.
#   באש אמיתית הליבה התחתונה, מעל הגחלים, היא החלק הבהיר והצהוב ביותר.
# התיקון: ליבה = (1 - h מ-0.05 עד h1) × (1-Facing)^1.5 – במרכז הגוף ובחלקו התחתון בלבד.
#   עוצמת הפליטה ×(1 + core·ליבה), והצבע מתערבב אל צהוב-בהיר (1, 0.86, 0.42) במשקל yel·ליבה.
#   bsis: מכפיל האטימות של גוף הבסיס האדום (ברירת מחדל 0.35 – בלי שינוי).
# מקור למקום ולקיום המדורה כמו v153–v182: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); פירוש המשניות לרמב"ם, מידות א,ו.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(k, d): return float(args[args.index(k) + 1]) if k in args else d
CORE, YEL, BSIS, H1 = arg('--core', 1.5), arg('--yel', 0.6), arg('--bsis', 0.35), arg('--h1', 0.4)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v183' and not test: print('already v183'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v182', sc.get('model_version')

m = D.materials['moked_medura_tongue_v153']; T = m.node_tree; N = T.nodes; L = T.links
assert 'v183_core' not in N
users = [o.name for o in D.objects if any(s.material == m for s in o.material_slots)]
assert users == ['fire__moked_medura_lehavot_v153'], users
attr, lw, em, ramp, v176 = N['Attribute'], N['Layer Weight'], N['Emission'], N['Color Ramp'], N['v176_mul']
assert em.inputs['Strength'].links[0].from_node == v176 and em.inputs['Color'].links[0].from_node == ramp
def node(t, name, **kw):
    n = N.new(t); n.name = n.label = name
    for k, v in kw.items(): setattr(n, k, v)
    return n
hr = node('ShaderNodeMapRange', 'v183_h'); hr.inputs['From Min'].default_value = 0.05; hr.inputs['From Max'].default_value = H1
hr.inputs['To Min'].default_value = 1.0; hr.inputs['To Max'].default_value = 0.0; hr.interpolation_type = 'SMOOTHSTEP'
L.new(attr.outputs['Fac'], hr.inputs['Value'])
fc = node('ShaderNodeMath', 'v183_f', operation='SUBTRACT'); fc.inputs[0].default_value = 1.0; L.new(lw.outputs['Facing'], fc.inputs[1])
fp = node('ShaderNodeMath', 'v183_fp', operation='POWER'); L.new(fc.outputs[0], fp.inputs[0]); fp.inputs[1].default_value = 1.5
core = node('ShaderNodeMath', 'v183_core', operation='MULTIPLY'); L.new(hr.outputs['Result'], core.inputs[0]); L.new(fp.outputs[0], core.inputs[1])
k = node('ShaderNodeMath', 'v183_k', operation='MULTIPLY_ADD'); L.new(core.outputs[0], k.inputs[0])
k.inputs[1].default_value = CORE; k.inputs[2].default_value = 1.0
sm = node('ShaderNodeMath', 'v183_str', operation='MULTIPLY'); L.new(v176.outputs[0], sm.inputs[0]); L.new(k.outputs[0], sm.inputs[1])
L.new(sm.outputs[0], em.inputs['Strength'])
yw = node('ShaderNodeMath', 'v183_yw', operation='MULTIPLY'); L.new(core.outputs[0], yw.inputs[0]); yw.inputs[1].default_value = YEL
mx = node('ShaderNodeMix', 'v183_mix', data_type='RGBA'); mx.blend_type = 'MIX'
L.new(yw.outputs[0], mx.inputs[0]); L.new(ramp.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (1.0, 0.86, 0.42, 1.0)
L.new(mx.outputs[2], em.inputs['Color'])
mb = D.materials['moked_bsis_esh_v157'].node_tree.nodes['Math.005']
assert mb.operation == 'MULTIPLY' and abs(mb.inputs[1].default_value - 0.35) < 1e-4
mb.inputs[1].default_value = BSIS
m['v183'] = 'ליבה צהובה-בהירה בשליש התחתון: פליטה ×(1+%.2f·ליבה), צבע אל (1,0.86,0.42) ×%.2f, h עד %.2f; bsis אטימות %.2f; מראה בלבד' % (CORE, YEL, H1, BSIS)
if not test: sc['model_version'] = 'v183'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v183 ok', outp, CORE, YEL, BSIS, H1)
