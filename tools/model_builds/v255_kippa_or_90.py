# v255 – סבב הענן 27.12.2026 07:35. מראה בלבד, בלי מידה חדשה ובלי שינוי מידה, בלי גאומטריה.
# ממצא 93 (חלק הבהירות): A/B מקומי על פנורמת TP35r (2048x1024, 16 דגימות, אותה מצלמה):
#   אור המילוי L_moked_kippa_v253 ב-150 ואט – ממוצע הזנית (חלל הכיפה) 68/49/32; כבוי – 37/23/11; האולם 127/92/59 בשניהם.
#   כלומר האור הזה לבדו קובע את בהירות הכיפה (ה-"‎+10%" שנמדד ב-V254a לא נבע ממנו). ב-150 הכיפה אחידה ושטוחה מעט;
#   כבוי – חלל שחור (ממצא 90). התיקון: 150 -> 90 ואט, אותו גוון חם. הכיפה תיראה כקמרון אבן בצל, כהה מן הכתלים
#   המוארים באור המדורה ("בית המוקד כפה" – תמיד א,א; מידות א,ח).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v255_kippa_or_90.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v255' and not test: print('already v255'); sys.exit(0)
assert sc.get('model_version') == 'v254', sc.get('model_version')
lo = bpy.data.objects['L_moked_kippa_v253']; L = lo.data
assert abs(L.energy - 150.0) < 1e-3, L.energy
L.energy = 90.0
lo['v255'] = 'ממצא 93: אור המילוי שבבסיס הכיפה הוחלש מ-150 ל-90 ואט אחרי A/B מקומי, כדי שהכיפה תיראה כקמרון אבן בצל (מראה בלבד)'
assert not lo.visible_camera and not lo.visible_glossy
if not test:
    sc['model_version'] = 'v255'
    sc['v255_note'] = 'appearance only: dome fill light L_moked_kippa_v253 dimmed 150->90 W after local A/B (finding 93). No geometry, no measure changed.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v255' if not test else 'test', outp)
