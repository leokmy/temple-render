# v341 – סבב הענן 1.1.2027 05:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום עצם ושום קודקוד לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v341_amud_ashan_rosh_chalak.py work/model.blend [--test] [--out X.blend] [--floor F] [--boost K]
#        (--floor/--boost לניסוי A/B בלבד; ברירת המחדל היא הנוסח שנבחר)
#
# ממצא 154 (TP11s, ריצה 53056527125): גם על v340 עמוד העשן מעל גג האולם מגורען ומנוקד במבט מרחוק.
#   A/B מקומי בסבב הזה (tools/model_builds/ab_v341_ashan_gargir_nisayon.py; 45 מ"מ מ-TP11, שמש az ‎-35 el 47, 300x450/64):
#     volume_step_rate 1→0.25 – אין הבדל; Detail של Noise Texture.001 ‏6→2 – אין הבדל. כלומר הגרגר אינו מן הצעד ולא מן הפירוט.
#     הרצפה של Map Range.003 (To Min 0.06→0.35) – מעט; מכפיל הראש v336_up (To Max 2→3.5) – מעט; שניהם יחד – העמוד רציף וחלק מעל הגג.
#   הסיבה: "חורים" כמעט ריקים ברעש הצפיפות (To Min 0.06) יחד עם נפח דליל בראש – ב-64 דגימות נראים כנקודות.
#   התיקון: (1) Map Range.003 To Min 0.06 → FLOOR (פחות חורים ריקים בתוך העמוד; השיפוע הרדיאלי של v332 לא משתנה, ולכן השפה נשארת רכה);
#           (2) v336_up To Max 2.0 → BOOST (רק מעל Z 70 של העצם; מתחת – כלום לא משתנה).
#   נבדק גם מקרוב (מבט V334a) – לבדוק שאינו חוזר להיות "צינור לבן אטום" (ממצא 152).
#   עוצמת העשן – הנחת מודל חזותית, בלי מקור למידה ובלי טענה למידה. אין כאן ציטוט חדש.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
FLOOR = float(args[args.index('--floor') + 1]) if '--floor' in args else 0.35
BOOST = float(args[args.index('--boost') + 1]) if '--boost' in args else 3.5
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v341test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v341' and not test: print('already v341'); sys.exit(0)
assert sc.get('model_version') == 'v340', sc.get('model_version')
assert 0.06 <= FLOOR <= 0.5 and 2.0 <= BOOST <= 4.0, (FLOOR, BOOST)
def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     tuple(round(c, 5) for v in o.data.vertices for c in v.co) if o.type == 'MESH' and o.name.startswith('smoke') else 0)
            for o in D.objects}
s0 = snap()
m = D.materials['smoke_maarachah_T104']; N = m.node_tree.nodes
r = N['Map Range.003']; assert abs(r.inputs['To Min'].default_value - 0.06) < 1e-6
u = N['v336_up']; assert abs(u.inputs['To Max'].default_value - 2.0) < 1e-6 and abs(u.inputs['From Min'].default_value - 70) < 1e-6
r.inputs['To Min'].default_value = FLOOR
u.inputs['To Max'].default_value = BOOST
assert snap() == s0, 'עצם זז'
m['v341'] = 'עמוד העשן: רצפת הרעש 0.06→%s, מכפיל הראש 2→%s – רציף וחלק מעל גג האולם (ממצא 154); מראה בלבד' % (FLOOR, BOOST)
if not test: sc['model_version'] = 'v341'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v341 OK ->', outp, FLOOR, BOOST)
