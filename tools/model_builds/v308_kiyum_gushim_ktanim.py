# v308 – סבב הענן 29.12.2026 10:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v308_kiyum_gushim_ktanim.py work/model.blend [--test] [--out X.blend]
#        [--scale 18] [--pclit 0.018] [--pcsh 0.04] [--fib 0.85] [--glow 0.35] [--gz1 0.25] [--k 1.0]
#
# ממצא 138 והערות 1 ו-3 של בודק v307 (data/checker_2026-12-29_v307.md), בחומר עצי הקיום בלבד (maarachah_wood_embers_v301_kiyum):
#   1. בתוך כל תא נראו סיבי עץ חלקים, והגוש הבהיר (0.04) הבהיר גם את הצד המואר – "רשת ג'ירפה מצוירת על עץ". התיקון:
#      (א) גוש הפחם לפי הנורמל: בצד הפונה מעלה (אל השמש) --pclit, ובצדדים המוצלים --pcsh (0.04 של v307 נשאר שם – 136 לא חוזר);
#      (ב) מרקם הסיבים בבליטה נחלש בתוך אזור החריכה (גובה הבליטה המקורי × (1 − --fib·מסכה)) – משטח הגוש מט וחלק, והסדקים נשארים;
#      (ג) להט עמום בסדקים בצד התחתון של אזור החריכה (נורמל Z בין z0 של v306 ל---gz1), בעוצמת פליטה --glow, בצבע הפליטה הקיים של החומר.
#   (ד) עוצמת המסכה --k (הייתה 0.85 ב-v307; שם הורדה כדי להבהיר את הצד המוצל – עכשיו הגוש המוצל בהיר בעצמו, ופחות מצבע העץ הטרי מחלחל).
#   3. התאים גדולים כאבני ריצוף (6–7 לאורך העץ). התיקון: קנה ה-Voronoi --scale (היה 9) – תאים קטנים פי 2; המתיחה ×0.4 לאורך הסיבים נשארת.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד ("לקיים מצות האש"); ב,ה; ב,ט ("ומצית בה את האש"); יומא ד,ו (מחלוקת:
#   ר"מ ארבע, ר' יוסי שלוש, ר' יהודה שתיים; יומא מה,א); הרמב"ם פוסק שלוש – כמו measures.json.
#   עצי המערכה – תמיד ב,ג–ה; רמב"ם ב,ז–ח. דגם החריכה והלהט – הנחת מודל חזותית (עץ על אש דולקת).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
SCALE = arg('--scale', 18.0); PL = arg('--pclit', 0.018); PS = arg('--pcsh', 0.04); FIB = arg('--fib', 0.85)
GLOW = arg('--glow', 0.35); GZ1 = arg('--gz1', 0.25); K = arg('--k', 1.0)
assert 9 <= SCALE <= 40 and 0.01 <= PL <= 0.05 and 0.015 <= PS <= 0.07 and 0.0 <= FIB <= 1.0 and 0.0 <= GLOW <= 2.0 and 0.0 < GZ1 <= 0.6 and 0.3 <= K <= 1.0
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v308' and not test: print('already v308'); sys.exit(0)
assert sc.get('model_version') == 'v307', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v301_kiyum']
assert m.users == 1, m.users
T = m.node_tree; N = T.nodes; L = T.links
assert 'v308_pc_mix' not in N and 'v307_stretch_mix' in N
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
bs = N['Principled BSDF']
vo = N['v306_voronoi']; cc = N['v306_gush_sedek']; mk = N['v306_mask']; sep = N['v306_nz']; ce = N['v306_sedek']
hs = N['v306_height']; rz = N['v306_zmask']
Z0 = rz.inputs['From Min'].default_value
x0, y0 = vo.location.x, vo.location.y - 900
def nn(t, name, dx, dy):
    n = N.new(t); n.name = name; n.location = (x0 + dx, y0 + dy); return n
