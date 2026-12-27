# v254 – סבב הענן 27.12.2026 06:36. מראה בלבד, בלי מידה חדשה ובלי שינוי מידה, בלי גאומטריה.
# ממצא 93: ב-TP35q וב-V253a (ריצה 52051789964) חלל כיפת בית המוקד ("בית המוקד כפה" – תמיד א,א; מידות א,ח)
#   מואר מעט יותר מן האולם, ובגוון אפרפר לעומת הכתלים החמים. הסיבה: אור המילוי L_moked_kippa_v253 (220 ואט) קר וחזק מדי.
#   התיקון: העוצמה 220 -> 150 ואט, והגוון חם יותר (1.0, 0.82, 0.62) -> (1.0, 0.74, 0.50). שאר התכונות כמקודם.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v254_kippa_or_cham.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v254' and not test: print('already v254'); sys.exit(0)
assert sc.get('model_version') == 'v253', sc.get('model_version')
lo = bpy.data.objects['L_moked_kippa_v253']; L = lo.data
assert abs(L.energy - 220.0) < 1e-3, L.energy
L.energy = 150.0; L.color = (1.0, 0.74, 0.50)
lo['v254'] = 'ממצא 93: אור המילוי שבבסיס הכיפה הוחלש ל-150 ואט וחומם, כדי שהכיפה לא תיראה בהירה ואפרפרה מן האולם (מראה בלבד)'
assert not lo.visible_camera and not lo.visible_glossy
if not test:
    sc['model_version'] = 'v254'
    sc['v254_note'] = 'appearance only: dome fill light L_moked_kippa_v253 dimmed 220->150 W and warmed (finding 93). No geometry, no measure changed.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v254' if not test else 'test', outp)
