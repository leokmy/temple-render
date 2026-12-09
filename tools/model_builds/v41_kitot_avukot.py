# v41 – T-272: שתי כתות הכהנים באבוקות (תמיד א,ג); T-235: מקום צבירת הגחלים "רחוק מן הכבש שלשה טפחים" (תמיד א,ד). סוכן א, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v41_kitot_avukot.py work/model.blend   (שומר את הקובץ במקומו)
#
# תמיד א,ג (במילים שלנו; אומת מול data/texts, לילה ל: "אלו הולכים באכסדרא דרך המזרח, ואלו הולכים באכסדרא דרך המערב"): נטלו את המפתח ופתחו את הפשפש ונכנסו מבית המוקד לעזרה, ונכנסו אחריהם
#   ואבוקות של אור בידם; ונחלקו לשתי כתות – אלו הולכים באכסדרה דרך המזרח ואלו הולכים באכסדרה דרך המערב; בודקים והולכים
#   עד שמגיעים למקום עושי חביתין; פגעו אלו באלו – "שלום, הכל שלום".
# במודל: שתי כתות של ארבעה כהנים כל אחת, יוצאות מן הפשפש של בית המוקד לעזרה (moked_door_azara, T-228) ומתפצלות –
#   כת מזרחית פונה מזרחה (+x) וכת מערבית פונה מערבה (−x), במעבר שבין כותל העזרה הצפוני להיכל. כל כהן – הגוף של kohen_B
#   (3.5 אמות, יחפים, בגדי כהונה: כתונת, אבנט, מגבעת; בלי פנים מזוהות) בלי העצים, ובידיו אבוקה: מקל ובראשו להבה ואור נקודתי.
#   מספר הכהנים בכל כת אינו מפורש – הנחת מודל (ארבעה). צורת האבוקה – החלטת עיצוב, בלי מקור.
# T-235: תמיד א,ד – יורד לרצפה, הופך פניו לצפון, הולך במזרח הכבש כעשר אמות וצובר את הגחלים על הרצפה "רחוק מן הכבש שלשה טפחים"
#   (רמב"ם תמידין ומוספין ב,יב – אומת מול data/texts, לילה ל: "רחוק מן הכבש שלשה טפחים"). 3 טפחים = 0.5 אמה (אמה בת 6 טפחים – M142). ערימה קטנה של גחלים כבויים/אפר,
#   שפתה המערבית 0.5 אמה מזרחה מפני הכבש המזרחיים, ו"כעשר אמות" צפונה מרגלי הכבש (הנחת מודל לנקודת המוצא, כמו avoda_path).
# ארכיון: אין גאומטריה של v40 שהוחלפה – נוצר האוסף archive_v40 (ריק, עם הערה) לפי הנוהג.
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene

def bbox(o):
    v = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]

arc = D.collections.get('archive_v40') or D.collections.new('archive_v40')
arc['note'] = 'v41: לא הוחלפה גאומטריה של v40 – נוספו כתות האבוקות (T-272) ומקום צבירת הגחלים (T-235) בלבד'
arc.hide_render = True

def mat(name, col, rough=0.6, emit=None, strength=0.0):
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = strength
    return m

WOOD = mat('avuka_wood_v41', (0.23, 0.14, 0.07), 0.8)
FLAME = mat('avuka_flame_v41', (1.0, 0.55, 0.15), 0.5, (1.0, 0.5, 0.12), 25.0)
ASH = mat('deshen_ash_v41', (0.16, 0.15, 0.14), 0.95)

def mesh_obj(name, bm, mats, coll):
    me = D.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = D.objects.new(name, me); coll.objects.link(o); return o

# ---------- T-272: אב-טיפוס "kohen_avuka" ----------
protos = D.collections.get('kohen_protos') or D.collections.new('kohen_protos')
KB = D.collections['kohen_B']
cA = D.collections.get('kohen_avuka')
if cA is None:
    cA = D.collections.new('kohen_avuka'); protos.children.link(cA)
    for o in KB.objects:
        if not o.name.startswith('log'): cA.objects.link(o)
    HY, HZ = -0.66, 2.50                      # הידיים לפנים (כמו v27)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.06, radius2=0.075, depth=2.0,
                          matrix=Matrix.Translation((0.0, HY - 0.05, HZ + 0.55)))
    mesh_obj('avuka_stick_v41', bm, [WOOD], cA)['T'] = 'T-272'
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.17, radius2=0.0, depth=0.55,
                          matrix=Matrix.Translation((0.0, HY - 0.05, HZ + 1.82)))
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.15, matrix=Matrix.Translation((0.0, HY - 0.05, HZ + 1.62)))
    fl = mesh_obj('avuka_flame_v41', bm, [FLAME], cA); fl['T'] = 'T-272'; fl['source'] = 'תמיד א,ג – "ואבוקות של אור בידם"'
    ld = D.lights.new('avuka_light_v41', 'POINT'); ld.energy = 120.0; ld.color = (1.0, 0.62, 0.3); ld.shadow_soft_size = 0.3
    lo = D.objects.new('avuka_light_v41', ld); lo.location = (0.0, HY - 0.25, HZ + 1.75); cA.objects.link(lo)
