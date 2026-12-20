# v172 – סבב הענן 20.12.2026 18:35. מראה בלבד: שום מידה לא שונתה. רק קודקודי לשונות האש (fire__moked_medura_lehavot_v153) זזו,
#   ועוצמת הפליטה וגווני הרמפה בחומר moked_medura_tongue_v153 (עדכון במקום – השם נבדק ב-measure_guard).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v172_gush_esh.py work/model.blend [--test] [--out X.blend] [--groups 3] [--k 2.5]
#
# ממצא בעין (TP23v בהגדלה, סבב 17:35): האש נראית כשש לשונות נפרדות, חיוורות לבנות-ורודות, כקונוסים בודדים על משטח גחלים מנומר.
#   הסיבה: שבעת גופי האש של v166 מפוזרים על פני הערש ודלילים, והפליטה ×4 של v170 מלבינה את ליבתם בחשיפה 0.
# התיקון:
#   (א) גאומטריה (כמו v166, אותם קודקודים, אותו מספר, אותו h): 41 הלשונות מקובצות לשלושה גופים בלבד (k-means על הבסיס),
#       והגופים עצמם מתקרבים זה לזה (60% מן המרחק אל מרכז הערש). בכל גוף הבסיסים עד 5 ס"מ מן המרכז, בטנים 9–13 ס"מ חופפות,
#       והלשונות נפרדות רק ברבע העליון – גוש אש אחד שממנו עולות לשונות.
#   (ב) חומר: פליטה ×4 → ×2.5 (v170_k), ורמפה שמתחילה בצהוב רווי (לא לבן) ועוברת לכתום ולאדום-כתום בשוליים ובקצה.
#   הגבולות של measure_guard נשמרים: בתוך ערש הגחלים, גובה ≤ 0.9 מעל vol_v62, אותו מספר פאות.
#   מקור למקום ולקיום המדורה כמו v153–v171: משנה שבת א,יא; תמיד א,א; פירוש המשניות לרמב"ם, מידות א,ו.
import bpy, bmesh, sys, math, random, collections
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
KG = int(args[args.index('--groups') + 1]) if '--groups' in args else 3
KE = float(args[args.index('--k') + 1]) if '--k' in args else 2.5
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v172' and not test: print('already v172'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v171', sc.get('model_version')

o = D.objects['fire__moked_medura_lehavot_v153']; me = o.data
assert 'v172' not in o and o.matrix_world == o.matrix_world.Identity(4)
bed = D.objects['fire__moked_medura_bed']; vol = D.objects['fire__moked_medura_vol_v62']
bc = [bed.matrix_world @ Vector(v) for v in bed.bound_box]
bmin = [min(p[i] for p in bc) for i in range(3)]; bmax = [max(p[i] for p in bc) for i in range(3)]
vz = min((vol.matrix_world @ Vector(v)).z for v in vol.bound_box)
ZTOP = vz + 0.87
H = [d.value for d in me.attributes['h'].data]
npoly = len(me.polygons)

bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen = set(); comps = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; c = []; seen.add(v.index)
    while st:
        x = st.pop(); c.append(x.index)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    comps.append(c)
bm.free()
assert len(comps) == 41, len(comps)

co = [v.co.copy() for v in me.vertices]
info = []
for c in comps:
    rings = collections.defaultdict(list)
    for i in c: rings[round(H[i], 4)].append(i)
    ks = sorted(rings); assert ks[0] == 0.0 and ks[-1] == 1.0
    base = sum((co[i] for i in rings[0.0]), Vector()) / len(rings[0.0])
    info.append((rings, ks, base))

# (א) k-means דטרמיניסטי על הבסיסים
rnd = random.Random(172)
K = KG
cent = [info[i][2].xy.copy() for i in rnd.sample(range(41), K)]
for _ in range(40):
    lab = [min(range(K), key=lambda j: (inf[2].xy - cent[j]).length) for inf in info]
    for j in range(K):
        m = [info[i][2].xy for i in range(41) if lab[i] == j]
        if m: cent[j] = sum(m, Vector((0, 0))) / len(m)
groups = collections.defaultdict(list)
for i, l in enumerate(lab): groups[l].append(i)
BC = Vector(((bmin[0] + bmax[0]) / 2, (bmin[1] + bmax[1]) / 2))
for j in range(K): cent[j] = cent[j] + (BC - cent[j]) * 0.6
print('v172 groups', sorted(len(g) for g in groups.values()))

