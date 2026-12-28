# v296 – סבב הענן 29.12.2026 00:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v296_sedakim_gasim.py work/model.blend [--test] [--out X.blend]
#        [--scale 70] [--stretch 2.6] [--avak 0.20] [--ash 0.82]
#
# ממצא 130 (ענן 28.12 23:35, V295a/c): אחרי v295 הפירורים עדיין עגלגלים כחלוקים; הסדקים כמעט לא נראים ב-1280;
#   ובשמש גבוהה (V295c) פירורי האפר בהירים כחצץ.
#   הסיבה: קנה הסדקים (140) עדין מדי לגודל הפירור; הסדקים איזוטרופיים ואינם נראים כשבר לאורך הסיב;
#   פירורי האפר בהירים ואחידים, בלי סדקים.
#   התיקון: חומרים חדשים (הקודמים נשארים בקובץ):
#   (1) ember_crumbs_v296 (עותק של v295): קנה סדקים גס (--scale), ומתיחה לאורך ציר אחד (--stretch) – סדקים מוארכים
#       כשבר עץ שנשרף לאורך הסיב; Bump חזק יותר (0.7); אבק האפר עד --avak (במקום 35%).
#   (2) ash_crumbs_v296 (עותק של v294): צבע הבסיס כפול --ash (כהה מעט), וסדקי Voronoi גסים ב-Bump – אפר דחוס ושבור, לא חצץ.
#   מקורות: גחלים ואפר על המערכה – תמיד א,ד; ב,ב; רמב"ם תמידין ומוספין ב,יב–יג. המרקם – הנחת מודל חזותית.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
SC = arg('--scale', 70.0); ST = arg('--stretch', 2.6); AV = arg('--avak', 0.20); ASH = arg('--ash', 0.82)
assert 20 <= SC <= 200 and 1 <= ST <= 5 and 0 <= AV <= 0.35 and 0.5 <= ASH <= 1
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v296' and not test: print('already v296'); sys.exit(0)
assert sc.get('model_version') == 'v295', sc.get('model_version')

ob = D.objects['fire__ember_crumbs_v274']
me = ob.data
assert [s.material.name for s in ob.material_slots] == ['ember_crumbs_v295', 'ash_crumbs_v294']
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]

def node(N, t, name, x, y):
    n = N.new(t); n.name = name; n.label = name; n.location = (x, y); return n

# (1) פירורי הגחלים
m = D.materials.get('ember_crumbs_v296') or D.materials['ember_crumbs_v295'].copy()
m.name = 'ember_crumbs_v296'
N = m.node_tree.nodes; L = m.node_tree.links
for n in [n for n in N if n.name.startswith('v296_')]: N.remove(n)
tc = N['v275_coord']; vor = N['v295_sedek']; nz = N['v295_raash']
mp = node(N, 'ShaderNodeMapping', 'v296_mesicha', -900, -300)
mp.inputs['Scale'].default_value = (1.0, 1.0 / ST, 1.0)
mp.inputs['Rotation'].default_value = (0.0, 0.0, 0.6)
L.new(tc.outputs['Object'], mp.inputs['Vector'])
L.new(mp.outputs['Vector'], vor.inputs['Vector'])
L.new(mp.outputs['Vector'], nz.inputs['Vector'])
vor.inputs['Scale'].default_value = SC
nz.inputs['Scale'].default_value = SC * 1.2
N['v295_sedek_ramp'].inputs['From Max'].default_value = 0.08
N['v295_bump'].inputs['Strength'].default_value = 0.7
N['v295_bump'].inputs['Distance'].default_value = 0.003
N['v295_avak_mask'].inputs['To Max'].default_value = AV
m['v296'] = f'סדקים גסים (קנה {SC}) ומוארכים (פי {ST}), Bump 0.7, אבק אפר עד {AV:.0%} (ממצא 130; מראה בלבד)'
ob.material_slots[0].material = m

# (2) פירורי האפר
a = D.materials.get('ash_crumbs_v296') or D.materials['ash_crumbs_v294'].copy()
a.name = 'ash_crumbs_v296'
N = a.node_tree.nodes; L = a.node_tree.links
for n in [n for n in N if n.name.startswith('v296_')]: N.remove(n)
bsdf = N['Principled BSDF']; mix = N['Mix']; tco = N['Texture Coordinate']; bp = N['Bump']; nz1 = N['Noise Texture.001']
mul = node(N, 'ShaderNodeMix', 'v296_hachaha', 200, 200); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
mul.inputs['Factor'].default_value = 1.0; mul.inputs[7].default_value = (ASH, ASH, ASH, 1)
L.new(mix.outputs[2], mul.inputs[6]); L.new(mul.outputs[2], bsdf.inputs['Base Color'])
v2 = node(N, 'ShaderNodeTexVoronoi', 'v296_sedek', -600, -500); v2.feature = 'DISTANCE_TO_EDGE'
v2.inputs['Scale'].default_value = SC * 0.8
L.new(tco.outputs['Object'], v2.inputs['Vector'])
r2 = node(N, 'ShaderNodeMapRange', 'v296_sedek_ramp', -400, -500)
r2.inputs['From Max'].default_value = 0.07
L.new(v2.outputs['Distance'], r2.inputs['Value'])
ad = node(N, 'ShaderNodeMath', 'v296_gova', -200, -400); ad.operation = 'MULTIPLY_ADD'
L.new(nz1.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.4
L.new(r2.outputs['Result'], ad.inputs[2])
L.new(ad.outputs['Value'], bp.inputs['Height'])
a['v296'] = f'אפר דחוס ושבור: צבע כפול {ASH}, סדקי Voronoi (קנה {SC*0.8:.0f}) ב-Bump (ממצא 130; מראה בלבד)'
ob.material_slots[1].material = a

assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v296'] = 'פירורי הגחלים והאפר: סדקים גסים ומוארכים, אפר כהה מעט (ember_crumbs_v296, ash_crumbs_v296); מראה בלבד'
if not test:
    sc['model_version'] = 'v296'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v296 ok', outp, SC, ST, AV, ASH)
