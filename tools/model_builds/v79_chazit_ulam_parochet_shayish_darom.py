# v79 – סוכן א, סבב תחנה 5, 12.12.2026. שינויי חומר ופיצול פאה בלבד; שום מידה, מקום או שם עצם לא שונו.
# שימוש: python3 -I tools/model_builds/v79_chazit_ulam_parochet_shayish_darom.py C:/.../model.blend   (שומר את הקובץ במקומו)
# T-1231/T-1234: חזית האולם נראתה בז' בשוטים הרחבים של הבוקר: חומר gold (מתכתי 0.9, חספוס עד 0.54) מואר בשמש המזרח ישירות,
#         והבהירות הגבוהה מאבדת רוויה במיפוי הגוונים. לציפוי האולם (ulam__m_e0a82a) חומר נפרד gold_ulam_chazit_v79 – עותק של gold
#         בגוון זהב עמוק יותר, חספוס 0.20–0.40, ותפרי לוחות ורקוע ב-bump בלבד (לוח 5 אמות – מידת מראה בלי מקור).
#         מקור לציפוי: מידות ד,א; כלל הפרויקט "ציפוי הזהב בחזית האולם נשאר". החומר gold עצמו (כותלי ההיכל, כלים) לא שונה.
# T-1233: אריג הפרוכת – החוטים הוקטנו פי 4 (v78_thread_map 70×9 → 280×36), המשיכה אל הממוצע 0.5 → 0.35, ועומק הקפלים
#         נצבע בגוון תכלת-ארגמן במקום אפור. ארבעת הצבעים וחלוקתם השווה לא שונו; בלי כרובים (T-1229 ממתין למיכאל).
#         מקור: שמות כו,לא; שקלים ח,ה; יומא עא,ב.
# T-1198: שיש "אחר הדלתות" בצד הדרומי – פאת כותל המזרח הפנימי (x=-131) פוצלה ב-y=35 (וב-z 22/62 לפי הצורך), והחלק
#         y 35–40, z 22–62 קיבל את bayit_marble_achar_hadlatot_v78, כמו בצפון. מקור: מידות ד,א ("חוץ מאחר הדלתות").
# T-1201: גב דלתות ההיכל (gold_delet_pnim_v78) – חספוס 0.16–0.36 → 0.08–0.26 ורקוע חזק יותר, כדי שאור הנרות ישתקף ולא ייראה שטוח.
#         מקור: תמיד ג,ז; ג,ט. bump בלבד.
import bpy, sys, bmesh
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v79': print('already v79'); sys.exit(0)
assert sc.get('model_version') == 'v78', sc.get('model_version')
print('view transform:', sc.view_settings.view_transform, sc.view_settings.look)

