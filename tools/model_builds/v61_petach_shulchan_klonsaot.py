# v61 – פתח המסיבה (T-700), שולחן הכסף ושולחן השיש בעיצוב מסורתי (T-700), סימון טבלת השיתין (T-703),
#        קצות הכלונסות נוגעים בכותל ואינם חודרים (T-709).
# סוכן א, לילה לד, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v61_petach_shulchan_klonsaot.py work/model.blend   (שומר את הקובץ במקומו)
#
# מקורות:
#  - מידות א,ט; תמיד א,א: "יוצא והולך לו במסבה ההולכת תחת הבירה, והנרות דולקים מכאן ומכאן". אין מידה למדרגות ולפתח –
#    הכל הנחת מודל. הממצא (T-700): ראש המדרגות של v60 (Y_TOP 126.27) נמצא בתוך הכותל הצפוני של הלשכה (פניו ב-y 125.4),
#    ולכן המדרגה הנראית הראשונה הייתה 15.487 – אמה שלמה מתחת לרצפה (16.5), והפתח היה סגור במעקה מכל צד.
#    התיקון: ארבע מדרגות עליונות (רום 0.5 אמה, שלח 0.35) מן הכותל ועד שהן מתאחדות עם המדרגות של v60, ופתח כניסה
#    במעקה המזרחי (מצד בית המוקד) בקצה הצפוני; נר חרס על המעקה המערבי בראש המדרגות (הנחת מודל – תאורה).
#  - שקלים ו,ד; רמב"ם בית הבחירה ב,טו – שני השולחנות במערב הכבש. אין מידה ואין צורה במקור: רגליים מחורטות, מסגרת
#    וכסף מוקהה במקום "שולחן נירוסטה" (הערת ביקורת T-700) – הנחת מודל אסתטית בלבד; המידות (2×1, גובה 1.5) לא שונו.
#  - מידות ג,ג: "ולמטה ברצפה באותה הקרן היה מקום אמה על אמה וטבלא של שיש וטבעת היתה קבועה בה, שבה יורדין לשיתין
#    ומנקין אותו" – tavla_shayish היא טבלת השיתין, ואינה שולחן השיש של שקלים ו,ד (T-703).
#  - מידות ג,ח: "וכלונסות של ארז היו קבועין מכתלו של היכל לכתלו של אולם"; כסף משנה בית הבחירה א,ט (הובא בתוספות יום טוב שם): "לא קבועים ממש ...
#    אלא קבועים בעלמא בלא בנין" (משום "לא תטע לך כל עץ") – הקצוות נוגעים בפני הכותל ואינם נכנסים לתוכו (T-709).
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v61': print('already v61'); sys.exit(0)
assert sc.get('model_version') == 'v60', sc.get('model_version')

col = D.collections.get('v61_night34') or D.collections.new('v61_night34')
if col.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(col)


def W(o): return [o.matrix_world @ v.co for v in o.data.vertices]


def bbx(n):
    q = W(D.objects[n]); return [min(v[i] for v in q) for i in range(3)], [max(v[i] for v in q) for i in range(3)]


