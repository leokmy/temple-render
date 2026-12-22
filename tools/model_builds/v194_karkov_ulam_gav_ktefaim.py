# v194 – סבב הענן 22.12.2026 09:35 (המשך v193). מראה בלבד; שום מידה, מקום או רשת של עצם קיים לא זזו.
# הממצא (הבודק ההלכתי של v193, data/checker_2026-12-22_v193_karkov_ulam.md): מעטפות השיש של v193 מכסות רק את הפאות הצפונית
#   והדרומית של רצועת הכרכוב של האולם. בגב כל כתף (הפאה המערבית של הרצועה, x ‎-131.6, בולטת 0.6 מן הקיר שב-‎-131.0) נשארו
#   כ-14.4 אמות של זהב גלוי: y ‏80.6–95 בצפון ו-‎-5–9.4 בדרום, עם הפאות העליונה והתחתונה של הבליטה.
# התיקון: עוד מעטפת שיש דקה לכל כתף, x ‎-131.62..-130.98 (שקועה 0.02 בקיר), מ-0.02 בתוך כרכוב הבית (קצהו ב-y ‏80.6/9.4) ועד
#   המעטפת של v193; z ‏108.98–110.22. אותו חומר (bayit_marble_white), בלי פאות חופפות עם חומר אחר.
# מקור: כמו v193 – הזהב בחזית בלבד (כלל הפרויקט); הצדדים והגב של הכתפיים באבן כמו כרכוב הבית. אין שינוי מידה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v194_karkov_ulam_gav_ktefaim.py work/model.blend [--out X.blend]
import bpy, bmesh, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v194': print('already v194'); sys.exit(0)
assert sc.get('model_version') == 'v193', sc.get('model_version')
from mathutils import Vector
K = bpy.data.objects['bayit__m_e0a82a_0.90_0.24_']
kb = [K.matrix_world @ Vector(c) for c in K.bound_box]
ky0 = min(v.y for v in kb); ky1 = max(v.y for v in kb)
assert abs(ky0 - 9.4) < 1e-3 and abs(ky1 - 80.6) < 1e-3, (ky0, ky1)
E = 0.02
X0, X1 = -131.6 - E, -131.0 + E
Z0, Z1 = 109.0 - E, 110.2 + E
boxes = {'N': (ky1 - E, 95.0 - E + 0.001), 'S': (-5.0 + E - 0.001, ky0 + E)}
MAT = bpy.data.materials['bayit_marble_white']
col = bpy.data.objects['ulam_karkov_tzad_N_v193'].users_collection[0]
for side, (ya, yb) in boxes.items():
    name = 'ulam_karkov_gav_%s_v194' % side
    assert bpy.data.objects.get(name) is None
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = X0 if v.co.x < 0 else X1
        v.co.y = ya if v.co.y < 0 else yb
        v.co.z = Z0 if v.co.z < 0 else Z1
    bm.to_mesh(me); bm.free(); me.materials.append(MAT)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    ob['info'] = 'ulam'
    ob['source'] = 'v194: מעטפת שיש לגב הכתף (%s) של רצועת הכרכוב של האולם; הזהב רק בחזית (כלל הפרויקט). מראה בלבד.' % ('צפון' if side == 'N' else 'דרום')
sc['model_version'] = 'v194'
bpy.ops.wm.save_mainfile(filepath=outp)
print('saved v194', outp)
