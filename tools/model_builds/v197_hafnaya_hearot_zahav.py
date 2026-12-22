# v197 – סבב הענן 22.12.2026 12:35. תיעוד בלבד; שום מידה, מקום, רשת או חומר מוצג לא שונו.
# הערות הבודק של v196 (data/checker_2026-12-22_v196_hafnaya_zahav.md), לא מעכבות:
#   1. הערות הסצנה הישנות על זהב חזית האולם (v79_note, v80_note, v81_note, v85_note, v86_note) מציינות
#      "Middot 4:1" בלי הפניה. לא מוחקים: מוסיפים לכל אחת הפניה לתכונת source של gold_ulam_chazit_v79.
#      v78_note לא קיבלה הפניה: היא עוסקת בדלתות ההיכל הפנימיות ובשיש שמאחוריהן, ושם מידות ד,א היא המקור הנכון.
#   2. תכונת source פותחת ב-"v195:" אף שהיא כוללת את תיקון v196. הנוסח הקודם נשמר כ-source_v196_orig,
#      וב-source נוסח מאוחד בתווית v197, עם ההקשר מתוספות יום טוב (מידות ד,ו) ויכין (מידות ד,א).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v197_hafnaya_hearot_zahav.py work/model.blend [--out X.blend]
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v197': print('already v197'); sys.exit(0)
assert sc.get('model_version') == 'v196', sc.get('model_version')
REF = (' | v197: the source for the ulam FRONT gold cladding is the project rule - see the "source" property of '
       'material gold_ulam_chazit_v79; Middot 4:1 speaks of the heichal interior.')
for k in ('v79_note', 'v80_note', 'v81_note', 'v85_note', 'v86_note'):
    assert k in sc.keys(), k
    if REF not in sc[k]:
        sc[k] = sc[k] + REF
g = bpy.data.materials['gold_ulam_chazit_v79']
old = g['source']
assert old.startswith('v195:') and 'v196:' in old, old
g['source_v196_orig'] = old
g['source'] = ('v197 (נוסח מאוחד של v195 ו-v196): ציפוי הזהב בחזית האולם – כלל הפרויקט ("ציפוי הזהב בחזית האולם נשאר"). '
               'מידות ד,א ("שכל הבית טוח בזהב חוץ מאחר הדלתות") עוסקת בהיכל מבפנים ואינה מקור לחזית '
               '(הערות הבודק, data/checker_2026-12-22_v193_karkov_ulam.md ו-v195). הקשר: יכין מידות ד,א "וההיכל כולו מצופה זהב"; '
               'תוספות יום טוב מידות ד,ו "שכפי הנראה אין טיחת זהב אלא בפנים". הנוסחים הקודמים: source_v195_orig, source_v196_orig.')
sc['model_version'] = 'v197'
bpy.ops.wm.save_mainfile(filepath=outp)
print('saved v197', outp)
