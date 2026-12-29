# v307 – סבב הענן 29.12.2026 09:35 (המשך). מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v307_kiyum_tanin_sivim.py work/model.blend [--test] [--out X.blend]
#        [--pc 0.04] [--k 0.85] [--stretch 0.4] [--e0 0.025] [--e1 0.06]
#
# הערות בודק v306 (data/checker_2026-12-29_v306.md), בחומר עצי הקיום בלבד (maarachah_wood_embers_v301_kiyum):
#   1. הסדקים נראו כרשת מצולעים אחידה בלי כיוון (קליפת צב), לא כעור תנין שהולך עם הסיבים. התיקון: מאפיין נקודה חדש
#      v307_ציר ברשת (0 – עץ לאורך X, 1 – לאורך Y; לפי תיבת כל אי ברשת; הקודקודים לא זזים), וה-Voronoi מקבל קואורדינטות
#      שנמתחו לאורך ציר העץ (הציר מוכפל ב---stretch, כלומר תאים ארוכים פי ~2.5 לאורך הסיבים). רוחב הסדק משתנה ברעש
#      בין --e0 ל---e1, כדי שלא יהיה קו אחיד.
#   2. הצד המוצל בצהריים (V306k) נעשה שחור מדי (ממצא 136 חוזר בחלקו). התיקון: גוש הפחם --pc (היה 0.022) ועוצמת המסכה
#      --k (הייתה 0.95). הסדקים נשארים 0.008.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד ("לקיים מצות האש"); ב,ה; ב,ט ("ומצית בה את האש"); יומא ד,ו (מחלוקת:
#   ר"מ ארבע, ר' יוסי שלוש, ר' יהודה שתיים; יומא מה,א); הרמב"ם פוסק שלוש – כמו measures.json.
#   עצי המערכה – תמיד ב,ג–ה; רמב"ם ב,ז–ח. דגם החריכה – הנחת מודל חזותית (עץ על אש דולקת).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
PC = arg('--pc', 0.04); K = arg('--k', 0.85); ST = arg('--stretch', 0.4); E0 = arg('--e0', 0.025); E1 = arg('--e1', 0.06)
assert 0.015 <= PC <= 0.07 and 0.3 <= K <= 1.0 and 0.15 <= ST <= 1.0 and 0.01 <= E0 < E1 <= 0.15
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v307' and not test: print('already v307'); sys.exit(0)
assert sc.get('model_version') == 'v306', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v301_kiyum']
assert m.users == 1, m.users
T = m.node_tree; N = T.nodes; L = T.links
assert 'v307_axis_attr' not in N and 'v306_voronoi' in N
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
# --- ציר כל עץ: איים ברשת לפי קשתות ---
adj = [[] for _ in me.vertices]
for e in me.edges:
    a, b = e.vertices; adj[a].append(b); adj[b].append(a)
axis = [0.0] * len(me.vertices); seen = [False] * len(me.vertices); nisl = 0
for s in range(len(me.vertices)):
    if seen[s]: continue
    st = [s]; comp = []
    while st:
        x = st.pop()
        if seen[x]: continue
        seen[x] = True; comp.append(x); st += adj[x]
    xs = [me.vertices[i].co.x for i in comp]; ys = [me.vertices[i].co.y for i in comp]
    dx, dy = max(xs) - min(xs), max(ys) - min(ys)
    assert max(dx, dy) > 2.5 * min(dx, dy), (dx, dy)       # עץ ארוך – הציר ברור
    for i in comp: axis[i] = 0.0 if dx > dy else 1.0
    nisl += 1
assert nisl == 6, nisl
assert 'v307_ציר' not in me.attributes
at = me.attributes.new('v307_ציר', 'FLOAT', 'POINT')
at.data.foreach_set('value', axis)
# --- קואורדינטות נמתחות לאורך הציר ---
vo = N['v306_voronoi']; tc = N['v306_tc']; ce = N['v306_sedek']; cc = N['v306_gush_sedek']; mk = N['v306_mask']
assert vo.inputs['Vector'].links[0].from_node == tc
x0, y0 = vo.location.x - 200, vo.location.y - 300
def nn(t, name, dx, dy):
    n = N.new(t); n.name = name; n.location = (x0 + dx, y0 + dy); return n
ax = nn('ShaderNodeAttribute', 'v307_axis_attr', -600, 0); ax.attribute_name = 'v307_ציר'
sx = nn('ShaderNodeVectorMath', 'v307_stretch_x', -400, 100); sx.operation = 'MULTIPLY'; sx.inputs[1].default_value = (ST, 1.0, 1.0)
sy = nn('ShaderNodeVectorMath', 'v307_stretch_y', -400, -100); sy.operation = 'MULTIPLY'; sy.inputs[1].default_value = (1.0, ST, 1.0)
mv = nn('ShaderNodeMix', 'v307_stretch_mix', -200, 0); mv.data_type = 'VECTOR'
L.new(tc.outputs['Object'], sx.inputs[0]); L.new(tc.outputs['Object'], sy.inputs[0])
L.new(ax.outputs['Fac'], mv.inputs[0]); L.new(sx.outputs[0], mv.inputs[4]); L.new(sy.outputs[0], mv.inputs[5])
L.new(mv.outputs[1], vo.inputs['Vector'])
# --- רוחב סדק משתנה ---
nz = nn('ShaderNodeTexNoise', 'v307_edge_noise', -400, -350); nz.inputs['Scale'].default_value = 3.0
L.new(tc.outputs['Object'], nz.inputs['Vector'])
er = nn('ShaderNodeMapRange', 'v307_edge_w', -200, -350)
er.inputs['From Min'].default_value = 0.35; er.inputs['From Max'].default_value = 0.65
er.inputs['To Min'].default_value = E0; er.inputs['To Max'].default_value = E1
L.new(nz.outputs['Fac'], er.inputs['Value']); L.new(er.outputs['Result'], ce.inputs['From Max'])
# --- גוש ועוצמה ---
cc.inputs[6].default_value = (PC, PC * 0.92, PC * 0.85, 1.0)
mk.inputs[1].default_value = K
assert vo.inputs['Vector'].links[0].from_node == mv and ce.inputs['From Max'].links[0].from_node == er
assert all(s.is_linked for s in (sx.inputs[0], sy.inputs[0], mv.inputs[0], mv.inputs[4], mv.inputs[5], nz.inputs['Vector'], er.inputs['Value']))
v299 = D.materials['maarachah_wood_embers_v299'].node_tree.nodes
assert 'v307_axis_attr' not in v299
assert [s.material.name for s in D.objects['fire__logs_T084'].material_slots] == ['maarachah_wood_embers_v299']
m['v307'] = f'עצי הקיום: תאי עור התנין נמתחים לאורך הסיבים (×{ST}), רוחב סדק {E0}–{E1} ברעש, גוש פחם {PC} (היה 0.022), עוצמה {K} (הייתה 0.95) – הערות בודק v306; מראה בלבד'
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v307'] = 'עצי הקיום: חריכה לאורך הסיבים, צד מוצל פחות שחור; מראה בלבד'
if not test:
    sc['model_version'] = 'v307'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v307 ok', outp, PC, K, ST, E0, E1)
