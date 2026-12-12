# v39 – T-228 (הפשפש הקטן מבית המוקד לעזרה) ו-T-281 (תיוג שערי העזרה, בית הניצוץ ובית אבטינס). סוכן א, 8.12.2026.
# שימוש: python3 -I tools/model_builds/v39_pishpash_gates.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-228: מידות א,ז – "ושני פתחים היו לבית המוקד, אחד פתוח לחיל ואחד פתוח לעזרה. אמר רבי יהודה: זה שפתוח לעזרה פשפש קטן היה,
#   שבו נכנסין לבלוש את העזרה" (אומת מול data/texts, לילה ל: "זה שהיה פתוח לעזרה, פשפש קטן היה לו, שבו נכנסין לבלש את העזרה"). ת"ק אינו חולק על הגודל, ולכן המודל בונה כר' יהודה.
#   ב-v38 שני הפתחים היו 4×8 אמות. v39: הפתח לעזרה – פשפש 2×4 אמות. המידה המדויקת אינה מפורשת במשנה ולא ברמב"ם –
#   הנחת מודל: גובה 4 – מעט מעל גובה כהן במודל (3.5 אמות, החלטת מיכאל), כדי שכהן יעבור בו; רוחב 2 – "קטן" לעומת הפתח לחיל (4).
#   הפתח לחיל לא שונה (4×8, מידת מודל של v38). נוסף משקוף אבן דק מעל הפשפש לקריאות בפריים. השלב הישן – בארכיון archive_v38.
#
# T-281: תיוג בלבד – לא שונתה מידה ולא מקום. מידות א,ד–ה: שבעה שערים בעזרה, שלשה בצפון, שלשה בדרום ואחד במזרח;
#   בדרום: שער הדלק, שער הבכורות, שער המים; בצפון: שער הניצוץ ("וכמין אכסדרה היה ועלייה בנויה על גביו, שהכהנים שומרים מלמעלה
#   והלוים מלמטה, ופתח היה לו לחיל"), שער הקרבן, בית המוקד. מידות א,א – הכהנים שומרים בבית אבטינס, בבית הניצוץ ובבית המוקד.
#   סדר השערים בכל צד אינו מפורש בכיוון; המודל: בית המוקד במערב (v38), ולכן בצפון מן המזרח: ניצוץ (g-50), קרבן (g-80), מוקד.
#   בדרום: שער המים – המזרחי (g-65), הקרוב למזבח (שקלים ו,ג – המים היוצאים מתחת מפתן הבית; סוכה מח – ניסוך המים), הבכורות (g-90),
#   הדלק – המערבי (g-165). זו הנחת מודל ומסומנת note. בית אבטינס – עלייה (יומא יט.; מקומה המדויק – מחלוקת מפרשים; הוכרע אחר כך ב-data/decision_t758.md: לרמב"ם בפירוש המשניות – בדרום, על שער המים; וכן יכין מידות א,ב),
#   לא נבנתה; מסומן בתג בלבד על שער המים כ"לפי חלק מן המפרשים – לא אומת". העלייה שעל שער הניצוץ אינה בנויה (גובהה ומידותיה
#   אינם מפורשים) – נשאר פתוח.
import bpy, bmesh, sys
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene

arc = D.collections.get('archive_v38') or D.collections.new('archive_v38')
if arc.name not in sc.collection.children: sc.collection.children.link(arc)
arc.hide_render = True; arc.hide_viewport = True

def bbox(o):
    v = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]

