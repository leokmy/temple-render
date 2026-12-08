# v34 – המזבח לפי הרמב"ם: T-212 (מקומו בצפון-דרום), T-213 (מזבח הזהב באמה בת 5; מקום המערכה 24 אמה ו-4 טפחים),
#        T-215 (ראשי כותלי עזרת נשים שחורים – נורמלים), T-210 (רצפת עזרת נשים 6, עזרת ישראל 13.5). מבוסס על v33 (work/model.blend).
# לא מוחקים – כל אובייקט שהגאומטריה שלו משתנה נשמר קודם כעותק בקולקציית ארכיון מוסתרת archive_v33.
# מערכת הצירים: x = מזרח (+), y = צפון (+), z = גובה; אמה = יחידה; אמת המודל = 6 טפחים.
#
# 1. T-212 – רמב"ם בית הבחירה ה,יג–טו; מידות ה,ב (M120–M123):
#    מכותל צפוני עד בית המטבחיים 8 (M120); בית המטבחיים (מקום הננסין) 12.5 (M121); ננסין←שולחנות 4; שולחנות 4 (המשנה);
#    טבעות 24; מן הטבעות למזבח 8 – סך הכול מן הכותל הצפוני עד כותל המזבח 60.5 (M123); ובין הכבש לכותל הדרומי 12.5 (M122).
#    ב-v33: יסוד צפוני y=64.5 (48 מן הכותל 112.5), כבש עד y=2.5 (25 מן הכותל -22.5), ננסין 105.85 (6.65 מן הכותל).
#    עכשיו: המזבח, הכבש, הטבעות (ורצפת בית המטבחיים), השולחנות, האש, התפוח, עמוד העשן, האורות והכהנים שעל הכבש ועל המזבח –
#    12.5 אמות דרומה. הננסין – לקו 104.5 (8 אמות מן הכותל). מקום הננסין 92–104.5.
#    הכיור לא זז: הוא בין האולם למזבח ומשוך כלפי הדרום (מידות ג,ו; M101) – מרכזו y≈10.3, ציר המזבח החדש y=36.
#    המצלמה S06_mizbeach (סמן השוט) זזה עם המזבח 12.5 דרומה – אותו מבט על המזבח.
# 2. T-213 – רמב"ם בית הבחירה ב,ה–ח (M128): היסוד עולה 5 טפחים ונכנס 5 טפחים (30 אמה ו-2 טפחים), הסובב עולה 30 ונכנס 5
#    (28 אמה ו-4 טפחים), הקרנות אמה, מקום רגלי הכהנים אמה – מקום המערכה 24 אמה ו-4 טפחים (24.667). ב-v33 הכניסות היו אמה (24).
#    הגבהים (58 טפחים, קרן 5, חוט הסיקרא 29, ראש המזבח בגובה הכבש) – כמו ב-v33, לא שונו. הבסיס 32×32 לא שונה (M021).
#    מזבח הזהב באמה בת 5 טפחים (כלים יז,י; מנחות צז,ב; M127): 5×5 טפחים, גובה 10 טפחים כולל הקרנות –
#    0.833×0.833×1.667 באמות המודל. ב-v33: 1×1×2. כיווץ אחיד 5/6 סביב מרכזו (הקרנות והזר באותו יחס).
# 3. T-215 – בכותלי עזרת נשים ובלשכותיה חצי מן הפאות היו הפוכות (נורמל פנימה) – ובראשי הכתלים ובקצותיהם נראו פסים שחורים
#    (V33_ezrat_nashim_aerial). מיזוג קודקודים כפולים, חישוב נורמלים החוצה, הצללה שטוחה.
# 4. T-210 – מידות ב,ג; רמב"ם בית הבחירה ו,ב: רצפת עזרת נשים 6 (הייתה 6.02 – כדי לא להתנגש בראש החיל), עזרת ישראל 13.5 (13.53).
#    כדי שלא יהיה ריצוד בין רצפת עזרת נשים לראש החיל (שניהם 6.0) – ראש החיל נבנה מחדש עם פתח בתחום עזרת נשים.
import bpy, bmesh, sys
from mathutils import Vector
SRC = '/home/claude/temple-render/work/model.blend'; DST = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
T = 1 / 6.0; DY = -12.5
arch = bpy.data.collections.new('archive_v33'); bpy.context.scene.collection.children.link(arch)
arch.hide_render = True; arch.hide_viewport = True
def archive_copy(o):
    c = o.copy()
    if o.data is not None: c.data = o.data.copy()
    for col in list(c.users_collection): col.objects.unlink(c)
    arch.objects.link(c); c.name = 'archv33_' + o.name; c.hide_render = True; return c
