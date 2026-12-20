# v164 – סבב הענן 20.12.2026 11:35. מראה בלבד: שום מידה לא שונתה. רק קודקודי לשונות האש (fire__moked_medura_lehavot_v153) זזו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v164_tzurat_lehavot.py work/model.blend [--test] [--out X.blend]
#
# ממצא בעין (TP23n, סבב 10:35): הלשונות נראות כעמודים קצרים ולא כלהבות. הסיבה: הצורה, לא הצבע.
#   41 הלשונות של v153 הן צינורות כמעט ישרים (19 טבעות × 8 קודקודים, רדיוס 1.6–2.1 ס"מ, סטייה צדית כ-2 ס"מ בלבד),
#   בהצללה שטוחה (sharp_face), ובסיסן מעל פני הגחלים – ולכן בסיס צהוב "מרובע" נראה לעין.
# התיקון (אותם קודקודים, אותו מספר, אותו מאפיין h; הטבעות נבנות מחדש סביב אותו בסיס ואותו גובה):
#   (א) פרופיל להבה: בטן רחבה ברבע התחתון (רדיוס 3.5–5.5 ס"מ) ומתחדדת לחוד: r = R·sin(π·h^0.55)·(1-h)^0.6.
#   (ב) פיתול: סטייה צדית בצורת S (גל אחד עד אחד וחצי לאורך הלשון), שגדלה כלפי מעלה, עד כ-25% מגובה הלשון;
#       חתך הלשון משוטח (1 : 0.55) ומסתובב לאורכה – כמו לשון אש אמיתית.
#   (ג) הבסיס שוקע 3 ס"מ בתוך הגחלים (בתוך ערש הגחלים; הגובה העליון לא עולה).
#   (ד) הצללה חלקה (sharp_face = False).
#   הגבולות של measure_guard נשמרים: בתוך ערש הגחלים ±0.05, גובה ≤ 0.9 מעל vol_v62, לפחות 4320 פאות.
#   מקור למקום ולקיום המדורה כמו v153–v163: משנה שבת א,יא; תמיד א,א כפירוש המשניות לרמב"ם מידות א,ו ותמיד ג,ג.
import bpy, bmesh, sys, math, random, collections
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v164' and not test: print('already v164'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v163', sc.get('model_version')

o = D.objects['fire__moked_medura_lehavot_v153']; me = o.data
assert 'v164' not in o and o.matrix_world == o.matrix_world.Identity(4)
bed = D.objects['fire__moked_medura_bed']
bc = [bed.matrix_world @ Vector(v) for v in bed.bound_box]
bmin = [min(p[i] for p in bc) for i in range(3)]; bmax = [max(p[i] for p in bc) for i in range(3)]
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

rnd = random.Random(164)
co = [v.co.copy() for v in me.vertices]
for c in comps:
    rings = collections.defaultdict(list)
    for i in c: rings[round(H[i], 4)].append(i)
    ks = sorted(rings); assert ks[0] == 0.0 and ks[-1] == 1.0
    base = sum((co[i] for i in rings[0.0]), Vector()) / len(rings[0.0])
    top = sum((co[i] for i in rings[1.0]), Vector()) / len(rings[1.0])
    L = top.z - base.z
    z0 = base.z - 0.03                      # (ג) הבסיס שוקע בגחלים
    Lz = top.z - z0
    R = rnd.uniform(0.035, 0.055) * min(1.0, L / 0.35)
    amp = rnd.uniform(0.14, 0.25) * L
    freq = rnd.uniform(0.9, 1.5); ph = rnd.uniform(0, 2 * math.pi)
    ang = rnd.uniform(0, 2 * math.pi); dx, dy = math.cos(ang), math.sin(ang)
    lean = rnd.uniform(-0.06, 0.06) * L
    twist = rnd.uniform(0.6, 1.4) * rnd.choice((-1, 1))
    for k in ks:
        idx = rings[k]
        if k == 1.0:
            r = 0.0
        else:
            r = R * math.sin(math.pi * (k ** 0.55)) * ((1 - k) ** 0.6)
            r = max(r, 0.012 if k == 0.0 else 0.0)
        s = amp * (k ** 1.4) * math.sin(2 * math.pi * freq * k + ph) - amp * (k ** 1.4) * math.sin(ph) * 0  # S צדית
        cx = base.x + dx * s - dy * lean * k
        cy = base.y + dy * s + dx * lean * k
        cz = z0 + Lz * k
        cen0 = sum((co[i] for i in idx), Vector()) / len(idx)
        rot = ang + twist * math.pi * k
        for i in idx:
            d = co[i] - cen0; a = math.atan2(d.y, d.x)
            lx = math.cos(a) * r; ly = math.sin(a) * r * 0.55           # חתך משוטח
            ex = lx * math.cos(rot) - ly * math.sin(rot); ey = lx * math.sin(rot) + ly * math.cos(rot)
            px = min(max(cx + ex, bmin[0] + 0.01), bmax[0] - 0.01)
            py = min(max(cy + ey, bmin[1] + 0.01), bmax[1] - 0.01)
            me.vertices[i].co = Vector((px, py, cz))
for p in me.polygons: p.use_smooth = True
me.update()
assert len(me.polygons) == npoly
zs = [v.co.z for v in me.vertices]
print('v164 tongues z', round(min(zs), 3), round(max(zs), 3))
o['v164'] = 'ממצא TP23n: צורת להבה – בטן רחבה, חידוד, פיתול S, חתך משוטח ומסתובב, בסיס שוקע 3 ס"מ בגחלים, הצללה חלקה – מראה בלבד'
if not test:
    sc['model_version'] = 'v164'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v164 ok', outp)
