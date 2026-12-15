# v92 – סוכן המודל, סבב תחנה 15.12.2026 19:34 (תחנת Windows). מראה בלבד ופרטים שאין להם מידה; שום מידה מקורית לא שונתה.
# שימוש: python -X utf8 -I tools/model_builds/v92_even_kiyor_choma.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# ממצאים מבדיקת ריצת החווה 49598300040 (רונדרה על v89; חיתוכים ב-temple-station/review_1934):
# 1. limestone_warm (15 עצמים: רצפת הר הבית har__, רצפת עזרת הנשים en__, החיל, העיר, המטבחיים, רצפת האולם ועוד) – כתום ורווי מדי:
#    ב-TP02 רצפה בשמש (168,129,86), בצל (66,53,42) חום בוצי. הסיבה: מרקם השיש (ממוצע 177,157,122) ברוויה מלאה, כפול גוון
#    (1.0,0.93,0.82), כפול מרקם האבן ההרודיאנית ×1.45 ב-85% – בסך הכול צבע בסיס לינארי כ-(0.35,0.21,0.08), יחס כחול/אדום 0.23.
#    אין בחומר הזה מישקים (אין Brick ואין מתכתיות), ולכן אין מה לתקן במישקים, בשונה מ-azara_pavement_slabs ב-v91.
#    התיקון: אבן ירושלמית חיוורת – שני המרקמים בפחות רוויה, בהיר יותר, גוון כמעט נייטרלי, ווריאציה רחבה של שמנת/אפור (רעש גדול),
#    וחספוס מט (0.58–0.86). צבע בסיס משוער כ-(0.43,0.38,0.30), יחס כחול/אדום כ-0.7.
# 2. TP11b – ראש חומת עזרת הנשים המזרחית (engate__, x 107–112, z 31) נראה כרצועה שחורה.
#    הסיבה (נמצאה בהטלת קרניים מהמצלמה [140,45,90] לפיקסלים השחורים, ובבסיס data/coplanar_baseline.json – 12 זוגות
#    "en__m_e0a82a | engate"): פאה עליונה של "כרכוב הזהב" en__m_e0a82a_0.90_0.24_ (ארבע תיבות, z 29.8–31.0, בולטות 0.6 אמה)
#    יושבת בדיוק במישור ראש החומה (31.0). שתי פאות חופפות – קרני הצל והשמים יוצאות מן האבן ונחסמות בפאת הזהב – שחור (z-fighting).
#    בשאר שלוש החומות ראש החומה ב-30.99 ולכן אין שם חפיפה.
#    התיקון: רק הפאה העליונה של התיבה המזרחית של הכרכוב יורדת 5 ס"מ (31.0 -> 30.95), אל תוך החומה. גובה החומה (engate 31.0) לא זז;
#    הכרכוב אינו מידה מקורית (מיבוא המודל המקורי, בלי מקור). ראש החומה נראה עכשיו אבן (limestone_ashlar), ושולי הזהב נשארים.
# 3. TP11b – "משולש/שברון" לבן מרחף מימין לאולם: העצם part__m_f4f1ea_0.00_0.80_ (68 משולשים, זוגות בצורת V, פזורים בשמים
#    בגובה 60–134 מעל כל הר הבית; הפגיעה בקרן במרחק 13.6 אמה מן המצלמה, ב-(135,56,84)). זה "להקת ציפורים" מן המודל המקורי
#    (info=part), בלי מקור ובלי צורה – measure_guard ו-consistency_check כבר מדלגים עליו. מוסתר ברינדור (hide_render; לא נמחק),
#    ונוסף גם לרשימת hide של שוטי הסיור.
# 4. הכיור (TP13) נראה כצעצוע: דלי נחושת מט, דדים כמקלות וכדור עץ גדול על עמוד (המוכני).
#    מקור: יומא ג,י (לז,א) "בן קטין עשה שנים עשר דד לכיור... ואף הוא עשה מוכני לכיור"; תמיד א,ד; ג,ח; זבחים כ,א.
#    - החומר bronze (הכיור, הדדים, וגם המנעולים והפותחות של הפשפש v75 – גם הם נחושת): נחושת מלוטשת ומיושנת – Metallic 1,
#      חספוס משתנה 0.16–0.40, הבדלי גוון של יציקה, וכתמי פטינה כהים-ירקרקים מעטים (לא מתכתיים, מחוספסים). שם החומר נשאר bronze
#      (shot_matrules מחייב אותו לכיור ולדדים). גוף הכיור לא שונה.
#    - הדדים: 12 ברזים יצוקים במקום מקלות – לכל דד בסיס-אוגן צמוד לדופן, צינור מתחדד שקצהו נוטה מטה ושפת פה עבה, ומפתח-פרפר
#      מעליו. שני "איים" לכל דד כמו קודם (measure_guard סופר 24//2 = 12), באותו מקום ובאותם גבולות (רדיוס 2.03–2.56, z 18.28–18.66).
#    - המוכני: צורתו "החלטת עיצוב; אין מידה במקור" (הערת T-163 בעצם). הגלגל – שהיה דסקה עבה ומוחלקת שנראתה ככדור – נבנה מחדש
#      כגלגל כננת: חישוק, טבור ושמונה חישורים, באותו מרכז ובאותו רדיוס (0.75) ועובי (0.24); נוסף תוף חבל על הציר בין העמודים
#      (בתוך גבולות העצם). חומר חדש etz_mukheni_v92: עץ אלון מיושן וכהה (milat_wood המשותף לדלתות לא שונה); החבל chevel_v92.
#      העמודים, הציר והחבל – במקומם ובמידתם.
# 5. דלתות ההיכל החיצונות (TP09b, "גוון עץ חיוור"): החומר שלהן כבר gold_delet_chitzon_v85 (זהב; shot_matrules מחייב זהב –
#    מידות ד,א; יכין שם "שהדלתות של זהב היו"). TP09b רונדר על v87, לפני הזהב PBR של v90 (אז Metallic 0.9 וצבע כהה, ובאור
#    לבן ומפוזר נראה חיוור). אין מה לשנות; נבדק שוב בעין בפנורמה הבאה של האולם.
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v92': print('already v92'); sys.exit(0)
assert sc.get('model_version') == 'v91', sc.get('model_version')
log = []
NOTE = 'v92 (מראה בלבד)'

