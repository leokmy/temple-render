# v184 – סבב הענן 21.12.2026 07:35. מראה בלבד: שום מידה ושום קודקוד לא השתנו – רק שני ערכים ב-Principled BSDF של החומר bayit_marble_white
#   (כותלי הבית, האולם, התאים והגגות שלהם).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v184_shayish_bayit_mat.py work/model.blend [--test] [--out X.blend]
#        [--rough 0.18] [--coat 0.25]
#
# ממצא בעין (TP30 על v183, ריצה 50729925503): החלק העליון של כותל הבית המערבי מכחיל ונראה כזכוכית.
#   הסיבה: חספוס 0.18 וציפוי (Coat) 0.25 – כמעט ראי; בזווית צרה לאורך הכותל הוא מחזיר את השמים הכחולים כמראה.
# התיקון: שיש מלוטש-למחצה (מט): חספוס גבוה יותר וציפוי דק. הלבן, העורקים והכוחלא (ב"ב ד,א) לא השתנו.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(k, d): return float(args[args.index(k) + 1]) if k in args else d
ROUGH, COAT = arg('--rough', 0.18), arg('--coat', 0.25)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v184' and not test: print('already v184'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v183', sc.get('model_version')
m = D.materials['bayit_marble_white']
p = m.node_tree.nodes['Principled BSDF']
assert abs(p.inputs['Roughness'].default_value - 0.18) < 1e-3 and not p.inputs['Roughness'].is_linked
assert abs(p.inputs['Coat Weight'].default_value - 0.25) < 1e-3
p.inputs['Roughness'].default_value = ROUGH
p.inputs['Coat Weight'].default_value = COAT
m['v184'] = 'שיש מט: חספוס 0.18→%.2f, ציפוי 0.25→%.2f (ממצא TP30: הכותל המערבי מכחיל כזכוכית); מראה בלבד' % (ROUGH, COAT)
if not test: sc['model_version'] = 'v184'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v184 ok', outp, ROUGH, COAT)
