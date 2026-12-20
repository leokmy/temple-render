# v166 – סבב הענן 20.12.2026 13:35. מראה בלבד: שום מידה לא שונתה. רק קודקודי לשונות האש (fire__moked_medura_lehavot_v153) זזו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v166_ichud_lehavot.py work/model.blend [--test] [--out X.blend]
#
# ממצא בעין (TP23p, סבב 12:35): מן התחנה 41 הלשונות נראות ככ-40 נרות צהובים דקים ונפרדים ולא כאש אחת.
#   הסיבה: לכל לשון בסיס משלה, מפוזר על פני כל ערש הגחלים (1.2 × 1.8 מ'), ורדיוס הבטן 3.5–5.5 ס"מ בלבד – אין חפיפה בין לשונות.
# התיקון (אותם קודקודים, אותו מספר, אותו מאפיין h; הטבעות נבנות מחדש כמו ב-v164):
#   (א) הלשונות מקובצות (k-means על מקום הבסיס) לשבעה גופי אש. בכל גוף הבסיסים מתקרבים למרכז הגוף (עד 7 ס"מ ממנו),
#       והבטנים רחבות (6–9 ס"מ) וחופפות – כך שהבסיס הוא גוף אש אחד.
#   (ב) בכל גוף הלשון הראשית גבוהה (קצה ב-17.40–17.55, עד 0.87 מעל vol_v62) והאחרות 45%–85% ממנה, נוטות אל ציר הגוף
#       ונפרדות רק בשליש העליון – לשונות שעולות מגוף אחד, לא נרות.
#   (ג) הפיתול (S) מתון יותר (10%–18% מן האורך) ובאותו כיוון בכל גוף, כמו אש שנושבת יחד.
#   הגבולות של measure_guard נשמרים: בתוך ערש הגחלים ±0.05, גובה ≤ 0.9 מעל vol_v62, לפחות 4320 פאות.
#   מקור למקום ולקיום המדורה כמו v153–v165: משנה שבת א,יא; תמיד א,א כפירוש המשניות לרמב"ם מידות א,ו ותמיד ג,ג.
import bpy, bmesh, sys, math, random, collections
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v166' and not test: print('already v166'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v165', sc.get('model_version')

o = D.objects['fire__moked_medura_lehavot_v153']; me = o.data
assert 'v166' not in o and o.matrix_world == o.matrix_world.Identity(4)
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
rnd = random.Random(166)
K = 7
cent = [info[i][2].xy.copy() for i in rnd.sample(range(41), K)]
for _ in range(40):
    lab = [min(range(K), key=lambda j: (inf[2].xy - cent[j]).length) for inf in info]
    for j in range(K):
        m = [info[i][2].xy for i in range(41) if lab[i] == j]
        if m: cent[j] = sum(m, Vector((0, 0))) / len(m)
groups = collections.defaultdict(list)
for i, l in enumerate(lab): groups[l].append(i)
print('v166 groups', sorted(len(g) for g in groups.values()))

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
        if off.length > 0.07: off = off * (0.07 / off.length)
        if n == 0: off = off * 0.3
        bx, by = C.x + off.x, C.y + off.y
        z0 = base0.z - 0.03
        frac = 1.0 if n == 0 else rnd.uniform(0.45, 0.85)
        top = z0 + (gtop - z0) * frac
        Lz = top - z0
        R = rnd.uniform(0.06, 0.09) * (1.0 if n == 0 else 0.85)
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
            pull = 1.0 - 0.8 * math.sin(math.pi * min(k, 0.6) / 1.2)   # מתקרבת לציר באמצע הגוף
            spread = sep * max(0.0, k - 0.66) * 0.12                    # מתפצלת למעלה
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
print('v166 tongues z', round(min(zs), 3), round(max(zs), 3))
o['v166'] = 'ממצא TP23p: 41 הלשונות מקובצות לשבעה גופי אש – בסיסים קרובים ובטנים חופפות, לשון ראשית גבוהה ולשונות משנה שנפרדות בשליש העליון – מראה בלבד'
if not test:
    sc['model_version'] = 'v166'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v166 ok', outp)
