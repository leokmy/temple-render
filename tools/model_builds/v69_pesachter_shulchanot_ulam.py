# v69 – הפסכתר (T-891), שני השולחנות שבאולם (T-844), תיקון measure_id (T-863/T-888).
# סוכן א, לילה מב, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v69_pesachter_shulchanot_ulam.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-891 הפסכתר: תמיד ה,ה "ופסכתר היתה כלי גדול מחזקת לתך, ושתי שרשרות היו בה, אחת שהוא מושך בה ויורד, ואחת שהוא
#   אוחז בה מלמעלן בשביל שלא תתגלגל"; רמב"ם תמידין ומוספין ב,יג ("כלי גדול שמחזיק לתך").
#   - הנפח מן הקטלוג: M173 – לתך = 15 סאה = 1.125 אמות מעוקבות (40 סאה = 1×1×3; עירובין ד,ב).
#   - הצורה: "בשביל שלא תתגלגל" – כלי עגול שמתגלגל בשיפוע הכבש, ולכן קערה עגולה (גליל): רדיוס פנימי 0.67, עומק פנימי
#     0.80 ⇐ π·0.67²·0.80 = 1.128 אמות מעוקבות (≈ לתך). דופן 0.04, קרקעית 0.08, שפה 0.75. היחס רוחב/עומק – הנחת מודל.
#   - נחושת: אין מקור מפורש לחומר; כלי גדול לגחלים ולדשן – נחושת כמו כלי המזבח (שמות כז,ג "כל כליו תעשה נחשת") –
#     הנחת מודל מסומנת.
#   - מקום: על רצפת העזרה במזרחו של הכבש, סמוך לתחתיתו (x ‎-59, y ‎-6; הכבש x ‎-79..‎-63, y ‎-10..21) – הנחת מודל
#     (המשנה אינה קובעת מקום מנוחה; הכלי משמש להורדת הדשן מעל גבי המזבח בכבש).
#   - שתי שרשרות נחושת, אחת מכל צד (מזרח ומערב), מן האוזן שבשפה אל הרצפה ונמשכות עליה 2.4 אמות; האורך – הנחת מודל.
# T-844 שני השולחנות שבאולם: מנחות יא,ז; שקלים ו,ד "ושנים באולם מבפנים על פתח הבית, אחד של שיש ואחד של זהב";
#   רמב"ם בית הבחירה ג,טז (לפי המשימה; סוכן ג מאמת). אין מידה במקור – המידות של שולחן המשכן (שמות כה,כג: אמתים
#   ארכו, אמה רחבו, אמה וחצי קמתו) – הנחת מודל מסומנת, בלי מספר בקטלוג.
#   - שניהם צמודים לכותל ההיכל מצד האולם (x ‎-124.9..‎-123.9), משני צדי פתח ההיכל (y 40..50) ולא בתוכו:
#     של שיש בדרום (y 36.6..38.6), של זהב בצפון (y 51.4..53.4). הצד – הנחת מודל (המקור אינו קובע).
#   - בין השולחנות לשרשרות הזהב (x ‎-119.5, y 24/66) ולפשפשים (y 25..27, 63..65) – מרחק; מעבר הכהנים בפתח פתוח.
# T-863/T-888: taim_tzafon_v66 measure_id M166 (מעקה הגג) ← M168; beit_horadat_hamayim_v67 M152 ← "M152; M170".
#  אין שינוי במידה קיימת.
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v69': print('already v69'); sys.exit(0)
assert sc.get('model_version') == 'v68', sc.get('model_version')


