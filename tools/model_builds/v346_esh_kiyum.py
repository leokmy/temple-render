# v346 – סבב הענן 1.1.2027 12:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום עצם ושום קודקוד לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v346_esh_kiyum.py work/model.blend [--test] [--out X.blend]
#
# ממצא 158: גם על מערכת קיום האש (משנה יומא ד,ו; רמב"ם תמידין ומוספין ב,ד–ה) אין להבה נראית בצהריים.
#   הסיבה זהה לזו של v345: נפח האש הקטן (fire__volume_T104_kiyum, 2.2x2.1 אמות) חולק את החומר fire_volume_T104
#   עם המערכה הגדולה, וסף הרעש (Math.007 = 0.47) מכבה כמעט את כל הנפח הקטן.
#   התיקון: חומר נפרד (fire_volume_v346_kiyum, עותק), פליטה 162.5→400 וסף 0.47→0.36 – הערכים שעברו בעין ב-v345
#   (TP34u, TP05zr) על נפח בגודל דומה. המערכה הגדולה ואש המערכה השנייה לא נגעות. הרשת, הגובה והגבולות לא זזו.
#   עוצמת האש בתמונה – הנחת מודל חזותית, בלי מקור למידה. אין כאן ציטוט חדש.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
EMIS, THR = 400.0, 0.36
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v346test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v346' and not test: print('already v346'); sys.exit(0)
assert sc.get('model_version') == 'v345', sc.get('model_version')
def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     tuple(round(c, 5) for v in o.data.vertices for c in v.co) if o.type == 'MESH' and o.name.startswith('fire__volume') else 0)
            for o in D.objects}
s0 = snap()
k = D.objects['fire__volume_T104_kiyum']
base = D.materials['fire_volume_T104']
assert len(k.material_slots) == 1 and k.material_slots[0].material == base
N0 = base.node_tree.nodes
assert abs(N0['Math.026'].inputs[1].default_value - 162.5) < 1e-6 and abs(N0['Math.007'].inputs[0].default_value - 0.47) < 1e-6
m = base.copy(); m.name = 'fire_volume_v346_kiyum'
k.material_slots[0].material = m
m.node_tree.nodes['Math.026'].inputs[1].default_value = EMIS
m.node_tree.nodes['Math.007'].inputs[0].default_value = THR
assert D.objects['fire__volume_T104_gedolah'].material_slots[0].material == base
assert D.objects['fire__volume_T104_ketoret'].material_slots[0].material.name == 'fire_volume_v345_ketoret'
assert snap() == s0, 'עצם זז'
m['v346'] = 'אש מערכת קיום האש: חומר נפרד, פליטה 162.5→%g, סף 0.47→%g – נראית בצהריים; מראה בלבד' % (EMIS, THR)
k['v346'] = 'חומר נפרד fire_volume_v346_kiyum – מראה בלבד; הרשת, הגובה והגבולות לא זזו'
if not test: sc['model_version'] = 'v346'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v346 OK ->', outp)
