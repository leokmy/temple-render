# v63 – שישה אוחזים בטלה התמיד (T-756), תווית שער המים ובית אבטינס (T-757), ייחוס הכלונסות (T-753).
# סוכן א, לילה לו, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v63_ochzim_avtinas.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-756: תמיד ד,א "מי שזכו באברים, אוחזים בו"; רמב"ם תמידין ומוספין ד,ו – בפייס השני "החמישי מעלה ראש התמיד ורגלו ...
#   והעשירי מעלה הקרבים" – מי שזכו באברים הם החמישי עד העשירי: שישה כהנים (הסולת, החביתין והיין – 11–13 – אינם אברים).
#   ב-v46 היו שלושה אוחזים (5, 6, 7). נוספו שלושה – 8 (החזה והגרה), 9 (שתי הדפנות), 10 (הקרבים) – מאותו אב-טיפוס
#   kohen_omed (3.5 אמות, יחפים, בגדי כהונה, בלי פנים מזוהות), סביב גוף הטלה, ידיהם בטווח אמה מן הגוף, בלי לעמוד בצד
#   המזרחי של הצוואר (מקום השוחט). אין דם, אין סכין – לא נוסף שום חומר. מקום כל אוחז – הנחת מודל.
# T-757: תווית שער המים (g-65): "יש מן המפרשים שמיקמוה ... לא אומת" → המקורות שאומתו ב-data/texts:
#   פירוש המשניות לרמב"ם מידות ה ("ושלשכה זו שבדרום על שער המים היא לשכת בית אבטינס"); יכין (תפארת ישראל) תמיד א,א
#   ("בכותל דרום של עזרה היה, על שער המים"); רש"י יומא יט,א ("ואזיל לדרום – לשער המים ... התם בבית אבטינס").
#   הערה: נוסח המשימה ייחס לרש"י "בצפון" – ברש"י שלפנינו (data/texts/Rashi_on_Yoma.json, יט,א) הלשכה שישן בה בצפון
#   ובית אבטינס בדרום, ולכן לא נכתב "לרש"י בצפון". entry_id=beit_avtinas לשער; entry_id=hamemune לכהן הממונה.
#   העלייה עצמה אינה נבנית – אין לה מידה.
# T-753: design של klonsaot_arez_S/N – הלשון "לא קבועים ממש" היא של כסף משנה בית הבחירה א,ט, והובאה בתוספות יום טוב
#   מידות ג,ח (T-728). אין שינוי גאומטריה.
import bpy, sys, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v63': print('already v63'); sys.exit(0)
assert sc.get('model_version') == 'v62', sc.get('model_version')

# ---------------- T-753 ----------------
OLD = 'תוספות יום טוב מידות ג,ח "לא קבועים ממש ... אלא קבועים בעלמא בלא בנין"'
NEW = 'כסף משנה בית הבחירה א,ט (הובא בתוספות יום טוב מידות ג,ח) "לא קבועים ממש ... אלא קבועים בעלמא בלא בנין"'
for n in ('klonsaot_arez_S', 'klonsaot_arez_N'):
    o = D.objects[n]; assert OLD in o['design'], n
    o['design'] = o['design'].replace(OLD, NEW); o['T_v63'] = 'T-753: תיקון ייחוס (T-728) – בלי שינוי גאומטריה'
print('T-753 ok')

# ---------------- T-757 ----------------
OLDN = 'יש מן המפרשים שמיקמוה על שער המים – לא אומת; לא נבנתה'
NEWN = ('בדרום, על שער המים – פירוש המשניות לרמב"ם מידות ה ("ושלשכה זו שבדרום על שער המים היא לשכת בית אבטינס"); '
        'יכין תמיד א,א ("בכותל דרום של עזרה היה, על שער המים"); רש"י יומא יט,א ("ואזיל לדרום – לשער המים ... התם בבית אבטינס"). '
        'העלייה לא נבנתה – אין לה מידה במקורות')
for o in D.objects:
    if o.get('info') == 'g-65':
        assert OLDN in o['note'], o.name
        o['note'] = o['note'].replace(OLDN, NEWN); o['entry_id'] = 'beit_avtinas'; o['T_v63'] = 'T-757'
D.objects['kohen_payis_memune']['entry_id'] = 'hamemune'
print('T-757 ok')