def box(bm, c0, c1):
    m = Matrix.Translation(((c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2, (c0[2] + c1[2]) / 2)) @ Matrix.Diagonal(
        (c1[0] - c0[0], c1[1] - c0[1], c1[2] - c0[2], 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def mk(name, bm, mat, props, coll=None):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = D.objects.new(name, me); (coll or col).objects.link(o)
    for k, v in props.items(): o[k] = v
    o['version'] = 'v61'
    return o


def archive(o):
    """לא מוחקים – עותק מוסתר בשם archv60_ (כמו archv52_)."""
    c = o.copy(); c.data = o.data.copy(); c.name = 'archv60_' + o.name; c.hide_render = True; c.hide_viewport = True
    col.objects.link(c); return c


# ================= 1. T-700 – ראש המדרגות ופתח הכניסה =================
XT, WT = -177.35, 2.0
Z_TOP = 16.5
dg = bpy.context.evaluated_depsgraph_get()
r = sc.ray_cast(dg, Vector((XT, 123.5, 18.5)), Vector((0, 1, 0)))
assert r[0], 'north wall of the lishka not found'
Y_WALL = r[1].y                       # פני הכותל הצפוני מבפנים (≈125.4; ההילה moked_medura_haze מסתיימת ב-125.35)
if r[4].name == 'moked_medura_haze':
    r = sc.ray_cast(dg, r[1] + Vector((0, 0.002, 0)), Vector((0, 1, 0))); Y_WALL = r[1].y
print('north wall y', round(Y_WALL, 3), r[4].name)
# המדרגות של v60: מדרגה i – פני הדריכה ב-16.5-0.5(i+1)-0.013 בתחום y [126.27-0.55(i+1), 126.27-0.55i]
NEW = []                              # (z עליון, y0, y1)
TR = 0.35; y1 = Y_WALL
for k in range(4):
    zt = Z_TOP - 0.5 * (k + 1) + 0.01  # 16.01, 15.51, 15.01, 14.51 – 0.023 מעל המדרגות הישנות (לא במישור אחד, coplanar_check)
    NEW.append((zt, y1 - TR, y1)); y1 -= TR
sb = bmesh.new()
for zt, y0, y1_ in NEW:
    box(sb, (XT - WT / 2 + 0.015, y0, zt - 1.6), (XT + WT / 2 - 0.015, y1_, zt))   # 0.015 – לא במישור אחד עם צדי המדרגות הישנות
M_FLOOR = D.materials['mesiba_floor_v60']
roshm = mk('mesiba_v61_madregot_rosh', sb, M_FLOOR, {
    'T': 'T-700', 'source': 'מידות א,ט; תמיד א,א (אין מידה למדרגות)',
    'design': 'ארבע מדרגות עליונות, רום 0.5 אמה ושלח 0.35, מפני הכותל הצפוני (y %.2f) ועד שהן מתאחדות עם מדרגות v60 – '
              'שלא תהיה ירידה של אמה שלמה מן הרצפה; הנחת מודל' % Y_WALL})
for p in roshm.data.polygons: p.use_smooth = False
# פתח כניסה במעקה המזרחי בקצה הצפוני (מצד בית המוקד): הורדת קודקודי הראש של המעקה לגובה הרצפה
w = D.objects['mesiba_v60_kotlim']; archive(w)
mw = w.matrix_world; inv = mw.inverted(); low = 0; Y_ENT = NEW[2][1]          # רוחב הפתח: שלוש המדרגות העליונות (≈1.05 אמה)
for v in w.data.vertices:
    p = mw @ v.co
    if p.x > XT + WT / 2 - 1e-3 and abs(p.z - (Z_TOP + 0.5)) < 1e-3 and p.y >= Y_ENT - 1e-3 - 0.25:
        v.co = inv @ Vector((p.x, p.y, Z_TOP - 0.02)); low += 1
w.data.update()
w['v61'] = 'T-700: המעקה המזרחי הונמך בקצה הצפוני (y ≥ %.2f) – פתח כניסה מבית המוקד אל ראש המדרגות; הנחת מודל' % (Y_ENT - 0.25)
print('parapet verts lowered', low)
# נר חרס על המעקה המערבי בראש המדרגות ואור – הפתח מואר מתוכו (הנחת מודל, בהמשך ל"והנרות דולקים מכאן ומכאן")
M_CLAY = D.materials['ner_cheres_v60']; M_FLAME = D.materials['ner_flame_v60']
xn, yn, zn = XT - WT / 2 - 0.3, Y_WALL - 0.9, Z_TOP + 0.5
nb = bmesh.new(); bmesh.ops.create_cone(nb, cap_ends=True, segments=12, radius1=0.09, radius2=0.12, depth=0.08,
                                         matrix=Matrix.Translation((xn, yn, zn + 0.04)))
ner = mk('mesiba_v61_ner_rosh', nb, M_CLAY, {'T': 'T-700', 'source': 'מידות א,ט "והנרות דולקים מכאן ומכאן"',
                                              'design': 'נר חרס על המעקה בראש המדרגות – הנחת מודל'})
fb = bmesh.new(); bmesh.ops.create_cone(fb, cap_ends=True, segments=6, radius1=0.025, radius2=0.0, depth=0.09,
                                         matrix=Matrix.Translation((xn + 0.06, yn, zn + 0.125)))
mk('mesiba_v61_ner_rosh_lehava', fb, M_FLAME, {'T': 'T-700'})
L = D.lights.new('mesiba_v61_ner_rosh_light', 'POINT'); L.energy = 30; L.color = (1.0, 0.62, 0.3); L.shadow_soft_size = 0.05
lo = D.objects.new(L.name, L); lo.location = (xn + 0.1, yn, zn + 0.2); col.objects.link(lo)

# ================= 2. T-700 – השולחנות במערב הכבש: רגליים מחורטות, מסגרת, כסף מוקהה =================
sm = D.materials.get('silver_shulchan_v61')
if sm is None:
    sm = D.materials.new('silver_shulchan_v61'); sm.use_nodes = True
    N = sm.node_tree.nodes; Lk = sm.node_tree.links; p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.66, 0.64, 0.6, 1); p.inputs['Metallic'].default_value = 1.0
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 38.0; nz.inputs['Detail'].default_value = 6.0
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.34; mr.inputs['To Max'].default_value = 0.55
    Lk.new(nz.outputs['Fac'], mr.inputs['Value']); Lk.new(mr.outputs['Result'], p.inputs['Roughness'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.05; bp.inputs['Distance'].default_value = 0.002
    Lk.new(nz.outputs['Fac'], bp.inputs['Height']); Lk.new(bp.outputs['Normal'], p.inputs['Normal'])
    sm['v61'] = 'T-700: כסף מוקהה ורוקע (חספוס 0.34–0.55, בליטה עדינה) – לא "נירוסטה"'
FLOOR, H = 16.0, 1.5
PROF = [(0.000, 0.075), (0.05, 0.075), (0.06, 0.055), (0.12, 0.05), (0.20, 0.08), (0.28, 0.05), (0.36, 0.042), (0.95, 0.05),
        (1.02, 0.068), (1.07, 0.068), (1.10, 0.05), (1.16, 0.06), (1.20, 0.06)]       # רגל מחורטת (z, רדיוס) – הנחת מודל


def lathe(bm, cx, cy, z0, prof, seg=16):
    rings = []
    for z, rr in prof:
        rings.append([bm.verts.new((cx + rr * math.cos(2 * math.pi * k / seg), cy + rr * math.sin(2 * math.pi * k / seg), z0 + z))
                      for k in range(seg)])
    for A, B in zip(rings[:-1], rings[1:]):
        for k in range(seg):
            bm.faces.new((A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])


def rebuild_table(name, mat_):
    o = D.objects[name]; (a, b) = bbx(name); archive(o)
    x0, y0, x1, y1 = a[0], a[1], b[0], b[1]
    bm = bmesh.new()
    box(bm, (x0, y0, FLOOR + H - 0.07), (x1, y1, FLOOR + H))                            # הלוח
    box(bm, (x0 + 0.035, y0 + 0.035, FLOOR + H - 0.12), (x1 - 0.035, y1 - 0.035, FLOOR + H - 0.07))   # פס פרופיל מתחת ללוח
    ins = 0.11
    lx = (x0 + ins, x1 - ins); ly = (y0 + ins, y1 - ins)
    for xx in lx:
        for yy in ly:
            lathe(bm, xx, yy, FLOOR, PROF)
    zt0, zt1 = FLOOR + 1.20, FLOOR + H - 0.12                                            # מסגרת (סינור) בין הרגליים
    for yy in ly: box(bm, (lx[0], yy - 0.02, zt0), (lx[1], yy + 0.02, zt1))
    for xx in lx: box(bm, (xx - 0.02, ly[0], zt0), (xx + 0.02, ly[1], zt1))
    for xx in lx: box(bm, (xx - 0.018, ly[0], FLOOR + 0.27), (xx + 0.018, ly[1], FLOOR + 0.31))   # שלב תחתון לאורך
    box(bm, (lx[0], (y0 + y1) / 2 - 0.018, FLOOR + 0.27), (lx[1], (y0 + y1) / 2 + 0.018, FLOOR + 0.31))
    me = o.data; bm.to_mesh(me); bm.free()
    inv = o.matrix_world.inverted()
    for v in me.vertices: v.co = inv @ v.co
    me.materials.clear(); me.materials.append(mat_)
    for pg in me.polygons: pg.use_smooth = True
    me.update()
    o['design'] = ('שולחן 2×1 אמות, גובה 1.5 – הנחת מודל מתועדת (אין מידה במקור); v61 (T-700): לוח עם פס פרופיל, '
                   'ארבע רגליים מחורטות, מסגרת ושלב תחתון – עיצוב מסורתי, הנחת מודל אסתטית')
    o['version'] = 'v61'


rebuild_table('shulchan_kesef_maarav_kevesh', sm)
rebuild_table('shulchan_shayish_maarav_kevesh', D.objects['shulchan_shayish_maarav_kevesh'].data.materials[0])

# ================= 3. T-703 – טבלת השיתין =================
t = D.objects['tavla_shayish']
t['identity'] = 'tavla_shitin'
t['title_he'] = 'טבלת השיתין – טבלא של שיש בקרן המערבית-דרומית (מקום אמה על אמה), שבה יורדין לשיתין ומנקין אותו'
t['not'] = 'אינה שולחן השיש שבמערב הכבש (שקלים ו,ד; רמב"ם בית הבחירה ב,טו) – זה shulchan_shayish_maarav_kevesh'
t['source'] = 'מידות ג,ג; רמב"ם בית הבחירה ב,יב'
t['T_v61'] = 'T-703'
D.objects['tavla_shayish_tabaat']['identity'] = 'tavla_shitin_tabaat'

# ================= 4. T-709 – קצות הכלונסות נוגעים בכותל =================
GAP = 0.015
for n in ('klonsaot_arez_S', 'klonsaot_arez_N'):
    o = D.objects[n]; archive(o); (a, b) = bbx(n)
    xa, xb = -125.0 + GAP, -114.0 - GAP
    mw = o.matrix_world; inv = mw.inverted()
    for v in o.data.vertices:
        p = mw @ v.co; p.x = xa + (p.x - a[0]) / (b[0] - a[0]) * (xb - xa); v.co = inv @ p
    o.data.update()
    o['design'] = ('אורך = עומק האולם 11 (מידות ד,ז); v61 (T-709): הקצוות נוגעים בפני הכותל (מרווח %.3f) ואינם נכנסים לתוכו – '
                   'כסף משנה בית הבחירה א,ט (הובא בתוספות יום טוב מידות ג,ח) "לא קבועים ממש ... אלא קבועים בעלמא בלא בנין"; חתך 0.6 וגובה – הנחת מודל' % GAP)
    o['version'] = 'v61'

sc['model_version'] = 'v61'
sc['v61_note'] = ('T-700: mesiba_v61_madregot_rosh + פתח במעקה המזרחי + נר בראש המדרגות; השולחנות במערב הכבש – רגליים מחורטות, '
                  'silver_shulchan_v61; T-703: tavla_shayish identity=tavla_shitin (מידות ג,ג); T-709: klonsaot נוגעים בכותל '
                  '(תוי"ט מידות ג,ח). לא שונתה שום מידה מ-data/measures.json')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v61')
