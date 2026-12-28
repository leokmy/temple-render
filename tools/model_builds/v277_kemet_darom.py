# v277 – סבב הענן 28.12.2026 06:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v277_kemet_darom.py work/model.blend [--test] [--out X.blend]
#
# ממצא 110 ב (ענן 28.12 03:35, V274a; נראה עדיין ב-V276a): קמט כהה קטן בשולי משכב הגחלים fire__ember_bed_T089 בדרום.
#   הסיבה (bpy): ב-v274 קודקודי הטבעות 0–1 נמשכו פנימה אל קו מתאר גלי R(a), אבל קודקודי הטבעת השנייה לא נמשכו,
#   ובכמה מקומות הם נשארו מחוץ לטבעת הראשונה – הרשת מתקפלת. ארבע פאות פונות הצידה או מטה (n.z < 0.3):
#   11 (‎-61.70,35.64), 17 ו-18 (‎-60.97,35.65 – הקמט שבדרום), 68 (‎-60.90,36.35).
#   התיקון: כל קודקוד פנימי בטבעת טופולוגית r≥2 נמשך פנימה (רק בכיוון המרכז) אל R(a) − 0.10 − 0.08·(r−1)
#   לכל היותר, באותו R(a) של v274 (אותו זרע, 274). הגובה לא משתנה. הטבעות 0–1 לא זזות.
#   המקור לגחלים: תמיד א,ד; רמב"ם תמידין ומוספין ב,יב; מקום המערכה הגדולה: תמיד ב,ד; רמב"ם ב,ז (הערת הבודק 1). צורת השוליים – הנחת מודל חזותית.
#   ממצא 110 ג (המשכב לצד הגזרים ולא תחתם – מיקום) לא נוגע כאן ונשאר פתוח.
#   התיבה רק קטנה או נשארת; אחרי התיקון כל הפאות פונות מעלה (assert n.z ≥ 0.3).
import bpy, bmesh, sys, mathutils, random, math

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v277' and not test: print('already v277'); sys.exit(0)
assert sc.get('model_version') == 'v276', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
assert ob.data.users == 1 and not ob.modifiers
mw = ob.matrix_world.copy(); inv = mw.inverted(); m3 = mw.to_3x3()
def bbw(o):
    p = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    return [tuple(round(min(v[i] for v in p), 4) for i in range(3)), tuple(round(max(v[i] for v in p), 4) for i in range(3))]
bb0 = bbw(ob)
old = ob.data
keep = old.copy(); keep.name = 'fire__ember_bed_T089_archv277'; keep.use_fake_user = True

bm = bmesh.new(); bm.from_mesh(old)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
def folds():
    bm.normal_update()
    return [fc.index for fc in bm.faces if (m3 @ fc.normal).normalized().z < 0.3]
f0 = folds(); print('folds before', f0)
assert f0, 'no folds – nothing to fix'
ring = {v.index: 0 for v in bm.verts if v.is_boundary}
front = [bm.verts[i] for i in ring]; r = 0
while front:
    r += 1; nxt = []
    for v in front:
        for e in v.link_edges:
            u = e.other_vert(v)
            if u.index not in ring: ring[u.index] = r; nxt.append(u)
    front = nxt
rnd = random.Random(274)
PH = [rnd.uniform(0, 6.283) for _ in range(3)]   # אותו קו מתאר כמו v274
def R(a):
    return 0.64 * (1 + 0.10 * math.sin(3 * a + PH[0]) + 0.06 * math.sin(5 * a + PH[1]) + 0.03 * math.sin(11 * a + PH[2]))
moved = 0
for v in bm.verts:
    rr = ring[v.index]
    if rr < 2: continue
    w = mw @ v.co
    dx, dy = w.x + 61.3, w.y - 36.0; dd = math.hypot(dx, dy)
    lim = R(math.atan2(dy, dx)) - 0.10 - 0.08 * (rr - 1)
    if dd > lim and dd > 1e-6:
        w.x = -61.3 + dx * lim / dd; w.y = 36.0 + dy * lim / dd; v.co = inv @ w; moved += 1
f1 = folds(); print('moved', moved, 'folds after', f1)
assert not f1, f1
me = old.copy(); me.name = 'fire__ember_bed_T089_v277'
bm.to_mesh(me); bm.free()
for pg in me.polygons: pg.use_smooth = True
ob.data = me; me.update(); bpy.context.view_layer.update()
bb1 = bbw(ob)
assert all(bb1[0][i] >= bb0[0][i] - 1e-4 for i in range(3)) and all(bb1[1][i] <= bb0[1][i] + 1e-4 for i in range(3)), (bb1, bb0)
ob['v277'] = 'קודקודי הטבעות הפנימיות בתוך קו המתאר – בלי קיפול (ממצא 110 ב; מראה בלבד); הרשת הקודמת: fire__ember_bed_T089_archv277'
print('bed bb', bb0, '->', bb1)

if not test:
    sc['model_version'] = 'v277'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v277 ok', outp)