def islands_of(me):
    par = list(range(len(me.vertices)))
    def fd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for e in me.edges: a, b = fd(e.vertices[0]), fd(e.vertices[1]); par[a] = b
    g = {}
    for i in range(len(par)): g.setdefault(fd(i), []).append(i)
    return list(g.values())

# ---------- 1. limestone_warm ----------
m = bpy.data.materials['limestone_warm']; nt = m.node_tree; N = nt.nodes; L = nt.links
pb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
h = N['Hue/Saturation/Value']
log.append('limestone_warm marble sat/val %.2f/%.2f -> 0.35/1.28' % (h.inputs['Saturation'].default_value, h.inputs['Value'].default_value))
h.inputs['Saturation'].default_value = 0.35; h.inputs['Value'].default_value = 1.28
mu = N['Mix']; assert mu.blend_type == 'MULTIPLY'
log.append('limestone_warm tint %s -> (0.98,0.97,0.95)' % (tuple(round(c, 2) for c in mu.inputs[7].default_value[:3]),))
mu.inputs[7].default_value = (0.98, 0.97, 0.95, 1.0)
# המרקם ההרודיאני: פחות רוויה לפני ההכפלה
ht = N['herod_tex']; vm = N['Vector Math']
hd = N.new('ShaderNodeHueSaturation'); hd.name = 'v92_herod_desat'; hd.location = (ht.location.x + 200, ht.location.y - 150)
hd.inputs['Saturation'].default_value = 0.30; hd.inputs['Value'].default_value = 1.0
lk = [l for l in L if l.to_node == vm and l.from_node == ht]; assert len(lk) == 1
L.remove(lk[0]); L.new(ht.outputs['Color'], hd.inputs['Color']); L.new(hd.outputs['Color'], vm.inputs[0])
log.append('limestone_warm herodian texture saturation -> 0.30')
# וריאציה רחבה שמנת/אפור (רעש גדול לפי מקום), מוכפלת בצבע הסופי
geo = N['Geometry']; hm = N['herod_mul']
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v92_var_noise'; nz.inputs['Scale'].default_value = 0.06
nz.inputs['Detail'].default_value = 3.0; nz.inputs['Roughness'].default_value = 0.55
L.new(geo.outputs['Position'], nz.inputs['Vector'])
cr = N.new('ShaderNodeValToRGB'); cr.name = 'v92_var_ramp'; E = cr.color_ramp.elements
E[0].position = 0.35; E[0].color = (0.90, 0.90, 0.895, 1.0); E[1].position = 0.65; E[1].color = (1.0, 0.975, 0.935, 1.0)
L.new(nz.outputs['Fac'], cr.inputs['Fac'])
vmix = N.new('ShaderNodeMix'); vmix.name = 'v92_var_mul'; vmix.data_type = 'RGBA'; vmix.blend_type = 'MULTIPLY'
vmix.inputs['Factor'].default_value = 1.0
bl = pb.inputs['Base Color'].links[0]; assert bl.from_node == hm
L.remove(bl); L.new(hm.outputs[2], vmix.inputs[6]); L.new(cr.outputs['Color'], vmix.inputs[7]); L.new(vmix.outputs[2], pb.inputs['Base Color'])
log.append('limestone_warm + large cream/grey variation (noise 0.06)')
# חספוס מט
rl = pb.inputs['Roughness'].links[0]; src = rl.from_socket; L.remove(rl)
mr = N.new('ShaderNodeMapRange'); mr.name = 'v92_rough'; mr.inputs['To Min'].default_value = 0.58; mr.inputs['To Max'].default_value = 0.86
L.new(src, mr.inputs['Value']); L.new(mr.outputs['Result'], pb.inputs['Roughness'])
pb.inputs['Specular IOR Level'].default_value = 0.35
log.append('limestone_warm roughness -> 0.58..0.86, specular 0.35 (matte)')
m['v92'] = 'אבן ירושלמית חיוורת ומטה: פחות רוויה, בהירה יותר, וריאציית שמנת/אפור (מראה בלבד)'

