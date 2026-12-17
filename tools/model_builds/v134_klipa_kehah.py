# v134 – סבב הענן, 17.12.2026 20:35. מראה בלבד: שום קודקוד ושום מידה לא שונו; רק צבע וגבשושיות של חומרי הגזרים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v134_klipa_kehah.py work/model.blend [--test] [--k 1.0]  (שומר במקומו)
#
# מן "הבא בתור" (ענן 18:35/19:35): ב-TP24 (לשכת העצים, מידות ב,ה) קליפת הגזרים הקרובים בהירה מדי בשמש –
#   נראית כקרטון/גבס. ב-v132 הבסיס הליניארי היה 0.30–0.42, כלומר בערך sRGB ‏150–175 – בהיר מקליפה אמיתית.
# ערכי היעד (ליניארי, בערך לפי צבע קליפה מוכר – sRGB בסוגריים):
#   תאנה – קליפה חלקה אפורה (≈140,133,122) → (0.26,0.235,0.195)
#   אגוז – קליפה מבוקעת אפורה-חומה כהה (≈94,82,72) → (0.11,0.085,0.065)
#   עץ שמן – קליפה חומה-אדמדמה מתקלפת (≈109,90,75) → (0.15,0.10,0.07); A/B ראשון (0.17,0.088,0.052) נראה כחרס אדום – הופחתה הרוויה
#   חתך הגזר (עץ טרי) – (≈196,160,118) → (0.55,0.35,0.18)
#   מקור סוגי העצים: "תאנה ואגוז ועץ שמן" (תמיד ב,ג); המקום: לשכת דיר העצים (מידות ב,ה).
# גבשושיות הקליפה (Bump) ×1.6 – קליפה מבוקעת ולא חלקה.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
K = float(args[args.index('--k') + 1]) if '--k' in args else 1.0   # לבדיקת A/B בלבד
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v134' and not test: print('already v134'); sys.exit(0)
assert sc.get('model_version') == 'v133', sc.get('model_version')
TGT = {'v132_klipa_teena': ((0.26, 0.235, 0.195), 1.6), 'v132_klipa_egoz': ((0.11, 0.085, 0.065), 1.6),
       'v132_klipa_shemen': ((0.15, 0.10, 0.07), 1.6), 'v132_chatach_etz': ((0.55, 0.35, 0.18), 1.0)}
for n, (base, bk) in TGT.items():
    m = bpy.data.materials[n]; N = m.node_tree.nodes
    vm = [x for x in N if x.type == 'VECT_MATH' and x.operation == 'SCALE']; assert len(vm) == 1, n
    vm[0].inputs[0].default_value = tuple(c * K for c in base)
    for bp in [x for x in N if x.type == 'BUMP']:
        bp.inputs['Strength'].default_value = min(1.0, bp.inputs['Strength'].default_value * bk)
    print(n, tuple(round(c, 3) for c in vm[0].inputs[0].default_value))
if not test:
    sc['model_version'] = 'v134'
bpy.ops.wm.save_mainfile(filepath=f)
print('v134 ok', sc.get('model_version'))
