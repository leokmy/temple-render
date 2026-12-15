# v103 – סבב הענן, 16.12.2026 00:35. מראה בלבד; שום קודקוד לא זז – רק כיוון הנורמל של שתי פאות.
# שימוש: python3 -I tools/model_builds/v103_bayit_pea_darom.py work/model.blend   (שומר את הקובץ במקומו)
# ממצא 16 (TP21c: פאה שחורה מתחת לפינה הדרומית-מזרחית של הבית): בעצם bayit__m_ffffff_0.00_0.60_tex, גוש היסוד של הבית
#   (x ‎-209..-109, y 10..80, z 16–22: רום 6 אמות מעל עזרת הכהנים, 12 מעלות של חצי אמה – מידות ג,ו) – הפאה הדרומית
#   (y=10, שני משולשים) פנתה פנימה (+y), בעוד הצפונית (y=80) פונה החוצה כראוי. נורמל הפוך עם צומת Bump בחומר נותן
#   הצללה שחורה ב-Cycles. הפאות זוהו לפי מיקום וכיוון (לא לפי אינדקס בלבד) והפוכו; המידות לא שונו.
import bpy, sys, bmesh
from mathutils import Vector
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v103': print('already v103'); sys.exit(0)
assert sc.get('model_version') == 'v102', sc.get('model_version')
o = bpy.data.objects['bayit__m_ffffff_0.00_0.60_tex']; mw = o.matrix_world; R = mw.to_3x3()
me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
hit = []
for fc in bm.faces:
    vs = [mw @ v.co for v in fc.verts]
    n = (R @ fc.normal).normalized()
    if all(abs(v.y - 10.0) < 1e-3 for v in vs) and all(15.99 <= v.z <= 22.01 for v in vs) and n.y > 0.99:
        hit.append(fc)
assert len(hit) == 2, len(hit)
area = sum(fc.calc_area() for fc in hit)
for fc in hit: fc.normal_flip()
bm.to_mesh(me); bm.free(); me.update()
print('flipped', len(hit), 'area', round(area, 1))
sc['model_version'] = 'v103'
bpy.ops.wm.save_mainfile(filepath=f)
print('saved v103')
