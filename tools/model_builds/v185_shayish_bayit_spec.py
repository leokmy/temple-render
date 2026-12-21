# v185 – סבב הענן 21.12.2026 08:35. מראה בלבד: שום מידה ושום קודקוד לא השתנו – רק שני ערכים ב-Principled BSDF של החומר bayit_marble_white
#   (כותלי הבית, האולם, התאים והגגות שלהם).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v185_shayish_bayit_spec.py work/model.blend [--test] [--out X.blend]
#        [--rough 0.7] [--spec 0.25]
#
# ממצא בעין (TP30b על v184, ריצה 50737050716): בראש הכותל המערבי של הבית עוד אובך בהיר-כחלחל.
#   בדיקה: בעולם אין נפח ואין ערפל (World Output Volume ריק) – האובך הוא אור השמים על כותל בצל, והחזר ספקולרי
#   בזווית צרה (Specular IOR Level 0.5, חספוס 0.45) מחזיר את השמים הכחולים כפס זגוגי לאורך הכותל.
# התיקון: שיש מט כאבני הפנים (bayit_pnim_mat_v68: ספקולר 0.25, חספוס 0.85): חספוס 0.45→0.7, ספקולר 0.5→0.25.
#   A/B מקומי 640x360/16 (מצלמה צמודה ב-TP30 אל ראש הכותל): B−R בראש הכותל 10.7 (v184) → 7.3 (0.6/0.35) → 6.0 (0.7/0.25, נבחר).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(k, d): return float(args[args.index(k) + 1]) if k in args else d
ROUGH, SPEC = arg('--rough', 0.7), arg('--spec', 0.25)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v185' and not test: print('already v185'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v184', sc.get('model_version')
m = D.materials['bayit_marble_white']
p = m.node_tree.nodes['Principled BSDF']
assert abs(p.inputs['Roughness'].default_value - 0.45) < 1e-3 and not p.inputs['Roughness'].is_linked
assert abs(p.inputs['Specular IOR Level'].default_value - 0.5) < 1e-3 and not p.inputs['Specular IOR Level'].is_linked
p.inputs['Roughness'].default_value = ROUGH
p.inputs['Specular IOR Level'].default_value = SPEC
m['v185'] = 'שיש מט: חספוס 0.45→%.2f, ספקולר 0.5→%.2f (ממצא TP30b: אובך כחלחל בראש הכותל המערבי); מראה בלבד' % (ROUGH, SPEC)
if not test: sc['model_version'] = 'v185'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v185 ok', outp, ROUGH, SPEC)
