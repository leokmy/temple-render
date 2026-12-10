# v70 – לחם הפנים כ"תיבה פרוצה" (T-912) וכלי השרת על שולחן הכסף במערב הכבש (T-918).
# סוכן א, לילה מג, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v70_lechem_teiva_prutza_kelim_kesef.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-912 (data/decision_t894.md; רמב"ם תמידין ומוספין ה,ט "כל חלה מהן מרבעת" ... "וכופל את היוצא מכאן ומכאן וישאר בין שני
#   הקצוות רוח באמצע"; מנחות צד,ב ורש"י שם "כמין תיבה פרוצה"; מנחות יא,ד "ארכן עשרה ורחבן חמשה וקרנותיו שבע אצבעות"):
#   - כל חלה – גוף עבה (לא רקיק): תחתית שטוחה ברוחב השולחן (6 טפחים) ושתי דפנות זקופות בקו שפתו (צפון ודרום), ו"רוח באמצע".
#   - האורך הפרוש 10 טפחים (6 + 2 + 2) והרום 7 אצבעות (1.75 טפח): הדופן הזקופה 1.31 טפח ובראשה שפה מעוגלת הנוטה פנימה
#     (רדיוס 0.44 טפח) – כך אורך הפני החוץ 10 טפחים בדיוק והרום 7 אצבעות (ההכרעה בין "כופל טפחיים" ל"שבע אצבעות" – הנחת מודל;
#     ב-v31 נעשה זאת בקיפול מקושת שהקרן נוטה בו פנימה – כמין ספינה; כאן הדופן זקופה כדעת ר' חנינא).
#   - שתי מערכות של שש, רוחב החלה 4.9 טפחים (5 פחות שוליים, כמו v31), רווח כ-2 טפחים (2.1) ביניהן לאורך השולחן (ר' מאיר; השולחן 12 טפחים).
#   - 28 קנים (חצאי קנה חלולים) של זהב לרוחב השולחן, צפון–דרום, שלושה בין חלה לחלה ושניים בין החמישית לשישית
#     (רמב"ם בית הבחירה ג,טו); כל חלה נשענת על הקנים.
#   - ארבעה סניפין של זהב מפוצלים בראשיהם (בית הבחירה ג,יג), שניים לכל מערכה, עומדים על הקרקע (מנחות צז,א) צפונית ודרומית
#     לשולחן; בכל סניף זרועות קצרות שעליהן ראשי הקנים. יום חול – הקנים במקומם (בשבת עצמה – לאורך השולחן, ה,יא; לא במודל).
#   - הבזיכים (שניים, בריווח שבין המערכות – כאבא שאול, רמב"ם ה,ב) – ללא שינוי מ-v60.
#   הרשת הקודמת (v31) נשמרת בארכיון: archv70_lechem_hapanim / _kanim / _snifin (מוסתרים, אוסף archive_v70).
# T-918 (שקלים ו,ד "ועל של כסף כלי שרת"; יכין תמיד ג,ד; רמב"ם תמידין ומוספין ו,א – כלי השרת הצריכין להן כל היום):
#   - על שולחן הכסף שבמערב הכבש (M147): 3 מזרקים (2 כסף, 1 זהב), 3 כוסות (2 כסף, 1 זהב), 2 בזיכים של זהב, וכף כסף –
#     כלים חלקים בלי עיטורים, ריקים (אין דם). מבחר מייצג – הנחת מודל (המקור אינו מונה אילו כלים); בכתוביות – "כלי שרת", בלי מספר.
#   הרשת הקודמת (v60: 2 מזרקים, כף ומחתה) נשמרת כ-archv70_kelim_al_shulchan_kesef.
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v70': print('already v70'); sys.exit(0)
assert sc.get('model_version') == 'v69', sc.get('model_version')
T = 1 / 6.0; E = 1 / 24.0

arch = D.collections.new('archive_v70'); sc.collection.children.link(arch)


def archive(name):
    o = D.objects[name]; c = o.copy(); c.data = o.data.copy(); c.name = 'archv70_' + name; c.data.name = 'archv70_' + name
    arch.objects.link(c); c.hide_render = True; c.hide_viewport = True
    return o


