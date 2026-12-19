# v154 – סבב הענן 20.12.2026 01:34. מראה בלבד: שום מידה ושום קודקוד קיים לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v154_gechalim_bsis_esh.py work/model.blend [--test] [--out X.blend]
#
# ממצא 38, המשך (הבא בתור מ-v153, TP23f): 41 הלשונות של v153 עומדות כל אחת לבדה על ערש שטוח (fire__moked_medura_bed,
#   תיבה 2.2x2.2 בגובה 0.18) – נראות כלהבים נפרדים שננעצו בלוח, בלי גחלים ובלי גוף אש משותף.
# התיקון:
#   (א) עצם חדש fire__moked_medura_gechalim_v154: כ-220 גחלים – גושים קטנים לא סדירים (0.03–0.09), צפופים במרכז
#       ומתמעטים לשוליים, בערימה נמוכה (≤ 0.14 מעל ראש הערש) על ראש הערש. חומר moked_gechalim_v154: פחם כהה וזוהר
#       כתום-אדום בסדקים (Voronoi), חזק יותר בתחתית הגחל ובמרכז הערימה.
#   (ב) עצם חדש fire__moked_medura_bsis_v154: "גוף אש" נמוך – כיפה פחוסה ושקופה (גובה ≤ 0.16) מעל מרכז הערימה, בפליטה כתומה
#       רכה שדועכת לשוליים ולמעלה, כדי שהלשונות ייצאו מתוך אש אחת.
#   (ג) תיבת הנפח fire__moked_medura_vol_v62 מוסתרת ברינדור ונשארת בקובץ (לא מוחקים): A/B 640x360 מ-CK1b עם מרקמים –
#       הנפח עומד לפני הגחלים והלשונות ומכסה אותם בערפל בהיר, ושפת התיבה נראתה כקו זכוכית אופקי (הבא בתור (2) מ-v153).
#       בלי הנפח הגחלים והכתלים נקיים, והלשונות של v153 עושות את עבודת האש. האור L_moked_medura לא שונה.
#   שניהם בתוך שטח הערש ומשמאל ל-XLIM (שפת המסיבה, כמו v153), ובתוך תיבת הנפח v62 (גובה ≤ 0.9). האור L_moked_medura לא שונה.
#   מקור למקום כמו v65/v153: משנה שבת א,יא ("במדורת בית המוקד"); תמיד א,א ("ומדורה היתה שם"); מידות א,ו ופירוש המשניות לרמב"ם.
#   גחלים במדורה – תמיד א,א ("ומדורה היתה שם") ומשנה שבת שם; צורתם – מראה בלבד, בלי מידה.
import bpy, bmesh, sys, math, random
from mathutils import Vector as V, bvhtree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v154' and not test: print('already v154'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v153', sc.get('model_version')


def bbw(o):
    cs = [o.matrix_world @ V(c) for c in o.bound_box]
    return [min(c[i] for c in cs) for i in range(3)], [max(c[i] for c in cs) for i in range(3)]


bed = D.objects['fire__moked_medura_bed']; vol = D.objects['fire__moked_medura_vol_v62']
qa, qb = bbw(bed); cx, cy = (qa[0] + qb[0]) / 2, (qa[1] + qb[1]) / 2
Z0 = qb[2]                       # ראש הערש
R = min(qb[0] - qa[0], qb[1] - qa[1]) / 2 - 0.12
# XLIM – כמו v153: קרן אופקית מן הערש אל שפת המסיבה, פחות מרווח
_k = D.objects['mesiba_v60_kotlim']; _dg = bpy.context.evaluated_depsgraph_get()
_bv = bvhtree.BVHTree.FromObject(_k, _dg); _ki = _k.matrix_world.inverted()
_xs = []
for _yy in [qa[1] + (qb[1] - qa[1]) * i / 10 for i in range(11)]:
    for _zz in (Z0 + 0.02, Z0 + 0.1, Z0 + 0.2):
        _o = _ki @ V((cx, _yy, _zz)); _d = (_ki.to_3x3() @ V((1, 0, 0))).normalized()
        _h = _bv.ray_cast(_o, _d)
        if _h[0] is not None: _xs.append((_k.matrix_world @ _h[0]).x)
