# v214 – סבב הענן 24.12.2026 07:34. מראה בלבד בתפוח: לא משתנים מקום, גובה מרבי, רוחב או חומר.
# הממצא (ממצא 56, בעין, V213a_tapuach_karov, 1280x720/64, ריצה 51511569198): בבסיס התפוח שפה אנכית חדה, כמו עוגה או פטרייה.
#   הצל מתחתיו נראה כאילו הערמה צפה מעל גג המזבח. וגם פירורי הפחם אחידים בגודלם, כמו פרג.
# הסיבה: בטבעת החיצונה של הרשת (r≈2.05–2.2) הקודקודים העליונים בגובה ~0.2 אמה, והקודקודים התחתונים בגובה 0.
#   יוצאת דופן זקופה, וה-Subsurf מעגל את הפינה התחתונה פנימה (חתך תחתון). הפירורים: Voronoi בקנה אחד (26).
# התיקון:
#   (א) הטבעת העליונה החיצונה יורדת ל-15% מגובהה (~0.03 אמה), והטבעת שלפניה (r≈1.9) ל-80% – מדרון רך עד הגג.
#       רק בחצי המערבי ובצדדים (x מקומי <= -0.2): במזרח ראשי הגזרים של המערכה הגדולה נוגעים בפני התפוח (תמיד ב,ד),
#       ושם הם מסתירים את השפה. בנוסח הראשון (בכל ההיקף) measure_guard נכשל – פער 0.25 בין הגזרים לתפוח.
#       הרדיוס לא משתנה, ולכן התיבה (רוחב 4.4) לא משתנה. גם הגובה המרבי (במרכז) לא משתנה.
#   (ב) קמט (crease 1.0) בטבעת התחתונה החיצונה. כך ה-Subsurf לא מעגל את שפת הבסיס, והערמה יושבת על הגג בלי חתך.
#   (ג) הפירורים: קנה ה-Voronoi מקבל רעש בקנה גדול (14–34), ואורך הרמפה משתנה – פירורים בגדלים שונים ולא שורות של פרג.
# מקור: תמיד ב,ב ("תפוח היה באמצע המזבח ... והיו צוברין אותו על התפוח"). צורת הערמה – החלטת עיצוב (M073).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v214_tapuach_shulayim.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os, math
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
RIM = opt('--rim', 0.15); MID = opt('--mid', 0.80); EAST = opt('--east', -0.2)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v214' and not test: print('already v214'); sys.exit(0)
assert sc.get('model_version') == 'v213', sc.get('model_version')

o = bpy.data.objects['tapuach_ash_mound']; me = o.data
zmax0 = max(v.co.z for v in me.vertices)
bm = bmesh.new(); bm.from_mesh(me)
def r(v): return math.hypot(v.co.x, v.co.y)
moved = [0, 0]
for v in bm.verts:
    if v.co.z <= 1e-4: continue
    if v.co.x > EAST: continue   # במזרח הגזרים נשענים על התפוח (measure_guard: נגיעה בפני התפוח) – לא נוגעים
    if r(v) >= 2.0: v.co.z *= RIM; moved[0] += 1
    elif r(v) >= 1.8: v.co.z *= MID; moved[1] += 1
assert moved[0] >= 8 and moved[1] >= 8, moved
# קמט בשפה התחתונה: צלעות שבין קודקודי z=0 ברדיוס >=2.1
cl = bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
nc = 0
for e in bm.edges:
    a, b = e.verts
    if a.co.z <= 1e-4 and b.co.z <= 1e-4 and r(a) >= 2.17 and r(b) >= 2.17:
        e[cl] = 1.0; nc += 1
# וגם הצלעות שעולות מן השפה אל הטבעת העליונה (הפינה) – לא; רק הבסיס.
bm.to_mesh(me); bm.free(); me.update()
assert abs(max(v.co.z for v in me.vertices) - zmax0) < 1e-6
print('moved', moved, 'creased edges', nc)

# (ג) פירורים בגדלים שונים
m = me.materials[0]; assert m.name == 'ash_T089_tapuach_v213', m.name
T = m.node_tree; N = T.nodes; L = T.links
tc = N['Texture Coordinate']; vor = N['Voronoi Texture']
def node(t, name, x, y, **kw):
    n = N.new(t); n.name = n.label = name; n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n
sn = node('ShaderNodeTexNoise', 'v214_fleck_scale_noise', -1300, 500)
L.new(tc.outputs['Object'], sn.inputs['Vector']); sn.inputs['Scale'].default_value = 0.9; sn.inputs['Detail'].default_value = 1.0
mr = node('ShaderNodeMapRange', 'v214_fleck_scale', -1100, 500)
L.new(sn.outputs['Fac'], mr.inputs['Value'])
mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
mr.inputs['To Min'].default_value = 14.0; mr.inputs['To Max'].default_value = 34.0
L.new(mr.outputs['Result'], vor.inputs['Scale'])
vor.inputs['Randomness'].default_value = 1.0
r1 = N['Color Ramp.001'].color_ramp
r1.elements[1].position = 0.22; r1.elements[0].color = (0.07, 0.06, 0.055, 1)
m['v214'] = 'פירורי פחם בקנה משתנה (14–34, לפי רעש בקנה 0.9), רמפה 0.22; מראה בלבד'
o['v214'] = 'שפת התפוח: טבעת חיצונה x%.2f, טבעת r1.9 x%.2f, קמט בבסיס – בלי חתך תחתון; מראה בלבד (תמיד ב,ב)' % (RIM, MID)
if not test:
    sc['model_version'] = 'v214'
    sc['v214_note'] = 'tapuach_ash_mound: outer rim lowered to a soft slope and base edge creased (no undercut, same box and height); charcoal flecks at varied scale. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v214', outp)
