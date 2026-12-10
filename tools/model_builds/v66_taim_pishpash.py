# v66 – התאים כחלל בגוש הבית בצפון (T-818): רצועת תאים בשלוש קומות 5/6/7 ורובד בכותל ההיכל, כותל התא 5, המסבה 3,
# והתא שבקרן מזרחית צפונית בחמשה פתחיו; הפשפש הצפוני פתוח.
# סוכן א, לילה לט, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v66_taim_pishpash.py work/model.blend   (שומר את הקובץ במקומו)
#
# מקורות:
#   מידות ד,ז: "כותל המסבה חמש, והמסבה שלש, כותל התא חמש, והתא שש, כותל ההיכל שש" (M149–M151; המעטפת 70/25/17 אינה משתנה).
#   מידות ד,ד; רמב"ם בית הבחירה ד,ט: "יציע התחתונה חמש ורובד על גבה שש, ויציע אמצעית שש ורובד על גבה שבע, והעליונה שבע"
#     (M153–M155): כותל ההיכל נסוג אמה בכל קומה (7/6/5 מן פני ההיכל y 55), ופני כותל התא נשארים ב-y 67.
#   מידות ד,ג: "חמשה עשר בצפון ... חמשה על גבי חמשה וחמשה על גביהם" – חמשה תאים בכל קומה; "שלשה פתחים היו לכל אחד ואחד,
#     אחד לתא מן הימין ואחד לתא מן השמאל ואחד לתא שעל גביו. ובקרן מזרחית צפונית היו חמשה פתחים: אחד לתא מן הימין,
#     ואחד לתא שעל גביו, ואחד למסבה, ואחד לפשפש, ואחד להיכל".
#   מידות ד,ב; תמיד ג,ז: "נטל את המפתח ופתח את הפשפש, ונכנס לתא, ומן התא אל ההיכל" – הפשפש הצפוני פתוח (הדלת סובבה פנימה).
#     הפשפש הדרומי נשאר סגור ("לא נכנס בו אדם מעולם").
#   מידות ד,ה: "ומסבה היתה עולה מקרן מזרחית צפונית לקרן צפונית מערבית" – כאן נבנה רק הקטע הצפוני העולה (z 22 → 52).
# מידת מודל M168 (אין לה מקור; במקור נכתב כאן M166, שתפוס למעקה – תוקן ב-T-832): קומה פנימית 9, תקרה אמה (רצפות z 22/32/42, גג התאים 52), מחיצות בין התאים אמה, פתחים 2×4,
#   פתח לתא שעל גביו 1.5×1.5, המסבה גובה 7. אין שינוי בשום מידה קיימת.
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v66': print('already v66'); sys.exit(0)
assert sc.get('model_version') == 'v65', sc.get('model_version')

X0, X1 = -131.0, -198.0            # פני הכותל שבין האולם לתאים (המשך כותל ההיכל, x -125..-131) עד פני כותל קה"ק המערבי מבחוץ
YH, YT, YW, YM = 55.0, 67.0, 72.0, 75.0   # פני ההיכל, פני כותל התא, פני כותל המסבה הפנימיים, סוף המסבה (כותל המסבה 75..80)
FLOORS = [22.0, 32.0, 42.0]; CLEAR = 9.0  # M168
CELL_Y0 = [YH + 7, YH + 6, YH + 5]       # 62, 61, 60 – יציע 5/6/7 (M153–M155)
PART = 1.0; NC = 5
L = (X0 - X1 - PART * (NC - 1)) / NC     # 12.6
DOOR_W, DOOR_H = 2.0, 4.0
cells = []                               # (story, i, xe, xw, y0)
for s, z0 in enumerate(FLOORS):
    for i in range(NC):
        xe = X0 - i * (L + PART); xw = xe - L
        cells.append((s, i, xe, xw, CELL_Y0[s]))


