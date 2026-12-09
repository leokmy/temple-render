# v58 – כלונסות של ארז ודלית הגפן באולם (T-640א), הכוז על המעלה השנייה (T-640ב), חוטם ספל היין והנקב (T-632),
#       ועמוד העשן במרקם צפיפות משתנה וגוון אש מלמטה (T-588).
# סוכן א, לילה לא, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v58_klonsaot_kuz_chotem.py work/model.blend   (שומר את הקובץ במקומו)
#
# מקורות (נוסח data/texts, ספריא):
#  - מידות ג,ח: "וכלונסות של ארז היו קבועין מכתלו של היכל לכתלו של אולם, כדי שלא יבעט ... גפן של זהב היתה עומדת על
#    פתחו של היכל, ומדלה על גבי כלונסות".  תוספות יום טוב שם: "כעין דלית של גפן מגביהין אותה ע"ג עמודין של ארז".
#  - תמיד ג,ט: "והניח את הכוז על מעלה שניה ויצא"; תמיד ו,א: "נטל את הכוז ממעלה שניה, והשתחוה ויצא";
#    תמיד ג,ו: "והכוז דומה לקיתון גדול של זהב"; רמב"ם תמידין ומוספין ג,יז: "ומניח הכוז שם לפני המנורה על מעלה שניה
#    משלש מעלות שלפניה".
#  - סוכה ד,ט; רמב"ם תמידין ומוספין י,ז: "ומזרחי היה בו היין של נסך. והיו מנקבין כמין שני חטמין דקין".
#  - אבות ה,ה; יומא כא,ב – עמוד העשן (לא נצחה הרוח את עמוד העשן). המרקם – תיקון רינדור, בלי שינוי בגיאומטריה.
#
# במודל:
#  1. אוסף klonsaot_v58: klonsaot_arez_S / _N – שתי כלונסות ארז בגובה ראש הגפן (z 46.1–46.7), מכותל ההיכל (x ‎-125) לכותל
#     האולם (x ‎-114) – 11 אמות, עומק האולם (מידות ד,ז); צמודות לשני צדי פתח האולם (y ‎≤35, ‎≥55), שבהם הכותל קיים, ולכן
#     "קבועין" בשני הכתלים. עליהן klonsaot_dalit_1..7 – מוטות ארז רוחביים (y 34.4–55.6) – הדלית שהגפן "מודלה על גבה".
#     עובי הכלונס (0.6 אמה), מספר המוטות ומרווחם – הנחת מודל. הגפן עצמה (gefen__m_e0a82a…) – לא זזה.
#  2. kuz_v58_zahav – כוז זהב "דומה לקיתון גדול" על המעלה השנייה של menorah_even_maalot (z 22.667). מוסתר כברירת מחדל:
#     הוא שם רק בין הטבת חמשה נרות להטבת שנים (תמיד ג,ט; ו,א) – שוט מציג (show: kuz_v58_). גודלו – הנחת מודל.
#  3. nisuch_v58_* (מוסתר; שוט הניסוך מציג): חוטם כסף דק בתחתית הספל המזרחי (sefel_yayin) בצדו המזרחי, נקב כהה בראש
#     המזבח תחתיו, וטפטוף יין דק מן החוטם אל הנקב – "ויורד לשיתין". יין כהה-עמום (yayin_nesech_v57), לא אדום רווי.
#  4. smoke_maarachah_T104: הצפיפות מוכפלת ברעש תלת-ממדי שני (ענני עשן, לא קיר חלק), הצבע אפור-חם, ופליטה כתומה חלשה
#     בבסיס העמוד (z < 40) – אור האש מן המערכה. אין שינוי בגיאומטריה.
#  אין שינוי במידה קיימת.
import bpy, bmesh, sys, math
from mathutils import Vector, Euler

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v58': print('already v58'); sys.exit(0)
assert sc.get('model_version') == 'v57', sc.get('model_version')

col = D.collections.get('v58_night31') or D.collections.new('v58_night31')
if col.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(col)


def mat(name, rgb, rough, metal=0.0):
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    return m


M_CEDAR = mat('arez_klonsaot_v58', (0.36, 0.20, 0.11), 0.62)
M_GOLD = D.materials.get('gold') or mat('gold_v58', (1.0, 0.76, 0.33), 0.25, 1.0)
M_SILVER = D.materials.get('silver_sefel_v55') or mat('silver_v58', (0.86, 0.86, 0.84), 0.22, 1.0)
M_WINE = D.materials.get('yayin_nesech_v57') or mat('yayin_nesech_v58', (0.075, 0.035, 0.03), 0.08)
M_HOLE = mat('nekev_dark_v58', (0.012, 0.010, 0.009), 0.9)


