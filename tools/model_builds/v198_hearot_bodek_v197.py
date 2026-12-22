# v198 – סבב הענן 22.12.2026 13:35. תיעוד בלבד; שום מידה, מקום, רשת או חומר מוצג לא שונו.
# הערות הבודק של v197 (data/checker_2026-12-22_v197_hafnaya_hearot.md), לא מעכבות:
#   1. תכונת source של gold_ulam_chazit_v79 הפנתה ל-"v193 ... ו-v195" בלי שם קובץ מלא, ולא הזכירה את דוח v196.
#      עכשיו: שמות הקבצים המלאים של שלושת הדוחות.
#   2. דברי תוספות יום טוב נאמרו על הכיור שבמשנה ד,ו ובלשון "כפי הנראה" – נוסף "(על הכיור, בלשון 'כפי הנראה')".
#   3. ב-v79_note וב-v80_note ההפניה של v197 מוגבלת לזהב החזית; נוספה הבהרה ש"marble behind the doors (Middot 4:1)"
#      נשאר במקורו הנכון. ב-v81_note "ulam marble ... (Middot 4:1)": משנה ד,א אינה עוסקת בשיש האולם;
#      נוספה הבהרה – השיש לפי בבלי סוכה נא,ב ובבא בתרא ד,א ("באבני שישא ומרמרא", בניין הורדוס).
# לא מוחקים: הנוסח הקודם של source נשמר כ-source_v197_orig, וההערות רק מקבלות תוספת בסופן.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v198_hearot_bodek_v197.py work/model.blend [--out X.blend]
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v198': print('already v198'); sys.exit(0)
assert sc.get('model_version') == 'v197', sc.get('model_version')

DOORS = (' | v198: the v197 reference above is limited to the ulam FRONT gold; "marble behind the doors (Middot 4:1)" '
         'is correctly sourced (Middot 4:1: "chutz me-achar ha-dlatot").')
MARBLE = (' | v198: Middot 4:1 does not speak of the ulam marble (T-1308); the marble follows Bavli Sukkah 51b and '
          'Bava Batra 4a ("be-avnei shisha u-marmara", Herod\'s building). The v197 reference applies only to the gold (T-1294).')
for k, add in (('v79_note', DOORS), ('v80_note', DOORS), ('v81_note', MARBLE)):
    assert k in sc.keys(), k
    assert 'v197:' in sc[k], k
    if add not in sc[k]:
        sc[k] = sc[k] + add

g = bpy.data.materials['gold_ulam_chazit_v79']
old = g['source']
assert old.startswith('v197'), old
g['source_v197_orig'] = old
g['source'] = ('v198 (נוסח מאוחד של v195–v197): ציפוי הזהב בחזית האולם – כלל הפרויקט ("ציפוי הזהב בחזית האולם נשאר"). '
               'מידות ד,א ("שכל הבית טוח בזהב חוץ מאחר הדלתות") עוסקת בהיכל מבפנים ואינה מקור לחזית '
               '(הערות הבודק: data/checker_2026-12-22_v193_karkov_ulam.md, data/checker_2026-12-22_v195_pnim_bachutz.md, '
               'data/checker_2026-12-22_v196_hafnaya_zahav.md). הקשר: יכין מידות ד,א "וההיכל כולו מצופה זהב"; '
               'תוספות יום טוב מידות ד,ו (על הכיור, בלשון "כפי הנראה") "שכפי הנראה אין טיחת זהב אלא בפנים". '
               'הנוסחים הקודמים: source_v195_orig, source_v196_orig, source_v197_orig.')
sc['model_version'] = 'v198'
bpy.ops.wm.save_mainfile(filepath=outp)
print('saved v198', outp)
