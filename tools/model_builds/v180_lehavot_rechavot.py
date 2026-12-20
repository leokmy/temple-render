# v180 – סבב הענן 21.12.2026 01:35. מראה בלבד: שום מידה לא שונתה. רק קודקודי לשונות האש (fire__moked_medura_lehavot_v153) זזו,
#   ובמישור האופקי בלבד (z של כל קודקוד נשאר כמו ב-v179 – הגובה ≤ 0.9 מעל vol_v62 נשמר).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v180_lehavot_rechavot.py work/model.blend [--test] [--out X.blend]
#        [--wb 2.6] [--wt 1.5] [--pull 0.65]
#
# ממצא בעין (TP23zd על v179): הלשונות אטומות וכתומות יותר, אבל עדיין בנויות מצינורות דקים נפרדים – פסים אנכיים ולא גוף אש.
#   הסיבה (נבדקה ב-A/B של v179): הפסים באים מן הגאומטריה – 41 צינורות ברדיוס 4–9 ס"מ, שהמשניות שבהם עומדות 12–15 ס"מ מן הראשית.
# התיקון: כל טבעת בכל לשון מתרחבת סביב מרכזה (×wb בבסיס עד ×wt בקצה), ובסיסי המשניות נמשכים אל בסיס הראשית של הגוף
#   (pull×(1-h)², כלומר בבסיס בלבד), כך שהלשונות חופפות ומתמזגות למטה ונפרדות למעלה. כל קודקוד נשאר בתוך תיבת המשכב.
# מקור למקום ולקיום המדורה כמו v153–v179: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); פירוש המשניות לרמב"ם, מידות א,ו.
import bpy, bmesh, sys, collections, random
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(k, d): return float(args[args.index(k) + 1]) if k in args else d
WB, WT, PULL = arg('--wb', 2.6), arg('--wt', 1.5), arg('--pull', 0.65)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v180' and not test: print('already v180'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v179', sc.get('model_version')

o = D.objects['fire__moked_medura_lehavot_v153']; me = o.data
assert o.matrix_world == o.matrix_world.Identity(4)
bed = D.objects['fire__moked_medura_bed']; vol = D.objects['fire__moked_medura_vol_v62']
bc = [bed.matrix_world @ Vector(v) for v in bed.bound_box]
bmin = [min(p[i] for p in bc) for i in range(3)]; bmax = [max(p[i] for p in bc) for i in range(3)]
vz = min((vol.matrix_world @ Vector(v)).z for v in vol.bound_box)
H = [d.value for d in me.attributes['h'].data]
npoly = len(me.polygons); z_before = [v.co.z for v in me.vertices]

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
    ks = sorted(rings)
    cen = {k: sum((co[i] for i in rings[k]), Vector()) / len(rings[k]) for k in ks}
    info.append((rings, ks, cen))

# שלושת הגופים של v172–v174: k-means דטרמיניסטי על הבסיסים (זרע 174 כמו ב-v174); הראשית – הגבוהה בכל גוף
rnd = random.Random(174); K = 3
cent = [info[i][2][0.0].xy.copy() for i in rnd.sample(range(41), K)]
for _ in range(40):
    km = [min(range(K), key=lambda j: (inf[2][0.0].xy - cent[j]).length) for inf in info]
    for j in range(K):
        m = [info[i][2][0.0].xy for i in range(41) if km[i] == j]
        if m: cent[j] = sum(m, Vector((0, 0))) / len(m)
head = {j: max((i for i in range(41) if km[i] == j), key=lambda i: info[i][2][info[i][1][-1]].z) for j in set(km)}
lab = [head[km[i]] for i in range(41)]
print('v180 groups', sorted(collections.Counter(lab).values()))

for i in range(41):
    rings, ks, cen = info[i]
    mb = info[lab[i]][2][0.0]
    for k in ks:
        w = WB * (1 - k) + WT * k
        shift = (mb.xy - cen[0.0].xy) * PULL * (1 - k) ** 2 if lab[i] != i else Vector((0, 0))
        c = cen[k]
        for q in rings[k]:
            d = co[q] - c
            px = c.x + shift.x + d.x * w; py = c.y + shift.y + d.y * w
            px = min(max(px, bmin[0] + 0.01), bmax[0] - 0.01)
            py = min(max(py, bmin[1] + 0.01), bmax[1] - 0.01)
            me.vertices[q].co = Vector((px, py, co[q].z))
me.update()
assert len(me.polygons) == npoly
assert all(abs(v.co.z - z) < 1e-6 for v, z in zip(me.vertices, z_before))
assert max(z_before) - vz <= 0.9
o['v180'] = 'ממצא TP23zd: לשונות רחבות ×%.1f–×%.1f, בסיסי המשניות נמשכים ×%.2f אל הראשית – מתמזגות בבסיס; z לא השתנה – מראה בלבד' % (WB, WT, PULL)
if not test: sc['model_version'] = 'v180'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v180 ok', outp, WB, WT, PULL)
# A/B מקומי 640x360/16 במצלמה צמודה (loc -176.6,123.75,18.4 → -179.55,123.8,17.0, עדשה 40):
#   v179 / ×1.6–1.15, משיכה 0.35 / ×2.0–1.3, 0.5 / ×2.6–1.5, 0.65 – נבחר האחרון: שני גופי אש רחבים ומתמזגים בבסיס
#   במקום שורת צינורות דקים; עדיין נראים פסים אנכיים בתוך הגוף (רעש החומר).
