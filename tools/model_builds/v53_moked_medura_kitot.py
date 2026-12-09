# v53 – מדורת בית המוקד בלשכה הצפונית-מערבית; שתי אבוקות בשתי הכיתות (T-555, T-543). סוכן א, לילה כז, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v53_moked_medura_kitot.py work/model.blend   (שומר את הקובץ במקומו)
#
# א. T-555 – מקור האש בבית המוקד. מקורות: משנה תמיד א,א ("ומדורה היתה שם"); מידות א,ו ("מערבית צפונית – משם יורדין לבית
#    הטבילה") ופירוש המשניות לרמב"ם וברטנורא שם ("ושם מדורה שמתחמם בה הכהן לאחר שטבל ועלה ונסתפג" – data/quote_check.json);
#    רמב"ם בית הבחירה ה,יא. המדורה אינה באמצע הטרקלין שבו ישנים פרחי הכהונה, אלא בלשכה הצפונית-מערבית – "כקיטונות הפתוחות
#    לטרקלין" (מידות א,ו). עד v52 בית המוקד היה גוש מלא (הפנים "לא בנוי") והאש נוספה רק כאפקט (fire/smoke_column) באמצע התמונה.
#    מה השתנה:
#    1. moked__m_ffffff_0.00_0.90_tex – המתאר החיצוני לא שונה (רוחב 24, עומק 9+5+9, גובה 40; באמצע עובר כותל העזרה). נוספה
#       מעטפת פנימית בחצי הצפוני: טרקלין x ‎-181..‎-159, y 118.5..125.5, רצפה 16.5, תקרה 37.5 (קירות אמה – הנחות מודל, בלי מקור).
#       המקור: archive_v52/archv52_moked__m_ffffff_0.00_0.90_tex.
#    2. moked_lishka_tevila – אותו גוש חיצוני (6.25×5.25, גובה 43), חלול: חדר x ‎-180.9..‎-176.6, y 122.1..125.4, z 16..24,
#       ופתח לטרקלין בפאה המזרחית: רוחב 2.5 (y 122.5–125), גובה 5 (16–21) – הנחת מודל. המקור בארכיון.
#    3. המדורה (חדש): fire__moked_medura_bed (גחלים, חומר ember_bed_T089), fire__moked_medura_flames (להבות נמוכות – "אש רבוצה",
#       data/narration_tamid_v1.json), L_moked_medura (נקודת אור חמה) בתוך הלשכה, ליד הקיר המערבי; fire__moked_glow – משטח זוהר
#       חלש על משקוף הפתח מבפנים (שה-firelight ימצא מקור גלוי מן הטרקלין). אין עמוד עשן.
# ב. T-543 + תמיד א,ג – "ושתי אבוקות של אור בידם, ונחלקו לשתי כתות, אלו הולכים באכסדרה מזרחה ואלו הולכים באכסדרה מערבה"
#    (רמב"ם בית הבחירה ח,יא). עד v52 שמונת הכהנים של הכיתות
#    (kohen_kita_E/W_1..4) היו מופעים של kohen_avuka – שמונה אבוקות. מעתה רק הראשון בכיוון ההליכה בכל כת (E_4, W_4) נושא אבוקה; השאר – kohen_omed
#    (אותה דמות בלי אבוקה). והכיתות הולכות: מפתחות בפריימים 1 → 144 (6 ש' ב-24) – כת מזרח ‎+6 אמות ב-x, כת מערב ‎-6 (לילה; פריים 1
#    – המיקום הקודם, כך ששוטי הלילה הקיימים אינם משתנים). מן התנועה render_frames ("torches") מטיל את מסלול האבוקה.
# שום מידה ב-data/measures.json לא שונתה.
import bpy, bmesh, sys
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v53': print('already v53'); sys.exit(0)
assert sc.get('model_version') == 'v52', sc.get('model_version')

arc = D.collections.get('archive_v52') or D.collections.new('archive_v52')
if arc.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(arc)
arc.hide_render = True; arc.hide_viewport = True
arc['note'] = 'v53 (T-555): בית המוקד כגוש מלא והלשכה הצפונית-מערבית סגורה – לפני שנבנו הטרקלין והמדורה'


def archive(o):
    c = o.copy(); c.data = o.data.copy(); c.name = 'archv52_' + o.name
    for col in list(c.users_collection): col.objects.unlink(c)
    arc.objects.link(c); c.hide_render = True; c.hide_viewport = True
    return c


