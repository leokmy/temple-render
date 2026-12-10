# v67 – התאים בדרום ובמערב, בית הורדת המים, המסבה כולה עד פתחה של עלייה, ודגם טלה חדש לתקריבים.
# סוכן א, לילה מ, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v67_taim_mesiba_tale.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-830 – התאים בדרום ובמערב, ובית הורדת המים:
#   מידות ד,ג: "שלשים ושמונה תאים היו שם, חמשה עשר בצפון, חמשה עשר בדרום, ושמונה במערב. שבצפון ושבדרום חמשה על גבי חמשה
#     וחמשה על גביהם, ושבמערב שלשה על גבי שלשה ושנים על גביהם"; "שלשה פתחים היו לכל אחד ואחד".
#   מידות ד,ז: "...כותל ההיכל שש, והתא שש, וכותל התא חמש, ובית הורדת המים שלש אמות, והכותל חמש אמות" (דרום, M152);
#     במערב: "כותל ההיכל שש והתא שש וכותל התא חמש" (M063, M151). רמב"ם בית הבחירה ד,ד–ה.
#   מידות ד,ד; רמב"ם בית הבחירה ד,ט: יציע 5/6/7 – כמו בצפון (v66), גם בדרום ובמערב (M153–M155).
#   הדרום – תמונת ראי של הצפון סביב ציר ההיכל (y 45): פני ההיכל y 35, פני כותל התא y 23, כותל התא 18–23, בית הורדת המים 15–18,
#     הכותל 10–15. אין פתח לפשפש הדרומי ואין פתח להיכל – "לא נכנס בו אדם מעולם" (מידות ד,ב); בקרן מזרחית צפונית בלבד חמשה פתחים.
#   המערב – פני כותל קה"ק מבחוץ x ‎-198, התא עד x ‎-204 (6), כותל התא ‎-204..‎-209 (5). יציע 5/6/7: ‎-199/‎-198/‎-197.
#   מידת מודל M169 (אין לה מקור): התאים שבמערב בין רצועת הצפון לרצועת הדרום, עם מחיצה של אמה ביניהן; בקומה התחתונה
#     והאמצעית 3 תאים, בעליונה 2 ("שנים על גביהם"); פינות הבית (x ‎-198..‎-204) – המשך התא הקיצוני של הצפון ושל הדרום
#     (התא בצורת ר), כדי שהתאים יהיו רצף אחד ("לתא מן הימין ולתא מן השמאל"). קומות, תקרות ופתחים – כמו M168.
#   מידת מודל M170 (אין לה מקור): בית הורדת המים – חלל ברוחב 3 מן הרצפה (z 22) עד גג התאים (z 52), רצפתו נוטה למזרח
#     (z 22.6 במערב ← 22.0 במזרח) לניקוז. הצורה – הנחת מודל; המקור קובע רק את הרוחב.
# T-831 – המסבה כולה והיציאה לגגות התאים:
#   מידות ד,ה: "ומסבה היתה עולה מקרן מזרחית צפונית לקרן צפונית מערבית, שבה היו עולים לגגות התאים. היה עולה במסבה ופניו למערב,
#     הלך על כל פני הצפון עד שהוא מגיע למערב, הגיע למערב והפך פניו לדרום, הלך כל פני מערב עד שהוא מגיע לדרום, הגיע לדרום והפך
#     פניו למזרח, היה מהלך בדרום עד שהוא מגיע לפתחה של עלייה, שפתחה של עלייה פתוח לדרום".
#   המסבה (v66) מסתיימת בקרן צפונית מערבית בגובה גג התאים (z 52). משם – "גגות התאים": מעבר על גגות התאים שבמערב (x ‎-204..‎-201)
#     דרומה, ואחריו על גגות התאים שבדרום (y 23..26) מזרחה, עולה עד פתחה של עלייה – פתח בכותל הדרומי של העלייה (y 26..35),
#     שסף שלו ברצפת העלייה z 67 (40 ההיכל + כיור 1 + בית דילפא 2 + תקרה 1 + מעזיבה 1 – M161–M165, מן z 22).
#   מידת מודל M171 (אין לה מקור): המעבר על הגגות – רוחב 3 וגובה 7 כמו המסבה; במערב עולה מ-z 52 ל-54 (כדי שלא יחרוג מראש
#     הגוש התחתון z 62), בדרום עולה מ-54 ל-67 בין x ‎-192 ל-‎-158; פתח העלייה 2×4, ב-x ‎-155..‎-153.
#   אור עמום: אחד עשר מקורות אור חמים (תאורת צילום, בלי גוף נראה) לאורך המסבה והמעבר – כדי ששוט המסבה יעבור visual_qa.
# T-833 – דגם טלה חדש לתקריבים (tale_tamid):
#   תמיד ד,א: "לא היו כופתין את הטלה, אלא מעקדין אותו ... ראשו לדרום ופניו למערב"; רמב"ם תמידין ומוספין א,ט.
#   רשת ממטבולים (גוף, צוואר, ראש, חרטום) עם צמר בתלתלים (הזזה לפי רעש וורונוי על הגוף והצוואר; הפנים והרגליים בלי צמר),
#     רגליים דקות בשני פרקים (רדיוס 0.04–0.03), פרסות כהות; עקוד – הקדמיות מקופלות לאחור והאחוריות לפנים, יד ורגל סמוכות
#     (בלי חבל ובלי קשר). אותן נקודות עוגן (head_local, muzzle_local, body_local) ואותו מקום – בדיקות v45/v63/v64 לא משתנות.
#   אין דם, אין סכין, אין חומר אדום.
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix, noise

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v67': print('already v67'); sys.exit(0)
assert sc.get('model_version') == 'v66', sc.get('model_version')

