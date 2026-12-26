# v246 – סבב הענן 26.12.2026 21:34. ממצא 85: האולם הגדול של בית המוקד ("בית גדול היה") היה במודל רק טרקלין צר בחצי הצפוני
#   (22x7, y 118.5–125.5). החלק הדרומי (y 103.5–112.5) היה תיבה מוצקה, וקיר אמה (y 117.5–118.5) סגר את שער בית המוקד שבכותל העזרה.
# התיקון (גאומטריה פנימית בלבד; המתאר החיצוני, הרוחב 24, העומק 9+5+9, הגובה, הדלתות והלשכות לא זזים):
#   1. החלק הדרומי נחלל כהמשך הטרקלין: x ‎-181..-159, y 104.5..112.5, רצפה 16.5, תקרה 37.5, קירות אמה – כמו v53 (הנחות מודל).
#   2. בקיר שבין השער לטרקלין הצפוני נפתח פתח ברוחב השער ובגובהו (x ‎-175..-165, z 16.5..33.5), וברצועה שבתוך כותל העזרה
#      נוספה רצפה ב-16.5. כך החלק שבקודש והחלק שבחול נעשים בית אחד: "שתים בקדש ושתים בחל, וראשי פספסין מבדילין בין קדש לחל"
#      (מידות א,ו), וברטנורא שם: "קצתו בנוי בתוך העזרה... ומקצתו בחל". כותל העזרה עובר בתוכו כקשת.
#      [תיקון אחרי הבודק, 26.12: הנוסח הקודם ייחס למשנה "חציו בקודש וחציו בחול", ולשון זו אינה במשנה.] הפספסין (v64) נשארים בקו הגבול.
#   3. רובד אבן שני לאורך הקיר הדרומי, כמו moked_rovdin – "בית גדול היה, מוקף רובדין של אבן" (תמיד א,א).
#   4. תאורת מילוי חלשה בחלק הדרומי (מראה בלבד, כמו L_moked_haulam_v171).
# מקור: מידות א,ו–ח ("בית המוקד כיפה, ובית גדול היה מוקף רובדין של אבן"; "שתים בקודש ושתים בחול"); תמיד א,א; רמב"ם בית הבחירה ה,ט; ח,ה (תוקן מ-ה,ח אחרי הבודק).
#   מידות האולם הפנימי – הנחת מודל (כמו v53). שום מידה ב-measures.json לא משתנה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v246_moked_bayit_gadol.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os
from mathutils import Vector as V
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v246' and not test: print('already v246'); sys.exit(0)
assert sc.get('model_version') == 'v245', sc.get('model_version')
o = bpy.data.objects['moked__m_ffffff_0.00_0.90_tex']
assert o.matrix_world.is_identity if hasattr(o.matrix_world, 'is_identity') else all(abs(o.matrix_world[i][j] - (i == j)) < 1e-9 for i in range(4) for j in range(4))
me = o.data
def bbox(ob):
    return tuple(tuple(round(f(v[i] for v in [ob.matrix_world @ V(c) for c in ob.bound_box]), 4) for i in range(3)) for f in (min, max))
bb0 = bbox(o)
assert bb0 == ((-182.0, 103.5, 6.0), (-158.0, 126.5, 40.0)), bb0
# archive copy of the old mesh (not rendered), per project rule: nothing is deleted
arc = o.copy(); arc.data = me.copy(); arc.name = 'archv245_moked__m_ffffff_0.00_0.90_tex'; arc.data.name = arc.name
col = bpy.data.collections.get('archive_v245') or bpy.data.collections.new('archive_v245')
if col.name not in sc.collection.children: sc.collection.children.link(col)
col.objects.link(arc); arc.hide_render = True; arc.hide_viewport = True
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
E = 1e-3
def fb(fc):
    vs = [v.co for v in fc.verts]
    return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
