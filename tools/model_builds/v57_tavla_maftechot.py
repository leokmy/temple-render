# v57 – הטבלא של מפתחות העזרה בבית המוקד (T-621), וכלי הניסוך לשוט ניסוך היין (T-614).
# סוכן א, לילה ל, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v57_tavla_maftechot.py work/model.blend   (שומר את הקובץ במקומו)
#
# מקורות (נוסח data/texts, ספריא):
#  - מידות א,ח: "בית המוקד, כפה, ובית גדול היה, מקף רובדין של אבן, וזקני בית אב ישנים שם, ומפתחות העזרה בידם".
#  - מידות א,ט: "ומקום היה שם, אמה על אמה, וטבלא של שיש וטבעת היתה קבועה בה, ושלשלת שהמפתחות היו תלויות בה. הגיע זמן הנעילה,
#    הגביה את הטבלא בטבעת ונטל את המפתחות מן השלשלת, ונעל הכהן מבפנים... גמר מלנעל, החזיר את המפתחות לשלשלת ואת הטבלא
#    למקומה, נתן כסותו עליה, ישן לו".
#  - תמיד א,א: "וזקני בית אב ישנים שם, ומפתחות העזרה בידם".
#  - תוספות יום טוב מידות א,ט: הכהן ישן על הטבלא (שומר המפתחות בגופו).
#
# במודל (אוסף moked_tavla_v57):
#  1. moked_tavla_bor – ה"מקום" אמה על אמה ברצפת הטרקלין (x ‎-170.5..-169.5, y 122.9..123.9; בין שורת פרחי הכהונה לרובד הזקנים).
#     הרצפה (moked__m_ffffff_0.00_0.90_tex) נחתכת בו בבוליאני; דפנות ותחתית אבן. עומק אמה – הנחת מודל, אין לו מקור.
#     בתוכו moked_tavla_shalshelet – שלשלת ממוט ברזל בדופן הצפונית, ועליה moked_maftechot_1..5 – מפתחות ברונזה תלויים
#     (אורך מפתח כחצי אמה – הנחת מודל).
#  2. moked_tavla_maftechot – טבלא של שיש אמה על אמה, בגובה הרצפה (מצב "סגור", ברירת המחדל: אחרי הנעילה), ובה
#     moked_tavla_tabaat – טבעת קבועה. המידה – M146, measure_guard.
#  3. yashen_tavla_* – כהן ישן על הטבלא, כסותו פרושה עליה ("נתן כסותו עליה, ישן לו") – בציר מזרח-מערב, בלי פנים, בכסות עצמו.
#  4. מצב "פתוח" – tavla_open_v57_* (מוסתר ברינדור; שוט מציג ב-"show" ומסתיר את 2–3 ב-"hide"): הטבלא מוגבהת בטבעת ונשענת
#     על שפת המקום (‎~75°), והשלשלת והמפתחות גלויים; tavla_open_v57_light – אור אבוקה חם (האבוקה עצמה – דמות kohen_avuka בשוט).
#  5. T-614 – nisuch_v57_* (מוסתר ברינדור; שוט מציג): כלי כסף (קיתון) בידי הכהן שמעל הספל המזרחי (sefel_yayin), וזרם יין
#     כהה-עמום (כמעט חום-שחור, רוויה נמוכה – שלא ייראה כדם). הכהן עצמו – דמות kohen_omed בשוט, מגבו.
#     מקור: סוכה ד,ט ("מזרחי של יין"); רמב"ם תמידין ומוספין י,ז; תמיד ז,ג. גודל הכלי – הנחת מודל.
#  אין שינוי במידה קיימת.
import bpy, bmesh, sys, math
from mathutils import Vector, Euler

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v57': print('already v57'); sys.exit(0)
assert sc.get('model_version') == 'v56', sc.get('model_version')

FLOOR = 16.5
X0, X1, Y0, Y1 = -170.5, -169.5, 122.9, 123.9      # ה"מקום" – אמה על אמה
CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2
DEPTH = 1.0                                        # הנחת מודל
SRC = ('מידות א,ט "ומקום היה שם, אמה על אמה, וטבלא של שיש וטבעת היתה קבועה בה, ושלשלת שהמפתחות היו תלויות בה"; '
       'תמיד א,א "ומפתחות העזרה בידם"')

col = D.collections.get('moked_tavla_v57') or D.collections.new('moked_tavla_v57')
if col.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(col)
col['note'] = 'T-621: ' + SRC


def mat(name, rgb, rough, metal=0.0, emit=None):
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    return m


