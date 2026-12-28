# v275 – סבב הענן 28.12.2026 04:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v275_pirurei_pecham.py work/model.blend [--test] [--out X.blend]
#
# ממצא 110 (א) (ענן 28.12 03:35, V274a/b והבודק, הערה 3): פירורי הגחלים fire__ember_crumbs_v274 נראים בשמש כחצץ
#   אפור-חום בפאות חדות, לא כגחלים. הסיבה: הם בחומר המשכב ember_bed_T089 (בסיס 0.06, חספוס 1.0 – בשמש אפור),
#   הנקודות הזוהרות שלו בקנה 22 גדולות מן הפירור, והצללה שטוחה (fc.smooth=False) מבליטה את הפאות.
#   המקור לגחלים ולאפר על המערכה: תמיד א,ד; ב,ב ("החלו מעלין באפר על גבי התפוח"); ב,ד (מקום המערכה); רמב"ם תמידין ומוספין ב,ו–ז, יב–יג. הגוון – הנחת מודל חזותית.
#   התיקון: (א) חומר חדש ember_crumbs_v275: פחם כהה (בסיס 0.018), חספוס 0.72, זוהר חלש בסדקים (קנה 70, סף גבוה,
#   עוצמה 0.9) – רוב הפירור שחור; (ב) 9 מתוך 40 פירורים (כ-22%, זרע קבוע 275, סף 0.33) בחומר האפר הלבן ash_T089 – גחלת שאוכלה;
#   (ג) הצללה חלקה. הקודקודים, התיבה ומספר הפירורים לא משתנים (assert). חומר המשכב עצמו לא שונה.
import bpy, bmesh, sys, random

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v275' and not test: print('already v275'); sys.exit(0)
assert sc.get('model_version') == 'v274', sc.get('model_version')

ob = D.objects['fire__ember_crumbs_v274']
me = ob.data
assert me.users == 1 and not ob.modifiers
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nv0, nf0 = len(me.vertices), len(me.polygons)

# (א) חומר הפחם
src = D.materials['ember_bed_T089']
m = D.materials.get('ember_crumbs_v275') or src.copy()
m.name = 'ember_crumbs_v275'
nt = m.node_tree; N = nt.nodes
p = N['Principled BSDF']
p.inputs['Base Color'].default_value = (0.018, 0.015, 0.013, 1.0)
p.inputs['Roughness'].default_value = 0.72
p.inputs['Emission Strength'].default_value = 0.9
vor = N['Voronoi Texture']; vor.inputs['Scale'].default_value = 70.0
cr = N['Color Ramp'].color_ramp
cr.elements[1].position = 0.62
cr.elements[2].position = 0.78; cr.elements[2].color = (0.60, 0.11, 0.008, 1.0)
cr.elements[3].position = 0.95
if not any(x.type == 'TEX_COORD' for x in N):
    tc = N.new('ShaderNodeTexCoord'); tc.name = 'v275_coord'
    nt.links.new(tc.outputs['Object'], vor.inputs['Vector'])
m['v275'] = 'פחם כהה לפירורים (ממצא 110 א; מראה בלבד)'
ash = D.materials['ash_T089']

# (ב)+(ג) שיוך לפי פירור (חלק מנותק) והצללה חלקה
me.materials.clear(); me.materials.append(m); me.materials.append(ash)
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
seen = set(); parts = []
for fc in bm.faces:
    if fc.index in seen: continue
    stack = [fc]; part = []; seen.add(fc.index)
    while stack:
        g = stack.pop(); part.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen: seen.add(h.index); stack.append(h)
    parts.append(part)
rnd = random.Random(275)
n_ash = 0
for part in parts:
    k = 1 if rnd.random() < 0.33 else 0
    n_ash += k
    for g in part: g.material_index = k; g.smooth = True
bm.to_mesh(me); bm.free(); me.update()
assert len(me.vertices) == nv0 and len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
assert len(parts) >= 25 and 0 < n_ash < len(parts), (len(parts), n_ash)
ob['v275'] = f'פירורי פחם כהים וחלקים, {n_ash} מתוך {len(parts)} באפר לבן (ממצא 110 א; מראה בלבד)'
print('crumbs', len(parts), 'ash', n_ash)

if not test:
    sc['model_version'] = 'v275'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v275 ok', outp)