def set_mesh(o, bm, mats, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(o.name + '_v70'); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth = smooth
    old = o.data; o.data = me; o.matrix_world = Matrix.Identity(4)
    return me


def box(bm, a, b):
    vs = [bm.verts.new((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[k] for k in q])


# ================= T-912: לחם הפנים =================
sh = D.objects['shulchan__m_e0a82a_0.90_0.24_']
sv = [sh.matrix_world @ v.co for v in sh.data.vertices]
TX0, TX1 = min(v.x for v in sv), max(v.x for v in sv)          # ‎-162 .. ‎-160 (12 טפחים)
TY0, TY1 = min(v.y for v in sv), max(v.y for v in sv)          # 52 .. 53 (6 טפחים)
ZT = 22.0 + 9 * T                                              # 23.5 – פני השולחן (9 טפחים)
H = 7 * E                     # רום 7 אצבעות
R = 0.25 * T / (math.pi / 2 - 1)   # רדיוס השפה: (H-R) + πR/2 = 2 טפחים  ⇒ R = 0.25T/(π/2-1)
TH = 0.36 * T                 # עובי הבצק – הנחת מודל
W6 = TY1 - TY0                # 6 טפחים
NA = 10                       # נקודות בקשת
FR = 0.12 * T                 # עיגול פינת התחתית (חיצונית)


def loaf_profile(off):
    """פרופיל הפני החוץ (off=0) או הפנים (off=TH) ב-(y,z) מקומי, מן קצה השפה הדרומית ועד קצה השפה הצפונית."""
    P = []
    rr = R - off
    for k in range(NA + 1):                        # קשת דרומית: ממרכז (R, H-R), מזווית 90° (למעלה) עד 180° (מערב=דרום)
        a = math.pi / 2 + (math.pi / 2) * k / NA
        P.append((R + rr * math.cos(a), H - R + rr * math.sin(a)))
    fr = max(FR - off, 0.03 * T)
    if fr > 0:
        for k in range(4):                         # פינה דרומית תחתונה
            a = math.pi + (math.pi / 2) * k / 3
            P.append((off + fr + fr * math.cos(a), off + fr + fr * math.sin(a)))
        for k in range(4):                         # פינה צפונית תחתונה
            a = 1.5 * math.pi + (math.pi / 2) * k / 3
            P.append((W6 - off - fr + fr * math.cos(a), off + fr + fr * math.sin(a)))
    else:
        P += [(off, off), (W6 - off, off)]
    for k in range(NA + 1):                        # קשת צפונית
        a = 0.0 + (math.pi / 2) * k / NA
        P.append((W6 - R + rr * math.cos(a), H - R + rr * math.sin(a)))
    return P


PO, PI = loaf_profile(0.0), loaf_profile(TH)
assert len(PO) == len(PI)
NP = len(PO)
dev = sum(math.dist(a, b) for a, b in zip(PO, PO[1:]))
print('T-912 loaf developed outer length (tefachim)', round(dev / T, 3), 'height (etzbaot)', round(max(p[1] for p in PO) / E, 3))

LW = 4.9 * T
STK = [TX0 + 0.05 * T, TX1 - 0.05 * T - LW]                    # מערכה מערבית, מערכה מזרחית
RK, RKI = 0.11 * T, 0.07 * T                                   # קנה – חצי צינור
STEP = H + RK
ZL = [ZT + k * STEP for k in range(6)]

bm = bmesh.new()
for x0 in STK:
    for z0 in ZL:
        x1 = x0 + LW
        vo = [(bm.verts.new((x0, TY0 + y, z0 + z)), bm.verts.new((x1, TY0 + y, z0 + z))) for y, z in PO]
        vi = [(bm.verts.new((x0, TY0 + y, z0 + z)), bm.verts.new((x1, TY0 + y, z0 + z))) for y, z in PI]
        for i in range(NP - 1):
            bm.faces.new((vo[i][0], vo[i][1], vo[i + 1][1], vo[i + 1][0]))      # פני חוץ
            bm.faces.new((vi[i][0], vi[i + 1][0], vi[i + 1][1], vi[i][1]))      # פני פנים
            bm.faces.new((vo[i][0], vo[i + 1][0], vi[i + 1][0], vi[i][0]))      # צד מערב
            bm.faces.new((vo[i][1], vi[i][1], vi[i + 1][1], vo[i + 1][1]))      # צד מזרח
        for j in (0, NP - 1):
            bm.faces.new((vo[j][0], vi[j][0], vi[j][1], vo[j][1]))              # קצות השפה
# סדר הקודקודים: 4*NP לחלה – 2*NP הראשונים הם הפני החוץ (זוגות x0/x1) – כמו ש-measure_guard קורא profile_n
lo = archive('lechem_hapanim')
mat_l = D.materials['lechem_hapanim']
nt = mat_l.node_tree; pb = nt.nodes['Principled BSDF']
if 'v70_crust' not in nt.nodes:                                  # קרום אפוי: גוון משתנה ובליטות קלות (רינדור בלבד)
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.name = 'v70_crust'
    nz.inputs['Scale'].default_value = 90.0; nz.inputs['Detail'].default_value = 6.0
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.30, 0.15, 0.05, 1)
    cr.color_ramp.elements[1].color = (0.62, 0.40, 0.17, 1)
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.004
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], pb.inputs['Base Color']); nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], pb.inputs['Normal']); pb.inputs['Roughness'].default_value = 0.72
set_mesh(lo, bm, [mat_l])
lo['version'] = 'v70'; lo['T'] = 'T-912'; lo['verts_per_loaf'] = 4 * NP; lo['profile_n'] = NP
lo['shape'] = 'teiva_prutza'
lo['source'] = ('רמב"ם תמידין ומוספין ה,ט "כל חלה מהן מרבעת" … "וכופל את היוצא מכאן ומכאן וישאר בין שני הקצוות רוח באמצע"; '
                'מנחות צד,ב (ר\' חנינא) "כמין תיבה פרוצה" ורש"י שם; מנחות יא,ד "ארכן עשרה ורחבן חמשה וקרנותיו שבע אצבעות"; '
                'data/decision_t894.md')
