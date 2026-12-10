# v72 – פיצולי הסניפין (T-975), הגפן של זהב צפופה במרקם מרוקע (T-966), הכהן הגורף במגריפה אל הפסכתר (T-965),
#        והסתרת המון העומדים בשוטי לילה (T-968 – תיוג אוספים; ההסתרה ב-tools/render_frames.py).
# סוכן א, לילה מה, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v72_pitzulim_gefen_goref.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-975 (ברטנורא מנחות יא,ו "וכמנין הקנים כך מנין הפצולים"; רש"י מנחות צד,ב; כסף משנה בית הבחירה ג,יג; data/decision_t934.md):
#   לכל ראש קנה – פיצול משלו: מזלג קטן בצורת U על הזרוע של הסניף, שראש הקנה נח בתוכו. 14 פיצולים לכל סניף (3×4+2 כמספר
#   הקנים של המערכה), 56 בסך הכול, בעצם נפרד lechem_snifin_pitzulim. עידון בלבד – לא שונתה שום מידה; הסניפין והקנים במקומם.
# T-966 (מידות ג,ח "וגפן של זהב היתה עומדת על פתחו של היכל ומדלה על גבי כלונסות, כל מי שהוא מתנדב עלה או גרגיר או אשכול
#   מביא ותולה בה"): נוספו 260 עלים ו-54 אשכולות על השריגים הקיימים (gefen_v72_alim / gefen_v72_eshkolot), כולם בתוך מעטפת
#   הגפן הקיימת (נבדק ב-measure_guard – מקום הגפן לא השתנה), וחומר "זהב מרוקע" (zahav_mrukka_v72): בליטת Voronoi של
#   מכות פטיש, חספוס משתנה, ואשכולות מבריקים מעט יותר. העלים והאשכולות – עיצוב (מספרם וצורתם הנחת מודל).
# T-965 (תמיד ה,ה "ומורידין בה את הדשן מעל גבי המזבח"; תמיד ב,ב; רמב"ם תמידין ומוספין ב,יג):
#   אוסף חדש goref_pesachter_v72 (לא מקושר לסצנה – משמש רק כ-figures בשוט): כהן (kohen_A – יחף, בגדי כהונה, מצנפת) מגבו,
#   מגריפת נחושת (magrefa_v72) שבראשה מעט דשן, ופסכתר (מופע של רשת pesachter_v69 – אותן מידות, M173) ובו דשן אפור-לבן
#   בלי גחלים. הפסכתר שבמודל נשאר במקומו ליד הכבש; בשוט – עותק על ראש המזבח ליד התפוח (הנחת שוט, לא שינוי מודל).
# T-968 (תמיד א,ב – תרומת הדשן "קודם קריאת הגבר"; ההמון בעזרה ביום): הוספת התכונה hide_at_night לאוספים am_yisrael_v51,
#   duchan_leviim_v30 ו-tamid_shechita_v45. render_frames מסתיר אותם בכל שוט scene_time=night (אלא אם "crowd_at_night": true).
import bpy, bmesh, sys, math, random
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v72': print('already v72'); sys.exit(0)
assert sc.get('model_version') == 'v71', sc.get('model_version')
arch = D.collections.get('archive_v72') or D.collections.new('archive_v72')
if arch.name not in sc.collection.children: sc.collection.children.link(arch)
arch.hide_render = True; arch.hide_viewport = True
rng = random.Random(72)


