# v68 – פנים מט לחללי הבית (T-857), רצפת העלייה ושני כלונסות של ארז בפתחה של עלייה (T-858),
#       כלונסות עגולות ושרשרות של זהב בתקרת האולם (T-865).
# סוכן א, לילה מא, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v68_aliya_shalshelot_mat.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-857 (אסתטי, בלי שינוי מידה): פאות הבית שבתוך x ‎-209..‎-125, y 10..95 (התאים, המסבה, גגות התאים, בית הורדת המים,
#   העלייה) מקבלות חומר נפרד bayit_pnim_mat_v68 – אותו שיש, roughness 0.85 (בלי השתקפות חדה של נקודות האור).
#   פני הבית מבחוץ (על מישורי הגבול) ופאות חלל ההיכל – לא משתנים. חומר מכסה לחתך: chatach_cap_v68 (render_frames "cap").
# T-858: מידות ד,ה: "ובפתחה של עלייה היו שני כלונסות של ארז, שבהן היו עולין לגגה של עלייה";
#   תוי"ט שם בשם הר"ש: "זקופות למעלה כלפי גג הבית ובין הכלונסות שליבות". רמב"ם בית הבחירה ד (העלייה).
#   - רצפת העלייה: עד v67 החלל שמעל ההיכל ירד עד z 63 (ראש ההיכל), והסף של פתחה של עלייה ב-z 67. לפי מידות ד,ו
#     (ההיכל 40 ⇐ 62, "ואמה כיור, ואמתים בית דלפה, ואמה תקרה, ואמה מעזיבה" ⇐ 67; M161–M164) – לוח aliyah_maaziva_v68
#     מ-63 עד 67 בכל רוחב החלל (x ‎-192..‎-131, y 35..55). עכשיו רצפת העלייה בגובה הסף.
#   - שני כלונסות ארז זקופים מאחורי הפתח (x ‎-155.6, ‎-152.4; y 35.6), מרצפת העלייה (67) עד תקרת החלל במודל (109),
#     ובין הכלונסות שליבות כל אמה (68.5..107.5). עובי הכלונס (רדיוס 0.35), השליבות (רדיוס 0.09, אמה) – הנחת מודל, בלי
#     מספר בקטלוג. ארבעה מקורות אור עמומים בתוך העלייה (תאורת צילום, לא משתקפים) – כדי שהשוט יעבור visual_qa.
# T-865: מידות ג,ח: "וכלונסות של ארז היו קבועין מכתלו של היכל לכתלו של אולם, כדי שלא יבעט"; "ושרשרות של זהב היו
#   קבועות בתקרת האולם, שבהן פרחי כהונה עולין ורואין את העטרות". כסף משנה בית הבחירה א,ט; תוי"ט מידות ג,ח – מונחות.
#   - klonsaot_arez_S/N (v58) – עכשיו קורות עגולות (רדיוס 0.3) באותו מקום ובאותו אורך (נוגעות בשני הכתלים – T-709).
#   - shalshelot_zahav_v68_1..4: ארבע שרשרות זהב מתקרת האולם (z 62) עד אמה וחצי מן הרצפה, באמצע עומק האולם (x ‎-119.5),
#     בצדדים (y 12, 24, 66, 78) – הרחק מפתח האולם (y 35..55) ומפתח ההיכל. המספר, המקום והאורך – הנחת מודל, בלי מספר בקטלוג.
#  אין שינוי במידה קיימת.
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v68': print('already v68'); sys.exit(0)
assert sc.get('model_version') == 'v67', sc.get('model_version')


