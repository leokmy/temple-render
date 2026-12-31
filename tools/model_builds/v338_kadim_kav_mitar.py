# v338 – סבב הענן 31.12.2026 14:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודים קיימים אינם זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v338_kadim_kav_mitar.py work/model.blend [--test] [--out X.blend]
#
# ממצא (V337a, ריצה 52957831627): קו המתאר של כדי בית שמניה (v132; מידות ב,ה; רמב"ם בית הבחירה ה,ח) מצולע בתקריב.
#   הסיבה: לכל כד 20 מקטעים בלבד (v132), וההחלקה (use_smooth) מחליקה את ההצללה ולא את קו המתאר.
# התיקון: מגביל Subdivision (Catmull-Clark; תצוגה 0, רינדור 2) לכל 102 הכדים ולמכסים (v337_mikse_*);
#   לטבעת הבסיס (z=6.0, רצפת הלשכה) crease 1.0 – הבסיס נשאר שטוח ובמקומו, הכד לא "צף" ולא שוקע ברצפה.
#   הקודקודים עצמם לא זזים; ההחלקה מקטינה את הרדיוס הנראה בפחות מ-2% (מספר הכדים וגודלם – הנחת הדגם, בלי טענה למידה).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v338test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v338' and not test: print('already v338'); sys.exit(0)
assert sc.get('model_version') == 'v337', sc.get('model_version')
FLOOR = 6.0
jars = sorted([o for o in D.objects if o.name.startswith('v132_kad_') and o.type == 'MESH'], key=lambda o: o.name)
lids = sorted([o for o in D.objects if o.name.startswith('v337_mikse_') and o.type == 'MESH'], key=lambda o: o.name)
assert len(jars) == 102 and len(lids) == 43, (len(jars), len(lids))
def snap():
    return {o.name: tuple(round(c, 5) for r in o.matrix_world for c in r) for o in D.objects}
def verts():
    return {o.name: tuple(round(c, 5) for v in o.data.vertices for c in v.co) for o in jars + lids}
s0, v0 = snap(), verts()
nc = 0
for o in jars:
    me = o.data
    assert me.users == 1 and not o.modifiers, o.name
    cr = me.attributes.get('crease_edge') or me.attributes.new('crease_edge', 'FLOAT', 'EDGE')
    for e in me.edges:
        a, b = me.vertices[e.vertices[0]].co, me.vertices[e.vertices[1]].co
        if abs(a.z - FLOOR) < 1e-4 and abs(b.z - FLOOR) < 1e-4:
            cr.data[e.index].value = 1.0; nc += 1
for o in jars + lids:
    m = o.modifiers.new('v338_subsurf', 'SUBSURF')
    m.levels = 0; m.render_levels = 2; m.use_creases = True; m.quality = 3
    if o in lids:   # שפת המכסה העליונה והתחתונה נשארות חדות מעט
        me = o.data
        cr = me.attributes.get('crease_edge') or me.attributes.new('crease_edge', 'FLOAT', 'EDGE')
        zs = [v.co.z for v in me.vertices]; lo, hi = min(zs), max(zs)
        for e in me.edges:
            a, b = me.vertices[e.vertices[0]].co.z, me.vertices[e.vertices[1]].co.z
            if (abs(a - lo) < 1e-5 and abs(b - lo) < 1e-5) or (abs(a - hi) < 1e-5 and abs(b - hi) < 1e-5):
                cr.data[e.index].value = 0.7
assert nc == 102 * 20, nc
assert snap() == s0, 'עצם זז'
assert verts() == v0, 'קודקוד זז'
D.materials['v132_kad_cheres']['v338'] = 'קו מתאר עגול לכדים ולמכסים: Subdivision ברינדור 2, בסיס חד (ממצא V337a); מראה בלבד'
if not test: sc['model_version'] = 'v338'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v338 OK ->', outp, 'creases', nc)
