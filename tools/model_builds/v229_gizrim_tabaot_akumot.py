# v229 – סבב הענן 24.12.2026 19:35. מראה בלבד בגזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (ממצא 70, בעין ב-V228a, ריצה 51626846158): הטבעות בקצוות הגזרים עגולות וסדירות, כמו מטרה.
# הסיבה: מופע הטבעות הוא rn^1.4*56.5 + רעש בקנה 2.2 בלבד (רעש גס, כמעט קבוע על פני הקצה), וניגוד הצבע 0.12.
# התיקון (בחומר בלבד; עותק maarachah_wood_embers_v229):
#   1. עיוות רעש נוסף למופע הטבעות: Noise בקנה 6.5 (פרטים 3) על אותו וקטור, (fac-0.5)*3.2 – הטבעות מתפתלות ונעשות לא שוות ברוחבן.
#   2. ניגוד הצבע של הטבעות 0.12 -> 0.08.
#   3. עומק הבליטה של הטבעות 0.15 -> 0.09 (ב-A/B מקומי 960x540/24 הבליטה, לא הצבע, היא שעושה את המטרה).
# מתאר הקצה המתומן (חלק ב של ממצא 69 / ממצא 70) לא טופל: זה עניין גאומטריה, ובסבב הזה הקודקודים לא זזים.
# מקור: צורת המערכה הגדולה (תמיד ב,ד) ומקום מערכת קיום האש (רמב"ם תמידין ומוספין ב,ד–ה) לא משתנים.
#   מראה הטבעות – החלטת עיצוב, מראה בלבד (אין מקור למראה העצים).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v229_gizrim_tabaot_akumot.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v229' and not test: print('already v229'); sys.exit(0)
assert sc.get('model_version') == 'v228', sc.get('model_version')
OLD = bpy.data.materials['maarachah_wood_embers_v228']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v229'
nt = NEW.node_tree; N = nt.nodes; L = nt.links

def one(lst, what):
    assert len(lst) == 1, (what, len(lst)); return lst[0]
def maths(op, idx, val, tol=1e-6):
    return [n for n in N if n.bl_idname == 'ShaderNodeMath' and n.operation == op and not n.inputs[idx].links
            and abs(n.inputs[idx].default_value - val) < tol]
def m(op, a, b):
    n = N.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
# 1. עיוות: מופע = rn^1.4*56.5 + n2*5.5 + (n_fine-0.5)*3.2
warp = one(maths('MULTIPLY', 1, 5.5), 'ring warp 5.5')
n2 = warp.inputs[0].links[0].from_node
assert n2.bl_idname == 'ShaderNodeTexNoise' and abs(n2.inputs['Scale'].default_value - 2.2) < 1e-6
vec = n2.inputs['Vector'].links[0].from_socket
phase = one([l.to_node for l in warp.outputs[0].links], 'phase add')
assert phase.operation == 'ADD'
nf = N.new('ShaderNodeTexNoise'); nf.inputs['Scale'].default_value = 6.5; nf.inputs['Detail'].default_value = 3.0
nf.inputs['Roughness'].default_value = 0.55
L.new(vec, nf.inputs['Vector'])
fine = m('MULTIPLY', m('SUBTRACT', nf.outputs['Fac'], 0.5), 3.2)
L.new(m('ADD', warp.outputs[0], fine), phase.inputs[[i for i, s in enumerate(phase.inputs) if s.links and s.links[0].from_node == warp][0]])
# 2. ניגוד הצבע
c = one(maths('MULTIPLY', 1, 0.12), 'ring colour contrast')
assert c.inputs[0].links and c.inputs[0].links[0].from_node.operation == 'ADD'
c.inputs[1].default_value = 0.08
# 3. עומק הבליטה
b = one([n for n in maths('MULTIPLY', 1, 0.15) if n.inputs[0].links and n.inputs[0].links[0].from_node.operation == 'POWER'], 'ring bump')
b.inputs[1].default_value = 0.09

n_obj = 0
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; me = o.data
    pos0 = [tuple(v.co) for v in me.vertices]
    assert [mm.name for mm in me.materials] == ['maarachah_wood_embers_v228'], [mm.name for mm in me.materials]
    me.materials[0] = NEW
    assert [tuple(v.co) for v in me.vertices] == pos0
    o['v229'] = 'הטבעות בקצה מתפתלות ולא שוות, בניגוד ובליטה רכים יותר (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה)'
    n_obj += 1
assert n_obj == 2
if not test:
    sc['model_version'] = 'v229'
    sc['v229_note'] = 'maarachah logs: ring phase warped by a finer noise (scale 6.5, x3.2) so rings wander and vary in width; ring colour contrast 0.12->0.08, ring bump 0.15->0.09 (material copy maarachah_wood_embers_v229). Geometry untouched. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v229', outp)
