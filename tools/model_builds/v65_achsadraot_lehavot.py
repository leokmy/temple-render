# v65 – אכסדראות של אבן בעזרה כרמב"ם (T-770), לשונות להבה מובחנות במדורת בית המוקד (T-791).
# סוכן א, לילה לח, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v65_achsadraot_lehavot.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-770: תמיד א,ג "אלו הולכים באכסדרא דרך המזרח, ואלו הולכים באכסדרא דרך המערב"; תמיד כח,ב "באכסדראות של בנין";
#   רמב"ם בית הבחירה א,ט "ואין עושין אכסדרות של עץ בכל העזרה אלא של אבנים או לבנים"; פירוש המשניות לרמב"ם תמיד א,ג –
#   "גוף בולט מגוף כתלי העזרה שסביב על כולה" (בלי גג קורות). הדעה האחרת: ברטנורא ויכין – סכך על עמודים (entries/achsadraot).
#   ההכרעה כרמב"ם: גוף אבן בולט מן הפנים של כותלי העזרה, סביב כולה (צפון, דרום, מערב, ומזרח מלבד שער נקנור), נישא
#   על זיזי אבן מדורגים הבנויים בכותל – בלי עמודים ובלי עץ. אינו חוסם שער, לשכה או את בית המוקד (נקטע לפניהם),
#   ואינו מגיע אל המזבח ("והמזבח היה שלא במקום הסכך" – ברטנורא; כאן הרוחק 8 ומעלה).
#   מידות: עומק הבליטה 4 אמות, תחתית בגובה 8 אמות מרצפת עזרת הכהנים (z 24), עובי אמה, זיז כל 4 אמות – מידת מודל
#   (M160, כמו M007): אין לה מקור במשנה, בגמרא או ברמב"ם. אין שינוי בשום מידה קיימת.
# T-788: השבכה של ראשי פספסין (v64) הייתה קבורה בגוף בית המוקד (פני הטרקלין ב-y 118.5); הועברה לפני כותל הטרקלין מצד החול,
#   והישנים זזו 0.2 צפונה (הנחת מודל, בלי מידה חדשה).
# T-791: האש במדורה (fire__moked_medura_vol_v62) נראתה כיפה בהירה ומטושטשת. נוספו 19 לשונות להבה דקות (משטח פולט עם שקיפות
#   לפי הגובה, נפרם בקצה) מעל ערש הגחלים, בגובה 0.30–0.88 מעל הבסיס – בתוך הגובה המרבי של v53/v62 (0.9). עוצמת הנפח
#   ירדה מ-14 ל-8 כדי שהלשונות ייראו. אין שינוי במקום, בגובה המרבי, באור L_moked_medura או בשום מידה (משנה שבת א,יא "במדורת בית המוקד"; מידות א,ז).
#   הערה: "ומדורה היתה שם" (תמיד א,א) נאמר על בית הטבילה שבמסיבה, לא על המדורה שבבית המוקד.
import bpy, bmesh, sys, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v65': print('already v65'); sys.exit(0)
assert sc.get('model_version') == 'v64', sc.get('model_version')


def bbw(o):
    v = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]


def bvh_world(o, dg):
    """BVH בקואורדינטות עולם (FromObject בונה בקואורדינטות מקומיות – שגוי לעצם שהוזז ב-location)."""
    e = o.evaluated_get(dg); me = e.to_mesh()
    if me is None: raise ValueError(o.name)
    vs = [e.matrix_world @ v.co for v in me.vertices]; ps_ = [tuple(p.vertices) for p in me.polygons]
    e.to_mesh_clear()
    return BVHTree.FromPolygons(vs, ps_)


# ---------------- T-770 ----------------
WN, WS, WW, WE = 112.5, -22.5, -220.0, -33.0      # פני הכתלים מבפנים (M115, M116)
P, ZB, TH = 4.0, 24.0, 1.0                         # עומק, תחתית, עובי – מידת מודל M160
EMB = 0.3                                          # נבנה לתוך הכותל (בלי פאות חופפות לפני הכותל)
LIP, LIPD = 0.45, 0.5                              # שפת אבן בחזית: יורדת 0.45 מתחת לתחתית, עומק 0.5
PITCH, CW = 4.0, 0.9                               # זיז כל 4 אמות, רוחב 0.9
MARG, MINLEN = 0.5, 3.0

