# v170 – סבב הענן 20.12.2026 16:34. מראה בלבד: עוצמת הפליטה של לשונות המדורה ושל הגחלים (בלי גאומטריה, בלי מידה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v170_nigud_haesh.py work/model.blend [--test] [--out X.blend] [--k 4] [--kc 2]
#
# ממצא בעין (A/B מקומי, סבב 15:34): הלשכה מוארת כמעט כביום – קירות שמנת בהירים, ולאש אין ניגוד.
# A/B של חשיפה בלבד (סבב 16:34; 1.4 / 0.4 / ‎-0.4, 640x360/16): הכול מתכהה יחד, והיחס אש/קיר לא משתנה – החשיפה לבדה אינה התיקון.
# התיקון: הלשונות פולטות ×K (ברירת מחדל 4) והגחלים ×KC, והשוט מרונדר בחשיפה נמוכה בשתי עצירות (1.4 → ‎-0.6).
#   כך האש נשארת בבהירותה בפריים, והקירות (שמוארים מאור הנקודה L_moked_medura, שלא השתנה) כהים פי ארבעה – האש היא הדבר הבהיר בלשכה.
# מקור למקום ולקיום המדורה כמו v153–v169: משנה שבת א,יא; תמיד א,א; פירוש המשניות לרמב"ם, מידות א,ו.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
K = float(args[args.index('--k') + 1]) if '--k' in args else 4.0
KC = float(args[args.index('--kc') + 1]) if '--kc' in args else 2.0
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v170' and not test: print('already v170'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v168', sc.get('model_version')

t = D.materials['moked_medura_tongue_v153']; nt = t.node_tree; tn = nt.nodes
assert 'v170' not in t
em = tn['v165_em']; emi = tn['Emission']
n = tn.new('ShaderNodeMath'); n.operation = 'MULTIPLY'; n.name = 'v170_k'
nt.links.new(em.outputs[0], n.inputs[0]); n.inputs[1].default_value = K
nt.links.new(n.outputs[0], emi.inputs['Strength'])
t['v170'] = 'ניגוד אש/קיר: פליטת הלשונות ×%.1f (השוט בחשיפה נמוכה בשתי עצירות) – מראה בלבד' % K

g = D.materials['moked_gechalim_v165']
p = g.node_tree.nodes['Principled BSDF']; s = p.inputs['Emission Strength']
assert not s.is_linked
s.default_value = s.default_value * KC
g['v170'] = 'פליטת הגחלים ×%.1f (ניגוד מול הקירות) – מראה בלבד' % KC
if not test:
    sc['model_version'] = 'v170'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v170 ok', outp, K, KC)