def obj(name, bm, m, props=None):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = D.objects.new(name, me); col.objects.link(o)
    for k, v in (props or {}).items(): o[k] = v
    o['version'] = 'v58'
    return o


def box(c, s):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((c[0] + v.co.x * s[0], c[1] + v.co.y * s[1], c[2] + v.co.z * s[2]))
    return bm


def cyl(p0, p1, r, segs=12):
    bm = bmesh.new(); d = Vector(p1) - Vector(p0)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=(Vector(p0) + Vector(p1)) / 2, verts=bm.verts)
    return bm


def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o


# ---- 1. כלונסות של ארז והדלית (T-640א)
XH, XU = -125.0, -114.0          # כותל ההיכל (פניו המזרחיים) – כותל האולם (פניו המערביים); 11 אמות
ZB, ZT = 46.1, 46.7              # מעל ראש הגפן (46.0) – הנחת מודל
SRC_K = 'מידות ג,ח "וכלונסות של ארז היו קבועין מכתלו של היכל לכתלו של אולם, כדי שלא יבעט ... ומדלה על גבי כלונסות"'
for nm, y0, y1 in (('klonsaot_arez_S', 34.4, 35.0), ('klonsaot_arez_N', 55.0, 55.6)):
    o = obj(nm, box(((XH + XU) / 2, (y0 + y1) / 2, (ZB + ZT) / 2), (XU - XH + 0.04, y1 - y0, ZT - ZB)), M_CEDAR,   # 0.02 נעוץ בכל כותל (בלי פאות חופפות, T-413)
            {'T': 'T-640', 'kind': 'klonas', 'source': SRC_K,
             'design': 'אורך = עומק האולם 11 (מידות ד,ז); חתך 0.6 אמה וגובה מעל הגפן – הנחת מודל; צמודה לצד פתח האולם כדי שתהיה קבועה בכותל'})
for i in range(7):
    x = -124.6 + 1.2 * i
    o = obj('klonsaot_dalit_%d' % (i + 1), box((x, 45.0, ZT + 0.14), (0.28, 21.2, 0.28)), M_CEDAR,
            {'T': 'T-640', 'kind': 'dalit', 'source': 'תוספות יום טוב מידות ג,ח "כעין דלית של גפן"', 'design': 'מספר המוטות ומרווחם – הנחת מודל'})
gef = D.objects.get('gefen__m_e0a82a_0.90_0.24_')
if gef is not None: gef['note_v58'] = 'מודלה על גבי כלונסות (מידות ג,ח) – klonsaot_v58 מעליה; מקום הגפן לא שונה'

# ---- 2. הכוז על המעלה השנייה (T-640ב) – מוסתר; שוט הטבת הנרות מציג
STEP2_Z = 22.0 + 2.0 / 3.0
KX, KY = -160.05, 37.12
kb = bmesh.new(); segs = 32; rings = []
prof = [(0.0, 0.0), (0.085, 0.0), (0.13, 0.06), (0.14, 0.17), (0.10, 0.28), (0.065, 0.34), (0.08, 0.40)]
for r, h in prof:
    rings.append([kb.verts.new((KX + r * math.cos(2 * math.pi * k / segs), KY + r * math.sin(2 * math.pi * k / segs), STEP2_Z + h)) for k in range(segs)])
for a, b in zip(rings[:-1], rings[1:]):
    for k in range(segs):
        j = (k + 1) % segs
        try: kb.faces.new((a[k], a[j], b[j], b[k]))
        except ValueError: pass
kuz = smooth(obj('kuz_v58_zahav', kb, M_GOLD, {'T': 'T-640', 'kind': 'kuz',
      'source': 'תמיד ג,ט "והניח את הכוז על מעלה שניה"; ג,ו "דומה לקיתון גדול של זהב"; רמב"ם תמידין ומוספין ג,יז',
      'design': 'גובה 0.4 אמה – הנחת מודל'}))
kuz.hide_render = True; kuz['note_show'] = 'מוצג רק בשוט בין הטבת חמשה נרות לשנים (show: kuz_v58_; תמיד ג,ט; ו,א)'