XLIM = (min(_xs) if _xs else qb[0]) - 0.06
print('XLIM', round(XLIM, 3), len(_xs))

rnd = random.Random(154)

# ---- (א) גחלים ----
bm = bmesh.new(); hot = bm.verts.layers.float.new('hot')
n = 0
for k in range(400):
    if n >= 220: break
    ang = rnd.uniform(0, 2 * math.pi); rr = R * math.sqrt(rnd.random()) ** 1.3
    x, y = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
    core = 1.0 - rr / R
    s = rnd.uniform(0.03, 0.09)
    if x + s > XLIM: continue
    pile = 0.08 * core ** 1.5                       # ערימה נמוכה, גבוהה במרכז
    z = Z0 + pile * rnd.random() + s * 0.35
    g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s)['verts']
    sx, sy, sz = rnd.uniform(0.8, 1.4), rnd.uniform(0.7, 1.2), rnd.uniform(0.45, 0.75)
    rz = rnd.uniform(0, math.pi)
    for v in g:
        p = v.co * (1 + 0.25 * (rnd.random() - 0.5))
        p = V((p.x * sx, p.y * sy, p.z * sz))
        p = V((p.x * math.cos(rz) - p.y * math.sin(rz), p.x * math.sin(rz) + p.y * math.cos(rz), p.z))
        v.co = V((x, y, z)) + p
        v[hot] = max(0.0, min(1.0, 0.35 + 0.65 * core - 2.0 * max(0.0, v.co.z - Z0 - 0.06)))
    if max(v.co.x for v in g) > XLIM or max(v.co.z for v in g) > Z0 + 0.14 or min(v.co.z for v in g) < Z0 - 0.02:
        bmesh.ops.delete(bm, geom=g, context='VERTS'); continue
    n += 1
me = D.meshes.new('fire__moked_medura_gechalim_v154'); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = False

mat = D.materials.new('moked_gechalim_v154'); mat.use_nodes = True
nt = mat.node_tree; N = nt.nodes; L = nt.links
for x in list(N): N.remove(x)
out = N.new('ShaderNodeOutputMaterial')
bs = N.new('ShaderNodeBsdfPrincipled')
bs.inputs['Base Color'].default_value = (0.025, 0.02, 0.018, 1); bs.inputs['Roughness'].default_value = 0.9
tc = N.new('ShaderNodeTexCoord')
vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 45.0
L.new(tc.outputs['Object'], vo.inputs['Vector'])
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0
L.new(tc.outputs['Object'], nz.inputs['Vector'])
at_ = N.new('ShaderNodeAttribute'); at_.attribute_name = 'hot'; at_.attribute_type = 'GEOMETRY'


def M(op, a, b=None):
    m = N.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: L.new(v, m.inputs[i])
    return m.outputs[0]


crack = M('SUBTRACT', 1.0, M('MINIMUM', M('MULTIPLY', vo.outputs['Distance'], 14.0), 1.0))   # 1 בסדק
glow = M('MULTIPLY', M('MAXIMUM', crack, M('MULTIPLY', nz.outputs['Fac'], 0.3)), at_.outputs['Fac'])
ramp = N.new('ShaderNodeValToRGB'); L.new(glow, ramp.inputs['Fac'])
e = ramp.color_ramp.elements
e[0].position = 0.4; e[0].color = (0.0, 0.0, 0.0, 1)
e[1].position = 1.0; e[1].color = (1.0, 0.55, 0.12, 1)
e.new(0.7).color = (0.45, 0.04, 0.0, 1)
L.new(ramp.outputs['Color'], bs.inputs['Emission Color'])
bs.inputs['Emission Strength'].default_value = 2.4
L.new(bs.outputs[0], out.inputs['Surface'])
mat['v154'] = 'ממצא 38: פחם כהה וזוהר כתום-אדום בסדקים (Voronoi), לפי חום הגחל (מרכז ותחתית)'
me.materials.append(mat)
gc = D.objects.new('fire__moked_medura_gechalim_v154', me); vol.users_collection[0].objects.link(gc)
gc['version'] = 'v154'
gc['source'] = 'משנה שבת א,יא ("ומאחיזין את האור במדורת בית המוקד"); תמיד א,א ("ומדורה היתה שם"); מידות א,ו ופירוש המשניות לרמב"ם – מקום'
gc['design'] = '%d גחלים בערימה נמוכה (≤ 0.14) על ראש ערש הגחלים – ממצא 38, מראה בלבד' % n