gates = [o for o in D.objects if o.name.startswith('g-') and '_e0a82a_' in o.name and not o.hide_render]
blocks = {'N': [], 'S': [], 'E': [], 'W': []}
for o in gates:
    a, b = bbw(o)
    if abs(b[1] - WN) < 0.6: blocks['N'].append((a[0], b[0], o.name))
    elif abs(a[1] - WS) < 0.6: blocks['S'].append((a[0], b[0], o.name))
for k in ('melach', 'parvah', 'madichin', 'etz', 'golah', 'gazit'):
    a, b = bbw(D.objects[k + '__m_ffffff_0.00_0.90_tex'])
    blocks['N' if b[1] > WN else 'S'].append((a[0], b[0], k))
for n in ('moked__m_ffffff_0.00_0.90_tex', 'moked_lishka_tlaim', 'moked_lishka_lechem'):
    a, b = bbw(D.objects[n]); blocks['N'].append((a[0], b[0], n))
a, b = bbw(D.objects['nikanor__m_c2733e_0.80_0.35_']); blocks['E'].append((a[1], b[1], 'nikanor'))
a, b = bbw(D.objects['madichin__m_ffffff_0.00_0.90_tex']); blocks['E'].append((WS, b[1], 'madichin_corner'))


def free_runs(lo, hi, bl):
    runs = [(lo, hi)]
    for b0, b1, _ in bl:
        b0 -= MARG; b1 += MARG; nr = []
        for r0, r1 in runs:
            if b1 <= r0 or b0 >= r1: nr.append((r0, r1)); continue
            if b0 > r0: nr.append((r0, b0))
            if b1 < r1: nr.append((b1, r1))
        runs = nr
    return [r for r in runs if r[1] - r[0] >= MINLEN]


runs = {'N': free_runs(WW + P, WE - P, blocks['N']), 'S': free_runs(WW + P, WE - P, blocks['S']),
        'W': free_runs(WS, WN, blocks['W']), 'E': free_runs(WS, WN, blocks['E'])}
print('achsadra runs', {k: [(round(a, 1), round(b, 1)) for a, b in v] for k, v in runs.items()})

bm = bmesh.new()