cA.hide_render = False

# ---------- הכתות: מיקום על הרצפה בקרן ray_cast ----------
dg = bpy.context.evaluated_depsgraph_get()
door_a, door_b = bbox(D.objects['moked_door_azara'])
door_x = (door_a[0] + door_b[0]) / 2; wall_y = door_a[1]          # פני הכותל הצפוני של העזרה (≈103.2)
def floor_z(x, y):
    hit, loc, n, i, ob, mw = sc.ray_cast(dg, Vector((x, y, 60.0)), Vector((0, 0, -1)))
    return (loc.z, ob.name) if hit else (16.0, None)
kc = D.collections.get('kitot_v41') or D.collections.new('kitot_v41')
if kc.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(kc)
for o in list(kc.objects): D.objects.remove(o, do_unlink=True)
FORM = {   # (dx מן הפשפש, dy מן הכותל) – שני טורים, ארבעה בכל כת; פונים לכיוון ההליכה
    'E': dict(rot=math.pi / 2, pts=[(6.0, -3.2), (8.5, -5.4), (11.0, -3.0), (13.5, -5.2)]),
    'W': dict(rot=-math.pi / 2, pts=[(-6.0, -3.4), (-8.5, -5.2), (-11.0, -3.1), (-13.5, -5.3)]),
}
placed = []
for side, F in FORM.items():
    for i, (dx, dy) in enumerate(F['pts'], 1):
        x, y = door_x + dx, wall_y + dy; z, ob = floor_z(x, y)
        e = D.objects.new('kohen_kita_%s_%d' % (side, i), None)
        e.instance_type = 'COLLECTION'; e.instance_collection = cA
        e.location = (x, y, z); e.rotation_euler = (0, 0, F['rot'] + (0.06 if i % 2 else -0.05))
        e['T'] = 'T-272'; e['version'] = 'v41'; e['holds'] = 'kohen_avuka'
        e['title_he'] = 'הכת %s – בודקים באבוקות עד מקום עושי חביתין' % ('המזרחית' if side == 'E' else 'המערבית')
        e['source'] = 'תמיד א,ג (אומת); מספר הכהנים בכת – הנחת מודל'
        e['height_amot'] = 3.5; e['floor_obj'] = ob or ''
        kc.objects.link(e); placed.append((e.name, round(x, 2), round(y, 2), round(z, 2), ob))
for p in placed: print('KITA', p)

# ---------- T-235: מקום צבירת הגחלים ----------
kev = D.objects['kevesh__m_ffffff_0.00_1.00_tex']; ka, kb = bbox(kev)
dg = bpy.context.evaluated_depsgraph_get()
yc = ka[1] + 10.0                                            # "כעשר אמות" מרגלי הכבש צפונה (הנחת מודל לנקודת המוצא)
hit, loc, n, i, ob, mw = sc.ray_cast(dg, Vector((kb[0] + 3.0, yc, 18.0)), Vector((-1, 0, 0)))   # פני הכבש המזרחיים בגובה הרצפה
x_face = loc.x if hit else kb[0]
TEFACH = 1.0 / 6.0; GAP = 3 * TEFACH; R = 0.45
zf, fob = floor_z(x_face + GAP + R, yc)
old = D.objects.get('makom_hadeshen_gechalim')
if old: D.objects.remove(old, do_unlink=True)
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=R)
for v in bm.verts:
    v.co.z = max(v.co.z, 0.0) * 0.5                          # ערימה נמוכה
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
for v in bm.verts: v.co += Vector((x_face + GAP + R, yc, zf))
h = mesh_obj('makom_hadeshen_gechalim', bm, [ASH], sc.collection)
h['T'] = 'T-235'; h['version'] = 'v41'; h['measure'] = 'M142'
h['title_he'] = 'מקום צבירת הגחלים – במזרח הכבש, רחוק מן הכבש שלשה טפחים'
h['source'] = 'תמיד א,ד; רמב"ם תמידין ומוספין ב,יב (אומת מול data/texts, לילה ל)'
h['gap_from_kevesh_amot'] = round(GAP, 4); h['kevesh_face_x'] = round(x_face, 3)
h['note'] = '"כעשר אמות" – נמדד מרגלי הכבש צפונה (הנחת מודל לנקודת המוצא). שם נותנים גם מוראת העוף ודישון המזבח הפנימי והמנורה (תמיד א,ד).'
print('DESHEN face', round(x_face, 3), 'hit', ob.name if hit else None, 'center', round(x_face + GAP + R, 3), round(yc, 2), round(zf, 2), fob)

sc['model_version'] = 'v41'
bpy.ops.wm.save_mainfile(filepath=f)
print('BUILT v41', f)
