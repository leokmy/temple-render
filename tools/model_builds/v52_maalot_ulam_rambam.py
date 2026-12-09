# v52 – מעלות האולם כרמב"ם (T-520). סוכן א, לילה כה, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v52_maalot_ulam_rambam.py work/model.blend   (שומר את הקובץ במקומו)
#
# מקור: רמב"ם בית הבחירה ו,ד – "ובין האולם ולמזבח בשוה. ועולה משם לאולם בשתים עשרה מעלות. רום כל מעלה חצי אמה ושלחה
#   חצי אמה"; ה,יב – "בין האולם ולמזבח שתים ועשרים"; פירוש המשניות מידות ב,ג וג,ו ("אמה ורובד" – בכותל האולם); כסף משנה ו,ד
#   ("גירסת רבינו"). ההכרעה: data/decision_t500.md (במחלוקת – הרמב"ם).
# מה השתנה: האובייקט maalotUlam__m_ffffff_0.00_0.70_tex – עד v51 עומק 21 (מעלות של אמה ורובדים 3,3,3,4 – פירוש המודל למשנה
#   מידות ג,ו כנוסח ברטנורא). מעתה 12 מעלות, רום חצי אמה ושלח חצי אמה כל אחת: x ‎-109 (פני האולם) עד ‎-103 – עומק 6 (M039),
#   בלי רובדים; הגובה הכולל 6 (M040, 16→22) ותחילת המעלות על רצפת עזרת כהנים (M041) – לא השתנו. בין המעלה התחתונה ליסוד
#   המזבח (x ‎-87) – רצפה ישרה 16 אמה (22 − 6; M144 החדשה, מן החשבון). רצפת עזרת כהנים שמתחת (z 16) כבר שלמה – לא נגעו בה.
#   לרשת החדשה אין פאה תחתונה (כמו שאין צורך – היא יושבת על הרצפה; כך אין משטחים מתלכדים). החומר והמרקם (לפי מיקום) – אותם.
# הדמויות שעמדו על המעלות הישנות (kohen_01..05) הועברו למעלות החדשות באותו y (01/03 – המעלה ה-10, z 21; 02 "נכנס" –
#   המעלה ה-11, z 21.5; 04 – המעלה ה-6, z 19; 05 – המעלה ה-3, z 17.5); כף הרגל כולה על המדרך. אף מידה אחרת לא שונתה.
# ארכיון: archive_v51/archv51_maalotUlam__m_ffffff_0.00_0.70_tex (דעת המשנה כנוסח ברטנורא/פירוש המודל – 21 אמה).
import bpy, bmesh, sys
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v52': print('already v52'); sys.exit(0)
assert sc.get('model_version') == 'v51', sc.get('model_version')

arc = D.collections.get('archive_v51') or D.collections.new('archive_v51')
if arc.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(arc)
arc.hide_render = True; arc.hide_viewport = True
arc['note'] = 'v52 (T-520): מעלות האולם כפירוש המודל למשנה (אמה ורובדים, 21) – עברו לשיטת הרמב"ם (חצי אמה, 6)'

def archive(o, why):
    c = o.copy()
    if o.data is not None: c.data = o.data.copy()
    c.name = 'archv51_' + o.name
    for col in list(c.users_collection): col.objects.unlink(c)
    arc.objects.link(c); c.hide_render = True; c.hide_viewport = True; c['archived'] = why
    return c

o = D.objects['maalotUlam__m_ffffff_0.00_0.70_tex']
archive(o, 'v52 (T-520): 12 מעלות של אמה עם רובדים 3,3,3,4 (עומק 21) – דעת המשנה כנוסח ברטנורא; הוחלף ברמב"ם ו,ד')

