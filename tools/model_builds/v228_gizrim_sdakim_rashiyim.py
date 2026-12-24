# v228 – סבב הענן 24.12.2026 18:35. מראה בלבד בגזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (ממצא 69, בעין ב-V227a, ריצה 51618236203): בכל קצה 7–9 סדקים בפיזור שווה, כמו חישורי גלגל.
#   וגם (הבודק של v227): rn^0.7 עושה את הטבעות צפופות ליד הלב, לא ליד הקליפה כמו בעץ אמיתי.
# הסיבה: קנה ה-Voronoi על הכיוון סביב הציר הוא 1.15 – הרבה תאים, ורוחב סדק אחיד לכולם.
# התיקון (בחומר בלבד; עותק maarachah_wood_embers_v228):
#   1. קנה הכיוון 1.15 -> 0.7: פחות סדקים (בערך 4–5 בקצה).
#   2. רוחב הסדק משתנה לפי רעש על הכיוון ועל הגזר (Noise 0.9): בגזרה אחת או שתיים ברוחב מלא, ובשאר דק (x0.3).
#   3. טבעות: המעריך 0.7 -> 1.4 (צפופות כלפי הקליפה).
#   4. ההערה של v227 בקובץ (scene['v227_note'], o['v227']) תוקנה: "צפופות ליד הלב".
# מתאר הקצה המתומן (חלק ב של ממצא 69) לא טופל: זה עניין גאומטריה, ובסבב הזה הקודקודים לא זזים.
# מקור: צורת המערכה הגדולה (תמיד ב,ד) ומקום מערכת קיום האש (רמב"ם תמידין ומוספין ב,ד–ה) לא משתנים.
#   מראה הסדקים והטבעות – החלטת עיצוב, מראה בלבד (אין מקור למראה העצים).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v228_gizrim_sdakim_rashiyim.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v228' and not test: print('already v228'); sys.exit(0)
assert sc.get('model_version') == 'v227', sc.get('model_version')
OLD = bpy.data.materials['maarachah_wood_embers_v227']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v228'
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
# 1. קנה הכיוון
dirs = maths('MULTIPLY', 1, 1.15, 1e-4)
assert len(dirs) == 2, len(dirs)
for n in dirs: n.inputs[1].default_value = 0.7
# 2. רוחב משתנה: wid = (0.015+0.075rn) * (0.3 + 0.7*mask)
add = one(maths('ADD', 0, 0.015), 'crack width base')
vo = one([n for n in N if n.bl_idname == 'ShaderNodeTexVoronoi'], 'voronoi')
vin = vo.inputs['Vector'].links[0].from_socket
mn = N.new('ShaderNodeTexNoise'); mn.inputs['Scale'].default_value = 0.9; mn.inputs['Detail'].default_value = 1.0
L.new(vin, mn.inputs['Vector'])
mr = N.new('ShaderNodeMapRange'); mr.clamp = True
mr.inputs['From Min'].default_value = 0.5; mr.inputs['From Max'].default_value = 0.62
mr.inputs['To Min'].default_value = 0.3; mr.inputs['To Max'].default_value = 1.0
L.new(mn.outputs['Fac'], mr.inputs['Value'])
outs = [l.to_socket for l in add.outputs[0].links]
assert len(outs) == 1, len(outs)
L.new(m('MULTIPLY', add.outputs[0], mr.outputs['Result']), outs[0])
# 3. טבעות
one([n for n in N if n.bl_idname == 'ShaderNodeMath' and n.operation == 'POWER' and abs(n.inputs[1].default_value - 0.7) < 1e-6], 'ring pow').inputs[1].default_value = 1.4

n_obj = 0
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; me = o.data
    pos0 = [tuple(v.co) for v in me.vertices]
    assert [mm.name for mm in me.materials] == ['maarachah_wood_embers_v227'], [mm.name for mm in me.materials]
    me.materials[0] = NEW
    assert [tuple(v.co) for v in me.vertices] == pos0
    o['v227'] = 'סדקי הקצה רחבים וכהים יותר, והטבעות רכות ולא סדירות (צפופות ליד הלב) (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה)'
    o['v228'] = 'פחות סדקים בקצה, ורק אחד או שניים רחבים; הטבעות צפופות כלפי הקליפה (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה)'
    n_obj += 1
assert n_obj == 2
if not test:
    sc['model_version'] = 'v228'
    sc['v227_note'] = 'maarachah logs: end-face checks wider (0.015+0.075rn) and darker (x0.15, bump 0.9); rings softer (colour 0.3->0.12, bump 0.35->0.15) and denser near the heart (rn^0.7) (material copy maarachah_wood_embers_v227). Geometry untouched. Look only.'
    sc['v228_note'] = 'maarachah logs: fewer end-face checks (direction scale 1.15->0.7), width varies by noise (x0.3..x1, one or two wide checks); rings denser towards the bark (rn^1.4) (material copy maarachah_wood_embers_v228). Geometry untouched. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v228', outp)
