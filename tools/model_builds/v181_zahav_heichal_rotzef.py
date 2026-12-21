# v181 – סבב הענן 21.12.2026 03:35. מראה בלבד: שום מידה ושום קודקוד לא השתנו, רק ערכים בחומר gold_kotel_heichal_v82.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v181_zahav_heichal_rotzef.py work/model.blend [--test] [--out X.blend]
#        [--gavan 0.012] [--rough 0.015]
#
# ממצא 54 (בעין, TP10i על v180): ציפוי הזהב בכותלי ההיכל נראה כמשבצות מרובעות בהירות וכהות (כמו אריחים), לא כלוחות זהב.
#   הסיבה: לכל לוח (v94_luchot / v96_luach_rough, Brick בקנה 0.4) גוון ×0.96–1.04 וחספוס ±0.06 סביב 0.2–0.46.
#   במתכת מלאה (Metallic 1) הפרש החספוס הזה משנה מאוד את עוצמת ההחזר של הנרות והפתח – כל לוח מחזיר אחרת, ומתקבלת שחמטה.
# התיקון: פיזור הגוון בין הלוחות ±gavan (ברירת מחדל ±1.2%), ופיזור החספוס ±rough (±0.015). המישקים (v94_tefer_bump) נשארים –
#   לוחות זהב נפרדים עם תפר דק, כמו קודם; רק ההבדל בין לוח ללוח קטן.
# מקור לציפוי הזהב בהיכל – כמו במודל מ-v82/v94 (לא השתנה): מידות ד,א; רמב"ם בית הבחירה ד,ז. ציפוי הזהב בחזית האולם – חומר אחר, לא נגעתי.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(k, d): return float(args[args.index(k) + 1]) if k in args else d
G, R = arg('--gavan', 0.012), arg('--rough', 0.015)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v181' and not test: print('already v181'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v180', sc.get('model_version')

m = D.materials['gold_kotel_heichal_v82']; N = m.node_tree.nodes
users = [o.name for o in D.objects if any(s.material == m for s in o.material_slots)]
assert users == ['heichal__m_e0a82a_0.90_0.24_'], users
lu = N['v94_luchot']; lr = N['v96_luach_rough']
assert abs(lu.inputs['Color1'].default_value[0] - 0.96) < 1e-4 and abs(lr.inputs['Color1'].default_value[0] - 0.44) < 1e-4
for s, v in (('Color1', 1 - G), ('Color2', 1 + G)):
    lu.inputs[s].default_value = (v, v, v, 1.0)
for s, v in (('Color1', 0.5 - R), ('Color2', 0.5 + R)):
    lr.inputs[s].default_value = (v, v, v, 1.0)
# Math.001 (MAXIMUM מול 0.96) היה רצפה לגוון הלוח – מורידים אותה לתחתית הטווח החדש כדי שלא תחתוך אותו
mx = N['Math.001']; assert mx.operation == 'MAXIMUM'
mx.inputs[1].default_value = 1 - G
m['v181'] = 'ממצא 54: פיזור בין לוחות הזהב – גוון ±%.3f (היה ±0.04), חספוס ±%.3f (היה ±0.06); מראה בלבד' % (G, R)
if not test: sc['model_version'] = 'v181'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v181 ok', outp, G, R)
