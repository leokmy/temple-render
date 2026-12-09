# v47 – T-346: פני אב-הטיפוס של הכהן – גוש חלק, בלי אף, גבות, פה ושקעי עיניים. סוכן א, לילה יד, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v47_pnim_chalakim.py work/model.blend   (שומר את הקובץ במקומו)
# מקור: החלטת מיכאל – "בלי פנים מזוהות"; ביקורת הבודק ההלכתי (queue/new_tasks_9-12_night12_checker.md, T-346): בתקריבים נראו
#   פנים מפוסלים מלאים. הרף: גוש חלק עם שתי נקודות עיניים לכל היותר.
# מה נעשה: בכל רשתות הגוף של אבות-הטיפוס kohen_*/levi_* (body_kohen_A.001/.003, body_kohen_B.001–.004 – אותה רשת בסיס) –
#   קודקודי הפנים (FACE_Z0<z<FACE_Z1, בחצי הקדמי y<FACE_Y0) מוטלים אל פני ביצה חלקה בגודל הראש, במשקל שעולה בהדרגה מן הצוואר
#   והשיער (בלי תפר); גם קודקודי חלל הפה והאף נסגרים. (ניסיון ראשון – החלקה לפלסית – השאיר חלל פה כהה; נדחה.)
#   עצמי העיניים (eye_l/eye_r) נשארים בקובץ אבל בתוך הביצה – אינם נראים.
#   הגובה 3.5 אמות לא משתנה (measure_guard). ארכיון: עותק כל רשת קודמת – <שם>_v46_face באוסף archive_v46 (מוסתר).
import bpy, bmesh, sys, math
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v47': print('already v47'); sys.exit(0)
ITER, FACE_Z0, FACE_Z1, FACE_Y0 = 40, 2.88, 3.26, -0.06

MESHES = sorted({o.data.name for c in D.collections if c.name.startswith(('kohen_', 'levi_')) for o in c.all_objects
                 if o.type == 'MESH' and o.name.startswith('body_')})
arc = D.collections.get('archive_v46') or D.collections.new('archive_v46'); arc.hide_render = True; arc.hide_viewport = True
if arc.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(arc)
def smooth_face(me):
    if not D.objects.get(me.name + '_v46_face'):
        ob = D.objects.new(me.name + '_v46_face', me.copy()); arc.objects.link(ob)
        ob['note'] = 'v46: רשת הגוף עם הפנים המפוסלים – לפני ההחלקה של T-346'

    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    # הראש של אב-הטיפוס (נמדד מן הרשת): x ±0.17, y ‎-0.34..0.086 (הפנים ל-‎-y), z 2.88–3.30 → ביצה חלקה במרכז (0, ‎-0.12, 3.09)
    C = Vector((0.0, -0.12, 3.09)); R = Vector((0.165, 0.19, 0.21))
    def w_of(v):
        z, y = v.co.z, v.co.y
        if z < FACE_Z0 or z > FACE_Z1 or y > FACE_Y0: return 0.0
        return max(0.0, min(1.0, (z - FACE_Z0) / 0.07, (FACE_Z1 - z) / 0.05, (FACE_Y0 - y) / 0.06))
    face = [(v, w_of(v)) for v in bm.verts]; face = [(v, w) for v, w in face if w > 0]
    for v, w in face:
        d = v.co - C
        if d.length < 1e-6: continue
        t = 1.0 / math.sqrt((d.x / R.x) ** 2 + (d.y / R.y) ** 2 + (d.z / R.z) ** 2)
        v.co = v.co.lerp(C + d * t, w)          # אל פני הביצה – גם קודקודי חלל הפה והאף (נסגרים)
    for _ in range(ITER // 4):                   # החלקה קלה של התפר
        new = {}
        for v, w in face:
            nb = [e.other_vert(v).co for e in v.link_edges]
            if nb: new[v.index] = v.co.lerp(sum(nb, Vector()) / len(nb), 0.3 * w * (1 - w) * 4)
        for v, w in face:
            if v.index in new: v.co = new[v.index]
    # עצמי העיניים נשארים במקומם – בתוך הביצה, ולכן אינם נראים (פחות מ"שתי נקודות" – בתוך הרף)
    bm.to_mesh(me); bm.free(); me.update()

    return len(face)
N = {}
for mn in MESHES: N[mn] = smooth_face(D.meshes[mn])
print('FACE', N, 'verts onto a smooth ovoid')
sc['face_smooth'] = {'T': 'T-346', 'meshes': list(N), 'iter': ITER, 'z': (FACE_Z0, FACE_Z1), 'y_max': FACE_Y0}
sc['model_version'] = 'v47'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
print('saved v47', f)
