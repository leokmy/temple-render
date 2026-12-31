# v339 – סבב הענן 31.12.2026 17:35. מראה בלבד: שום קודקוד, שום עצם ושום מידה לא שונו; רק החלפת חומר בעצם אחד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v339_gazit_nikanor_ashlar.py work/model.blend [--test] [--out X.blend]
#
# ממצא (TP28t ו-TP29t, ריצה 52949362772): הכותל הגבוה שמעבר לכותל המערבי של לשכת המצורעים חלק בחלקו העליון –
#   בלי נדבכים ובלי שוליים מסותתים, נקרא כבטון, לעומת הכותל הצפוני (en__, v145) שלידו שבו האבנים ניכרות.
#   הסיבה (הטלת קרניים מ-(‎-1,93,9.2)): הפאה המזרחית של nikanor__m_ffffff_0.00_0.90_tex (x=‎-28) נשארה בחומר
#   limestone_ashlar – הגיוון לכל אבן של v127 בלבד, בלי המסגרת והמישק של v145–v147.
# התיקון: כל פאות העצם (30) עוברות לחומר הקיים v145_gazit_ezrot – אותו חומר של כותלי העזרה ועזרת הנשים (רשת v126 בקואורדינטות
#   עולם, אבן 2.25 אמות, שוליים מסותתים, מישק). limestone_ashlar עצמו ושאר עצמיו לא השתנו.
# מקור לבנייה באבני גזית: מידות א,א ואילך; רמב"ם בית הבחירה א,ח ("ומסתתין אותן מבחוץ"). צורת הסיתות – מראה בלבד.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v339test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v339' and not test: print('already v339'); sys.exit(0)
assert sc.get('model_version') == 'v338', sc.get('model_version')
ob = D.objects['nikanor__m_ffffff_0.00_0.90_tex']
src, dst = D.materials['limestone_ashlar'], D.materials['v145_gazit_ezrot']
assert ob.type == 'MESH' and len(ob.data.polygons) == 30, len(ob.data.polygons)
assert ob.data.users == 1
def snap():
    return {o.name: tuple(round(c, 5) for r in o.matrix_world for c in r) for o in D.objects}
v0 = tuple(round(c, 5) for v in ob.data.vertices for c in v.co); s0 = snap()
n_src = src.users
for s in ob.material_slots:
    assert s.material == src, s.material
    s.material = dst
assert snap() == s0, 'עצם זז'
assert tuple(round(c, 5) for v in ob.data.vertices for c in v.co) == v0, 'קודקוד זז'
dst['v339'] = 'גם nikanor__m_ffffff (הפאה המזרחית הגבוהה שמעל לשכת המצורעים נראתה חלקה ב-TP28t/TP29t); מראה בלבד'
if not test: sc['model_version'] = 'v339'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v339 OK ->', outp, 'limestone_ashlar users', n_src, '->', src.users)