def plane_faces(axis, val, nsign):
    out = []
    for fc in bm.faces:
        mn, mx = fb(fc)
        if abs(mn[axis] - val) < E and abs(mx[axis] - val) < E and fc.normal[axis] * nsign > 0.5: out.append(fc)
    return out
# (a) south box: faces at y=112.5 facing +y (into the azara wall) – removed (3 pieces)
kill = [fc for fc in plane_faces(1, 112.5, +1) if fb(fc)[0][2] < 16.01 and fb(fc)[1][2] > 39.99]
assert len(kill) == 3, len(kill)
# (b) wall between the gate strip and the northern traklin: y=117.5 (-y, z 6..40) and y=118.5 (+y, z 16.5..37.5) spanning x -175..-165
f8 = [fc for fc in plane_faces(1, 117.5, -1) if fb(fc)[0][0] < -174.9 and fb(fc)[1][0] > -165.1]
f20 = [fc for fc in plane_faces(1, 118.5, +1) if fb(fc)[0][0] < -174.9 and fb(fc)[1][0] > -165.1]
assert len(f8) == 1 and len(f20) == 1, (len(f8), len(f20))
m8, M8 = fb(f8[0]); m20, M20 = fb(f20[0])
assert abs(m8[2] - 6) < E and abs(M8[2] - 40) < E and abs(m20[2] - 16.5) < E and abs(M20[2] - 37.5) < E, (m8, M8, m20, M20)
mat = kill[0].material_index
bmesh.ops.delete(bm, geom=kill + f8 + f20, context='FACES_ONLY')
new = []
def quad(pts, want):
    vs = [bm.verts.new(V(p)) for p in pts]
    fc = bm.faces.new(vs); fc.normal_update()
    if fc.normal.dot(V(want)) < 0: fc.normal_flip()
    fc.material_index = mat; new.append(fc); return fc
def rect(axis, val, a0, a1, b0, b1, want):
    # rectangle in plane axis=val; (a,b) are the other two axes in order
    o2 = [i for i in range(3) if i != axis]
    pts = []
    for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)):
        p = [0, 0, 0]; p[axis] = val; p[o2[0]] = a; p[o2[1]] = b; pts.append(p)
    return quad(pts, want)
