# v261 – סבב הענן 27.12.2026 13:35. מראה בלבד: פיזור אפר דק על גג המזבח סביב בסיס ערמת התפוח (ממצא 96).
# הממצא (בעין, V260a_tapuach_karov, ריצה 52092420666): שולי הערמה כבר רכים, אבל בדרום נשאר קו חוץ דק –
#   הגג שמסביב נקי לגמרי, ולכן גבול הערמה נקרא כקו. ערמת אפר אמיתית מפזרת אבק דק סביבה.
# התיקון: עצם נפרד tapuach_ash_scatter_v261 – טבעת שטוחה (רדיוס פנימי 1.6, חיצוני 3.5 – R_OUT+0.3 – ממרכז הערמה),
#   0.006 אמה מעל הגג (24.833) כדי שלא יהיו פאות חופפות (T-413). החומר: עותק של חומר הערמה (אותו גוון ואותה רצועת בסיס),
#   מעורבב בשקיפות לפי מרחק מן המרכז (מלא עד 2.25, אפס מ-R_OUT) כפול רעש בשתי קנות – כתמי אבק ולא עיגול.
#   הערמה עצמה, הגג והגזרים לא זזים (אסרט על תיבות). אין שינוי מידה.
# מקור: "החלו מעלין באפר על גבי התפוח" (תמיד ב,ב); "ותפוח היה באמצע המזבח" (תמיד ב,ב);
#   רמב"ם תמידין ומוספין ב,יג: "וגורפין את הדשן במגרפות מכל צדדי המזבח" (בודק v261 הערה 2). מראה האפר – החלטת עיצוב (M073).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v261_pizur_efer_gag.py work/model.blend [--test] [--out X.blend] [--rout 3.2]
import bpy, bmesh, sys, os, math
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
R_IN = 1.6; R_FULL = opt('--rfull', 2.25); R_OUT = opt('--rout', 3.2); DZ = 0.006
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v261' and not test: print('already v261'); sys.exit(0)
assert sc.get('model_version') == 'v260', sc.get('model_version')
mound = bpy.data.objects['tapuach_ash_mound']
def bbox(o):
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return tuple(round(min(v[i] for v in bb), 4) for i in range(3)) + tuple(round(max(v[i] for v in bb), 4) for i in range(3))
b0 = bbox(mound)
cx, cy = (b0[0] + b0[3]) / 2, (b0[1] + b0[4]) / 2
ROOF = b0[2]
assert abs(ROOF - 24.8333) < 0.01, ROOF
# גאומטריה: טבעת עם חלוקה רדיאלית (64 מגזרים, 10 טבעות)
me = bpy.data.meshes.new('tapuach_ash_scatter_v261')
bm = bmesh.new()
NS, NR = 64, 10
rows = []
for j in range(NR + 1):
    r = R_IN + (R_OUT + 0.3 - R_IN) * j / NR
    rows.append([bm.verts.new((r * math.cos(2 * math.pi * i / NS), r * math.sin(2 * math.pi * i / NS), 0)) for i in range(NS)])
for j in range(NR):
    for i in range(NS):
        bm.faces.new((rows[j][i], rows[j][(i + 1) % NS], rows[j + 1][(i + 1) % NS], rows[j + 1][i]))
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
ob = bpy.data.objects.new('tapuach_ash_scatter_v261', me)
ob.location = (cx, cy, ROOF + DZ)
for c in mound.users_collection: c.objects.link(ob)
ob.visible_shadow = False  # אבק דק אינו מטיל צל
# חומר: עותק של חומר הערמה + שקיפות לפי רדיוס ורעש
mat = bpy.data.materials['ash_T089_tapuach_v213'].copy(); mat.name = 'ash_scatter_v261'
nt = mat.node_tree; N = nt.nodes; L = nt.links
out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
bsdf = N['Principled BSDF']
tc = N.new('ShaderNodeTexCoord'); tc.name = 'v261_tc'
ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; ln.name = 'v261_r'
L.new(tc.outputs['Object'], ln.inputs[0])
fall = N.new('ShaderNodeMapRange'); fall.name = 'v261_fall'; fall.interpolation_type = 'SMOOTHSTEP'
fall.inputs['From Min'].default_value = R_FULL; fall.inputs['From Max'].default_value = R_OUT
fall.inputs['To Min'].default_value = 1.0; fall.inputs['To Max'].default_value = 0.0
L.new(ln.outputs['Value'], fall.inputs['Value'])
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v261_patch'; nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 6
L.new(tc.outputs['Object'], nz.inputs['Vector'])
nz2 = N.new('ShaderNodeTexNoise'); nz2.name = 'v261_grain'; nz2.inputs['Scale'].default_value = 18; nz2.inputs['Detail'].default_value = 4
L.new(tc.outputs['Object'], nz2.inputs['Vector'])
mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.name = 'v261_mix_noise'
L.new(nz.outputs['Fac'], mul.inputs[0]); L.new(nz2.outputs['Fac'], mul.inputs[1])
# הרדיוס מוזז ברעש: גבול לא עגול
sh = N.new('ShaderNodeMath'); sh.operation = 'MULTIPLY_ADD'; sh.name = 'v261_edge'
L.new(mul.outputs['Value'], sh.inputs[0]); sh.inputs[1].default_value = 2.6; sh.inputs[2].default_value = -0.55
a = N.new('ShaderNodeMath'); a.operation = 'ADD'; a.name = 'v261_alpha_raw'
L.new(fall.outputs['Result'], a.inputs[0]); L.new(sh.outputs['Value'], a.inputs[1])
al = N.new('ShaderNodeMapRange'); al.name = 'v261_alpha'; al.interpolation_type = 'SMOOTHSTEP'
al.inputs['From Min'].default_value = 0.35; al.inputs['From Max'].default_value = 0.95
L.new(a.outputs['Value'], al.inputs['Value'])
tr = N.new('ShaderNodeBsdfTransparent')
mix = N.new('ShaderNodeMixShader'); mix.name = 'v261_mix'
L.new(al.outputs['Result'], mix.inputs['Fac'])
L.new(tr.outputs[0], mix.inputs[1]); L.new(bsdf.outputs[0], mix.inputs[2])
L.new(mix.outputs[0], out.inputs['Surface'])
ob.data.materials.append(mat)
ob['v261'] = 'פיזור אפר דק על גג המזבח סביב בסיס התפוח (r %.2f–%.2f), כתמים לפי רעש; מראה בלבד (תמיד ב,ב)' % (R_FULL, R_OUT)
assert bbox(mound) == b0
if not test:
    sc['model_version'] = 'v261'
    sc['v261_note'] = 'tapuach_ash_scatter_v261: flat ring %.3f above roof around the ash mound, alpha falloff %.2f-%.2f x noise. New object, look only, no measure change.' % (DZ, R_FULL, R_OUT)
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v261', outp)