# ---------- T-1231/T-1234: ציפוי האולם ----------
ul = D.objects['ulam__m_e0a82a_0.90_0.24_']
assert [s.material.name for s in ul.material_slots] == ['gold']
g = D.materials['gold'].copy(); g.name = 'gold_ulam_chazit_v79'
nt = g.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']; geo = N['Geometry']
b.inputs['Base Color'].default_value = (0.74, 0.40, 0.07, 1.0); b.inputs['Metallic'].default_value = 1.0
mr = N['Map Range']; mr.inputs['To Min'].default_value = 0.20; mr.inputs['To Max'].default_value = 0.40
sp = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sp.inputs['Vector'])
ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.name = 'v79_xy'      # y+x: גם בכותלי הצד (שם y קבוע) יש חלוקה ללוחות
L.new(sp.outputs['X'], ad.inputs[0]); L.new(sp.outputs['Y'], ad.inputs[1])
cb = N.new('ShaderNodeCombineXYZ'); L.new(ad.outputs['Value'], cb.inputs['X']); L.new(sp.outputs['Z'], cb.inputs['Y'])
br = N.new('ShaderNodeTexBrick'); br.name = 'v79_luchot'; br.offset = 0.5; br.squash = 1.0
br.inputs['Scale'].default_value = 0.2; br.inputs['Mortar Size'].default_value = 0.008; br.inputs['Mortar Smooth'].default_value = 0.6
br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0
L.new(cb.outputs['Vector'], br.inputs['Vector'])
inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(br.outputs['Factor'], inv.inputs[1])
b1 = N.new('ShaderNodeBump'); b1.name = 'v79_tefer_bump'; b1.inputs['Strength'].default_value = 0.8; b1.inputs['Distance'].default_value = 0.05
L.new(inv.outputs['Value'], b1.inputs['Height'])
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v79_rikua'; nz.inputs['Scale'].default_value = 1.2; nz.inputs['Detail'].default_value = 3.0
L.new(geo.outputs['Position'], nz.inputs['Vector'])
b2 = N.new('ShaderNodeBump'); b2.name = 'v79_rikua_bump'; b2.inputs['Strength'].default_value = 0.3; b2.inputs['Distance'].default_value = 0.05
L.new(nz.outputs['Factor'], b2.inputs['Height']); L.new(b1.outputs['Normal'], b2.inputs['Normal']); L.new(b2.outputs['Normal'], b.inputs['Normal'])
ul.material_slots[0].material = g
g['T1231'] = 'v79: ציפוי הזהב של האולם – גוון עמוק יותר, חספוס 0.20–0.40, תפרי לוחות (5 אמות, מידת מראה בלי מקור) ורקוע ב-bump בלבד; מידות ד,א'

# ---------- T-1233: אריג הפרוכת ----------
m = D.materials['parochet_weave']; nt = m.node_tree; N = nt.nodes; L = nt.links
tm = N['v78_thread_map']; assert tuple(round(x) for x in tm.inputs['Scale'].default_value) == (0, 70, 9)
tm.inputs['Scale'].default_value = (0.0, 280.0, 36.0)
N['v78_shazur'].inputs['Factor'].default_value = 0.35
N['v78_thread_bump'].inputs['Strength'].default_value = 0.1
cols = [tuple(e.color) for e in N['Color Ramp'].color_ramp.elements]
deep = tuple((cols[0][i] + cols[1][i]) / 2.0 for i in range(3))            # ממוצע התכלת והארגמן
mx = max(deep); tint = tuple(0.35 + 0.65 * c / mx for c in deep) + (1.0,)  # גוון הצל שבעומק הקפל (מכפלה)
ft = N.new('ShaderNodeMix'); ft.name = 'v79_fold_tint'; ft.data_type = 'RGBA'
ft.inputs['A'].default_value = tuple(0.55 * c for c in tint[:3]) + (1.0,); ft.inputs['B'].default_value = (1.0, 1.0, 1.0, 1.0)
L.new(N['v78_folds'].outputs['Factor'], ft.inputs['Factor'])
mul = N['v78_fold_mul']
for l in list(mul.inputs['B'].links): L.remove(l)
L.new(ft.outputs['Result'], mul.inputs['B'])
m['T1233'] = 'v79: חוטים דקים פי 4 (280×36 לאמה), משיכה אל הממוצע 0.35, צל הקפלים בגוון תכלת-ארגמן; ארבעת הצבעים בחלוקה שווה לא שונו; בלי כרובים (T-1229)'

# ---------- T-1198: שיש "אחר הדלתות" בדרום ----------
dg = bpy.context.evaluated_depsgraph_get()
door = 'heichalDoor__m_e0a82a'
o0 = Vector((-140.0, 37.5, 30.0))
for _ in range(6):
    h, loc, nor, idx, ob, mat = sc.ray_cast(dg, o0, Vector((1, 0, 0)))
    if not h or not ob.name.startswith(door): break
    o0 = loc + Vector((0.01, 0, 0))
