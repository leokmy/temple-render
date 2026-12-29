# v310 – סבב הענן 29.12.2026 11:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v310_kiyum_lahat_tachton.py work/model.blend [--test] [--out X.blend]
#        [--pclit 0.018] [--g0 -0.3] [--g1 0.5] [--glow 3.5] [--nr0 0.4] [--bz0 -0.4] [--bz1 -0.85] [--bk 0.5]
#
# הערות 2–3 של בודק v309 (data/checker_2026-12-29_v309.md) והערה 3 של בודק v308, בחומר עצי הקיום בלבד (maarachah_wood_embers_v301_kiyum):
#   2. הלהט הוא פס אופקי של קווי 'ניאון' אחידים (Z 0–0.35, סגור משני הצדדים). התיקון:
#      (א) הלהט גדל כלפי מטה, אל הצד שפונה אל האש: Z מ---g1 (0) עד --g0 (1), בלי קצה עליון חד;
#      (ב) העוצמה × רוחב הסדק (v307_edge_w, סדק רחב זוהר יותר) × מסכת רעש נקטעת (v310_glow_noise) – הלהט נקטע ואינו אחיד;
#      (ג) הלהט נכפל במסכת החריכה החדשה (העליונה או התחתונה) ולא רק בעליונה.
#   3(v308). הצד התחתון של העצים לא חרוך. התיקון: מסכת חריכה תחתונה – נורמל Z מ---bz0 (0) עד --bz1 (1), בעוצמה --bk,
#      והמסכה הכוללת = המקסימום של העליונה והתחתונה (הגוש, הסדקים והחספוס של v306 חלים גם שם).
#   3(v309). הגוש בצד המואר חזר ל-0.018 של v308 (ב-v309 0.025 ביטל חלק מן השיפור).
#   A/B מקומי 640x360/16 (שוטים k ו-n של v309) בשלושה נוסחים: (1) g0 -0.7/g1 0.3/glow 2.2/bz -0.25..-0.7 ×0.8 – הלהט כמעט נעלם, כהים בעץ הקדמי 46.8%→51.6%;
#   (2) bz -0.4..-0.85 ×0.5, glow 3.0 – כמעט זהה; (3) g0 -0.3/g1 0.5/glow 3.5/nr0 0.4 – נבחר: סדקים כתומים נקטעים בכל צד העץ, בלי פס; כהים 50.6% (136 עדיין פתוח – אור ממלא).
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד ("לקיים מצות האש"); ב,ה; ב,ט ("ומצית בה את האש"); יומא ד,ו (מחלוקת:
#   ר"מ ארבע, ר' יוסי שלוש, ר' יהודה שתיים; יומא מה,א); הרמב"ם פוסק שלוש – כמו measures.json.
#   עצי המערכה – תמיד ב,ג–ה; רמב"ם ב,ז–ח. דגם החריכה והלהט – הנחת מודל חזותית (עץ על אש דולקת).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
PL = arg('--pclit', 0.018); G0 = arg('--g0', -0.3); G1 = arg('--g1', 0.5); GLOW = arg('--glow', 3.5)
NR0 = arg('--nr0', 0.4); BZ0 = arg('--bz0', -0.4); BZ1 = arg('--bz1', -0.85); BK = arg('--bk', 0.5)
assert 0.2 <= NR0 <= 0.7 and 0.01 <= PL <= 0.05 and -1.0 <= G0 < G1 <= 0.8 and 0.0 <= GLOW <= 5.0 and -1.0 <= BZ1 < BZ0 <= 0.0 and 0.0 <= BK <= 1.0
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v310' and not test: print('already v310'); sys.exit(0)
assert sc.get('model_version') == 'v309', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v301_kiyum']
assert m.users == 1, m.users
T = m.node_tree; N = T.nodes; L = T.links
assert 'v310_bot_z' not in N
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
sep = N['v306_nz']; rz = N['v306_zmask']; m1 = N['v306_m1']; mk = N['v306_mask']; tc = N['v306_tc']
ew = N['v307_edge_w']; pm = N['v308_pc_mix']; gz = N['v308_glow_z']; ga_ = N['v308_glow_a']
assert m1.inputs[0].links[0].from_node == rz and ga_.inputs[1].links[0].from_node == mk
x0, y0 = rz.location.x, rz.location.y - 1400
def nn(t, name, dx, dy):
    n = N.new(t); n.name = name; n.location = (x0 + dx, y0 + dy); return n
# 3(v309) – גוש בצד המואר
pm.inputs[7].default_value = (PL, PL * 0.92, PL * 0.85, 1.0)
# 3(v308) – מסכת חריכה תחתונה
bz = nn('ShaderNodeMapRange', 'v310_bot_z', 0, 0)
bz.inputs['From Min'].default_value = BZ0; bz.inputs['From Max'].default_value = BZ1
bz.inputs['To Min'].default_value = 0.0; bz.inputs['To Max'].default_value = BK
L.new(sep.outputs['Z'], bz.inputs['Value'])
mx = nn('ShaderNodeMath', 'v310_mask_max', 200, 0); mx.operation = 'MAXIMUM'
L.new(rz.outputs['Result'], mx.inputs[0]); L.new(bz.outputs['Result'], mx.inputs[1]); L.new(mx.outputs[0], m1.inputs[0])
# 2א – הלהט גדל כלפי מטה
gz.inputs['From Min'].default_value = G0; gz.inputs['From Max'].default_value = G1
gz.inputs['To Min'].default_value = 1.0; gz.inputs['To Max'].default_value = 0.0
# 2ב – רוחב הסדק ומסכת רעש נקטעת
wn = nn('ShaderNodeMapRange', 'v310_glow_w', 0, -250)
wn.inputs['From Min'].default_value = 0.025; wn.inputs['From Max'].default_value = 0.06
wn.inputs['To Min'].default_value = 0.25; wn.inputs['To Max'].default_value = 1.0
L.new(ew.outputs['Result'], wn.inputs['Value'])
gn = nn('ShaderNodeTexNoise', 'v310_glow_noise', 0, -500); gn.inputs['Scale'].default_value = 7.0; gn.inputs['Detail'].default_value = 3.0
L.new(tc.outputs['Object'], gn.inputs['Vector'])
gr = nn('ShaderNodeMapRange', 'v310_glow_nr', 200, -500)
gr.inputs['From Min'].default_value = NR0; gr.inputs['From Max'].default_value = NR0 + 0.14
L.new(gn.outputs['Fac'], gr.inputs['Value'])
w1 = nn('ShaderNodeMath', 'v310_glow_m1', 400, -250); w1.operation = 'MULTIPLY'
w2 = nn('ShaderNodeMath', 'v310_glow_m2', 600, -250); w2.operation = 'MULTIPLY'
L.new(mk.outputs[0], w1.inputs[0]); L.new(wn.outputs['Result'], w1.inputs[1])
L.new(w1.outputs[0], w2.inputs[0]); L.new(gr.outputs['Result'], w2.inputs[1]); L.new(w2.outputs[0], ga_.inputs[1])
N['v308_glow_k'].inputs[1].default_value = GLOW
assert all(s.is_linked for s in (bz.inputs['Value'], mx.inputs[0], mx.inputs[1], wn.inputs['Value'], gn.inputs['Vector'], gr.inputs['Value'],
                                 w1.inputs[0], w1.inputs[1], w2.inputs[0], w2.inputs[1]))
assert m1.inputs[0].links[0].from_node == mx and ga_.inputs[1].links[0].from_node == w2
v299 = D.materials['maarachah_wood_embers_v299'].node_tree.nodes
assert 'v310_bot_z' not in v299
assert [s.material.name for s in D.objects['fire__logs_T084'].material_slots] == ['maarachah_wood_embers_v299']
m['v310'] = f'עצי הקיום: להט {GLOW} גדל כלפי מטה (Z {G1}→{G0}), × רוחב הסדק × רעש נקטע; חריכה תחתונה (Z {BZ0}→{BZ1}, {BK}); גוש בצד המואר {PL} – הערות 2–3 של בודק v309, 3 של בודק v308; מראה בלבד'
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v310'] = 'עצי הקיום: להט נקטע שמתחזק כלפי האש, צד תחתון חרוך; מראה בלבד'
if not test:
    sc['model_version'] = 'v310'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v310 ok', outp, PL, G0, G1, GLOW, BZ0, BZ1, BK)