def box(bm, a, b):
    vs = [bm.verts.new((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[k] for k in q])


def prism(bm, xa, xb, za, zb, h, y0, y1):
    """מנסרה משופעת: רצפה מ-(xa,za) עד (xb,zb), גובה h."""
    P = [(xa, za), (xb, zb), (xb, zb + h), (xa, za + h)]
    v0 = [bm.verts.new((x, y0, z)) for x, z in P]; v1 = [bm.verts.new((x, y1, z)) for x, z in P]
    bm.faces.new(v0[::-1]); bm.faces.new(v1)
    for k in range(4):
        bm.faces.new((v0[k], v0[(k + 1) % 4], v1[(k + 1) % 4], v1[k]))


E = 0.02  # חפיפה קטנה אל תוך הקיר כדי שהחיתוך יהיה נקי
bm = bmesh.new()
for s, i, xe, xw, y0 in cells:
    z0 = FLOORS[s]
    box(bm, (xw, y0, z0), (xe, YT, z0 + CLEAR))
    if i < NC - 1:   # פתח לתא שמן הימין/השמאל (במחיצה שממערב)
        box(bm, (xw - PART - E, 63.5, z0), (xw + E, 65.5, z0 + DOOR_H))
    if s < 2:        # פתח לתא שעל גביו – בתקרה, בקצה המזרחי של התא
        box(bm, (xe - 3.0, 65.0, z0 + CLEAR - E), (xe - 1.5, 66.5, z0 + CLEAR + 1 + E))
# התא שבקרן מזרחית צפונית: לפשפש (מזרח), למסבה (צפון), להיכל (דרום)
box(bm, (X0 - E, 63.0, 22.0), (-125.0 + 0.3, 65.0, 26.0))                       # הפשפש: דרך הכותל x -125..-131
box(bm, (-134.5, YT - E, 22.0), (-132.5, YW + E, 26.0))                          # למסבה: דרך כותל התא 67..72
box(bm, (-137.0, YH - 0.4, 22.0), (-135.0, CELL_Y0[0] + E, 26.0))                # להיכל: דרך כותל ההיכל 55..62
# המסבה: קטע שטוח בקרן ואחריו עולה מערבה עד גג התאים
box(bm, (-136.2, YW, 22.0), (X0, YM, 29.0))
prism(bm, -136.0, X1, 22.0, 52.0, 7.0, YW, YM)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bay = D.objects['bayit__m_ffffff_0.00_0.60_tex']
nv0 = len(bay.data.polygons)
# גוש הבית הוא "מרק" של מרובעים בודדים (כל קופסה – 6 פאות לא מחוברות), ולכן חיתוך בוליאני ישיר משאיר קרומים (לילה לט).
# הפתרון: שלוש הקופסאות של אזור החיתוך (הצד הצפוני, x -192..-131 y 55..80; כותל ההיכל הקדמי בצפון, x -131..-125 y 50..95;
# הגוש המערבי x -209..-192 y 10..80; כולן z 22..62) נבנות מחדש כגוף סגור אחד, נחתכות, ומוחלפות במקום המרובעים שלהן.
ZOF = bay.matrix_world.translation.z
BOXES = [((-192.0, 55.0, 22.0), (-131.0, 80.0, 62.0)), ((-131.0, 50.0, 22.0), (-125.0, 95.0, 62.0)), ((-209.0, 10.0, 22.0), (-192.0, 80.0, 62.0))]


def mk(name, b0, b1):
    bm_ = bmesh.new(); box(bm_, b0, b1); bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
    me_ = D.meshes.new(name); bm_.to_mesh(me_); bm_.free()
    ob = D.objects.new(name, me_); sc.collection.objects.link(ob); return ob


def boolean(target, other, op):
    m = target.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = other; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target
    with bpy.context.temp_override(object=target, active_object=target):
        bpy.ops.object.modifier_apply(modifier='b')


blk = mk('bayit_tzafon_v66', *BOXES[0])
for b0, b1 in BOXES[1:]:
    t = mk('tmpbox', b0, b1); boolean(blk, t, 'UNION'); me_ = t.data; D.objects.remove(t); D.meshes.remove(me_)
src = bmesh.new(); src_me = D.meshes.new('tmp_v66'); bm.to_mesh(src_me); bm.free()
src.from_mesh(src_me); D.meshes.remove(src_me)
shells = []
src.verts.ensure_lookup_table()
seen = set()
for v in src.verts:
    if v.index in seen: continue
    st = [v]; comp = set([v.index])
    while st:
        u = st.pop()
        for e in u.link_edges:
            w = e.other_vert(u)
            if w.index not in comp: comp.add(w.index); st.append(w)
    seen |= comp; shells.append(comp)
print('cutter shells', len(shells))
for k, comp in enumerate(shells):
    b2 = src.copy(); b2.verts.ensure_lookup_table()
    bmesh.ops.delete(b2, geom=[b2.verts[i] for i in range(len(b2.verts)) if i not in comp], context='VERTS')
    me = D.meshes.new('taim_cutter_v66_%02d' % k); b2.to_mesh(me); b2.free()
    cut = D.objects.new(me.name, me); sc.collection.objects.link(cut)
    boolean(blk, cut, 'DIFFERENCE')
    D.objects.remove(cut); D.meshes.remove(me)
src.free()
# מיפוי UV כמו במרק המקורי (x: -y/8, -z/4+1; y: x/8, -z/4+1; z: x/8, y/8+1 – z מקומי)
me = blk.data
uvl = me.uv_layers.new(name='UVMap')
for p in me.polygons:
    n = p.normal; ax = max(range(3), key=lambda q: abs(n[q]))
    for li in p.loop_indices:
        x, y, z = me.vertices[me.loops[li].vertex_index].co; zl = z - ZOF
        uvl.data[li].uv = (-y / 8.0, -zl / 4.0 + 1) if ax == 0 else ((x / 8.0, -zl / 4.0 + 1) if ax == 1 else (x / 8.0, y / 8.0 + 1))
# הסרת המרובעים של שלוש הקופסאות מן המרק
bmb = bmesh.new(); bmb.from_mesh(bay.data); bmb.verts.ensure_lookup_table()
rm = []; seen = set(); ncomp = 0
for v in bmb.verts:
    if v.index in seen: continue
    st = [v]; comp = {v.index}
    while st:
        u = st.pop()
        for e in u.link_edges:
            w = e.other_vert(u)
            if w.index not in comp: comp.add(w.index); st.append(w)
    seen |= comp
    cs = [bmb.verts[i].co for i in comp]
    lo = [min(c[q] for c in cs) for q in range(3)]; hi = [max(c[q] for c in cs) for q in range(3)]
    lo[2] += ZOF; hi[2] += ZOF
    def isface(b0, b1):   # המרובע הוא בדיוק פאה של הקופסה
        dg_ = [q for q in range(3) if abs(hi[q] - lo[q]) < 1e-3]
        if len(dg_) != 1: return False
        q0 = dg_[0]
        return min(abs(lo[q0] - b0[q0]), abs(lo[q0] - b1[q0])) < 1e-3 and all(abs(lo[q] - b0[q]) < 1e-3 and abs(hi[q] - b1[q]) < 1e-3 for q in range(3) if q != q0)
    if any(isface(b0, b1) for b0, b1 in BOXES):
        rm += [bmb.verts[i] for i in comp]; ncomp += 1
print('removed soup quads', ncomp)
assert ncomp == 19, ncomp   # 17 פאות לשלוש הקופסאות (לכותל הקדמי אין פאה תחתונה) + 2 פאות תחתונות כפולות של הקופסאות העליונות ב-z 62
bmesh.ops.delete(bmb, geom=rm, context='VERTS'); bmb.to_mesh(bay.data); bmb.free()
# צירוף הגוף החתוך אל גוש הבית (אותו שם, אותו חומר)
blk.data.materials.clear()
for mt in bay.data.materials: blk.data.materials.append(mt)
blk.matrix_world = Matrix.Translation((0, 0, -ZOF)) @ blk.matrix_world
blk.data.transform(Matrix.Translation((0, 0, -ZOF))); blk.matrix_world = Matrix.Identity(4); blk.location = bay.location
for o in bpy.context.view_layer.objects: o.select_set(False)
blk.select_set(True); bay.select_set(True); bpy.context.view_layer.objects.active = bay
with bpy.context.temp_override(active_object=bay, selected_editable_objects=[bay, blk], selected_objects=[bay, blk]):
    bpy.ops.object.join()
print('bayit polys', nv0, '->', len(bay.data.polygons))

# פתח ההיכל גם בציפוי הזהב שבפנים
# בלי בוליאני (הוא מרשת מחדש את רצפת הציפוי ומוסיף פאות חופפות – coplanar_check): חיתוך במישורים רק בפאות הכותל הצפוני
# (נורמל ±y, y 54.8..55.2), ומחיקת הפאות שבתוך מלבן הפתח.
DX0, DX1, DZ1 = -137.0, -135.0, 26.0
for nm in ('heichal__m_e0a82a_0.90_0.24_', 'heichal_gold_cladding'):
    o = D.objects[nm]; mw = o.matrix_world; mi = mw.inverted()
    bmh = bmesh.new(); bmh.from_mesh(o.data)
    def wallf():
        return [fc for fc in bmh.faces if abs((mw.to_3x3() @ fc.normal).normalized().y) > 0.99 and 54.8 < (mw @ fc.calc_center_median()).y < 55.2]
    if not wallf(): bmh.free(); continue
    # כל מישור (y, כיוון הנורמל) של הכותל הצפוני נבנה מחדש כשלושה מרובעים סביב הפתח (בלי קודקודים חדשים מעל z 50 פרט לראש הכותל)
    groups = {}
    for fc in wallf():
        ny = (mw.to_3x3() @ fc.normal).normalized().y; yv = round((mw @ fc.calc_center_median()).y, 3)
        groups.setdefault((yv, ny > 0), []).append(fc)
    nd = 0
    for (yv, pos), fs in groups.items():
        ws = [mw @ v.co for fc in fs for v in fc.verts]
        x0, x1 = min(q.x for q in ws), max(q.x for q in ws); z0, z1 = min(q.z for q in ws), max(q.z for q in ws)
        if not (x0 < DX0 and x1 > DX1 and z0 <= 22.01): continue
        mat_i = fs[0].material_index
        bmesh.ops.delete(bmh, geom=fs, context='FACES'); nd += len(fs)
        for r in ((x0, DX0, z0, z1), (DX1, x1, z0, z1), (DX0, DX1, DZ1, z1)):
            vs = [bmh.verts.new(mi @ Vector((xx, yv, zz))) for xx, zz in ((r[0], r[2]), (r[1], r[2]), (r[1], r[3]), (r[0], r[3]))]
            fn = bmh.faces.new(vs if pos else vs[::-1]); fn.material_index = mat_i
    dl = []
    print('wall planes rebuilt', nm, len(groups), nd)
    bmh.to_mesh(o.data); bmh.free(); o.data.update()

# משקוף זהב לפתח שמן התא להיכל (כמו משקוף הפשפש)
fr = D.objects['heichal_pishpash_N_frame']
bm = bmesh.new()
for a, b in (((-137.3, YH - 0.3, 22.01), (-136.95, YH + 0.07, 26.3)), ((-135.05, YH - 0.3, 22.01), (-134.7, YH + 0.07, 26.3)),
             ((-137.3, YH - 0.3, 25.95), (-134.7, YH + 0.07, 26.3))):   # בלי פאות במישור הכותל, הרצפה או פני הפתח (coplanar)
    box(bm, a, b)
me3 = D.meshes.new('heichal_ta_petach_v66'); bm.to_mesh(me3); bm.free()
for mt in fr.data.materials: me3.materials.append(mt)
o3 = D.objects.new('heichal_ta_petach_v66', me3); fr.users_collection[0].objects.link(o3)
o3['title_he'] = 'הפתח מן התא להיכל'; o3['entry_id'] = 'taim'; o3['info'] = 'taim'; o3['source'] = 'מידות ד,ג "ואחד להיכל"; מידות ד,ב'

# הפשפש הצפוני פתוח: הדלת סובבה פנימה (אל עובי הכותל) סביב ציר בצד הצפוני (y 65)
lf = D.objects['heichal_pishpash_N']
a = [lf.matrix_world @ Vector(c) for c in lf.bound_box]
hx = max(p.x for p in a); hy = max(p.y for p in a) - 0.12
lf.matrix_world = Matrix.Translation((hx, hy, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Translation((-hx, -hy, 0)) @ lf.matrix_world
lf['state'] = 'open'; lf['source_open'] = 'מידות ד,ב; תמיד ג,ז "נטל את המפתח ופתח את הפשפש"'

# אור עמום בתא (תאורת צילום, בלי גוף נראה) – כדי שהחלל ייקרא מבעד לפשפש
ld = D.lights.new('L_ta_v66', 'POINT'); ld.energy = 900.0; ld.color = (1.0, 0.78, 0.55); ld.shadow_soft_size = 1.5
lo = D.objects.new('L_ta_v66', ld); lo.location = (-138.0, 64.5, 29.0); sc.collection.objects.link(lo)

# עצם תווית (לא מרונדר) לסיור ולערך taim
bm = bmesh.new(); box(bm, (X1, CELL_Y0[0], 22.1), (X0, YT, 22.12))   # מעל הרצפה, לא במישורה (קרני הבדיקה)
me4 = D.meshes.new('taim_tzafon_v66'); bm.to_mesh(me4); bm.free()
for mt in bay.data.materials: me4.materials.append(mt)
o4 = D.objects.new('taim_tzafon_v66', me4); sc.collection.objects.link(o4); o4.hide_render = True; o4.display_type = 'WIRE'
o4['title_he'] = 'התאים שבצפון'; o4['entry_id'] = 'taim'; o4['info'] = 'taim'; o4['measure_id'] = 'M168'
o4['source'] = 'מידות ד,ג–ה,ז; רמב"ם בית הבחירה ד,ד–ה; ד,ט'
o4['cells'] = '%d x %d; L=%.2f; y0=%s; floors=%s; clear=%.1f' % (NC, len(FLOORS), L, CELL_Y0, FLOORS, CLEAR)

sc['model_version'] = 'v66'
sc['taim_v66'] = 'T-818: north cell band (3 stories 5/6/7), cell wall 5, mesiba 3 (rising), NE corner cell with 5 openings; M168 model measure'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v66')