# 3 – תאים קטנים
vo.inputs['Scale'].default_value = SCALE
mk.inputs[1].default_value = K
# 1א – גוש לפי הנורמל
zr = nn('ShaderNodeMapRange', 'v308_pc_z', -400, 0)
zr.inputs['From Min'].default_value = 0.1; zr.inputs['From Max'].default_value = 0.6
L.new(sep.outputs['Z'], zr.inputs['Value'])
pm = nn('ShaderNodeMix', 'v308_pc_mix', -200, 0); pm.data_type = 'RGBA'
pm.inputs[6].default_value = (PS, PS * 0.92, PS * 0.85, 1.0)
pm.inputs[7].default_value = (PL, PL * 0.92, PL * 0.85, 1.0)
L.new(zr.outputs['Result'], pm.inputs[0]); L.new(pm.outputs[2], cc.inputs[6])
# 1ב – סיבים מוחלשים בגוש
assert hs.operation == 'SUBTRACT'
src_h = hs.inputs[0].links[0].from_socket
fk = nn('ShaderNodeMath', 'v308_fib_k', 0, -250); fk.operation = 'MULTIPLY'; fk.inputs[1].default_value = FIB
f1 = nn('ShaderNodeMath', 'v308_fib_inv', 200, -250); f1.operation = 'SUBTRACT'; f1.inputs[0].default_value = 1.0
fh = nn('ShaderNodeMath', 'v308_fib_h', 400, -250); fh.operation = 'MULTIPLY'
L.new(mk.outputs[0], fk.inputs[0]); L.new(fk.outputs[0], f1.inputs[1])
L.new(src_h, fh.inputs[0]); L.new(f1.outputs[0], fh.inputs[1]); L.new(fh.outputs[0], hs.inputs[0])
# 1ג – להט עמום בסדקים התחתונים
es = bs.inputs['Emission Strength']; assert es.is_linked
src_e = es.links[0].from_socket
gz = nn('ShaderNodeMapRange', 'v308_glow_z', 0, -500)
gz.inputs['From Min'].default_value = Z0; gz.inputs['From Max'].default_value = GZ1
gz.inputs['To Min'].default_value = 1.0; gz.inputs['To Max'].default_value = 0.0
L.new(sep.outputs['Z'], gz.inputs['Value'])
g1 = nn('ShaderNodeMath', 'v308_glow_a', 200, -500); g1.operation = 'MULTIPLY'
g2 = nn('ShaderNodeMath', 'v308_glow_b', 400, -500); g2.operation = 'MULTIPLY'
g3 = nn('ShaderNodeMath', 'v308_glow_k', 600, -500); g3.operation = 'MULTIPLY'; g3.inputs[1].default_value = GLOW
ga = nn('ShaderNodeMath', 'v308_glow_add', 800, -500); ga.operation = 'ADD'
L.new(ce.outputs['Result'], g1.inputs[0]); L.new(mk.outputs[0], g1.inputs[1])
L.new(g1.outputs[0], g2.inputs[0]); L.new(gz.outputs['Result'], g2.inputs[1])
L.new(g2.outputs[0], g3.inputs[0]); L.new(src_e, ga.inputs[0]); L.new(g3.outputs[0], ga.inputs[1]); L.new(ga.outputs[0], es)
assert es.links[0].from_node == ga and hs.inputs[0].links[0].from_node == fh and cc.inputs[6].links[0].from_node == pm
assert all(s.is_linked for s in (zr.inputs['Value'], pm.inputs[0], fk.inputs[0], f1.inputs[1], fh.inputs[0], fh.inputs[1],
                                 gz.inputs['Value'], g1.inputs[0], g1.inputs[1], g2.inputs[0], g2.inputs[1], g3.inputs[0], ga.inputs[0], ga.inputs[1]))
v299 = D.materials['maarachah_wood_embers_v299'].node_tree.nodes
assert 'v308_pc_mix' not in v299
assert [s.material.name for s in D.objects['fire__logs_T084'].material_slots] == ['maarachah_wood_embers_v299']
m['v308'] = f'עצי הקיום: Voronoi {SCALE} (היה 9), גוש {PL} בצד המואר / {PS} בצד המוצל, סיבים בבליטה ×(1−{FIB}·מסכה), להט {GLOW} בסדקים התחתונים (Z {Z0}–{GZ1}), עוצמה {K} – ממצא 138, הערות בודק v307; מראה בלבד'
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v308'] = 'עצי הקיום: גושי פחם קטנים ומטים, להט עמום בסדקים; מראה בלבד'
if not test:
    sc['model_version'] = 'v308'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v308 ok', outp, SCALE, PL, PS, FIB, GLOW, GZ1, K)
