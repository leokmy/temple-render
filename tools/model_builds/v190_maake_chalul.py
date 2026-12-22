# v190 – סבב הענן 22.12.2026 06:34. גובה הבית נשאר 100 (z 16–116), ושום מידה במתאר לא זזה. נוסף לוח תקרה מעל חלל האולם (ראו 2א) – הנחת מודל.
# הבקשה מן הסבב של 05:35 (data/checker_2026-12-22_kale_orev.md): ראש הבית היה גוש מלא עד 116, והלהב של v189 עמד לצד משטח אבן שטוח שעוף יכול לנוח עליו.
# המקור לחלוקת האמות העליונות: מידות ד,ו "אמה תקרה ואמה מעזיבה, ושלש אמות מעקה, ואמה כלה עורב" (M166–M167; הכל מאה, M049).
#   חישוב מתחתית האטם (z 16; רצפת ההיכל ב-22): יסוד 6 → 22; היכל 40 → 62; כיור 1, בית דלפא 2, תקרה 1, מעזיבה 1 → 67; עלייה 40 → 107;
#   כיור 1, בית דלפא 2, תקרה 1, מעזיבה 1 → 112 = הגג. מעקה 112–115. כלה עורב 115–116.
# רמב"ם בית הבחירה ד,ג: "וגבה המעקה שלש אמות, וטס של ברזל כמו סיף גבהו אמה על גבי המעקה סביב כדי שלא ינוחו עליו העופות". וכך הברטנורא (מידות ד,ו).
# מה נעשה:
#   1. מן הגוש של הבית ושל האולם הוסרה האמה העליונה (z 115–116) לגמרי. ראש המעקה ב-115.
#   2. בתוך המתאר, ברצועה של אמה אחת מן הכותל החיצון, נשאר המעקה (112–115). פנימה ממנה הגוש הונמך לגג ב-112.
#      עובי המעקה – אמה אחת – הכרעת מראה שלנו; אין לו מידה במקורות.
#   3. הלהב נבנה מחדש כחלק מגוש הבית (כדי שגובה הבית, 16–116, יימדד בגוש עצמו כמו קודם), על ראש המעקה, z 115–116, חתך משולש,
#      בסיס 0.12, הפאה החיצונית 0.02 אמה בתוך קו הכותל (כדי שלא תהיה פאה חופפת, ושרוחב הבית יימדד בדיוק).
#   4. הלהב הנפרד של v189 הועבר לארכיון: שמו archv_kale_orev_barzel_v189, מוסתר מן הרינדור. הוא לא נמחק.
# תיקון הבודק מן הסבב הקודם (הערה א): סדר הציטוט בתכונת source – "מארבע רוחותיו בחשק של ברזל גובה אמה חד כמו הסייף".
# הדעה האחרת בצורה: רש"י (ערכין ו,א) – טבלאות ברזל ובהן מסמרות על כל ראש הגג; וכך יכין (מידות ד,ו) ומלאכת שלמה (גם בשם רבינו גרשום). לא כמותם.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v190_maake_chalul.py work/model.blend [--out X.blend]
import bpy, bmesh, sys
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v190': print('already v190'); sys.exit(0)
assert sc.get('model_version') == 'v189', sc.get('model_version')
B = bpy.data.objects['bayit__m_ffffff_0.00_0.60_tex']
U = bpy.data.objects['ulam__m_ffffff_0.00_0.60_tex']
old = bpy.data.objects['kale_orev_barzel_v189']
def wbb(o):
    v = [o.matrix_world @ x.co for x in o.data.vertices]  # מן הקודקודים: bound_box אינו מתעדכן עד הערכה מחדש
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]
mn, mx = wbb(B)
assert abs(mx[2] - 116) < 1e-3 and abs(mn[2] - 16) < 1e-3 and abs(mn[0] + 209) < 1e-3 and abs(mx[0] + 109) < 1e-3, (mn, mx)
ROOF, Z_M, Z_TOP, P = 112.0, 115.0, 116.0, 1.0
marble = bpy.data.materials['bayit_marble_white']

