# v323 – סבב הענן 30.12.2026 07:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v323_kiyum_maga.py work/model.blend [--test] [--out X.blend]
#        [--d0 0.06] [--d1 0.25]  (A/B: 0.01–0.15 השאיר הזזה 0.012 במגע)
#
# הערת בודק v318,1 (data/checker_2026-12-30_v318.md): ה-Displace של v318 (פנימה בלבד, עד 0.038 אמה) פתח רווחים
#   זעירים בנקודות המגע בין עצי מערכת הקיום, ודרכם נראית הרצפה הבהירה (V318ka: x≈245–255,y≈255; x≈317–321,y≈281).
#   התיקון: משקל קבוצת v318_tzad יורד ליד המגע. לכל קודקוד בעץ – המרחק אל פני שאר העצים (אחרי ה-Subdivision,
#   בלי ה-Displace; BVH לכל עץ לפי log_var). עד d0 המשקל 0, מ-d1 המשקל נשאר כמו שהיה (1 בצדדים, 0 בפני הקצה),
#   וביניהם smoothstep. כך העצים נוגעים זה בזה כמו לפני v318, ובשאר האורך העובי עדיין משתנה.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד; ב,ה; ב,ט; משנה יומא ד,ו; בבלי יומא מה,א. עצי המערכה – משנה תמיד ב,ג.
#   צורת הגזר והמגע – הנחת מודל חזותית.
import bpy, sys
from mathutils.bvhtree import BVHTree
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v323test.blend' if test else f)
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
D0 = arg('--d0', 0.06); D1 = arg('--d1', 0.25)
assert 0.0 <= D0 < D1 <= 0.3
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v323' and not test: print('already v323'); sys.exit(0)
assert sc.get('model_version') == 'v322', sc.get('model_version')
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
assert [m.type for m in ob.modifiers] == ['SUBSURF', 'DISPLACE'], [m.name for m in ob.modifiers]
md = ob.modifiers['v318_bulge']; vg = ob.vertex_groups['v318_tzad']
assert md.vertex_group == 'v318_tzad'
mw = ob.matrix_world
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
lid = [round(d.value, 4) for d in me.attributes['log_var'].data]
ids = sorted(set(lid)); assert len(ids) == 6, ids

dg = bpy.context.evaluated_depsgraph_get()
def evaluated(disp):
    md.show_render = md.show_viewport = disp; dg.update()
    e = ob.evaluated_get(dg); m = e.to_mesh()
    P = [mw @ v.co for v in m.vertices]
    L = [round(d.value, 4) for d in m.attributes['log_var'].data]
    F = [tuple(p.vertices) for p in m.polygons]
    e.to_mesh_clear(); return P, L, F
P0, L0, F0 = evaluated(False)
trees = {}
for k in ids:
    fs = [fc for fc in F0 if L0[fc[0]] == k]
    trees[k] = BVHTree.FromPolygons(P0, fs, all_triangles=False)
def dist_other(p, own):
    best = 9.0
    for k in ids:
        if k == own: continue
        hit = trees[k].find_nearest(p)
        if hit[0] is not None: best = min(best, hit[3])
    return best

def ss(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
old = {}
for v in me.vertices:
    try: old[v.index] = vg.weight(v.index)
    except RuntimeError: old[v.index] = 0.0
n_low = 0
for v in me.vertices:
    d = dist_other(mw @ v.co, lid[v.index])
    w = old[v.index] * ss((d - D0) / (D1 - D0))
    if w < old[v.index] - 1e-6: n_low += 1
    vg.add([v.index], w, 'REPLACE')
print('vertices with lowered weight', n_low, 'of', len(me.vertices))
assert 0 < n_low < len(me.vertices) // 2, n_low

# בדיקה: בנקודות המגע (פחות מ-0.01 אמה מעץ אחר לפני ה-Displace) ההזזה עכשיו קטנה מ-0.006 אמה
P1, L1, _ = evaluated(True)
assert len(P1) == len(P0)
mx = 0.0; nc = 0; mx_all = 0.0
for i, p in enumerate(P0):
    dd = (P1[i] - p).length; mx_all = max(mx_all, dd)
    if dist_other(p, L0[i]) < 0.01: nc += 1; mx = max(mx, dd)
print('contact points', nc, 'max displacement there', round(mx, 4), 'max anywhere', round(mx_all, 4))
assert nc > 0 and mx < 0.006, (nc, mx)
assert mx_all > 0.02, mx_all   # העובי עדיין משתנה לאורך העצים
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v323'] = f'עצי הקיום: בלי רווחים במגע (משקל v318_tzad יורד ליד עץ אחר, {D0}–{D1} אמה) – הערת בודק v318,1; מראה בלבד'
if not test:
    sc['model_version'] = 'v323'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v323 OK ->', outp)