assert h and abs(loc.x + 131.0) < 0.05, (h, loc)
ob = D.objects[ob.name]; me = ob.data; M = ob.matrix_world
names = [s.material.name for s in ob.material_slots]
assert names[me.polygons[idx].material_index] == 'bayit_pnim_mat_v68', names[me.polygons[idx].material_index]
si = names.index('bayit_marble_achar_hadlatot_v78'); src = names.index('bayit_pnim_mat_v68')
bm = bmesh.new(); bm.from_mesh(me); bm.transform(M)      # עבודה בקואורדינטות עולם; מוחזר בסוף
bm.faces.ensure_lookup_table()
north0 = sum(fc.calc_area() for fc in bm.faces if fc.material_index == si and abs(fc.calc_center_median().x + 131.0) < 0.05 and 50 < fc.calc_center_median().y < 55)
def targets():
    out = []
    for fc in bm.faces:
        if fc.material_index == si or fc.normal.x > -0.9: continue      # כל חומר (הפאה הגדולה משולשת: חלק ב-bayit_pnim_mat_v68 וחלק בחומר אחר)
        vs = [v.co for v in fc.verts]
        if any(abs(v.x + 131.0) > 0.01 for v in vs): continue
        ys = [v.y for v in vs]; zs = [v.z for v in vs]
        if max(ys) > 35.001 and min(ys) < 39.999 and max(zs) > 22.001 and min(zs) < 61.999: out.append(fc)
    return out
t0 = targets(); print('south faces before split:', [([round(min(v.co[i] for v in fc.verts), 2) for i in (1, 2)], [round(max(v.co[i] for v in fc.verts), 2) for i in (1, 2)]) for fc in t0])
assert t0
for co, no in (((0, 35, 0), (0, 1, 0)), ((0, 40, 0), (0, 1, 0)), ((0, 0, 22), (0, 0, 1)), ((0, 0, 62), (0, 0, 1))):
    ts = targets()
    geom = list({e for fc in ts for e in fc.edges}) + list({v for fc in ts for v in fc.verts}) + ts
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector(co), plane_no=Vector(no), clear_outer=False, clear_inner=False)
n = 0; ar = 0.0
for fc in targets():
    c = fc.calc_center_median()
    ys = [v.co.y for v in fc.verts]; zs = [v.co.z for v in fc.verts]
    if min(ys) >= 34.999 and max(ys) <= 40.001 and min(zs) >= 21.999 and max(zs) <= 62.001:
        print('   was', names[fc.material_index]); fc.material_index = si; n += 1; ar += fc.calc_area(); print('   piece', names[fc.material_index] if False else '', [(round(v.co.y, 2), round(v.co.z, 2)) for v in fc.verts])
bm.transform(M.inverted()); bm.to_mesh(me); bm.free(); me.update()
print('T-1198: south faces reassigned %d, area %.1f (expected 200 = 5x40); north area %.1f' % (n, ar, north0))
assert n >= 1 and abs(ar - 200.0) < 0.5, (n, ar)
me['T1198'] = 'v79: פאת כותל המזרח הפנימי בדרום פוצלה; y 35–40, z 22–62 בשיש אחר הדלתות (מידות ד,א)'

# ---------- T-1201: גב דלתות ההיכל ----------
gd = D.materials['gold_delet_pnim_v78']; N = gd.node_tree.nodes
N['Map Range'].inputs['To Min'].default_value = 0.08; N['Map Range'].inputs['To Max'].default_value = 0.26
N['v78_rikua_bump'].inputs['Strength'].default_value = 0.4; N['v78_rikua_bump'].inputs['Distance'].default_value = 0.03
gd['T1201'] = 'v79: חספוס 0.08–0.26 ורקוע חזק יותר – השתקפות אור הנרות; bump בלבד; תמיד ג,ז; ג,ט'

sc['model_version'] = 'v79'
sc['v79_note'] = ('T-1231/T-1234 ulam cladding: gold_ulam_chazit_v79 (deeper gold, plate seams + hammering by bump only; Middot 4:1). '
                  'T-1233 parochet_weave: threads 4x finer, fold shadows tinted tekhelet-argaman (Ex 26:31; Shekalim 8:5). '
                  'T-1198 marble behind the doors on the south side too (face split at x=-131, y 35-40; Middot 4:1). '
                  'T-1201 inner heichal doors: lower roughness. Materials and one face split only; no measure, location or object name changed')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v79')
