# v345 – סבב הענן 1.1.2027 11:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום עצם ושום קודקוד לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v345_esh_maaracha_shniya.py work/model.blend [--test] [--out X.blend]
#
# ממצא "אש ב-TP34/TP05": בצהריים האש על המערכה השנייה (של קטורת; תמיד ב,ה; רמב"ם תמידין ומוספין ב,ה) כמעט לא נראית –
#   רק גזרים בלי להבה. הסיבה: נפח האש הקטן (fire__volume_T104_ketoret, 2.6x3 אמות) חולק את החומר fire_volume_T104 עם המערכה הגדולה,
#   וסף הרעש (Math.007 = 0.47) מכבה כמעט את כל הנפח הקטן; אור השמש מכסה את הפליטה שנשארת.
#   התיקון: חומר נפרד לאש המערכה השנייה (fire_volume_v345_ketoret, עותק), פליטה 162.5→400 וסף 0.47→0.36.
#   המערכה הגדולה ומערכת קיום האש לא נגעות. גובה האש וגבולותיה (model_measure) לא השתנו – הרשת לא זזה.
#   A/B מקומי (tools/model_builds/ab_v345_esh_ketoret_nisayon.py, ממקום TP34, 50 מ"מ, 480x320/48):
#     אור נקודתי 250 W לבד – אין הבדל בצהריים (לא נוסף); 325/0.40 – לשונות מעטות בצד אחד; נבחר 400/0.36 – אש קטנה על כל המערכה.
#   עוצמת האש בתמונה – הנחת מודל חזותית, בלי מקור למידה. אין כאן ציטוט חדש.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
EMIS, THR = 400.0, 0.36
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v345test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v345' and not test: print('already v345'); sys.exit(0)
assert sc.get('model_version') == 'v344', sc.get('model_version')
def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     tuple(round(c, 5) for v in o.data.vertices for c in v.co) if o.type == 'MESH' and o.name.startswith('fire__volume') else 0)
            for o in D.objects}
s0 = snap()
k = D.objects['fire__volume_T104_ketoret']
base = D.materials['fire_volume_T104']
assert len(k.material_slots) == 1 and k.material_slots[0].material == base
N0 = base.node_tree.nodes
assert abs(N0['Math.026'].inputs[1].default_value - 162.5) < 1e-6 and abs(N0['Math.007'].inputs[0].default_value - 0.47) < 1e-6
m = base.copy(); m.name = 'fire_volume_v345_ketoret'
k.material_slots[0].material = m
m.node_tree.nodes['Math.026'].inputs[1].default_value = EMIS
m.node_tree.nodes['Math.007'].inputs[0].default_value = THR
for n in ('fire__volume_T104_gedolah', 'fire__volume_T104_kiyum'):
    assert D.objects[n].material_slots[0].material == base
assert snap() == s0, 'עצם זז'
m['v345'] = 'אש המערכה השנייה (קטורת): חומר נפרד, פליטה 162.5→%g, סף 0.47→%g – נראית בצהריים; מראה בלבד' % (EMIS, THR)
k['v345'] = 'חומר נפרד fire_volume_v345_ketoret – מראה בלבד; הרשת, הגובה והגבולות לא זזו'
if not test: sc['model_version'] = 'v345'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v345 OK ->', outp)
