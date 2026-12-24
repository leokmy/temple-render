# v226 – סבב הענן 24.12.2026 17:35. מראה בלבד בגזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (ממצא 67, בעין ב-V225a, ריצה 51606398084): הטבעות בקצוות הגזרים עדיין נראות כעיגולים קונצנטריים כמעט סדירים,
#   והקצה כולו בגוון עץ טרי בהיר.
# הסיבה: בקצה (log_cap) יש רק טבעות; אין שום שבירה של הדפוס, והגוון בקצה הוא גוון העץ המלא (ההכהיה רק בשוליים ובתחתית).
# התיקון (בחומר בלבד; עותק maarachah_wood_embers_v226):
#   1. פני הקצה כולו כהים יותר: גוון x0.8 (רק במקום ש-log_cap=1).
#   2. סדקי התייבשות רדיאליים בקצה: Voronoi (מרחק לשפה) על כיוון הנקודה סביב ציר הגזר (u/ρ, w/ρ), עם עיוות רעש קטן,
#      כך ששפות התאים הן קווים רדיאליים לא ישרים, שונים בכל גזר (log_var). הסדק מתחיל ליד הקליפה ונעלם לפני הלב,
#      ומתרחב כלפי חוץ. בסדק: גוון x0.3 ושקע ב-bump. אין להט בסדקי הקצה.
# מקור: צורת המערכה הגדולה (תמיד ב,ד) ומקום מערכת קיום האש (רמב"ם תמידין ומוספין ב,ד–ה) לא משתנים.
#   מראה הסדקים – החלטת עיצוב, מראה בלבד (אין מקור למראה העצים).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v226_gizrim_sdakim.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v226' and not test: print('already v226'); sys.exit(0)
assert sc.get('model_version') == 'v225', sc.get('model_version')
OLD = bpy.data.materials['maarachah_wood_embers_v225']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v226'
nt = NEW.node_tree; N = nt.nodes; L = nt.links

def one(lst, what):
    assert len(lst) == 1, (what, len(lst)); return lst[0]
def attr(name):
    return min([n for n in N if n.bl_idname == 'ShaderNodeAttribute' and n.attribute_name == name], key=lambda n: n.name)  # log_var מופיע פעמיים (שני צמתים זהים)
def m(op, a, b):
    n = N.new('ShaderNodeMath'); n.operation = op
    for i, x in enumerate((a, b)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]
capa, lvar, la_u, la_w = attr('log_cap'), attr('log_var'), attr('log_u'), attr('log_w')
dots = [n for n in N if n.bl_idname == 'ShaderNodeVectorMath' and n.operation == 'DOT_PRODUCT']
du = one([n for n in dots if n.inputs[1].links and n.inputs[1].links[0].from_node == la_u], 'dot u').outputs['Value']
dw = one([n for n in dots if n.inputs[1].links and n.inputs[1].links[0].from_node == la_w], 'dot w').outputs['Value']
rho = one([n for n in N if n.bl_idname == 'ShaderNodeMath' and n.operation == 'SQRT'], 'rho')
rn = one([l.to_node for l in rho.outputs[0].links if l.to_node.bl_idname == 'ShaderNodeMath' and l.to_node.operation == 'DIVIDE'], 'rn').outputs[0]
cc = one([n for n in N if n.bl_idname == 'ShaderNodeCombineColor'], 'combine color')
src = cc.inputs['Red'].links[0].from_socket
for k in ('Green', 'Blue'): assert cc.inputs[k].links[0].from_socket == src
bump = one([n for n in N if n.bl_idname == 'ShaderNodeBump'], 'bump')
hsrc = bump.inputs['Height'].links[0].from_socket

# כיוון הנקודה סביב הציר (בלי תפר ב-±π)
rs = m('ADD', rho.outputs[0], 1e-4)
cx = m('MULTIPLY', m('DIVIDE', du, rs), 1.15)
cy = m('MULTIPLY', m('DIVIDE', dw, rs), 1.15)
cz = m('MULTIPLY', lvar.outputs['Fac'], 13.0)
cv = N.new('ShaderNodeCombineXYZ')
L.new(cx, cv.inputs['X']); L.new(cy, cv.inputs['Y']); L.new(cz, cv.inputs['Z'])
# עיוות קטן כדי שהסדק לא יהיה ישר
wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 1.6; wn.inputs['Detail'].default_value = 3.0
wv = N.new('ShaderNodeCombineXYZ')
L.new(m('MULTIPLY', rn, 2.0), wv.inputs['X']); L.new(cz, wv.inputs['Y']); L.new(cx, wv.inputs['Z'])
L.new(wv.outputs[0], wn.inputs['Vector'])
wo = N.new('ShaderNodeVectorMath'); wo.operation = 'ADD'
L.new(cv.outputs[0], wo.inputs[0])
ws = N.new('ShaderNodeVectorMath'); ws.operation = 'SCALE'
L.new(wn.outputs['Color'], ws.inputs[0]); ws.inputs['Scale'].default_value = 0.22
L.new(ws.outputs[0], wo.inputs[1])
vo = N.new('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '3D'; vo.feature = 'DISTANCE_TO_EDGE'
vo.inputs['Scale'].default_value = 1.0; vo.inputs['Randomness'].default_value = 1.0
L.new(wo.outputs[0], vo.inputs['Vector'])
# רוחב הסדק גדל כלפי חוץ; הסדק רק מ-rn 0.3 (נעלם לפני הלב) עד הקליפה
wid = m('ADD', 0.006, m('MULTIPLY', rn, 0.03))
edge = m('SUBTRACT', 1.0, m('MINIMUM', m('DIVIDE', vo.outputs['Distance'], wid), 1.0))
radm = N.new('ShaderNodeMapRange'); radm.clamp = True
radm.inputs['From Min'].default_value = 0.3; radm.inputs['From Max'].default_value = 0.8
L.new(rn, radm.inputs['Value'])
crack = m('MULTIPLY', m('MULTIPLY', edge, radm.outputs['Result']), capa.outputs['Fac'])
# גוון: הקצה x0.8, הסדק x0.3
capd = m('SUBTRACT', 1.0, m('MULTIPLY', capa.outputs['Fac'], 0.2))
crd = m('SUBTRACT', 1.0, m('MULTIPLY', crack, 0.7))
tot = m('MULTIPLY', m('MULTIPLY', src, capd), crd)
for k in ('Red', 'Green', 'Blue'): L.new(tot, cc.inputs[k])
# שקע ב-bump
L.new(m('SUBTRACT', hsrc, m('MULTIPLY', crack, 0.5)), bump.inputs['Height'])

n_obj = 0
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; me = o.data
    pos0 = [tuple(v.co) for v in me.vertices]
    assert [mm.name for mm in me.materials] == ['maarachah_wood_embers_v225'], [mm.name for mm in me.materials]
    me.materials[0] = NEW
    assert [tuple(v.co) for v in me.vertices] == pos0
    o['v226'] = 'קצוות כהים יותר (x0.8) וסדקי התייבשות רדיאליים בקצה (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה)'
    n_obj += 1
assert n_obj == 2
if not test:
    sc['model_version'] = 'v226'
    sc['v226_note'] = 'maarachah logs: end faces darker (x0.8) and radial drying checks on the end faces (Voronoi distance-to-edge on the direction around the log axis, rn 0.3..0.8, x0.3 colour, bump dip) (material copy maarachah_wood_embers_v226). Geometry untouched. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v226', outp)