def new_obj(name, bm, mats, coll, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth = smooth
    o = D.objects.new(name, me); coll.objects.link(o)
    return o


def islands_of(o):
    me = o.data; par = list(range(len(me.vertices)))
    def fd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for e in me.edges:
        a, b = fd(e.vertices[0]), fd(e.vertices[1]); par[a] = b
    g = {}
    for v in me.vertices: g.setdefault(fd(v.index), []).append(o.matrix_world @ v.co)
    return list(g.values())


# ================= T-975: פיצול לכל ראש קנה =================
kan = D.objects['lechem_kanim']; sn = D.objects['lechem_snifin']
kgr = islands_of(kan)
assert len(kgr) == 28, len(kgr)
sn_cols = [D.objects['lechem_snifin'].users_collection[0]]
# ציר הסניפין בצפון ובדרום: מתוך הרשת (עמודי הסניפין – הקודקודים הנמוכים, z≈22)
low = [sn.matrix_world @ v.co for v in sn.data.vertices if (sn.matrix_world @ v.co).z < 22.05]
ymid = sum(p.y for p in low) / len(low)
y_s = sum(p.y for p in low if p.y < ymid) / max(1, len([p for p in low if p.y < ymid]))
y_n = sum(p.y for p in low if p.y >= ymid) / max(1, len([p for p in low if p.y >= ymid]))
bm = bmesh.new(); nf = 0; T_ = 0.010; DEP = 0.030
for g in kgr:
    x0 = min(p.x for p in g); x1 = max(p.x for p in g); zb = min(p.z for p in g); zt = max(p.z for p in g)
    xc = (x0 + x1) / 2; rk = (x1 - x0) / 2; hgt = (zt - zb) * 0.85
    a = rk + T_
    prof = [(-a, -T_), (a, -T_), (a, hgt), (a - T_, hgt), (a - T_, 0.0), (-a + T_, 0.0), (-a + T_, hgt), (-a, hgt)]
    for yc in (y_s, y_n):
        fr = [bm.verts.new((xc + px, yc - DEP / 2, zb + pz)) for px, pz in prof]
        bk = [bm.verts.new((xc + px, yc + DEP / 2, zb + pz)) for px, pz in prof]
        bm.faces.new(fr[::-1]); bm.faces.new(bk)
        for i in range(len(prof)):
            j = (i + 1) % len(prof)
            bm.faces.new((fr[i], fr[j], bk[j], bk[i]))
        nf += 1
po = new_obj('lechem_snifin_pitzulim', bm, [D.materials['gold']], sn_cols[0], smooth=False)
po['version'] = 'v72'; po['T'] = 'T-975'; po['count'] = nf; po['per_snif'] = 14
po['source'] = ('ברטנורא מנחות יא,ו "וכמנין הקנים כך מנין הפצולים"; רש"י מנחות צד,ב; כסף משנה בית הבחירה ג,יג; '
                'רמב"ם בית הבחירה ג,יג "ארבעה סניפין של זהב היו לשלחן מפצלין בראשיהן"')
po['model_assumption'] = 'מזלג בצורת U לכל ראש קנה על זרוע הסניף; עובי וצורה – הנחת מודל; אין שינוי מידה'
sn['T975'] = 'v72: 14 פיצולים לכל סניף – lechem_snifin_pitzulim (ברטנורא מנחות יא,ו)'
print('T-975 forks', nf, 'snif y', round(y_s, 3), round(y_n, 3))

# ================= T-966: הגפן – עלים, אשכולות, זהב מרוקע =================
gold = D.materials['gold']
zm = D.materials.new('zahav_mrukka_v72'); zm.use_nodes = True
nt = zm.node_tree; N = nt.nodes; L = nt.links
for n in list(N): N.remove(n)
out = N.new('ShaderNodeOutputMaterial'); out.location = (800, 0)
bs = N.new('ShaderNodeBsdfPrincipled'); bs.location = (500, 0)
tc = N.new('ShaderNodeTexCoord'); tc.location = (-800, 0)
vor = N.new('ShaderNodeTexVoronoi'); vor.location = (-500, -200); vor.feature = 'F1'; vor.inputs['Scale'].default_value = 45.0
vor.inputs['Randomness'].default_value = 0.9
L.new(tc.outputs['Object'], vor.inputs['Vector'])
sm = N.new('ShaderNodeMath'); sm.operation = 'POWER'; sm.location = (-250, -200); sm.inputs[1].default_value = 0.5
L.new(vor.outputs['Distance'], sm.inputs[0])
bump = N.new('ShaderNodeBump'); bump.location = (250, -250)
bump.inputs['Strength'].default_value = 0.55; bump.inputs['Distance'].default_value = 0.006
L.new(sm.outputs[0], bump.inputs['Height']); L.new(bump.outputs['Normal'], bs.inputs['Normal'])
nz = N.new('ShaderNodeTexNoise'); nz.location = (-500, 150); nz.inputs['Scale'].default_value = 8.0; nz.inputs['Detail'].default_value = 5.0
L.new(tc.outputs['Object'], nz.inputs['Vector'])
rr = N.new('ShaderNodeMapRange'); rr.location = (-250, 150)
rr.inputs['To Min'].default_value = 0.16; rr.inputs['To Max'].default_value = 0.38
L.new(nz.outputs['Fac'], rr.inputs['Value']); L.new(rr.outputs['Result'], bs.inputs['Roughness'])
cramp = N.new('ShaderNodeValToRGB'); cramp.location = (0, 250)
cramp.color_ramp.elements[0].color = (0.62, 0.36, 0.09, 1); cramp.color_ramp.elements[1].color = (0.98, 0.74, 0.32, 1)
L.new(nz.outputs['Fac'], cramp.inputs['Fac']); L.new(cramp.outputs['Color'], bs.inputs['Base Color'])
bs.inputs['Metallic'].default_value = 1.0
L.new(bs.outputs['BSDF'], out.inputs['Surface'])
zm['T'] = 'T-966'; zm['note'] = 'זהב מרוקע: מכות פטיש (Voronoi) בבליטה, חספוס 0.16–0.38 – עיצוב'

gef_names = ['gefen__m_e0a82a_0.90_0.24_', 'gefen_v59_alim', 'gefen_v59_eshkolot', 'gefen_v59_sarigim']
env0 = [1e9] * 3; env1 = [-1e9] * 3
for n in gef_names:
    o = D.objects[n]
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for i in range(3): env0[i] = min(env0[i], w[i]); env1[i] = max(env1[i], w[i])
sc['gefen_envelope_v71'] = [round(v, 3) for v in env0 + env1]
# החומר הקודם נשמר; הגפן מקבלת את הזהב המרוקע
for n in gef_names:
    me = D.objects[n].data
    for i, m in enumerate(me.materials):
        if m == gold: me.materials[i] = zm
sar = D.objects['gefen_v59_sarigim']
spts = [sar.matrix_world @ v.co for v in sar.data.vertices]
gcol = D.objects['gefen_v59_alim'].users_collection[0]


def inside(p, m=0.02):
    return all(env0[i] + m <= p[i] <= env1[i] - m for i in range(3))


# עלים: עלה גפן בחמש אונות, מעט קעור, תלוי מן השריג
bm = bmesh.new(); nl = 0; tries = 0
while nl < 260 and tries < 5000:
    tries += 1
    p = rng.choice(spts) + Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), rng.uniform(-0.18, 0.02)))
    s = rng.uniform(0.16, 0.27)
    rot = Matrix.Rotation(rng.uniform(0, 2 * math.pi), 3, 'Z') @ Matrix.Rotation(rng.uniform(0.6, 1.4), 3, 'X')
    pts = []
    for k in range(25):
        th = 2 * math.pi * k / 25
        r = s * (0.55 + 0.45 * abs(math.cos(2.5 * th))) * (0.75 if 1.2 < th < 1.95 else 1.0)
        lx, ly = r * math.cos(th), r * math.sin(th) + s * 0.55
        pts.append(Vector((lx, ly, -0.25 * (lx * lx + (ly - s * 0.55) ** 2) / max(s, 1e-3))))
    wp = [p + rot @ q for q in pts]
    if not all(inside(q) for q in wp): continue
    c = bm.verts.new(p + rot @ Vector((0, s * 0.55, 0.02 * s)))
    vs = [bm.verts.new(q) for q in wp]
    for k in range(25): bm.faces.new((c, vs[k], vs[(k + 1) % 25]))
    nl += 1
