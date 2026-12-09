# v55 – T-611 (הבודק ההלכתי, לילה כח): בגדי הקודש של הישנים בבית המוקד "כנגד ראשיהם", לא תחתיהם. סוכן א, לילה כח, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v55_begadim_keneged.py work/model.blend   (שומר את הקובץ במקומו)
#
# ב-v54 (T-560) בגדי הפשתן המקופלים הונחו תחת ראש הישנים, כלשון המשנה (תמיד א,א "ומניחים אותן תחת ראשיהן"). אבל הגמרא (תמיד
# כז,א) מסיקה "אימא: נגד ראשיהם" – שאם תחת ראשיהם, היה בזה איסור כלאים (אבנט של כלאים), והרמב"ם פוסק: "מקפלין אותן ומניחין
# אותן כנגד ראשיהן ולובשין בגדי עצמן וישנים על הארץ" (בית הבחירה ח,ו). לכן:
#   - yashen_perach_N_begadim – מוזז אל הרצפה, ליד הראש (בצד, מחוץ לכסת), מרווח גלוי בין הבגדים לראש; קטן יותר (0.5×0.45×0.2).
#   - yashen_zaken_N_begadim – על הרובד, מעבר לקצה הכסת בצד הראש.
#   - yashen_*_rosh – יורד אל הכסת (הראש נח על הכסת ולא על הבגדים).
# העותקים הקודמים – בארכיון archive_v54. שום מידה ב-data/measures.json לא שונתה.
import bpy, sys
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v55': print('already v55'); sys.exit(0)
assert sc.get('model_version') == 'v54', sc.get('model_version')

arc = D.collections.get('archive_v54') or D.collections.new('archive_v54')
if arc.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(arc)
arc.hide_render = True; arc.hide_viewport = True
arc['note'] = 'v55 (T-611): בגדי הקודש תחת ראשי הישנים – לפני התיקון "כנגד ראשיהם" (תמיד כז,א; רמב"ם בית הבחירה ח,ו)'
SRC = 'תמיד כז,א "אימא: נגד ראשיהם" (כלאים); רמב"ם בית הבחירה ח,ו "מקפלין אותן ומניחין אותן כנגד ראשיהן"'


def archive(o):
    c = o.copy(); c.data = o.data.copy(); c.name = 'archv54_' + o.name
    for col in list(c.users_collection): col.objects.unlink(c)
    arc.objects.link(c); c.hide_render = True; c.hide_viewport = True


def bbox(o):
    ws = [o.matrix_world @ v.co for v in o.data.vertices]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def refit(o, c, s):
    """מעביר את התיבה (8 קודקודים) למרכז c ולגודל s."""
    mn, mx = bbox(o); oc = (mn + mx) / 2; os_ = mx - mn
    for v in o.data.vertices:
        p = v.co - oc
        v.co = Vector((c[0] + p.x / os_.x * s[0], c[1] + p.y / os_.y * s[1], c[2] + p.z / os_.z * s[2]))
    o.data.update()


names = sorted({o.name.rsplit('_', 1)[0] for o in D.objects if o.name.startswith('yashen_') and o.name.endswith('_kesat')})
for base in names:
    kes = D.objects[base + '_kesat']; beg = D.objects[base + '_begadim']; rosh = D.objects[base + '_rosh']
    archive(beg); archive(rosh)
    kmn, kmx = bbox(kes); rmn, rmx = bbox(rosh); rc = (rmn + rmx) / 2
    top = kmx.z
    # הראש יורד אל הכסת
    dz = top - rmn.z
    for v in rosh.data.vertices: v.co.z += dz
    rosh.data.update()
    if kes.get('kind') == 'perach':        # שוכב לאורך y, הראש בדרום – הבגדים על הרצפה בצד הראש (מזרחה), מחוץ לכסת
        c = (kmx.x + 0.05 + 0.25, rc.y, kmn.z + 0.1); s = (0.5, 0.45, 0.2)
    else:                                   # זקן על הרובד, לאורך x, הראש במערב – הבגדים מעבר לקצה הכסת
        c = (kmn.x - 0.05 - 0.25, rc.y, kmn.z + 0.1); s = (0.5, 0.45, 0.2)
    refit(beg, c, s)
    for o in (beg, rosh):
        o['version'] = 'v55'; o['T_v55'] = 'T-611'; o['source_v55'] = SRC
    beg['place'] = 'כנגד הראש – לא תחתיו'

sc['model_version'] = 'v55'
sc['v54_note'] = ('T-560: moked_yeshenim_v54 – 6 פרחי כהונה על הרצפה ו-2 זקנים על moked_rovdin, מכוסים בכסות עצמן, '
                  'בגדי הקודש מקופלים כנגד ראשיהם (תוקן ב-v55; תמיד כז,א; רמב"ם בית הבחירה ח,ו); T-561: L_moked_medura 300, נפח moked_medura_haze')
sc['v55_note'] = 'T-611: בגדי הקודש של הישנים כנגד ראשיהם, לא תחתיהם; הראש על הכסת (' + SRC + ')'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v55', len(names))
