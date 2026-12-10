# v69 מתוקן (v69b) – שני השולחנות שבאולם (T-844): ריבועים שחורים בראשי הרגליים בריצה 48501003238 (תיבות חופפות
#   ברשת אחת + recalc_face_normals הפך פאות), והשולחן של זהב נראה כעץ בהיר באור האולם.
# סוכן א, לילה מב, 10.12.2026. בלי שינוי מידה ובלי שינוי מקום (מנחות יא,ז; שקלים ו,ד – כמו v69).
# שימוש: python3 -I tools/model_builds/v69b_shulchanot_tikun.py work/model.blend
import bpy, bmesh, sys
from mathutils import Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
assert sc.get('model_version') == 'v69', sc.get('model_version')
if sc.get('v69b'): print('already v69b'); sys.exit(0)

gz = D.materials.new('zahav_shulchan_ulam_v69b'); gz.use_nodes = True
b = gz.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.80, 0.52, 0.16, 1); b.inputs['Metallic'].default_value = 1.0
b.inputs['Roughness'].default_value = 0.22
X0, X1, ZF, H = -124.9, -123.9, 22.0, 1.5


def cube(bm, a, c):
    """תיבה נפרדת עם נורמלים כלפי חוץ (create_cube), בלי recalc על כל הרשת."""
    sx, sy, sz = (c[0] - a[0]), (c[1] - a[1]), (c[2] - a[2])
    m = Matrix.Translation(((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (a[2] + c[2]) / 2)) @ Matrix.Diagonal((sx, sy, sz, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


for name, y0, y1, mat in (('shulchan_shayish_ulam_v69', 36.6, 38.6, D.materials['shayish_shulchan_ulam_v69']),
                          ('shulchan_zahav_ulam_v69', 51.4, 53.4, gz)):
    o = D.objects[name]; bm = bmesh.new(); TT = 0.12; LG = 0.12; ins = 0.06
    cube(bm, (X0, y0, ZF + H - TT), (X1, y1, ZF + H))                                  # הטבלא
    cube(bm, (X0 + ins, y0 + ins, ZF + H - TT - 0.14), (X1 - ins, y1 - ins, ZF + H - TT - 0.002))   # מסגרת
    for xa in (X0 + ins + 0.01, X1 - ins - LG - 0.01):
        for ya in (y0 + ins + 0.01, y1 - ins - LG - 0.01):
            cube(bm, (xa, ya, ZF), (xa + LG, ya + LG, ZF + H - TT - 0.14 - 0.002))           # רגליים – עד המסגרת, לא בתוכה
    inv = o.matrix_world.inverted(); bmesh.ops.transform(bm, matrix=inv, verts=bm.verts)
    old = o.data; me = D.meshes.new(name + '_v69b'); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    for p in me.polygons: p.use_smooth = False
    o.data = me
    if old.users == 0: D.meshes.remove(old)
sc['v69b'] = 'tables rebuilt with outward normals (create_cube), gold zahav_shulchan_ulam_v69b'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v69b')
