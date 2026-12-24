# v227 – סבב הענן 24.12.2026 17:35. מראה בלבד בגזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (ממצא 68, בעין ב-V226a, ריצה 51616627382): הקצה כהה יותר (טוב), אבל סדקי ההתייבשות דקים וחלשים מכדי להיראות,
#   והטבעות עדיין נראות כמטרה – קווים בהירים דקים, ברווחים שווים ובניגוד חזק.
# הסיבה: הסדק ברוחב 0.006+0.03rn ביחידות Voronoi ובגוון x0.3; הטבעות – מקדם בהירות 0.3 ו-bump 0.35, ותדירות קבועה (56.5*rn).
# התיקון (בחומר בלבד; עותק maarachah_wood_embers_v227):
#   1. סדקים: רוחב x2.5 (0.015+0.075rn), גוון בסדק x0.15 (במקום x0.3), ושקע bump 0.9 (במקום 0.5).
#   2. טבעות: ניגוד הבהירות 0.3 -> 0.12, ו-bump 0.35 -> 0.15; והתדירות לפי rn^0.7. (תיקון אחרי הבודק: rn^0.7 עושה את הטבעות צפופות ליד הלב, לא ליד הקליפה; לתקן ב-v228 למעריך 1.4.)
# מקור: צורת המערכה הגדולה (תמיד ב,ד) ומקום מערכת קיום האש (רמב"ם תמידין ומוספין ב,ד–ה) לא משתנים.
#   מראה הטבעות והסדקים – החלטת עיצוב, מראה בלבד (אין מקור למראה העצים).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v227_gizrim_tabaot.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v227' and not test: print('already v227'); sys.exit(0)
assert sc.get('model_version') == 'v226', sc.get('model_version')
OLD = bpy.data.materials['maarachah_wood_embers_v226']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v227'
nt = NEW.node_tree; N = nt.nodes; L = nt.links

def one(lst, what):
    assert len(lst) == 1, (what, len(lst)); return lst[0]
def maths(op, idx, val, tol=1e-6):
    return [n for n in N if n.bl_idname == 'ShaderNodeMath' and n.operation == op and not n.inputs[idx].links
            and abs(n.inputs[idx].default_value - val) < tol]
# 1. סדקים (צמתים של v226)
one(maths('ADD', 0, 0.006), 'crack width base').inputs[0].default_value = 0.015
one(maths('MULTIPLY', 1, 0.03), 'crack width rn').inputs[1].default_value = 0.075
one(maths('MULTIPLY', 1, 0.7), 'crack colour').inputs[1].default_value = 0.85
def feeds_bump(n):
    ls = n.outputs[0].links
    if len(ls) != 1 or ls[0].to_socket.identifier != 'Value_001': return False
    sub = ls[0].to_node
    return sub.bl_idname == 'ShaderNodeMath' and sub.operation == 'SUBTRACT' and any(l.to_node.bl_idname == 'ShaderNodeBump' for l in sub.outputs[0].links)
one([n for n in maths('MULTIPLY', 1, 0.5) if feeds_bump(n)], 'crack bump').inputs[1].default_value = 0.9
# 2. טבעות
one(maths('MULTIPLY', 1, 0.3), 'ring colour').inputs[1].default_value = 0.12
one(maths('MULTIPLY', 1, 0.35), 'ring bump').inputs[1].default_value = 0.15
freq = one([n for n in maths('MULTIPLY', 1, 56.549, 1e-2)], 'ring freq')
src = freq.inputs[0].links[0].from_socket
pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.use_clamp = False
L.new(src, pw.inputs[0]); pw.inputs[1].default_value = 0.7
L.new(pw.outputs[0], freq.inputs[0])

n_obj = 0
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; me = o.data
    pos0 = [tuple(v.co) for v in me.vertices]
    assert [mm.name for mm in me.materials] == ['maarachah_wood_embers_v226'], [mm.name for mm in me.materials]
    me.materials[0] = NEW
    assert [tuple(v.co) for v in me.vertices] == pos0
    o['v227'] = 'סדקי הקצה רחבים וכהים יותר, והטבעות רכות ולא סדירות (צפופות כלפי הקליפה) (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה)'
    n_obj += 1
assert n_obj == 2
if not test:
    sc['model_version'] = 'v227'
    sc['v227_note'] = 'maarachah logs: end-face checks wider (0.015+0.075rn) and darker (x0.15, bump 0.9); rings softer (colour 0.3->0.12, bump 0.35->0.15) and denser towards the bark (rn^0.7) (material copy maarachah_wood_embers_v227). Geometry untouched. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v227', outp)