# ---- (ב) גוף אש נמוך ----
RB, HB = min(R * 0.75, (XLIM - cx - 0.02) / 1.12), 0.16
bm = bmesh.new(); hb = bm.verts.layers.float.new('h')
g = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=10, radius=1.0)['verts']
for v in g:
    zz = max(v.co.z, 0.0)
    w = 1.0 + 0.12 * math.sin(5 * math.atan2(v.co.y, v.co.x))
    v.co = V((cx + v.co.x * RB * w, cy + v.co.y * RB * w, Z0 + 0.005 + zz * HB))
    v[hb] = zz
mb = D.meshes.new('fire__moked_medura_bsis_v154'); bm.to_mesh(mb); bm.free()
for p in mb.polygons: p.use_smooth = True
m2 = D.materials.new('moked_bsis_esh_v154'); m2.use_nodes = True
N = m2.node_tree.nodes; L = m2.node_tree.links
for x in list(N): N.remove(x)
out = N.new('ShaderNodeOutputMaterial')
at_ = N.new('ShaderNodeAttribute'); at_.attribute_name = 'h'; at_.attribute_type = 'GEOMETRY'
lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.4
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 1.0, 0.35)
L.new(tc.outputs['Object'], mp.inputs['Vector'])
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6.0; nz.inputs['Detail'].default_value = 2.0
L.new(mp.outputs['Vector'], nz.inputs['Vector'])
face = M('SUBTRACT', 1.0, lw.outputs['Facing'])
alpha = M('MULTIPLY', M('MULTIPLY', M('POWER', M('MAXIMUM', face, 0.0), 1.2), M('SUBTRACT', 1.0, at_.outputs['Fac'])), 0.55)
alpha = M('MINIMUM', M('MAXIMUM', M('MULTIPLY', alpha, M('ADD', 0.5, nz.outputs['Fac'])), 0.0), 1.0)
em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.36, 0.05, 1)
L.new(M('ADD', 0.4, M('MULTIPLY', M('SUBTRACT', 1.0, at_.outputs['Fac']), 1.1)), em.inputs['Strength'])
tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
L.new(alpha, mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], out.inputs['Surface'])
m2['v154'] = 'ממצא 38: גוף אש נמוך – פליטה כתומה רכה, שקיפות בשוליים ולמעלה'
mb.materials.append(m2)
bo = D.objects.new('fire__moked_medura_bsis_v154', mb); vol.users_collection[0].objects.link(bo)
bo.visible_shadow = False
bo['version'] = 'v154'
bo['source'] = gc['source']
bo['design'] = 'גוף אש נמוך (≤ %.2f) מעל מרכז הגחלים, שממנו יוצאות הלשונות של v153 – ממצא 38, מראה בלבד' % HB

vol.hide_render = True
vol['v154'] = 'מוסתר ברינדור – ערפל בהיר לפני הגחלים וקו זכוכית בשפת התיבה (ממצא 38); נשאר בקובץ, והוא גבול הגובה לגחלים ולגוף האש'
bpy.context.view_layer.update()
fa, fb = bbw(vol)
for o in (gc, bo):
    a, b = bbw(o)
    print(o.name, [round(x, 2) for x in a], [round(x, 2) for x in b])
    assert b[0] <= XLIM + 1e-4 and a[0] >= qa[0] - 0.02 and a[1] >= qa[1] - 0.02 and b[1] <= qb[1] + 0.02, o.name
    assert b[2] <= fb[2] and b[2] - Z0 <= 0.9 and a[2] >= Z0 - 0.025, o.name
print('gechalim', n, 'faces', len(me.polygons), 'bsis faces', len(mb.polygons))
if not test:
    sc['model_version'] = 'v154'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v154 ok', outp)
