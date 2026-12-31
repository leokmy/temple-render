# v340 – סבב הענן 31.12.2026 18:35. מראה בלבד: שום קודקוד, שום עצם ושום מידה לא שונו; רק חומר של 8 פאות בעצם אחד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v340_gazit_azara_shulayim.py work/model.blend [--test] [--out X.blend]
#
# ממצא (TP28u/TP29u, ריצה 52993147300, סבב 31.12 17:35): בתחתית הכותל הגבוה שמעבר לכותל המערבי של לשכת המצורעים (z<11)
#   נשארה רצועה חלקה בלי נדבכים, מתחת לגזית של v339.
#   הסיבה: הפאות האנכיות של משטח העזרה azara__m_ffffff_0.00_0.70_tex (שפתו המזרחית x=‎-28 והמערבית x=‎-225, z 6–13.5)
#   בחומר limestone_warm – חלק, בלי המסגרת והמישק של v145–v147. 8 פאות מתוך 26; 18 פאות הרצפה (azara_pavement_slabs) לא נגעו.
# התיקון: 8 הפאות האנכיות (נורמל אופקי) עוברות לחומר הקיים v145_gazit_ezrot (רשת בקואורדינטות עולם, כך שהנדבכים ממשיכים
#   את אלה של v339 שמעליהם). limestone_warm עצמו ושאר עצמיו לא השתנו.
# מקור לבנייה באבני גזית: מידות א,א ואילך; רמב"ם בית הבחירה א,ח. צורת הסיתות – מראה בלבד.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v340test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v340' and not test: print('already v340'); sys.exit(0)
assert sc.get('model_version') == 'v339', sc.get('model_version')
ob = D.objects['azara__m_ffffff_0.00_0.70_tex']; me = ob.data
src, dst = D.materials['limestone_warm'], D.materials['v145_gazit_ezrot']
assert ob.type == 'MESH' and len(me.polygons) == 26 and me.users == 1, (len(me.polygons), me.users)
def snap():
    return {o.name: tuple(round(c, 5) for r in o.matrix_world for c in r) for o in D.objects}
v0 = tuple(round(c, 5) for v in me.vertices for c in v.co); s0 = snap()
si = [i for i, s in enumerate(ob.material_slots) if s.material == src]; assert len(si) == 1
faces = [p for p in me.polygons if p.material_index == si[0]]
assert len(faces) == 8 and all(abs(p.normal.z) < 1e-3 for p in faces), len(faces)
me.materials.append(dst); di = len(me.materials) - 1
for p in faces: p.material_index = di
assert snap() == s0, 'עצם זז'
assert tuple(round(c, 5) for v in me.vertices for c in v.co) == v0, 'קודקוד זז'
dst['v340'] = 'גם 8 הפאות האנכיות של azara__m_ffffff_0.00_0.70_tex (שפת משטח העזרה, רצועה חלקה מתחת ל-v339); מראה בלבד'
if not test: sc['model_version'] = 'v340'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v340 OK ->', outp, 'faces', len(faces))
