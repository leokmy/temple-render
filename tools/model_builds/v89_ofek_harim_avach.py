# v89 – סוכן המודל, סבב תחנה 15.12.2026 (תחנת Windows). מראה בלבד: שום מידה, מקום או רשת של עצם קיים לא שונו.
# שימוש: python -X utf8 -I tools/model_builds/v89_ofek_harim_avach.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# ממצא 1 (פנורמת TP11 מבט על, ריצה 49516149188): באופק המערבי נראתה רצועה כחולה כ"ים". הסיבה: (א) קלף האופק של v35b
#   (ground_horizon_hills_T134, רצועת GPT ברדיוס 2600, פולט אור ומעורבב 45% לכחול-אובך) נקרא מגובה 90 אמה כמשטח מים כחלחל;
#   (ב) קרקע הנוף (ground_terrain) נגמרת בריבוע ±5200 אמה, ומעבר לו נראו השמים שמתחת לאופק.
#   ירושלים "הרים סביב לה" (תהלים קכה,ב). התיקון:
#   1. ground_ofek_harim_v89 – טבעת קרקע והרים רכים מקצה ground_terrain (הריבוע ±5200) ועד כ-39000 אמה (כ-19 ק"מ):
#      מתחילה מתחת לקרקע הקיימת (z ‎-200, נסתרת), עולה בקצה הריבוע לגובה הקרקע שם (פחות 4 אמות), ומשם לגבעות:
#      מערב, צפון ודרום – רמת ההרים סביב (‎+120..‎+260 אמה מעל הר הבית, הרי ירושלים כ-800–850 מ' מול כ-740 מ'),
#      מזרח – מעבר להר הזיתים (שכבר בתוך ground_terrain, ‎+125 אמה בכ-1000 אמה) המדבר יורד, ובקצה רכס הרי מואב הכחלחל.
#      חומר ground_ofek_v89 פרוצדורלי בלבד (בלי תמונות): אבן גיר בהירה, טרה-רוסה, עשב יבש זהוב, בתה ונקודות זית כהות.
#      לא מטיל צל (רחוק מכל עצם; לא משנה את אור הסצנה), נראה למצלמה, להחזרות ולאור מוחזר.
#   2. אובך מרחק (aerial perspective) בחומר ולא בנפח: קבוצת צמתים ohev_avach_v89 – לפי מרחק הצפייה (Camera Data),
#      f = 0.93*(1-exp(-(d-600)/11000)), לקרני מצלמה בלבד; צבע האובך = שמי העולם עצמם (Sky Texture באותן הגדרות
#      ובאותם מפתחות sun_elevation/sun_rotation, ובעוצמת ה-Background של העולם) בכיוון המבט, מורם לאופק. אין עלות Volume.
#      מוחל על ground_ofek_v89 ועל ground_earth (החומר של ground_terrain בלבד; עד 600 אמה מן המצלמה – אפס שינוי).
#   2א. הסיבה העיקרית (נמצאה בבדיקה): ברק פרנל של ground_earth בזווית שוחקת – Specular IOR Level 0.5 -> 0 (ובחומר החדש 0).
#   3. ground_horizon_hills_T134 – הוסתר מרינדור (לא נמחק; hide_render, הערה בעצם), כי הטבעת החדשה מחליפה אותו.
#   הבדיקה: הטבעת כולה מחוץ לרדיוס 4900 אמה (הר הבית ±250, העיר עד ±4627) ואינה חותכת שום עצם שאינו ground_* (BVH).
import bpy, bmesh, math, sys
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v89': print('already v89'); sys.exit(0)
assert sc.get('model_version') == 'v88', sc.get('model_version')
assert 'ground_ofek_harim_v89' not in bpy.data.objects
dg = bpy.context.evaluated_depsgraph_get()
TER = bpy.data.objects['ground_terrain']; HALF = 5200.0
tb = [TER.matrix_world @ Vector(c) for c in TER.bound_box]
assert abs(min(v.x for v in tb) + HALF) < 1 and abs(max(v.x for v in tb) - HALF) < 1, 'ground_terrain לא בריבוע ±5200'
ter_bvh = BVHTree.FromObject(TER, dg)   # ground_terrain בלי הורה ובמקומו (בדוק: matrix_world = יחידה)
assert TER.parent is None and all(abs(TER.matrix_world[i][j] - (1 if i == j else 0)) < 1e-6 for i in range(4) for j in range(4))