X_ULAM, Z0, N, SH, RISE, Y0, Y1 = -109.0, 16.0, 12, 0.5, 0.5, 15.0, 75.0
X_E = X_ULAM + N * SH                     # ‎-103
prof = [(X_E, Z0)]                         # פרופיל ממזרח למערב
for k in range(1, N + 1):
    xr = X_E - SH * (k - 1); z = Z0 + RISE * k
    prof.append((xr, z)); prof.append((xr - SH, z))
prof.append((X_ULAM, Z0))
# הנקודה האחרונה של המעלה ה-12 היא (‎-109, 22); אחריה יורדים בפני האולם ל-16
inv = o.matrix_world.inverted()
bm = bmesh.new()
vs0 = [bm.verts.new(inv @ Vector((x, Y0, z))) for x, z in prof]
vs1 = [bm.verts.new(inv @ Vector((x, Y1, z))) for x, z in prof]
n = len(prof)
# צדדים (פני דרום/צפון): עמודה מלבנית מתחת לכל מדרך – לא n-gon קעור אחד (Cycles פירק אותו למשולשים שגויים: כתם שחור, ריצה 48333209426)
for vs, yy, flip in ((vs0, Y0, True), (vs1, Y1, False)):
    for k in range(1, N + 1):
        a, b = vs[2 * k - 1], vs[2 * k]                  # שתי פינות המדרך k (מזרח, מערב)
        xa = prof[2 * k - 1][0]; xb = prof[2 * k][0]
        ba = vs[0] if k == 1 else bm.verts.new(inv @ Vector((xa, yy, Z0)))
        bb_ = vs[-1] if k == N else bm.verts.new(inv @ Vector((xb, yy, Z0)))
        q = (ba, a, b, bb_)
        bm.faces.new(q[::-1] if flip else q)
for i in range(n - 1):                                 # מדרכים, זקפים ופני מערב – בלי פאה תחתונה
    bm.faces.new((vs0[i], vs0[i + 1], vs1[i + 1], vs1[i]))
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = o.data
bm.to_mesh(me); bm.free(); me.update()
for p in me.polygons: p.use_smooth = False

# הכיוון: הזקפים פונים מזרחה (+x) והמדרכים למעלה – וידוא
mw = o.matrix_world
up = sum(1 for p in me.polygons if (mw.to_3x3() @ p.normal).z > 0.9)
east = sum(1 for p in me.polygons if (mw.to_3x3() @ p.normal).x > 0.9)
assert up == N and east == N, (up, east)

# הדמויות שעמדו על המעלות הישנות – למעלות החדשות, באותו גובה
def step_x(k):   # מרכז המדרך של מעלה k (1..12); ראש המדרך z = 16 + 0.5k
    return X_E - SH * (k - 1) - SH / 2
# כף הרגל של הדמות: מ-0.42 לפנים עד 0.08 לאחור מן המוצא – המוצא מוזז 0.17 לאחור ממרכז המדרך (לפי כיוון הפנים)
import math
# (measure_guard "no kohen inside ulam/heichal": מוצא הדמות מזרחית ל-‎-108.4 – לכן לא על המעלה ה-12 הצרה שליד הפתח)
moves = {'kohen_01_ulam_front': (step_x(10), 21.0), 'kohen_03_ulam_front': (step_x(10), 21.0),
         'kohen_02_ulam_front_entering': (step_x(11), 21.5),
         'kohen_04_ulam_steps': (step_x(6), 19.0), 'kohen_05_ulam_steps': (step_x(3), 17.5)}
for nm, (x, z) in moves.items():
    e = D.objects[nm]; old = tuple(e.location)
    x = x - 0.17 * math.sin(e.rotation_euler.z)
    if nm == 'kohen_03_ulam_front': x += 0.11     # עומד באלכסון (106.7°) – שולי הכתונת נגעו בזקף שמאחוריו (shot_audit)
    e['v51_location'] = old
    e.location.x = x; e.location.z = z
    print('moved', nm, [round(t, 2) for t in old], '->', [round(t, 2) for t in e.location])

sc['model_version'] = 'v52'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
print('saved v52', f)
