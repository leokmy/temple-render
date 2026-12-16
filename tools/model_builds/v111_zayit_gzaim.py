# v111 – סבב הענן, 16.12.2026 08:50. מראה בלבד; שום מידה ממקור לא שונתה. רק צורת גזעי עצי הזית שעל ההרים סביב (לא מידה ממקור).
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v111_zayit_gzaim.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 11 (הר הזיתים): 1500 גזעי הזית (city_zayit_geza_v97) הם מנסרות משושות ישרות (רדיוס 0.5→0.35) – "מקלות".
# התיקון: כל גזע מוחלף בגזע מעוקל: 6 טבעות בנות 8 צלעות לאורך קו מרכז מתפתל (סטייה עד 0.45 באמצע, 0 בקצוות),
#   בסיס מתרחב (רדיוס 0.55–0.70) ומתחדד ל-0.28, רדיוס כל קודקוד ±12% (קליפה מחורצת), ועוד ענף צדדי אחד (רדיוס 0.22→0.12)
#   שיוצא בגובה 45–60% ועולה אל תחתית הצמרת. תחתית הגזע וראשו באותו z בדיוק כמו קודם – הגובה לא שונה; הצמרות לא נגעו.
#   הקליפה: אפורה-חומה (זית), חספוס 0.95, בליטת רעש 0.6. זרע אקראי קבוע (111).
import bpy, sys, random, math
from mathutils import Vector
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v111': print('already v111'); sys.exit(0)
assert sc.get('model_version') == 'v110', sc.get('model_version')
o = bpy.data.objects['city_zayit_geza_v97']; me = o.data
assert len(me.vertices) == 18000 and len(me.polygons) == 9000
rng = random.Random(111)
trunks = []
for i in range(0, 18000, 12):
    b = [me.vertices[i + k].co for k in range(6)]; t = [me.vertices[i + 6 + k].co for k in range(6)]
    cb = sum(b, Vector()) / 6; ct = sum(t, Vector()) / 6
    trunks.append((cb.copy(), ct.copy()))
S = 8; R = 6
verts = []; faces = []
def tube(pts, radii, jit):
    base = len(verts)
    for (p, r) in zip(pts, radii):
        ph = rng.uniform(0, 6.283)
        for k in range(S):
            a = 2 * math.pi * k / S + ph * 0
            rr = r * (1 + rng.uniform(-jit, jit))
            verts.append((p.x + math.cos(a) * rr, p.y + math.sin(a) * rr, p.z))
    n = len(pts)
    for j in range(n - 1):
        for k in range(S):
            a = base + j * S + k; b2 = base + j * S + (k + 1) % S
            faces.append([a, b2, b2 + S, a + S])
    faces.append([base + (n - 1) * S + k for k in range(S)])  # מכסה עליון
for cb, ct in trunks:
    h = ct.z - cb.z
    amp = min(0.45, 0.12 * h) ; ang = rng.uniform(0, 6.283); ang2 = ang + rng.uniform(1.2, 2.2)
    pts = []; radii = []
    r0 = rng.uniform(0.55, 0.70)
    for j in range(R):
        t = j / (R - 1)
        s1 = math.sin(math.pi * t) * amp; s2 = math.sin(2 * math.pi * t) * amp * 0.5
        pts.append(Vector((cb.x + math.cos(ang) * s1 + math.cos(ang2) * s2, cb.y + math.sin(ang) * s1 + math.sin(ang2) * s2, cb.z + h * t)))
        radii.append(r0 + (0.28 - r0) * t ** 0.7 + (0.12 if j == 0 else 0))
    tube(pts, radii, 0.12)
    if h > 1.5:
        t0 = rng.uniform(0.45, 0.60); j0 = int(t0 * (R - 1))
        p0 = pts[j0]; ba = rng.uniform(0, 6.283); reach = min(1.4, 0.35 * h)
        bp = [p0, p0 + Vector((math.cos(ba) * reach * 0.5, math.sin(ba) * reach * 0.5, 0)) , Vector((p0.x + math.cos(ba) * reach, p0.y + math.sin(ba) * reach, ct.z))]
        bp[1].z = p0.z + (ct.z - p0.z) * 0.55
        tube(bp, [0.22, 0.17, 0.12], 0.08)
mat = me.materials[0]
me.clear_geometry(); me.from_pydata(verts, [], faces); me.update()
me.materials.clear(); me.materials.append(mat)
for p in me.polygons: p.use_smooth = True
nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value = (0.17, 0.155, 0.13, 1.0)
bs.inputs['Roughness'].default_value = 0.95
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.name = 'v111_klipa'; nz.inputs['Scale'].default_value = 6.0; nz.inputs['Detail'].default_value = 8.0
bu = nt.nodes.new('ShaderNodeBump'); bu.name = 'v111_bump'; bu.inputs['Strength'].default_value = 0.6
nt.links.new(nz.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], bs.inputs['Normal'])
o['v111'] = 'finding 11: each trunk = bent, flared 8-sided tube + one side branch; same base/top z; look only'
sc['model_version'] = 'v111'
bpy.ops.wm.save_mainfile(filepath=f)
print('v111 saved', len(me.vertices), len(me.polygons))