E = 0.02
FLOORS = [22.0, 32.0, 42.0]; CLEAR = 9.0; PART = 1.0; NC = 5; DOOR_W, DOOR_H = 2.0, 4.0
X0, X1 = -131.0, -198.0
L = (X0 - X1 - PART * (NC - 1)) / NC        # 12.6 כמו בצפון
YT_S = 23.0                                  # פני כותל התא בדרום (35 - 6 - 6)
CELL_YS = [35.0 - 7, 35.0 - 6, 35.0 - 5]     # 28, 29, 30 – יציע 5/6/7 בדרום
CELL_YN = [62.0, 61.0, 60.0]                 # בצפון (v66)
XW_IN = [-199.0, -198.0, -197.0]             # פני התא במערב – יציע 5/6/7
XW_OUT = -204.0                              # פני כותל התא במערב


def box(bm, a, b):
    vs = [bm.verts.new((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[k] for k in q])


def prism_x(bm, xa, xb, za, zb, h, y0, y1):
    P = [(xa, za), (xb, zb), (xb, zb + h), (xa, za + h)]
    v0 = [bm.verts.new((x, y0, z)) for x, z in P]; v1 = [bm.verts.new((x, y1, z)) for x, z in P]
    bm.faces.new(v0[::-1]); bm.faces.new(v1)
    for k in range(4): bm.faces.new((v0[k], v0[(k + 1) % 4], v1[(k + 1) % 4], v1[k]))


def prism_y(bm, ya, yb, za, zb, h, x0, x1):
    P = [(ya, za), (yb, zb), (yb, zb + h), (ya, za + h)]
    v0 = [bm.verts.new((x0, y, z)) for y, z in P]; v1 = [bm.verts.new((x1, y, z)) for y, z in P]
    bm.faces.new(v0[::-1]); bm.faces.new(v1)
    for k in range(4): bm.faces.new((v0[k], v0[(k + 1) % 4], v1[(k + 1) % 4], v1[k]))


bm = bmesh.new()
# ---- הדרום: 15 תאים (ראי של הצפון) ----
for s, z0 in enumerate(FLOORS):
    for i in range(NC):
        xe = X0 - i * (L + PART); xw = xe - L
        box(bm, (xw, YT_S, z0), (xe, CELL_YS[s], z0 + CLEAR))
        if i < NC - 1:
            box(bm, (xw - PART - E, 24.5, z0), (xw + E, 26.5, z0 + DOOR_H))
        if s < 2:
            box(bm, (xe - 3.0, 23.5, z0 + CLEAR - E), (xe - 1.5, 25.0, z0 + CLEAR + 1 + E))
# ---- פינות הבית: המשך התא הקיצוני של הצפון ושל הדרום אל x -204 (M169) ----
for s, z0 in enumerate(FLOORS):
    box(bm, (XW_OUT, CELL_YN[s], z0), (X1 + E, 67.0, z0 + CLEAR))     # פינה צפונית מערבית
    box(bm, (XW_OUT, YT_S, z0), (X1 + E, CELL_YS[s], z0 + CLEAR))     # פינה דרומית מערבית
# ---- המערב: 3 על 3 ו-2 על גביהם (M169) ----
west = []
for s, z0 in enumerate(FLOORS):
    ya, yb = CELL_YS[s] + PART, CELL_YN[s] - PART           # 29..61 / 30..60 / 31..59
    n = 3 if s < 2 else 2
    Lw = (yb - ya - PART * (n - 1)) / n
    for i in range(n):
        y0 = ya + i * (Lw + PART); y1 = y0 + Lw
        west.append((s, i, y0, y1))
        box(bm, (XW_OUT, y0, z0), (XW_IN[s], y1, z0 + CLEAR))
        if s < 2:   # פתח לתא שעל גביו, בקצה הדרומי של התא (לא מתחת למחיצה העליונה)
            box(bm, (-203.0, y0 + 1.5, z0 + CLEAR - E), (-201.5, y0 + 3.0, z0 + CLEAR + 1 + E))
    # פתחים במחיצות: לפינה הדרומית, בין התאים, לפינה הצפונית
    cuts = [ya - PART] + [ya + (i + 1) * Lw + i * PART for i in range(n - 1)] + [yb]
    for yc in cuts:
        box(bm, (-202.0, yc - E, z0), (-200.0, yc + PART + E, z0 + DOOR_H))
# ---- בית הורדת המים (M152; צורה – M170) ----
prism_x(bm, -198.0, -131.0 - 4.0, 22.6, 22.0, 52.0 - 22.3, 15.0, 18.0)
# ---- גגות התאים: מן ראש המסבה בקרן צפונית מערבית, דרומה במערב ומזרחה בדרום, עד פתחה של עלייה (M171) ----
box(bm, (XW_OUT, 72.0, 52.0), (X1 + E, 75.0, 59.0))                       # מראש המסבה מערבה אל הקרן
prism_y(bm, 75.0, 23.0, 52.0, 54.0, 7.0, XW_OUT, -201.0)                   # כל פני מערב – דרומה, עולה מעט (ראש ≤ 61 < 62)
box(bm, (XW_OUT, 23.0, 54.0), (-192.0 + E, 26.0, 61.0))                   # הפינה הדרומית מערבית – פונה למזרח
prism_x(bm, -192.0, -158.0, 54.0, 67.0, 7.0, 23.0, 26.0)                   # מהלך בדרום, עולה אל העלייה
box(bm, (-158.0 - E, 23.0, 67.0), (-150.0, 26.0, 74.0))                   # רחבה לפני הפתח
box(bm, (-155.0, 26.0 - E, 67.0), (-153.0, 35.0 + E, 67.0 + DOOR_H))      # פתחה של עלייה – פתוח לדרום
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

bay = D.objects['bayit__m_ffffff_0.00_0.60_tex']
ZOF = bay.matrix_world.translation.z
nv0 = len(bay.data.polygons)
SOUP = [((-192.0, 10.0, 22.0), (-131.0, 35.0, 62.0)), ((-192.0, 10.0, 62.0), (-131.0, 35.0, 116.0))]


def boolean(target, other, op):
    m = target.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = other; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target
    with bpy.context.temp_override(object=target, active_object=target):
        bpy.ops.object.modifier_apply(modifier='b')


def mk(name, b0, b1):
    bm_ = bmesh.new(); box(bm_, b0, b1); bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
    me_ = D.meshes.new(name); bm_.to_mesh(me_); bm_.free()
    ob = D.objects.new(name, me_); sc.collection.objects.link(ob); return ob


# פירוק גוש הבית לרכיבים: הגוף הסגור של v66 (‎-209..‎-125, 10..95, 22..62) יוצא לעצם נפרד, ומרובעי שתי הקופסאות שבדרום נמחקים
bmb = bmesh.new(); bmb.from_mesh(bay.data); bmb.verts.ensure_lookup_table()
seen = set(); solid_v = []; rm = []; nsoup = 0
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
    if len(comp) > 100 and abs(lo[0] + 209) < 1e-3 and abs(hi[0] + 125) < 1e-3 and abs(lo[2] - 22) < 1e-3 and abs(hi[2] - 62) < 1e-3:
        solid_v += list(comp); continue
    dg_ = [q for q in range(3) if abs(hi[q] - lo[q]) < 1e-3]
    if len(dg_) == 1:
        q0 = dg_[0]
        for b0, b1 in SOUP:
            if min(abs(lo[q0] - b0[q0]), abs(lo[q0] - b1[q0])) < 1e-3 and all(abs(lo[q] - b0[q]) < 1e-3 and abs(hi[q] - b1[q]) < 1e-3 for q in range(3) if q != q0):
                rm += list(comp); nsoup += 1; break
print('solid verts', len(solid_v), 'soup quads removed', nsoup)
assert len(solid_v) > 100 and nsoup >= 11, (len(solid_v), nsoup)
# העתק של הגוף הסגור
b2 = bmb.copy(); b2.verts.ensure_lookup_table(); keep = set(solid_v)
bmesh.ops.delete(b2, geom=[b2.verts[i] for i in range(len(b2.verts)) if i not in keep], context='VERTS')
me_s = D.meshes.new('bayit_taim_v67'); b2.to_mesh(me_s); b2.free()
me_s.transform(Matrix.Translation((0, 0, ZOF)))
blk = D.objects.new('bayit_taim_v67', me_s); sc.collection.objects.link(blk)
bmesh.ops.delete(bmb, geom=[bmb.verts[i] for i in set(solid_v) | set(rm)], context='VERTS')
bmb.to_mesh(bay.data); bmb.free()
for b0, b1 in SOUP:
    t = mk('tmpbox', b0, b1); boolean(blk, t, 'UNION'); me_ = t.data; D.objects.remove(t); D.meshes.remove(me_)
print('union polys', len(blk.data.polygons))
# החיתוך – גוף אחר גוף
src = bmesh.new(); src_me = D.meshes.new('tmp_v67'); bm.to_mesh(src_me); bm.free()
src.from_mesh(src_me); D.meshes.remove(src_me); src.verts.ensure_lookup_table()
shells = []; seen = set()
for v in src.verts:
    if v.index in seen: continue
    st = [v]; comp = {v.index}
    while st:
        u = st.pop()
        for e in u.link_edges:
            w = e.other_vert(u)
            if w.index not in comp: comp.add(w.index); st.append(w)
    seen |= comp; shells.append(comp)
print('cutter shells', len(shells))
for k, comp in enumerate(shells):
    b3 = src.copy(); b3.verts.ensure_lookup_table()
    bmesh.ops.delete(b3, geom=[b3.verts[i] for i in range(len(b3.verts)) if i not in comp], context='VERTS')
    me = D.meshes.new('cut_v67_%02d' % k); b3.to_mesh(me); b3.free()
    cut = D.objects.new(me.name, me); sc.collection.objects.link(cut)
    boolean(blk, cut, 'DIFFERENCE')
    D.objects.remove(cut); D.meshes.remove(me)
src.free()
me = blk.data
for uv in list(me.uv_layers): me.uv_layers.remove(uv)
uvl = me.uv_layers.new(name='UVMap')
for p in me.polygons:
    n = p.normal; ax = max(range(3), key=lambda q: abs(n[q]))
    for li in p.loop_indices:
        x, y, z = me.vertices[me.loops[li].vertex_index].co; zl = z - ZOF
        uvl.data[li].uv = (-y / 8.0, -zl / 4.0 + 1) if ax == 0 else ((x / 8.0, -zl / 4.0 + 1) if ax == 1 else (x / 8.0, y / 8.0 + 1))
blk.data.materials.clear()
for mt in bay.data.materials: blk.data.materials.append(mt)
me.transform(Matrix.Translation((0, 0, -ZOF))); blk.location = bay.location
for o in bpy.context.view_layer.objects: o.select_set(False)
blk.select_set(True); bay.select_set(True); bpy.context.view_layer.objects.active = bay
with bpy.context.temp_override(active_object=bay, selected_editable_objects=[bay, blk], selected_objects=[bay, blk]):
    bpy.ops.object.join()
print('bayit polys', nv0, '->', len(bay.data.polygons))

# ---- אור עמום לאורך המסבה והמעבר (תאורת צילום, בלי גוף נראה) ----
LIGHTS = []
for x in (-134.0, -150.0, -166.0, -182.0, -196.0):
    zf = 22.0 if x > -136 else 22.0 + (-136.0 - x) / 62.0 * 30.0
    LIGHTS.append((x, 73.5, zf + 4.2))
LIGHTS += [(-202.5, 50.0, 57.2), (-175.0, 24.5, 64.5), (-202.5, 30.0, 57.6), (-188.0, 24.5, 59.8), (-162.0, 24.5, 69.4), (-152.0, 24.5, 71.0)]
for k, p in enumerate(LIGHTS):   # 300W ורך (1.2) – בריצה 48484518185 השתקפויות חדות בכותלי השיש
    ld = D.lights.new('L_mesiba_v67_%d' % k, 'POINT'); ld.energy = 300.0; ld.color = (1.0, 0.74, 0.50); ld.shadow_soft_size = 1.2
    lo_ = D.objects.new('L_mesiba_v67_%d' % k, ld); lo_.location = p; sc.collection.objects.link(lo_)
    lo_.visible_glossy = False   # בריצה 48486015330 נראו בשיש עיגולי אור (השתקפות המקור) – האור מאיר ואינו משתקף

# ---- עצמי תווית (לא מרונדרים) לסיור ולערך taim ----
def label(name, a, b, title, mid, src_, extra=None):
    bm_ = bmesh.new(); box(bm_, a, b); me_ = D.meshes.new(name); bm_.to_mesh(me_); bm_.free()
    for mt in bay.data.materials: me_.materials.append(mt)
    o = D.objects.new(name, me_); sc.collection.objects.link(o); o.hide_render = True; o.display_type = 'WIRE'
    o['title_he'] = title; o['entry_id'] = 'taim'; o['info'] = 'taim'; o['measure_id'] = mid; o['source'] = src_
    if extra: o['cells'] = extra
    return o
label('taim_darom_v67', (X1, YT_S, 22.1), (X0, CELL_YS[0], 22.12), 'התאים שבדרום', 'M168',
      'מידות ד,ג "חמשה עשר בדרום ... חמשה על גבי חמשה וחמשה על גביהם"; ד,ז; רמב"ם בית הבחירה ד,ד–ה; ד,ט',
      '5 x 3; L=%.2f; y=%s..%.0f' % (L, CELL_YS, YT_S))
label('taim_maarav_v67', (XW_OUT, 29.2, 22.1), (XW_IN[0], 60.8, 22.12), 'התאים שבמערב', 'M169',
      'מידות ד,ג "ושבמערב שלשה על גבי שלשה ושנים על גביהם"; ד,ז; רמב"ם בית הבחירה ד,ד',
      '; '.join('s%d:%.2f-%.2f' % (s, y0, y1) for s, i, y0, y1 in west))
label('beit_horadat_hamayim_v67', (-198.0, 15.05, 22.7), (-135.0, 17.95, 22.72), 'בית הורדת המים', 'M152',
      'מידות ד,ז "ובית הורדת המים שלש אמות"; רמב"ם בית הבחירה ד,ה; שיפוע הניקוז – M170 (הנחת מודל)')
label('gagot_hataim_v67', (XW_OUT, 23.1, 54.3), (-150.0, 25.9, 54.32), 'המסבה וגגות התאים – אל פתחה של עלייה', 'M171',
      'מידות ד,ה "שבה היו עולים לגגות התאים ... עד שהוא מגיע לפתחה של עלייה, שפתחה של עלייה פתוח לדרום"')

# ---- T-833: הטלה ----
lamb = D.objects['tale_tamid']
HL = Vector(lamb['head_local']); ML = Vector(lamb['muzzle_local']); BL = Vector(lamb['body_local'])
mb = D.metaballs.new('tale_mb_v67'); mb.resolution = 0.02; mb.render_resolution = 0.02; mb.threshold = 0.6
def el(t, co, r, sx=1, sy=1, sz=1, rot=None):
    e = mb.elements.new(type=t); e.co = co; e.radius = r; e.stiffness = 2.0
    if t in ('ELLIPSOID', 'CAPSULE'):
        e.size_x, e.size_y, e.size_z = sx, sy, sz
    if rot is not None: e.rotation = rot
    return e
from mathutils import Quaternion
qy = Quaternion((0, 0, 1), math.pi / 2)            # ציר x מקומי של האלמנט → ציר y
# הגוף (שוכב על צדו: הגב במזרח, הבטן במערב), החזה, הירכיים, הצוואר, הראש והחרטום
el('ELLIPSOID', BL + Vector((0.0, 0.0, 0.0)), 0.40, 0.88, 1.9, 0.85)
el('ELLIPSOID', BL + Vector((-0.02, -0.55, 0.02)), 0.33, 1.0, 1.0, 0.95)
el('ELLIPSOID', BL + Vector((0.02, 0.62, 0.0)), 0.34, 1.0, 1.0, 0.95)
el('CAPSULE', (Vector((0.0, 0.05, 0.40)) + Vector((0.02, 0.30, 0.38))) / 2, 0.17, 0.20, 1, 1, qy @ Quaternion((0, 0, 1), 0.15))
el('ELLIPSOID', HL, 0.19, 1.15, 0.95, 0.95)
el('ELLIPSOID', (HL + ML) / 2 + Vector((0, -0.01, -0.01)), 0.13, 1.3, 0.9, 0.9)
el('ELLIPSOID', ML + Vector((0.04, 0.0, 0.0)), 0.095, 1.1, 0.95, 0.85)
mo = D.objects.new('tale_mb_v67', mb); sc.collection.objects.link(mo)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); ev = mo.evaluated_get(dg); tm = ev.to_mesh()
bt = bmesh.new(); bt.from_mesh(tm); ev.to_mesh_clear()
D.objects.remove(mo); D.metaballs.remove(mb)
print('lamb metaball verts', len(bt.verts))
# צמר: תלתלים (וורונוי) על הגוף והצוואר; הפנים חלקות (חומר m_tale_face)
bt.normal_update()
def is_face(p):
    return (p - HL).length < 0.22 or (p - ML).length < 0.20 or (p - (HL + ML) / 2).length < 0.16
