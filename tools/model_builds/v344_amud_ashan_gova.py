# v344 – סבב הענן 1.1.2027 09:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום עצם ושום קודקוד לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v344_amud_ashan_gova.py work/model.blend [--test] [--out X.blend]
#
# ממצא 156 (TP11u, ריצה 53102258744): מרחוק, עמוד העשן מעל גג הבית קצר בכשליש לעומת v341 (TP11t).
#   הסיבה: v342 הקדים את תחילת דעיכת הראש (Map Range.002) ל-128 והוסיף חזקה 3, ו-v343 הוסיף את ה'כיפה' (12·r) –
#   הצפיפות בגובה 130–160 ירדה עד שמרחוק החלק העליון של העמוד נמוג.
#   התיקון: תחילת הדעיכה 128→140, והחזקה 3→2. סוף הדעיכה 168 נשאר (קצה הרשת 175), והכיפה וירידת מכפיל הראש של v343 נשארים.
#   A/B מקומי (tools/model_builds/ab_v344_ashan_gova_nisayon.py; מ-TP11 45 מ"מ ומ-TP12 35 מ"מ, 360x480/64):
#     128/2 – מעט; 145/1.5 – מחודד כמחט; נבחר 140/2 – מרחוק העמוד עולה מעל הגג כשליש יותר מ-v343, ומקרוב הראש נשאר מעוגל ונמוג (בלי חזרת ממצא 155).
#   עוצמת העשן וגובהו בתמונה – הנחת מודל חזותית, בלי מקור למידה ובלי טענה למידה. אין כאן ציטוט חדש.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
FMIN, P = 140.0, 2.0
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v344test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v344' and not test: print('already v344'); sys.exit(0)
assert sc.get('model_version') == 'v343', sc.get('model_version')
def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     tuple(round(c, 5) for v in o.data.vertices for c in v.co) if o.type == 'MESH' and o.name.startswith('smoke') else 0)
            for o in D.objects}
s0 = snap()
m = D.materials['smoke_maarachah_T104']; N = m.node_tree.nodes
r2 = N['Map Range.002']; pw = N['v342_rosh_pow']
assert abs(r2.inputs['From Min'].default_value - 128) < 1e-6 and abs(r2.inputs['From Max'].default_value - 168) < 1e-6
assert abs(pw.inputs[1].default_value - 3) < 1e-6 and 'v343_kipa' in N
assert FMIN < r2.inputs['From Max'].default_value
r2.inputs['From Min'].default_value = FMIN
pw.inputs[1].default_value = P
assert snap() == s0, 'עצם זז'
m['v344'] = 'עמוד העשן: תחילת דעיכת הראש 128→%g, חזקה 3→%g – העמוד עולה מרחוק מעל הגג כמו v341 (ממצא 156), והכיפה של v343 נשארת; מראה בלבד' % (FMIN, P)
if not test: sc['model_version'] = 'v344'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v344 OK ->', outp)