lo['fix'] = ('v70 (T-912): דפנות זקופות בקו שפת השולחן ושפה מעוגלת פנימה (אורך פרוש 10 טפחים, רום 7 אצבעות); '
             'ב-v31 – קיפול מקושת נוטה פנימה')
lo['model_assumption'] = ('עובי הבצק %.2f טפח; השפה המעוגלת בראש הדופן (רדיוס %.2f טפח) – הנחת מודל ליישב "כופל טפחיים" עם '
                          '"רומה שבע אצבעות"; רוחב 4.9 טפחים (5 פחות שוליים, כ-v31)' % (TH / T, R / T))
lo['other_view'] = ("ר' יוחנן (מנחות צד,ב): כמין ספינה רוקדת – דפנות משופעות; רלב\"ג (בכסף משנה): שמונה צלעות; "
                    "ר' יהודה (מנחות יא,ה): שולחן 10×5 וכופל 2.5 טפחים")
lo['measure_id'] = 'M113'

# --- הקנים: 28 חצאי צינור צפון–דרום, מונחים על ראשי הדפנות של החלה שמתחת ---
SN_OFF = 0.07                                                     # מרחק ציר הסניף משפת השולחן
KY0, KY1 = TY0 - SN_OFF - 0.02, TY1 + SN_OFF + 0.02
bm = bmesh.new(); nk = 0
for x0 in STK:
    for li in range(5):
        n = 3 if li < 4 else 2                                     # בין החמישית לשישית – שניים
        xs = [x0 + LW * (2 * j + 1) / 6 for j in range(3)] if n == 3 else [x0 + LW * 0.25, x0 + LW * 0.75]
        zc = ZL[li] + H + RK                                       # ציר החצי-צינור; תחתיתו על ראש הדפנות
        for xc in xs:
            NS = 8; ro, ri = [], []
            for yy in (KY0, KY1):
                ro.append([bm.verts.new((xc + RK * math.cos(math.pi + math.pi * s / NS), yy, zc + RK * math.sin(math.pi + math.pi * s / NS))) for s in range(NS + 1)])
                ri.append([bm.verts.new((xc + RKI * math.cos(math.pi + math.pi * s / NS), yy, zc + RKI * math.sin(math.pi + math.pi * s / NS))) for s in range(NS + 1)])
            for s in range(NS):
                bm.faces.new((ro[0][s], ro[0][s + 1], ro[1][s + 1], ro[1][s]))
                bm.faces.new((ri[0][s], ri[1][s], ri[1][s + 1], ri[0][s + 1]))
                for e in (0, 1):
                    bm.faces.new((ro[e][s], ri[e][s], ri[e][s + 1], ro[e][s + 1]) if e == 0 else (ro[e][s], ro[e][s + 1], ri[e][s + 1], ri[e][s]))
            for s in (0, NS):
                bm.faces.new((ro[0][s], ro[1][s], ri[1][s], ri[0][s]))
            nk += 1
