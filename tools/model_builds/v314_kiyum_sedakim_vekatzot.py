# v314 – סבב הענן 29.12.2026 22:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v314_kiyum_sedakim_vekatzot.py work/model.blend [--test] [--out X.blend]
#        [--warp 0.012] [--brk 0.42] [--chk 0.06] [--ash 0.11] [--ringk 0.3]
#
# ממצא 138 (השאר), בחומר עצי הקיום בלבד (maarachah_wood_embers_v301_kiyum), לפי V310ka (ריצה 52502802916):
#   1. רשת הסדקים נראית מצוירת: מצולעי Voronoi סגורים וישרים, קו אחיד על כל העץ. התיקון:
#      (א) עיוות הקואורדינטות לפני ה-Voronoi ברעש (--warp, ביחידות האובייקט אחרי המתיחה של v307) – שפות מתפתלות;
#      (ב) מסכת רעש שקוטעת חלק מן הסדקים (--brk; v314_brk) – הרשת אינה סגורה; חלה על הצבע, העומק והלהט.
#   2. פני הקצוות הם 'חתך טרי': דיסקה שחורה חלקה. בעץ שרוף הקצה נסדק סדקים רדיאליים (checking) ויש בו טבעות אפר.
#      התיקון (על מסכת הקצה log_cap בלבד): Voronoi על (זווית, רדיוס) – סדקים ארוכים מן ההיקף פנימה (--chk, כהים),
#      וטבעות אפר אפורות-בהירות נקטעות לפי הרדיוס (--ash אלבדו, --ringk עוצמה). שני אלה גם בבליטה.
#   A/B מקומי על V310ka: (1) 960 טבעות 7, ash 0.16 ×0.45, chk 0.035, זווית ×2.2 – "מטרה" סדירה ובהירה; (2) טבעות 4 נקטעות, ash 0.11 ×0.3, chk 0.06 – טוב, אבל חישורי גלגל;
#   (3) זווית ×1.0 (כ-8 סדקים בהיקף) – נבחר.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד ("לקים מצות האש"); ב,ה; ב,ט; יומא ד,ו; מה,א (הרמב"ם פוסק שלוש מערכות).
#   עצי המערכה – תמיד ב,ג–ה; רמב"ם ב,ז–ח. דגם הסדקים והאפר – הנחת מודל חזותית (עץ על אש דולקת).
import bpy, sys, math
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
WARP = arg('--warp', 0.012); BRK = arg('--brk', 0.42); CHK = arg('--chk', 0.06); ASH = arg('--ash', 0.11); RK = arg('--ringk', 0.3)
assert 0.0 <= WARP <= 0.04 and 0.3 <= BRK <= 0.6 and 0.0 <= CHK <= 0.08 and 0.05 <= ASH <= 0.3 and 0.0 <= RK <= 0.8
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v314' and not test: print('already v314'); sys.exit(0)
assert sc.get('model_version') == 'v313', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v301_kiyum']
assert m.users == 1, m.users
T = m.node_tree; N = T.nodes; L = T.links
assert 'v314_brk' not in N
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
P = N['Principled BSDF']; vo = N['v306_voronoi']; sm = N['v307_stretch_mix']; tc = N['v306_tc']; sd = N['v306_sedek']
cm = N['v306_char_mix']; hgt = N['v306_height']; cap = N['v299_cap']
gs = N['v306_gush_sedek']; om = N['v306_sedek_omek']; ga = N['v308_glow_a']
assert vo.inputs['Vector'].links[0].from_node == sm and P.inputs['Base Color'].links[0].from_node == cm
assert gs.inputs['Factor'].links[0].from_node == sd and om.inputs[0].links[0].from_node == sd and ga.inputs[0].links[0].from_node == sd
bump = N['Bump']; assert bump.inputs['Height'].links[0].from_node == hgt
x0, y0 = vo.location.x, vo.location.y - 1600
def nn(t, name, dx, dy):
    n = N.new(t); n.name = name; n.location = (x0 + dx, y0 + dy); return n
