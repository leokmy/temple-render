# v169 – סבב הענן 20.12.2026 15:34. **לא הוחל על המודל (נשאר v168)**: A/B מקומי 640x360/16 במצלמה צמודה (G=2.5 ו-G=5) – כמעט אותו מראה; הליבות מעט לבנות יותר וזה הכול.
#   הממצא האמיתי: הלשכה מוארת כמעט כביום (קירות שמנת בהירים), ולכן לאש אין ניגוד – ראה data/station_state.md.
# מראה בלבד: חומר לשונות האש בלבד (moked_medura_tongue_v153, עדכון במקום).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v169_lev_haesh.py work/model.blend [--test] [--out X.blend] [--g 2.5]
#
# ממצא בעין (TP23s, v168): האש חיוורת-אפרסקית ודלילה מול משכב הגחלים – נראית כשבעה נרות ולא כמדורה.
#   הסיבה: הפליטה אחידה ומתונה (0.45–0.99, v165_em) לכל הלשון, מול חשיפה 1.4; אין ליבה בהירה, ו-AgX מחוויר את הכול לגוון אחד.
# התיקון: ליבה בהירה – הפליטה מוכפלת ב-(1 + G*core), core = (1-Facing)^2 * (1-h)^1.5 (מרכז הלשון ותחתיתה בלבד).
#   השוליים והקצוות נשארים בפליטה הקודמת, ולכן נראים כתומים-אדומים מול ליבה צהובה-לבנה – כמו בלהבת עצים.
#   ועוד: הרמפה נעשית רוויה יותר בשוליים (0.35→אדום-כתום עמוק), כדי שהניגוד ליבה/שוליים יורגש.
#   הגאומטריה והמידות לא משתנות. מקור למקום ולקיום המדורה כמו v153–v168: משנה שבת א,יא; תמיד א,א; רמב"ם מידות א,ו.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
G = float(args[args.index('--g') + 1]) if '--g' in args else 2.5
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v169' and not test: print('already v169'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v168', sc.get('model_version')

t = D.materials['moked_medura_tongue_v153']; nt = t.node_tree; tn = nt.nodes
assert 'v169' not in t
L = nt.links.new
att = tn['Attribute']; lw = tn['Layer Weight']; em = tn['v165_em']; emi = tn['Emission']

def math(op, name, a=None, b=None):
    n = tn.new('ShaderNodeMath'); n.operation = op; n.name = name
    for i, v in ((0, a), (1, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L(v, n.inputs[i])
    return n

cf = math('SUBTRACT', 'v169_cf', 1.0, lw.outputs['Facing'])
cf2 = math('POWER', 'v169_cf2', cf.outputs[0], 2.0)
ch = math('SUBTRACT', 'v169_ch', 1.0, att.outputs['Fac'])
ch2 = math('POWER', 'v169_ch2', ch.outputs[0], 1.5)
core = math('MULTIPLY', 'v169_core', cf2.outputs[0], ch2.outputs[0])
gain = math('MULTIPLY_ADD', 'v169_gain', core.outputs[0], G)
gain.inputs[2].default_value = 1.0
out = math('MULTIPLY', 'v169_em', em.outputs[0], gain.outputs[0])
L(out.outputs[0], emi.inputs['Strength'])

r = tn['Color Ramp'].color_ramp.elements
# שוליים: אדום-כתום עמוק יותר (הליבה – מיקומים 0–0.12 – לא משתנה)
for e in r:
    if abs(e.position - 0.35) < 0.01: e.color = (1.0, 0.22, 0.01, 1.0)
    if abs(e.position - 0.70) < 0.01: e.color = (0.70, 0.07, 0.0, 1.0)
t['v169'] = 'ממצא TP23s: ליבה בהירה – פליטה ×(1+G*(1-Facing)^2*(1-h)^1.5), G=%.1f; שוליים רוויים יותר – מראה בלבד' % G
if not test:
    sc['model_version'] = 'v169'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v169 ok', outp)
