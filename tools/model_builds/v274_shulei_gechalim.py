# v274 – סבב הענן 28.12.2026 03:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v274_shulei_gechalim.py work/model.blend [--test] [--out X.blend]
#
# ממצא 98 (ענן 27.12 15:34, V263a): משכב הגחלים fire__ember_bed_T089 נראה בתקריב כיריעה מרובעת דקה (1.4x1.4)
#   מונחת על הגג, בשוליים ישרים ופינות מורמות – כמו שטיח. הסיבה (bpy): רשת פתוחה 11x9, ושולי הרשת ב-z 24.86–24.98,
#   0.03–0.15 מעל גג המזבח (24.833), כך שמן הצד נראה פער ושפה ישרה.
#   המקור לגחלים: תמיד א,ד; ב,ד (מקום המערכה); רמב"ם תמידין ומוספין ב,ו–ז, יב. צורת השוליים – הנחת מודל חזותית.
#   התיקון: (א) קודקודי השוליים יורדים אל 24.838 (0.005 מעל הגג, כמו פיזור האפר של v261) ונמשכים פנימה אל רדיוס
#   גלי לפי הזווית (0.64 אמה ±19%) – קו מתאר עגול ולא סדור, בלי פינות הריבוע; הטבעת השנייה יורדת 65% מגובהה מעל הגג, השלישית 30%; הפנים לא זז.
#   (ב) עצם חדש fire__ember_crumbs_v274: כ-40 פירורי גחלים קטנים (0.02–0.05) סביב המשכב, באותו חומר ember_bed_T089;
#   פירור שחודר לגזרים (fire__logs_T084) או יוצא מתיבת המערכה – לא נוסף.
#   התיבה של המשכב רק קטנה או נשארת (assert). הרשת הישנה נשמרת: fire__ember_bed_T089_archv274 (fake user).
import bpy, bmesh, sys, mathutils, random
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v274' and not test: print('already v274'); sys.exit(0)
assert sc.get('model_version') == 'v273', sc.get('model_version')

ROOF = 24.833; EDGE_Z = 24.838
ob = D.objects['fire__ember_bed_T089']
assert ob.data.users == 1 and not ob.modifiers
mw = ob.matrix_world.copy(); inv = mw.inverted()
def bbw(o):
    p = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    return [tuple(round(min(v[i] for v in p), 4) for i in range(3)), tuple(round(max(v[i] for v in p), 4) for i in range(3))]
bb0 = bbw(ob)
assert bb0 == [(-62.0, 35.3, 24.853), (-60.6, 36.7, 24.9902)], bb0
old = ob.data
keep = old.copy(); keep.name = 'fire__ember_bed_T089_archv274'; keep.use_fake_user = True
me = old.copy(); me.name = 'fire__ember_bed_T089_v274'

bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table()
# טבעות לפי מרחק טופולוגי מן השוליים
ring = {v.index: 0 for v in bm.verts if v.is_boundary}
front = [bm.verts[i] for i in ring]
for r in (1, 2):
    nxt = []
    for v in front:
        for e in v.link_edges:
            u = e.other_vert(v)
            if u.index not in ring: ring[u.index] = r; nxt.append(u)
    front = nxt
assert len([i for i in ring if ring[i] == 0]) == 36
rnd = random.Random(274)
import math
PH = [rnd.uniform(0, 6.283) for _ in range(3)]
cw = mathutils.Vector((-61.3, 36.0, 0))
FALL = {0: 1.0, 1: 0.65, 2: 0.30}
for v in bm.verts:
    r = ring.get(v.index)
    if r is None: continue
    w = mw @ v.co
    w.z = EDGE_Z + (w.z - EDGE_Z) * (1 - FALL[r]) if w.z > EDGE_Z else w.z
    if r in (0, 1):
        # קו מתאר גלי ועגול: הרדיוס ממרכז המשכב לא עולה על R(a) (פינות הריבוע נמשכות פנימה)
        a = math.atan2(w.y - 36.0, w.x + 61.3)
        R = 0.64 * (1 + 0.10 * math.sin(3 * a + PH[0]) + 0.06 * math.sin(5 * a + PH[1]) + 0.03 * math.sin(11 * a + PH[2])) - (0.10 if r == 1 else 0.0)
        dx, dy = w.x + 61.3, w.y - 36.0; dd = math.hypot(dx, dy)
        if dd > R: w.x = -61.3 + dx * R / dd; w.y = 36.0 + dy * R / dd
    if r == 0: w.z = EDGE_Z
    v.co = inv @ w
