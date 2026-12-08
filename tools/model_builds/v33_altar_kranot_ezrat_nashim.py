# v33 – T-202 (קרנות המזבח וגובהו לפי הרמב"ם) ו-T-208 (עזרת נשים: גזוזטרא). מבוסס על v32 (work/model.blend).
# לא מוחקים – כל אובייקט שמשתנה נשמר קודם כעותק בקולקציית ארכיון מוסתרת archive_v32.
#
# 1. T-202 – המזבח לפי הרמב"ם, בית הבחירה ב,ה–ח (M030, M031):
#    "עשר אמות גבהו" – אך גובה היסוד, כניסת היסוד והסובב, וגובה הקרנות נמדדים באמה בת 5 טפחים (מנחות צז,א; כלים יז,י),
#    ולכן כל גבהו 58 טפחים:  יסוד 5 · סובב עולה 30 · עד ראש המזבח עוד 18 (3 אמות) · קרן 5 = 58.
#    במודל (אמה = 6 טפחים, רצפת עזרת כהנים 16):  ראש היסוד 16+5/6, ראש הסובב 16+35/6, ראש המזבח 16+53/6 (=24.833),
#    ראש הקרנות 16+58/6 (=25.667).  ב-v32: יסוד 1 אמה, סובב 22, ראש 25, קרנות אמה שלמה (FAIL ב-azara_plan A4).
#    ראש המזבח 53 טפחים = גובה הכבש "תשע אמות חסר שישית" (רמב"ם ב,יג; M036) – עכשיו הכבש והמזבח בגובה אחד (ב-v32 הפרש טפח).
#    ריבוע הקרן אמה על אמה – כבר היה (מידות ג,א "מקום הקרנות אמה מזה ואמה מזה").
#    המידות האופקיות (32/30/28/26/24) נשארו לפי לשון המשנה; הכניסות בנות 5 טפחים לפי הרמב"ם (28 אמה ו-4 טפחים לסובב, M027) –
#    משימה נפרדת, לא שונו כאן.
# 2. חוט הסיקרא "באמצע" – לרמב"ם באמצע 58 הטפחים = 29 טפחים מן הרצפה (16+29/6=20.833); ב-v32 במרכז 21 (5 אמות).
#    הדעה האחרת (חשבון באמות שוות – 5 אמות) – בערך chut_hasikra.
# 3. כל מה שמונח על ראש המזבח (המערכות, הגחלים, הלהבות, התפוח, עמוד העשן, האורות, הכהן בהילוך רגלי הכהנים) יורד 1/6.
# 4. T-208 – עזרת נשים (מידות ב,ה): 135×135 וארבע הלשכות (40 אמה, לא מקורות) כבר במודל. נוסף: גזוזטרא –
#    "חלקה היתה בראשונה, והקיפוה גזוזטרא, שהיו הנשים רואות מלמעלן והאנשים מלמטן, כדי שלא יהו מעורבבין" (מידות ב,ה; סוכה נא,ב).
#    צורתה: מרפסת אבן על זיזים (קורבלים) לאורך הכתלים הפנימיים – צפון, דרום ומזרח – בין הלשכות, ומופסקת בשערים.
#    גובה הרצפה 12 אמות מעל רצפת עזרת נשים (בגובה כותלי הלשכות), עומק 3 אמות, מעקה אמה וחצי – כל אלה החלטת עיצוב, לא מידה.
import bpy, bmesh, sys
from mathutils import Vector
SRC = '/home/claude/temple-render/work/model.blend'; DST = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
T = 1 / 6.0; FL = 16.0
arch = bpy.data.collections.new('archive_v32'); bpy.context.scene.collection.children.link(arch)
arch.hide_render = True; arch.hide_viewport = True
def archive_copy(o):
    c = o.copy()
    if o.data is not None: c.data = o.data.copy()
    arch.objects.link(c); c.name = 'archv32_' + o.name; c.hide_render = True; return c
def remap_z(name, table):
    o = bpy.data.objects[name]; archive_copy(o); mw = o.matrix_world; inv = mw.inverted(); k = 0
    for v in o.data.vertices:
        w = mw @ v.co
        for old, new in table:
            if abs(w.z - old) < 1e-3:
                w.z = new; v.co = inv @ w; k += 1; break
    o.data.update(); print('remap', name, k, 'verts'); return o