def add_box(bm, x0, x1, y0, y1, z0, z1, inward=False):
    vs = [bm.verts.new(Vector(p)) for p in [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]]
    fs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]   # כלפי חוץ
    for q in fs:
        bm.faces.new([vs[i] for i in (q[::-1] if inward else q)])


# ---- א1. הטרקלין – בחצי הצפוני (החצי הדרומי והאמצעי נשארים: באמצע עובר כותל העזרה, y 112.5–117.5)
hall = D.objects['moked__m_ffffff_0.00_0.90_tex']; archive(hall)
bm = bmesh.new(); bm.from_mesh(hall.data)
add_box(bm, -181.0, -159.0, 118.5, 125.5, 16.5, 37.5, inward=True)        # החלל – מעטפת פנימית, נורמלים פנימה
me = hall.data; bm.to_mesh(me); bm.free(); me.update()
hall['version'] = 'v53'; hall['T_v53'] = 'T-555'
hall['design'] = ('רוחב 24, עומק 9+5+9, גובה 40 (כמו v37–v52, המתאר לא שונה); v53: בחצי הצפוני טרקלין חלול 22×7, רצפה 16.5 '
                  '(בגובה העזרה, חצי אמה מעליה – סף), תקרה 37.5, קירות אמה – הנחות מודל בלי מקור')

# ---- א2. הלשכה הצפונית-מערבית – חלולה, פתח לטרקלין
lt = D.objects['moked_lishka_tevila']; archive(lt)
bm = bmesh.new()
add_box(bm, -182.25, -176.0, 121.5, 126.75, 6.0, 43.0)
cav = bmesh.new(); add_box(cav, -180.9, -176.6, 122.1, 125.4, 16.0, 24.0)
dor = bmesh.new(); add_box(dor, -176.8, -175.8, 122.5, 125.0, 16.0, 21.0)
me = lt.data; bm.to_mesh(me); bm.free()
def cutter(name, b):
    m = D.meshes.new(name); b.to_mesh(m); b.free(); o = D.objects.new(name, m); sc.collection.objects.link(o); return o
c1 = cutter('tmp_cav', cav); c2 = cutter('tmp_door', dor)
bpy.context.view_layer.objects.active = lt
for c in (c1, c2):
    md = lt.modifiers.new('cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c; md.solver = 'EXACT'
    bpy.ops.object.modifier_apply(modifier=md.name)
for c in (c1, c2): D.objects.remove(c, do_unlink=True)
lt['version'] = 'v53'; lt['T_v53'] = 'T-555'
lt['design'] = ('גוש פינה 6.25×5.25 בולט 0.25, גובה 43 (כמו v38); v53: חלול – "כקיטונות הפתוחות לטרקלין" (מידות א,ו), פתח 2.5×5 '
                'לטרקלין (הנחת מודל), ובו המדורה (פיה"מ לרמב"ם וברטנורא מידות א,ו; תמיד א,א)')
print('lishka verts', len(lt.data.vertices))

# ---- א3. המדורה
MX, MY, MZ = -179.6, 123.75, 16.5
mat_bed = D.materials.get('ember_bed_T089'); mat_fl = D.objects['fire__flames_T081'].data.materials[0] if D.objects['fire__flames_T081'].data.materials else None
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=1.1, radius2=0.8, depth=0.18)
for v in bm.verts: v.co += Vector((MX, MY, MZ + 0.09))
m = D.meshes.new('fire__moked_medura_bed'); bm.to_mesh(m); bm.free()
bed = D.objects.new('fire__moked_medura_bed', m); sc.collection.objects.link(bed)
if mat_bed: m.materials.append(mat_bed)
# להבות נמוכות: כמה "לשונות" (קונוסים צרים), אש רבוצה – לא מדורה מתנשאת
fm = D.materials.get('moked_medura_flame_v53') or D.materials.new('moked_medura_flame_v53')
fm.use_nodes = True; nt = fm.node_tree; bs = nt.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value = (1.0, 0.45, 0.08, 1)
for k in ('Emission Color', 'Emission'):
    if k in bs.inputs: bs.inputs[k].default_value = (1.0, 0.42, 0.07, 1); break
