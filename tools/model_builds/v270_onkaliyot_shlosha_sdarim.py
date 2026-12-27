# v270 – סבב הענן 27.12.2026 23:35. מראה בלבד: שום מידה שב-measure_guard לא שונתה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v270_onkaliyot_shlosha_sdarim.py work/model.blend [--test] [--out X.blend]
#
# ממצא 106: "ואנקליות של ברזל היו קבועין בהם, ושלשה סדרים היו לכל אחד ואחד, שבהם תולין ומפשיטין" (מידות ג,ה).
#   בדגם (nanasim__m_444444_0.60_0.50_) היו 16 מוטות ישרים אנכיים באורך 0.7, תלויים בשורה אחת מתחת לעצים – בלי וו ובלי "שלשה סדרים".
#   הרמב"ם (פיה"מ תמיד ג,ה): "ואונקליות של ברזל – מזלג של ברזל"; את "שלשה סדרים" אינו מפרש.
#   הדגם הולך כראבי"ה (תוספות יום טוב מידות ג,ה; תפארת ישראל, יכין תמיד ג ומידות ג: "מסתבר כראבי"ה"):
#   "בג' הצדדין קבועים האונקליות, למזרח לצפון ולדרום, אבל לא לצד מערב, שלא יהפכו המפשיטים אחוריהן לקדש הקדשים".
#   ההסבר הזה מתיישב עם עץ עגול כרמב"ם (v269). דעות אחרות: ברטנורא – שלוש שורות "זו למעלה מזו... לתלות בהמה גדולה או קטנה" (החלוקה לפר, איל וכבש – מלאכת שלמה מידות ג,ה);
#   הראב"ד (מלאכת שלמה תמיד ג,ה) – רביעית רחבה שמחזקת שלוש שורות.
#   שיעור הבליטה: "והשפתים טפח אחד" (יחזקאל מ,מג), ת"י "ועונקלין נפקין פשך חד" (רש"י שם); וכן הרא"ש לגירסה "ושלשה טפחים לכל אחד":
#   "טפח היה בולט מן העץ ושני טפחים מן האונקלי היה שקוע בתוך העץ" (מלאכת שלמה תמיד ג,ה) – נאמר על גירסה אחרת, לא על "שלשה סדרים".
#   צורת הוו (וו בודד, ולא "מזלג" כלשון הרמב"ם) – הנחת מודל; ברטנורא בתמיד: "כעין ווים".
#   מזרח = +x (ההיכל במערב, x שלילי), צפון = +y.
#   התיקון: בכל עץ – ארבעה ווים בצפון, ארבעה בדרום ואחד בקצה המזרחי; כל וו בולט טפח (1/6 אמה) מפני העץ, ובקצהו חוד עולה.
#   מספר הווים, מקומם לאורך העץ, עובי הברזל וגובה החוד – הנחת מודל חזותית, אין להם שיעור במקורות.
#   הננסים והעצים (nanasim__m_ffffff_0.00_0.70_tex, nanasim__m_ffffff_0.00_0.80_tex) לא זזו (assert).
import bpy, sys
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v270' and not test: print('already v270'); sys.exit(0)
assert sc.get('model_version') == 'v269', sc.get('model_version')

def snap(n):
    o = D.objects[n]; return [tuple(o.matrix_world @ v.co) for v in o.data.vertices]
keep = {n: snap(n) for n in ('nanasim__m_ffffff_0.00_0.70_tex', 'nanasim__m_ffffff_0.00_0.80_tex')}

# העצים (v269): שמונה גלילים, ציר x, r 0.2
logs = D.objects['nanasim__m_ffffff_0.00_0.80_tex']
LW = [logs.matrix_world @ v.co for v in logs.data.vertices]
ymin, ymax = min(v.y for v in LW), max(v.y for v in LW); zmin, zmax = min(v.z for v in LW), max(v.z for v in LW)
r = (zmax - zmin) / 2; yc = (ymin + ymax) / 2; zc = (zmin + zmax) / 2
assert abs(r - 0.2) < 1e-3
xs = sorted({round(v.x, 3) for v in LW})
# קצות העצים: הקודקודים רק בשני קצות כל גליל
spans = list(zip(xs[0::2], xs[1::2]))
assert len(spans) == 8 and all(abs(e - s - 3.2) < 1e-3 for s, e in spans), spans

ob = D.objects['nanasim__m_444444_0.60_0.50_']
assert ob.data.users == 1 and [s.material.name for s in ob.material_slots] == ['iron']
inv = ob.matrix_world.inverted()

TEFACH = 1 / 6          # אמה = 6 טפחים
EMBED = 0.012           # "ושני טפחים ... שקוע בתוך העץ" – החלק השקוע אינו נראה ואינו נבנה (shot_audit אוסר חדירה של 0.02 ומעלה)
ROD = 0.022             # עובי הברזל – הנחה
TIP = 0.09              # גובה החוד העולה – הנחה
OFFS = (-1.25, -0.55, 0.55, 1.25)   # לאורך העץ, מחוץ לראש הננס (רוחב 0.7) – הנחה

cu = D.curves.new('onkaliyot_v270_tmp', 'CURVE'); cu.dimensions = '3D'
cu.bevel_depth = ROD; cu.bevel_resolution = 2; cu.use_fill_caps = True; cu.resolution_u = 6

def hook(c, d):
    up = Vector((0, 0, 1))
    out = r + TEFACH
    pts = [c + d * (r - EMBED), c + d * (out - 0.035), c + d * out + up * 0.03, c + d * out + up * TIP]
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        l = inv @ q; p.co = (l.x, l.y, l.z, 1)
    return pts

n = 0; reach = []
for s, e in spans:
    xc = (s + e) / 2
    for side in (1, -1):                       # צפון ודרום
        for o in OFFS:
            reach += hook(Vector((xc + o, yc, zc)), Vector((0, side, 0))); n += 1
    reach += hook(Vector((e - r, yc, zc)), Vector((1, 0, 0))); n += 1   # מזרח; במערב אין
assert n == 72

tmp = D.objects.new('onkaliyot_v270_tmp', cu); sc.collection.objects.link(tmp); tmp.matrix_world = ob.matrix_world
dg = bpy.context.evaluated_depsgraph_get()
me_new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
D.objects.remove(tmp); D.curves.remove(cu)
old = ob.data; ob.data = me_new; me_new.name = old.name + '_v270'
me_new.materials.clear(); me_new.materials.append(D.materials['iron'])
for p in me_new.polygons: p.use_smooth = True
W = [ob.matrix_world @ v.co for v in me_new.vertices]
# לא למערב: אין וו שבולט מערבה מקצה העץ
for s, e in spans:
    assert not any(v.x < s - 1e-3 for v in W if s - 0.5 < v.x < e + 0.5)
assert max(v.x for v in W) <= spans[-1][1] + TEFACH + ROD + 1e-3
assert max(abs(v.y - yc) for v in W) <= r + TEFACH + ROD + 1e-3
ob['v270'] = 'ממצא 106: שלשה סדרים של אונקליות (מידות ג,ה) כראבי"ה – מזרח, צפון ודרום, לא מערב; בולטים טפח (הרא"ש); מראה בלבד'
old.use_fake_user = False
for k, v in keep.items(): assert snap(k) == v, k

if not test:
    sc['model_version'] = 'v270'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v270 ok', outp, n, len(me_new.polygons))