# ---------- 2. כרכוב הזהב מעל חומת עזרת הנשים המזרחית ----------
cp = bpy.data.objects['en__m_e0a82a_0.90_0.24_']; me = cp.data; Mw = cp.matrix_world; Mi = Mw.inverted()
# הפאות אינן מחוברות זו לזו (כל פאה "אי"), ולכן התיבה המזרחית נבחרת לפי פאות: כל קודקודיהן ב-x>=106.39, ואורכן לאורך y מעל 100
# (עליונה, תחתונה, צדדים) או רוחבן ב-x מעל 6 (פאות הקצה). פאות הקצה של התיבות הצפונית והדרומית (x=106.4 קבוע, רוחב y 6.2) אינן נבחרות.
east = set()
for p in me.polygons:
    W = [Mw @ me.vertices[i].co for i in p.vertices]
    if min(w.x for w in W) >= 106.39 and (max(w.y for w in W) - min(w.y for w in W) > 100 or max(w.x for w in W) - min(w.x for w in W) > 6):
        east.update(p.vertices)
moved = 0
for i in sorted(east):
    w = Mw @ me.vertices[i].co
    if abs(w.z - 31.0) < 0.005: w.z = 30.95; me.vertices[i].co = Mi @ w; moved += 1
assert moved == 12, moved
me.update(); cp['v92'] = 'פאה עליונה של התיבה המזרחית ירדה 31.0->30.95 (z-fighting עם ראש engate; לא מידה מקורית)'
log.append('coping east box: %d top verts 31.0 -> 30.95 (was coplanar with engate top -> black band)' % moved)