M_MARBLE = D.materials.get('marble_tavla_v55') or mat('marble_tavla_v57', (0.90, 0.89, 0.86), 0.35)
M_BRONZE = D.materials.get('bronze_tabaat_v55') or mat('bronze_v57', (0.30, 0.24, 0.17), 0.45, 1.0)
M_KEY = mat('bronze_maftech_v57', (0.55, 0.38, 0.20), 0.38, 1.0)
M_IRON = mat('iron_shalshelet_v57', (0.12, 0.11, 0.10), 0.5, 1.0)
M_STONE = D.materials.get('limestone_ashlar') or mat('stone_v57', (0.6, 0.55, 0.47), 0.85)
M_WOOL = D.materials.get('yisrael_wool_A') or mat('wool_own_v57', (0.33, 0.25, 0.18), 0.9)
M_HAIR = D.materials.get('hair_dark_v54') or mat('hair_dark_v57', (0.035, 0.025, 0.02), 0.6)
M_SILVER = D.materials.get('silver_sefel_v55') or mat('silver_v57', (0.86, 0.86, 0.84), 0.22, 1.0)
# יין הנסך – אדום-חום כהה מאוד ורוויה נמוכה (T-614: שלא ייראה כדם; visual_qa red_sat)
M_WINE = mat('yayin_nesech_v57', (0.075, 0.035, 0.03), 0.08)


def obj(name, bm, m, props=None):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = D.objects.new(name, me); col.objects.link(o)
    for k, v in (props or {}).items(): o[k] = v
    o['version'] = 'v57'
    return o


def box(c, s):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((c[0] + v.co.x * s[0], c[1] + v.co.y * s[1], c[2] + v.co.z * s[2]))
    return bm


def torus(R, r, segs=32, segr=10):
    bm = bmesh.new(); grid = []
    for i in range(segs):
        a = 2 * math.pi * i / segs; row = []
        for j in range(segr):
            b = 2 * math.pi * j / segr
            row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        grid.append(row)
    for i in range(segs):
        for j in range(segr):
            bm.faces.new((grid[i][j], grid[(i + 1) % segs][j], grid[(i + 1) % segs][(j + 1) % segr], grid[i][(j + 1) % segr]))
    return bm


def cyl(p0, p1, r, segs=12):
    bm = bmesh.new()
    d = Vector(p1) - Vector(p0)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
    mid = (Vector(p0) + Vector(p1)) / 2
    bmesh.ops.translate(bm, vec=mid, verts=bm.verts)
    return bm


def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o


# ---- 1. חיתוך המקום ברצפה, ודפנות הבור
floor = D.objects['moked__m_ffffff_0.00_0.90_tex']
# לא בוליאני (EXACT הרס את הרשת הלא-סגורה של הבית – נבדק): פאת הרצפה העליונה (z 16.5) שמכילה את המקום מוחלפת בארבע פאות
# סביב פתח אמה על אמה. שאר הרשת – והמעטפת (bbox) – לא משתנים.
bm = bmesh.new(); bm.from_mesh(floor.data); mw = floor.matrix_world; inv = mw.inverted()
uv = bm.loops.layers.uv.active
hit = None
for fc in bm.faces:
    ws = [mw @ v.co for v in fc.verts]
    if all(abs(w.z - FLOOR) < 1e-3 for w in ws) and min(w.x for w in ws) < X0 and max(w.x for w in ws) > X1 \
            and min(w.y for w in ws) < Y0 and max(w.y for w in ws) > Y1 and fc.normal.z > 0.5:
        hit = fc; break
assert hit is not None, 'floor face not found'
ws = [mw @ v.co for v in hit.verts]; fx0, fx1 = min(w.x for w in ws), max(w.x for w in ws); fy0, fy1 = min(w.y for w in ws), max(w.y for w in ws)
assert len(hit.verts) == 4, len(hit.verts)
mi = hit.material_index; bmesh.ops.delete(bm, geom=[hit], context='FACES_ONLY')
def V(x, y): return bm.verts.new(inv @ Vector((x, y, FLOOR)))
for (ax0, ay0, ax1, ay1) in [(fx0, fy0, fx1, Y0), (fx0, Y1, fx1, fy1), (fx0, Y0, X0, Y1), (X1, Y0, fx1, Y1)]:
    nf = bm.faces.new((V(ax0, ay0), V(ax1, ay0), V(ax1, ay1), V(ax0, ay1))); nf.material_index = mi
    if uv:
        for lp in nf.loops:
            w = mw @ lp.vert.co; lp[uv].uv = (w.x / 4.0, w.y / 4.0)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bm.normal_update(); bm.to_mesh(floor.data); bm.free(); floor.data.update()
