# v153 – סבב הענן 19.12.2026 23:35, מן תת-המשימה cloud-medura-lehavot (שם נכתב כ-v152 על v151; הוסב ל-v153 על v152 – נר החרס). מראה בלבד: שום מידה ושום קודקוד קיים לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v153_lehavot_medura_tzura.py work/model.blend [--test] [--out X.blend]
#   (בלי --out שומר במקומו; --test – לא בודק/מעדכן גרסה, לבדיקות A/B)
#
# ממצא 38 (TP23): להבות המדורה בלשכת המדורה שבבית המוקד נראו כרסיסי זכוכית לבנבנים – 19 לשונות עבות (v65),
#   כל אחת גליל פחוס אטום כמעט, עם פליטה חזקה שנשרפת ללבן ב-AgX. A/B בחומר (ab38), בנפח (ab39) ובאור ובחשיפה (ab40)
#   מיצו את מה שאפשר בלי לגעת בצורה (T-561 מגביל את L_moked_medura ל-400W). המסקנה שם: לשנות את צורת הלשונות.
# התיקון:
#   (א) הלשונות של v65 (fire__moked_medura_lehavot_v65) מוסתרות ברינדור ונשארות בקובץ (לא מוחקים) – כמו הקונוסים של v56.
#   (ב) עצם חדש fire__moked_medura_lehavot_v153: 41 לשונות (אחרי סינון השפה; בתת-המשימה 46–47) – סרטים דקים ושטוחים (רוחב 0.025–0.07, עובי כשליש), מתעקלות
#       בצורת S שהולכת וגדלה כלפי מעלה, קצה מתחדד ומתכופף; חלקן בזוגות מבסיס אחד (התפצלות). הגבוהות במרכז (עד 0.86),
#       הנמוכות והקצרות בשוליים. כולן בתוך שטח ערש הגחלים ובגובה ≤ 0.9 מעל בסיס הנפח (כמו v53/v62/v65).
#   (ג) חומר חדש moked_medura_tongue_v153: הגוון לפי הגובה ולפי הזווית – ליבה צהובה-לבנה בבסיס ובמרכז הסרט, כתום בגוף,
#       אדום כהה בשוליים ובקצה (כך נראית אש אמיתית: שוליים כהים ושקופים, ליבה בהירה). פליטה נמוכה מ-v65 (2.4→0.5 במקום 4.5→1),
#       כדי שהסרטים החופפים לא יישרפו ללבן; שקיפות רכה בשוליים (facing בחזקה) ונפרמת בקצה לפי רעש מתוח אנכית.
#   המקום, הגובה המרבי, אור L_moked_medura והנפח v62 לא שונו. מקור למקום ולגובה כמו v65: משנה שבת א,יא ("במדורת בית המוקד");
#   תמיד א,א; מידות א,ו; פירוש המשניות לרמב"ם שם ולתמיד ג,ג (תיקון הבודק 23:46: מידות א,ז עוסקת בשערי בית המוקד ואין בה מדורה). הגובה ≤ 0.9 – הנחת מודל (v53). צורת הלהבה עצמה – מראה בלבד, בלי מידה.
import bpy, bmesh, sys, math, random

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v153' and not test: print('already v153'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v152', sc.get('model_version')