# ---------- 3. "להקת הציפורים" part__m_f4f1ea ----------
pt = bpy.data.objects['part__m_f4f1ea_0.00_0.80_']
log.append('part__m_f4f1ea: %d polys, %d islands, hide_render %s -> True' % (len(pt.data.polygons), len(islands_of(pt.data)), pt.hide_render))
pt.hide_render = True
pt['v92'] = 'מוסתר ברינדור: משולשים לבנים מרחפים בשמים (מן המודל המקורי, בלי מקור) – נראה ב-TP11b כשברון לבן; לא נמחק'

# ---------- 4א. החומר bronze ----------
m = bpy.data.materials['bronze']; nt = m.node_tree; N = nt.nodes; L = nt.links
for n in list(N): N.remove(n)
out = N.new('ShaderNodeOutputMaterial'); out.location = (900, 0)
pb = N.new('ShaderNodeBsdfPrincipled'); pb.location = (600, 0); L.new(pb.outputs[0], out.inputs['Surface'])
tc = N.new('ShaderNodeTexCoord'); tc.location = (-900, 0)
n1 = N.new('ShaderNodeTexNoise'); n1.name = 'v92_patina_noise'; n1.inputs['Scale'].default_value = 2.2
n1.inputs['Detail'].default_value = 8.0; n1.inputs['Roughness'].default_value = 0.62
n2 = N.new('ShaderNodeTexNoise'); n2.name = 'v92_polish_noise'; n2.inputs['Scale'].default_value = 9.0
n2.inputs['Detail'].default_value = 5.0; n2.inputs['Roughness'].default_value = 0.5
for n in (n1, n2): L.new(tc.outputs['Object'], n.inputs['Vector'])
pr = N.new('ShaderNodeValToRGB'); pr.name = 'v92_patina_mask'; E = pr.color_ramp.elements
E[0].position = 0.60; E[0].color = (0, 0, 0, 1); E[1].position = 0.74; E[1].color = (1, 1, 1, 1); L.new(n1.outputs['Fac'], pr.inputs['Fac'])
c1 = N.new('ShaderNodeMix'); c1.data_type = 'RGBA'; c1.name = 'v92_cast_var'            # יציקה: מלוטש מול מעט כהה
L.new(n2.outputs['Fac'], c1.inputs['Factor']); c1.inputs[6].default_value = (0.86, 0.60, 0.36, 1); c1.inputs[7].default_value = (0.64, 0.42, 0.24, 1)
c2 = N.new('ShaderNodeMix'); c2.data_type = 'RGBA'; c2.name = 'v92_patina_col'
L.new(pr.outputs['Color'], c2.inputs['Factor']); L.new(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.16, 0.22, 0.17, 1)
L.new(c2.outputs[2], pb.inputs['Base Color'])
rr = N.new('ShaderNodeMapRange'); rr.name = 'v92_polish_rough'; rr.inputs['To Min'].default_value = 0.16; rr.inputs['To Max'].default_value = 0.40
L.new(n2.outputs['Fac'], rr.inputs['Value'])
r2 = N.new('ShaderNodeMix'); r2.data_type = 'FLOAT'; r2.name = 'v92_rough_mix'
L.new(pr.outputs['Color'], r2.inputs['Factor']); L.new(rr.outputs['Result'], r2.inputs[2]); r2.inputs[3].default_value = 0.70
L.new(r2.outputs[0], pb.inputs['Roughness'])
mt = N.new('ShaderNodeMix'); mt.data_type = 'FLOAT'; mt.name = 'v92_metal_mix'
L.new(pr.outputs['Color'], mt.inputs['Factor']); mt.inputs[2].default_value = 1.0; mt.inputs[3].default_value = 0.15
L.new(mt.outputs[0], pb.inputs['Metallic'])
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.05; bp.inputs['Distance'].default_value = 0.02
L.new(n2.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], pb.inputs['Normal'])
m['v92'] = 'נחושת מלוטשת ומיושנת: Metallic 1, חספוס 0.16–0.40, הבדלי יציקה, פטינה מעטה (מראה בלבד)'
log.append('bronze: rebuilt as aged polished bronze PBR (users: %s)' % [o.name for o in bpy.data.objects if any(s.material == m for s in o.material_slots)])

