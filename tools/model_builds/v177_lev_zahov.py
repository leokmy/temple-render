# v177 – סבב הענן 20.12.2026 22:35. מראה בלבד: עוצמת הפליטה בחומר הלשונות (בלי מידה, בלי גאומטריה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v177_lev_zahov.py work/model.blend [--test] [--out X.blend] [--gain 0.7] [--edge-min 0.45]
#
# ממצא בעין (TP23za על v176, ריצה 50677706497): הוורוד נעלם, אבל הלשונות נעשו עמומות, זיתיות ושקופות כצעיף,
#   והגחלים שבמשכב בהירים מהן. הסיבה: ב-v176 הפליטה ירדה ל-×0.4 (2.5→1.0) והשוליים ל-×0.3 – חלש מדי בפנורמה בחשיפה 0.
# התיקון: v170_k = 2.5×0.7 (1.75), ושולי הלשון ×0.45 (v176_edge). A/B מקומי 640x360/16 במצלמה הצמודה:
#   v175 (ורוד-לבן) / v176 ×0.4 (עמום) / ×0.7 – זהוב-צהוב, בהיר מן הגחלים, ובלי ורוד. ×0.7 נבחר.
# מקור למקום המדורה ולקיומה כמו v153–v176: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); פירוש המשניות לרמב"ם, מידות א,ו.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
GAIN = float(args[args.index('--gain') + 1]) if '--gain' in args else 0.7
EDGE = float(args[args.index('--edge-min') + 1]) if '--edge-min' in args else 0.45
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v177' and not test: print('already v177'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v176', sc.get('model_version')
m = D.materials['moked_medura_tongue_v153']; N = m.node_tree.nodes
base = float(m.get('v176_gain_was', 2.5))
N['v170_k'].inputs[1].default_value = base * GAIN
N['v176_edge'].inputs['To Max'].default_value = EDGE
m['v177'] = 'פליטה %.2f (×%.2f), שוליים ×%.2f' % (base * GAIN, GAIN, EDGE)
if not test: sc['model_version'] = 'v177'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v177 ok', outp, base * GAIN, EDGE)
