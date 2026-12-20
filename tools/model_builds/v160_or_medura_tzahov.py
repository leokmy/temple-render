# v160 – סבב הענן 20.12.2026 07:34. מראה בלבד (תאורה): שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v160_or_medura_tzahov.py work/model.blend [--test] [--out X.blend] [--color R,G,B]
#
# ממצא 38, המשך (אחרי v158–v159): הגוון הכללי בלשכת המדורה ורדרד-סלמון. גוון האור L_moked_medura היה (1.0, 0.5, 0.2) –
# כתום-אדמדם, ובחשיפה 1.4 על הכתלים הבהירים יוצא סלמון. אור מדורת עצים (כ-1900K) צהוב-כתום יותר.
# התיקון: גוון L_moked_medura → (1.0, 0.64, 0.32). העוצמה (210W) והמקום (z 18.2) כמו ב-v158. measure_guard: ≤400.
# מקור למקום כמו v153–v159: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); מידות א,ו ופירוש המשניות לרמב"ם שם.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
col = tuple(float(x) for x in args[args.index('--color') + 1].split(',')) if '--color' in args else (1.0, 0.64, 0.32)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v160' and not test: print('already v160'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v159', sc.get('model_version')
L = D.objects['L_moked_medura']
assert tuple(round(c, 3) for c in L.data.color) == (1.0, 0.5, 0.2), tuple(L.data.color)
L['v160_before'] = 'color (1.0, 0.5, 0.2)'
L.data.color = col
L['v160'] = 'ממצא 38: גוון אור המדורה צהוב-כתום יותר %s (היה 1.0,0.5,0.2) – פחות סלמון על הכתלים' % (col,)
if not test:
    sc['model_version'] = 'v160'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v160 ok', outp, col)