al = new_obj('gefen_v72_alim', bm, [zm], gcol)
al['T'] = 'T-966'; al['version'] = 'v72'; al['kind'] = 'alim'; al['count'] = nl
al['source'] = 'מידות ג,ח "כל מי שהוא מתנדב עלה ... מביא ותולה בה"'
al['design'] = '%d עלים נוספים בחמש אונות, 0.16–0.27 אמה, על השריגים הקיימים – הנחת מודל' % nl
# אשכולות: חרוט של גרגרים תלוי מנקודה על השריג
bm = bmesh.new(); ne = 0; tries = 0
while ne < 54 and tries < 3000:
    tries += 1
    top = rng.choice(spts) + Vector((0, 0, -0.03))
    ln = rng.uniform(0.28, 0.42); ok = True; grapes = []
    for j in range(16):
        t = (j + 0.5) / 16; rad = (1 - t) * ln * 0.32 + 0.02
        a = rng.uniform(0, 2 * math.pi); q = top + Vector((rad * math.cos(a) * rng.random(), rad * math.sin(a) * rng.random(), -t * ln))
        if not inside(q, 0.0): ok = False; break
        grapes.append(q)
    if not ok: continue
    for q in grapes:
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rng.uniform(0.028, 0.038), matrix=Matrix.Translation(q))
    ne += 1
es = new_obj('gefen_v72_eshkolot', bm, [zm], gcol)
es['T'] = 'T-966'; es['version'] = 'v72'; es['kind'] = 'eshkol'; es['count'] = ne
es['source'] = 'מידות ג,ח "עלה, או גרגיר, או אשכול, מביא ותולה בה"'
es['design'] = '%d אשכולות נוספים, 16 גרגרים לכל אחד, תלויים מן השריגים – הנחת מודל' % ne
D.objects['gefen__m_e0a82a_0.90_0.24_']['T966'] = 'v72: +%d עלים, +%d אשכולות, זהב מרוקע (zahav_mrukka_v72); המקום לא שונה' % (nl, ne)
print('T-966 leaves', nl, 'clusters', ne, 'envelope', sc['gefen_envelope_v71'][:])