for v in bt.verts:
    p = v.co
    if is_face(p): continue
    w = min(1.0, max(0.0, ((p - HL).length - 0.22) / 0.12))
    f1 = noise.noise(p * 16.0, noise_basis='VORONOI_F1'); f2 = noise.noise(p * 34.0 + Vector((3, 1, 7)), noise_basis='VORONOI_F1')
    curl = 0.030 * (1.0 - min(1.0, abs(f1) * 1.6)) + 0.012 * (1.0 - min(1.0, abs(f2) * 1.6))
    v.co = p + v.normal * (0.012 + curl) * w
for fc in bt.faces:
    c = fc.calc_center_median(); fc.material_index = 2 if is_face(c) else 0
    fc.smooth = True
# אוזניים, עיניים סגורות ונחיריים
def ellipsoid(c, r, rot=None, mi=0, seg=(14, 8)):
    g = bmesh.ops.create_uvsphere(bt, u_segments=seg[0], v_segments=seg[1], radius=1.0)
    for v in g['verts']:
        p = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
        if rot: p = rot @ p
        v.co = p + Vector(c)
    for fc in {fc for v in g['verts'] for fc in v.link_faces}: fc.material_index = mi; fc.smooth = True
for s in (-1, 1):   # אוזניים קצרות, שמוטות לאחור לאורך הראש (לא זקופות – בריצה הראשונה נראו כאוזני חמור)
    ellipsoid(HL + Vector((0.07, 0.13, s * 0.13)), (0.032, 0.085, 0.020), Matrix.Rotation(s * 0.35, 3, 'X') @ Matrix.Rotation(-0.35, 3, 'Z'), mi=2)
