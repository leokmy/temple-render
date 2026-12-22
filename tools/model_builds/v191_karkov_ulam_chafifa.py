# v191 – סבב הענן 22.12.2026 07:34. מראה בלבד; שום מידה לא זזה.
# הממצא (V190c, ריצה 50977684196): פס שחור אופקי בחזית הזהב של האולם, כחמש אמות מתחת לראש החזית, לאורך כשבעים אמה.
# הסיבה: כרכוב הבית bayit__m_e0a82a_0.90_0.24_ (שיש מ-v188, z 109–110.2) הוא תיבה אחת מ-x -209.6 עד -108.4. הוא עובר דרך גוש האולם
#   ויוצא בפאה המזרחית בדיוק במישור של רצועת הזהב של האולם (ulam__m_e0a82a, x -108.4, z 109–110.2, y 9.4–80.6). שתי פאות חופפות
#   בשני חומרים (שיש וזהב), וגם פאות התחתית ב-109 חופפות – ובצל הן נראות כפס שחור (כלקח T-392: צל על פאה חופפת).
# התיקון: הקצה המזרחי של הכרכוב זז מ-x -108.4 אל x -131.6, הפאה המערבית של רצועת הזהב של האולם (תיבה מלאה x -131.6..-108.4, z 109–110.2). כך הכרכוב נגמר בתוך הגוש,
#   ובחזית נשארת רק רצועת הזהב של האולם. ציפוי הזהב בחזית האולם נשאר כמו שהוא.
# ועוד, לפי הבודק של v190: התכונה source על לוח גג האולם (שבתוך עצם האולם) – הנחת מודל, עם הקריאה האחרת (107).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v191_karkov_ulam_chafifa.py work/model.blend [--out X.blend]
import bpy, sys
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v191': print('already v191'); sys.exit(0)
assert sc.get('model_version') == 'v190', sc.get('model_version')
K = bpy.data.objects['bayit__m_e0a82a_0.90_0.24_']
U = bpy.data.objects['ulam__m_ffffff_0.00_0.60_tex']
M = K.matrix_world; Minv = M.inverted()
ws = [M @ v.co for v in K.data.vertices]
assert len(ws) == 24 and abs(max(p.x for p in ws) + 108.4) < 1e-3 and abs(min(p.x for p in ws) + 209.6) < 1e-3, len(ws)
X_END = -131.6   # בדיוק בפאה המערבית של רצועת הזהב של האולם (תיבה x -131.6..-108.4): בלי חפיפה בתחתית ב-109
n = 0
for v in K.data.vertices:
    w = M @ v.co
    if abs(w.x + 108.4) < 1e-3:
        v.co = Minv @ Vector((X_END, w.y, w.z)); n += 1
K.data.update()
assert n == 12, n
K['fix_v191'] = ('v191: הקצה המזרחי קוצר מ-x -108.4 ל--131.6, אל הפאה המערבית של רצועת הזהב של האולם. קודם יצא בחזית האולם באותו מישור של רצועת הזהב, '
                 'ופאות חופפות נראו כפס שחור (V190c). מראה בלבד.')
U['tikra_ulam_v190'] = ('v190/v191: לוח גג מעל חלל האולם, z 110.25–111.96 (x -125..-114, y -0.5..90.5) – הנחת מודל: אין מקור לגובה '
                        'תקרת האולם מבפנים. קריאה אחרת: אם התקרה בסדר שבמשנה (כיור, בית דלפא, תקרה, מעזיבה; מידות ד,ו) כמו בעלייה – '
                        'תקרת האולם מבפנים ב-107. הגג עצמו ב-112 (M166).')
sc['model_version'] = 'v191'
bpy.ops.wm.save_mainfile(filepath=outp)
print('saved v191', outp, 'moved', n)
