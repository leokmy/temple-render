# v35 – עיכוב הבודק ההלכתי (8.12 לילה): ראש הכבש חדר 0.303 אמה לגוף המזבח העליון.
# המזבח העליון (אחרי כניסת הסובב 5 טפחים, M128) מתחיל ב-y=21.667; קצה הכבש הצפוני היה ב-y=21.97.
# "ואויר מעט היה מפסיק בין הכבש למזבח" (רמב"ם בית הבחירה ב,יג–יד; זבחים סב:).
# הכרעה: קצה הכבש הצפוני ב-21.637 – אורך 31.637 = 30 על הארץ (M035) + 10 טפחים מעל היסוד והסובב (1.667) פחות חוט השערה (0.03).
# רוחב 16, גובה 9 פחות שישית (ראש הכבש = ראש המזבח) – לא שונו. שום מידה אחרת לא שונתה.
# הכהנים שעל הכבש (empties) – מוגבהים לפי השיפוע החדש (שינוי של 0.02–0.06), כדי שכפות רגליהם לא ישקעו בכבש.
# לא מוחקים: עותק של הכבש הקודם בקולקציה מוסתרת archive_v34.
import bpy, sys
from mathutils import Vector
SRC = '/home/claude/temple-render/work/model.blend'; DST = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
arch = bpy.data.collections.new('archive_v34'); bpy.context.scene.collection.children.link(arch)
arch.hide_render = True; arch.hide_viewport = True
k = bpy.data.objects['kevesh__m_ffffff_0.00_1.00_tex']
c = k.copy(); c.data = k.data.copy()
for col in list(c.users_collection): col.objects.unlink(c)
arch.objects.link(c); c.name = 'archv34_kevesh__m_ffffff_0.00_1.00_tex'; c.hide_render = True
mw = k.matrix_world; inv = mw.inverted()
OLD, NEW = 21.97, 21.637; Y0 = -10.0; Z0 = 16.0; H = 9 - 1 / 6.0
n = 0
for v in k.data.vertices:
    w = mw @ v.co
    if abs(w.y - OLD) < 1e-3: w.y = NEW; v.co = inv @ w; n += 1
k.data.update(); assert n > 0, n; print("kevesh north vertices moved", n)
k['fix_v35'] = 'קצה צפוני 21.637: אויר מעט מפסיק בין הכבש למזבח (רמב"ם בית הבחירה ב,יג–יד; זבחים סב:); אורך 31.637 (M034)'
for nm in ('kohen_06_kevesh_up_east', 'kohen_07_kevesh_up_east', 'kohen_08_kevesh_down_west'):
    o = bpy.data.objects[nm]; y = o.location.y
    zo = Z0 + H * (y - Y0) / (OLD - Y0); zn = Z0 + H * (y - Y0) / (NEW - Y0)
    assert abs(o.location.z - zo) < 0.01, (nm, o.location.z, zo)
    o.location.z = zn; o['fix_v35'] = 'על שיפוע הכבש המקוצר (%.3f→%.3f)' % (zo, zn)
    print(nm, round(zo, 3), '->', round(zn, 3))
bpy.ops.wm.save_as_mainfile(filepath=DST, compress=False)
print('BUILT', DST)