ellipsoid(HL + Vector((-0.10, -0.05, 0.16)), (0.03, 0.015, 0.008), mi=1, seg=(10, 6))          # עין עליונה, עצומה
ellipsoid(ML + Vector((-0.085, -0.02, 0.015)), (0.012, 0.018, 0.010), mi=1, seg=(8, 5))       # נחיר
ellipsoid(ML + Vector((-0.085, 0.03, 0.015)), (0.012, 0.018, 0.010), mi=1, seg=(8, 5))
ellipsoid(BL + Vector((0.03, 0.98, 0.05)), (0.07, 0.13, 0.07), mi=0)                          # זנב
# רגליים דקות בשני פרקים; עקוד – הקדמיות לאחור והאחוריות לפנים, יד ורגל סמוכות (בלי חבל)
def limb(a, b, r1, r2, mi):
    a, b = Vector(a), Vector(b); d = b - a
    g = bmesh.ops.create_cone(bt, cap_ends=True, segments=12, radius1=r1, radius2=r2, depth=d.length)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    for v in g['verts']: v.co = q @ v.co + (a + b) / 2
    for fc in {fc for v in g['verts'] for fc in v.link_faces}: fc.material_index = mi; fc.smooth = True
    ellipsoid(b, (r2 * 1.05, r2 * 1.05, r2 * 1.05), mi=mi, seg=(10, 6))     # מפרק
