# v182 – סבב הענן 21.12.2026 04:35. מראה בלבד: שום מידה ושום קודקוד לא השתנו, רק ערכים בחומר gold_kotel_heichal_v82.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v182_hevrasha_adina.py work/model.blend [--test] [--out X.blend]
#        [--k 0.12] [--scale 6.0]
#
# ממצא 55 (בעין, A/B מקרוב ו-TP10j על v181): פסי ההברשה האופקיים בזהב ההיכל נראים מקרוב כסיבי עץ.
#   הסיבה: v94_brush (Noise בקנה 2.5, פרט 7, Mapping 0.3/0.3/8 – מתוח מאוד לאורך הכותל) נכנס לחספוס במכפיל 0.30
#   (Math.003), כלומר כ-±0.08 חספוס במתכת מלאה – פסים רחבים ומתפתלים, כמו סיבים.
# התיקון: המכפיל 0.30→k (ברירת מחדל 0.12) וקנה הרעש 2.5→scale (6.0, פסים דקים יותר, כמו הברשה של מתכת).
#   כדי שהחספוס הממוצע לא ישתנה (ממוצע הרעש כ-0.5), טווח הקלט של v94_rough זז ב-(0.30-k)*0.5 למטה.
# מקור לציפוי הזהב בהיכל – כמו במודל מ-v82/v94 (לא השתנה): מידות ד,א; רמב"ם בית הבחירה ד,ז. ציפוי הזהב בחזית האולם – חומר אחר, לא נגעתי.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(k, d): return float(args[args.index(k) + 1]) if k in args else d
K, S = arg('--k', 0.12), arg('--scale', 6.0)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v182' and not test: print('already v182'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v181', sc.get('model_version')

m = D.materials['gold_kotel_heichal_v82']; N = m.node_tree.nodes
users = [o.name for o in D.objects if any(s.material == m for s in o.material_slots)]
assert users == ['heichal__m_e0a82a_0.90_0.24_'], users
m3 = N['Math.003']; br = N['v94_brush']; rr = N['v94_rough']
assert m3.operation == 'MULTIPLY_ADD' and abs(m3.inputs[1].default_value - 0.30) < 1e-4
assert m3.inputs[0].links[0].from_node == br
assert abs(br.inputs['Scale'].default_value - 2.5) < 1e-4
assert abs(rr.inputs['From Min'].default_value - 0.35) < 1e-4 and abs(rr.inputs['From Max'].default_value - 0.85) < 1e-4
d = (0.30 - K) * 0.5
m3.inputs[1].default_value = K
br.inputs['Scale'].default_value = S
rr.inputs['From Min'].default_value = 0.35 - d
rr.inputs['From Max'].default_value = 0.85 - d
m['v182'] = 'ממצא 55: הברשה בחספוס ×%.2f (היה ×0.30), קנה %.1f (היה 2.5), טווח v94_rough זז ב-%.3f; מראה בלבד' % (K, S, -d)
if not test: sc['model_version'] = 'v182'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v182 ok', outp, K, S)