# ---------- 4ב. הדדים ----------
K = bpy.data.objects['kiyor__m_9c7a3c_0.75_0.40_']
kv = [K.matrix_world @ Vector(c) for c in K.bound_box]
C = Vector(((min(v.x for v in kv) + max(v.x for v in kv)) / 2, (min(v.y for v in kv) + max(v.y for v in kv)) / 2, 0))
D = bpy.data.objects['kiyor_dadim_12']; dm = D.data; DM = D.matrix_world; DMi = DM.inverted()
old = islands_of(dm); assert len(old) == 24, len(old)
spouts = [g for g in old if len(g) == 30]; assert len(spouts) == 12
ZLO, ZHI = 18.28, 18.66
rads = []
for g in spouts:
    P = [DM @ dm.vertices[i].co for i in g]; ctr = sum(P, Vector()) / len(P)
    d = Vector((ctr.x - C.x, ctr.y - C.y, 0)).normalized()
    r = [Vector((p.x - C.x, p.y - C.y, 0)).dot(d) for p in P]
    rads.append((d, min(r), max(r)))
bm = bmesh.new()
SEG = 16
def ring(center, ax_u, ax_v, a, b):
    return [bm.verts.new(center + ax_u * (a * math.cos(2 * math.pi * k / SEG)) + ax_v * (b * math.sin(2 * math.pi * k / SEG))) for k in range(SEG)]
def loft(rings):
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(SEG): bm.faces.new((r0[k], r0[(k + 1) % SEG], r1[(k + 1) % SEG], r1[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
ZC = (ZLO + ZHI) / 2 + 0.005
for d, r0, r1 in rads:
    t_ax = Vector((-d.y, d.x, 0))          # משיקי (אופקי, ניצב לרדיוס)
    def P(t):
        rr = r0 + t * (r1 - r0); dz = -0.11 * max(0.0, (t - 0.5) / 0.5) ** 2
        return Vector((C.x, C.y, 0)) + d * rr + Vector((0, 0, ZC + dz))
    # (t, רדיוס) – אוגן, צוואר, צינור מתחדד, שפת פה
    prof = [(0.00, 0.150), (0.24, 0.165), (0.27, 0.170), (0.29, 0.120), (0.31, 0.078), (0.45, 0.068), (0.70, 0.058), (0.86, 0.056),
            (0.90, 0.074), (0.97, 0.078), (1.00, 0.066)]
    rings = []
    for t, rad in prof:
        p = P(t); p2 = P(min(1.0, t + 0.01)); p1 = P(max(0.0, t - 0.01)); tg = (p2 - p1).normalized()
        nv = tg.cross(t_ax).normalized()
        rings.append(ring(p, t_ax, nv, rad, rad))
    loft(rings)
    # מפתח-פרפר: גבעול אנכי ממרכז הצינור, ועליו כנף שטוחה לרוחב
    hp = P(0.58)
    hr = []
    for z, a, b in [(hp.z, 0.032, 0.032), (hp.z + 0.085, 0.030, 0.030), (hp.z + 0.095, 0.050, 0.030), (hp.z + 0.105, 0.095, 0.026),
                    (ZHI - 0.012, 0.095, 0.024), (ZHI - 0.002, 0.080, 0.018)]:
        hr.append(ring(Vector((hp.x, hp.y, z)), t_ax, d, a, b))
    loft(hr)
for v in bm.verts: v.co = DMi @ v.co
mat_idx = 0
bm.to_mesh(dm); bm.free()
for p in dm.polygons: p.use_smooth = True; p.material_index = mat_idx
dm.update()
new_isl = len(islands_of(dm)); assert new_isl == 24, new_isl
dv = [DM @ v.co for v in dm.vertices]
log.append('dadim: 12 cast taps (flange+tapering spout+lip, butterfly key), islands %d, z %.2f..%.2f' % (new_isl, min(v.z for v in dv), max(v.z for v in dv)))
D['v92'] = 'ברזים יצוקים במקום מקלות: אוגן, צינור מתחדד, שפה, מפתח-פרפר; אותו מקום, מניין ואותם גבולות (מראה בלבד)'

# ---------- 4ג. המוכני ----------
U = bpy.data.objects['kiyor_mukheni']; um = U.data; UM = U.matrix_world; UMi = UM.inverted()
ub = [UM @ Vector(c) for c in U.bound_box]; ubb0 = ([min(v[i] for v in ub) for i in range(3)], [max(v[i] for v in ub) for i in range(3)])
gs = islands_of(um)
wheel = max(gs, key=len); WP = [UM @ um.vertices[i].co for i in wheel]
wlo = [min(p[i] for p in WP) for i in range(3)]; whi = [max(p[i] for p in WP) for i in range(3)]
assert abs((whi[1] - wlo[1]) - 1.5) < 0.05 and abs((whi[0] - wlo[0]) - 0.24) < 0.05, (wlo, whi)
WC = Vector([(wlo[i] + whi[i]) / 2 for i in range(3)]); WR = (whi[1] - wlo[1]) / 2; WT = whi[0] - wlo[0]
axle = [g for g in gs if g is not wheel and len(g) == 24]; assert len(axle) == 1
AP = [UM @ um.vertices[i].co for i in axle[0]]
AC = Vector((0, sum(p.y for p in AP) / len(AP), sum(p.z for p in AP) / len(AP)))
rope = [g for g in gs if len(g) == 18]; assert len(rope) == 1
bm = bmesh.new(); bm.from_mesh(um)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in wheel], context='VERTS')
def add_cyl_x(cx, cy, cz, r, length, seg=24):
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=length,
                                matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    return res['verts']
def add_box(center, size, rot_x=0.0):
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(center) @ Matrix.Rotation(rot_x, 4, 'X') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))
    return res['verts']