LEGS = [  # (כתף/ירך, ברך/עקב, קצה) מקומי; z עליון = הרגל שלמעלה (שוכב על צדו השמאלי)
    ((-0.20, 0.36, 0.42), (-0.50, 0.40, 0.40), (-0.74, 0.66, 0.36)),
    ((-0.20, 0.48, 0.20), (-0.52, 0.50, 0.15), (-0.78, 0.74, 0.11)),
    ((-0.16, 1.50, 0.44), (-0.46, 1.30, 0.42), (-0.74, 0.98, 0.37)),
    ((-0.16, 1.62, 0.22), (-0.50, 1.40, 0.16), (-0.80, 1.06, 0.11)),
]
HOOF = []
for a, k, t in LEGS:
    limb(a, k, 0.060, 0.040, 2); limb(k, t, 0.038, 0.030, 2)
    t = Vector(t); dd = (t - Vector(k)).normalized(); hb = t + dd * 0.075
    g = bmesh.ops.create_cone(bt, cap_ends=True, segments=10, radius1=0.032, radius2=0.026, depth=0.075)
    q = Vector((0, 0, 1)).rotation_difference(dd).to_matrix()
    for v in g['verts']: v.co = q @ v.co + (t + hb) / 2
    for fc in {fc for v in g['verts'] for fc in v.link_faces}: fc.material_index = 1; fc.smooth = True
    HOOF.append(hb)
