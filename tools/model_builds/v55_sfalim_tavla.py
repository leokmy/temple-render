# v55 – הספלים והטבלא של שיש בקרן המערבית-דרומית (T-597).
# סוכן א, לילה כט, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v55_sfalim_tavla.py work/model.blend   (שומר את הקובץ במקומו)
#
# מקורות (נוסח data/texts, ספריא):
#  - סוכה ד,ט: "עלה בכבש ופנה לשמאלו, שני ספלים של כסף היו שם... ומנוקבין כמין שני חוטמין דקין, אחד מעובה ואחד דק...
#    מערבי של מים, מזרחי של יין". העולה בכבש (מדרום לצפון) ופונה לשמאלו – למערב, כלומר לקרן הדרומית-מערבית.
#  - רמב"ם תמידין ומוספין י,ז: "ובקרן דרומית מערבית היה מנסך למעלה מחצי המזבח... ושני ספלים של כסף היו שם, מערבי היה בו
#    המים ומזרחי היה בו היין".
#  - מידות ג,ג: "למטה ברצפה באותה הקרן, מקום היה שם אמה על אמה, וטבלא של שיש, וטבעת היתה קבועה בה, שבו יורדין לשית ומנקין אותו".
#  - רמב"ם בית הבחירה ב,יב (ספריא; ב,יא בחלק מן המהדורות): "ולמטה ברצפה באותו הקרן היה מקום אמה על אמה וטבלא של שיש וטבעת קבועה בה".
#
# במודל:
#  1. sefel_mayim / sefel_yayin – שני ספלי כסף על ראש המזבח, ליד הקרן הדרומית-מערבית (kranot: x ‎-85.33..-84.33, y 21.67..22.67),
#     ממזרח לקרן, ברצועת האמה הדרומית: המערבי (מים) ב-x ‎-83.9, המזרחי (יין) ב-x ‎-83.2. כל ספל מנוקב בתחתיתו בחוטם דק
#     (המזרחי – של יין – "מעובה", חור רחב יותר; פיה"מ לרמב"ם סוכה ד,ט: "כי יינם היה עב יותר מן המים").
#     גודל הספל (קוטר 0.45 אמה, גובה 0.3) – הנחת מודל, אין לו מקור. אין במודל נוזל ואין דם.
#  2. tavla_shayish – ברצפת העזרה מתחת לאותה קרן, באלכסון מחוץ לפינת היסוד (‎-87, 20): ריבוע אמה על אמה (x ‎-88..-87, y 19..20),
#     טבלת שיש שקועה בגובה הרצפה (16.0), ובה טבעת קבועה (tavla_shayish_tabaat). המידה – M145, measure_guard.
#  אין שינוי במידה קיימת ואין שינוי בגוף המזבח, ביסוד או בשיתין.
import bpy, bmesh, sys, math
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
# לילה כט: במקביל נדחף v55 אחר (T-611, tools/model_builds/v55_begadim_keneged.py, מ-v54) שדרס את ה-v55 הזה במאגר.
# לכן הסקריפט רץ גם על ה-v55 ההוא (בלי ספלים) – ואחריו v56_kesut_lehavot.py; התוצאה המאוחדת היא v56.
if D.objects.get('sefel_mayim') is not None: print('sfalim already in model'); sys.exit(0)
assert sc.get('model_version') in ('v54', 'v55'), sc.get('model_version')

TOP = 24.833   # ראש המזבח (מקום המערכה) – 16 + 53 טפחים
FLOOR = 16.0

col = D.collections.get('sfalim_tavla_v55') or D.collections.new('sfalim_tavla_v55')
if col.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(col)
col['note'] = 'T-597: סוכה ד,ט; רמב"ם תמידין ומוספין י,ז; מידות ג,ג; רמב"ם בית הבחירה ב,יב'


def mat(name, rgb, rough, metal=0.0):
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    return m


M_SILVER = mat('silver_sefel_v55', (0.86, 0.86, 0.84), 0.22, 1.0)
M_MARBLE = mat('marble_tavla_v55', (0.90, 0.89, 0.86), 0.35)
M_IRON = mat('bronze_tabaat_v55', (0.30, 0.24, 0.17), 0.45, 1.0)


