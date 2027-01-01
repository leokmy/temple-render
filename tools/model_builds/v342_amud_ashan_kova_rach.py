# v342 – סבב הענן 1.1.2027 07:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום עצם ושום קודקוד לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v342_amud_ashan_kova_rach.py work/model.blend [--test] [--out X.blend]
#
# ממצא 155 (TP12k, ריצה 53089569642): מקרוב, ראש עמוד העשן נגמר ב'כובע' שטוח וחד.
#   הסיבה: דעיכת הראש (Map Range.002, 114→172 על Z המוזז בגל v333_h_jit ‏±15) מגיעה לאפס רק ב-Z 187, והרשת נגמרת ב-Z 175 –
#   הנפח נחתך בקצה הרשת; וגם הדעיכה לינארית, ועם מכפיל הראש ×3.5 (v341) העשן נשאר אטום עד קרוב לקצה.
#   A/B מקומי (tools/model_builds/ab_v342_ashan_kova_nisayon.py; מ-TP12 35 מ"מ ומ-TP11 45 מ"מ, 360x480/64):
#     סוף הדעיכה 150 / גל 16 – הכובע נשאר; חזקה 5 מ-100 – ראש רך אבל מרחוק העמוד כמעט לא עולה מעל הגג (חוזר ממצא 154);
#     נבחר: 128→168, גל ±6 (12), וחזקה 3 על הדעיכה – מרחוק הגובה מעל הגג כמעט כמו v341, ומקרוב הראש מתעגל ונמוג לפני קצה הרשת.
#   עוצמת העשן וגובהו בתמונה – הנחת מודל חזותית, בלי מקור למידה ובלי טענה למידה. אין כאן ציטוט חדש.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
FMIN, FMAX, JIT, P = 128.0, 168.0, 12.0, 3.0
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v342test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v342' and not test: print('already v342'); sys.exit(0)
assert sc.get('model_version') == 'v341', sc.get('model_version')
def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     tuple(round(c, 5) for v in o.data.vertices for c in v.co) if o.type == 'MESH' and o.name.startswith('smoke') else 0)
            for o in D.objects}
s0 = snap()
m = D.materials['smoke_maarachah_T104']; T = m.node_tree; N = T.nodes
r2 = N['Map Range.002']; hj = N['v333_h_jit']
assert abs(r2.inputs['From Min'].default_value - 114) < 1e-6 and abs(r2.inputs['From Max'].default_value - 172) < 1e-6
assert abs(hj.inputs[1].default_value - 30) < 1e-6 and 'v342_rosh_pow' not in N
assert FMAX + JIT / 2 < 175, 'הדעיכה חייבת להגיע לאפס לפני קצה הרשת'
r2.inputs['From Min'].default_value = FMIN
r2.inputs['From Max'].default_value = FMAX
hj.inputs[1].default_value = JIT
pw = N.new('ShaderNodeMath'); pw.name = 'v342_rosh_pow'; pw.operation = 'POWER'; pw.inputs[1].default_value = P
pw.location = (r2.location.x + 200, r2.location.y - 150)
outs = [l.to_socket for l in r2.outputs['Result'].links]; assert len(outs) == 1
T.links.new(pw.outputs[0], outs[0]); T.links.new(r2.outputs['Result'], pw.inputs[0])
assert snap() == s0, 'עצם זז'
m['v342'] = 'עמוד העשן: דעיכת הראש 114→172 ⇠ %g→%g, גל ±15 ⇠ ±%g, חזקה %g – ראש רך ולא "כובע" (ממצא 155); מראה בלבד' % (FMIN, FMAX, JIT / 2, P)
if not test: sc['model_version'] = 'v342'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v342 OK ->', outp)