def box(bm, a, b):
    vs = [bm.verts.new((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    def V(i, j, k): return vs[i * 4 + j * 2 + k]
    for q in ((V(0,0,0), V(0,1,0), V(1,1,0), V(1,0,0)), (V(0,0,1), V(1,0,1), V(1,1,1), V(0,1,1)),
              (V(0,0,0), V(1,0,0), V(1,0,1), V(0,0,1)), (V(0,1,0), V(0,1,1), V(1,1,1), V(1,1,0)),
              (V(0,0,0), V(0,0,1), V(0,1,1), V(0,1,0)), (V(1,0,0), V(1,1,0), V(1,1,1), V(1,0,1))):
        bm.faces.new(q)

def mesh_of(name, a, b, mat):
    bm = bmesh.new(); box(bm, a, b); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = D.meshes.new(name + '_v39'); bm.to_mesh(me); bm.free(); me.materials.append(mat); return me

# ---------- T-228 ----------
door = D.objects['moked_door_azara']
if door.get('version') != 'v39':
    c = door.copy(); c.data = door.data.copy(); c.name = 'archv38_moked_door_azara'
    for col in list(c.users_collection): col.objects.unlink(c)
    arc.objects.link(c); c.hide_render = True; c.hide_viewport = True
    c['archived'] = 'T-228: הפתח לעזרה של v38 – 4×8 אמות'
    (a, b) = bbox(door); cx = (a[0] + b[0]) / 2; y0, y1, z0 = a[1], b[1], a[2]
    W, H = 2.0, 4.0
    door.data = mesh_of('moked_door_azara', (cx - W / 2, y0, z0), (cx + W / 2, y1, z0 + H), door.data.materials[0])
    door.matrix_world = Matrix.Identity(4)
    door['version'] = 'v39'; door['T'] = 'T-228'
    door['title_he'] = 'הפשפש הקטן – פתח בית המוקד לעזרה'
    door['source'] = 'מידות א,ז – ר\' יהודה: "פשפש קטן היה לו, שבו נכנסין לבלש את העזרה" (אומת מול data/texts, לילה ל)'
    door['design'] = '2×4 אמות – הנחת מודל: המידה אינה מפורשת; גובה 4 מעל גובה כהן 3.5, רוחב חצי מן הפתח לחיל'
    door['note'] = 'מידה לא מפורשת במקורות – הנחת מודל (T-228)'
    stone = D.objects['moked__m_ffffff_0.00_0.90_tex'].data.materials[0]
    lin = D.objects.get('moked_pishpash_lintel') or D.objects.new('moked_pishpash_lintel', D.meshes.new('tmp'))
    if lin.name not in sc.collection.objects: sc.collection.objects.link(lin)
    lin.data = mesh_of('moked_pishpash_lintel', (cx - W / 2 - 0.35, y0 - 0.08, z0 + H), (cx + W / 2 + 0.35, y1, z0 + H + 0.45), stone)
    lin['T'] = 'T-228'; lin['version'] = 'v39'; lin['title_he'] = 'משקוף הפשפש'; lin['design'] = 'משקוף אבן 0.45 – החלטת עיצוב, בלי מקור'
print('T-228 pishpash', [round(v, 2) for v in bbox(door)[0] + bbox(door)[1]])

# ---------- T-281 ----------
NOTE = 'סדר השערים מן המזרח/מערב אינו מפורש – הנחת מודל (בית המוקד במערב, שער המים הקרוב למזבח במזרח)'
# T-1130 (סוכן ג, תחנה 3): הייחוס שבשורת g-65 (בית אבטינס על שער המים) אומת מול data/texts – פירוש המשניות לרמב"ם מידות פרק ה;
#   תפארת ישראל (יכין) מידות א,א – והתווית שבמודל כבר הוחלפה ב-v63 (T-757). המחרוזת שכאן נשארת כלשונה: v63 מחפש אותה (assert).
GATES = {
    'g-50':  ('שער הניצוץ (בית הניצוץ)', 'צפון', 'מידות א,ה "וכמין אכסדרה היה ועלייה בנויה על גביו, שהכהנים שומרים מלמעלה והלוים מלמטה, ופתח היה לו לחיל"; מידות א,א – משמר הכהנים בבית הניצוץ (אומת)',
              'העלייה שעל גבי השער אינה בנויה – מידותיה אינן מפורשות'),
    'g-80':  ('שער הקרבן', 'צפון', 'מידות א,ה (אומת)', ''),
    'g-65':  ('שער המים', 'דרום', 'מידות א,ד; ב,ו (בו מכניסים צלוחית של מים לניסוך בחג); שקלים ו,ג (אומת)',
              'בית אבטינס – עלייה שבה פיטמו את הקטורת (יומא יט.; מידות א,א – משמר הכהנים). יש מן המפרשים שמיקמוה על שער המים – לא אומת; לא נבנתה'),
    'g-90':  ('שער הבכורות', 'דרום', 'מידות א,ד (אומת)', ''),
    'g-165': ('שער הדלק', 'דרום', 'מידות א,ד (אומת)', ''),
}
n = 0
for g, (he, side, src, extra) in GATES.items():
    for o in D.objects:
        if o.name.startswith(g + '__') and not o.hide_render:
            o['title_he'] = he; o['side'] = side; o['source'] = src; o['note'] = NOTE + ('; ' + extra if extra else '')
            o['T281'] = 'v39: תיוג בלבד – מידה ומקום לא שונו'; n += 1
print('T-281 gates labelled', n)
# ---------- T-280: חדירת עקבי הלוים והכהנים המחצצרים במדרגת הדוכן ----------
# shot_audit (סעיף 13) מצא ב-13 שוטים חדירה של 0.12–0.13 אמה: הדמויות שעל שלב 15.5 (רוחבו חצי אמה – מידות ב,ו) עמדו ב-x ‎-45.33,
# והעקב נכנס ב-0.17 לתוך הזקף שבין 15.5 ל-16 (x ‎-45.5). תיקון: הזזה של 0.2 אמה מזרחה (+x) על אותו שלב – גובה ומידה לא שונו.
moved = 0
for o in D.objects:
    if o.type == 'EMPTY' and o.name.startswith(('levi_kinor_', 'levi_nevel_', 'levi_tziltzal', 'kohen_chatzotzra_')) \
            and abs(o.location.z - 15.5) < 1e-3 and not o.get('T280_moved'):
        o.location.x += 0.2; o['T280_moved'] = 'v39: +0.2 אמה מזרחה – העקב יצא מזקף מעלת הדוכן'; moved += 1
print('T-280 duchan figures moved', moved)
bpy.ops.wm.save_mainfile(filepath=f)
print('saved', f)
