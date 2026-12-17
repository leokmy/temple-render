# v131 – סבב הענן, 17.12.2026 12:35. מראה בלבד; שום קודקוד של המודל לא זז ושום מידה לא שונתה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v131_ashkolot_zayit2.py work/model.blend [--test] [--core 0.70 --dens 0.09]
#
# ממצא 27, המשך v130 (TP20m): בין האשכולות נראות פאות שטוחות של הליבה, ונגד האור הצמרות כהות.
# התיקון: רק ערכי המודיפייר v130_ashkolot (קבוצת הצמתים v130_ashkolot_zayit) – ליבה קטנה יותר (CORE)
#   ויותר אשכולות על פני הגוש (DENS). תיבת הצמרת לא גדלה (האשכולות עדיין נוגעים בפני הגוש המקורי מבפנים).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
opt = lambda k, d: float(args[args.index(k) + 1]) if k in args else d
CORE, DENS = opt('--core', 0.70), opt('--dens', 0.09)
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v131' and not test: print('already v131'); sys.exit(0)
assert sc.get('model_version') == 'v130', sc.get('model_version')
g = bpy.data.node_groups['v130_ashkolot_zayit']
sca = next(n for n in g.nodes if n.bl_idname == 'GeometryNodeScaleElements')
dis = next(n for n in g.nodes if n.bl_idname == 'GeometryNodeDistributePointsOnFaces')
print('before core', sca.inputs['Scale'].default_value, 'dens', dis.inputs['Density'].default_value)
sca.inputs['Scale'].default_value = CORE
dis.inputs['Density'].default_value = DENS
o = bpy.data.objects['city_zayit_tzameret_v97']
dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg)
print('core', CORE, 'dens', DENS, 'faces after', len(ev.data.polygons))
if not test:
    sc['model_version'] = 'v131'
bpy.ops.wm.save_mainfile(filepath=f)
print('v131 ok', sc.get('model_version'))
