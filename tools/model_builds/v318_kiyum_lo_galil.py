# v318 – סבב הענן 30.12.2026 02:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v318_kiyum_lo_galil.py work/model.blend [--test] [--out X.blend]
#        [--str 0.038] [--scale 0.6] [--contrast 1.8]
#
# ממצא 144: עצי מערכת הקיום (fire__logs_T089_kiyum) נראים גלילים אחידים מדי – עובי שווה לכל האורך, כמו צינורות.
#   הסיבה: הרשת בנויה מטבעות ברדיוס קבוע (log_r) לכל עץ, וה-Subdivision (v315) רק מחליק אותן.
#   התיקון: מגביל Displace אחרי ה-Subdivision, בכיוון הנורמל, בטקסטורת עננים (Clouds) בקואורדינטות העולם
#   (כל עץ מקבל דגם אחר), midlevel 1.0 – כלומר רק פנימה (העצים אינם יוצאים מן המעטפת שלהם, והבדיקות על
#   הקודקודים ועל המגע אינן משתנות). קבוצת קודקודים v318_tzad: 1 בצדי העץ, 0 בקודקודי פני הקצה (log_cap),
#   כדי שקו המתאר העגול של הקצה (v315) לא ייפגע. עוצמה --str (אמה), קנה --scale, ניגוד הטקסטורה --contrast (A/B מקומי: 0.028/0.38/1.0 כמעט לא נראה).
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד; ב,ה; ב,ט; משנה יומא ד,ו; בבלי יומא מה,א. עצי המערכה – משנה תמיד ב,ג.
#   צורת הגזר (עובי לא אחיד, בליטות) – הנחת מודל חזותית (עץ ביקוע).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
ST = arg('--str', 0.038); SCL = arg('--scale', 0.6); CT = arg('--contrast', 1.8)
assert 0.0 < ST <= 0.04 and 0.1 <= SCL <= 1.0 and 1.0 <= CT <= 2.5
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v318' and not test: print('already v318'); sys.exit(0)
assert sc.get('model_version') == 'v317', sc.get('model_version')
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
assert [m.type for m in ob.modifiers] == ['SUBSURF'], [m.name for m in ob.modifiers]
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
r = [d.value for d in me.attributes['log_r'].data]
assert ST < 0.2 * min(r), (ST, min(r))
cap = me.attributes['log_cap'].data
capv = set()
for p in me.polygons:
    if cap[p.index].value > 0.5: capv.update(p.vertices)
assert 0 < len(capv) < len(me.vertices) // 3, len(capv)
vg = ob.vertex_groups.new(name='v318_tzad')
vg.add([v.index for v in me.vertices if v.index not in capv], 1.0, 'REPLACE')
vg.add(sorted(capv), 0.0, 'REPLACE')
tx = D.textures.new('v318_kiyum_bulge', type='CLOUDS')
tx.noise_basis = 'ORIGINAL_PERLIN'; tx.noise_scale = SCL; tx.noise_depth = 1; tx.cloud_type = 'GRAYSCALE'
tx.contrast = CT; tx.use_fake_user = False
md = ob.modifiers.new('v318_bulge', 'DISPLACE')
md.texture = tx; md.texture_coords = 'GLOBAL'; md.direction = 'NORMAL'; md.mid_level = 1.0
md.strength = ST; md.vertex_group = 'v318_tzad'
assert [m.type for m in ob.modifiers] == ['SUBSURF', 'DISPLACE']
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
# בדיקת המעטפת: אחרי ההערכה אף נקודה לא יוצאת מתיבת ה-Subdivision לבדו
def box(mm): xs = [v.co for v in mm.vertices]; return [min(c[i] for c in xs) for i in range(3)] + [max(c[i] for c in xs) for i in range(3)]
dg = bpy.context.evaluated_depsgraph_get()
dg.update(); e = ob.evaluated_get(dg); m2 = e.to_mesh(); b1 = box(m2); e.to_mesh_clear()
md.show_render = md.show_viewport = False; dg.update(); e0 = ob.evaluated_get(dg); m0 = e0.to_mesh(); b0 = box(m0); e0.to_mesh_clear()
md.show_render = md.show_viewport = True
assert all(b1[i] >= b0[i] - 1e-4 for i in range(3)) and all(b1[i] <= b0[i] + 1e-4 for i in range(3, 6)), (b0, b1)
print('box subsurf', [round(x, 3) for x in b0], 'with bulge', [round(x, 3) for x in b1])
ob['v318'] = f'עצי הקיום: עובי לא אחיד לאורך העץ (Displace פנימה {ST}, קנה {SCL}, ניגוד {CT}) – ממצא 144; מראה בלבד'
if not test:
    sc['model_version'] = 'v318'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v318 OK')