for j, g in groups.items():
    C = cent[j]
    gang = rnd.uniform(0, 2 * math.pi); gdx, gdy = math.cos(gang), math.sin(gang)   # (ג) כיוון משותף
    gfreq = rnd.uniform(0.8, 1.2); gph = rnd.uniform(0, 2 * math.pi)
    gtop = rnd.uniform(17.40, min(17.55, ZTOP))
    # הלשון הראשית: הקרובה ביותר למרכז
    g = sorted(g, key=lambda i: (info[i][2].xy - C).length)
    for n, i in enumerate(g):
        rings, ks, base0 = info[i]
        off = base0.xy - C
        if off.length > 0.05: off = off * (0.05 / off.length)
        if n == 0: off = off * 0.3
        bx, by = C.x + off.x, C.y + off.y
        z0 = base0.z - 0.03
        frac = 1.0 if n == 0 else rnd.uniform(0.45, 0.85)
        top = z0 + (gtop - z0) * frac
        Lz = top - z0
        R = rnd.uniform(0.09, 0.13) * (1.0 if n == 0 else 0.85)
        amp = rnd.uniform(0.10, 0.18) * Lz
        ph = gph + rnd.uniform(-0.5, 0.5)
        twist = rnd.uniform(0.5, 1.0) * rnd.choice((-1, 1))
        # (ב) נוטה אל ציר הגוף; נפרדת בשליש העליון
        sep = rnd.uniform(0.6, 1.4)
        for k in ks:
            idx = rings[k]
            if k == 1.0:
                r = 0.0
            else:
                r = R * math.sin(math.pi * (k ** 0.5)) * ((1 - k) ** 0.65)
                r = max(r, 0.015 if k == 0.0 else 0.0)
            s = amp * (k ** 1.4) * math.sin(2 * math.pi * gfreq * k + ph)
            pull = 1.0 - 0.9 * math.sin(math.pi * min(k, 0.7) / 1.4)   # מתקרבת לציר באמצע הגוף
            spread = sep * max(0.0, k - 0.75) * 0.14                    # מתפצלת למעלה
            ox, oy = off.x * pull, off.y * pull
            ol = math.hypot(ox, oy) or 1.0
            cx = C.x + ox + gdx * s + (ox / ol) * spread
            cy = C.y + oy + gdy * s + (oy / ol) * spread
            cz = z0 + Lz * k
            cen0 = sum((co[q] for q in idx), Vector()) / len(idx)
            rot = gang + twist * math.pi * k
            for q in idx:
                d = co[q] - cen0; a = math.atan2(d.y, d.x)
                lx = math.cos(a) * r; ly = math.sin(a) * r * 0.6
                ex = lx * math.cos(rot) - ly * math.sin(rot); ey = lx * math.sin(rot) + ly * math.cos(rot)
                px = min(max(cx + ex, bmin[0] + 0.01), bmax[0] - 0.01)
                py = min(max(cy + ey, bmin[1] + 0.01), bmax[1] - 0.01)
                me.vertices[q].co = Vector((px, py, min(cz, ZTOP)))
me.update()
assert len(me.polygons) == npoly
zs = [v.co.z for v in me.vertices]
assert max(zs) - vz <= 0.9
print('v172 tongues z', round(min(zs), 3), round(max(zs), 3))
o['v172'] = 'ממצא TP23v: 41 הלשונות בשלושה גופים קרובים – גוש אש אחד, לשונות נפרדות רק ברבע העליון – מראה בלבד'
t = D.materials['moked_medura_tongue_v153']; tn = t.node_tree.nodes
assert 'v172' not in t
tn['v170_k'].inputs[1].default_value = KE
el = tn['Color Ramp'].color_ramp.elements
for e, c in zip(el, [(1.0, 0.66, 0.10, 1), (1.0, 0.48, 0.04, 1), (1.0, 0.30, 0.02, 1), (0.80, 0.12, 0.0, 1), (0.40, 0.04, 0.0, 1)]):
    e.color = c
t['v172'] = 'פליטה ×%.1f (היה ×4 ב-v170), רמפה צהובה-רוויה בליבה ואדומה-כתומה בשוליים – מראה בלבד' % KE
if not test:
    sc['model_version'] = 'v172'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v172 ok', outp, KG, KE)
