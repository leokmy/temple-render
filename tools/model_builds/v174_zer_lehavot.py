# v174 – סבב הענן 20.12.2026 20:35. מראה בלבד: שום מידה לא שונתה. רק קודקודי לשונות האש (fire__moked_medura_lehavot_v153) זזו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v174_zer_lehavot.py work/model.blend [--test] [--out X.blend] [--rmin 0.12] [--rmax 0.15]
#
# ממצא בעין (TP23x מול TP23w, סבב 19:35): שלוש לשונות בודדות כמחטים על משכב גחלים גדול ורובו כהה, בלי גוף אש ביניהן.
#   הסיבה: ב-v173 כל 41 הלשונות נמשכות אל ציר הגוף שלהן עד חצי הגובה ומגיעות כמעט לאותו גובה – בכל גוף הן מתלכדות לקו אחד.
# התיקון (מראה בלבד):
#   הלשון הראשית בכל גוף נשארת כמו ב-v173. בסיסי המשניות מתפזרים סביבה, 12–15 ס"מ ממרכז הגוף, בזוויות שוות (עם רעד),
#   בגובה 50%–80% מן הראשית, בלי משיכה אל הציר, עם נטייה קלה החוצה ונדנוד – זר להבות קטנות ונמוכות סביב כל לשון גבוהה.
#   הגבולות של measure_guard נשמרים: בתוך ערש הגחלים, גובה ≤ 0.9 מעל vol_v62, אותו מספר פאות. החומר לא השתנה.
#   מקור למקום ולקיום המדורה כמו v153–v173: משנה שבת א,יא; תמיד א,א; פירוש המשניות לרמב"ם, מידות א,ו.
import bpy, bmesh, sys, math, random, collections
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
RMIN = float(args[args.index('--rmin') + 1]) if '--rmin' in args else 0.12
RMAX = float(args[args.index('--rmax') + 1]) if '--rmax' in args else 0.15
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v174' and not test: print('already v174'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v173', sc.get('model_version')

o = D.objects['fire__moked_medura_lehavot_v153']; me = o.data
assert 'v174' not in o and o.matrix_world == o.matrix_world.Identity(4)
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
    tip = sum((co[i] for i in rings[1.0]), Vector()) / len(rings[1.0])
    info.append((rings, ks, base, tip))

# שלושת הגופים של v173 (k-means דטרמיניסטי על הבסיסים, כמו שם)
rnd = random.Random(174)
K = 3
cent = [info[i][2].xy.copy() for i in rnd.sample(range(41), K)]
for _ in range(40):
    lab = [min(range(K), key=lambda j: (inf[2].xy - cent[j]).length) for inf in info]
    for j in range(K):
        m = [info[i][2].xy for i in range(41) if lab[i] == j]
        if m: cent[j] = sum(m, Vector((0, 0))) / len(m)
groups = collections.defaultdict(list)
for i, l in enumerate(lab): groups[l].append(i)
print('v174 groups', sorted(len(g) for g in groups.values()))

for j, g in groups.items():
    C = cent[j]
    main = max(g, key=lambda i: info[i][3].z)          # הראשית: הגבוהה ביותר (ב-v173 – עד הגבול)
    mz0 = info[main][2].z; mL = info[main][3].z - mz0
    rest = [i for i in g if i != main]
    rnd.shuffle(rest)
    n = len(rest); a0 = rnd.uniform(0, 2 * math.pi)
    for m, i in enumerate(rest):
        rings, ks, base0, tip0 = info[i]
        ang = a0 + 2 * math.pi * m / n + rnd.uniform(-0.25, 0.25) * 2 * math.pi / n
        rad = rnd.uniform(RMIN, RMAX)
        ux, uy = math.cos(ang), math.sin(ang)
        bx, by = C.x + ux * rad, C.y + uy * rad
        z0 = base0.z
        Lz = mL * rnd.uniform(0.50, 0.80)
        R = rnd.uniform(0.04, 0.06)
        lean = rnd.uniform(0.02, 0.06)                   # נטייה קלה החוצה
        amp = rnd.uniform(0.08, 0.15) * Lz
        sdx, sdy = -uy, ux                               # נדנוד בניצב לכיוון היציאה
        ph = rnd.uniform(0, 2 * math.pi); fr = rnd.uniform(0.8, 1.3)
        twist = rnd.uniform(0.5, 1.0) * rnd.choice((-1, 1)); rot0 = rnd.uniform(0, math.pi)
        for k in ks:
            idx = rings[k]
            if k == 1.0:
                r = 0.0
            else:
                r = R * min(1.0, (k / 0.10) ** 0.5) * ((1 - k) ** 1.1)
                r = max(r, 0.015 if k == 0.0 else 0.0)
            s = amp * (k ** 1.4) * math.sin(2 * math.pi * fr * k + ph)
            cx = bx + ux * lean * k + sdx * s
            cy = by + uy * lean * k + sdy * s
            cz = z0 + Lz * k
            cen0 = sum((co[q] for q in idx), Vector()) / len(idx)
            rot = rot0 + twist * math.pi * k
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
print('v174 tongues z', round(min(zs), 3), round(max(zs), 3))
o['v174'] = 'ממצא TP23x: זר להבות – משניות מפוזרות %d–%d ס"מ סביב הראשית, 50%%–80%% מגובהה, בלי משיכה לציר – מראה בלבד' % (RMIN * 100, RMAX * 100)
if not test:
    sc['model_version'] = 'v174'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v174 ok', outp, RMIN, RMAX)