def tag(o, k, v): o[k] = v
log = []
# ---------- 1. T-212 ----------
MOVE = ['yesod__m_ffffff_0.00_1.00_tex', 'mizbeach__m_ffffff_0.00_1.00_tex', 'kranot__m_ffffff_0.00_1.00_tex', 'kevesh__m_ffffff_0.00_1.00_tex',
        'sikra__m_b3141c_0.00_0.60_', 'shitin__m_444444_0.60_0.50_', 'yesod_all_sides_hidden',
        'archv32_kranot__m_ffffff_0.00_1.00_tex', 'archv32_mizbeach__m_ffffff_0.00_1.00_tex', 'archv32_sikra__m_b3141c_0.00_0.60_', 'archv32_yesod__m_ffffff_0.00_1.00_tex',
        'fire__ember_bed_T089', 'fire__flames_T081', 'fire__logs_T084', 'fire__logs_T089_kiyum', 'L_altar_fire', 'L_kiyum_fire',
        'tapuach_ash_mound', 'smoke_column_previs', 'archived_logs_v16', 'archived_logs_v20', 'part__m_ff8a1e_0.00_0.00_',
        'kohen_06_kevesh_up_east', 'kohen_07_kevesh_up_east', 'kohen_08_kevesh_down_west', 'kohen_09_altar_top_walkway', 'kohen_12_azara_north',
        'mitbach__m_ffffff_0.00_0.70_tex', 'tabaot__m_444444_0.60_0.50_', 'shulchanot__m_ffffff_0.00_0.70_tex']
for nm in MOVE:
    o = bpy.data.objects.get(nm)
    if o is None: print('missing', nm); continue
    assert o.parent is None, nm
    o.location.y += DY; o['fix_v34'] = 'T-212: 12.5 אמות דרומה – המזבח 60.5 מן הכותל הצפוני (רמב"ם בית הבחירה ה,יג–טו; M123)'
    log.append(nm)
# הננסין – 8 אמות מן הכותל הצפוני (112.5): קצם הצפוני 104.5
NAN = [o for o in bpy.data.objects if o.name.startswith('nanasim__') and not o.hide_render]
ny1 = max((o.matrix_world @ Vector(c)).y for c in bpy.data.objects['nanasim__m_ffffff_0.00_0.70_tex'].bound_box)
dn = 104.5 - ny1
for o in NAN:
    o.location.y += dn; o['fix_v34'] = 'T-212: 8 אמות מן הכותל הצפוני (מידות ה,ב; רמב"ם בית הבחירה ה,יג; M120); מקום הננסין 92–104.5 (M121)'