print('T-912 kanim', nk)
ko = archive('lechem_kanim'); set_mesh(ko, bm, [D.materials['gold']])
ko['version'] = 'v70'; ko['T'] = 'T-912'; ko['count'] = nk
ko['source'] = ('רמב"ם בית הבחירה ג,יד–טו – 28 קנים כמין חצאי קנה חלולים, שלושה בין חלה לחלה "ובין ששית וחמישית שני קנים בלבד"; '
                'מנחות יא,ו; צז,א')

# --- ארבעה סניפין: עמוד על הקרקע, זרוע לכל קומת קנים, ומזלג בראשו ---
bm = bmesh.new(); PR = 0.035; ZTOP = ZL[5] + H + 0.10
for x0 in STK:
    xc = x0 + LW / 2
    for yc in (TY0 - SN_OFF, TY1 + SN_OFF):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=PR * 1.4, radius2=PR, depth=ZTOP - 22.0,
                              matrix=Matrix.Translation((xc, yc, (22.0 + ZTOP) / 2)))
        box(bm, (xc - 0.06, yc - 0.06, 22.0), (xc + 0.06, yc + 0.06, 22.03))                # בסיס
        for li in range(5):                                        # זרוע לרוחב המערכה – עליה ראשי הקנים
            zb = ZL[li] + H
            box(bm, (x0 + 0.02, yc - 0.018, zb - 0.02), (x0 + LW - 0.02, yc + 0.018, zb))
        for sx in (-1, 1):                                         # פיצול בראש
            bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=PR * 0.8, radius2=PR * 0.5, depth=0.14,
                                  matrix=Matrix.Translation((xc + sx * 0.045, yc, ZTOP + 0.05)) @ Matrix.Rotation(sx * 0.45, 4, 'Y'))
so = archive('lechem_snifin'); set_mesh(so, bm, [D.materials['gold']])
so['version'] = 'v70'; so['T'] = 'T-912'
so['source'] = 'רמב"ם בית הבחירה ג,יג "ארבעה סניפין של זהב היו לשלחן מפצלין בראשיהן"; מנחות יא,ו; צז,א (עומדים על הקרקע)'
so['model_assumption'] = 'צפונית ודרומית לשולחן, %.2f אמה משפתו; זרועות לראשי הקנים – הנחת מודל' % SN_OFF

# ================= T-918: כלי השרת על שולחן הכסף =================
silver = D.materials['silver_klei_sharet']; gold = D.materials['gold']
kt = D.objects['shulchan_kesef_maarav_kevesh']; kv = [kt.matrix_world @ v.co for v in kt.data.vertices]
KZ = max(v.z for v in kv)                                          # 17.5


def lathe(bm, prof, c, mi, seg=40):
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    res = bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=seg, use_merge=True)
    new = {v for v in bm.verts if v.is_valid}
    bmesh.ops.remove_doubles(bm, verts=list(new), dist=1e-6)
    return mi