old = lamb.data
nm_ = D.meshes.new('tale_tamid_v67'); bt.to_mesh(nm_); bt.free()
WOOL = D.materials['m_tale_wool']; DARK = D.materials['m_tale_hoof']
FACE = D.materials.get('m_tale_face') or D.materials.new('m_tale_face'); FACE.use_nodes = True
bf = FACE.node_tree.nodes.get('Principled BSDF')
bf.inputs['Base Color'].default_value = (0.74, 0.68, 0.58, 1); bf.inputs['Roughness'].default_value = 0.8
if 'Sheen Weight' in bf.inputs: bf.inputs['Sheen Weight'].default_value = 0.3
# בליטת צמר בחומר הצמר (רעש) – לתקריב
nt = WOOL.node_tree; bw = nt.nodes['Principled BSDF']
if not any(n.type == 'BUMP' for n in nt.nodes):
    nz = nt.nodes.new('ShaderNodeTexVoronoi'); nz.inputs['Scale'].default_value = 90.0
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.45; bp.inputs['Distance'].default_value = 0.01
    nt.links.new(nz.outputs['Distance'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bw.inputs['Normal'])
bw.inputs['Base Color'].default_value = (0.82, 0.78, 0.68, 1)
for m_ in (WOOL, DARK, FACE): nm_.materials.append(m_)
lamb.data = nm_; nm_.name = 'tale_tamid'
if old.users == 0: D.meshes.remove(old)
lamb['model_v67'] = 'T-833: metaball body with Voronoi wool curls, distinct neck/head/muzzle, thin two-segment legs, bent (akud) - no rope, no blood'
lamb['akeida'] = 'הקדמיות מקופלות לאחור והאחוריות לפנים – יד ורגל סמוכות, בלי חבל (תמיד ד,א "מעקדין")'
lamb['hoof_gap_fore_hind'] = round(min((HOOF[i] - HOOF[j]).length for i in (0, 1) for j in (2, 3)), 3)
print('lamb verts', len(nm_.vertices), 'hoof gap', lamb['hoof_gap_fore_hind'])

sc['model_version'] = 'v67'
sc['taim_v67'] = ('T-830: 15 south cells (mirror), 8 west cells (3+3+2, M169), corners as L-cells, beit horadat ha-mayim 3 (M152, slope M170); '
                  'T-831: roof walk from the NW mesiba top over the west and south cell roofs up to the aliyah door (z 67, open to the south; M171), '
                  '7 dim lights; T-833: new lamb mesh (wool, thin legs, akud)')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v67')
