# v60 – הבזיכין על השולחן כרמב"ם (T-687), שני השולחנות במערב הכבש (T-689), עמוד העשן מרחוק (T-676),
#        המסיבה שתחת המקדש ובית הטבילה (T-678 / T-592).
# סוכן א, לילה לג, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v60_bazichin_shulchanot_mesiba.py work/model.blend   (שומר את הקובץ במקומו)
#
# מקורות (נוסח data/texts, ספריא – אומת בסבב הזה):
#  - רמב"ם תמידין ומוספין ה,ב: "ונותנין בצד כל מערכה כלי שיש בו קמץ לבונה ... ושולים היו לבזיכין כדי שיניחום על השולחן".
#    ה,ט: "וישאר בין שני הקצוות ריוח באמצע". מנחות יא,ה – אבא שאול: "שם היו נותנין שני בזיכי לבונה" (בריווח שבין המערכות).
#  - שקלים ו,ד; רמב"ם בית הבחירה ב,טו: "ושני שלחנות היו במערב הכבש אחד של שיש שנותנין עליו את האיברים ואחד של כסף
#    שנותנין עליו כלי השרת".
#  - יומא כא,ב; אבות ה,ה – עמוד העשן.
#  - תמיד א,א; מידות א,ט: "יוצא והולך לו במסבה ההולכת תחת הבירה, והנרות דולקים מכאן ומכאן, עד שהוא מגיע לבית הטבילה".
#    רמב"ם בית הבחירה ה,יא: "הולך במסבה ההולכת תחת המקדש כולו והנרות דולקות מכאן ומכאן עד שמגיע לבית הטבילה. ומדורה
#    היתה שם. ובית הכסא של כבוד". הכרעה כרמב"ם – המסיבה עוברת תחת המקדש (דרומה, תחת העזרה), לא רק תחת "הבירה".
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v60': print('already v60'); sys.exit(0)
assert sc.get('model_version') == 'v59', sc.get('model_version')
T = 1 / 6

col = D.collections.get('v60_night33') or D.collections.new('v60_night33')
if col.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(col)


def W(o): return [o.matrix_world @ v.co for v in o.data.vertices]


def bbx(n):
    q = W(D.objects[n]); return [min(v[i] for v in q) for i in range(3)], [max(v[i] for v in q) for i in range(3)]


def mk(name, bm, mat, props):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = D.objects.new(name, me); col.objects.link(o)
    for k, v in props.items(): o[k] = v
    o['version'] = 'v60'
    return o