# ---- 3. חוטם ספל היין, הנקב והטפטוף (T-632) – מוסתרים; שוט הניסוך מציג
SX1, SY, TOP = -82.97, 22.17, 24.833      # sefel_yayin: דופן מזרחית, מרכז y, ראש המזבח
# החוטם בצד המזרחי של הספל – נראה מן המצלמה שמצפון, מאחורי גב הכהן (בלי פנים); הצד – הנחת מודל
tip = Vector((SX1 + 0.13, SY - 0.03, TOP + 0.045))
ch = smooth(obj('nisuch_v58_chotem', cyl((SX1 - 0.02, SY - 0.03, TOP + 0.05), tip, 0.018, 12), M_SILVER,
                {'T': 'T-632', 'source': 'רמב"ם תמידין ומוספין י,ז "והיו מנקבין כמין שני חטמין דקין"; סוכה ד,ט'}))
nk = bmesh.new(); bmesh.ops.create_circle(nk, cap_ends=True, radius=0.04, segments=24)
bmesh.ops.translate(nk, vec=(SX1 + 0.15, SY - 0.03, TOP + 0.002), verts=nk.verts)
nek = obj('nisuch_v58_nekev', nk, M_HOLE, {'T': 'T-632', 'note': 'נקב בראש המזבח – היין יורד לשיתין (סוכה ד,ט; מעילה יא,א)'})
dr = smooth(obj('nisuch_v58_tiftuf', cyl(tip + Vector((0.005, 0, -0.004)), (SX1 + 0.15, SY - 0.03, TOP + 0.003), 0.007, 8), M_WINE,
                {'T': 'T-632', 'note': 'טפטוף יין כהה-עמום מן החוטם לנקב – לא אדום רווי'}))
for o in (ch, nek, dr):
    o.hide_render = True; o['note_show'] = 'מוצג רק בשוט ניסוך היין (show: nisuch_v58_)'

# ---- 4. עמוד העשן (T-588) – רעש צפיפות שני, אפור-חם, אור אש בבסיס
m = D.materials['smoke_maarachah_T104']; nt = m.node_tree; N = nt.nodes; L = nt.links
pv = next(n for n in N if n.type == 'PRINCIPLED_VOLUME')
if not m.get('v58'):
    src = pv.inputs['Density'].links[0].from_socket if pv.inputs['Density'].is_linked else None
    geo = N.new('ShaderNodeNewGeometry')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.22; nz.inputs['Detail'].default_value = 9.0
    nz.inputs['Roughness'].default_value = 0.62
    L.new(geo.outputs['Position'], nz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.32; mr.inputs['From Max'].default_value = 0.72
    mr.inputs['To Min'].default_value = 0.15; mr.inputs['To Max'].default_value = 1.35
    L.new(nz.outputs['Fac'], mr.inputs['Value'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    if src is not None: L.new(src, mul.inputs[0])
    else: mul.inputs[0].default_value = pv.inputs['Density'].default_value
    L.new(mr.outputs['Result'], mul.inputs[1]); L.new(mul.outputs['Value'], pv.inputs['Density'])
    # אור האש מלמטה: פליטה כתומה שדועכת מ-z 26 עד 40
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs['Vector'])
    fr = N.new('ShaderNodeMapRange'); fr.inputs['From Min'].default_value = 26.0; fr.inputs['From Max'].default_value = 40.0
    fr.inputs['To Min'].default_value = 0.9; fr.inputs['To Max'].default_value = 0.0
    L.new(sep.outputs['Z'], fr.inputs['Value'])
    fm = N.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; L.new(fr.outputs['Result'], fm.inputs[0]); L.new(nz.outputs['Fac'], fm.inputs[1])
    L.new(fm.outputs['Value'], pv.inputs['Emission Strength'])
    pv.inputs['Emission Color'].default_value = (1.0, 0.42, 0.13, 1)
    pv.inputs['Color'].default_value = (0.56, 0.54, 0.51, 1)
    m['v58'] = 'T-588: רעש צפיפות שני (Scale 0.22, Detail 9), אפור-חם, פליטת אש בבסיס (z<40); אבות ה,ה; יומא כא,ב'

sc['model_version'] = 'v58'
sc['v58_note'] = ('T-640: klonsaot_arez_S/N + klonsaot_dalit_1..7 (מידות ג,ח; תוי"ט); kuz_v58_zahav על המעלה השנייה (תמיד ג,ט; מוסתר); '
                  'T-632: nisuch_v58_chotem/nekev/tiftuf (רמב"ם תו"מ י,ז; מוסתר); T-588: עמוד העשן – רעש וגוון אש')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v58')