floor['T_v57'] = 'T-621: נחתך בו מקום אמה על אמה לטבלא (מידות א,ט)'

T = 0.06    # עובי דופן הבור (בתוך הרצפה, מחוץ למקום)
bor = bmesh.new()
WD = DEPTH - 0.03     # ראש הדפנות מעט מתחת לרצפה – שלא יהיו פאות חופפות (coplanar, T-413)
for c, s in [((CX, Y0 - T / 2, FLOOR - 0.03 - WD / 2), (X1 - X0 + 2 * T, T, WD)),
             ((CX, Y1 + T / 2, FLOOR - 0.03 - WD / 2), (X1 - X0 + 2 * T, T, WD)),
             ((X0 - T / 2, CY, FLOOR - 0.03 - WD / 2), (T, Y1 - Y0, WD)),
             ((X1 + T / 2, CY, FLOOR - 0.03 - WD / 2), (T, Y1 - Y0, WD)),
             ((CX, CY, FLOOR - DEPTH - T / 2), (X1 - X0 + 2 * T, Y1 - Y0 + 2 * T, T))]:
    b = box(c, s); me = D.meshes.new('tmp'); b.to_mesh(me); b.free(); bor.from_mesh(me); D.meshes.remove(me)
o = obj('moked_tavla_bor', bor, M_STONE, {'T': 'T-621', 'source': SRC, 'inner': '1x1 amah (M146)',
                                          'design': 'עומק אמה – הנחת מודל, בלי מקור'})

# שלשלת: מוט ברזל לרוחב הדופן הצפונית, וממנו שלשלת חוליות יורדת, והמפתחות תלויים בה
Zbar = FLOOR - 0.12
bar = smooth(obj('moked_tavla_shalshelet_bar', cyl((X0 + 0.08, Y1 - 0.06, Zbar), (X1 - 0.08, Y1 - 0.06, Zbar), 0.018), M_IRON,
                 {'T': 'T-621', 'source': SRC}))
chain = bmesh.new(); z = Zbar - 0.03
for i in range(9):          # חוליות סגלגלות לסירוגין
    b = torus(0.032, 0.008, 16, 6)
    bmesh.ops.scale(b, vec=(1.0, 1.0, 1.0), verts=b.verts)
    rot = (math.radians(90), 0, math.radians(90 if i % 2 else 0))

    bmesh.ops.rotate(b, cent=(0, 0, 0), matrix=Euler(rot).to_matrix(), verts=b.verts)
    bmesh.ops.translate(b, vec=(CX, Y1 - 0.06, z), verts=b.verts)
    me = D.meshes.new('tmp'); b.to_mesh(me); b.free(); chain.from_mesh(me); D.meshes.remove(me)
    z -= 0.05
smooth(obj('moked_tavla_shalshelet', chain, M_IRON, {'T': 'T-621', 'source': SRC, 'kind': 'shalshelet'}))
Zring = z + 0.02            # טבעת אסיפה שבסוף השלשלת – בה המפתחות תלויים
smooth(obj('moked_tavla_shalshelet_ring', (lambda b: (bmesh.ops.rotate(b, cent=(0, 0, 0), matrix=Euler((math.radians(90), 0, 0)).to_matrix(), verts=b.verts),
                                                    bmesh.ops.translate(b, vec=(CX, Y1 - 0.06, Zring), verts=b.verts), b)[2])(torus(0.09, 0.012, 32, 8)),
           M_IRON, {'T': 'T-621'}))


def maftech(name, x, ang):
    """מפתח ברונזה: ראש טבעתי, קנה, ולשון עם שיניים. אורך כחצי אמה (הנחת מודל). תלוי מטבעת השלשלת, מסובב מעט."""
    L = 0.48
    b = torus(0.045, 0.01, 20, 6)
    bmesh.ops.rotate(b, cent=(0, 0, 0), matrix=Euler((math.radians(90), 0, 0)).to_matrix(), verts=b.verts)
    bmesh.ops.translate(b, vec=(0, 0, -0.05), verts=b.verts)
    for part in (cyl((0, 0, -0.095), (0, 0, -0.095 - L), 0.013, 10), box((0.035, 0, -0.095 - L + 0.05), (0.06, 0.012, 0.08)),
                 box((0.05, 0, -0.095 - L + 0.11), (0.03, 0.012, 0.03))):
        me = D.meshes.new('tmp'); part.to_mesh(me); part.free(); b.from_mesh(me); D.meshes.remove(me)
    bmesh.ops.rotate(b, cent=(0, 0, 0), matrix=Euler((0, 0, ang)).to_matrix(), verts=b.verts)
    bmesh.ops.translate(b, vec=(x, Y1 - 0.06, Zring - 0.06), verts=b.verts)
    return smooth(obj(name, b, M_KEY, {'T': 'T-621', 'kind': 'maftech', 'source': 'מידות א,ט "ושלשלת שהמפתחות היו תלויות בה"',
                                       'design': 'צורת המפתח וגודלו – הנחת מודל'}))


