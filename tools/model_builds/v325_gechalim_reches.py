# v325 – סבב הענן 30.12.2026 09:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v325_gechalim_reches.py work/model.blend [--test] [--out X.blend] [--amp 0.016]
#
# ממצא 122 (ג): רכס ישר בגחלים ב-V288a (490–625 × 290–340). הסיבה: רשת משכב הגחלים (fire__ember_bed_T089) גסה –
#   80 פאות במניפה רדיאלית, וקו בין שתי פאות נראה כרכס ישר. התיקון (מגבילים בלבד, הרשת לא נגעת):
#   1. Subdivision מסוג Catmull-Clark (רמה 2) – המשטח מתעגל והקו הישר נעלם.
#   2. Displace כלפי מטה בלבד (midlevel 1) ברעש Clouds בקנה הגחלים, משוקלל בקבוצת קודקודים v325_pnim = v288_edge
#      (0 בגבול, 1 בפנים): גבול השקיפות (ember_edge_check) והשוליים לא זזים, וגובה המערכה לא עולה (רק יורד מעט).
#   בדיקות: הגובה המרבי לא עולה; תיבת העצם לא גדלה (±0.003); הירידה המרבית ≤ AMP + 0.03 (התעגלות + רעש).
#   מקורות: משכב הגחלים במערכה – משנה תמיד א,ד ("המאכלות הפנימיות"); רמב"ם תמידין ומוספין ב,יב.
#   פני הגחלים (גלי גובה) – הנחת מודל חזותית.
import bpy, sys
import numpy as np
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v325test.blend' if test else f)
AMP = float(args[args.index('--amp') + 1]) if '--amp' in args else 0.016
assert 0.0 < AMP <= 0.03
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v325' and not test: print('already v325'); sys.exit(0)
assert sc.get('model_version') == 'v324', sc.get('model_version')
ob = D.objects['fire__ember_bed_T089']; me = ob.data; mw = ob.matrix_world
assert len(ob.modifiers) == 0 and len(me.polygons) == 80, ([m.name for m in ob.modifiers], len(me.polygons))
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
edge = [d.value for d in me.attributes['v288_edge'].data]

vg = ob.vertex_groups.get('v325_pnim') or ob.vertex_groups.new(name='v325_pnim')
for i, w in enumerate(edge): vg.add([i], max(0.0, min(1.0, w)), 'REPLACE')

ss = ob.modifiers.new('v325_subsurf', 'SUBSURF')
ss.subdivision_type = 'CATMULL_CLARK'; ss.levels = 2; ss.render_levels = 2
ss.boundary_smooth = 'PRESERVE_CORNERS'; ss.use_limit_surface = True

tx = D.textures.get('v325_gechalim_noise') or D.textures.new('v325_gechalim_noise', 'CLOUDS')
tx.noise_scale = 0.11; tx.noise_depth = 2; tx.noise_basis = 'BLENDER_ORIGINAL'; tx.noise_type = 'SOFT_NOISE'
dp = ob.modifiers.new('v325_displace', 'DISPLACE')
dp.texture = tx; dp.texture_coords = 'OBJECT'; dp.direction = 'Z'; dp.space = 'GLOBAL'
dp.mid_level = 1.0; dp.strength = AMP; dp.vertex_group = 'v325_pnim'

dg = bpy.context.evaluated_depsgraph_get()
def ev(on):
    for m in ob.modifiers: m.show_viewport = on
    dg.update(); e = ob.evaluated_get(dg); m = e.to_mesh()
    P = np.array([tuple(mw @ v.co) for v in m.vertices]); n = len(m.polygons); e.to_mesh_clear(); return P, n
P0, n0 = ev(False); P1, n1 = ev(True)
for m in ob.modifiers: m.show_viewport = m.show_render = True
print('faces', n0, '->', n1, 'zmax', round(P0[:, 2].max(), 4), '->', round(P1[:, 2].max(), 4),
      'zmin', round(P0[:, 2].min(), 4), '->', round(P1[:, 2].min(), 4))
assert n1 == n0 * 16
assert P1[:, 2].max() <= P0[:, 2].max() + 1e-4, 'גובה המערכה עלה'
assert (P1.min(0) >= P0.min(0) - 0.003).all() and (P1.max(0) <= P0.max(0) + 0.003).all(), (P0.min(0), P1.min(0), P0.max(0), P1.max(0))
assert P0[:, 2].max() - P1[:, 2].max() < AMP + 0.03, 'הגובה ירד יותר מדי'
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v325'] = f'משכב הגחלים מעוגל (Catmull-Clark 2) וגלי גובה כלפי מטה עד {AMP} אמה, בלי שינוי בגבול (ממצא 122 ג); מראה בלבד'
if not test: sc['model_version'] = 'v325'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v325 OK ->', outp)
