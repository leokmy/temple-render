# v272 – סבב הענן 28.12.2026 01:35. מראה בלבד: שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v272_shulchan_zahav_ulam.py work/model.blend [--test] [--out X.blend]
#
# ממצא 109 (הבודק של v271): בפריים הרחב V271b שולחן הזהב שבאולם (shulchan_zahav_ulam_v69) נראה בז' חיוור כמעט כעץ.
#   "שני שלחנות היו באולם מבפנים על פתח הבית, אחד של שיש ואחד של זהב... ועל של זהב ביציאתו, שמעלין בקדש ולא מורידין"
#   (הלשון ממנחות יא,ז; וכן בשקלים ו,ד וברמב"ם בית הבחירה ג,טז, בשינויי נוסח – הערת הבודק 1).
#   איזה שולחן בצפון – הנחת מודל מ-v69; המקור אינו קובע (הערת הבודק 2).
#   הסיבה: החומר zahav_shulchan_ulam_v69b כמעט מראה (חספוס 0.04–0.10) עם גוון קצה לבן (Specular Tint לבן) – הוא משקף את
#   אבני האולם הבהירות כמעט כמו שהן, ולכן נראה בז'.
#   התיקון: עותק החומר בשם zahav_shulchan_ulam_v272: גוון קצה זהוב (F82), גוון בסיס משתנה מעט ברעש (כמו zahav_mrukka_v72),
#   כהה ורווי יותר (האור החזק באולם מבהיר את הזהב עד לבן-שמנת), וחספוס 0.06–0.14 – זהב מלוטש.
#   ניסיון ראשון (חספוס 0.12–0.24, גוון 0.80–0.96) יצא מט כעץ ב-A/B ונדחה. הגוון הוא הנחת מודל חזותית, אינו מידה ואין לו מקור.
#   החומר הישן נשמר (fake user). הקודקודים והמקום לא משתנים: assert. שולחן השיש (v271) לא נוגעים בו.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v272' and not test: print('already v272'); sys.exit(0)
assert sc.get('model_version') == 'v271', sc.get('model_version')

old = D.materials['zahav_shulchan_ulam_v69b']
ob = D.objects['shulchan_zahav_ulam_v69']
assert len(ob.material_slots) == 1 and ob.material_slots[0].material == old, ob.material_slots[:]
co0 = [tuple(v.co) for v in ob.data.vertices]; mw0 = [tuple(r) for r in ob.matrix_world]
sh = D.objects['shulchan_shayish_ulam_v69']; sh0 = [s.material.name for s in sh.material_slots]

mat = old.copy(); mat.name = 'zahav_shulchan_ulam_v272'
nt = mat.node_tree; N = nt.nodes
bsdf = N['Principled BSDF']
bsdf.inputs['Specular Tint'].default_value = (1.0, 0.80, 0.42, 1.0)   # קצה זהוב, לא לבן
rough = N['v129_rough']
rough.inputs['To Min'].default_value = 0.06
rough.inputs['To Max'].default_value = 0.14
noise = N['v129_shifshuf']
ramp = N.new('ShaderNodeValToRGB'); ramp.name = 'v272_gavan'
ramp.location = (bsdf.location.x - 300, bsdf.location.y + 200)
e0, e1 = ramp.color_ramp.elements
e0.position, e0.color = 0.30, (0.70, 0.43, 0.09, 1.0)
e1.position, e1.color = 0.70, (0.86, 0.58, 0.16, 1.0)
nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])

ob.material_slots[0].material = mat
ob['v272'] = 'חומר zahav_shulchan_ulam_v272 (קצה זהוב, גוון משתנה, חספוס 0.06–0.14; מראה בלבד, ממצא 109); הקודקודים לא זזו'
assert [tuple(v.co) for v in ob.data.vertices] == co0 and [tuple(r) for r in ob.matrix_world] == mw0
assert [s.material.name for s in sh.material_slots] == sh0
assert [m.name for m in ob.data.materials] == ['zahav_shulchan_ulam_v272'], [m.name for m in ob.data.materials]
old.use_fake_user = True   # לא מוחקים: החומר הישן נשמר בקובץ (ארכיון)
print('users of zahav_shulchan_ulam_v69b now:', old.users)

if not test:
    sc['model_version'] = 'v272'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v272 ok', outp)