for i, (dx, ang) in enumerate([(-0.07, 0.5), (-0.035, -0.3), (0.0, 0.15), (0.035, 0.7), (0.07, -0.6)], 1):
    maftech('moked_maftechot_%d' % i, CX + dx, ang)

# ---- 2. הטבלא במקומה (מצב סגור) והטבעת
t = obj('moked_tavla_maftechot', box((CX, CY, FLOOR - 0.04), (X1 - X0, Y1 - Y0, 0.1)), M_MARBLE,
        {'T': 'T-621', 'kind': 'tavla', 'source': SRC, 'measure': 'M146', 'state': 'סגור – אחרי הנעילה'})
ring = smooth(obj('moked_tavla_tabaat', torus(0.11, 0.018), M_BRONZE, {'T': 'T-621', 'source': 'מידות א,ט "וטבעת היתה קבועה בה"'}))
ring.location = (CX, CY, FLOOR + 0.02)

# ---- 3. הכהן הישן על הטבלא, כסותו עליה (בלי פנים; בכסות עצמו)
L = 3.5; Ys = CY
kes = obj('yashen_tavla_kesut_prusa', box((CX + 0.2, Ys, FLOOR + 0.035), (L + 0.1, 1.15, 0.07)), M_WOOL)
body = smooth(obj('yashen_tavla_kesut', (lambda b: b)(bmesh.new()), M_WOOL))
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.5)
for v in bm.verts: v.co = Vector((CX + 0.45 + v.co.x * (L - 0.55), Ys + v.co.y * 0.86, FLOOR + 0.07 + 0.2 + v.co.z * 0.46))
bm.to_mesh(body.data); bm.free(); smooth(body)
head = obj('yashen_tavla_rosh', bmesh.new(), M_HAIR)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=0.5)
for v in bm.verts: v.co = Vector((CX - L / 2 + 0.62 + v.co.x * 0.46, Ys + v.co.y * 0.42, FLOOR + 0.07 + 0.25 + v.co.z * 0.44))
bm.to_mesh(head.data); bm.free(); smooth(head)
# קפל הכסות על הראש (כמו T-586 ב-v56 – "ומתכסין בכסות עצמן"; בלי פנים)
kaf = obj('yashen_tavla_kafal', bmesh.new(), M_WOOL)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=0.5)
for v in bm.verts: v.co = Vector((CX - L / 2 + 0.66 + v.co.x * 0.6, Ys + v.co.y * 0.54, FLOOR + 0.07 + 0.29 + v.co.z * 0.5))
bm.to_mesh(kaf.data); bm.free(); smooth(kaf)
M_LINEN = D.materials.get('kohen_linen') or mat('linen_v57', (0.85, 0.83, 0.78), 0.7)
# בגדי הקודש מקופלים "כנגד ראשיהן" – ליד הראש, לא תחתיו (תמיד כז,א; רמב"ם בית הבחירה ח,ו; T-611) – מצפון לראש, על הרצפה
beg = obj('yashen_tavla_begadim', box((CX - L / 2 + 0.62, Ys + 0.82, FLOOR + 0.11), (0.55, 0.42, 0.22)), M_LINEN)
for o in (kes, body, head, kaf, beg):
    o['T'] = 'T-621'; o['face'] = 'none'; o['kind'] = 'yashen_tavla'
    o['source'] = 'מידות א,ט "החזיר את המפתחות לשלשלת ואת הטבלא למקומה, נתן כסותו עליה, ישן לו"; תוספות יום טוב שם'

