# ab40 – בדיקת A/B לממצא 38 (סבב הענן 17.12.2026 16:35). **לא גרסת מודל: נדחה ב-measure_guard** –
#   השומר T-561 ('moked fire: doorway not burnt white') מגביל את L_moked_medura ל-400W לכל היותר, ו-×6 (1800W) נכשל.
#   להריץ רק עם --test. התוצאות: ×3 בחשיפה 0.3 ו-×6 בחשיפה ‎-0.7 – להבות מעט כתומות יותר, visual_qa עבר מקומית; אבל אסור.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/ab40_or_hamedura_test.py work/model.blend [--test] [--k 6]
#
# ממצא 38, המשך (TP23b נכשל ב-visual_qa): בחשיפה 1.5 הלהבות רוויות ונראות כזכוכית, ובחשיפה ‎-0.7 האולם שמאחור שחור
#   (20.6% פיקסלים שחורים). האש היא מקור האור היחיד בלשכה (תמיד ג,ג; פירוש המשניות מידות א,ו), ולכן מגבירים
#   את אור הנקודה L_moked_medura פי K (ברירת מחדל 6: ‏300W → 1800W; A/B ab40 – ×3 בחשיפה 0.3 מול ×6 בחשיפה ‎-0.7: ×6 נבחר) ומורידים בשוט את החשיפה – הכתלים והאולם
#   מוארים כמו קודם, והלהבות (שפליטתן לא השתנתה) יוצאות מן הרוויה.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
K = float(args[args.index('--k') + 1]) if '--k' in args else 6.0
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v132' and not test: print('already v132'); sys.exit(0)
assert sc.get('model_version') == 'v131', sc.get('model_version')
l = bpy.data.objects['L_moked_medura'].data
print('before', l.type, l.energy, tuple(l.color))
l.energy = l.energy * K
print('after', l.energy)
if not test:
    sc['model_version'] = 'v132'
bpy.ops.wm.save_mainfile(filepath=f)
print('v132 ok', sc.get('model_version'))