def edge_z(x, y):
    h = ter_bvh.ray_cast(Vector((x, y, 3000)), Vector((0, 0, -1)))
    return h[0].z if h[0] is not None else 0.0

def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def fbm(x, y, sc_, oct_=5):
    return noise.fractal(Vector((x * sc_, y * sc_, 0.37)), 0.55, 2.0, oct_, noise_basis='PERLIN_NEW')

def hills(th, r):
    c = math.cos(th)
    wE = max(0.0, c) ** 2                                  # מזרח: המדבר ומואב
    x, y = r * math.cos(th), r * math.sin(th)
    # הרים סביב (מערב/צפון/דרום): רמה של 120–260 אמה מעל הר הבית, גבעות רכות
    base = 120 + 110 * smooth(6000, 22000, r)
    nw = max(0.0, math.cos(th - math.radians(150))) ** 3 * 90 * smooth(9000, 16000, r)   # נבי סמואל בצפון-מערב, גבוה מעט
    h_rim = base + nw + 85 * fbm(x, y, 1 / 4200) + 22 * fbm(x + 7e3, y, 1 / 900, 4)
    # מזרח: ירידה למדבר יהודה, ובקצה רכס מואב (רחוק, בתוך האובך)
    h_e = -260 * smooth(5600, 14000, r) * (1 - smooth(22000, 30000, r)) + 120 * fbm(x, y, 1 / 3000) \
          + 520 * smooth(25000, 33000, r) - 20
    return (1 - wE) * h_rim + wE * h_e

NA = 720
D = [-150.0, 0.0] + [30.0 * (1.16 ** k) for k in range(48)]   # מרחק מקצה הריבוע; עד כ-37000
D = [d for d in D if d <= 36000] + [36000.0]
me = bpy.data.meshes.new('ground_ofek_harim_v89'); bm = bmesh.new()
grid = []; rmin = 1e9; zmax = -1e9
for i in range(NA):
    th = 2 * math.pi * i / NA; c, s = math.cos(th), math.sin(th)
    rsq = HALF / max(abs(c), abs(s))
    ez = edge_z((rsq - 2) * c, (rsq - 2) * s)
    col = []
    for d in D:
        r = rsq + d
        if d < 0: z = -200.0
        elif d == 0: z = ez - 4.0
        else:
            t = smooth(0, 1800, d); z = (1 - t) * (ez - 4.0) + t * hills(th, r)
            if d >= 30000: z = max(z, 320.0)          # שפת הטבעת גבוהה מכל מצלמה – אין שמים מתחת לאופק
        col.append(bm.verts.new((r * c, r * s, z))); rmin = min(rmin, r); zmax = max(zmax, z)
    grid.append(col)
for i in range(NA):
    a, b = grid[i], grid[(i + 1) % NA]
    for j in range(len(D) - 1):
        bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
bm.normal_update()
for fc in bm.faces:
    if fc.normal.z < 0: fc.normal_flip()
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
o = bpy.data.objects.new('ground_ofek_harim_v89', me); sc.collection.objects.link(o)
o.visible_shadow = False
o['v89'] = ('טבעת הרים סביב ירושלים (תהלים קכה,ב) מקצה ground_terrain (±5200) עד כ-39000 אמה; גבהים: הנחת מודל לפי טופוגרפיה '
            '(הרי ירושלים כ-800–850 מ\' מול הר הבית כ-740 מ\'; מזרח – מדבר יהודה והרי מואב). מראה בלבד.')