def box(bm, c0, c1):
    m = Matrix.Translation(((c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2, (c0[2] + c1[2]) / 2)) @ Matrix.Diagonal(
        (c1[0] - c0[0], c1[1] - c0[1], c1[2] - c0[2], 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def mat(name, color, rough=0.5, metal=0.0, emit=None, strength=0.0):
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*color, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = (*emit, 1); p.inputs['Emission Strength'].default_value = strength
    return m


# ================= 1. T-687 – הבזיכין בריווח שבין המערכות =================
b1, b2 = bbx('lechem_hapanim'); x0 = (b1[0] + b2[0]) / 2; yc = (b1[1] + b2[1]) / 2
SURF = b1[2]                                   # משטח השולחן (תחתית החלות)
lo = D.objects['lechem_hapanim']
gap_l = max(v.x for v in W(lo) if v.x < x0); gap_r = min(v.x for v in W(lo) if v.x > x0)   # ±0.175 – הריווח (2 טפחים + שוליים)
moved = {}
_bz0 = W(D.objects['bazichin']); zb = min(v.z for v in _bz0)       # תחתית הבזך – שוליו
for side, sg in (('L', -1), ('R', 1)):
    bz = [v for v in _bz0 if (v.x < x0) == (sg < 0)]
    cx = (max(v.x for v in bz) + min(v.x for v in bz)) / 2; cy = (max(v.y for v in bz) + min(v.y for v in bz)) / 2
    hw = (max(v.x for v in bz) - min(v.x for v in bz)) / 2
    # כל בזך צמוד למערכה שלו (בצד כל מערכה), בתוך הריווח; אחד בצפון הריווח ואחד בדרומו כדי ששניהם ייכנסו
    # ברוחב הריווח (קוטר בזך ≈0.2, הריווח 0.35 – הנחת מודל על הסידור, לא על המידה)
    tx = (gap_l + hw + 0.006) if sg < 0 else (gap_r - hw - 0.006)
    ty = yc - 0.17 if sg < 0 else yc + 0.17
    moved[side] = Vector((tx - cx, ty - cy, (SURF + 0.0005) - zb))
for n in ('bazichin', 'levona'):
    o = D.objects[n]; inv = o.matrix_world.inverted(); q = W(o)
    for i, v in enumerate(q):
        o.data.vertices[i].co = inv @ (v + moved['L' if v.x < x0 else 'R'])
    o['v60'] = ('T-687: כרמב"ם תמידין ומוספין ה,ב ("ונותנין בצד כל מערכה ... ושולים היו לבזיכין כדי שיניחום על השולחן") – '
                'עומדים על שוליהם על משטח השולחן בריווח של 2 טפחים שבין המערכות, בזך אחד צמוד לכל מערכה (כאבא שאול, מנחות יא,ה); '
                'בגלל קוטר הבזך – אחד בצפון הריווח ואחד בדרומו (הנחת מודל). עד v59: על ראש כל מערכה (חכמים).')
    o.data.update()
print('bazichin moved', moved)

# ================= 2. T-689 – שני שולחנות במערב הכבש =================
M_MARBLE = D.materials.get('marble_tavla_v55') or mat('marble_v60', (0.86, 0.84, 0.8), 0.25)
M_SILVER = D.materials['silver_klei_sharet']
FLOOR = 16.0
X_C = -83.0          # מערב הכבש: הכבש x ‎-79..-63; הכבש הקטן ליסוד x ‎-80..-79 (y 6.4–19.8) – השולחנות מערבית לו
TBL = dict(L=2.0, W=1.0, H=1.5, top=0.12, leg=0.14)   # הנחת מודל (אין מידה במשנה): 2×1 אמות, גובה אמה וחצי


def table(name, yc_, m, src, use):
    bm = bmesh.new(); L, Wd, H = TBL['L'], TBL['W'], TBL['H']
    x0_, x1_ = X_C - Wd / 2, X_C + Wd / 2; y0_, y1_ = yc_ - L / 2, yc_ + L / 2
    box(bm, (x0_, y0_, FLOOR + H - TBL['top']), (x1_, y1_, FLOOR + H))
    lg = TBL['leg']
    for xx in (x0_ + 0.06, x1_ - 0.06 - lg):
        for yy in (y0_ + 0.06, y1_ - 0.06 - lg):
            box(bm, (xx, yy, FLOOR), (xx + lg, yy + lg, FLOOR + H - TBL['top']))
    box(bm, (x0_ + 0.1, y0_ + 0.1, FLOOR + 0.25), (x1_ - 0.1, y1_ - 0.1, FLOOR + 0.31))   # מדף/חיזוק תחתון
    o = mk(name, bm, m, {'T': 'T-689', 'kind': 'shulchan_maarav_hakevesh', 'source': src, 'use': use,
                          'design': 'שולחן 2×1 אמות, גובה 1.5 – הנחת מודל מתועדת (אין מידה במקור); מערבית לכבש, x ‎%.1f' % X_C})
    return o


SRC_T = 'שקלים ו,ד; רמב"ם בית הבחירה ב,טו "ושני שלחנות היו במערב הכבש"'
t_sh = table('shulchan_shayish_maarav_kevesh', 2.0, M_MARBLE, SRC_T, 'נותנין עליו את האיברים')
t_ks = table('shulchan_kesef_maarav_kevesh', -1.4, M_SILVER, SRC_T, 'נותנין עליו כלי השרת')
# כלי שרת על שולחן הכסף: שני מזרקים ריקים, כף ומחתה – כסף (הנחת מודל לכלים; בלי דם)
vb = bmesh.new(); top = FLOOR + TBL['H']
for i, yy in enumerate((-2.05, -1.6)):
    prof = [(0.02, 0), (0.09, 0.01), (0.14, 0.05), (0.17, 0.12), (0.18, 0.16)]
    verts = []
    for k in range(24):
        a = 2 * math.pi * k / 24
        verts.append([vb.verts.new((X_C - 0.2 + r * math.cos(a), yy + r * math.sin(a), top + z)) for r, z in prof])
    for k in range(24):
        A, B = verts[k], verts[(k + 1) % 24]
        for j in range(len(prof) - 1):
            vb.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    vb.faces.new([verts[k][0] for k in range(24)][::-1])
box(vb, (X_C + 0.13, -2.25, top), (X_C + 0.27, -2.05, top + 0.03))           # כף
box(vb, (X_C + 0.188, -2.05, top + 0.01), (X_C + 0.212, -1.75, top + 0.025))  # ידית הכף
box(vb, (X_C + 0.04, -1.5, top), (X_C + 0.36, -1.15, top + 0.06))            # מחתה
box(vb, (X_C + 0.185, -1.15, top + 0.02), (X_C + 0.215, -0.8, top + 0.04))
klim = mk('kelim_al_shulchan_kesef', vb, M_SILVER, {'T': 'T-689', 'kind': 'klei_sharet',
          'source': 'שקלים ו,ד "על של כסף כלי שרת"', 'design': 'שני מזרקים ריקים, כף ומחתה – הנחת מודל לבחירת הכלים'})
for p in klim.data.polygons: p.use_smooth = True

# ================= 3. T-676 – עמוד העשן מרחוק =================
m = D.materials['smoke_maarachah_T104']; N = m.node_tree.nodes; Lk = m.node_tree.links
pv = next(n for n in N if n.type == 'PRINCIPLED_VOLUME')
if not m.get('v60'):
    geo = N['Geometry']
    mp = N.new('ShaderNodeMapping'); mp.name = 'v60_billow_map'
    mp.inputs['Scale'].default_value = (1.0, 1.0, 0.3)            # רעש מתוח בציר z – גושים עולים "כמקל"
    nz = N.new('ShaderNodeTexNoise'); nz.name = 'v60_billow'
    nz.inputs['Scale'].default_value = 0.11; nz.inputs['Detail'].default_value = 3.0; nz.inputs['Roughness'].default_value = 0.55
    Lk.new(geo.outputs['Position'], mp.inputs['Vector']); Lk.new(mp.outputs['Vector'], nz.inputs['Vector'])
    # א. קו מתאר מגובשש: רדיוס אפקטיבי += (billow-0.5)*1.4
    rad_src = N['Map Range'].inputs['Value'].links[0].from_socket
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 0.5; sub.name = 'v60_b_sub'
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = -1.4; mul.name = 'v60_b_mul'
    add = N.new('ShaderNodeMath'); add.operation = 'ADD'; add.name = 'v60_rad_add'
    Lk.new(nz.outputs['Fac'], sub.inputs[0]); Lk.new(sub.outputs['Value'], mul.inputs[0])
    Lk.new(rad_src, add.inputs[0]); Lk.new(mul.outputs['Value'], add.inputs[1]); Lk.new(add.outputs['Value'], N['Map Range'].inputs['Value'])
    # ב. גושים בצפיפות: ×map(billow, 0.36–0.64 → 0.12–1.45)
    mr = N.new('ShaderNodeMapRange'); mr.name = 'v60_billow_range'
    mr.inputs['From Min'].default_value = 0.36; mr.inputs['From Max'].default_value = 0.64
    mr.inputs['To Min'].default_value = 0.12; mr.inputs['To Max'].default_value = 1.45
    Lk.new(nz.outputs['Fac'], mr.inputs['Value'])
    base = N['v59_base_density']
    dm = N.new('ShaderNodeMath'); dm.operation = 'MULTIPLY'; dm.name = 'v60_density'
    Lk.new(base.outputs['Value'], dm.inputs[0]); Lk.new(mr.outputs['Result'], dm.inputs[1])
    Lk.new(dm.outputs['Value'], pv.inputs['Density'])
    # ג. פחות "עמוד אור": פליטה רק עד z 34, פיזור קדימה חלש וצבע עשן אפור
    N['Map Range.004'].inputs['From Max'].default_value = 34.0
    pv.inputs['Anisotropy'].default_value = 0.12
    pv.inputs['Color'].default_value = (0.47, 0.46, 0.445, 1.0)
    m['v60'] = ('T-676: v60_billow – רעש 0.11 במיפוי z×0.3; קו מתאר מגובשש (רדיוס ±0.7), צפיפות ×0.12–1.45; '
                'פליטה עד z 34; Anisotropy 0.12; צבע 0.47. יומא כא,ב; אבות ה,ה')

# ================= 4. T-678 – המסיבה שתחת המקדש ובית הטבילה =================
M_STONE = D.materials.get('limestone_ashlar') or mat('stone_v60', (0.7, 0.66, 0.6), 0.8)
M_DARK = mat('mesiba_floor_v60', (0.32, 0.29, 0.25), 0.9)
M_FLAME = mat('ner_flame_v60', (1.0, 0.6, 0.2), 0.5, emit=(1.0, 0.55, 0.18), strength=25.0)
M_CLAY = mat('ner_cheres_v60', (0.55, 0.33, 0.2), 0.7)
M_WATER = D.materials.get('mayim_v60') or mat('mayim_v60', (0.05, 0.09, 0.1), 0.03)
if 'mayim_v60' in D.materials:
    p = D.materials['mayim_v60'].node_tree.nodes['Principled BSDF']
    p.inputs['Transmission Weight'].default_value = 0.85; p.inputs['IOR'].default_value = 1.33

XT = -177.35                 # ציר המסיבה: בחלק המזרחי של הלשכה הצפונית-מערבית (x ‎-182..-176, y 121.5–126.75), ממזרח למדורה (x ≤ ‎-178.5)
WT, HT = 2.0, 4.0            # רוחב 2 אמות, גובה הקיר 4 + קמרון – הנחת מודל
Z_TOP = 16.5                 # רצפת המוקד והלשכה (פני מסת המוקד; רצפת הלשכה עצמה ב-16 – מתחתיה)
Z_LOW = -8.0                 # רצפת המסיבה – הקמרון (עד z ‎-2.5) מתחת להר הבית (z ‎-0.4..0) ולחל
Y_TOP = 126.27               # ראש המדרגות – ליד הכותל הצפוני של הלשכה
Y_OP = 121.6                 # סוף הפתח ברצפה – הכותל הדרומי של הלשכה (הפתח כולו בתוך הלשכה)
RISE, TREAD = 0.5, 0.55      # מדרגות תלולות – כדי שבסוף הפתח יהיה גובה ראש ≥3.5 אמות (כהן) מתחת לרצפה
NSTEP = int(round((Z_TOP - Z_LOW) / RISE))       # 48
Y_BOT = Y_TOP - NSTEP * TREAD                      # 99.9
Y_END = 32.0                 # סוף המסיבה – בית הטבילה (תחת מערב העזרה, "תחת המקדש כולו")
CH = dict(y0=Y_END - 12.0, y1=Y_END, x0=XT - 5.0, x1=XT + 5.0)   # בית הטבילה 10×12 – הנחת מודל
R = WT / 2
C_FLAT = Z_TOP - 0.65        # תקרה שטוחה (תחתית רצפת הלשכה/המוקד) בין הפתח לתחילת הקמרון


def zline(y):
    """קו חרטומי המדרגות (משופע), ומתחת – רצפת המסיבה."""
    return max(Z_LOW, Z_TOP - (Y_TOP - y) / TREAD * RISE) if y < Y_TOP else Z_TOP


Y_V = Y_TOP - (Z_TOP - (C_FLAT - HT - R)) / RISE * TREAD     # מכאן דרומה – קמרון
wb = bmesh.new(); fb = bmesh.new(); cut = bmesh.new()


def quad(bm, ps, flip=False):
    vs = [bm.verts.new(p) for p in ps]; bm.faces.new(vs[::-1] if flip else vs)


def prism(bm, y0, y1, xa, xb, za0, za1, zb0, zb1):
    """תיבה משופעת: ב-y0 גובה za0..zb0, ב-y1 גובה za1..zb1."""
    v = [bm.verts.new(p) for p in ((xa, y0, za0), (xb, y0, za0), (xb, y1, za1), (xa, y1, za1),
                                   (xa, y0, zb0), (xb, y0, zb0), (xb, y1, zb1), (xa, y1, zb1))]
    for f_ in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f_])


# מדרגות
for i in range(NSTEP):
    y1 = Y_TOP - i * TREAD; z = Z_TOP - (i + 1) * RISE - 0.013      # ‎-0.013: לא במישור אחד עם פאות המסות (coplanar_check)
    box(fb, (XT - WT / 2, y1 - TREAD, z - 0.5), (XT + WT / 2, y1, z))
box(fb, (XT - WT / 2, Y_END, Z_LOW - 0.5), (XT + WT / 2, Y_BOT, Z_LOW))
# קטעים של אמה: קירות, תקרה שטוחה או קמרון, וגוף החיתוך (חלל המסיבה בתוך המסות)
ys = [Y_TOP]
for yy in sorted({Y_OP, Y_V, Y_BOT}, reverse=True):
    pass
k = 0
while ys[-1] > Y_END + 1e-6:
    nxt = ys[-1] - 1.0
    for brk in (Y_OP, Y_V, Y_BOT):
        if ys[-1] > brk > nxt: nxt = brk
    ys.append(max(Y_END, nxt))
for y1, y0 in zip(ys[:-1], ys[1:]):
    ym = (y0 + y1) / 2; f0, f1 = zline(y0), zline(y1)
    lo0, lo1 = f0 - RISE - 0.1, f1 - RISE - 0.1
    if ym > Y_OP:                     # הפתח – הקירות עד רצפת הלשכה
        t0 = t1 = Z_TOP + 0.5; ct0 = ct1 = Z_TOP + 0.8      # הקירות עולים 0.5 מעל הרצפה – מעקה הפתח
    elif ym > Y_V:                    # תקרה שטוחה
        t0 = t1 = C_FLAT; ct0 = ct1 = C_FLAT + 0.03
        prism(wb, y0, y1, XT - WT / 2 - 0.6, XT + WT / 2 + 0.6, C_FLAT, C_FLAT, C_FLAT + 0.6, C_FLAT + 0.6)
    else:                             # קמרון חבית משופע
        t0, t1 = f0 + HT, f1 + HT; ct0, ct1 = f0 + HT + R + 0.03, f1 + HT + R + 0.03
        for kk in range(10):
            a0 = math.pi * kk / 10; a1 = math.pi * (kk + 1) / 10
            for rr, fl in ((R, False), (R + 0.5, True)):
                quad(wb, [(XT + rr * math.cos(a0), y0, f0 + HT + rr * math.sin(a0)), (XT + rr * math.cos(a1), y0, f0 + HT + rr * math.sin(a1)),
                          (XT + rr * math.cos(a1), y1, f1 + HT + rr * math.sin(a1)), (XT + rr * math.cos(a0), y1, f1 + HT + rr * math.sin(a0))], fl)
    for sx in (-1, 1):
        xa, xb = (XT + WT / 2, XT + WT / 2 + 0.6) if sx > 0 else (XT - WT / 2 - 0.6, XT - WT / 2)
        prism(wb, y0, y1, xa, xb, lo0, lo1, t0, t1)
    if ym > Y_BOT - 0.5:              # רק בחלק המדרגות המסיבה חוצה את מסות העזרה, החל והר הבית
        prism(cut, y0 - 0.01, y1 + (0.05 if y1 >= Y_TOP else 0.01), XT - WT / 2 + 0.02, XT + WT / 2 - 0.02,
              lo0 + 0.12, lo1 + 0.12, ct0, ct1)
# סגירת המעבר מתקרה שטוחה לקמרון (פאה אנכית ב-Y_V בין הקשת לתקרה)
fv = zline(Y_V) + HT
arc = [wb.verts.new((XT + R * math.cos(math.pi * kk / 10), Y_V, fv + R * math.sin(math.pi * kk / 10))) for kk in range(11)]
for kk in range(10):
    tv = wb.verts.new((XT + R * math.cos(math.pi * kk / 10), Y_V, C_FLAT)); tv2 = wb.verts.new((XT + R * math.cos(math.pi * (kk + 1) / 10), Y_V, C_FLAT))
    if abs(tv.co.z - arc[kk].co.z) > 1e-4 or abs(tv2.co.z - arc[kk + 1].co.z) > 1e-4:
        wb.faces.new((arc[kk], arc[kk + 1], tv2, tv))
# בית הטבילה
c = CH; zc = Z_LOW
box(fb, (c['x0'], c['y0'], zc - 0.5), (c['x1'], c['y1'], zc))
for (a, b_) in (((c['x0'] - 0.6, c['y0'] - 0.6), (c['x0'], c['y1'] + 0.6)), ((c['x1'], c['y0'] - 0.6), (c['x1'] + 0.6, c['y1'] + 0.6)),
                ((c['x0'], c['y0'] - 0.6), (c['x1'], c['y0']))):
    box(wb, (a[0], a[1], zc - 0.5), (b_[0], b_[1], zc + 6.5))
for (xa, xb) in ((c['x0'], XT - WT / 2), (XT + WT / 2, c['x1'])):                 # הכותל הצפוני – עם פתח המסיבה
    box(wb, (xa, c['y1'], zc - 0.5), (xb, c['y1'] + 0.6, zc + 6.5))
box(wb, (XT - WT / 2, c['y1'], zc + HT + WT / 2), (XT + WT / 2, c['y1'] + 0.6, zc + 6.5))
box(wb, (c['x0'] - 0.6, c['y0'] - 0.6, zc + 6.5), (c['x1'] + 0.6, c['y1'] + 0.6, zc + 7.1))     # תקרה
# המקוה: 3×3 אמות, עומק 3 אמות (לפחות אמה על אמה ברום שלש אמות = ארבעים סאה – רמב"ם מקואות ד,א), שלוש מדרגות ירידה
PX0, PX1, PY0, PY1 = XT - 1.5, XT + 1.5, c['y0'] + 1.5, c['y0'] + 4.5
pb = bmesh.new()
for (a, b_) in (((PX0 - 0.4, PY0 - 0.4), (PX0, PY1 + 0.4)), ((PX1, PY0 - 0.4), (PX1 + 0.4, PY1 + 0.4)), ((PX0, PY0 - 0.4), (PX1, PY0))):
    box(pb, (a[0], a[1], zc - 3.4), (b_[0], b_[1], zc + 0.35))
box(pb, (PX0, PY0, zc - 3.4), (PX1, PY1, zc - 3.0))
for i in range(3):    # מדרגות בצד הצפוני של הבור
    box(pb, (PX0, PY1 - 0.6 * (i + 1) + 0.6, zc - 3.0), (PX1, PY1 + 0.4 if i == 0 else PY1 - 0.6 * i + 0.6, zc - 0.75 * (i + 1) + 0.0))
box(pb, (PX0 - 0.4, PY1 + 0.0, zc - 0.05), (PX1 + 0.4, PY1 + 0.4, zc + 0.35))
mikve = mk('mesiba_v60_mikve', pb, M_STONE, {'T': 'T-678', 'source': 'רמב"ם מקואות ד,א (אמה על אמה ברום שלש אמות); תמיד א,א',
           'design': 'בור 3×3 עומק 3 אמות – גדול מן השיעור; הנחת מודל'})
wb2 = bmesh.new(); box(wb2, (PX0 + 0.01, PY0 + 0.01, zc - 3.0), (PX1 - 0.01, PY1 - 1.2, zc - 0.45))
mayim = mk('mesiba_v60_mayim', wb2, M_WATER, {'T': 'T-678', 'design': 'מי המקוה'})
# בית הכסא של כבוד – תא קטן בפינה הדרומית-מזרחית, ודלת (רמב"ם ה,יא "וזהו כבודו: מצאו נעול – ביודע שיש שם אדם")
kb = bmesh.new()
box(kb, (c['x1'] - 2.6, c['y0'], zc), (c['x1'] - 2.4, c['y0'] + 2.6, zc + 4.0))
box(kb, (c['x1'] - 2.6, c['y0'] + 2.4, zc), (c['x1'] - 1.5, c['y0'] + 2.6, zc + 4.0))
box(kb, (c['x1'] - 0.5, c['y0'] + 2.4, zc), (c['x1'], c['y0'] + 2.6, zc + 4.0))
beit_kise = mk('mesiba_v60_beit_kise', kb, M_STONE, {'T': 'T-678', 'source': 'רמב"ם בית הבחירה ה,יא "ובית הכסא של כבוד"; תמיד א,א',
               'design': 'תא 2.4×2.4 – הנחת מודל'})
db = bmesh.new(); box(db, (c['x1'] - 1.5, c['y0'] + 2.45, zc), (c['x1'] - 0.5, c['y0'] + 2.55, zc + 3.0))
delet = mk('mesiba_v60_delet', db, D.materials.get('wood_door') or mat('etz_v60', (0.35, 0.22, 0.12), 0.6), {'T': 'T-678', 'design': 'דלת בית הכסא – נעולה'})
# המדורה בבית הטבילה (רמב"ם ה,יא "ומדורה היתה שם")
mb = bmesh.new(); box(mb, (c['x0'] + 1.0, c['y1'] - 3.2, zc), (c['x0'] + 2.6, c['y1'] - 1.6, zc + 0.25))
mdb = mk('mesiba_v60_medura_bsis', mb, M_DARK, {'T': 'T-678', 'source': 'רמב"ם בית הבחירה ה,יא "ומדורה היתה שם"'})
fl = bmesh.new()
for k in range(5):
    a = 2 * math.pi * k / 5
    bmesh.ops.create_cone(fl, cap_ends=True, segments=8, radius1=0.22, radius2=0.0, depth=0.7 + 0.15 * (k % 2),
                          matrix=Matrix.Translation((c['x0'] + 1.8 + 0.3 * math.cos(a), c['y1'] - 2.4 + 0.3 * math.sin(a), zc + 0.6)))
mdf = mk('mesiba_v60_medura_esh', fl, M_FLAME, {'T': 'T-678'})
ld = D.lights.new('mesiba_v60_medura_light', 'POINT'); ld.energy = 900; ld.color = (1.0, 0.55, 0.25); ld.shadow_soft_size = 0.4
lo_ = D.objects.new('mesiba_v60_medura_light', ld); lo_.location = (c['x0'] + 1.8, c['y1'] - 2.4, zc + 1.2); col.objects.link(lo_)

walls = mk('mesiba_v60_kotlim', wb, M_STONE, {'T': 'T-678 (T-592)', 'source': 'מידות א,ט; תמיד א,א; רמב"ם בית הבחירה ה,יא',
           'design': 'מסיבה ברוחב 3 אמות, קיר 4 + קמרון חבית; מדרגות %d (רום 0.5, שלח 0.8) מרצפת הלשכה הצפונית-מערבית (z 16) '
                     'עד z ‎%.0f; משם דרומה תחת העזרה עד y %.0f ובית הטבילה 10×12 – מקום, כיוון, עומק ומידות: הנחת מודל' % (NSTEP, Z_LOW, Y_END),
           'hachraa': 'כרמב"ם ה,יא "תחת המקדש כולו" (המשנה: "תחת הבירה")'})
floor = mk('mesiba_v60_ritzpa', fb, M_DARK, {'T': 'T-678', 'design': 'מדרגות ורצפת המסיבה'})

# הנרות – "והנרות דולקים מכאן ומכאן": נר חרס בגומחה בכל קיר כל 4 אמות, ואור נקודתי
nb = bmesh.new(); fb2 = bmesh.new(); nl = 0
y = Y_OP - 1.0
while y > Y_END + 0.5:
    zf = zline(y)
    for sx in (-1, 1):
        x = XT + sx * (WT / 2 - 0.18); z = zf + 2.6
        box(nb, (x - 0.16, y - 0.14, z - 0.12), (x + 0.16, y + 0.14, z - 0.06))                 # מדף
        bmesh.ops.create_cone(nb, cap_ends=True, segments=10, radius1=0.09, radius2=0.12, depth=0.08,
                              matrix=Matrix.Translation((x, y, z - 0.02)))                         # הנר
        bmesh.ops.create_cone(fb2, cap_ends=True, segments=6, radius1=0.025, radius2=0.0, depth=0.09,
                              matrix=Matrix.Translation((x - sx * 0.06, y, z + 0.07)))
        L = D.lights.new('mesiba_v60_ner_%02d' % nl, 'POINT'); L.energy = 18; L.color = (1.0, 0.62, 0.3); L.shadow_soft_size = 0.05
        lo2 = D.objects.new(L.name, L); lo2.location = (x - sx * 0.12, y, z + 0.12); col.objects.link(lo2); nl += 1
    y -= 4.0
nerot = mk('mesiba_v60_nerot', nb, M_CLAY, {'T': 'T-678', 'source': 'מידות א,ט "והנרות דולקים מכאן ומכאן"',
           'design': '%d נרות חרס בגומחות, כל 4 אמות בכל צד – הנחת מודל' % nl})
lehavot = mk('mesiba_v60_lehavot', fb2, M_FLAME, {'T': 'T-678'})
for o in (walls, floor, mikve, beit_kise):
    for p in o.data.polygons: p.use_smooth = False

# פתח המסיבה ברצפת הלשכה וחלל המדרגות: חיתוך בוליאני של המסות שהמדרגות עוברות בתוכן (רצפת הלשכה והמוקד, העזרה, החל, הר הבית)
# – רק בתוך חלל המסיבה (מן הרצפה עד התקרה של כל קטע), כך שרצפות העזרה והמוקד שמעליה לא נפתחות, חוץ מן הפתח שבלשכה.
cut.free()
# חלל המדרגות בתוך המסות (העזרה, המוקד, החל, הר הבית): חיתוך בוליאני פוגע ברשתות הלא-סגורות (נבדק – החל איבד 90% משטחו),
# ולכן: חיתוך מישורי (bisect) לאורך גבולות המסיבה ומחיקת הפאות שמרכזן בתוך הרצועה ומתחת לרצפת המוקד/העזרה (z < 15.95) –
# כולן פנימיות, מכוסות בקירות המסיבה ובתקרתה, ואינן נראות מבחוץ; ובתוך הלשכה (y ≥ Y_OP) – גם רצפת הלשכה (הפתח).
XA, XB = XT - WT / 2 + 0.02, XT + WT / 2 - 0.02; YA, YB = Y_BOT - 0.5, Y_TOP + 0.05
cut_done = []
for n in ('moked_lishka_tevila', 'moked__m_ffffff_0.00_0.90_tex', 'azara__m_ffffff_0.00_0.70_tex', 'azara__m_ffffff_0.00_0.90_tex',
          'ezratKohanim__m_ffffff_0.00_0.70_tex', 'chel__m_ffffff_0.00_0.90_tex', 'chel__m_ffffff_0.00_0.70_tex', 'har__m_ffffff_0.00_0.90_tex'):
    o = D.objects.get(n)
    if o is None: continue
    mw = o.matrix_world; inv = mw.inverted(); n3 = inv.to_3x3().transposed()
    bm = bmesh.new(); bm.from_mesh(o.data); a0 = sum(f_.calc_area() for f_ in bm.faces)
    for co, no in (((XA, 0, 0), (1, 0, 0)), ((XB, 0, 0), (1, 0, 0)), ((0, YA, 0), (0, 1, 0)), ((0, YB, 0), (0, 1, 0)), ((0, Y_OP, 0), (0, 1, 0))):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=inv @ Vector(co), plane_no=(n3 @ Vector(no)).normalized())
    dele = []
    for f_ in bm.faces:
        c_ = mw @ f_.calc_center_median()
        if not (XA - 1e-4 <= c_.x <= XB + 1e-4 and YA - 1e-4 <= c_.y <= YB + 1e-4): continue
        nz = abs((mw.to_3x3() @ f_.normal).normalized().z) if f_.normal.length > 0 else 0
        if c_.z < Z_TOP - 0.55 or (c_.y >= Y_OP and c_.z <= Z_TOP + 0.8 and nz > 0.9):
            dele.append(f_)
    a1 = a0 - sum(f_.calc_area() for f_ in dele)
    bmesh.ops.delete(bm, geom=dele, context='FACES_ONLY')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    cut_done.append((n, len(dele), round(a0 - a1, 1)))
print('cut', cut_done)
# מעקה נמוך סביב הפתח (הנחת מודל – בטיחות; לא מקור)
rb = bmesh.new(); yo0 = Y_OP
box(rb, (XT - WT / 2 - 0.59, yo0 - 0.3, Z_TOP - 0.1), (XT + WT / 2 + 0.59, yo0 - 0.01, Z_TOP + 0.49))
maake = mk('mesiba_v60_maake', rb, M_STONE, {'T': 'T-678', 'design': 'מעקה 0.5 סביב פתח המסיבה – הנחת מודל'})

sc['model_version'] = 'v60'
sc['v60_note'] = ('T-687: bazichin/levona בריווח שבין המערכות (רמב"ם תו"מ ה,ב); T-689: shulchan_shayish/kesef_maarav_kevesh '
                  '(שקלים ו,ד; רמב"ם ב,טו); T-676: smoke v60_billow; T-678: mesiba_v60_* (מידות א,ט; רמב"ם ה,יא) – הנחת מודל')
print('nerot', nl, 'steps', NSTEP, 'Y_BOT', Y_BOT)
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v60')
