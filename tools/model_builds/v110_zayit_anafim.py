# v110 – סבב הענן, 16.12.2026 07:50. מראה בלבד; שום מידה ממקור לא שונתה. רק צורת צמרות עצי הזית שעל ההרים סביב (לא מידה ממקור).
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v110_zayit_anafim.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 11 (הר הזיתים): 1500 צמרות הזית (city_zayit_tzameret_v97) הן כדורים חלקים על מקל – נראים כסוכריות על מקל.
# התיקון: כל צמרת (אי של 61 קודקודים) מוחלפת באשכול של 3–4 "גושים" (איקוספירה בת 80 פאות – subdivisions=2, משוטחת 0.92 בגובה, מוערמים בגובה) באותו מרכז,
#   בתוך תיבת הצמרת המקורית (רוחב וגובה לא גדלים), עם רעידת קודקודים 8% – צמרת זית רחבה, נמוכה ולא סדירה.
#   הגזע (city_zayit_geza_v97) לא נגע. העלווה: גוון כסוף-ירוק בהיר מעט יותר (עלי זית), בליטה 0.6→1.0.
#   זרע אקראי קבוע (110) – הבנייה דטרמיניסטית.
import bpy, bmesh, sys, random, math
from mathutils import Vector
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v110': print('already v110'); sys.exit(0)
assert sc.get('model_version') == 'v109', sc.get('model_version')
o = bpy.data.objects['city_zayit_tzameret_v97']; me = o.data
assert len(me.vertices) == 91500 and len(me.polygons) == 120000
N = 61
rng = random.Random(110)
crowns = []
for i in range(0, len(me.vertices), N):
    vs = [me.vertices[j].co.copy() for j in range(i, i + N)]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    crowns.append((lo, hi))
assert len(crowns) == 1500
# תבנית אחת (bmesh.ops.create_icosphere בתוך bmesh גדל איטי מאוד) – משוכפלת בקואורדינטות
_t = bmesh.new(); bmesh.ops.create_icosphere(_t, subdivisions=2, radius=1.0)
TV = [v.co.copy() for v in _t.verts]; TF = [[v.index for v in fc.verts] for fc in _t.faces]; _t.free()
verts = []; faces = []
for lo, hi in crowns:
    c = (lo + hi) / 2; ext = hi - lo
    rx, ry, rz = ext.x / 2, ext.y / 2, ext.z / 2
    n = rng.choice((3, 4, 4))
    for k in range(n):
        a = 2 * math.pi * (k / n) + rng.uniform(-0.5, 0.5)
        s = rng.uniform(0.58, 0.74)               # רדיוס הגוש ביחס לצמרת
        d = rng.uniform(0.25, 1.0) * (1 - s)      # היסט המרכז – כך שהגוש נשאר בתוך התיבה
        off = Vector((math.cos(a) * d * rx, math.sin(a) * d * ry, rng.uniform(-1.0, 0.8) * (rz - s * rz * 0.92)))
        base = len(verts)
        for tv in TV:
            j = 1 + rng.uniform(-0.08, 0.08)
            x = c.x + off.x + tv.x * s * rx * j; y = c.y + off.y + tv.y * s * ry * j; z = c.z + off.z + tv.z * s * rz * 0.92 * j
            # לא לחרוג מן התיבה המקורית
            verts.append((min(max(x, lo.x), hi.x), min(max(y, lo.y), hi.y), min(max(z, lo.z), hi.z)))
        faces.extend([[base + i for i in fc] for fc in TF])
mat = me.materials[0]
me.clear_geometry()
me.from_pydata(verts, [], faces); me.update()
me.materials.clear(); me.materials.append(mat)
for p in me.polygons: p.use_smooth = True
nt = mat.node_tree
cr = nt.nodes['v97_zayit_var'].color_ramp
assert abs(cr.elements[0].color[0] - 0.085) < 0.005
cr.elements[0].color = (0.13, 0.15, 0.10, 1.0)
cr.elements[-1].color = (0.22, 0.24, 0.18, 1.0)
nt.nodes['Bump'].inputs['Strength'].default_value = 1.0
o['v110'] = 'finding 11: each crown = 3-4 flattened lumps inside original bbox; look only'
sc['model_version'] = 'v110'
bpy.ops.wm.save_mainfile(filepath=f)
print('v110 saved', len(me.vertices), len(me.polygons))
