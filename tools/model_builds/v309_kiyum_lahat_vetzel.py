# v309 – סבב הענן 29.12.2026 10:34 (המשך). מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v309_kiyum_lahat_vetzel.py work/model.blend [--test] [--out X.blend]
#        [--k 0.85] [--pclit 0.025] [--g0 0.0] [--g1 0.35] [--glow 1.5]
#
# הערות 1 ו-2 של בודק v308 (data/checker_2026-12-29_v308.md), בחומר עצי הקיום בלבד (maarachah_wood_embers_v301_kiyum):
#   2. ממצא 136 נסוג: בשוט הצהריים V308k הכהים חזרו מ-38% ל-49% (כמו v306). החשוד – עוצמת המסכה 1.0 (ב-v307 0.85) וגוש 0.018 בצד המואר.
#      התיקון: עוצמה --k (חזרה ל-0.85 של v307), גוש בצד המואר --pclit (היה 0.018; הצד המוצל נשאר 0.04).
#   1. הלהט בסדקים לא נראה (כתומים 0.122% → 0.125%): פס הלהט של v308 (Z ‎-0.05–0.25, 1→0) כמעט לא חפף לאזור החריכה (מתחיל 0 ב-Z ‎-0.05).
#      התיקון: פס הלהט עובר לתוך אזור החריכה – Z בין --g0 ל---g1 (1→0), בעוצמה --glow. עדיין רק בסדקים (v306_sedek) ורק בתוך המסכה.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד ("לקיים מצות האש"); ב,ה; ב,ט ("ומצית בה את האש"); יומא ד,ו (מחלוקת:
#   ר"מ ארבע, ר' יוסי שלוש, ר' יהודה שתיים; יומא מה,א); הרמב"ם פוסק שלוש – כמו measures.json.
#   עצי המערכה – תמיד ב,ג–ה; רמב"ם ב,ז–ח. דגם החריכה והלהט – הנחת מודל חזותית (עץ על אש דולקת).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
K = arg('--k', 0.85); PL = arg('--pclit', 0.025); G0 = arg('--g0', 0.0); G1 = arg('--g1', 0.35); GLOW = arg('--glow', 1.5)
assert 0.3 <= K <= 1.0 and 0.01 <= PL <= 0.05 and -0.3 <= G0 < G1 <= 0.8 and 0.0 <= GLOW <= 4.0
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v309' and not test: print('already v309'); sys.exit(0)
assert sc.get('model_version') == 'v308', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v301_kiyum']
assert m.users == 1, m.users
N = m.node_tree.nodes
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
mk = N['v306_mask']; pm = N['v308_pc_mix']; gz = N['v308_glow_z']; gk = N['v308_glow_k']
assert gk.inputs[0].links[0].from_node.name == 'v308_glow_b'
mk.inputs[1].default_value = K
pm.inputs[7].default_value = (PL, PL * 0.92, PL * 0.85, 1.0)
gz.inputs['From Min'].default_value = G0; gz.inputs['From Max'].default_value = G1
gk.inputs[1].default_value = GLOW
v299 = D.materials['maarachah_wood_embers_v299'].node_tree.nodes
assert 'v308_pc_mix' not in v299
assert [s.material.name for s in D.objects['fire__logs_T084'].material_slots] == ['maarachah_wood_embers_v299']
m['v309'] = f'עצי הקיום: עוצמה {K} (ב-v308 1.0), גוש בצד המואר {PL} (ב-v308 0.018), להט {GLOW} בסדקים בתוך אזור החריכה (Z {G0}–{G1}) – הערות 1–2 של בודק v308 (ממצא 136 נסוג; הלהט לא נראה); מראה בלבד'
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v309'] = 'עצי הקיום: הצד המוצל בצהריים כמו ב-v307, להט עמום בסדקים; מראה בלבד'
if not test:
    sc['model_version'] = 'v309'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v309 ok', outp, K, PL, G0, G1, GLOW)
