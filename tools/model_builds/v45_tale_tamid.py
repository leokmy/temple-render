# v45 – טלה התמיד של שחר ברגע שלפני השחיטה (T-320). סוכן א, לילה יב, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v45_tale_tamid.py work/model.blend   (שומר את הקובץ במקומו)
#
# המקורות (data/shechita_tamid_t320.json – לשון אומתה ב-lashon_verified):
#   תמיד ד,א – "לא היו כופתין את הטלה, אלא מעקדין אותו"; "ראשו לדרום ופניו למערב"; "השוחט עומד במזרח ופניו למערב";
#   "של שחר היה נשחט על קרן צפונית מערבית על טבעת שניה". רמב"ם תמידין ומוספין א,י–יא (אוחזין ידיו ורגליו; המקום).
# החלטות מיכאל: אין דם (אין סכין בתקריב, אין כלי קבלה, אין חומר אדום); כהנים 3.5 אמות, יחפים, בבגדי כהונה, בלי פנים מזוהות
#   (אב-הטיפוס kohen_omed של v42, כמו בפייס).
# מה נוסף (אוסף tamid_shechita_v45):
#   tale_tamid – טלה שוכב על צדו השמאלי (הצד – הנחת מודל) על רצפת מקום הטבעות (z=16.02), גבו למזרח ורגליו למערב, ראשו בקצה הדרומי והחרטום מופנה
#     למערב. אורך הגוף כ-1.8 אמה (הנחת מודל – טלה בן שנה). בלי חבל ובלי קשר ("מעקדין", לא "כופתין").
#   המקום: ראש הטלה על הטבעת המערבית שבשורה השנייה מן הדרום (‎-82.97, 69.0) – "טבעת שניה" כהנחת המודל של avoda_path
#     ("השורה השנייה מן הדרום; הקרן הצפונית-מערבית – צד מערב"); תחנת avoda_path עודכנה לנקודה זו (הייתה ‎-80.55, 65.95 –
#     בין הטבעות). צפונית-מערבית למרכז המזבח (R02 ב-data/directions.json).
#   kohen_shochet_tamid – ממזרח לצוואר הטלה, פניו למערב.
#   kohen_ochez_tamid_N (רגלי הטלה האחוריות, מצפון, פניו לדרום), kohen_ochez_tamid_W (ידיו, ממערב, פניו למזרח) –
#     "אוחזין ידיו ורגליו" (רמב"ם). התנוחה – עמידה של אב-הטיפוס (הנחת מודל לאנימטיק; אין אב-טיפוס כורע).
# measure_guard – בלוק v45 (5 בדיקות): הטלה במקום הטבעות בצפון-מערב המזבח, ראשו לדרום, פניו למערב, השוחט ממזרח ופניו
#   למערב, אין חומר אדום/דם באוסף.
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if D.collections.get('tamid_shechita_v45'):
    print('already v45'); sys.exit(0)

col = D.collections.new('tamid_shechita_v45'); sc.collection.children.link(col)
col['source'] = 'תמיד ד,א; רמב"ם תמידין ומוספין א,י–יא (T-320, v45)'
RX, RY = -82.97, 69.0                 # הטבעת המערבית בשורה השנייה מן הדרום (tabaot__m_444444: 4 שורות × 6, y=63.5/69/74.5/80)
PX, PY, Z0 = RX + 0.12, RY + 0.25, 16.02   # מקום הגוף: הראש (-0.12, -0.28 מקומי) על הטבעת

def mat(name, rgb, rough):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if 'Sheen Weight' in b.inputs: b.inputs['Sheen Weight'].default_value = 0.6
    return m
WOOL = mat('m_tale_wool', (0.80, 0.76, 0.66), 0.95)
DARK = mat('m_tale_hoof', (0.16, 0.13, 0.11), 0.7)

bm = bmesh.new()
def ellipsoid(c, r, rot=None, mi=0):
    g = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    vs = g['verts']
    for v in vs:
        p = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
        if rot: p = rot @ p
        v.co = p + Vector(c)
    for fc in {fc for v in vs for fc in v.link_faces}: fc.material_index = mi
