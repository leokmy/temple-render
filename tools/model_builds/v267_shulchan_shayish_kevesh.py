# v267 – סבב הענן 27.12.2026 19:34. מראה בלבד: שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v267_shulchan_shayish_kevesh.py work/model.blend [--test] [--out X.blend]
#
# המשך ממצא 86 (v264–v265): החומר הישן marble_tavla_v55 (Principled אחיד, בלי מרקם – "לבן כנייר" בתקריב) נשאר רק על
#   shulchan_shayish_maarav_kevesh – שולחן השיש שבמערב הכבש, "על של שיש היו נותנים את האברים" (שקלים ו,ד;
#   רמב"ם בית הבחירה ב,טו – נבדקו מול data/texts). הוא מקבל את החומר marble_tavla_moked_v264 (שנהב חם, עורקים דקים, שוליים שחוקים).
#   archv60_shulchan_shayish_maarav_kevesh (ארכיון, hide_render) – לא נוגעים בו.
# גוון השיש והעורקים – הנחת מודל חזותית (אין להם מקור, ואינם מידה). הקודקודים והגבולות לא משתנים: assert.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v267' and not test: print('already v267'); sys.exit(0)
assert sc.get('model_version') == 'v266', sc.get('model_version')
mat = D.materials['marble_tavla_moked_v264']

ob = D.objects['shulchan_shayish_maarav_kevesh']
assert len(ob.material_slots) == 1 and ob.material_slots[0].material.name == 'marble_tavla_v55', ob.material_slots[:]
assert not ob.modifiers
co0 = [tuple(v.co) for v in ob.data.vertices]; mw0 = [tuple(r) for r in ob.matrix_world]
ob.material_slots[0].material = mat
ob['v267'] = 'חומר marble_tavla_moked_v264 (מראה בלבד, המשך ממצא 86); הקודקודים לא זזו'
assert [tuple(v.co) for v in ob.data.vertices] == co0 and [tuple(r) for r in ob.matrix_world] == mw0
print('users of marble_tavla_v55 now:', D.materials['marble_tavla_v55'].users)

if not test:
    sc['model_version'] = 'v267'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v267 ok', outp)