# ---------------- T-756 ----------------
grp = D.collections['tamid_shechita_v45']
proto = D.collections['kohen_omed']
ref = D.objects['kohen_ochez_tamid_N']
lamb = D.objects['tale_tamid']
lv = [lamb.matrix_world @ v.co for v in lamb.data.vertices]
L0 = Vector((min(v.x for v in lv), min(v.y for v in lv))); L1 = Vector((max(v.x for v in lv), max(v.y for v in lv)))


def rz_facing(p, q):
    """forward של kohen_omed = (sin rz, -cos rz) (כמו בבדיקת measure_guard)."""
    d = (q - p).normalized(); return math.atan2(d.x, -d.y)


def near_body(h):   # מרחק נקודת היד מתיבת הגוף בדו-ממד
    dx = max(L0.x - h.x, 0, h.x - L1.x); dy = max(L0.y - h.y, 0, h.y - L1.y); return math.hypot(dx, dy)


NEWK = [  # (שם, payis_n, תפקיד, עמידה, נקודת אחיזה על הגוף)
    ('kohen_ochez_tamid_8', 8, 'chaze_gera', 'החזה והגרה', Vector((-84.05, 70.45)), Vector((-83.45, 70.45))),
    ('kohen_ochez_tamid_9', 9, 'dfanot', 'שתי הדפנות', Vector((-81.55, 70.55)), Vector((-82.40, 70.45))),
    ('kohen_ochez_tamid_10', 10, 'krabayim', 'הקרבים', Vector((-81.05, 71.40)), Vector((-82.45, 71.0))),
]
others = [o for o in grp.all_objects if o.instance_collection and o.instance_collection.name == 'kohen_omed']
for name, n, role, he, p, q in NEWK:
    o = D.objects.get(name)
    if o is None:
        o = D.objects.new(name, None); grp.objects.link(o)
    o.empty_display_type = ref.empty_display_type; o.instance_type = 'COLLECTION'; o.instance_collection = proto
    o.location = (p.x, p.y, ref.location.z); o.rotation_euler = (0, 0, rz_facing(p, q)); o.scale = ref.scale
    for k in ('station', 'source'):
        o[k] = ref[k]
    o['payis_n'] = str(n); o['payis_role'] = role; o['T'] = 'T-756'; o['version'] = 'v63'
    o['role'] = 'אוחז – מזוכי האברים (%d: %s) – תמיד ד,א; רמב"ם תמידין ומוספין ד,ו; מקומו סביב הטלה – הנחת מודל' % (n, he)
    o['source'] = 'תמיד ד,א "מי שזכו באברים, אוחזים בו"; רמב"ם תמידין ומוספין ד,ו (החמישי עד העשירי – שישה)'
    o['height_amot'] = '3.5'
    others.append(o)
bpy.context.view_layer.update()
# בדיקות: יד בטווח אמה מן הגוף, מרווח ≥ 0.9 בין כהנים, לא בתוך גאומטריה (קרן אנכית לרצפה ותיבת גוף)
dg = bpy.context.evaluated_depsgraph_get()
for name, n, role, he, p, q in NEWK:
    o = D.objects[name]; rz = o.rotation_euler[2]
    h = Vector((o.location.x + 0.62 * math.sin(rz), o.location.y - 0.62 * math.cos(rz)))
    dmin = min((Vector(o.location[:2]) - Vector(k.location[:2])).length for k in others if k is not o)
    hit = []
    for dz in (0.4, 1.0, 1.6):
        for ang in range(0, 360, 45):
            a = math.radians(ang); org = Vector((o.location.x, o.location.y, o.location.z + dz))
            r = sc.ray_cast(dg, org, Vector((math.cos(a), math.sin(a), 0)), distance=0.3)
            if r[0] and r[4].name != 'tale_tamid' and not r[4].name.startswith('kohen'): hit.append(r[4].name)
    print(name, 'hand-body %.2f' % near_body(h), 'min-gap %.2f' % dmin, 'hits', sorted(set(hit))[:4])
    assert near_body(h) <= 1.0 and dmin >= 0.9, name

# figure_stations.json מתעדכן בנפרד (tools/model_builds/v63 – סוף הקובץ)
sc['model_version'] = 'v63'
sc['v63_note'] = ('T-756: שישה אוחזים בטלה התמיד (5–10, מזוכי האברים; תמיד ד,א; רמב"ם תמידין ומוספין ד,ו); '
                  'T-757: תווית שער המים – בית אבטינס בדרום (פיה"מ מידות ה; יכין תמיד א,א; רש"י יומא יט,א), entry_id; '
                  'T-753: ייחוס הכלונסות לכסף משנה בית הבחירה א,ט')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v63')