def vessel(kind, c, mat_i, bm, owned):
    before = set(bm.verts)
    if kind == 'mizrak':      # קערה רחבה ועמוקה על עקב נמוך
        prof = [(0, 0), (0.075, 0), (0.08, 0.012), (0.06, 0.022), (0.10, 0.03), (0.17, 0.08), (0.20, 0.14), (0.205, 0.15),
                (0.19, 0.15), (0.16, 0.085), (0.09, 0.042), (0, 0.036)]
    elif kind == 'kos':       # כוס על רגל
        prof = [(0, 0), (0.045, 0), (0.048, 0.008), (0.012, 0.018), (0.010, 0.07), (0.03, 0.085), (0.06, 0.12),
                (0.065, 0.17), (0.058, 0.17), (0.052, 0.125), (0.02, 0.092), (0, 0.09)]
    elif kind == 'bazich':    # בזך שטוח בעל שוליים
        prof = [(0, 0), (0.05, 0), (0.052, 0.008), (0.075, 0.012), (0.09, 0.04), (0.095, 0.05), (0.087, 0.05),
                (0.07, 0.02), (0, 0.016)]
    lathe(bm, prof, c, mat_i)
    new = [v for v in bm.verts if v not in before]
    for v in new: v.co += Vector(c)
    for fc in bm.faces:
        if all(v in new for v in fc.verts): fc.material_index = mat_i
    owned.append((kind, 'זהב' if mat_i else 'כסף', tuple(round(x, 2) for x in c)))


bm = bmesh.new(); items = []
XA, XB = -83.24, -82.76
for kind, y, mi, x in (('mizrak', -2.10, 0, XA), ('mizrak', -1.42, 1, XA), ('mizrak', -0.74, 0, XA),
                       ('kos', -2.18, 0, XB), ('kos', -1.98, 1, XB), ('bazich', -1.66, 1, XB), ('bazich', -1.40, 1, XB),
                       ('kos', -1.12, 0, XB)):
    vessel(kind, (x, y, KZ), mi, bm, items)
# כף כסף מונחת – קערית קטנה וידית
before = set(bm.verts)
lathe(bm, [(0, 0), (0.035, 0.004), (0.05, 0.02), (0.045, 0.022), (0.03, 0.008), (0, 0.006)], None, 0, seg=24)
for v in [v for v in bm.verts if v not in before]: v.co += Vector((XB, -0.80, KZ))
box(bm, (XB - 0.012, -0.75, KZ + 0.012), (XB + 0.012, -0.52, KZ + 0.024))
items.append(('kaf', 'כסף', (XB, -0.70, KZ)))
kl = archive('kelim_al_shulchan_kesef'); set_mesh(kl, bm, [silver, gold])
kl['version'] = 'v70'; kl['T'] = 'T-918'; kl['measure_id'] = 'M147'
kl['source'] = ('שקלים ו,ד "ועל של כסף כלי שרת"; רמב"ם בית הבחירה ב,טו; רמב"ם תמידין ומוספין ו,א; '
                'תפארת ישראל (יכין) תמיד ג,ד – הכלים שהוצאו מלשכת הכלים מונחים על שולחן הכסף')
kl['design'] = ('v70 (T-918): 3 מזרקים (2 כסף, 1 זהב), 3 כוסות (2 כסף, 1 זהב), 2 בזיכי זהב, כף כסף – חלקים, ריקים; '
                'מבחר מייצג – הנחת מודל (המקור אינו מונה); ב-v60: 2 מזרקים, כף ומחתה')
kl['vessels'] = len(items)
print('T-918 vessels', items)

sc['model_version'] = 'v70'
sc['v70_note'] = ('T-912 lechem_hapanim teiva prutza (upright walls flush with table edge, developed %.2f tefachim), '
                  'lechem_kanim %d, lechem_snifin 4 on floor; T-918 kelim_al_shulchan_kesef %d smooth silver/gold vessels; '
                  'old meshes archv70_* in archive_v70' % (dev / T, nk, len(items)))
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v70')
