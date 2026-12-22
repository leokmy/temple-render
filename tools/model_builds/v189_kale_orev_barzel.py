# v189 – סבב הענן 22.12.2026 05:35. מראה בלבד: שום קודקוד של עצם קיים לא זז, וגובה הבית נשאר 100 (z 16–116).
# הבא בתור מן הסבב של 04:35: כלה עורב אינו בנוי במודל – האמה העליונה (z 115–116) היא שיש חלק.
# המקור: מידות ד,ו "ושלש אמות מעקה, ואמה כלה עורב" (M166–M167; הכל מאה אמה, M049; רמב"ם בית הבחירה ד,ג "הרי הכל מאה אמה").
#   פיה"מ לרמב"ם מידות ד,ו: "וכלה עורב מאבד העורבין לפי שהיה מקיף ההיכל למעלה מן המעקה מארבע רוחותיו בחשק של ברזל
#   גובה אמה חד כמו הסייף כדי שלא ישב עליו שום עוף על ההיכל" (data/texts/Rambam_on_Mishnah_Middot.json).
#   הדעה האחרת: ר' יהודה (שם) – כלה עורב אינו עולה מן המידה והמעקה ארבע; הרמב"ם פסק כת"ק, וכך המודל (M166).
# המודל: ראש הבית הוא גוש אחד בגובה 116 (אין מעקה חלול). לכן, בלי לגעת בגוש, נוסף עצם חדש: להב ברזל רציף בגובה אמה
#   (z 115.0–116.0, לא מעל המאה) על הפאה החיצונית של האמה העליונה, בארבע הרוחות של הבית ושל כנפי האולם.
#   חתך הלהב: משולש – בסיס 0.12 אמה ב-z 115, נחדד לקו אחד ב-z 116, הפאה החיצונית אנכית, 0.02 אמה מחוץ לכותל (מעל סף TOL=0.01 של coplanar_check)
#   (כדי שלא יהיו שתי פאות באותו מישור – ראו v187). עובי 0.12 – הכרעה שלנו למראה; אין מידה לעובי במקורות.
# סטייה ידועה מן הרמב"ם (נמצאה בבדיקה, data/checker_2026-12-22_kale_orev.md): מאחורי הלהב, האמה העליונה (z 115–116) היא לוח אבן מלא על כל שטח הגג, וראשו שטוח ב-116.
#   לרמב"ם (בית הבחירה ד,ג: "וטס של ברזל כמו סיף גבהו אמה על גבי המעקה סביב כדי שלא ינוחו עליו העופות") ולברטנורא (מידות ד,ו), הטס עומד על גבי המעקה (ראשו ב-115), ואין לצדו משטח שעוף ינוח עליו.
#   מן התחנות שעל הקרקע אין הבדל נראה. התיקון בגוש (גג ב-112, מעקה חלול 112–115, והלהב 115–116 בלבד) נמצא בתור. הוא אינו משנה מידה.
# הדעה האחרת בצורה: יכין (מידות ד,ו) ומלאכת שלמה בשם הר"ר שמעיה – מסמרות או שפודים חדים על כל הגג; המודל כרמב"ם והברטנורא – טס סביב.
# (הבודק, הערה א: בתכונת source שלמטה סדר הציטוט הפוך מן המקור; בגרסה הבאה: "מארבע רוחותיו בחשק של ברזל גובה אמה חד כמו הסייף".)
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v189_kale_orev_barzel.py work/model.blend [--out X.blend]
import bpy, bmesh, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v189': print('already v189'); sys.exit(0)
assert sc.get('model_version') == 'v188', sc.get('model_version')
# בדיקת מצב: ראש הבית ב-116, והמתאר כפי שנמדד (x -209..-109; בית y 10..80; אולם x -131..-109, y -5..95)
from mathutils import Vector
b = bpy.data.objects['bayit__m_ffffff_0.00_0.60_tex']
bb = [b.matrix_world @ Vector(c) for c in b.bound_box]
assert abs(max(v.z for v in bb) - 116) < 1e-3 and abs(min(v.x for v in bb) + 209) < 1e-3 and abs(max(v.x for v in bb) + 109) < 1e-3, bb
Z0, Z1, T, E = 115.0, 116.0, 0.12, 0.02
# קטעי המתאר: (נקודת התחלה, נקודת סוף, כיוון החוצה). הסדר מקיף את המתאר.
segs = [((-109, -5), (-109, 95), (1, 0)),     # מזרח – חזית האולם
        ((-109, 95), (-131, 95), (0, 1)),     # צפון כנף האולם
        ((-131, 95), (-131, 80), (-1, 0)),    # מערב כנף צפונית
        ((-131, 80), (-209, 80), (0, 1)),     # צפון הבית
        ((-209, 80), (-209, 10), (-1, 0)),    # מערב
        ((-209, 10), (-131, 10), (0, -1)),    # דרום הבית
        ((-131, 10), (-131, -5), (-1, 0)),    # מערב כנף דרומית
        ((-131, -5), (-109, -5), (0, -1))]    # דרום כנף האולם