def box(bm, a, b):
    vs = [bm.verts.new((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[k] for k in q])


def obj_from_bm(name, bm, mats, props=None, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = D.objects.new(name, me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = smooth
    if props:
        for k, v in props.items(): o[k] = v
    return o


def chain(bm, pts, step=0.16, a=0.06, b=0.11, t=0.018):
    """שרשרת טבעות לאורך קו שבור pts; טבעת אליפטית (חצי צירים a×b) בעובי t, כל טבעת שנייה מסובבת 90°."""
    P = [Vector(p) for p in pts]; seg = []
    for i in range(len(P) - 1): seg.append((P[i], P[i + 1], (P[i + 1] - P[i]).length))
    L = sum(s[2] for s in seg); n = int(L / step); NU, NV = 10, 5
    for k in range(n + 1):
        s = k * step; j = 0
        while j < len(seg) - 1 and s > seg[j][2]: s -= seg[j][2]; j += 1
        p0, p1, l = seg[j]; d = (p1 - p0).normalized(); c = p0 + d * min(s, l)
        q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(math.pi / 2 if k % 2 else 0.0, 4, 'Z')
        ring = []
        for u in range(NU):
            an = 2 * math.pi * u / NU
            cx, cz = a * math.cos(an), b * math.sin(an)
            tx, tz = -a * math.sin(an), b * math.cos(an); tl = math.hypot(tx, tz); nx, nz = tz / tl, -tx / tl
            ring.append([bm.verts.new(Matrix.Translation(c) @ q @ Vector((cx + t * math.cos(2 * math.pi * v / NV) * nx,
                                                                         t * math.sin(2 * math.pi * v / NV),
                                                                         cz + t * math.cos(2 * math.pi * v / NV) * nz)))
                         for v in range(NV)])
        for u in range(NU):
            for v in range(NV):
                bm.faces.new((ring[u][v], ring[(u + 1) % NU][v], ring[(u + 1) % NU][(v + 1) % NV], ring[u][(v + 1) % NV]))
    return n + 1


# ================= T-891: הפסכתר =================
cu = D.materials.new('nechoshet_pesachter_v69'); cu.use_nodes = True
pb = cu.node_tree.nodes['Principled BSDF']
pb.inputs['Base Color'].default_value = (0.62, 0.30, 0.16, 1); pb.inputs['Metallic'].default_value = 1.0
pb.inputs['Roughness'].default_value = 0.42
cu_in = cu.copy(); cu_in.name = 'nechoshet_pesachter_pnim_v69'     # פנים מושחר מגחלים ומדשן
cu_in.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.16, 0.10, 0.07, 1)
cu_in.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
PX, PY, PZ = -59.0, -6.0, 16.0
RI, HI, W, FB, RL = 0.67, 0.80, 0.04, 0.08, 0.75
prof = [(0.0, 0.0), (RI + W - 0.05, 0.0), (RI + W, 0.05), (RI + W, FB + HI - 0.02), (RL, FB + HI), (RL, FB + HI + 0.04),
        (RI, FB + HI + 0.04), (RI, FB + 0.03), (RI - 0.03, FB), (0.0, FB)]
bm = bmesh.new(); vs = [bm.verts.new((r, 0, z)) for r, z in prof]
es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=48, use_merge=True)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
for fc in bm.faces:
    c = fc.calc_center_median(); rr = math.hypot(c.x, c.y)
    fc.material_index = 1 if (rr < RI + 0.005 and c.z > FB - 0.001) else 0
# שתי אוזניים (טבעות) בשפה, במזרח ובמערב
for sx in (1, -1):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.05, radius2=0.05, depth=0.10,
                          matrix=Matrix.Translation((sx * (RL + 0.03), 0, FB + HI - 0.06)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
bmesh.ops.translate(bm, vec=(PX, PY, PZ), verts=bm.verts)
VOL = math.pi * RI * RI * HI
ps = obj_from_bm('pesachter_v69', bm, [cu, cu_in], dict(
    title_he='הפסכתר', entry_id='pesachter', info='pesachter', measure_id='M173',
    source='תמיד ה,ה "ופסכתר היתה כלי גדול מחזקת לתך, ושתי שרשרות היו בה"; רמב"ם תמידין ומוספין ב,יג',
    model_assumption='קערה עגולה: רדיוס פנימי %.2f, עומק פנימי %.2f, נפח %.3f אמות מעוקבות (לתך = 1.125, M173); שפה %.2f; '
                     'נחושת; מקום: במזרחו של הכבש סמוך לתחתיתו – הנחת מודל' % (RI, HI, VOL, RL),
    volume_amot3=round(VOL, 3)))
for p in ps.data.polygons:
    c = p.center; p.use_smooth = True
print('T-891 pesachter volume', round(VOL, 3))
ZR = PZ + FB + HI - 0.06
bm = bmesh.new(); nE = chain(bm, [(PX + RL + 0.08, PY, ZR), (PX + RL + 0.22, PY, PZ + 0.03), (PX + RL + 2.6, PY + 0.25, PZ + 0.03)])
nW = chain(bm, [(PX - RL - 0.08, PY, ZR), (PX - RL - 0.22, PY, PZ + 0.03), (PX - RL - 2.4, PY - 0.3, PZ + 0.03)])
obj_from_bm('pesachter_shalshelot_v69', bm, [cu], dict(
    title_he='שתי השרשרות של הפסכתר', entry_id='pesachter', info='pesachter',
    source='תמיד ה,ה "אחת שהוא מושך בה ויורד, ואחת שהוא אוחז בה מלמעלן בשביל שלא תתגלגל"',
    model_assumption='שתי שרשרות נחושת, אחת מכל צד, מן האוזן אל הרצפה ועליה כ-2.4 אמות – הנחת מודל', links=nE + nW))
print('T-891 chains', nE, nW)

# ================= T-844: שני השולחנות שבאולם =================
gold = D.objects['heichal__m_e0a82a_0.90_0.24_'].data.materials[0]
shayish = D.materials.new('shayish_shulchan_ulam_v69'); shayish.use_nodes = True
sb = shayish.node_tree.nodes['Principled BSDF']
sb.inputs['Base Color'].default_value = (0.86, 0.85, 0.82, 1); sb.inputs['Roughness'].default_value = 0.22
X0, X1, ZF, H = -124.9, -123.9, 22.0, 1.5     # אמה רוחב, אמה וחצי גובה (שמות כה,כג – הנחת מודל)


def table(name, y0, y1, mat, he, kind):
    bm = bmesh.new(); TT = 0.12; LG = 0.12; ins = 0.06
    box(bm, (X0, y0, ZF + H - TT), (X1, y1, ZF + H))                         # הטבלא
    box(bm, (X0 + ins, y0 + ins, ZF + H - TT - 0.14), (X1 - ins, y1 - ins, ZF + H - TT))   # מסגרת
    for xa in (X0 + ins, X1 - ins - LG):
        for ya in (y0 + ins, y1 - ins - LG):
            box(bm, (xa, ya, ZF), (xa + LG, ya + LG, ZF + H - TT))          # רגליים
    o = obj_from_bm(name, bm, [mat], dict(
        title_he=he, entry_id='shulchanot_haulam', info='shulchanot_haulam',
        source='מנחות יא,ז; שקלים ו,ד "ושנים באולם מבפנים על פתח הבית, אחד של שיש ואחד של זהב; על של שיש נותנין לחם '
               'הפנים בכניסתו, ועל של זהב ביציאתו"',
        model_assumption='2×1×1.5 אמות כשולחן המשכן (שמות כה,כג); צמוד לכותל ההיכל מצד האולם; %s – הנחת מודל, בלי מספר בקטלוג' % kind),
        smooth=False)
    return o


table('shulchan_shayish_ulam_v69', 36.6, 38.6, shayish, 'שולחן של שיש באולם', 'בדרום פתח ההיכל')
table('shulchan_zahav_ulam_v69', 51.4, 53.4, gold, 'שולחן של זהב באולם', 'בצפון פתח ההיכל')
# אור צילום עמום באולם (כמו L_aliya_v68) – שהשולחנות ייראו בשוט מבפנים; לא משתקף
for k, p in enumerate([(-121.0, 37.6, 26.0), (-121.0, 52.4, 26.0)]):
    ld = D.lights.new('L_ulam_v69_%d' % k, 'POINT'); ld.energy = 180.0; ld.color = (1.0, 0.80, 0.58); ld.shadow_soft_size = 1.2
    lo = D.objects.new('L_ulam_v69_%d' % k, ld); lo.location = p; sc.collection.objects.link(lo); lo.visible_glossy = False

# ================= T-863/T-888: measure_id =================
D.objects['taim_tzafon_v66']['measure_id'] = 'M168'
D.objects['beit_horadat_hamayim_v67']['measure_id'] = 'M152; M170'

sc['model_version'] = 'v69'
sc['v69_note'] = ('T-891 pesachter_v69 (vol %.3f = letech M173) + pesachter_shalshelot_v69 at kevesh foot east; '
                  'T-844 shulchan_shayish_ulam_v69 (S), shulchan_zahav_ulam_v69 (N) at the heichal door inside the ulam; '
                  'T-863 taim_tzafon_v66 M168, beit_horadat_hamayim_v67 M152; M170' % VOL)
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v69')
