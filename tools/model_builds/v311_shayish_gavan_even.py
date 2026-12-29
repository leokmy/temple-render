# v311 – סבב הענן 29.12.2026 16:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v311_shayish_gavan_even.py work/model.blend [--test] [--out X.blend]
#        [--v0 0.88] [--v1 1.08] [--warm 1.0]
#
# ממצא 140 (TP31t, סבב 29.12 15:35): אבני הצד המוצל של כותל התאים ושל כותל הבית (חומר bayit_marble_white) אפורות-כחלחלות
# ואחידות, ונראות כאריחים. הסיבה: השונות בין האבנים בחומר היא בבהירות בלבד ובטווח צר (Map Range 0.97–1.03),
# בלי שונות בגוון; האור הממלא והשמיים צובעים את כל הצל באותו כחול.
# התיקון (בחומר bayit_marble_white בלבד):
#   (א) טווח הבהירות לכל אבן מתרחב: 0.97–1.03 → --v0..--v1 (ברירת מחדל 0.88–1.08).
#   (ב) גוון לכל אבן: White Noise ארבע-ממדי על אותו מזהה אבן (נדבך ועמודה, Combine XYZ הקיים), W=7.31 – מספר אחר
#       מן הבהירות; ממנו Mix בין גוון קריר (0.95,0.99,1.04) לגוון חם (1.07,1.0,0.88), בעוצמה --warm, וכפל בצבע הבסיס
#       לפני הנדבכים המתחלפים (v200_shisha_marmara) – הנדבכים הירקרקים נשמרים.
#   ציפוי הזהב בחזית האולם בחומר אחר, ואינו משתנה (נבדק ב-assert שהחומר אינו זהב: Metallic 0).
#   מקורות (תוקן לפי בודק v311, data/checker_2026-12-29_v311.md): בנין הורדוס – רבא: "באבני שישא ומרמרא"; איכא דאמרי: "באבני
#   שישא כוחלא ומרמרא. אפיק שפה ועייל שפה … דמיתחזי כאדותא דימא" (סוכה נא,ב, לפי data/texts; וכעין זה בבא בתרא ד,א). רש"י סוכה נא,ב: "שהאבנים משונים
#   במראיהן זו מזו" – מקור לשונות בין האבנים. הגוונים המדויקים – הנחת מודל. בלי שינוי מידה.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
V0 = arg('--v0', 0.88); V1 = arg('--v1', 1.08); WARM = arg('--warm', 1.0)
assert 0.85 <= V0 <= 0.97 and 1.03 <= V1 <= 1.10 and 0.0 <= WARM <= 1.0
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v311' and not test: print('already v311'); sys.exit(0)
assert sc.get('model_version') == 'v310', sc.get('model_version')
m = D.materials['bayit_marble_white']
T = m.node_tree; N = T.nodes; L = T.links
assert 'v311_gavan' not in N
pb = N['Principled BSDF']; assert pb.inputs['Metallic'].default_value == 0.0 and not pb.inputs['Metallic'].is_linked
ob = D.objects['taim_tzafon_v66']; co0 = [tuple(round(c, 5) for c in v.co) for v in ob.data.vertices]
mr = N['Map Range']; cx = N['Combine XYZ']; m3 = N['Mix.003']; sh = N['v200_shisha_marmara']
lk = [l for l in L if l.from_node == m3 and l.to_node == sh]; assert len(lk) == 1, lk
# (א)
mr.inputs['To Min'].default_value = V0; mr.inputs['To Max'].default_value = V1
# (ב)
x0, y0 = m3.location.x, m3.location.y - 300
wn = N.new('ShaderNodeTexWhiteNoise'); wn.name = 'v311_wn_gavan'; wn.noise_dimensions = '4D'; wn.location = (x0 - 400, y0)
wn.inputs['W'].default_value = 7.31
L.new(cx.outputs['Vector'], wn.inputs['Vector'])
tint = N.new('ShaderNodeMix'); tint.name = 'v311_tint'; tint.data_type = 'RGBA'; tint.blend_type = 'MIX'; tint.location = (x0 - 200, y0)
tint.inputs[6].default_value = (0.95, 0.99, 1.04, 1.0); tint.inputs[7].default_value = (1.07, 1.0, 0.88, 1.0)
L.new(wn.outputs['Value'], tint.inputs[0])
g = N.new('ShaderNodeMix'); g.name = 'v311_gavan'; g.data_type = 'RGBA'; g.blend_type = 'MULTIPLY'; g.location = (x0, y0)
g.inputs[0].default_value = WARM
L.remove(lk[0])
L.new(m3.outputs[2], g.inputs[6]); L.new(tint.outputs[2], g.inputs[7]); L.new(g.outputs[2], sh.inputs[6])
assert [tuple(round(c, 5) for c in v.co) for v in ob.data.vertices] == co0
sc['model_version'] = 'v311'
bpy.ops.wm.save_as_mainfile(filepath=outp, compress=False)
print('v311 OK', V0, V1, WARM, '->', outp)