bm = bmesh.new()
for (a, c, (nx, ny)) in segs:
    # מאריכים כל קטע ב-E בשני קצותיו, כדי שהפינות ייסגרו
    dx, dy = (c[0] - a[0]), (c[1] - a[1]); L = (dx * dx + dy * dy) ** 0.5; ux, uy = dx / L, dy / L
    a2 = (a[0] - ux * E, a[1] - uy * E); c2 = (c[0] + ux * E, c[1] + uy * E)
    out = lambda p, d: (p[0] + nx * d, p[1] + ny * d)
    pts = []
    for p in (a2, c2):
        o = out(p, E); i = out(p, E - T)
        pts.append((bm.verts.new((o[0], o[1], Z0)), bm.verts.new((i[0], i[1], Z0)), bm.verts.new((o[0], o[1], Z1))))
    (ao, ai, at), (co, ci, ct) = pts
    for q in ((ao, co, ct, at), (ai, at, ct, ci), (ao, ai, ci, co)):
        bm.faces.new(q)
    bm.faces.new((ao, at, ai)); bm.faces.new((co, ci, ct))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('kale_orev_v189')
bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('kale_orev_barzel_v189', me)
b.users_collection[0].objects.link(ob)
mat = bpy.data.materials.get('barzel_kale_orev_v189') or bpy.data.materials.new('barzel_kale_orev_v189')
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.105, 0.098, 0.092, 1)  # ברזל מחושל כהה, לא מבריק
bsdf.inputs['Metallic'].default_value = 1.0
bsdf.inputs['Roughness'].default_value = 0.48
me.materials.append(mat)
for p in me.polygons: p.use_smooth = False
ob['source'] = ('v189: כלה עורב – "חשק של ברזל גובה אמה חד כמו הסייף ... מארבע רוחותיו" (פיה"מ לרמב"ם מידות ד,ו); '
                'אמה כלה עורב בכלל המאה (מידות ד,ו; בית הבחירה ד,ג). לר\' יהודה אינו עולה מן המידה – לא כמותו. עובי 0.12 – הכרעת מראה.')
# תיקון הנוסח של v188 לפי הבודק (data/checker_2026-12-22_karkov_habayit.md, תיקון 1)
k = bpy.data.objects['bayit__m_e0a82a_0.90_0.24_']
k['source'] = ('v188: כרכוב שיש בבית (לא כלה עורב, מידות ד,ו). לרמב"ם (פיה"מ ד,ו: כיור – פיתוח בסיד ובאבנים; בית הבחירה ד,ג) '
               'אין זהב מבחוץ. דעה אחרת: תפארת ישראל (יכין מידות ד,ו) – הכיור "פטורי ציצים של גיפס מוזהבים... נראה מבחוץ ומבפנים", '
               'באמה שמעל הארבעים. לא כמותו, ומכל מקום לא בגובה 109–110.2.')
sc['model_version'] = 'v189'
bpy.ops.wm.save_mainfile(filepath=outp)
print('saved v189', outp, 'faces', len(me.polygons))
