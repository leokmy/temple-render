# v313 – סבב הענן 29.12.2026 18:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v313_shayish_chispus_even.py work/model.blend [--test] [--out X.blend]
#        [--r-min 0.62] [--r-max 0.86] [--coat 0.0] [--spec 0.2]
#
# ממצא 138 (חלק השיש; board 29.12 18:05: "ברק השיש בשמש – הבהק הלבן בכותל הבית ב-TP32"): בחומר bayit_marble_white
# החספוס קבוע 0.7 לכל האבנים, ועליו ציפוי (Coat) 0.05 – שכבת לכה מבריקה שאין באבן מסותתת. בשמש הכותל כולו מחזיר
# את אותו הבהק, ונראה כלוח לבן אחיד.
# התיקון (בחומר bayit_marble_white בלבד):
#   (א) חספוס לכל אבן: White Noise ארבע-ממדי (W 7.3) על מזהה האבן הקיים (Combine XYZ של v311) → Map Range
#       [--r-min, --r-max], ועליו רעש דק (Noise 40, ±0.04) – אבן מלוטשת יותר ליד אבן מחוספסת יותר.
#   (ב) Coat Weight 0.05 → --coat (ברירת מחדל 0); Specular IOR Level 0.25 → --spec (0.2).
#   ציפוי הזהב בחזית האולם בחומר אחר, ואינו משתנה (assert: Metallic 0 בחומר הזה).
#   מקורות: אבן מסותתת – רמב"ם בית הבחירה א,ח ("ומסתתין אותן מבחוץ"); לשוני בין האבנים – סוכה נא,ב ("באבני שישא כוחלא ומרמרא"; רש"י: "שהאבנים משונים במראיהן זו מזו"). ערכי החספוס – הנחת מודל.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
RMIN = arg('--r-min', 0.62); RMAX = arg('--r-max', 0.86); COAT = arg('--coat', 0.0); SPEC = arg('--spec', 0.2)
assert 0.5 <= RMIN < RMAX <= 0.95 and 0.0 <= COAT <= 0.05 and 0.1 <= SPEC <= 0.25
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v313' and not test: print('already v313'); sys.exit(0)
assert sc.get('model_version') == 'v312', sc.get('model_version')
m = D.materials['bayit_marble_white']; T = m.node_tree; N = T.nodes; L = T.links
pb = N['Principled BSDF']; assert pb.inputs['Metallic'].default_value == 0.0 and not pb.inputs['Metallic'].is_linked
assert not pb.inputs['Roughness'].is_linked
ob = D.objects['taim_tzafon_v66']; co0 = [tuple(round(c, 5) for c in v.co) for v in ob.data.vertices]
cxyz = N['v311_wn_gavan'].inputs['Vector'].links[0].from_node
# (א)
wn = N.new('ShaderNodeTexWhiteNoise'); wn.name = 'v313_wn_chispus'; wn.noise_dimensions = '4D'
wn.inputs['W'].default_value = 7.3; L.new(cxyz.outputs[0], wn.inputs['Vector'])
mr = N.new('ShaderNodeMapRange'); mr.name = 'v313_chispus_range'
mr.inputs['To Min'].default_value = RMIN; mr.inputs['To Max'].default_value = RMAX
L.new(wn.outputs['Value'], mr.inputs['Value'])
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v313_chispus_dak'; nz.inputs['Scale'].default_value = 40.0
fine = N.new('ShaderNodeMapRange'); fine.name = 'v313_dak_range'
fine.inputs['To Min'].default_value = -0.04; fine.inputs['To Max'].default_value = 0.04
L.new(nz.outputs['Fac'], fine.inputs['Value'])
add = N.new('ShaderNodeMath'); add.name = 'v313_chispus'; add.operation = 'ADD'; add.use_clamp = True
L.new(mr.outputs['Result'], add.inputs[0]); L.new(fine.outputs['Result'], add.inputs[1])
L.new(add.outputs[0], pb.inputs['Roughness'])
# (ב) – הערכים הקודמים (v184: Coat 0.05; v185: Spec 0.25); הערת בודק v313
assert abs(pb.inputs['Coat Weight'].default_value - 0.05) < 1e-4 or test, pb.inputs['Coat Weight'].default_value
assert abs(pb.inputs['Specular IOR Level'].default_value - 0.25) < 1e-4 or test
pb.inputs['Coat Weight'].default_value = COAT
pb.inputs['Specular IOR Level'].default_value = SPEC
assert [tuple(round(c, 5) for c in v.co) for v in ob.data.vertices] == co0
sc['model_version'] = 'v313'
bpy.ops.wm.save_as_mainfile(filepath=outp, compress=False)
print('v313 OK', RMIN, RMAX, COAT, SPEC, '->', outp)