def link(name, me, m, props):
    me.materials.append(m)
    o = D.objects.new(name, me); col.objects.link(o)
    for k, v in props.items(): o[k] = v
    return o


def sefel(name, x, y, hole_r, liquid):
    bm = bmesh.new()
    # קערה פתוחה: גליל חלול (דופן) + קרקעית עם נקב
    R, H, T = 0.225, 0.30, 0.025
    segs = 40
    rings = []
    for (r, z) in [(R * 0.78, 0.0), (R, H * 0.55), (R * 1.02, H), (R * 1.02 - T, H), (R - T, H * 0.55), (R * 0.78 - T, T), (hole_r, T), (hole_r, 0.0)]:
        rings.append([bm.verts.new((x + r * math.cos(2 * math.pi * i / segs), y + r * math.sin(2 * math.pi * i / segs), TOP + z)) for i in range(segs)])
    rings.append(rings[0])
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            try: bm.faces.new((a[i], a[j], b[j], b[i]))
            except ValueError: pass
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return link(name, me, M_SILVER, {'kind': 'sefel', 'liquid': liquid, 'hole_r': hole_r,
                                     'src': 'סוכה ד,ט; רמב"ם תמידין ומוספין י,ז', 'size_note': 'קוטר וגובה – הנחת מודל'})


sefel('sefel_mayim', -83.9, 22.17, 0.012, 'מים')    # מערבי של מים – חוטם דק
sefel('sefel_yayin', -83.2, 22.17, 0.022, 'יין')    # מזרחי של יין – חוטם מעובה

# טבלא של שיש – אמה על אמה, ברצפה מתחת לקרן הדרומית-מערבית
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts: v.co = Vector((-87.5 + v.co.x * 1.0, 19.5 + v.co.y * 1.0, FLOOR - 0.04 + v.co.z * 0.1))   # z 15.91..16.01 – פני הטבלא סנטימטרים מעל הרצפה, שלא תתמזג בה
me = D.meshes.new('tavla_shayish'); bm.to_mesh(me); bm.free()
t = link('tavla_shayish', me, M_MARBLE, {'kind': 'tavla', 'src': 'מידות ג,ג; רמב"ם בית הבחירה ב,יב', 'measure': 'M145'})
for o in t.data.polygons: o.use_smooth = False
# טבעת קבועה בה
bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=False, radius=0.13, segments=32)
me = D.meshes.new('tavla_shayish_tabaat'); bm.to_mesh(me); bm.free()
ring = link('tavla_shayish_tabaat', me, M_IRON, {'kind': 'tabaat', 'src': 'מידות ג,ג "וטבעת היתה קבועה בה"'})
ring.location = (-87.5, 19.5, FLOOR + 0.025)
# הטבעת – טורוס (רדיוס 0.13 אמה, עובי 0.02; הנחת מודל)
bpy.context.view_layer.update()
bm = bmesh.new(); bm.from_mesh(ring.data)
bmesh.ops.delete(bm, geom=bm.verts[:], context='VERTS')
segs, segr, R, r = 32, 10, 0.13, 0.02
grid = []
for i in range(segs):
    a = 2 * math.pi * i / segs; row = []
    for j in range(segr):
        b = 2 * math.pi * j / segr
        row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
    grid.append(row)
for i in range(segs):
    for j in range(segr):
        bm.faces.new((grid[i][j], grid[(i + 1) % segs][j], grid[(i + 1) % segs][(j + 1) % segr], grid[i][(j + 1) % segr]))
bm.to_mesh(ring.data); bm.free()
for p in ring.data.polygons: p.use_smooth = True

sc['model_version'] = 'v55'
sc['v55_note'] = ('T-597: sfalim_tavla_v55 – sefel_mayim (מערבי) ו-sefel_yayin (מזרחי) על ראש המזבח ליד הקרן הדרומית-מערבית '
                  '(סוכה ד,ט; רמב"ם תמידין ומוספין י,ז); tavla_shayish אמה על אמה וטבעת ברצפה מתחת לאותה קרן (מידות ג,ג; רמב"ם בית הבחירה ב,יב)')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v55')
