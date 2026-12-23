# v206 – סבב הענן 23.12.2026 18:34. לא הוחל על המודל: shot_audit סעיף 4 ("כבש משופע בלי מדרגות") מונה את רצפת החלון כפאה עולה שנייה – BAD; בקשה בלוח (data/board.md). A/B מקומי עבר בעין, measure_guard 451/451. הרבובה במערב הכבש, כרמב"ם. בלי שינוי מידה קיימת: תיבת הכבש (רוחב, אורך, גובה) לא משתנה.
# המקור: "ורבובה היתה לו במערבו, ששם היו נותנים פסולי חטאת העוף" (משנה מידות ג,ג); "וחלון היתה במערבו של כבש אמה על אמה
#   ורבובה היתה נקראת" (רמב"ם בית הבחירה ב,יד; פירוש המשניות מידות ג,ג – "בכבש עצמו גומא", מן התוספתא).
#   אינה מפולשת: "לא שהיה חלול שיהיה נקוב והולך עד מעבר השני של הכבש" (תוספות יום טוב מידות ג,ג).
#   הדעות האחרות (הראב"ד – "החלון לבד והרבובה לבד"; לפי בועז בראש הכבש; רש"י פסחים לד,א – גומא ברצפה) – בפרק המחלוקות של TP06.
# הכרעות מודל (אין במקור): מקום החלון לאורך הדופן – y 4.0–5.0 (בין שולחנות מערב הכבש, y ‎-2.4..3, לבין הכבש הקטן ליסוד,
#   שמתחיל ב-y 6.39 ומכסה את הדופן); תחתית החלון אמה מעל רצפת העזרה (z 17–18), בגובה יד; עומק אמה אחת לתוך הכבש.
#   נרשם ב-data/measures.json כ-M180 (הוספה בלבד).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v206_revuva.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v206' and not test: print('already v206'); sys.exit(0)
assert sc.get('model_version') == 'v205', sc.get('model_version')
from mathutils import Vector
k = bpy.data.objects['kevesh__m_ffffff_0.00_1.00_tex']
def bbox(o):
    b = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(v[i] for v in b) for i in range(3)], [max(v[i] for v in b) for i in range(3)]
mn0, mx0 = bbox(k)
assert abs(mn0[0] + 79) < 1e-3, mn0  # הדופן המערבית ב-x ‎-79
X0, Y0, Y1, Z0, Z1, DEPTH = -79.0, 4.0, 5.0, 17.0, 18.0, 1.0
# החותך: תיבה מ-x ‎-79.5 (מחוץ לדופן) עד ‎-78 (אמה פנימה)
bpy.ops.mesh.primitive_cube_add(size=1, location=(X0 + (DEPTH - 0.5) / 2, (Y0 + Y1) / 2, (Z0 + Z1) / 2))
c = bpy.context.active_object; c.name = 'v206_revuva_cutter'
c.scale = (DEPTH + 0.5, Y1 - Y0, Z1 - Z0)
bpy.context.view_layer.update()
mod = k.modifiers.new('v206_revuva', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = c; mod.solver = 'EXACT'
bpy.context.view_layer.objects.active = k
for o in bpy.context.selected_objects: o.select_set(False)
k.select_set(True)
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.data.objects.remove(c, do_unlink=True)
mn1, mx1 = bbox(k)
assert all(abs(a - b) < 1e-4 for a, b in zip(mn0 + mx0, mn1 + mx1)), (mn0, mx0, mn1, mx1)
# בדיקה: קרן מן המערב בגובה 17.5 נכנסת אמה לתוך הכבש, ומחוץ לחלון פוגעת בדופן
dg = bpy.context.evaluated_depsgraph_get()
hit, loc, *_ = sc.ray_cast(dg, Vector((-78.95 - 3, 4.5, 17.5)), Vector((1, 0, 0)))
assert hit and abs(loc.x - (X0 + DEPTH)) < 0.02, loc
hit2, loc2, *_ = sc.ray_cast(dg, Vector((-78.95 - 3, 5.5, 17.5)), Vector((1, 0, 0)))
assert hit2 and abs(loc2.x - X0) < 0.02, loc2
k['v206'] = 'רבובה: חלון אמה על אמה בדופן המערבית, y 4–5, z 17–18, עומק אמה (רמב"ם בית הבחירה ב,יד; מקום – הכרעת מודל, M180)'
if not test:
    sc['model_version'] = 'v206'
    sc['v206_note'] = 'Revuva: 1x1 amah window in the west face of the kevesh, not through (Rambam BH 2,14; TYT Middot 3,3). Position = model decision (M180).'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v206', outp)
