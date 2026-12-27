# v266 – סבב הענן 27.12.2026 18:35. מראה בלבד: שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v266_yesod_bump.py work/model.blend [--test] [--bump X] [--trowel X] [--out X.blend]
#
# ממצא 99 (ענן 27.12 17:35, V265b): דופן המזבח והיסוד נראות בתקריב 1280x720 כנייר מקומט – בליטה חזקה בקנה גדול.
# בדיקה ב-bpy: בחומר altar_lime_plaster (17 משתמשים: המזבח, היסוד, הכבש הקטן) שלוש שכבות בליטה בשרשרת:
# Bump (מן Image Texture.001, מיפוי 0.5 – קנה של כשתי אמות) Strength 0.4, ‏v93_avanim_bump ‏0.15, ‏v102_sid_trowel_bump ‏0.2 (Noise 9).
# השכבה הראשונה היא ה"קמטים": תבליט תמונה גדול וחזק מול שמש בוקר משופעת.
# התיקון: Bump 0.4 -> ‏BUMP (ברירת מחדל 0.12, אחרי A/B מקומי), ‏v102_sid_trowel_bump 0.2 -> ‏TROWEL (ברירת מחדל 0.12).
# תבליט אבני השדה (v93, "אבנים שלמות", מידות ג,ד; דברים כז,ו) נשאר כמו שהוא – בלי מישקי גזית.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
BUMP = float(args[args.index('--bump') + 1]) if '--bump' in args else 0.12
TROWEL = float(args[args.index('--trowel') + 1]) if '--trowel' in args else 0.12
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v266' and not test: print('already v266'); sys.exit(0)
assert sc.get('model_version') == 'v265', sc.get('model_version')

m = D.materials['altar_lime_plaster']
nt = m.node_tree.nodes
b = nt['Bump']; t = nt['v102_sid_trowel_bump']; a = nt['v93_avanim_bump']
assert b.type == 'BUMP' and t.type == 'BUMP' and a.type == 'BUMP'
assert round(b.inputs['Strength'].default_value, 3) == 0.4, b.inputs['Strength'].default_value
assert round(t.inputs['Strength'].default_value, 3) == 0.2, t.inputs['Strength'].default_value
assert round(a.inputs['Strength'].default_value, 3) == 0.15
b.inputs['Strength'].default_value = BUMP
t.inputs['Strength'].default_value = TROWEL
m['v266'] = 'ממצא 99: Bump (תבליט התמונה, קנה גדול) 0.4 -> %.3g; ‏v102_sid_trowel_bump 0.2 -> %.3g; ‏v93 (אבנים שלמות) ללא שינוי; מראה בלבד' % (BUMP, TROWEL)

if not test:
    sc['model_version'] = 'v266'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v266 ok', outp, BUMP, TROWEL)