print('nanasim moved', round(dn, 3), [o.name for o in NAN])
# המצלמה של שוט S06 זזה עם המזבח
cam = bpy.data.objects['S06_mizbeach']; act = cam.animation_data.action
fcs = [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
for fc in fcs:
    if fc.data_path == 'location' and fc.array_index == 1:
        for k in fc.keyframe_points:
            k.co.y += DY; k.handle_left.y += DY; k.handle_right.y += DY
        fc.update()
cam['fix_v34'] = 'T-212: מסלול המצלמה זז 12.5 דרומה עם המזבח'
# ---------- 2. T-213: הכניסות 5 טפחים ----------
bpy.context.view_layer.update()   # matrix_world אחרי ההזזה
CX, CY = -71.0, 48.5 + DY
def remap_xy(name, table, eps=2e-3):
    o = bpy.data.objects[name]; archive_copy(o); mw = o.matrix_world; inv = mw.inverted(); k = 0
    for v in o.data.vertices:
        w = mw @ v.co; ch = False
        for ax, c in ((0, CX), (1, CY)):
            d = w[ax] - c
            for old, new in table:
                if abs(abs(d) - old) < eps: w[ax] = c + (new if d > 0 else -new); ch = True; break
        if ch: v.co = inv @ w; k += 1
    o.data.update(); print('remap_xy', name, k, 'verts'); return o
y = remap_xy('yesod__m_ffffff_0.00_1.00_tex', [(15.0, 15 + T)])
m = remap_xy('mizbeach__m_ffffff_0.00_1.00_tex', [(15.0, 15 + T), (14.0, 14 + 2 * T)])
k = remap_xy('kranot__m_ffffff_0.00_1.00_tex', [(14.0, 14 + 2 * T), (13.0, 13 + 2 * T)])
s = remap_xy('sikra__m_b3141c_0.00_0.60_', [(15.08, 15.08 + T)])
for o in (y, m, k, s):
    o['fix_v34_T213'] = 'T-213: היסוד והסובב נכנסים 5 טפחים (רמב"ם בית הבחירה ב,ז; M128): יסוד 30⅓, סובב 28⅔, מקום המערכה 24⅔'
sh = bpy.data.objects['shitin__m_444444_0.60_0.50_']; archive_copy(sh); sh.location.x -= 0.58
sh['fix_v34_T213'] = 'השיתין על היסוד שנעשה צר (5 טפחים) – זזו 0.58 מערבה, מחוץ לגוף המזבח'
# מזבח הזהב – אמה בת 5 טפחים
mz = bpy.data.objects['mzahav__m_e0a82a_0.90_0.24_']; archive_copy(mz); mw = mz.matrix_world; inv = mw.inverted()
ws = [mw @ v.co for v in mz.data.vertices]
c0 = Vector(((min(w.x for w in ws) + max(w.x for w in ws)) / 2, (min(w.y for w in ws) + max(w.y for w in ws)) / 2, min(w.z for w in ws)))
for v, w in zip(mz.data.vertices, ws): v.co = inv @ (c0 + (w - c0) * (5 / 6.0))
mz.data.update()
mz['source'] = 'כלים יז,י; מנחות צז,ב: מזבח הזהב באמה בת 5 טפחים – 5×5 טפחים, גובה 10 טפחים כולל הקרנות (M127)'
mz['fix_v34'] = 'T-213: 1×1×2 → 5/6×5/6×10/6 (כיווץ אחיד 5/6 סביב מרכז הבסיס)'
# ---------- 3. T-215: נורמלים ----------
# כל קיר במודל הוא רצף תיבות: 24 קודקודים ו-12 משולשים לתיבה, כל פאה אי נפרד. בחלק מן הפאות סדר הקודקודים הפוך (הנורמל פנימה) –
# ובראשי הכתלים ובקצותיהם נראו פסים שחורים (V33_ezrat_nashim_aerial). התיקון: בכל תיבה (12 משולשים רצופים, 8 פינות) –
# כל משולש פונה החוצה ממרכז התיבה. הגאומטריה לא זזה (אין שינוי מידה); רק סדר הקודקודים. נבדק שכל קבוצה היא באמת תיבה.
def fix_box_normals(o):
    me = o.data; P = me.polygons; V = me.vertices
    if len(P) % 12 or len(V) != 2 * len(P): return None
    groups = []
    for g in range(len(P) // 12):
        ps = P[g * 12:(g + 1) * 12]
        if any(len(p.vertices) != 3 for p in ps): return None
        pts = {tuple(round(V[i].co[k], 4) for k in range(3)) for p in ps for i in p.vertices}
        if len(pts) != 8: return None
        groups.append((ps, Vector([sum(q[k] for q in pts) / 8 for k in range(3)])))
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); fl = 0
    for g, (ps, c) in enumerate(groups):
        for p in ps:
            f = bm.faces[p.index]
            if f.normal.dot(f.calc_center_median() - c) < 0: f.normal_flip(); fl += 1
            f.smooth = False
    bm.normal_update(); bm.to_mesh(me); me.update(); bm.free(); return fl
T215 = []
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.hide_render or o.data.users != 1: continue
    fl = fix_box_normals(o)
    if fl:
        o['fix_v34_T215'] = 'T-215: %d משולשים הפוכים כוונו החוצה (נורמלים בלבד, בלי שינוי גאומטריה)' % fl; T215.append((o.name, fl))
print('T215 normals fixed in', len(T215), 'objects; triangles', sum(f for _, f in T215))
for nm, fl in T215: print('  T215', nm, fl)
# 3ב. הסיבה העיקרית לפסים השחורים: פאות חופפות. בצומת שני קירות התיבה האחת נכנסת לתוך השנייה, וקצה התיבה מונח באותו מישור
#     כמו פאת הקיר השני (ובאותו גובה ראש) – וקרני הצל של Cycles פוגעות בפאה התאומה: פס שחור בצומת ובראש הקיר.
#     וגם ראש הקיר (31) באותו גובה של ראש נדבך הזהב שעליו (29.8–31). התיקון: קצה תיבה שנכנס לתוך תיבה אחרת של אותו אובייקט
#     נקצר עד פני התיבה האחרת (בלי שינוי בצורה החיצונית), וראש קיר שנדבך הזהב יושב עליו (באותו גובה) יורד 0.01 (מתחת לנדבך, בלתי נראה).
def boxes_of(o):
    me = o.data; P = me.polygons; V = me.vertices; mw = o.matrix_world
    if len(P) % 12 or len(V) != 2 * len(P) or any(len(p.vertices) != 3 for p in P): return None
    out = []
    for g in range(len(P) // 12):
        idx = sorted({i for p in P[g * 12:(g + 1) * 12] for i in p.vertices}); ws = [mw @ V[i].co for i in idx]
        if len({tuple(round(w[k], 4) for k in range(3)) for w in ws}) != 8: return None
        out.append(dict(idx=idx, mn=[min(w[k] for w in ws) for k in range(3)], mx=[max(w[k] for w in ws) for k in range(3)]))
    return out
def set_coord(o, idx, ax, old, new):
    mw = o.matrix_world; inv = mw.inverted(); k = 0
    for i in idx:
        w = mw @ o.data.vertices[i].co
        if abs(w[ax] - old) < 1e-4: w[ax] = new; o.data.vertices[i].co = inv @ w; k += 1
    return k
E = 1e-4; trims = []; lowered = []
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.hide_render or o.data.users != 1 or '__m_' not in o.name: continue
    bx = boxes_of(o)
    if not bx or len(bx) < 2: continue
    nt = 0
    for A in bx:
        a = 0 if (A['mx'][0] - A['mn'][0]) >= (A['mx'][1] - A['mn'][1]) else 1; b = 1 - a
        for B in bx:
            if B is A: continue
            if not (B['mn'][b] - E <= A['mn'][b] and A['mx'][b] <= B['mx'][b] + E and B['mn'][2] - E <= A['mn'][2] and A['mx'][2] <= B['mx'][2] + E): continue
            if B['mn'][a] + E < A['mx'][a] <= B['mx'][a] + E and A['mn'][a] < B['mn'][a] - E:      # הקצה העליון של A בתוך B
                nt += set_coord(o, A['idx'], a, A['mx'][a], B['mn'][a]) > 0; A['mx'][a] = B['mn'][a]
            elif B['mn'][a] - E <= A['mn'][a] < B['mx'][a] - E and A['mx'][a] > B['mx'][a] + E:  # הקצה התחתון של A בתוך B
                nt += set_coord(o, A['idx'], a, A['mn'][a], B['mx'][a]) > 0; A['mn'][a] = B['mx'][a]
    o.data.update()
    if nt: trims.append((o.name, nt))
    # נדבך זהב באותו שם
    g = bpy.data.objects.get(o.name.split('__m_')[0] + '__m_e0a82a_0.90_0.24_')
    if g is None or g is o: continue
    gb = boxes_of(g) or []
    nl = 0
    for A in bx:
        for G in gb:
            if abs(A['mx'][2] - G['mx'][2]) < 1e-3 and G['mn'][0] < A['mx'][0] - E and A['mn'][0] < G['mx'][0] - E and G['mn'][1] < A['mx'][1] - E and A['mn'][1] < G['mx'][1] - E:
                nl += set_coord(o, A['idx'], 2, A['mx'][2], A['mx'][2] - 0.01) > 0; break
    o.data.update()
    if nl: lowered.append((o.name, nl))
# מעבר שני (קירות שאינם רצף תיבות, למשל שער ניקנור): כל קודקוד של הקיר בגובה ראש נדבך הזהב ובתוך טביעת הנדבך – יורד 0.01
done = {n for n, _ in lowered}
for g in list(bpy.data.objects):
    if g.type != 'MESH' or g.hide_render or not g.name.endswith('__m_e0a82a_0.90_0.24_'): continue
    gw = [g.matrix_world @ v.co for v in g.data.vertices]
    if not gw: continue
    gz = max(w.z for w in gw); gx0, gx1 = min(w.x for w in gw), max(w.x for w in gw); gy0, gy1 = min(w.y for w in gw), max(w.y for w in gw)
    pre = g.name.split('__m_')[0]
    for o in list(bpy.data.objects):
        if o is g or o.type != 'MESH' or o.hide_render or o.data.users != 1 or not o.name.startswith(pre + '__m_ffffff') or o.name in done: continue
        mw = o.matrix_world; inv = mw.inverted(); k = 0
        for v in o.data.vertices:
            w = mw @ v.co
            if abs(w.z - gz) < 1e-3 and gx0 <= w.x <= gx1 and gy0 <= w.y <= gy1: w.z -= 0.01; v.co = inv @ w; k += 1
        if k: o.data.update(); lowered.append((o.name, k))
print('T215 pass 2 lowered:', [x for x in lowered if x[0] not in done])
for o in [bpy.data.objects[n] for n, _ in trims + lowered]: o['fix_v34_T215b'] = 'T-215: קצוות תיבות חופפות נקצרו / ראש קיר מתחת לנדבך הזהב ירד 0.01 (אין שינוי בצורה החיצונית)'
print('T215 trimmed box ends:', trims); print('T215 wall tops under gold coping lowered:', lowered)
# ---------- 4. T-210: גובהי הרצפות ----------
def remap_z(name, table):
    o = bpy.data.objects[name]; mw = o.matrix_world; inv = mw.inverted(); k = 0
    for v in o.data.vertices:
        w = mw @ v.co
        for old, new in table:
            if abs(w.z - old) < 1e-3: w.z = new; v.co = inv @ w; k += 1; break
    o.data.update(); print('remap_z', name, k); return o
en = remap_z('en__m_ffffff_0.00_0.70_tex', [(6.02, 6.0), (5.98, 5.96)])
en['fix_v34_T210'] = 'T-210: רצפת עזרת נשים 6.0 (מידות ב,ג: 12 מעלות של חצי אמה מן החיל; רמב"ם בית הבחירה ו,ב)'
ei = remap_z('ezratIsr__m_ffffff_0.00_0.70_tex', [(13.53, 13.5), (13.5, 13.47)])
ei['fix_v34_T210'] = 'T-210: רצפת עזרת ישראל 13.5 (מידות ב,ג: 15 מעלות של חצי אמה; רמב"ם בית הבחירה ו,ב)'
# רצפת העזרה (azara__m_ffffff_0.00_0.70_tex, ראשה 13.5) נמצאת מתחת לעזרת ישראל – לכן הייתה עזרת ישראל 13.53. עכשיו עזרת ישראל 13.5
# ורצפת העזרה שמתחתיה יורדת ל-13.47 (מכוסה כולה בעזרת ישראל ובעזרת כהנים; אחרת – ריצוד ופס שחור, נמצא ברינדור 48089227831).
az = remap_z('azara__m_ffffff_0.00_0.70_tex', [(13.5, 13.47)])
az['fix_v34_T210'] = 'ראש הרצפה התחתונה 13.47 – מתחת לעזרת ישראל (13.5), בלי מישור משותף'
# ראש החיל (6.0) – פתח בתחום עזרת נשים, כדי שלא יתנגש ברצפתה (6.0)
ch = bpy.data.objects['chel__m_ffffff_0.00_0.70_tex']; archive_copy(ch); mw = ch.matrix_world; inv = mw.inverted()
bm = bmesh.new(); bm.from_mesh(ch.data)
top = [f for f in bm.faces if f.normal.z > 0.9 and all(abs((mw @ v.co).z - 6.0) < 1e-3 for v in f.verts)]
bmesh.ops.delete(bm, geom=top, context='FACES_ONLY')
X0, X1, Y0, Y1 = -235.0, 122.0, -37.5, 127.5; HX0, HX1, HY0, HY1 = -28.0, 107.0, -22.5, 112.5
def quad(a, b, c, d):
    vs = [bm.verts.new(inv @ Vector((x, yy, 6.0))) for x, yy in (a, b, c, d)]; bm.faces.new(vs)
quad((X0, Y0), (X1, Y0), (X1, HY0), (X0, HY0))          # דרום לפתח
quad((X0, HY1), (X1, HY1), (X1, Y1), (X0, Y1))          # צפון לפתח
quad((X0, HY0), (HX0, HY0), (HX0, HY1), (X0, HY1))      # מערב לפתח
quad((HX1, HY0), (X1, HY0), (X1, HY1), (HX1, HY1))      # מזרח לפתח
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
for f in bm.faces:
    if abs(f.normal.z) > 0.9 and all(abs((mw @ v.co).z - 6.0) < 1e-3 for v in f.verts) and f.normal.z < 0: f.normal_flip()
bm.to_mesh(ch.data); ch.data.update(); bm.free()
ch['fix_v34_T210'] = 'ראש החיל בלי הפאה שבתחום עזרת נשים (רצפתה 6.0 – אותו גובה); אין שינוי מידה'
bpy.ops.wm.save_as_mainfile(filepath=DST, compress=False)
print('MOVED', len(log)); print('BUILT', DST)