# ---- 4. מצב פתוח (מוסתר; שוט מציג): הטבלא מוגבהת בטבעת ונשענת על שפת המקום הדרומית
op = obj('tavla_open_v57_slab', box((0, 0.5, 0.05), (1.0, 1.0, 0.1)), M_MARBLE, {'T': 'T-621', 'state': 'פתוח – הגביה את הטבלא בטבעת'})
op.location = (CX, Y0 - 0.02, FLOOR); op.rotation_euler = (math.radians(104), 0, 0)   # ציר בשפה הדרומית: מורמת מעבר לאנך ונשענת דרומה
opr = smooth(obj('tavla_open_v57_tabaat', torus(0.11, 0.018), M_BRONZE, {'T': 'T-621'}))
opr.parent = op; opr.location = (0, 0.5, 0.12); opr.rotation_euler = (math.radians(20), 0, 0)
ld = D.lights.new('tavla_open_v57_light', 'POINT'); ld.energy = 30.0; ld.color = (1.0, 0.62, 0.32); ld.shadow_soft_size = 0.25
lo = D.objects.new('tavla_open_v57_light', ld); col.objects.link(lo); lo.location = (CX + 0.75, CY + 0.85, FLOOR + 1.7)
for o in (op, opr, lo):
    o.hide_render = True; o['version'] = 'v57'; o['note'] = 'מצב פתוח – מוצג רק בשוט (show: tavla_open_v57_)'

# ---- 5. T-614 – כלי הניסוך וזרם היין (מוסתרים; שוט מציג nisuch_v57_)
SX, SY, TOP = -83.2, 22.17, 24.833          # sefel_yayin
kz = TOP + 1.55
kb = bmesh.new()
prof = [(0.0, 0.0), (0.10, 0.0), (0.15, 0.08), (0.16, 0.22), (0.10, 0.36), (0.075, 0.44), (0.09, 0.50)]
segs = 32; rings = []
for r, h in prof:
    rings.append([kb.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), h)) for i in range(segs)])
for a, b in zip(rings[:-1], rings[1:]):
    for i in range(segs):
        j = (i + 1) % segs
        try: kb.faces.new((a[i], a[j], b[j], b[i]))
        except ValueError: pass
bmesh.ops.rotate(kb, cent=(0, 0, 0), matrix=Euler((math.radians(-58), 0, 0)).to_matrix(), verts=kb.verts)   # מוטה דרומה – יוצק
bmesh.ops.translate(kb, vec=(SX, SY + 0.42, kz), verts=kb.verts)
kli = smooth(obj('nisuch_v57_kiton', kb, M_SILVER, {'T': 'T-614', 'source': 'סוכה ד,ט; רמב"ם תמידין ומוספין י,ז', 'design': 'צורת הכלי וגודלו – הנחת מודל'}))
# פי הכלי לאחר ההטיה: (0, 0.09*.., 0.5) מסובב ‎-58° סביב x
lip = Euler((math.radians(-58), 0, 0)).to_matrix() @ Vector((0, 0, 0.5))
p0 = Vector((SX, SY + 0.42, kz)) + lip
p1 = Vector((SX, SY, TOP + 0.24))
pts = [p0.lerp(p1, s) + Vector((0, 0, -0.18 * math.sin(math.pi * s) * 0)) for s in (0, 1)]
st = bmesh.new()
n = 10
for k in range(n):
    s0, s1 = k / n, (k + 1) / n
    a = p0.lerp(p1, s0); b = p1 if k == n - 1 else p0.lerp(p1, s1)
    a.y += 0.12 * (1 - s0) ** 2 * s0; b.y += 0.12 * (1 - s1) ** 2 * s1      # קשת קלה של הזרם
    c = cyl(a, b, 0.022 - 0.008 * s0, 10)
    me = D.meshes.new('tmp'); c.to_mesh(me); c.free(); st.from_mesh(me); D.meshes.remove(me)
zerem = smooth(obj('nisuch_v57_zerem', st, M_WINE, {'T': 'T-614', 'note': 'יין כהה-עמום – לא אדום רווי'}))
pool = obj('nisuch_v57_yayin_basefel', (lambda b: (bmesh.ops.create_circle(b, cap_ends=True, radius=0.19, segments=32), b)[1])(bmesh.new()), M_WINE)
pool.location = (SX, SY, TOP + 0.22)
for o in (kli, zerem, pool):
    o.hide_render = True; o['note_show'] = 'מוצג רק בשוט ניסוך היין (show: nisuch_v57_)'

sc['model_version'] = 'v57'
sc['v57_note'] = ('T-621: moked_tavla_v57 – מקום אמה על אמה ברצפת הטרקלין, טבלא של שיש, טבעת, שלשלת ו-5 מפתחות; כהן ישן על הטבלא '
                  '(מידות א,ח–ט; תמיד א,א); מצב פתוח tavla_open_v57_ (מוסתר). T-614: nisuch_v57_ – קיתון ויין כהה מעל sefel_yayin (מוסתר)')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v57')
