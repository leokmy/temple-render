# v199 – סבב הענן 22.12.2026 14:35. תיעוד בלבד; שום מידה, מקום, רשת או חומר מוצג לא שונו.
# הערות הבודק של v198 (data/checker_2026-12-22_v198_hearot_bodek.md), לא מעכבות:
#   1. ב-source של gold_ulam_chazit_v79 "(על הכיור ...)" מטעה: "אמה כיור" שבמשנה מידות ד,ו אינה כיור הנחושת.
#      בודק v198 הציע "נדבך מצויר", והטיוטה הראשונה כתבה "בכותל" – זו שיטת הראב"ד, ובודק v199 עיכב
#      (data/checker_2026-12-22_v199_hearot_bodek.md, ממצא 1). עכשיו, כרמב"ם עם הדעה האחרת: לרמב"ם (בית הבחירה ד,ג
#      "ורום הכיור שבתקרה אמה") ולברטנורא – חלק מן התקרה; לראב"ד – טיח מצויר בכותל; לכל הדעות לא כיור הנחושת.
#   2. ב-v81_note נזכרה רק הדעה "באבני שישא ומרמרא". נוספה הדעה האחרת: "איכא דאמרי: באבני שישא כוחלא ומרמרא"
#      (בבלי סוכה נא,ב; בבבא בתרא ד,א הנוסח "כוחלא שישא ומרמרא"), ופירוש רש"י שם: שיישא – שייש צבוע כעין ירוק, מרמרא – שייש לבן,
#      כוחלא – "שישא צבוע ככחול". השיש במודל לא שונה; הגוון הוא עניין של מראה בלבד.
#   3. המתח עם "סבר למשעייה בדהבא ... שבקיה" (אותה סוגיה) נרשם בהערה, וזהב החזית נשאר לפי כלל הפרויקט.
#      שאלה למיכאל: data/questions_michael.md.
# לא מוחקים: הנוסח הקודם של source נשמר כ-source_v198_orig, וההערה רק מקבלת תוספת בסופה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v199_hearot_bodek_v198.py work/model.blend [--out X.blend]
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v199': print('already v199'); sys.exit(0)
assert sc.get('model_version') == 'v198', sc.get('model_version')

KOCHLA = (' | v199: the other opinion in the same sugya (Sukkah 51b; Bava Batra 4a): "ika de-amrei: be-avnei '
          'shisha kochla u-marmara" (Sukkah; Bava Batra: "kochla shisha u-marmara"). Rashi on Sukkah 51b: shisha = tinted marble (greenish), marmara = white marble, '
          'kochla = "shisha tzavua ke-kachol" (kohl-tinted). The model keeps its current marble; the tone is appearance only. Same sugya: Herod wished to plate it in gold and the Sages said '
          '"leave it" ("savar le-mash\'eyeh be-dahava ... shavkeih"); the ulam FRONT gold stays by project rule '
          '(see data/questions_michael.md, 22.12.2026).')
k = 'v81_note'
assert k in sc.keys() and 'v198:' in sc[k], k
if KOCHLA not in sc[k]:
    sc[k] = sc[k] + KOCHLA

g = bpy.data.materials['gold_ulam_chazit_v79']
old = g['source']
OLD_FRAG = '(על הכיור, בלשון "כפי הנראה")'
NEW_FRAG = ('(על "אמה כיור" שבמשנה ד,ו – לרמב"ם (בית הבחירה ד,ג: "ורום הכיור שבתקרה אמה") ולברטנורא חלק מן '
            'התקרה, קורה מצוירת; לראב"ד (השגות שם) טיח מצויר בכותל; לכל הדעות לא כיור הנחושת – בלשון "כפי הנראה")')
assert old.startswith('v198') and OLD_FRAG in old, old
g['source_v198_orig'] = old
g['source'] = 'v199' + old[len('v198'):].replace(OLD_FRAG, NEW_FRAG).replace(
    'source_v197_orig.', 'source_v197_orig, source_v198_orig.')
sc['model_version'] = 'v199'
# נתיבי המרקמים חוזרים ל-assets/tex (setup מקשר ל-work/tex, שאינו במאגר)
import os
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v199', outp)