def box(bm, a, b):
    vs = [bm.verts.new((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[k] for k in q])


def obj_from_bm(name, bm, mats, props=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = D.objects.new(name, me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    if props:
        for k, v in props.items(): o[k] = v
    return o


def cyl(bm, a, b, r, seg=20):
    a = Vector(a); b = Vector(b); ax = (b - a); L = ax.length; d = ax.normalized()
    rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    m = Matrix.Translation(a) @ rot
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=L,
                                matrix=m @ Matrix.Translation((0, 0, L / 2)))
    return res


# ================= T-857: חומר מט לפנים =================
bay = D.objects['bayit__m_ffffff_0.00_0.60_tex']
base = bay.data.materials[0]
pm = base.copy(); pm.name = 'bayit_pnim_mat_v68'
bsdf = pm.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Roughness'].default_value = 0.85
for k in ('Coat Weight', 'Specular IOR Level'):
    if k in bsdf.inputs: bsdf.inputs[k].default_value = 0.0 if k == 'Coat Weight' else 0.25
for l in pm.node_tree.links:          # רעש מרקם שמחובר ל-Roughness – מנותק, כדי שהמט יהיה אחיד
    if l.to_socket == bsdf.inputs['Roughness']: pm.node_tree.links.remove(l)
bay.data.materials.append(pm); MI = len(bay.data.materials) - 1
mw = bay.matrix_world; n_in = 0
for p in bay.data.polygons:
    c = mw @ p.center
    inside = -208.95 < c.x < -125.05 and 10.05 < c.y < 94.95 and 22.05 < c.z < 115.9
    heichal = -198.05 <= c.x <= -124.9 and 34.95 <= c.y <= 55.05 and 21.9 <= c.z <= 63.05
    if inside and not heichal: p.material_index = MI; n_in += 1
print('T-857 interior faces ->', n_in)
cap = D.materials.new('chatach_cap_v68')
cb = cap.node_tree.nodes['Principled BSDF']; cb.inputs['Base Color'].default_value = (0.30, 0.28, 0.25, 1); cb.inputs['Roughness'].default_value = 0.95
cap['use'] = 'render_frames cut cap (T-857)'; cap.use_fake_user = True

# ================= T-858: רצפת העלייה, כלונסות ושליבות =================
bm = bmesh.new(); box(bm, (-192.02, 34.98, 62.98), (-130.98, 55.02, 67.0))
fl = obj_from_bm('aliyah_maaziva_v68', bm, [base], dict(
    title_he='רצפת העלייה', entry_id='aliyat_haheichal', info='aliyat_haheichal', measure_id='M161–M164',
    source='מידות ד,ו "ואמה כיור, ואמתים בית דלפה, ואמה תקרה, ואמה מעזיבה" – 62→67; הסף של פתחה של עלייה ב-67 (v67)'))
for p in fl.data.polygons: p.use_smooth = False
arez = D.materials.get('arez_klonsaot_v58')
PX = (-155.6, -152.4); PY = 35.6; Z0, Z1 = 67.0, 109.0
bm = bmesh.new()
for x in PX: cyl(bm, (x, PY, Z0), (x, PY, Z1), 0.35, 24)
nr = 0; z = 68.5
while z < Z1 - 1.0:
    cyl(bm, (PX[0] + 0.3, PY, z), (PX[1] - 0.3, PY, z), 0.09, 10); nr += 1; z += 1.0
obj_from_bm('aliyah_klonsaot_v68', bm, [arez], dict(
    title_he='שני כלונסות של ארז בפתחה של עלייה', entry_id='aliyat_haheichal', info='aliyat_haheichal',
    source='מידות ד,ה "ובפתחה של עלייה היו שני כלונסות של ארז, שבהן היו עולין לגגה של עלייה"; תוי"ט שם (הר"ש): "ובין הכלונסות שליבות"',
    model_assumption='רדיוס 0.35, שליבה כל אמה (%d), מ-67 עד תקרת החלל 109 – הנחת מודל, בלי מספר בקטלוג' % nr, rungs=nr))
print('T-858 rungs', nr)
for k, p in enumerate([(-154.0, 37.5, 70.5), (-154.0, 47.0, 74.0), (-170.0, 45.0, 74.0), (-140.0, 45.0, 74.0)]):
    ld = D.lights.new('L_aliya_v68_%d' % k, 'POINT'); ld.energy = 260.0; ld.color = (1.0, 0.76, 0.52); ld.shadow_soft_size = 1.5
    lo = D.objects.new('L_aliya_v68_%d' % k, ld); lo.location = p; sc.collection.objects.link(lo); lo.visible_glossy = False

# ================= T-865: כלונסות עגולות ושרשרות זהב באולם =================
for n in ('klonsaot_arez_S', 'klonsaot_arez_N'):
    o = D.objects[n]; bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo_ = [min(v[i] for v in bb) for i in range(3)]; hi_ = [max(v[i] for v in bb) for i in range(3)]
    yc = (lo_[1] + hi_[1]) / 2; zc = (lo_[2] + hi_[2]) / 2
    bm = bmesh.new(); cyl(bm, (lo_[0], yc, zc), (hi_[0], yc, zc), 0.3, 28)
    inv = o.matrix_world.inverted(); bmesh.ops.transform(bm, matrix=inv, verts=bm.verts)
    old = o.data; me = D.meshes.new(n + '_v68'); bm.to_mesh(me); bm.free()
    for m in old.materials: me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o.data = me; o['round_v68'] = 'קורה עגולה (T-865; תוי"ט מידות ג,ח – מונחות)'
    if old.users == 0: D.meshes.remove(old)
gold = D.objects['heichal__m_e0a82a_0.90_0.24_'].data.materials[0]
CH_X = -119.5; CH_Y = (12.0, 24.0, 66.0, 78.0); ZT, ZB = 62.0, 23.5; STEP = 0.3
for k, y in enumerate(CH_Y):
    bm = bmesh.new(); z = ZT - 0.15; i = 0
    while z > ZB:
        # טבעת: מעגל בעובי 0.03 סביב טבעת מוארכת (חצי ציר 0.10 x 0.20)
        ring = []
        NU, NV = 12, 6
        for u in range(NU):
            a = 2 * math.pi * u / NU
            cx, cz = 0.10 * math.cos(a), 0.20 * math.sin(a)
            tx, tz = -0.10 * math.sin(a), 0.20 * math.cos(a); tl = math.hypot(tx, tz); nx, nz = tz / tl, -tx / tl
            ring.append([bm.verts.new(Vector((cx + 0.03 * math.cos(2 * math.pi * v / NV) * nx,
                                                0.03 * math.sin(2 * math.pi * v / NV),
                                                cz + 0.03 * math.cos(2 * math.pi * v / NV) * nz))) for v in range(NV)])
        R = Matrix.Rotation(math.pi / 2 if i % 2 else 0.0, 4, 'Z'); T = Matrix.Translation((CH_X, y, z))
        for rr in ring:
            for v in rr: v.co = T @ R @ v.co
        for u in range(NU):
            for v in range(NV):
                bm.faces.new((ring[u][v], ring[(u + 1) % NU][v], ring[(u + 1) % NU][(v + 1) % NV], ring[u][(v + 1) % NV]))
        z -= STEP; i += 1
    o = obj_from_bm('shalshelot_zahav_v68_%d' % (k + 1), bm, [gold], dict(
        title_he='שרשרות של זהב בתקרת האולם', entry_id='malteraot', info='malteraot',
        source='מידות ג,ח "ושרשרות של זהב היו קבועות בתקרת האולם, שבהן פרחי כהונה עולין ורואין את העטרות"',
        model_assumption='ארבע שרשרות, x -119.5, y %s, מ-62 עד 23.5 – הנחת מודל, בלי מספר בקטלוג' % (CH_Y,), links=i))
    print('chain', k + 1, 'links', i)

sc['model_version'] = 'v68'
sc['v68_note'] = 'T-857 bayit_pnim_mat_v68 (%d faces) + chatach_cap_v68; T-858 aliyah_maaziva_v68, aliyah_klonsaot_v68 (%d rungs), L_aliya_v68_*; T-865 round klonsaot, shalshelot_zahav_v68_1..4' % (n_in, nr)
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v68')