# ---------- 1. המזבח ----------
Z_YESOD, Z_SOVEV, Z_TOP, Z_KRN = FL + 5 * T, FL + 35 * T, FL + 53 * T, FL + 58 * T
y = remap_z('yesod__m_ffffff_0.00_1.00_tex', [(17.0, Z_YESOD)])
m = remap_z('mizbeach__m_ffffff_0.00_1.00_tex', [(22.0, Z_SOVEV), (25.0, Z_TOP)])
k = remap_z('kranot__m_ffffff_0.00_1.00_tex', [(25.0, Z_TOP), (26.0, Z_KRN)])
y['source'] = 'רמב"ם בית הבחירה ב,ז: יסוד עולה 5 טפחים (אמה בת 5); מנחות צז,א'
m['source'] = 'רמב"ם בית הבחירה ב,ה–ז: סובב עולה 30 טפחים; ראש המזבח 53 טפחים = גובה הכבש (ב,יג)'
k['source'] = 'מידות ג,א "מקום הקרנות אמה מזה ואמה מזה"; רמב"ם בית הבחירה ב,ו–ח: גובה קרן 5 טפחים, ריבוע אמה; סך הכול 58 טפחים (M030, M031)'
for o in (y, m, k): o['fix_v33'] = 'T-202: גובה המזבח 58 טפחים לפי הרמב"ם (v32: 60)'
# ---------- 2. חוט הסיקרא ----------
SIK = FL + 29 * T
s = remap_z('sikra__m_b3141c_0.00_0.60_', [(20.85, SIK - 0.15), (21.15, SIK + 0.15)])
s['source'] = 'מידות ג,א "וחוט של סיקרא חוגרו באמצע"; לרמב"ם – באמצע 58 הטפחים: 29 טפחים מן הרצפה'
s['other_view'] = 'חשבון באמות שוות: 5 אמות מן הרצפה (מיקום v32)'
# ---------- 3. מה שעל ראש המזבח יורד טפח ----------
ON_TOP = ['fire__ember_bed_T089', 'fire__flames_T081', 'fire__logs_T084', 'fire__logs_T089_kiyum', 'tapuach_ash_mound',
          'smoke_column_previs', 'L_altar_fire', 'L_kiyum_fire', 'kohen_09_altar_top_walkway', 'archived_logs_v20']
for nm in ON_TOP:
    o = bpy.data.objects.get(nm)
    if o is None: print('missing', nm); continue
    if o.parent is None: o.location.z -= T
    else: print('parented – skipped', nm)
    o['fix_v33'] = 'ירד 1/6 עם ראש המזבח (T-202)'
