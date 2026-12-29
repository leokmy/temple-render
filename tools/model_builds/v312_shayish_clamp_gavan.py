# v312 – סבב הענן 29.12.2026 17:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v312_shayish_clamp_gavan.py work/model.blend [--test] [--out X.blend]
#        [--warm-r 1.045] [--warm-b 0.925] [--cool-b 1.0]
#
# ממצא 141 (בודק v311, data/checker_2026-12-29_v311.md, הערות שאינן מעכבות): (1) כתמים צהבהבים בכותל הקרוב – הגוון החם
# של v311 (1.07,1.0,0.88) חזק מדי; (2) צבע הבסיס בחומר bayit_marble_white עשוי לעבור 1 בערוץ האדום (Map Range עד 1.08 ×
# גוון חם 1.07) – אלבדו מעל 1 אינו פיזיקלי, ובשמש הוא נשרף.
# התיקון (בחומר bayit_marble_white בלבד):
#   (א) הגוון החם של v311_tint: (1.07,1.0,0.88) → (--warm-r,1.0,--warm-b), ברירת מחדל (1.045,1.0,0.925); והקריר:
#       (0.95,0.99,1.04) → (0.97,0.995,--cool-b), ברירת מחדל 1.0. A/B מקומי 640x360/16 (TP31): החלשת החם בלבד (1.035/0.94)
#       העלימה את הכתמים אבל הכחילה את הכותל המוצל (R−B ‎−13.8→‎−15.5) – חזרה לממצא 140; לכן גם הקריר נחלש.
#   (ב) clamp_result בצומת Mix.004 שמזין את Base Color – כל ערוץ מוגבל ל-[0,1].
#   ציפוי הזהב בחזית האולם בחומר אחר, ואינו משתנה (assert: Metallic 0 בחומר הזה).
#   מקורות: כמו v311 – סוכה נא,ב ("באבני שישא כוחלא ומרמרא"; רש"י: "שהאבנים משונים במראיהן זו מזו"). הגוונים – הנחת מודל.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
WR = arg('--warm-r', 1.045); WB = arg('--warm-b', 0.925); CB = arg('--cool-b', 1.0)
assert 1.0 <= WR <= 1.07 and 0.88 <= WB <= 1.0 and 0.98 <= CB <= 1.04
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v312' and not test: print('already v312'); sys.exit(0)
assert sc.get('model_version') == 'v311', sc.get('model_version')
m = D.materials['bayit_marble_white']; T = m.node_tree; N = T.nodes; L = T.links
pb = N['Principled BSDF']; assert pb.inputs['Metallic'].default_value == 0.0 and not pb.inputs['Metallic'].is_linked
ob = D.objects['taim_tzafon_v66']; co0 = [tuple(round(c, 5) for c in v.co) for v in ob.data.vertices]
m4 = N['Mix.004']
assert [l for l in L if l.from_node == m4 and l.to_node == pb and l.to_socket.name == 'Base Color']
# (א)
N['v311_tint'].inputs[6].default_value = (0.97, 0.995, CB, 1.0)
N['v311_tint'].inputs[7].default_value = (WR, 1.0, WB, 1.0)
# (ב)
m4.clamp_result = True
assert [tuple(round(c, 5) for c in v.co) for v in ob.data.vertices] == co0
sc['model_version'] = 'v312'
bpy.ops.wm.save_as_mainfile(filepath=outp, compress=False)
print('v312 OK', WR, WB, CB, '->', outp)