X0, X1, Y0, Y1, Z0, Z1 = -181.0, -159.0, 104.5, 112.5, 16.5, 37.5
# south cavity (normals inward)
rect(2, Z0, X0, X1, Y0, Y1, (0, 0, 1)); rect(2, Z1, X0, X1, Y0, Y1, (0, 0, -1))
rect(0, X0, Y0, Y1, Z0, Z1, (1, 0, 0)); rect(0, X1, Y0, Y1, Z0, Z1, (-1, 0, 0))
rect(1, Y0, X0, X1, Z0, Z1, (0, 1, 0))
# frame at y=112.5 between the outer shell and the cavity (lies against the azara wall)
rect(1, 112.5, -182.0, X0, 16.0, 40.0, (0, 1, 0)); rect(1, 112.5, X1, -158.0, 16.0, 40.0, (0, 1, 0))
rect(1, 112.5, X0, X1, 16.0, Z0, (0, 1, 0)); rect(1, 112.5, X0, X1, Z1, 40.0, (0, 1, 0))
# rebuilt y=117.5 face (-y) around the opening x -175..-165, z 16.5..33.5
GX0, GX1, GZ0, GZ1 = -175.0, -165.0, 16.5, 33.5
rect(1, 117.5, m8[0], GX0, 6.0, 40.0, (0, -1, 0)); rect(1, 117.5, GX1, M8[0], 6.0, 40.0, (0, -1, 0))
rect(1, 117.5, GX0, GX1, 6.0, GZ0, (0, -1, 0)); rect(1, 117.5, GX0, GX1, GZ1, 40.0, (0, -1, 0))
# rebuilt y=118.5 face (+y)
rect(1, 118.5, m20[0], GX0, 16.5, 37.5, (0, 1, 0)); rect(1, 118.5, GX1, M20[0], 16.5, 37.5, (0, 1, 0))
rect(1, 118.5, GX0, GX1, GZ1, 37.5, (0, 1, 0))
# jambs, lintel and sill of the opening, and the floor through the gate strip (inside the azara wall line)
rect(0, GX0, 117.5, 118.5, GZ0, GZ1, (1, 0, 0)); rect(0, GX1, 117.5, 118.5, GZ0, GZ1, (-1, 0, 0))
rect(2, GZ1, GX0, GX1, 117.5, 118.5, (0, 0, -1)); rect(2, GZ0, GX0, GX1, 112.5, 118.5, (0, 0, 1))
bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
assert bbox(o) == bb0, (bbox(o), bb0)
o['v246'] = 'ממצא 85: החלק הדרומי נחלל (x -181..-159, y 104.5..112.5, z 16.5..37.5) ופתח 10x17 בקיר שבין שער בית המוקד לטרקלין הצפוני; המתאר החיצוני לא שונה. מידות א,ו–ח; תמיד א,א.'
o['version'] = 'v246'
# (c) second stone rovad along the south wall, a copy of moked_rovdin (same section and material)
rv = bpy.data.objects['moked_rovdin']; rb = bbox(rv)
assert rb == ((-176.0, 124.5, 16.5), (-164.0, 125.5, 17.5)), rb
r2 = rv.copy(); r2.data = rv.data.copy(); r2.name = r2.data.name = 'moked_rovdin_darom_v246'
for c in rv.users_collection: c.objects.link(r2)
cy = (rb[0][1] + rb[1][1]) / 2
r2.matrix_world.translation = rv.matrix_world.translation + V((0, (Y0 + 0.5) - cy, 0))  # 104.5..105.5
r2['v246'] = 'רובד אבן לאורך הקיר הדרומי של בית המוקד – "מוקף רובדין של אבן" (תמיד א,א); מידותיו כמו moked_rovdin (הנחת מודל)'
bpy.context.view_layer.update()
assert bbox(r2) == ((-176.0, 104.5, 16.5), (-164.0, 105.5, 17.5)), bbox(r2)
# (d) a dim fill light in the southern part (look only)
L = bpy.data.lights.new('L_moked_darom_v246', 'AREA'); L.energy = 300.0; L.size = 6.0; L.color = (1.0, 0.82, 0.62)
lo = bpy.data.objects.new('L_moked_darom_v246', L); sc.collection.objects.link(lo); lo.location = (-170.0, 108.5, 33.0)
lo['v246'] = 'תאורת מילוי חלשה בחלק הדרומי של בית המוקד (מראה בלבד, כמו L_moked_haulam_v171)'
# sanity: the southern cavity is now open air, and the opening connects it to the northern traklin
dg = bpy.context.evaluated_depsgraph_get()
for p, d, lo_, hi_ in [((-170, 108, 19), (0, 0, 1), 37.4, 37.6), ((-170, 108, 19), (0, 0, -1), 16.4, 16.6),
                       ((-170, 108, 19), (0, 1, 0), 121.0, 126.0), ((-170, 121, 19), (0, -1, 0), 104.4, 106.0)]:
    h = sc.ray_cast(dg, V(p), V(d)); ax = 2 if d[2] else 1
    assert h[0] and lo_ <= h[1][ax] <= hi_, (p, d, h[0] and h[4].name, h[0] and tuple(h[1]))
    assert h[2].dot(V(d)) < 0, ('backface', p, d, h[4].name)
if not test:
    sc['model_version'] = 'v246'
    sc['v246_note'] = 'beit hamoked: southern half hollowed as one great hall with the northern traklin (opening 10x17 through the gate in the azara wall line), second stone rovad on the south wall, dim fill light. Outer outline, doors, chambers and all measures unchanged. Middot 1,6-8; Tamid 1,1.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v246' if not test else 'test', outp, 'new faces', len(new))
