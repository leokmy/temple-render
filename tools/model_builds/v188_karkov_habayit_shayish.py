# v188 – סבב הענן 22.12.2026 04:35. מראה בלבד: שום קודקוד ושום מידה לא השתנו – רק החומר.
# ממצא (בעין, TP31 – צפון הבית; הבא בתור מן הסבב של 03:35): פס זהוב בראש כותלי הבית, נראה מכל צד.
# זיהוי: העצם bayit__m_e0a82a_0.90_0.24_ – תיבה אחת (12 פאות), x -209.6..-108.4, y 9.4..80.6, z 109.0..110.2,
#   כלומר רצועה בגובה 1.2 אמות שבולטת 0.6 אמה מכותלי הבית, בחומר 'gold' (צבע המקור e0a82a מן הייבוא הראשון).
#   זה אותו סוג כרכוב שתוקן בעזרה, בניקנור ובעזרת הנשים ב-v100 (גם שם 1.2 אמות, e0a82a, 'gold').
# זה אינו כלה עורב: כלה עורב הוא האמה העליונה, מעל המעקה (מידות ד,ו "ושלש אמות מעקה, ואמה כלה עורב"),
#   כלומר z 115–116 במודל, והפס הזה נמצא בגובה 109–110.2, בבית דלפה ובתקרה שעל העלייה (z 108–111). ולרמב"ם כלה עורב
#   הוא "חשק של ברזל גובה אמה חד כמו הסייף" (פיה"מ מידות ד,ו), ולא זהב.
# לרמב"ם אין זהב מבחוץ על כותלי הבית: הכיור הוא "פיתוח" בסיד ובאבנים (פיה"מ מידות ד,ו; בית הבחירה ד,ג), והזהב – בפנים
#   ("שכל הבית טוח בזהב חוץ מאחר הדלתות", מידות ד,א; תוי"ט ד,ו "אין טיחת זהב אלא בפנים"), בחזית האולם (נשארת) ובשערים.
#   הדעה האחרת: תפארת ישראל (יכין מידות ד,ו) – הכיור "פטורי ציצים של גיפס מוזהבים ... נראה מבחוץ ומבפנים", באמה שמעל הארבעים
#   (z 62–63 ו-107–108), ולא בגובה 109–110.2. הולכים כרמב"ם, ולכן, כמו ב-v100, הרצועה עוברת לשיש של הבית.
# (בדיקה הלכתית: data/checker_2026-12-22_karkov_habayit.md – עובר בתיקון; תכונת source שנשמרה ב-v188 תעודכן לנוסח הזה בגרסה הבאה.)
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v188_karkov_habayit_shayish.py work/model.blend [--out X.blend]
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v188': print('already v188'); sys.exit(0)
assert sc.get('model_version') == 'v187', sc.get('model_version')
ob = bpy.data.objects['bayit__m_e0a82a_0.90_0.24_']
assert abs(ob.dimensions.z - 1.2) < 0.05 and len(ob.data.polygons) == 12, (ob.dimensions, len(ob.data.polygons))
marble = bpy.data.materials['bayit_marble_white']
n = 0
for s in ob.material_slots:
    assert s.material.name == 'gold', s.material.name
    s.material = marble; n += 1
print('slots', n); assert n >= 1
ob['source'] = 'v188: כרכוב שיש בבית (לא כלה עורב, מידות ד,ו). הזהב – בפנים (מידות ד,א) ובחזית האולם; אין מקור לרצועת זהב בחוץ'
sc['model_version'] = 'v188'
bpy.ops.wm.save_mainfile(filepath=outp)
print('saved v188', outp)
