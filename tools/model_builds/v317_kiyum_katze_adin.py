# v317 – סבב הענן 30.12.2026 01:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v317_kiyum_katze_adin.py work/model.blend [--test] [--out X.blend]
#        [--ringk 0.09] [--ringh 0.045] [--cellh 0.5]
#
# ממצא 145 (ובודק v316, הערות 2–3): בקצה העץ הקדמי ב-V316ka קשתות טבעת קלושות ובליטה מנומרת בניגוד נמוך.
#   הסיבה (מעקב בצמתים של maarachah_wood_embers_v301_kiyum):
#   (1) טבעות האפר בצבע (v314_ring, 0.17);
#   (2) טבעות גם בבליטה: Math.019 (סינוס בחזקת 4 × 0.09, מוכפל ב-log_cap) – אלה הקשתות שנשארו אחרי v316;
#   (3) ה"נמרים": תאי Voronoi גסים בבליטת הקצה (Math.063, ×0.9 על log_cap).
#   התיקון, בחומר הזה בלבד: (1) 0.17→--ringk; (2) 0.09→--ringh; (3) 0.9→--cellh.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד; ב,ה; ב,ט; משנה יומא ד,ו; בבלי יומא מה,א. עצי המערכה – משנה תמיד ב,ג.
#   דגם הסדקים והאפר – הנחת מודל חזותית (עץ על אש דולקת).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
RK = arg('--ringk', 0.09); RH = arg('--ringh', 0.045); CH = arg('--cellh', 0.5)
assert 0.0 <= RK <= 0.17 and 0.0 <= RH <= 0.09 and 0.0 <= CH <= 0.9
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v317' and not test: print('already v317'); sys.exit(0)
assert sc.get('model_version') == 'v316', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v301_kiyum']; assert m.users == 1, m.users
N = m.node_tree.nodes
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
r3 = N['v314_ring']; rh = N['Math.019']; chh = N['Math.063']
assert abs(r3.inputs[1].default_value - 0.17) < 1e-4
assert rh.operation == 'MULTIPLY' and abs(rh.inputs[1].default_value - 0.09) < 1e-4 and rh.inputs[0].links[0].from_node.name == 'Math.035'
assert chh.operation == 'MULTIPLY' and abs(chh.inputs[1].default_value - 0.9) < 1e-4 and chh.inputs[0].links[0].from_node.name == 'Math.056'
assert N['Attribute.006'].attribute_name == 'log_cap'
r3.inputs[1].default_value = RK; rh.inputs[1].default_value = RH; chh.inputs[1].default_value = CH
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
m['v317'] = f'עצי הקיום, פני הקצה: טבעות אפר בצבע ({RK}), טבעות בבליטה ({RH}), תאי בליטה ({CH}) – ממצא 145; מראה בלבד'
ob['v317'] = 'עצי הקיום: קצה עדין, בלי קשתות ובלי נמרים; מראה בלבד'
if not test:
    sc['model_version'] = 'v317'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v317 OK')