def math_(name, op, dx, dy, a=None, b=None):
    n = nn('ShaderNodeMath', name, dx, dy); n.operation = op
    for i, v in ((0, a), (1, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n
def mr(name, src, a, b, c, d, dx, dy):
    n = nn('ShaderNodeMapRange', name, dx, dy)
    n.inputs['From Min'].default_value = a; n.inputs['From Max'].default_value = b
    n.inputs['To Min'].default_value = c; n.inputs['To Max'].default_value = d
    L.new(src, n.inputs['Value']); return n
# 1א – עיוות
wn = nn('ShaderNodeTexNoise', 'v314_warp_noise', 0, 0); wn.inputs['Scale'].default_value = 22.0; wn.inputs['Detail'].default_value = 2.0
L.new(tc.outputs['Object'], wn.inputs['Vector'])
ws = nn('ShaderNodeVectorMath', 'v314_warp_sub', 200, 0); ws.operation = 'SUBTRACT'; ws.inputs[1].default_value = (0.5, 0.5, 0.5)
L.new(wn.outputs['Color'], ws.inputs[0])
wk = nn('ShaderNodeVectorMath', 'v314_warp_k', 400, 0); wk.operation = 'SCALE'; wk.inputs['Scale'].default_value = WARP * 2
L.new(ws.outputs['Vector'], wk.inputs[0])
wa = nn('ShaderNodeVectorMath', 'v314_warp_add', 600, 0); wa.operation = 'ADD'
L.new(sm.outputs['Result'], wa.inputs[0]); L.new(wk.outputs['Vector'], wa.inputs[1]); L.new(wa.outputs['Vector'], vo.inputs['Vector'])
# 1ב – קטיעת הסדקים
bn = nn('ShaderNodeTexNoise', 'v314_brk_noise', 0, -250); bn.inputs['Scale'].default_value = 9.0; bn.inputs['Detail'].default_value = 3.0
L.new(tc.outputs['Object'], bn.inputs['Vector'])
br = mr('v314_brk_mr', bn.outputs['Fac'], BRK, BRK + 0.12, 0.1, 1.0, 200, -250)
bm = math_('v314_brk', 'MULTIPLY', 400, -250, sd.outputs['Result'], br.outputs['Result'])
for s in (gs.inputs['Factor'], om.inputs[0], ga.inputs[0]):
    L.remove(s.links[0]); L.new(bm.outputs[0], s)
# 2 – קצה העץ: זווית ורדיוס מן הקואורדינטות של העץ (log_u, log_w, log_r – כמו בחומר הבסיס)
u = N['Vector Math.004'].outputs['Value']; w = N['Vector Math.005'].outputs['Value']; r = N['Math.007'].outputs[0]
var = N['Attribute'].outputs['Fac']
an = math_('v314_ang', 'ARCTAN2', 0, -600, w, u)
ax = math_('v314_ang_k', 'MULTIPLY', 200, -600, an.outputs[0], 1.0)
ry = math_('v314_r_k', 'MULTIPLY', 200, -750, r, 0.6)
vz = math_('v314_var_k', 'MULTIPLY', 200, -900, var, 10.0)
cx = nn('ShaderNodeCombineXYZ', 'v314_cap_xyz', 400, -700)
L.new(ax.outputs[0], cx.inputs['X']); L.new(ry.outputs[0], cx.inputs['Y']); L.new(vz.outputs[0], cx.inputs['Z'])
cv = nn('ShaderNodeTexVoronoi', 'v314_chk_vor', 600, -700); cv.feature = 'DISTANCE_TO_EDGE'; cv.inputs['Scale'].default_value = 1.3
cv.inputs['Randomness'].default_value = 1.0
L.new(cx.outputs['Vector'], cv.inputs['Vector'])
ck = mr('v314_chk_line', cv.outputs['Distance'], 0.0, max(CHK, 1e-4), 1.0, 0.0, 800, -700)
cr = mr('v314_chk_r', r, 0.2, 0.55, 0.0, 1.0, 800, -900)            # הסדק מתחיל מן ההיקף, לא במרכז
c1 = math_('v314_chk_m1', 'MULTIPLY', 1000, -750, ck.outputs['Result'], cr.outputs['Result'])
cc = math_('v314_chk', 'MULTIPLY', 1200, -750, c1.outputs[0], cap.outputs['Fac'])
# טבעות אפר
rn = nn('ShaderNodeTexNoise', 'v314_ring_noise', 0, -1100); rn.inputs['Scale'].default_value = 6.0; rn.inputs['Detail'].default_value = 2.0
L.new(tc.outputs['Object'], rn.inputs['Vector'])
rs1 = math_('v314_ring_f', 'MULTIPLY', 200, -1100, r, 2 * math.pi * 4.0)
rs2 = math_('v314_ring_n', 'MULTIPLY', 200, -1250, rn.outputs['Fac'], 9.0)
rs3 = math_('v314_ring_add', 'ADD', 400, -1150, rs1.outputs[0], rs2.outputs[0])
rs4 = math_('v314_ring_sin', 'SINE', 600, -1150, rs3.outputs[0])
rg = mr('v314_ring_mr', rs4.outputs[0], 0.55, 0.95, 0.0, 1.0, 800, -1150)
rbn = nn('ShaderNodeTexNoise', 'v314_ring_brk', 600, -1350); rbn.inputs['Scale'].default_value = 14.0
L.new(tc.outputs['Object'], rbn.inputs['Vector'])
rb = mr('v314_ring_brk_mr', rbn.outputs['Fac'], 0.5, 0.62, 0.0, 1.0, 800, -1350)
r1 = math_('v314_ring_m1', 'MULTIPLY', 1000, -1200, rg.outputs['Result'], rb.outputs['Result'])
r2 = math_('v314_ring_m2', 'MULTIPLY', 1200, -1200, r1.outputs[0], cap.outputs['Fac'])
r3 = math_('v314_ring', 'MULTIPLY', 1400, -1200, r2.outputs[0], RK)
rmx = nn('ShaderNodeMix', 'v314_ring_mix', 1600, -1000); rmx.data_type = 'RGBA'
L.new(r3.outputs[0], rmx.inputs['Factor']); L.new(cm.outputs['Result'], rmx.inputs[6])
rmx.inputs[7].default_value = (ASH, ASH * 0.97, ASH * 0.93, 1.0)
cmx = nn('ShaderNodeMix', 'v314_chk_mix', 1800, -900); cmx.data_type = 'RGBA'
L.new(cc.outputs[0], cmx.inputs['Factor']); L.new(rmx.outputs['Result'], cmx.inputs[6])
cmx.inputs[7].default_value = (0.006, 0.005, 0.004, 1.0)
L.new(cmx.outputs['Result'], P.inputs['Base Color'])
# בליטה: הסדק שקוע
hk = math_('v314_chk_h', 'MULTIPLY', 1400, -800, cc.outputs[0], 0.6)
hs = math_('v314_height', 'SUBTRACT', 1600, -800, hgt.outputs[0], hk.outputs[0])
L.remove(bump.inputs['Height'].links[0]); L.new(hs.outputs[0], bump.inputs['Height'])
assert P.inputs['Base Color'].links[0].from_node == cmx and bump.inputs['Height'].links[0].from_node == hs
assert vo.inputs['Vector'].links[0].from_node == wa and gs.inputs['Factor'].links[0].from_node == bm
v299 = D.materials['maarachah_wood_embers_v299'].node_tree.nodes
assert 'v314_brk' not in v299
assert [s.material.name for s in D.objects['fire__logs_T084'].material_slots] == ['maarachah_wood_embers_v299']
m['v314'] = f'עצי הקיום: סדקים מעוותים ({WARP}) ונקטעים ({BRK}); בקצה – סדקים רדיאליים ({CHK}) וטבעות אפר ({ASH}, {RK}) – ממצא 138; מראה בלבד'
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v314'] = 'עצי הקיום: רשת סדקים נקטעת, קצה סדוק עם אפר; מראה בלבד'
if not test:
    sc['model_version'] = 'v314'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v314 OK')