def box(x0, x1, y0, y1, z0, z1):
    vs = [bm.verts.new((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[i] for i in q])


def seg(side, s0, s1):
    """side: N/S/E/W; s0..s1 – לאורך הכותל; d = מרחק מן הכותל פנימה."""
    def B(a0, a1, d0, d1, z0, z1):
        if side == 'N': box(a0, a1, WN - d1, WN - d0, z0, z1)
        elif side == 'S': box(a0, a1, WS + d0, WS + d1, z0, z1)
        elif side == 'W': box(WW + d0, WW + d1, a0, a1, z0, z1)
        else: box(WE - d1, WE - d0, a0, a1, z0, z1)
    B(s0, s1, -EMB, P, ZB, ZB + TH)                       # הגוף הבולט
    B(s0, s1, P - LIPD, P, ZB - LIP, ZB)                  # שפת אבן בחזית
    n = max(1, int((s1 - s0) // PITCH))
    for i in range(n + 1):                                 # זיזי אבן מדורגים
        c = s0 + 0.5 + i * (s1 - s0 - 1.0) / n
        for k, (dd, zz) in enumerate(((3.0, ZB - 1.0), (2.0, ZB - 2.0), (1.0, ZB - 3.0))):
            B(c - CW / 2, c + CW / 2, -EMB, dd, zz, zz + 1.0 + (0.001 if k else 0.0))


for side, rr in runs.items():
    for s0, s1 in rr: seg(side, s0, s1)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
me = D.meshes.new('achsadraot_v65'); bm.to_mesh(me); bm.free()
ac = D.objects.get('achsadraot_v65')
if ac is None:
    ac = D.objects.new('achsadraot_v65', me); sc.collection.objects.link(ac)
else:
    ac.data = me
me.materials.append(D.materials['limestone_ashlar'])
ac['T'] = 'T-770'; ac['version'] = 'v65'; ac['entry_id'] = 'achsadraot'; ac['title_he'] = 'אכסדראות העזרה (של אבן)'
ac['info'] = 'achsadraot'; ac['material_kind'] = 'stone'
ac['source'] = ('תמיד א,ג "באכסדרא דרך המזרח ... באכסדרא דרך המערב"; תמיד כח,ב "באכסדראות של בנין"; רמב"ם בית הבחירה א,ט '
                '"אלא של אבנים או לבנים"; פירוש המשניות לרמב"ם תמיד א,ג "גוף בולט מגוף כתלי העזרה שסביב על כולה" '
                '(הדעה האחרת: ברטנורא ויכין – סכך על עמודים; entries/achsadraot)')
ac['design'] = ('כרמב"ם: גוף אבן בולט מפני כותלי העזרה סביב כולה, על זיזי אבן מדורגים, בלי עמודים ובלי עץ; נקטע לפני השערים, '
                'הלשכות ובית המוקד. עומק 4, תחתית 8 אמות מעל רצפת עזרת הכהנים, עובי אמה – מידת מודל M160, אין מקור')
ac['measure_id'] = 'M160'
bpy.context.view_layer.update()

# בדיקות: לא חוסם שום עצם גלוי (מלבד הכתלים שהוא בנוי בתוכם); לפחות 6 אמות מעל ראש כהן; רחוק מן המזבח והכבש
dg = bpy.context.evaluated_depsgraph_get(); at = BVHTree.FromObject(ac, dg); hit = []
skip = ('azara__', 'nikanor__m_ffffff', 'city', 'ground', 'hbwall', 'stav', 'chel', 'today', 'sky', 'achsadraot', 'archv', 'smoke', 'part__')
for o in D.objects:
    if o.type != 'MESH' or o.hide_render or o.name.startswith(skip): continue
    a, b = bbw(o)
    if b[2] < ZB - 3.2 or a[2] > ZB + TH or a[0] > WE + 0.1 or b[0] < WW - 0.1 or a[1] > WN + 0.1 or b[1] < WS - 0.1: continue
    try: ot = bvh_world(o, dg)
    except ValueError: continue
    if at.overlap(ot): hit.append(o.name)
print('achsadra overlaps', hit); assert not hit, hit
a, b = bbw(ac)
for nm in ('yesod__m_ffffff_0.00_1.00_tex', 'kevesh__m_ffffff_0.00_1.00_tex'):
    y1, y2 = bbw(D.objects[nm])
    gap = min(WN - P - y2[1], y1[1] - (WS + P))
    print(nm, 'gap to achsadra', round(gap, 2)); assert gap >= 8.0
print('T-770 ok', len(me.polygons), 'faces')

# ---------------- T-791 ----------------
bed = D.objects['fire__moked_medura_bed']; vol = D.objects['fire__moked_medura_vol_v62']
qa, qb = bbw(bed); cx, cy = (qa[0] + qb[0]) / 2, (qa[1] + qb[1]) / 2
Z0 = bbw(vol)[0][2]                                 # 16.68 – בסיס הלהבות
R = min(qb[0] - qa[0], qb[1] - qa[1]) / 2 - 0.2
rnd = random.Random(791)
bm = bmesh.new(); hl = bm.verts.layers.float.new('h')
NT = 19; RINGS, SEGS = 14, 10
for k in range(NT):
    ang = rnd.uniform(0, 2 * math.pi); rr = R * (0.15 + 0.85 * math.sqrt(rnd.random())) * (0.0 if k == 0 else 1.0)
    bx, by = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
    H = 0.88 if k == 0 else rnd.uniform(0.30, 0.82) * (1.0 - 0.35 * rr / R)
    w0 = rnd.uniform(0.08, 0.15) * (1.4 if k == 0 else 1.0); asp = rnd.uniform(0.30, 0.50)
    lean = rnd.uniform(-0.12, 0.12); twist = rnd.uniform(-1.2, 1.2); rot = rnd.uniform(0, math.pi)
    wob = rnd.uniform(0.05, 0.12); ph = rnd.uniform(0, 6.28); jit = random.Random(k * 31 + 7)
    prev = None; first = None
    for i in range(RINGS + 1):
        t = i / RINGS
        rad = w0 * (math.sin(math.pi * (0.18 + 0.82 * t)) ** 0.7) * (1.0 - t) ** 0.55
        ox = lean * t * t * H + wob * math.sin(ph + t * 7.0) * t
        oy = 0.5 * wob * math.cos(ph + t * 5.0) * t
        th = rot + twist * t
        ring = []
        for j in range(SEGS):
            a = 2 * math.pi * j / SEGS
            rj = 1.0 + 0.35 * t * (jit.random() - 0.5)
            lx, ly = rad * rj * math.cos(a), rad * rj * asp * math.sin(a)
            v = bm.verts.new((bx + ox + lx * math.cos(th) - ly * math.sin(th),
                              by + oy + lx * math.sin(th) + ly * math.cos(th), Z0 + 0.01 + t * H))
            v[hl] = t; ring.append(v)
        if prev:
            for j in range(SEGS):
                bm.faces.new((prev[j], prev[(j + 1) % SEGS], ring[(j + 1) % SEGS], ring[j]))
        else:
            first = ring
        prev = ring
    bm.faces.new(list(reversed(first)))
me = D.meshes.new('fire__moked_medura_lehavot_v65'); bm.to_mesh(me); bm.free()
attr = me.attributes['h']
mat = D.materials.new('moked_medura_tongue_v65'); mat.use_nodes = True
nt = mat.node_tree; N = nt.nodes; Lk = nt.links
for x in list(N): N.remove(x)
out = N.new('ShaderNodeOutputMaterial')
at_ = N.new('ShaderNodeAttribute'); at_.attribute_name = 'h'; at_.attribute_type = 'GEOMETRY'
tc = N.new('ShaderNodeTexCoord')
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6.0; nz.inputs['Detail'].default_value = 4.0
Lk.new(tc.outputs['Object'], nz.inputs['Vector'])
lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.6


def M(op, a, b=None):
    n = N.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: Lk.new(v, n.inputs[i])
    return n.outputs[0]


h = at_.outputs['Fac']
# שקיפות: חזקה בבסיס, נפרמת בקצה לפי רעש, ורכה בשולי הלשון (facing)
ragged = M('SUBTRACT', M('ADD', h, M('MULTIPLY', M('SUBTRACT', nz.outputs['Fac'], 0.5), 0.6)), 0.0)
alpha = M('MULTIPLY', M('POWER', M('MAXIMUM', M('SUBTRACT', 1.0, ragged), 0.0), 0.8),
          M('MULTIPLY', M('SUBTRACT', 1.0, lw.outputs['Facing']), 0.8))
alpha = M('MINIMUM', M('MAXIMUM', alpha, 0.0), 1.0)
ramp = N.new('ShaderNodeValToRGB'); Lk.new(h, ramp.inputs['Fac'])
e = ramp.color_ramp.elements
e[0].position = 0.0; e[0].color = (1.0, 0.66, 0.22, 1)       # בסיס: צהוב-כתום
e[1].position = 1.0; e[1].color = (0.55, 0.06, 0.0, 1)       # קצה: אדום כהה
e.new(0.40).color = (1.0, 0.36, 0.04, 1)                      # גוף: כתום
em = N.new('ShaderNodeEmission'); Lk.new(ramp.outputs['Color'], em.inputs['Color'])
Lk.new(M('ADD', M('MULTIPLY', M('SUBTRACT', 1.0, h), 3.5), 1.0), em.inputs['Strength'])
tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
Lk.new(alpha, mx.inputs['Fac']); Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(em.outputs[0], mx.inputs[2])
Lk.new(mx.outputs[0], out.inputs['Surface'])
mat['v65'] = 'T-791: לשונות להבה – פליטה צהוב→כתום→אדום לפי h, שקיפות נפרמת בקצה (רעש) ובשוליים (facing); עוצמה 4.5→1, שקיפות בשוליים ובקצה'
me.materials.append(mat)
tg = D.objects.new('fire__moked_medura_lehavot_v65', me); vol.users_collection[0].objects.link(tg)
tg.visible_shadow = False
tg['T'] = 'T-791'; tg['version'] = 'v65'
tg['source'] = 'משנה שבת א,יא ("ומאחיזין את האור במדורת בית המוקד"); מידות א,ז – מקום וגובה כמו v53/v62'
tg['design'] = '19 לשונות להבה דקות מעל ערש הגחלים, גובה 0.30–0.88 (≤ 0.9 של v53) – תיקון רינדור, הנחת מודל'
# עוצמת הנפח 14 → 8 (הכיפה הבהירה)
for n in vol.data.materials[0].node_tree.nodes:
    if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 14.0) < 1e-3 and n.inputs[0].is_linked:
        n.inputs[1].default_value = 8.0; print('vol EMIS 14 -> 8')
    if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[0].default_value - 14.0) < 1e-3 and n.inputs[1].is_linked:
        n.inputs[0].default_value = 8.0; print('vol EMIS 14 -> 8')
vol['T_v65'] = 'T-791: עוצמת הנפח 14→8 כדי שלשונות הלהבה ייראו; מקום וגובה ללא שינוי'
bpy.context.view_layer.update()
ta, tb = bbw(tg)
print('tongues', [round(x, 2) for x in ta], [round(x, 2) for x in tb], 'max h', round(tb[2] - Z0, 3))
assert tb[2] - Z0 <= 0.9 + 1e-3 and qa[0] - 0.05 <= ta[0] and tb[0] <= qb[0] + 0.05 and qa[1] - 0.05 <= ta[1] and tb[1] <= qb[1] + 0.05
print('T-791 ok')


# ---------------- T-788 (חלק המודל) ----------------
# ממצא: ב-v64 השבכה (y 117.52–117.77) נקברה בתוך גוף בית המוקד – פני הכותל הדרומי של הטרקלין הם y 118.5 (לא 117.5),
# ולכן לא נראתה באף שוט (ray_cast מן הטרקלין פוגע ב-moked__ ב-118.5). התיקון: השבכה עוברת לפני הכותל של הטרקלין,
# y 118.52–118.77 (עדיין מצד החול, לפני הכותל שקו הקודש והחול עובר בתוכו); שישה הישנים (yashen_perach_*) זזים 0.2 צפונה
# כדי שהשבכה לא תעבור בכסתות. הנחת מודל, בלי מידה חדשה.
ps = D.objects['moked_pispasin_v64']
for v in ps.data.vertices: v.co.y += 1.0
ps.data.update()
moved = []
for o in D.objects:
    if o.name.startswith('yashen_perach_') and (o.parent is None or not o.parent.name.startswith('yashen_perach_')):
        o.location.y += 0.2; moved.append(o.name)
print('yashen moved', len(moved))
bpy.context.view_layer.update()
ps['T_v65'] = 'T-788: v64 נקברה בגוף בית המוקד (פני הטרקלין y 118.5) – הועברה ל-y 118.52–118.77, לפני כותל הטרקלין מצד החול; הישנים זזו 0.2 צפונה – הנחת מודל'
ps['design'] = ps['design'].replace('צמודה לפניו מצד החול', 'לפני כותל הטרקלין מצד החול (v65: y 118.52–118.77)')
r = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((-170.1, 120.0, 17.44)), Vector((0, -1, 0)))
print('ray from the traklin hits', r[4].name if r[0] else None, round(r[1].y, 3) if r[0] else None)
assert r[0] and r[4].name == 'moked_pispasin_v64'
dg = bpy.context.evaluated_depsgraph_get(); pt = BVHTree.FromObject(ps, dg); hit = []
for o in D.objects:
    if o.type != 'MESH' or o.hide_render or o is ps or o.name.startswith(('archv',)): continue
    if not any(k in o.name for k in ('moked', 'fire__moked', 'yashen', 'mesiba', 'rovdin')): continue
    try: ot = bvh_world(o, dg)
    except ValueError: continue
    if pt.overlap(ot): hit.append(o.name)
print('pispasin v65 overlaps', hit); assert not hit, hit

sc['model_version'] = 'v65'
sc['v65_note'] = ('T-770: אכסדראות של אבן – גוף בולט מפני כותלי העזרה סביב כולה על זיזי אבן, בלי עץ ובלי עמודים, נקטע לפני '
                  'השערים והלשכות (תמיד א,ג; תמיד כח,ב; רמב"ם בית הבחירה א,ט; פיה"מ תמיד א,ג); מידות – מידת מודל M160. '
                  'T-791: 19 לשונות להבה במדורת בית המוקד, נפח 14→8 (משנה שבת א,יא; מידות א,ז)')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v65')