wood_new = []
# חישוק: טבעת (רדיוס חיצוני WR, פנימי WR-0.11), עובי 0.16 באמצע עובי הגלגל
RS = 32; ro, ri, th = WR, WR - 0.11, 0.16
outer = [[bm.verts.new((WC.x + s * th / 2, WC.y + rr * math.cos(2 * math.pi * k / RS), WC.z + rr * math.sin(2 * math.pi * k / RS))) for k in range(RS)]
         for s in (-1, 1) for rr in (ro, ri)]
o0, i0, o1, i1 = outer
for k in range(RS):
    k2 = (k + 1) % RS
    bm.faces.new((o0[k], o0[k2], o1[k2], o1[k])); bm.faces.new((i0[k], i1[k], i1[k2], i0[k2]))
    bm.faces.new((o0[k], i0[k], i0[k2], o0[k2])); bm.faces.new((o1[k], o1[k2], i1[k2], i1[k]))
wood_new += [v for r in outer for v in r]
wood_new += add_cyl_x(WC.x, WC.y, WC.z, 0.13, WT)                                   # טבור – לכל עובי הגלגל
for k in range(8):                                                                    # שמונה חישורים
    a = 2 * math.pi * k / 8 + math.pi / 8; rm = (0.12 + ri + 0.02) / 2; ln = ri + 0.02 - 0.12
    wood_new += add_box(Vector((WC.x, WC.y + rm * math.cos(a), WC.z + rm * math.sin(a))), (0.09, ln, 0.07), rot_x=a)