assert rmin >= 4900, rmin

# --- חומר הקרקע הרחוקה (פרוצדורלי בלבד) ---
def mk_haze_group():
    w = sc.world; wnt = w.node_tree; wsk = wnt.nodes['Sky Texture']; wbg = wnt.nodes['Background']
    g = bpy.data.node_groups.new('ohev_avach_v89', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    N = g.nodes; L = g.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    cam = N.new('ShaderNodeCameraData'); lp = N.new('ShaderNodeLightPath'); geo = N.new('ShaderNodeNewGeometry')
    def M(op, a=None, b=None, clamp=False):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        if a is not None and not hasattr(a, 'links'): n.inputs[0].default_value = a
        elif a is not None: L.new(a, n.inputs[0])
        if b is not None and not hasattr(b, 'links'): n.inputs[1].default_value = b
        elif b is not None: L.new(b, n.inputs[1])
        return n.outputs[0]
    d = M('MAXIMUM', M('SUBTRACT', cam.outputs['View Distance'], 600.0), 0.0)
    e = M('EXPONENT', M('DIVIDE', d, -11000.0))
    fog = M('MULTIPLY', M('MULTIPLY', M('SUBTRACT', 1.0, e), 0.93), lp.outputs['Is Camera Ray'])
    # כיוון המבט = ‎-Incoming, מורם לאופק (z לפחות 0.03) – צבע השמים שמעל האופק בכיוון זה
    neg = N.new('ShaderNodeVectorMath'); neg.operation = 'SCALE'; neg.inputs['Scale'].default_value = -1.0
    L.new(geo.outputs['Incoming'], neg.inputs[0])
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(neg.outputs[0], sep.inputs[0])
    cmb = N.new('ShaderNodeCombineXYZ'); L.new(sep.outputs['X'], cmb.inputs['X']); L.new(sep.outputs['Y'], cmb.inputs['Y'])
    L.new(M('MAXIMUM', sep.outputs['Z'], 0.03), cmb.inputs['Z'])
    nrm = N.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; L.new(cmb.outputs[0], nrm.inputs[0])
    sk = N.new('ShaderNodeTexSky'); sk.name = 'avach_sky'
    for p in ('sky_type', 'altitude', 'air_density', 'aerosol_density', 'ozone_density', 'sun_intensity', 'sun_size', 'sun_elevation', 'sun_rotation'):
        if hasattr(wsk, p): setattr(sk, p, getattr(wsk, p))
    sk.sun_disc = False
    L.new(nrm.outputs[0], sk.inputs['Vector'])
    em = N.new('ShaderNodeEmission'); em.name = 'avach_emission'; L.new(sk.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = wbg.inputs['Strength'].default_value
    mx = N.new('ShaderNodeMixShader'); L.new(fog, mx.inputs[0]); L.new(gi.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], go.inputs[0])
    # העתקת מפתחות השמש והעוצמה מן העולם (אותה תאורה בכל שעת יום)
    from bpy_extras import anim_utils
    ad = wnt.animation_data; ch = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    MAP = {'nodes["Sky Texture"].sun_elevation': (sk, 'sun_elevation', 'nodes["avach_sky"].sun_elevation'),
           'nodes["Sky Texture"].sun_rotation': (sk, 'sun_rotation', 'nodes["avach_sky"].sun_rotation'),
           'nodes["Background"].inputs[1].default_value': (em.inputs['Strength'], 'default_value', 'nodes["avach_emission"].inputs[1].default_value')}
    copied = {}
    for fc in ch.fcurves:
        if fc.data_path not in MAP: continue
        tgt, prop, dp = MAP[fc.data_path]
        for kp in fc.keyframe_points:
            setattr(tgt, prop, kp.co[1]); tgt.keyframe_insert(prop, frame=kp.co[0])
        copied[dp] = fc
    gad = g.animation_data; gch = anim_utils.action_get_channelbag_for_slot(gad.action, gad.action_slot)
    assert sorted(c.data_path for c in gch.fcurves) == sorted(copied), [c.data_path for c in gch.fcurves]
    for fc in gch.fcurves:
        src = copied[fc.data_path]; assert len(fc.keyframe_points) == len(src.keyframe_points)
        for kp, s_ in zip(fc.keyframe_points, src.keyframe_points): kp.interpolation = s_.interpolation
    print('haze keys copied', [(k, len(v.keyframe_points)) for k, v in copied.items()])
    return g

HZ = mk_haze_group()

def wrap_with_haze(m):
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
    lk = out.inputs['Surface'].links[0]; src = lk.from_socket; nt.links.remove(lk)
    gn = nt.nodes.new('ShaderNodeGroup'); gn.node_tree = HZ; gn.name = 'avach_v89'
    nt.links.new(src, gn.inputs[0]); nt.links.new(gn.outputs[0], out.inputs['Surface'])

m = bpy.data.materials.new('ground_ofek_v89'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
pb = N['Principled BSDF']; out = N['Material Output']
tc = N.new('ShaderNodeTexCoord'); geo = N.new('ShaderNodeNewGeometry')
def noise_n(scale, detail=4, rough=0.55, dist=0.0):
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist; L.new(tc.outputs['Object'], n.inputs['Vector']); return n
def ramp(src, stops):
    r = N.new('ShaderNodeValToRGB'); L.new(src, r.inputs['Fac']); e = r.color_ramp.elements
    e[0].position, e[0].color = stops[0]; e[1].position, e[1].color = stops[1]
    for p, c in stops[2:]: x = e.new(p); x.color = c
    return r
def mixc(fac, a, b):
    n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'
    if hasattr(fac, 'links'): L.new(fac, n.inputs['Factor'])
    else: n.inputs['Factor'].default_value = fac
    L.new(a, n.inputs['A']); L.new(b, n.inputs['B']); return n.outputs['Result']
LIME = (0.50, 0.46, 0.38, 1); TERRA = (0.30, 0.15, 0.08, 1); GRASS = (0.46, 0.36, 0.17, 1); BATHA = (0.16, 0.16, 0.09, 1); OLIVE = (0.06, 0.08, 0.035, 1)
n_soil = noise_n(0.0011, 6, 0.6)                  # כתמי טרה-רוסה מול גיר (קנה מידה ~1 ק"מ)
n_veg = noise_n(0.006, 5, 0.6, 0.4)                # עשב יבש מול בתה
n_dots = N.new('ShaderNodeTexVoronoi'); n_dots.inputs['Scale'].default_value = 0.035; L.new(tc.outputs['Object'], n_dots.inputs['Vector'])  # עצי זית בודדים
soil = ramp(n_soil.outputs['Fac'], [(0.40, TERRA), (0.62, LIME), (0.52, (0.42, 0.30, 0.20, 1))])
veg = ramp(n_veg.outputs['Fac'], [(0.42, GRASS), (0.60, BATHA)])
# שיפוע: במדרון תלול הסלע חשוף (מדרגות הגיר), במישור עשב ובתה
nz = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], nz.inputs[0])
slope = N.new('ShaderNodeMapRange'); L.new(nz.outputs['Z'], slope.inputs['Value'])
slope.inputs['From Min'].default_value = 0.93; slope.inputs['From Max'].default_value = 0.99   # 1 = מישור
c1 = mixc(0.55, soil.outputs['Color'], veg.outputs['Color'])
c2 = mixc(slope.outputs['Result'], soil.outputs['Color'], c1)
dots = N.new('ShaderNodeMapRange'); L.new(n_dots.outputs['Distance'], dots.inputs['Value'])
dots.inputs['From Min'].default_value = 0.16; dots.inputs['From Max'].default_value = 0.30
dinv = N.new('ShaderNodeMath'); dinv.operation = 'SUBTRACT'; dinv.inputs[0].default_value = 1.0; L.new(dots.outputs['Result'], dinv.inputs[1])
dsc = N.new('ShaderNodeMath'); dsc.operation = 'MULTIPLY'; dsc.inputs[1].default_value = 0.75; L.new(dinv.outputs[0], dsc.inputs[0])
olive = N.new('ShaderNodeRGB'); olive.outputs[0].default_value = OLIVE
col = mixc(dsc.outputs[0], c2, olive.outputs[0])
L.new(col, pb.inputs['Base Color']); pb.inputs['Roughness'].default_value = 0.95
pb.inputs['Specular IOR Level'].default_value = 0.0   # קרקע מחוספסת: בלי ברק פרנל בזווית שוחקת (ה"ים")
bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; bump.inputs['Distance'].default_value = 2.0
L.new(n_veg.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], pb.inputs['Normal'])
wrap_with_haze(m)
me.materials.append(m)