if 'Emission Strength' in bs.inputs: bs.inputs['Emission Strength'].default_value = 18.0
if 'Alpha' in bs.inputs: bs.inputs['Alpha'].default_value = 0.85
bm = bmesh.new()
import math, random
rnd = random.Random(53)
for i in range(7):
    a = i / 7 * 2 * math.pi + rnd.uniform(-0.3, 0.3); r = rnd.uniform(0.1, 0.6); hgt = rnd.uniform(0.45, 0.9)
    g = bmesh.new(); bmesh.ops.create_cone(g, cap_ends=True, segments=8, radius1=rnd.uniform(0.14, 0.24), radius2=0.0, depth=hgt)
    for v in g.verts: v.co += Vector((MX + r * math.cos(a), MY + r * math.sin(a), MZ + 0.18 + hgt / 2))
    tm = D.meshes.new('tmp'); g.to_mesh(tm); g.free(); bm.from_mesh(tm); D.meshes.remove(tm)
m = D.meshes.new('fire__moked_medura_flames'); bm.to_mesh(m); bm.free(); m.materials.append(fm)
fl = D.objects.new('fire__moked_medura_flames', m); sc.collection.objects.link(fl)
ld = D.lights.new('L_moked_medura', 'POINT'); ld.energy = 900.0; ld.color = (1.0, 0.5, 0.2); ld.shadow_soft_size = 0.9
L = D.objects.new('L_moked_medura', ld); L.location = (MX + 0.3, MY, MZ + 1.2); sc.collection.objects.link(L)
# זוהר על המשקוף מבפנים – מקור "גלוי" ל-firelight מן הטרקלין (חלש; ההארה – מן הנקודה)
bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(-176.62, 122.6, 16.6), (-176.62, 124.9, 16.6), (-176.62, 124.9, 20.6), (-176.62, 122.6, 20.6)]]
bm.faces.new(vs); m = D.meshes.new('fire__moked_glow'); bm.to_mesh(m); bm.free()
gm = D.materials.get('moked_glow_v53') or D.materials.new('moked_glow_v53'); gm.use_nodes = True
b2 = gm.node_tree.nodes.get('Principled BSDF'); b2.inputs['Base Color'].default_value = (0.05, 0.03, 0.02, 1)
for k in ('Emission Color', 'Emission'):
    if k in b2.inputs: b2.inputs[k].default_value = (1.0, 0.5, 0.18, 1); break
if 'Emission Strength' in b2.inputs: b2.inputs['Emission Strength'].default_value = 0.6
m.materials.append(gm)
gl = D.objects.new('fire__moked_glow', m); sc.collection.objects.link(gl); gl.visible_shadow = False
for o in (bed, fl, L, gl):
    o['T'] = 'T-555'; o['version'] = 'v53'
    o['source'] = 'תמיד א,א "ומדורה היתה שם"; מידות א,ו (פיה"מ לרמב"ם וברטנורא: "ושם מדורה שמתחמם בה הכהן לאחר שטבל"); רמב"ם בית הבחירה ה,יא'
    o['title_he'] = 'מדורת בית המוקד – בלשכה הצפונית-מערבית'

# ---- ב. הכיתות: שתי אבוקות, והליכה באכסדרה
omed = D.collections['kohen_omed']
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'   # הליכה בקצב קבוע
for side, dx in (('E', 6.0), ('W', -6.0)):
    for k in range(1, 5):
        e = D.objects['kohen_kita_%s_%d' % (side, k)]
        if k < 4: e.instance_collection = omed          # הנושא – הראשון בכיוון ההליכה (E_4 הכי מזרחי, W_4 הכי מערבי)
        e['torch'] = (k == 4)
        e['source_v53'] = 'תמיד א,ג "ושתי אבוקות של אור בידם, ונחלקו לשתי כתות"; רמב"ם בית הבחירה ח,יא – אבוקה אחת לכל כת'
        x0 = e.location.x
        e.keyframe_insert('location', index=0, frame=1)
        e.location.x = x0 + dx; e.keyframe_insert('location', index=0, frame=144)
        e.location.x = x0
sc.frame_set(1)
sc['model_version'] = 'v53'
sc['v53_note'] = ('T-555: הטרקלין חלול והמדורה בלשכה הצפונית-מערבית (fire__moked_medura_*, L_moked_medura); '
                  'T-543/תמיד א,ג: שתי אבוקות בלבד (kohen_kita_E_4, W_4), הכיתות הולכות בפריימים 1–144')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v53')
