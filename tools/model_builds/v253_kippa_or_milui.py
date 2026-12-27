# v253 – סבב הענן 27.12.2026 05:34. מראה בלבד, בלי מידה חדשה ובלי שינוי מידה, בלי גאומטריה.
# ממצא 90 (חלק א): מן האולם של בית המוקד חלל הכיפה (v251, "בית המוקד כפה" – תמיד א,א; מידות א,ח) נראה כחצי עיגול שחור,
#   ולא כקמרון. הסיבה: אור המילוי L_moked_darom_v246 (z 33) והאור באולם (z 25) נחסמים בקורת כותל העזרה ובלוח התקרה,
#   ואל קליפת הכיפה (z 40–48) מגיע כמעט רק אור עקיף.
#   התיקון: אור מילוי חלש וחם, משטחי, בבסיס הכיפה (z 39.6), פונה מעלה – כמו L_moked_darom_v246 ו-L_moked_haulam_v171 (מראה בלבד).
#   האור אינו נראה למצלמה ובהשתקפויות (visible_camera/visible_glossy כבויים), רק מאיר את הקליפה מבפנים.
#   חלק ב של ממצא 90 (קמרון לכל האולם, לפי ברטנורא) נשאר פתוח.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v253_kippa_or_milui.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
from mathutils import Vector as V
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v253' and not test: print('already v253'); sys.exit(0)
assert sc.get('model_version') == 'v252', sc.get('model_version')
assert 'L_moked_kippa_v253' not in bpy.data.objects
CX, CY = -170.0, 115.0
L = bpy.data.lights.new('L_moked_kippa_v253', 'AREA'); L.energy = 220.0; L.shape = 'DISK'; L.size = 9.0; L.color = (1.0, 0.82, 0.62)
lo = bpy.data.objects.new('L_moked_kippa_v253', L); sc.collection.objects.link(lo)
lo.location = (CX, CY, 39.6); lo.rotation_euler = (3.14159265, 0.0, 0.0)  # אור משטחי פונה מטה כברירת מחדל; מסובב לפנות מעלה
lo.visible_camera = False; lo.visible_glossy = False
lo['v253'] = 'ממצא 90 (חלק א): אור מילוי חלש בבסיס הכיפה של בית המוקד, פונה מעלה, כדי שהכיפה תיראה כקמרון מבפנים (מראה בלבד, כמו L_moked_darom_v246)'
bpy.context.view_layer.update()
assert (lo.matrix_world.to_quaternion() @ V((0, 0, -1))).z > 0.99, 'light must face up'
# האור בתוך חלל הכיפה: מעליו הכיפה (z 40–48), לא לוח תקרה
dg = bpy.context.evaluated_depsgraph_get()
h = sc.ray_cast(dg, V((CX, CY, 39.7)), V((0, 0, 1)))
assert h[0] and 47.0 <= h[1].z <= 48.5 and h[4].name == 'moked__m_ffffff_0.00_0.60_tex', (h[0] and h[4].name, h[0] and tuple(h[1]))
if not test:
    sc['model_version'] = 'v253'
    sc['v253_note'] = 'appearance only: dim warm disk fill light (220 W, d 9) at the dome base of beit hamoked facing up, invisible to camera/glossy, so the dome reads as a vault from the hall (finding 90 part a). No geometry, no measure changed.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v253' if not test else 'test', outp)
