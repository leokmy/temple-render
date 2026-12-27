# v271 – סבב הענן 28.12.2026 00:35. מראה בלבד: שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v271_shulchan_shayish_ulam.py work/model.blend [--test] [--out X.blend]
#
# המשך ממצא 86 (v264–v268): החומר shayish_shulchan_ulam_v69 הוא Principled אחיד, בלי מרקם ("לבן כנייר" בתקריב).
#   החומר שמור לשולחן השיש שבאולם (shulchan_shayish_ulam_v69). "שני שלחנות היו באולם מבפנים על פתח הבית, אחד של שיש ואחד של זהב.
#   על של שיש נותנים לחם הפנים בכניסתו" (מנחות יא,ז; וכן שקלים ו,ד; רמב"ם בית הבחירה ג,טז – נבדקו מול data/texts). השולחן מקבל עותק של החומר marble_tavla_moked_v264 בשם shayish_shulchan_ulam_v271, כמו שאר שולחנות השיש (v267, v268).
#   שולחן הזהב שלצידו (shulchan_zahav_ulam_v69, zahav_shulchan_ulam_v69b) – לא נוגעים בו.
# גוון השיש והעורקים הם הנחת מודל חזותית: אין להם מקור, והם אינם מידה. הקודקודים והמקום לא משתנים: assert.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v271' and not test: print('already v271'); sys.exit(0)
assert sc.get('model_version') == 'v270', sc.get('model_version')
mat = D.materials['marble_tavla_moked_v264'].copy()   # עותק בשם שיש, כדי ש-measure_guard T-844 יזהה "של שיש"
mat.name = 'shayish_shulchan_ulam_v271'
old = D.materials['shayish_shulchan_ulam_v69']

ob = D.objects['shulchan_shayish_ulam_v69']
assert len(ob.material_slots) == 1 and ob.material_slots[0].material == old, ob.material_slots[:]
assert not ob.modifiers
co0 = [tuple(v.co) for v in ob.data.vertices]; mw0 = [tuple(r) for r in ob.matrix_world]
gz = D.objects['shulchan_zahav_ulam_v69']; gz0 = [s.material.name for s in gz.material_slots]
ob.material_slots[0].material = mat
ob['v271'] = 'חומר shayish_shulchan_ulam_v271 (עותק marble_tavla_moked_v264 ; מראה בלבד, המשך ממצא 86); הקודקודים לא זזו'
assert [tuple(v.co) for v in ob.data.vertices] == co0 and [tuple(r) for r in ob.matrix_world] == mw0
assert [s.material.name for s in gz.material_slots] == gz0
assert [m.name for m in ob.data.materials] == ['shayish_shulchan_ulam_v271'], [m.name for m in ob.data.materials]
old.use_fake_user = True   # לא מוחקים: החומר הישן נשמר בקובץ (ארכיון)
print('users of shayish_shulchan_ulam_v69 now:', old.users)

if not test:
    sc['model_version'] = 'v271'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v271 ok', outp)
