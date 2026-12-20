# v179 – סבב הענן 21.12.2026 00:35. מראה בלבד: אטימות ושולי הלשונות בחומר moked_medura_tongue_v153 (בלי מידה, בלי גאומטריה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v179_lehavot_atumot.py work/model.blend [--test] [--out X.blend]
#        [--soft 0.35] [--zs 0.9] [--opa 3.0] [--edge0 0.5]
#
# ממצא בעין (TP23zb/TP23zc על v177–v178): הלשונות זהובות, אבל שקופות כצעיף ובנויות מפסים אנכיים דקים – לא גוף אש.
# הסיבה: (1) מסכת הקריעה של v168 (v168_mask) חדה מאוד (±0.06 סביב הסף), והרעש שלה מתוח בציר z (v168_map z=0.35),
#   ולכן הקריעות יוצאות פסים אנכיים חדים; (2) האטימות היא מכפלה של שש מסכות (Facing, גובה, בסיס, שוליים, קריעה),
#   ולכן גם בליבה היא נמוכה – רואים את הקיר דרך האש.
# התיקון: מסכת הקריעה רכה יותר (±soft), הרעש פחות מתוח (z=zs), ומכפיל אטימות מוגבל ל-1 (v179_opa) לפני Mix Shader.
# מקור למקום המדורה ולקיומה כמו v153–v178: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); פירוש המשניות לרמב"ם, מידות א,ו.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(k, d): return float(args[args.index(k) + 1]) if k in args else d
SOFT, ZS, OPA, EDGE = arg('--soft', 0.35), arg('--zs', 0.9), arg('--opa', 3.0), arg('--edge0', 0.5)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v179' and not test: print('already v179'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v178', sc.get('model_version')
m = D.materials['moked_medura_tongue_v153']; nt = m.node_tree; N = nt.nodes
N['v168_mask'].inputs['From Min'].default_value = -SOFT
N['v168_mask'].inputs['From Max'].default_value = SOFT
N['v168_map'].inputs['Scale'].default_value[2] = ZS
N['v167_edge'].inputs['From Min'].default_value = EDGE  # השוליים לפי Facing מתחילים להישקף מאוחר יותר
mix = N['Mix Shader']
src = mix.inputs[0].links[0].from_socket
assert src.node.name in ('v168_mul', 'v179_opa'), src.node.name
if 'v179_opa' not in N:
    o = N.new('ShaderNodeMath'); o.name = o.label = 'v179_opa'; o.operation = 'MULTIPLY'; o.use_clamp = True
    o.location = (mix.location[0] - 180, mix.location[1] - 160)
    nt.links.new(src, o.inputs[0]); nt.links.new(o.outputs[0], mix.inputs[0])
N['v179_opa'].inputs[1].default_value = OPA
m['v179'] = 'קריעה רכה ±%.2f, רעש z=%.2f, אטימות ×%.2f (מוגבל ל-1), שוליים מ-%.2f – מראה בלבד' % (SOFT, ZS, OPA, EDGE)
if not test: sc['model_version'] = 'v179'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v179 ok', outp, SOFT, ZS, OPA)
# A/B מקומי 640x360/16 במצלמה צמודה (loc -176.6,123.75,18.4 → -179.55,123.8,17.0, עדשה 40):
#   v178 / ±0.16,z0.6,×1.6 / ±0.25,z0.8,×2.4 / ±0.35,z0.9,×3.0,שוליים מ-0.5 – נבחר האחרון: גופי הלשונות אטומים יותר
#   ופחות קרועים, הקצה עדיין נמוג. מסקנה: הפסים באים בעיקר מן הגאומטריה (צינורות דקים נפרדים), לא מן החומר.