def box(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(marble)
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob

def cut(target, cutter):
    # הגוש בקואורדינטות עולם: העצמים ממוקמים ב-z 2.5; החותך בקואורדינטות עולם, והמשנה מטפל בזה.
    m = target.modifiers.new('v190_cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
    m.object = cutter; m.material_mode = 'TRANSFER'; m.use_hole_tolerant = True
    bpy.context.view_layer.objects.active = target
    for o in bpy.context.view_layer.objects: o.select_set(o is target)
    bpy.ops.object.modifier_apply(modifier=m.name)

cutters = [box('v190_top', -215, -103, -11, 101, Z_M, Z_TOP + 3),                 # 1. האמה העליונה כולה
           box('v190_roof_bayit', -209 + P, -109 - P, 10 + P, 80 - P, ROOF, Z_M + 1),  # 2. הגג בתוך המעקה – גוף הבית
           box('v190_roof_ulam', -131 + P, -109 - P, -5 + P, 95 - P, ROOF, Z_M + 1)]   #    וכנפי האולם
for c in cutters:
    cut(B, c)
# האולם נחתך 0.02 אמה עמוק יותר: גג האולם ב-111.98 וראש המעקה שלו ב-114.98, מתחת לפאות הבית. בגרסה הראשונה שני העצמים
# נחתכו באותו גובה, והפאות החופפות ב-112 נראו כשטח שחור בגג הכנף הדרומית (V190b; לקח T-392: צל שנופל על פאה חופפת).
# וגם חותכי הגג רחבים לאולם ב-0.02 לכל צד, כדי שפני המעקה הפנימיים של האולם יהיו בתוך המעקה של הבית ולא באותו מישור.
for i, c in enumerate(cutters):
    cx = sum(w.co.x for w in c.data.vertices) / 8; cy = sum(w.co.y for w in c.data.vertices) / 8
    for v in c.data.vertices:
        v.co.z -= 0.02
        if i:
            v.co.x += 0.02 if v.co.x > cx else -0.02
            v.co.y += 0.02 if v.co.y > cy else -0.02
    cut(U, c)
for c in cutters:
    me = c.data; bpy.data.objects.remove(c); bpy.data.meshes.remove(me)

# 2א. מעל חלל האולם (x -125..-114, y 0..90) לא היה בגוש אלא פאה דקה ב-116, בלי גוף מתחתיה (נמצא בבדיקה בעין, V190_gag_maake_chalul: חור שחור בגג).
#     (הבודק, data/checker_2026-12-22_maake_chalul.md, תיקון 1:) גובה תקרת האולם מבפנים אין לו מקור – במשנה רק הפתח ארבעים על עשרים (מידות ג,ז) ורום מאה (ד,ו).
#     הלוח כאן (תחתיתו 110.25) הוא הנחת מודל. קריאה אחרת: אם התקרה בסדר שבמשנה (כיור, בית דלפה, תקרה, מעזיבה, 107–112) כמו בעלייה – תקרת האולם מבפנים ב-107.
#     החיתוך הסיר את הפאה, ולכן נוסף לעצם האולם לוח גג אטום בשיש: z 110.25–111.96 (מתחת לגג שסביבו, כדי שלא יהיו פאות חופפות).
_mu = U.matrix_world.inverted()
bmu = bmesh.new(); bmu.from_mesh(U.data)
_x0, _x1, _y0, _y1, _z0, _z1 = -125.0, -114.0, -0.5, 90.5, 110.25, 111.96  # חצי אמה מתחת לגג השכן בשני הקצוות, בלי סדק
_v = [bmu.verts.new(_mu @ Vector((x, y, z))) for z in (_z0, _z1) for (x, y) in ((_x0, _y0), (_x1, _y0), (_x1, _y1), (_x0, _y1))]
_mi = [m.name for m in U.data.materials].index('bayit_marble_white')
_new = [bmu.faces.new(q) for q in ((_v[0], _v[3], _v[2], _v[1]), (_v[4], _v[5], _v[6], _v[7]), (_v[0], _v[1], _v[5], _v[4]),
                                   (_v[1], _v[2], _v[6], _v[5]), (_v[2], _v[3], _v[7], _v[6]), (_v[3], _v[0], _v[4], _v[7]))]
for fc in _new: fc.material_index = _mi
bmesh.ops.recalc_face_normals(bmu, faces=_new)
bmu.to_mesh(bmu_me := U.data); bmu.free(); U.data.update()
# 3. הלהב – חלק מגוש הבית
E_IN, T = 0.02, 0.12
segs = [((-109, -5), (-109, 95), (1, 0)), ((-109, 95), (-131, 95), (0, 1)), ((-131, 95), (-131, 80), (-1, 0)),
        ((-131, 80), (-209, 80), (0, 1)), ((-209, 80), (-209, 10), (-1, 0)), ((-209, 10), (-131, 10), (0, -1)),
        ((-131, 10), (-131, -5), (-1, 0)), ((-131, -5), (-109, -5), (0, -1))]
Minv = B.matrix_world.inverted()
bm = bmesh.new(); bm.from_mesh(B.data)
mat = bpy.data.materials['barzel_kale_orev_v189']
if mat.name not in [m.name for m in B.data.materials]: B.data.materials.append(mat)
mi = [m.name for m in B.data.materials].index(mat.name)
for (a, c, (nx, ny)) in segs:
    dx, dy = c[0] - a[0], c[1] - a[1]; L = (dx * dx + dy * dy) ** 0.5; ux, uy = dx / L, dy / L
    # בפינות: הקטע מתקצר/מתארך כך שיישאר בתוך המתאר (פינה קמורה – מתקצר ב-E_IN; פינה קעורה – מתארך ב-T-E_IN)
    a2 = (a[0] + ux * E_IN, a[1] + uy * E_IN); c2 = (c[0] - ux * E_IN, c[1] - uy * E_IN)
    W = lambda p, d, z: bm.verts.new(Minv @ Vector((p[0] - nx * d, p[1] - ny * d, z)))
    pts = [(W(p, E_IN, Z_M), W(p, E_IN + T, Z_M), W(p, E_IN, Z_TOP)) for p in (a2, c2)]
    (ao, ai, at), (co, ci, ct) = pts
    for q in ((ao, co, ct, at), (ai, at, ct, ci), (ao, ai, ci, co), (ao, at, ai), (co, ci, ct)):
        fc = bm.faces.new(q); fc.material_index = mi; fc.smooth = False
bmesh.ops.recalc_face_normals(bm, faces=[fc for fc in bm.faces if fc.material_index == mi])
bm.to_mesh(B.data); bm.free(); B.data.update()
B['kale_orev_v190'] = ('v190: כלה עורב – "מארבע רוחותיו בחשק של ברזל גובה אמה חד כמו הסייף" (פיה"מ לרמב"ם מידות ד,ו); '
                       '"וטס של ברזל כמו סיף גבהו אמה על גבי המעקה סביב" (בית הבחירה ד,ג). גג 112, מעקה 112–115 (מידות ד,ו; M166), '
                       'להב 115–116 (M167), הכל מאה (M049). עובי המעקה אמה ועובי הלהב 0.12 – הכרעת מראה. '
                       'לר\' יהודה כלה עורב אינו עולה מן המידה – לא כמותו.')
# 5. בגוש של העיר (city__m_e0a82a_0.90_0.24_, זהב) היו 185 חודים משושים קטנים מזהב, z 113.5–115.1, על כל שטח ראש הבית –
#    שריד של ייבוא ישן (כעין "מסמרות על כל הגג", כדעת יכין ומלאכת שלמה). בגוש המלא עד 116 הם היו קבורים כולם ולא נראו.
#    עם המעקה החלול הם היו בולטים 0.1 אמה מעל המעקה וצפים 1.5 אמה מעל הגג. המודל כרמב"ם (טס של ברזל סביב), ולכן הם הופרדו
#    לעצם ארכיון מוסתר archv_city_chodim_zahav_v190. לא נמחקו.
C = bpy.data.objects['city__m_e0a82a_0.90_0.24_']; MC = C.matrix_world
bmc = bmesh.new(); bmc.from_mesh(C.data)
sel = [fc for fc in bmc.faces if all(-209 <= (MC @ v.co).x <= -109 and -5 <= (MC @ v.co).y <= 95 and (MC @ v.co).z > 100 for v in fc.verts)]
assert len(sel) == 3330 and all(113.49 <= (MC @ v.co).z <= 115.11 for fc in sel for v in fc.verts), len(sel)
arch = bmesh.new(); vmap = {}
for fc in sel:
    vs = []
    for v in fc.verts:
        if v not in vmap: vmap[v] = arch.verts.new(v.co)
        vs.append(vmap[v])
    arch.faces.new(vs)
mea = bpy.data.meshes.new('archv_city_chodim_zahav_v190'); arch.to_mesh(mea); arch.free(); mea.materials.append(C.data.materials[0])
oa = bpy.data.objects.new('archv_city_chodim_zahav_v190', mea); oa.matrix_world = MC.copy()
C.users_collection[0].objects.link(oa); oa.hide_render = True; oa.hide_viewport = True
oa['archived'] = 'v190: חודי זהב מעל ראש הבית, מתוך city__m_e0a82a_0.90_0.24_ – לא כרמב"ם (בית הבחירה ד,ג: טס של ברזל סביב)'
bmesh.ops.delete(bmc, geom=sel, context='FACES_ONLY')
bmesh.ops.delete(bmc, geom=[v for v in bmc.verts if not v.link_faces], context='VERTS')
bmc.to_mesh(C.data); bmc.free(); C.data.update()
# 4. הלהב הישן – לארכיון
old.name = 'archv_kale_orev_barzel_v189'; old.hide_render = True; old.hide_viewport = True
old['archived'] = 'v190: הוחלף בלהב שבגוש הבית (bayit__m_ffffff_0.00_0.60_tex), על ראש מעקה חלול'
mn, mx = wbb(B)
assert abs(mx[2] - 116) < 1e-3 and abs(mn[2] - 16) < 1e-3, (mn, mx)
mnu, mxu = wbb(U); assert abs(mxu[2] - 114.98) < 1e-3, mxu
sc['model_version'] = 'v190'
bpy.ops.wm.save_mainfile(filepath=outp)
print('saved v190', outp, 'bayit faces', len(B.data.polygons), 'ulam faces', len(U.data.polygons))
