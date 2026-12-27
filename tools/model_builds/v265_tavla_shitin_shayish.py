# v265 – סבב הענן 27.12.2026 17:35. מראה בלבד: שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v265_tavla_shitin_shayish.py work/model.blend [--test] [--out X.blend]
#
# המשך ממצא 86 (v264): החומר הישן marble_tavla_v55 (Principled אחיד 0.9, בלי מרקם) נשאר על שתי טבלאות שיש נוספות:
#   tavla_shayish – טבלת השיתין בקרן המערבית-דרומית של המזבח (מידות ג,ג; רמב"ם בית הבחירה ב,יב; M145),
#   tavla_open_v57_slab – הטבלה של בית המוקד במצב "פתוח" (מוצגת רק בשוט; אותה טבלה כמו moked_tavla_maftechot).
# התיקון: שתיהן מקבלות את החומר marble_tavla_moked_v264 (שיש שנהב חם, עורקים דקים, שוליים שחוקים) ו-Bevel 0.008.
# שולחנות השיש שבמערב הכבש (shulchan_shayish_maarav_kevesh, archv60_…) נשארים בחומר הישן – רהיט אחר, לסבב נפרד.
# גוון השיש והעורקים – הנחת מודל חזותית (אין להם מקור, ואינם מידה). הגבולות לא משתנים: assert.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v265' and not test: print('already v265'); sys.exit(0)
assert sc.get('model_version') == 'v264', sc.get('model_version')
mat = D.materials['marble_tavla_moked_v264']


def bbox(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg); m = e.to_mesh()
    vs = [o.matrix_world @ v.co for v in m.vertices]
    r = [min(v[i] for v in vs) for i in range(3)] + [max(v[i] for v in vs) for i in range(3)]
    e.to_mesh_clear(); return r


for name in ('tavla_shayish', 'tavla_open_v57_slab'):
    ob = D.objects[name]
    assert len(ob.data.polygons) == 6 and len(ob.material_slots) == 1, name
    assert ob.material_slots[0].material.name == 'marble_tavla_v55' and not ob.modifiers, name
    b0 = bbox(ob); co0 = [tuple(v.co) for v in ob.data.vertices]
    ob.material_slots[0].material = mat
    bv = ob.modifiers.new('v265_bevel', 'BEVEL'); bv.width = 0.008; bv.segments = 3; bv.limit_method = 'ANGLE'
    for p in ob.data.polygons: p.use_smooth = False
    ob['v265'] = 'חומר marble_tavla_moked_v264 ו-Bevel 0.008 (מראה בלבד, המשך ממצא 86); הקודקודים והגבולות לא זזו'
    b1 = bbox(ob)
    assert [tuple(v.co) for v in ob.data.vertices] == co0
    # הטבלה הפתוחה מוטה: ה-Bevel מעגל את הקצה והתיבה המוערכת מצטמקת מעט (עד 0.003) – לא יוצאת מן המקורית
    assert all(b1[i] >= b0[i] - 1e-4 and b1[i + 3] <= b0[i + 3] + 1e-4 for i in range(3)), (name, b0, b1)
    assert all(abs(a - b) < 3e-3 for a, b in zip(b0, b1)), (name, b0, b1)
    print(name, 'bbox', [round(x, 3) for x in b1])

if not test:
    sc['model_version'] = 'v265'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v265 ok', outp)