# ---------- 4. גזוזטרא בעזרת נשים ----------
EN_FL = 6.0; DECK = EN_FL + 12.0; DEPTH = 3.0; SLAB = 0.5; RAIL_H = 1.5; RAIL_T = 0.3; CORB = 5.0
mat_deck = bpy.data.materials.get('limestone_ashlar'); mat_rail = bpy.data.materials.get('limestone_warm') or mat_deck
col = bpy.data.collections.new('gizuztra_v33'); bpy.context.scene.collection.children.link(col)
def box(bm, x0, x1, y0, y1, z0, z1):
    vs = [bm.verts.new((x, yy, z)) for z in (z0, z1) for yy in (y0, y1) for x in (x0, x1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([vs[i] for i in f])
# מקטע: (ציר הכותל, קואורדינטת פני הכותל, כיוון פנימה, [טווחים לאורך הכותל])
SEGS = [('x', 112.5, -1, [(12.0, 35.0), (45.0, 67.0)]),     # צפון – בין לשכת המצורעים (מערב) ולשכת דיר העצים (מזרח), בלי שער הצפון 35–45
        ('x', -22.5, +1, [(12.0, 35.0), (45.0, 67.0)]),     # דרום – בין לשכת בית שמניה ולשכת הנזירים, בלי שער הדרום
        ('y', 107.0, -1, [(17.5, 40.0), (50.0, 72.5)])]     # מזרח – בין לשכת הנזירים ולשכת דיר העצים, בלי השער המזרחי 40–50
bd = bmesh.new(); br = bmesh.new()
for axis, face, d, spans in SEGS:
    for a0, a1 in spans:
        f0, f1 = sorted((face, face + d * DEPTH)); r0, r1 = sorted((face + d * (DEPTH - RAIL_T), face + d * DEPTH))
        if axis == 'x':
            box(bd, a0, a1, f0, f1, DECK - SLAB, DECK)                         # רצפת הגזוזטרא
            box(br, a0, a1, r0, r1, DECK, DECK + RAIL_H)                        # מעקה
            for ends in ((a0, a0 + RAIL_T), (a1 - RAIL_T, a1)): box(br, ends[0], ends[1], f0, f1, DECK, DECK + RAIL_H)
        else:
            box(bd, f0, f1, a0, a1, DECK - SLAB, DECK)
            box(br, r0, r1, a0, a1, DECK, DECK + RAIL_H)
            for ends in ((a0, a0 + RAIL_T), (a1 - RAIL_T, a1)): box(br, f0, f1, ends[0], ends[1], DECK, DECK + RAIL_H)
        # זיזים (קורבלים) מתחת לרצפה, כל 5 אמות
        n = int((a1 - a0) // CORB)
        for i in range(n + 1):
            c = a0 + 0.6 + i * (a1 - a0 - 1.2) / max(n, 1)
            for lvl, depth in ((0, 2.4), (1, 1.6), (2, 0.8)):          # זיז מדורג: הרחב למעלה, מתחת לרצפה
                z1 = DECK - SLAB - lvl * 0.5; z0 = z1 - 0.5; g0, g1 = sorted((face, face + d * depth))
                if axis == 'x': box(bd, c - 0.35, c + 0.35, g0, g1, z0, z1)
                else: box(bd, g0, g1, c - 0.35, c + 0.35, z0, z1)
for nm, bm, mt in (('gizuztra_deck', bd, mat_deck), ('gizuztra_rail', br, mat_rail)):
    me = bpy.data.meshes.new(nm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if mt: me.materials.append(mt)
    o = bpy.data.objects.new(nm, me); col.objects.link(o)
    o['T'] = 'T-208'; o['version'] = 'v33'
    o['source'] = 'מידות ב,ה "והקיפוה גזוזטרא, שהיו הנשים רואות מלמעלן והאנשים מלמטן"; סוכה נא,ב'
    o['design'] = 'גובה 12 אמות מעל רצפת עזרת נשים, עומק 3, מעקה 1.5, זיזים כל 5 אמות – החלטת עיצוב, לא מידה'
# UV פשוט לטקסטורת האבן (קובייה)
for nm in ('gizuztra_deck', 'gizuztra_rail'):
    o = bpy.data.objects[nm]; bpy.context.view_layer.objects.active = o
    for ob in bpy.context.view_layer.objects: ob.select_set(False)
    o.select_set(True)
    try:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=4.0)
        bpy.ops.object.mode_set(mode='OBJECT')
    except Exception as e: print('uv skipped', nm, e)
# תגיות ללשכות (לסיור ולבדיקה)
for nm, he, src in (('nezirim__m_ffffff_0.00_0.90_tex', 'לשכת הנזירים (דרום-מזרח)', 'מידות ב,ה'),
                    ('etzim__m_ffffff_0.00_0.90_tex', 'לשכת דיר העצים (צפון-מזרח)', 'מידות ב,ה'),
                    ('metzoraim__m_ffffff_0.00_0.90_tex', 'לשכת המצורעים (צפון-מערב)', 'מידות ב,ה'),
                    ('shmanya__m_ffffff_0.00_0.90_tex', 'לשכת בית שמניה (דרום-מערב)', 'מידות ב,ה')):
    o = bpy.data.objects[nm]; o['title_he'] = he; o['source'] = src + ' "ארבע לשכות היו בארבע מקצעותיה של ארבעים ארבעים אמה, ולא היו מקורות"'
# ---------- 5. T-205: אור הצגה עדין בדביר ----------
# אין בדביר חלון ולא נר – האור הזה הוא "אור הצגה" לצופה בלבד (שלא יהיה שחור גמור), חלש וחם, מתחת לתקרה, בלי מקור נראה.
ld = bpy.data.lights.new('L_dvir_presentation', 'AREA'); ld.energy = 2500.0; ld.size = 8.0; ld.color = (1.0, 0.86, 0.66)
lo = bpy.data.objects.new('L_dvir_presentation', ld); bpy.context.scene.collection.objects.link(lo)
lo.location = (-182.0, 45.0, 52.0)
lo['note'] = 'אור הצגה בלבד (T-205) – לא מקור אור במקדש; קודש הקדשים היה חשוך'
bpy.ops.wm.save_as_mainfile(filepath=DST, compress=False)
print('BUILT', DST)
