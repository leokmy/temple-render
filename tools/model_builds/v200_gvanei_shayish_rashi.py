# v200 – סבב הענן 22.12.2026 15:35. מראה בלבד: שום קודקוד, מידה, מקום או שם עצם לא השתנו – רק צמתים בחומר bayit_marble_white
#   (כותלי הבית, האולם, התאים והגגות), ומחרוזת תיעוד אחת.
# 1. גווני השיש לפי רש"י (הבא בתור מסבב 14:35): בבלי סוכה נא,ב ובבא בתרא ד,א – בנין הורדוס "באבני שישא ומרמרא"
#    (ואיכא דאמרי: "באבני כוחלא שישא ומרמרא"), "אפיק שפה ועייל שפה ... דמיתחזי כאדותא דימא" (סוכה נא,ב).
#    ("דמיתחזי כאדותא דימא" – לשון סוכה; בבבא בתרא "דמיחזי כי אידוותא דימא"; סדר "כוחלא שישא" – בבא בתרא, בסוכה "שישא כוחלא".)
#    רש"י (סוכה נא,ב): שישא – "שייש צבוע לא לבן ולא שחור אלא כעין ירוק", מרמרא – "שייש לבן", "כגלי הים שהאבנים משונים במראיהן זו מזו".
#    רש"י מדבר על אבן מול אבן; החילוף לפי נדבכים הוא פירוש שלנו (בדומה ל"אפיק שפה ועייל שפה" – "שורה של אבנים נכנסה ושורה יוצאה", שלא מומש). לשתי הדעות יש שם ירוק ולבן, ולכן הנדבכים
#    מתחלפים: נדבך לבן (מרמרא) ונדבך בגוון ירקרק-אפרפר עדין (שישא). זה מראה בלבד; אין זו מידה, והרמב"ם אינו פוסק בגוון.
#    לא נוסף כחול (כוחלא) – הוא רק ב"איכא דאמרי", והכוחלא כבר משמשת בחומר מ-v37 כפסים דקים במקום הזהב.
#    המימוש: מספר הנדבך כבר מחושב בחומר (Math.006 = floor((z-0.06)/2), Math.007 = mod 2). Mix חדש (MULTIPLY) בין Mix.003
#    ל-Mix.004: בנדבך האי-זוגי הצבע מוכפל בגוון TINT. Mix.004 (קווי המישק) נשאר אחרון.
# 2. תיעוד: ב-source של gold_ulam_chazit_v79 "קורה מצוירת" היא לשון הברטנורא, לא הרמב"ם (הערת בודק v199) – מחודד, בלשון המקורות
#    כפי שאומתה בבדיקה (data/checker_2026-12-22_v200_gvanei_shayish.md, הטיוטה הראשונה עוכבה על ייחוס).
#    הנוסח הקודם נשמר כ-source_v199_orig.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v200_gvanei_shayish_rashi.py work/model.blend [--test] [--out X.blend]
#        [--tint 0.86,0.94,0.88]   (בדיקת בודק v200: 0.90,0.96,0.92 כמעט לבן; רש"י "לא לבן ... אלא כעין ירוק")
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
TINT = tuple(float(x) for x in (args[args.index('--tint') + 1] if '--tint' in args else '0.86,0.94,0.88').split(','))
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v200' and not test: print('already v200'); sys.exit(0)
assert sc.get('model_version') == 'v199', sc.get('model_version')

m = bpy.data.materials['bayit_marble_white']
nt = m.node_tree; N = nt.nodes
par, m3, m4 = N['Math.007'], N['Mix.003'], N['Mix.004']
assert par.operation == 'FLOORED_MODULO' and abs(par.inputs[1].default_value - 2.0) < 1e-6
assert N['Math.006'].operation == 'FLOOR'
lk = [l for l in nt.links if l.to_node == m4 and l.to_socket.identifier == m4.inputs[6].identifier]
assert len(lk) == 1 and lk[0].from_node == m3, [(l.from_node.name, l.to_socket.identifier) for l in nt.links if l.to_node == m4]
t = N.new('ShaderNodeMix'); t.name = t.label = 'v200_shisha_marmara'
t.data_type = 'RGBA'; t.blend_type = 'MULTIPLY'; t.location = (m3.location.x + 180, m3.location.y - 180)
t.inputs[7].default_value = (TINT[0], TINT[1], TINT[2], 1.0)      # B
nt.links.remove(lk[0])
nt.links.new(m3.outputs[2], t.inputs[6])                          # A <- Mix.003 Result
nt.links.new(par.outputs[0], t.inputs[0])                         # Factor <- זוגיות הנדבך
nt.links.new(t.outputs[2], m4.inputs[6])                          # -> Mix.004 A
m['v200'] = ('נדבכים מתחלפים: מרמרא לבן ושישא ירקרק (רש"י סוכה נא,ב; סוכה נא,ב "כאדותא דימא"; חילוף לפי נדבכים – פירוש הפרויקט); גוון %.2f,%.2f,%.2f; מראה בלבד'
             % TINT)

if not test:
    g = bpy.data.materials['gold_ulam_chazit_v79']
    old = g['source']
    OLD = 'ולברטנורא חלק מן התקרה, קורה מצוירת;'
    NEW = ('ולברטנורא חלק מן התקרה (ברטנורא מידות ד,ו: "הקורה התחתונה של תקרה... טוחה בזהב ומצירת ציורים נאים"; '
           'לרמב"ם – בית הבחירה ד,ג: "הכיור שבתקרה", ובפירוש המשניות (מידות ד,ו): "פיתוח... בסיד ובאבנים", בלי זהב);')
    assert old.startswith('v199') and OLD in old, old
    g['source_v199_orig'] = old
    g['source'] = 'v200' + old[len('v199'):].replace(OLD, NEW).replace(
        'source_v198_orig.', 'source_v198_orig, source_v199_orig.')
    sc['model_version'] = 'v200'

TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v200', outp, TINT)