# תוף החבל על הציר, בין העמודים
posts = [g for g in gs if len(g) == 8]; px = sorted(sum((UM @ um.vertices[i].co).x for i in g) / 8 for g in posts)
drum_l = (px[1] - px[0]) - 0.6; drum_x = (px[0] + px[1]) / 2
drum = add_cyl_x(drum_x, AC.y, AC.z, 0.20, drum_l, seg=24)
# המרה למרחב העצם (create_* נבנו בקואורדינטות עולם; העצם במקומו 0 בלי סיבוב, אבל לשם הבטחון)
newset = set(wood_new) | set(drum)
for v in newset: v.co = UMi @ v.co
bm.to_mesh(um); bm.free()
# חומרים: עץ חדש לכל העצם, חבל לתוף ולחבל
src = bpy.data.materials['milat_wood']; wm = src.copy(); wm.name = 'etz_mukheni_v92'
WN = wm.node_tree.nodes
WN['Hue/Saturation/Value'].inputs['Saturation'].default_value = 0.75; WN['Hue/Saturation/Value'].inputs['Value'].default_value = 0.24
WN['Mapping'].inputs['Scale'].default_value = (1.2, 1.2, 1.2)
wpb = next(n for n in WN if n.type == 'BSDF_PRINCIPLED')
tint = WN.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs['Factor'].default_value = 1.0
lk = wpb.inputs['Base Color'].links[0]; s0 = lk.from_socket; wm.node_tree.links.remove(lk)
wm.node_tree.links.new(s0, tint.inputs[6]); tint.inputs[7].default_value = (0.86, 0.80, 0.72, 1); wm.node_tree.links.new(tint.outputs[2], wpb.inputs['Base Color'])
wm['v92'] = 'עץ אלון מיושן וכהה למוכני (עותק של milat_wood; מראה בלבד)'
rm_ = bpy.data.materials.new('chevel_v92'); rm_.use_nodes = True
rp = next(n for n in rm_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
rp.inputs['Base Color'].default_value = (0.36, 0.29, 0.20, 1); rp.inputs['Roughness'].default_value = 0.92
rm_['v92'] = 'חבל סיבים למוכני (מראה בלבד)'
um.materials.clear(); um.materials.append(wm); um.materials.append(rm_)
# חומר החבל: לתוף ולחבל הישן (לפי מקום – תוף: ברדיוס 0.2 סביב הציר בין העמודים; חבל: האי הישן בן 18 הקודקודים)
gs2 = islands_of(um)
for g in gs2:
    P_ = [UM @ um.vertices[i].co for i in g]
    xs = [p.x for p in P_]; ys = [p.y for p in P_]; zs = [p.z for p in P_]
    is_drum = abs((max(xs) - min(xs)) - drum_l) < 0.01 and abs((max(zs) - min(zs)) - 0.40) < 0.01
    is_rope = len(g) == 18
    if is_drum or is_rope:
        gset = set(g)
        for p in um.polygons:
            if p.vertices[0] in gset: p.material_index = 1
for p in um.polygons:
    vs = [UM @ um.vertices[i].co for i in p.vertices]
    if all(((v.y - WC.y) ** 2 + (v.z - WC.z) ** 2) ** 0.5 <= WR + 0.001 and abs(v.x - WC.x) <= WT / 2 + 0.001 for v in vs): p.use_smooth = False
um.update()
ub = [UM @ Vector(c) for c in U.bound_box]; ubb1 = ([min(v[i] for v in ub) for i in range(3)], [max(v[i] for v in ub) for i in range(3)])
assert all(abs(a - b) < 0.011 for a, b in zip(ubb0[0] + ubb0[1], ubb1[0] + ubb1[1])), (ubb0, ubb1)
U['v92'] = 'גלגל כננת (חישוק, טבור, 8 חישורים) במקום דסקה מוחלקת; תוף חבל על הציר; עץ כהה; אותם גבולות ומקום (מראה בלבד)'
log.append('mukheni: wheel -> rim+hub+8 spokes (R %.2f, t %.2f), rope drum l %.2f, bbox unchanged %s' % (WR, WT, drum_l, [round(x, 2) for x in ubb1[0] + ubb1[1]]))

sc['model_version'] = 'v92'
sc['v92_note'] = ('limestone_warm pale matte Jerusalem limestone; east Ezrat Nashim coping top lowered 5cm (z-fight black band on engate top); '
                  'part__m_f4f1ea sky triangles hidden; kiyor bronze aged PBR, 12 cast taps, mukheni windlass wheel + dark wood. Look only.')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('\n'.join(log)); print('saved v92')
