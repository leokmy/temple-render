# v315 – סבב הענן 29.12.2026 23:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v315_kiyum_kav_mitar_agol.py work/model.blend [--test] [--out X.blend]
#        [--levels 2] [--crease 1.0]
#
# ממצא 143: קווי המתאר של עצי הקיום (fire__logs_T089_kiyum) מצולעים – כ-16 פאות נראות בעץ הקדמי ב-V314ka.
#   הבדיקה בסבב הזה: הרשת כבר בהצללה חלקה (912 מתוך 924 פאות; 12 הפאות השטוחות הן פני הקצה, 24-גון לכל עץ).
#   לכן הצללה חלקה אינה מתקנת: קו המתאר הוא הגאומטריה עצמה. התיקון (בלי להזיז קודקודים, כפי שקבע הממצא):
#   מגדיר Subdivision Surface (Catmull-Clark) על האובייקט – ברינדור 2 רמות (24→96 פאות בהיקף), בתצוגה 1.
#   הרשת המקורית לא משתנה, ולכן measure_guard (שמודד את me.vertices) ומיקום העצים במקום.
#   כדי שפני הקצה יישארו חתך שטוח ולא כיפה: crease 1.0 על 288 קצוות הטבעת (אלה שמסומנים sharp_edge – 12×24).
#   ברדיוס: נקודות הגבול של Catmull-Clark על 24-גון נמצאות בין האפותמה (0.991R) לרדיוס הקודקוד – שינוי של פחות מ-1%,
#   ואין לעצים מידה במקור (עובי העצים: הנחת מודל).
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד ("לקים מצות האש"); ב,ה; ב,ט ("מערכה שלישית של קיום האש עושה אותה
#   בכל מקום שירצה מן המזבח" – הערת בודק v314, 3); יומא ד,ו; מה,א (הרמב"ם פוסק כרבי יוסי: שלוש מערכות).
#   עצי המערכה – משנה תמיד ב,ג (כל העצים כשרים חוץ משל זית ושל גפן). קו המתאר – הנחת מודל חזותית.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
LEV = int(arg('--levels', 2)); CR = arg('--crease', 1.0)
assert 1 <= LEV <= 3 and 0.0 <= CR <= 1.0
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v315' and not test: print('already v315'); sys.exit(0)
assert sc.get('model_version') == 'v314', sc.get('model_version')
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
assert me.users == 1 and len(ob.modifiers) == 0, (me.users, [m.type for m in ob.modifiers])
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
nsm = sum(p.use_smooth for p in me.polygons); ncap = sum(1 for p in me.polygons if len(p.vertices) > 4)
assert nsm == len(me.polygons) - ncap and ncap == 12, (nsm, ncap)
sh = me.attributes['sharp_edge']; ring = [i for i, d in enumerate(sh.data) if d.value]
assert len(ring) == 288, len(ring)
cr = me.attributes.get('crease_edge') or me.attributes.new('crease_edge', 'FLOAT', 'EDGE')
for i in range(len(me.edges)): cr.data[i].value = 0.0
for i in ring: cr.data[i].value = CR
md = ob.modifiers.new('v315_subsurf', 'SUBSURF')
md.subdivision_type = 'CATMULL_CLARK'; md.levels = 1; md.render_levels = LEV
md.use_creases = True; md.use_custom_normals = False; md.boundary_smooth = 'ALL'; md.uv_smooth = 'PRESERVE_BOUNDARIES'
# בדיקה: הרשת המוערכת – ההיקף עגול יותר וההיקף החיצוני כמעט לא זז
dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg).to_mesh()
print('evaluated verts', len(ev.vertices), 'orig', len(me.vertices))
assert len(ev.vertices) > len(me.vertices)
bb0 = [min(c[k] for c in co0) for k in range(3)] + [max(c[k] for c in co0) for k in range(3)]
bb1 = [min(v.co[k] for v in ev.vertices) for k in range(3)] + [max(v.co[k] for v in ev.vertices) for k in range(3)]
print('bbox orig', [round(x, 3) for x in bb0]); print('bbox eval', [round(x, 3) for x in bb1])
assert all(abs(a - b) < 0.02 for a, b in zip(bb0, bb1)), 'bbox moved'
ob.evaluated_get(dg).to_mesh_clear()
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
assert len(D.objects['fire__logs_T084'].modifiers) == 0
ob['v315'] = f'עצי הקיום: Subdivision {LEV} ברינדור, crease {CR} בטבעת הקצה – קו מתאר עגול (ממצא 143); מראה בלבד'
if not test:
    sc['model_version'] = 'v315'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v315 OK')