def cyl(a, b, rad, mi=0):
    a, b = Vector(a), Vector(b); d = b - a
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=rad, radius2=rad * 0.8, depth=d.length)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    for v in g['verts']: v.co = q @ v.co + (a + b) / 2
    for fc in {fc for v in g['verts'] for fc in v.link_faces}: fc.material_index = mi

# מקומי: x מערב(-)/מזרח(+), y צפון(+). הגוף לאורך y, צפונית לצוואר; שוכב על צדו – גבו במזרח (x+), רגליו במערב (x-)
BY = 0.95                              # מרכז הגוף צפונית לצוואר
ellipsoid((0.05, BY, 0.36), (0.36, 0.92, 0.34))                 # הגוף
ellipsoid((0.0, 0.05, 0.40), (0.24, 0.30, 0.22))                # הצוואר
ellipsoid((-0.12, -0.28, 0.42), (0.26, 0.20, 0.19))             # הראש – בקצה הדרומי
ellipsoid((-0.42, -0.30, 0.38), (0.16, 0.12, 0.11))             # החרטום – למערב ("פניו למערב")
ellipsoid((-0.50, -0.30, 0.37), (0.05, 0.06, 0.05), mi=1)       # האף
for s in (-1, 1):
    ellipsoid((-0.02, -0.28 + s * 0.20, 0.55), (0.06, 0.15, 0.04), Matrix.Rotation(s * 0.5, 3, 'X'))  # אוזניים
# רגליים: מן הגוף מערבה (שוכב על צדו), מקופלות מעט – הקדמיות ליד הצוואר, האחוריות בצפון
for (y0, ex) in ((0.35, -0.10), (0.55, -0.05), (1.45, 0.0), (1.62, 0.05)):
    cyl((-0.22, y0, 0.22), (-0.78, y0 + ex - 0.12, 0.12), 0.07)
    cyl((-0.78, y0 + ex - 0.12, 0.12), (-0.92, y0 + ex - 0.12, 0.10), 0.06, mi=1)   # פרסה
ellipsoid((0.02, BY + 0.95, 0.40), (0.08, 0.14, 0.07))          # זנב

me = D.meshes.new('tale_tamid'); bm.to_mesh(me); bm.free()
me.materials.append(WOOL); me.materials.append(DARK)
for p in me.polygons: p.use_smooth = True
o = D.objects.new('tale_tamid', me); col.objects.link(o)
o.location = (PX, PY, Z0)
o['head_dir'] = 'south'; o['face_dir'] = 'west'; o['source'] = 'תמיד ד,א ("ראשו לדרום ופניו למערב")'
o['head_local'] = (-0.12, -0.28, 0.42); o['muzzle_local'] = (-0.42, -0.30, 0.38); o['body_local'] = (0.05, BY, 0.36)

kc = D.collections['kohen_omed']
def kohen(name, x, y, rz, role):
    k = D.objects.new(name, None); k.instance_type = 'COLLECTION'; k.instance_collection = kc
    k.location = (x, y, Z0); k.rotation_euler = (0, 0, rz); k['role'] = role
    col.objects.link(k); return k
# אב-הטיפוס פונה ל-‎-y ב-rz=0; פנים (sin rz, -cos rz)
kohen('kohen_shochet_tamid', PX + 1.55, PY - 0.05, -math.pi / 2, 'השוחט – עומד במזרח ופניו למערב (תמיד ד,א)')
kohen('kohen_ochez_tamid_N', PX - 0.25, PY + 2.75, 0.0, 'אוחז ברגליו – מצפון (רמב"ם תמידין ומוספין א,י; הנחת מודל למקום)')
kohen('kohen_ochez_tamid_W', PX - 1.8, PY + 0.55, math.pi / 2, 'אוחז בידיו – ממערב (רמב"ם תמידין ומוספין א,י; הנחת מודל למקום)')

sc['model_version'] = 'v45'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
print('saved v45', f)