for fc in bm.faces: fc.smooth = True
bm.normal_update(); bm.to_mesh(me); bm.free()
ob.data = me
me.update(); bpy.context.view_layer.update()
bb1 = bbw(ob)
assert all(bb1[0][i] >= bb0[0][i] - 0.016 for i in range(2)) and all(bb1[1][i] <= bb0[1][i] + 1e-4 for i in range(3)), (bb1, bb0)
assert bb1[0][2] >= ROOF, bb1
ob['v274'] = 'שוליים מתנמכים אל הגג וקו מתאר לא סדור (ממצא 98; מראה בלבד); הרשת הישנה: fire__ember_bed_T089_archv274'

# (ב) פירורי גחלים
logs = D.objects['fire__logs_T084']
dg = bpy.context.evaluated_depsgraph_get()
bvh_logs = BVHTree.FromObject(logs, dg)
logs_inv = logs.matrix_world.inverted()
mat = D.materials['ember_bed_T089']
cbm = bmesh.new(); n_ok = 0; tries = 0
while n_ok < 40 and tries < 400:
    tries += 1
    side = rnd.randrange(4); t = rnd.uniform(-0.75, 0.75); out = rnd.uniform(-0.05, 0.22)
    if side == 0: x, y = -60.6 + out, 36.0 + t
    elif side == 1: x, y = -62.0 - out, 36.0 + t
    elif side == 2: x, y = -61.3 + t, 36.7 + out
    else: x, y = -61.3 + t, 35.3 - out
    s = rnd.uniform(0.02, 0.05)
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=1.0)
    for v in tmp.verts:
        j = rnd.uniform(0.75, 1.2)
        v.co = mathutils.Vector((v.co.x * s * j, v.co.y * s * j * rnd.uniform(0.7, 1.1), v.co.z * s * 0.45 * j))
    zmin = min(v.co.z for v in tmp.verts)
    for v in tmp.verts: v.co += mathutils.Vector((x, y, ROOF + 0.003 - zmin))
    # בדיקת חדירה לגזרים: כל קודקוד מחוץ לגזרים ובמרחק 0.01 לפחות
    bad = False
    for v in tmp.verts:
        loc, nrm, idx, dist = bvh_logs.find_nearest(logs_inv @ v.co)
        if loc is not None and dist < 0.01: bad = True; break
    if not bad:
        pc = mathutils.Vector((x, y, 0))
        # מחוץ לתיבת המשכב החדשה או מתחת לגובה השוליים בלבד
        inside = bb1[0][0] + 0.05 < x < bb1[1][0] - 0.05 and bb1[0][1] + 0.05 < y < bb1[1][1] - 0.05
        if inside: bad = True
    if not bad:
        tmp.to_mesh(tmpme := D.meshes.new('tmp_crumb')); cbm.from_mesh(tmpme); D.meshes.remove(tmpme); n_ok += 1
    tmp.free()
assert n_ok >= 25, n_ok
for fc in cbm.faces: fc.smooth = False
cme = D.meshes.new('fire__ember_crumbs_v274'); cbm.to_mesh(cme); cbm.free()
cme.materials.append(mat)
cob = D.objects.new('fire__ember_crumbs_v274', cme)
for c in ob.users_collection: c.objects.link(cob)
cob['v274'] = 'פירורי גחלים סביב משכב הגחלים (ממצא 98; מראה בלבד; תמיד א,ד)'
cob['source'] = 'תמיד א,ד; ב,ד; רמב"ם תמידין ומוספין ב,ו–ז, יב – הצורה הנחת מודל'
bpy.context.view_layer.update()
cb = bbw(cob)
assert cb[0][2] >= ROOF and cb[1][2] < 24.95, cb
print('bed bb', bb1, 'crumbs', n_ok, 'tries', tries, 'crumbs bb', cb)

if not test:
    sc['model_version'] = 'v274'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v274 ok', outp)