# אובך גם על ground_terrain (החומר ground_earth משמש רק אותו)
ge = bpy.data.materials['ground_earth']
assert [ob.name for ob in bpy.data.objects if ob.type == 'MESH' and any(s.material == ge for s in ob.material_slots)] == ['ground_terrain']
wrap_with_haze(ge)
# הסיבה העיקרית ל"ים": בזווית שוחקת (1°–3° מתחת לאופק, 2000–5000 אמה) ה-Principled של ground_earth (Specular IOR Level 0.5,
# Roughness 1) החזיר את השמים הכחולים בפרנל – רצועה כחלחלה שנקראת כמים. אדמה וסלע יבשים כמעט אינם מבריקים: 0.
_pe = next(n for n in ge.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
print('ground_earth specular', _pe.inputs['Specular IOR Level'].default_value, '-> 0')
_pe.inputs['Specular IOR Level'].default_value = 0.0

# קלף האופק הישן – מוסתר מרינדור (לא נמחק)
T134 = bpy.data.objects['ground_horizon_hills_T134']; T134.hide_render = True
T134['v89'] = 'הוסתר מרינדור ב-v89: נקרא מגובה כרצועת "ים" כחלחלה (TP11); הוחלף בטבעת ground_ofek_harim_v89 ובאובך'

# בדיקת חדירה: הטבעת אינה חותכת שום עצם שאינו ground_* (ובפרט שום עצם של המקדש, החומות או הר הבית)
dg = bpy.context.evaluated_depsgraph_get()
rb = BVHTree.FromObject(o, dg); hits = []
for ob in bpy.data.objects:
    if ob.type != 'MESH' or ob.name.startswith('ground') or ob.hide_render: continue
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    if max(max(abs(v.x), abs(v.y)) for v in bb) < 4890: continue      # כולו בתוך רדיוס שהטבעת אינה מגיעה אליו
    e = ob.evaluated_get(dg); mm = e.to_mesh(); vs = [e.matrix_world @ v.co for v in mm.vertices]; ps = [tuple(p.vertices) for p in mm.polygons]; e.to_mesh_clear()
    if ps and rb.overlap(BVHTree.FromPolygons(vs, ps)): hits.append(ob.name)
assert not hits, hits
sc['model_version'] = 'v89'
sc['v89_note'] = ('Horizon: ground_ofek_harim_v89 (procedural hills ring from the ground_terrain edge to ~39000 amot, material ground_ofek_v89), '
                  'distance haze node group ohev_avach_v89 (camera rays, sky-coloured, keyed like the world sky) on ground_ofek_v89 and ground_earth; '
                  'ground_horizon_hills_T134 hidden from render. Look only; no measured object changed.')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v89: ring rmin %.0f zmax %.0f polys %d; no intersections' % (rmin, zmax, len(me.polygons)))