def bbw(o):
    cs = [o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
    return [min(c[i] for c in cs) for i in range(3)], [max(c[i] for c in cs) for i in range(3)]


bed = D.objects['fire__moked_medura_bed']; vol = D.objects['fire__moked_medura_vol_v62']
old = D.objects['fire__moked_medura_lehavot_v65']
qa, qb = bbw(bed); cx, cy = (qa[0] + qb[0]) / 2, (qa[1] + qb[1]) / 2
Z0 = bbw(vol)[0][2]
R = min(qb[0] - qa[0], qb[1] - qa[1]) / 2 - 0.2
HMAX = 0.86
# תיקון הסבב (23:35): ערש הגחלים נכנס מתחת לשפת המסיבה (mesiba_v60_kotlim, ראשה ב-z 17.0 מעל x > -178.95).
# shot_audit מצא חדירה של הלשונות לשפה (גם ב-v65 – 270 קודקודים). לכן: גבול XLIM – קרן אופקית מן הערש אל השפה, פחות מרווח;
# לשון שאחד מקודקודיה עובר אותו – לא נבנית (נמחקת מן ה-bmesh מיד אחרי שנבנתה).
from mathutils import Vector as _V
_k = D.objects['mesiba_v60_kotlim']; _dg = bpy.context.evaluated_depsgraph_get()
_bv = __import__('mathutils').bvhtree.BVHTree.FromObject(_k, _dg); _ki = _k.matrix_world.inverted()
_xs = []
for _yy in [qa[1] + (qb[1] - qa[1]) * i / 10 for i in range(11)]:
    for _zz in (Z0 + 0.02, Z0 + 0.15, Z0 + 0.3):
        _o = _ki @ _V((cx, _yy, _zz)); _d = (_ki.to_3x3() @ _V((1, 0, 0))).normalized()
        _h = _bv.ray_cast(_o, _d)
        if _h[0] is not None: _xs.append((_k.matrix_world @ _h[0]).x)
XLIM = (min(_xs) if _xs else qb[0]) - 0.04
print('XLIM', round(XLIM, 3), len(_xs))
rnd = random.Random(152)  # הזרע של תת-המשימה – אותן לשונות
bm = bmesh.new(); hl = bm.verts.layers.float.new('h')
RINGS, SEGS = 18, 8


def tongue(bx, by, H, w0, asp, rot, lean, amp, freq, ph, curl, seed):
    jit = random.Random(seed); prev = None; first = None; made = []
    dx, dy = math.cos(rot + math.pi / 2), math.sin(rot + math.pi / 2)    # כיוון העיקול – ניצב לרוחב הסרט
    for i in range(RINGS + 1):
        t = i / RINGS
        # רוחב: מתרחב מעט מעל הבסיס ומתחדד מהר לקצה דק
        rad = w0 * (math.sin(math.pi * (0.12 + 0.88 * t)) ** 0.6) * (1.0 - t) ** 0.9
        s = amp * t ** 1.3 * math.sin(ph + freq * t * math.pi) + curl * t ** 4   # S שגדל כלפי מעלה, וקצה מתכופף
        ox = lean * t * t * H * math.cos(rot) + s * dx
        oy = lean * t * t * H * math.sin(rot) + s * dy
        th = rot + 0.6 * math.sin(ph * 0.7 + t * 3.0) * t                       # פיתול קל של הסרט
        ring = []
        for j in range(SEGS):
            a = 2 * math.pi * j / SEGS
            rj = 1.0 + 0.25 * t * (jit.random() - 0.5)
            lx, ly = rad * rj * math.cos(a), rad * rj * asp * math.sin(a)
            v = bm.verts.new((bx + ox + lx * math.cos(th) - ly * math.sin(th),
                              by + oy + lx * math.sin(th) + ly * math.cos(th), Z0 + 0.01 + t * H))
            v[hl] = t; ring.append(v); made.append(v)
        if prev:
            for j in range(SEGS):
                bm.faces.new((prev[j], prev[(j + 1) % SEGS], ring[(j + 1) % SEGS], ring[j]))
        else:
            first = ring
        prev = ring
    bm.faces.new(list(reversed(first)))
    if max(v.co.x for v in made) > XLIM:
        bmesh.ops.delete(bm, geom=made, context='VERTS'); return 0
    return 1


NB = 30; n = 0
for k in range(NB):
    ang = rnd.uniform(0, 2 * math.pi); rr = R * (0.05 + 0.95 * math.sqrt(rnd.random()))
    bx, by = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
    core = 1.0 - 0.6 * rr / R
    H = min(HMAX, rnd.uniform(0.28, 0.86) * core + 0.08)
    w0 = rnd.uniform(0.035, 0.07) * (0.7 + 0.5 * core)
    rot = rnd.uniform(0, math.pi)
    # נוטות מעט פנימה – אש נמשכת אל מרכז המדורה
    inward = math.atan2(cy - by, cx - bx)
    lean = rnd.uniform(0.0, 0.10) * (rr / R)
    forks = 2 if rnd.random() < 0.55 else 1
    for fk in range(forks):
        Hk = H if fk == 0 else H * rnd.uniform(0.45, 0.75)
        n += tongue(bx + (0 if fk == 0 else rnd.uniform(-0.03, 0.03)), by + (0 if fk == 0 else rnd.uniform(-0.03, 0.03)),
               Hk, w0 * (1.0 if fk == 0 else 0.7), rnd.uniform(0.25, 0.40), inward if fk == 0 else inward + rnd.uniform(-0.8, 0.8),
               lean * (1 if fk == 0 else -1.5), rnd.uniform(0.03, 0.08), rnd.uniform(1.2, 2.4), rnd.uniform(0, 6.28),
               rnd.uniform(-0.05, 0.05), 1000 + k * 2 + fk)
me = D.meshes.new('fire__moked_medura_lehavot_v153'); bm.to_mesh(me); bm.free()

mat = D.materials.new('moked_medura_tongue_v153'); mat.use_nodes = True
nt = mat.node_tree; N = nt.nodes; Lk = nt.links
for x in list(N): N.remove(x)
out = N.new('ShaderNodeOutputMaterial')
at_ = N.new('ShaderNodeAttribute'); at_.attribute_name = 'h'; at_.attribute_type = 'GEOMETRY'
tc = N.new('ShaderNodeTexCoord')
mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 1.0, 0.3)   # רעש מתוח אנכית – פרימה בפסים
Lk.new(tc.outputs['Object'], mp.inputs['Vector'])
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14.0; nz.inputs['Detail'].default_value = 3.0
Lk.new(mp.outputs['Vector'], nz.inputs['Vector'])
lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5


