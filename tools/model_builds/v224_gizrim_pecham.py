# v224 – סבב הענן 24.12.2026 15:35. מראה בלבד בגזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (ממצא 65, בעין ב-V223a, ריצה 51596883684): הטבעות בקצוות הגזרים סדירות מדי, כמו מטרה – עיגולים שווים ברוחב שווה.
#   והעץ כולו בגוון עץ טרי אחיד, גם בצד התחתון ובקצוות, שפונים אל האש.
# הסיבה: הטבעות הן סינוס נקי של המרחק מן הציר, עם עיוות רעש קטן (x2.5, קנה 6); הכהיית הגוון ב-v223 היא רק בסדקים.
# התיקון (בחומר בלבד; עותק maarachah_wood_embers_v224):
#   1. טבעות: עיוות רעש גדול ורך יותר (x5.5, קנה 2.2), והטבעת נעשית קו כהה דק (חזקה 4) במקום גל שווה.
#   2. חריכה: הגוון כהה בהדרגה בחצי התחתון של הגזר (עד x0.45) ובשולי הקצה (עד x0.5) – העץ נחרך במקום שהאש נוגעת בו.
# מקור: צורת המערכה הגדולה (תמיד ב,ד) ומקום מערכת קיום האש (רמב"ם תמידין ומוספין ב,ד–ה) לא משתנים.
#   מראה הטבעות והחריכה – החלטת עיצוב, מראה בלבד (אין מקור למראה העצים).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v224_gizrim_pecham.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v224' and not test: print('already v224'); sys.exit(0)
assert sc.get('model_version') == 'v223', sc.get('model_version')
OLD = bpy.data.materials['maarachah_wood_embers_v223']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v224'
nt = NEW.node_tree; N = nt.nodes; L = nt.links

def one(lst, what):
    assert len(lst) == 1, (what, len(lst)); return lst[0]
# רעש הטבעות (קנה 6) ומקדם העיוות שלו (x2.5)
rn = one([n for n in N if n.bl_idname == 'ShaderNodeTexNoise' and abs(n.inputs['Scale'].default_value - 6.0) < 1e-4], 'ring noise')
rn.inputs['Scale'].default_value = 2.2; rn.inputs['Detail'].default_value = 4.0
rmul = one([l.to_node for l in rn.outputs['Fac'].links if l.to_node.bl_idname == 'ShaderNodeMath' and l.to_node.operation == 'MULTIPLY'], 'ring mult')
rmul.inputs[1].default_value = 5.5
# הטבעת: (sin+1)*0.5 -> חזקה 4 (קו דק)
sine = one([n for n in N if n.bl_idname == 'ShaderNodeMath' and n.operation == 'SINE'], 'sine')
add1 = one([l.to_node for l in sine.outputs[0].links], 'sine+1')
half = one([l.to_node for l in add1.outputs[0].links], 'x0.5')
outs = [(l.to_node, l.to_socket) for l in half.outputs[0].links]
assert len(outs) >= 2, outs
pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 4.0
L.new(half.outputs[0], pw.inputs[0])
for nd, so in outs: L.new(pw.outputs[0], so)
# חריכה: מקדם הצבע (Combine Color) מוכפל בחריכה לפי התחתון ולפי שולי הקצה
cc = one([n for n in N if n.bl_idname == 'ShaderNodeCombineColor'], 'combine color')
src = cc.inputs['Red'].links[0].from_socket
bottom = one([n for n in N if n.bl_idname == 'ShaderNodeMapRange' and abs(n.inputs['From Min'].default_value - 0.15) < 1e-4
              and abs(n.inputs['From Max'].default_value + 0.75) < 1e-4], 'bottom')
rim = one([n for n in N if n.bl_idname == 'ShaderNodeMapRange' and abs(n.inputs['From Min'].default_value - 0.72) < 1e-4], 'rim')
capa = one([n for n in N if n.bl_idname == 'ShaderNodeAttribute' and n.attribute_name == 'log_cap'], 'cap')
def m(op, a, b):
    n = N.new('ShaderNodeMath'); n.operation = op
    for i, x in enumerate((a, b)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]
chb = m('SUBTRACT', 1.0, m('MULTIPLY', bottom.outputs['Result'], 0.55))           # 1 .. 0.45
chr_ = m('SUBTRACT', 1.0, m('MULTIPLY', m('MULTIPLY', rim.outputs['Result'], capa.outputs['Fac']), 0.5))  # 1 .. 0.5
tot = m('MULTIPLY', m('MULTIPLY', src, chb), chr_)
for k in ('Red', 'Green', 'Blue'): L.new(tot, cc.inputs[k])

n_obj = 0
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; me = o.data
    pos0 = [tuple(v.co) for v in me.vertices]
    assert [mm.name for mm in me.materials] == ['maarachah_wood_embers_v223'], [mm.name for mm in me.materials]
    me.materials[0] = NEW
    assert [tuple(v.co) for v in me.vertices] == pos0
    o['v224'] = 'טבעות לא סדירות וחריכה בתחתית ובשולי הקצוות (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה)'
    n_obj += 1
assert n_obj == 2
if not test:
    sc['model_version'] = 'v224'
    sc['v224_note'] = 'maarachah logs: irregular end-grain rings (noise x5.5 scale 2.2, thin lines pow 4), charring on the lower half (x0.45) and cap rims (x0.5) (material copy maarachah_wood_embers_v224). Geometry untouched. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v224', outp)