# ================= T-965: הכהן הגורף אל הפסכתר =================
gc = D.collections.new('goref_pesachter_v72'); gc.use_fake_user = True   # לא מקושר לסצנה – בלי fake user האוסף נמחק בשמירה
for o in D.collections['kohen_A'].objects: gc.objects.link(o)
nech = D.materials['nechoshet_pesachter_v69']
# המגריפה: ידית מן הידיים אל הכף שלפני הכהן (הכהן פונה ל-y שלילי במערכת האוסף)
bm = bmesh.new()
h0 = Vector((-0.25, -0.40, 1.85)); h1 = Vector((-0.55, -1.75, 0.18))
d = h1 - h0; ln = d.length
rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.032, radius2=0.032, depth=ln,
                      matrix=Matrix.Translation((h0 + h1) / 2) @ rot)
# הכף: טרפז מעט קעור, רוחב 0.55 עומק 0.45
bc = Vector((-0.58, -1.98, 0.05)); W2, DP = 0.28, 0.45
vs = []
for iy in range(4):
    row = []
    for ix in range(5):
        u = -1 + 2 * ix / 4; v = iy / 3
        row.append(bm.verts.new(bc + Vector((u * W2 * (1 - 0.15 * v), -DP / 2 + v * DP, 0.05 * u * u + 0.04 * v))))
    vs.append(row)
for iy in range(3):
    for ix in range(4): bm.faces.new((vs[iy][ix], vs[iy][ix + 1], vs[iy + 1][ix + 1], vs[iy + 1][ix]))
mg = new_obj('magrefa_v72', bm, [nech], gc)
mod = mg.modifiers.new('solid', 'SOLIDIFY'); mod.thickness = 0.02
mg['T'] = 'T-965'; mg['title_he'] = 'מגריפה'
mg['source'] = 'תמיד ב,ב; ה,ה; רמב"ם תמידין ומוספין ב,יג'
mg['model_assumption'] = 'מגריפת נחושת: ידית 2 אמות וכף 0.55×0.45 אמה – הנחת מודל, אין מידה במקור'
ash = D.materials['ash_T089']
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=0.18,
                          matrix=Matrix.Translation(bc + Vector((0, 0.02, 0.07))) @ Matrix.Diagonal((1.2, 1.0, 0.35, 1)))
new_obj('magrefa_deshen_v72', bm, [ash], gc)
# עותק הפסכתר (אותה רשת – אותן מידות) ובו דשן, לימינו של הכהן
pz = D.objects['pesachter_v69']; pcs = [pz.matrix_world @ Vector(c) for c in pz.bound_box]
pc = Vector((sum(c.x for c in pcs) / 8, sum(c.y for c in pcs) / 8, min(c.z for c in pcs)))
pcopy = D.objects.new('pesachter_goref_v72', pz.data); gc.objects.link(pcopy)
pcopy.matrix_world = Matrix.Translation(Vector((-1.45, -1.55, 0.0)) - pc) @ pz.matrix_world
pcopy['note'] = 'מופע של pesachter_v69 (M173) לשוט T-965 בלבד; הפסכתר שבמודל לא זז'
ptop = max(c.z for c in pcs) - pc.z
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.62,
                          matrix=Matrix.Translation(Vector((-1.45, -1.55, ptop - 0.12))) @ Matrix.Diagonal((1.0, 1.0, 0.28, 1)))
new_obj('pesachter_deshen_v72', bm, [ash], gc)
gc['T'] = 'T-965'
gc['source'] = 'תמיד ה,ה "ומורידין בה את הדשן מעל גבי המזבח"; תמיד ב,ב; רמב"ם תמידין ומוספין ב,יג'
gc['note'] = 'אוסף לשוט (figures) – לא מקושר לסצנה; כהן מגבו, יחף; דשן אפור-לבן בלי גחלים (יום חול)'
print('T-965 collection', [o.name for o in gc.objects][-5:])

# ================= T-968: המון בעזרה – מוסתר בלילה =================
for cn in ('am_yisrael_v51', 'duchan_leviim_v30', 'tamid_shechita_v45'):
    c = D.collections.get(cn)
    if c is not None:
        c['hide_at_night'] = True
        c['T968'] = 'v72: מוסתר בשוטי לילה (תמיד א,ב – תרומת הדשן קודם קריאת הגבר, לפני שבאו ישראל ולפני השחיטה)'
print('T-968 tagged')

sc['model_version'] = 'v72'
sc['v72_note'] = ('T-975 lechem_snifin_pitzulim 56 U-forks (14 per snif); T-966 gefen +%d leaves +%d clusters, zahav_mrukka_v72; '
                  'T-965 collection goref_pesachter_v72 (kohen_A + magrefa + pesachter instance with ash, figures only); '
                  'T-968 hide_at_night on am_yisrael_v51/duchan_leviim_v30/tamid_shechita_v45' % (nl, ne))
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v72')