def M(op, a, b=None):
    m = N.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: Lk.new(v, m.inputs[i])
    return m.outputs[0]


h = at_.outputs['Fac']
face = M('SUBTRACT', 1.0, lw.outputs['Facing'])          # 1 במרכז הסרט, 0 בשוליים
edge = M('POWER', M('MAXIMUM', face, 0.0), 0.8)           # שוליים רכים
ragged = M('ADD', h, M('MULTIPLY', M('SUBTRACT', nz.outputs['Fac'], 0.5), 0.5))
alpha = M('MULTIPLY', M('POWER', M('MAXIMUM', M('SUBTRACT', 1.0, ragged), 0.0), 0.5), M('MULTIPLY', edge, 1.0))
alpha = M('MINIMUM', M('MAXIMUM', alpha, 0.0), 1.0)
# מיקום בגוון: גובה + שוליים (שוליים וקצה – אדום; מרכז ובסיס – צהוב)
cpos = M('MINIMUM', M('ADD', M('MULTIPLY', h, 0.75), M('MULTIPLY', M('SUBTRACT', 1.0, face), 0.45)), 1.0)
ramp = N.new('ShaderNodeValToRGB'); Lk.new(cpos, ramp.inputs['Fac'])
e = ramp.color_ramp.elements
e[0].position = 0.0; e[0].color = (1.0, 0.62, 0.16, 1)     # ליבה: צהוב חם (AgX מסיט כתום רווי לורוד – לכן לצהוב)
e[1].position = 1.0; e[1].color = (0.45, 0.04, 0.0, 1)     # שוליים וקצה: אדום כהה
e.new(0.35).color = (1.0, 0.28, 0.02, 1)                    # גוף: כתום
e.new(0.70).color = (0.70, 0.07, 0.0, 1)                   # כתום-אדום
em = N.new('ShaderNodeEmission'); Lk.new(ramp.outputs['Color'], em.inputs['Color'])
Lk.new(M('ADD', M('MULTIPLY', M('SUBTRACT', 1.0, h), 1.2), 0.4), em.inputs['Strength'])
tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
Lk.new(alpha, mx.inputs['Fac']); Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(em.outputs[0], mx.inputs[2])
Lk.new(mx.outputs[0], out.inputs['Surface'])
mat['v153'] = 'ממצא 38: גוון לפי גובה ושוליים (צהוב→כתום→אדום כהה), פליטה 2.4→0.5, שקיפות רכה בשוליים ונפרמת בקצה ברעש מתוח'
me.materials.append(mat)
tg = D.objects.new('fire__moked_medura_lehavot_v153', me); vol.users_collection[0].objects.link(tg)
tg.visible_shadow = False
tg['version'] = 'v153'
tg['source'] = 'משנה שבת א,יא ("ומאחיזין את האור במדורת בית המוקד"); תמיד א,א ("ומדורה היתה שם"); מידות א,ו ופירוש המשניות לרמב"ם שם ולתמיד ג,ג – מקום'
tg['design'] = '%d לשונות דקות ומתעקלות מעל ערש הגחלים, גובה ≤ %.2f (≤ 0.9 – הנחת מודל, v53) – ממצא 38, מראה בלבד' % (n, HMAX)

old.hide_render = True; old.hide_viewport = True
old['v153'] = 'מוסתר ברינדור – הוחלף ב-fire__moked_medura_lehavot_v153 (ממצא 38); נשאר בקובץ'

bpy.context.view_layer.update()
ta, tb = bbw(tg)
print('tongues', n, [round(x, 2) for x in ta], [round(x, 2) for x in tb], 'max h', round(tb[2] - Z0, 3), 'faces', len(me.polygons))
assert tb[0] <= XLIM + 1e-4 and tb[2] - Z0 <= 0.9 + 1e-3 and qa[0] - 0.05 <= ta[0] and tb[0] <= qb[0] + 0.05 and qa[1] - 0.05 <= ta[1] and tb[1] <= qb[1] + 0.05
if not test:
    sc['model_version'] = 'v153'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v153 ok', outp)
