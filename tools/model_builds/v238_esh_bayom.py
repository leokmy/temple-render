# v238 – סבב הענן 25.12.2026 05:35. מראה בלבד: עוצמת אור האש שעל המזבח (L_altar_fire) ביום. שום עצם, מידה או חומר אינם משתנים.
# הממצא (ממצא 77, A/B מקומי בסבב 25.12 03:35): בשוטי צהריים הגזרים נראים חומים-חמים גם באלבדו 0.007 ובלי פליטה.
# הסיבה: L_altar_fire הוא אור נקודה כתום (1.0, 0.5, 0.16) של 6000 ואט (דרייבר הבהוב), כ-2.6 אמות מעל הגזרים, בכל שעות היום.
#   ב-Cycles ההארה שלו על הגזרים כ-P/(4π²r²) ≈ 25 – בערך פי 7 מן השמש בצהריים (4.8 x sin47° ≈ 3.5). כלומר בצהריים
#   האש מאירה את המערכה יותר מן השמש, וזה מה שצובע את העץ ואת סביבתו בחום. באמת, אור של מדורה ביום חלש בהרבה מאור השמש.
# התיקון: לביטוי הדרייבר של העוצמה נוסף משתנה sun (עוצמת השמש בפריים), והעוצמה מוכפלת ב-1/(1+K x max(0, sun-1.6)).
#   בשקיעה (sun 1.48) ובלילה (0) – אין שינוי; בזריחה (2.95), בבוקר (3.88) ובצהריים (4.8) – האור נחלש. K נבחר ב-A/B מקומי.
#   הלהבות (fire__volume) ולהט הגחלים (Emission בחומר) לא השתנו, ולכן האש עדיין נראית ביום. L_kiyum_fire ו-L_laila_maaracha לא השתנו.
# מקור: "אש תמיד תוקד על המזבח" (ויקרא ו,ו; רמב"ם תמידין ומוספין ב,א) – האש בוערת גם ביום; המערכות, מקומן וצורתן לא השתנו.
#   עוצמת האור – החלטת עיצוב (מראה בלבד).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v238_esh_bayom.py work/model.blend [--test] [--k 3] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
K = float(args[args.index('--k') + 1]) if '--k' in args else 3.0
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v238' and not test: print('already v238'); sys.exit(0)
assert sc.get('model_version') == 'v237', sc.get('model_version')
o = bpy.data.objects['L_altar_fire']; sun = bpy.data.objects['sun']
assert sun.data.type == 'SUN'
fc = [d for d in o.data.animation_data.drivers if d.data_path == 'energy'][0]
OLD = '6000*(1+0.18*sin(frame*1.7)+0.09*sin(frame*4.3+1.1))'
assert fc.driver.expression == OLD, fc.driver.expression
v = fc.driver.variables.new(); v.name = 'sun'; v.type = 'SINGLE_PROP'
v.targets[0].id_type = 'LIGHT'; v.targets[0].id = sun.data; v.targets[0].data_path = 'energy'
fc.driver.expression = OLD + '/(1+%.3f*max(0,sun-1.6))' % K
loc0 = tuple(o.matrix_world.translation); col0 = tuple(o.data.color)
res = {}
for fr in (1, 961, 8641, 10801, 13700):
    sc.frame_set(fr); res[fr] = round(o.data.energy, 1)
print('energy by frame', res)
assert abs(res[13700] - 4916.4) < 2 and abs(res[1] - 6653.7) < 2, res   # שקיעה ולילה – בלי שינוי
assert tuple(o.matrix_world.translation) == loc0 and tuple(o.data.color) == col0
o['v238'] = 'אור האש ביום נחלש לפי עוצמת השמש: x1/(1+%.2f x max(0,sun-1.6)); בשקיעה ובלילה בלי שינוי (מראה בלבד; ממצא 77)' % K
if not test:
    sc['model_version'] = 'v238'
    sc['v238_note'] = 'L_altar_fire energy driver divided by (1+%.3f*max(0,sun_energy-1.6)): noon %.0f W instead of ~6900; sunset/night unchanged. Look only; no object, measure or material changed.' % (K, res[10801])
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v238', outp)
