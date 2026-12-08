# v38 – T-263 (שש הלשכות שבעזרה) ו-T-264 (בית המוקד). סוכן א, 8.12.2026.
# שימוש: python3 -I tools/model_builds/v38_lishkot_moked.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-263: שש הלשכות כבר בנויות במודל (מאז v1x): בצפון המלח, הפרוה, המדיחין; בדרום העצים (etz), הגולה, הגזית –
#   מידות ה,ג–ד; רמב"ם בית הבחירה ה,יז. לא שונתה מידה ולא מקום. נוסף תיוג בשמות (title_he, source, side) לכל חלקי הלשכה,
#   כמו ארבע הלשכות שבעזרת נשים (T-208), ובדיקות ב-measure_guard (קיום, צד צפון/דרום, בתוך תחום העזרה לאורכה).
#
# T-264: בית המוקד. מצב v37: גוש 24×15 שעמד כולו מחוץ לעזרה ואף מחוץ לחיל (y 134–149, על רצפת הר הבית), בלי כיפה ובלי לשכות –
#   סותר את מידות א,ו "ארבע לשכות היו בבית המוקד ... שתים בקדש ושתים בחל, וראשי פספסין מבדילין בין קדש לחל".
#   v38: אותו רוחב (24 אמה מזרח-מערב – מידת מודל קודמת, לא שונתה), ובנוי על הכותל הצפוני של העזרה "חציו בקודש וחציו בחול":
#   9 אמות בתוך העזרה (y 103.5–112.5) + עובי הכותל 5 (112.5–117.5) + 9 אמות בחיל (117.5–126.5) – החלק שבחול אינו יוצא מן החיל
#   (רוחב החיל 10 – מידות ב,ג); אמה אחת נשארת לפני הפתח הצפוני. הכותל הצפוני של העזרה עובר בתוכו – הוא קו "ראשי פספסין".
#   מידות א,ח "בית המוקד כיפה, ובית גדול היה" – כיפה (חצי כדור ברדיוס 8, מידת מודל) על הטרקלין.
#   מידות א,ז: שני פתחים – "אחד פתוח לחיל ואחד פתוח לעזרה" (לשון לא אומתה; ספריא חסומה מן המכולה).
#   מידות א,ו – ארבע הלשכות (כקיטונות פתוחות לטרקלין) בארבע הפינות:
#     מערבית-דרומית – טלאי קרבן (קודש); דרומית-מזרחית – עושי לחם הפנים (קודש);
#     מזרחית-צפונית – בה גנזו בני חשמונאי את אבני המזבח (חול); צפונית-מערבית – יורדים לבית הטבילה (חול).
#   (מערב = ‎-x במודל, צפון = ‎+y.) הלשכות מוצגות מבחוץ כארבעה גושי פינה בולטים מעט, 3 אמות מעל הכתלים – החלטת עיצוב.
#   גובה הכתלים 40 (1.5 מעל ראש כותל העזרה 38.5) – מידת מודל בלי מקור. פנים הבית (הרובדין – מידות א,ח; תמיד א,א) אינו בנוי.
#   השער g-170 (שער בית המוקד) נבלע בבית המוקד עצמו – הוסתר ועבר לארכיון; שני פתחי הבית הם השער. שום עצם לא נמחק:
#   הגיאומטריה של v37 נשמרה בעותקים מוסתרים באוסף archive_v37.
import bpy, bmesh, sys, math
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene

# ---------- ארכיון ----------
arc = D.collections.get('archive_v37') or D.collections.new('archive_v37')
if arc.name not in sc.collection.children: sc.collection.children.link(arc)
arc.hide_render = True; arc.hide_viewport = True
def archive_copy(o, tag):
    c = o.copy(); c.data = o.data.copy(); c.name = 'archv37_' + o.name
    for col in list(c.users_collection): col.objects.unlink(c)
    arc.objects.link(c); c.hide_render = True; c['archived'] = tag
    return c

# ---------- T-263: תיוג שש הלשכות ----------
LISHKOT = {
    'melach':   ('לשכת המלח', 'צפון', 'מידות ה,ג "שם היו נותנין מלח לקרבן"; רמב"ם בית הבחירה ה,יז'),
    'parvah':   ('לשכת הפרוה', 'צפון', 'מידות ה,ג "שם היו מולחין עורות קדשים, ועל גגה היה בית טבילה לכהן גדול ביום הכפורים"; רמב"ם בית הבחירה ה,יז'),
    'madichin': ('לשכת המדיחין', 'צפון', 'מידות ה,ג "ששם היו מדיחין קרבי הקדשים"; רמב"ם בית הבחירה ה,יז'),
    'etz':      ('לשכת העץ', 'דרום', 'מידות ה,ד; רמב"ם בית הבחירה ה,יז'),
    'golah':    ('לשכת הגולה', 'דרום', 'מידות ה,ד "שם היה בור הגולה והגלגל נתון עליו"; רמב"ם בית הבחירה ה,יז'),
    'gazit':    ('לשכת הגזית', 'דרום', 'מידות ה,ד "שם היתה סנהדרי גדולה של ישראל יושבת"; יומא כה. – חציה בקודש וחציה בחול; רמב"ם בית הבחירה ה,יז'),
}
for key, (he, side, src) in LISHKOT.items():
    objs = [o for o in D.objects if o.name.startswith(key + '__') and not o.hide_render]
    assert objs, key
    for o in objs:
        o['title_he'] = he; o['side'] = side; o['source'] = src; o['T263'] = 'v38: תיוג בלבד – מידה ומקום לא שונו'
print('T-263 labelled', len(LISHKOT))

# ---------- T-264: בית המוקד ----------
body = D.objects['moked__m_ffffff_0.00_0.90_tex']; roof = D.objects['moked__m_ffffff_0.00_0.60_tex']
for o in (body, roof): archive_copy(o, 'T-264: בית המוקד של v37 – גוש מחוץ לחיל (y 134–149)')
X0, X1 = -182.0, -158.0          # 24 אמה – כמו ב-v37
WN_IN, WN_OUT = 112.5, 117.5     # פני הכותל הצפוני של העזרה (פנים/חוץ)
YS, YN = WN_IN - 9.0, WN_OUT + 9.0
Z_AZ, Z_CHEL, Z_TOP = 16.0, 6.0, 40.0

def box(bm, a, b):
    vs = [bm.verts.new((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    def V(i, j, k): return vs[i * 4 + j * 2 + k]
    for q in ((V(0,0,0), V(0,1,0), V(1,1,0), V(1,0,0)), (V(0,0,1), V(1,0,1), V(1,1,1), V(0,1,1)),
              (V(0,0,0), V(1,0,0), V(1,0,1), V(0,0,1)), (V(0,1,0), V(0,1,1), V(1,1,1), V(1,1,0)),
              (V(0,0,0), V(0,0,1), V(0,1,1), V(0,1,0)), (V(1,0,0), V(1,1,0), V(1,1,1), V(1,0,1))):
        bm.faces.new(q)

def set_mesh(o, build):
    bm = bmesh.new(); build(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = D.meshes.new(o.name + '_v38'); bm.to_mesh(me); bm.free()
    for m in o.data.materials: me.materials.append(m)
    o.data = me
    o.matrix_world = __import__('mathutils').Matrix.Identity(4)

def build_body(bm):
    box(bm, (X0, YS, Z_AZ), (X1, WN_IN, Z_TOP))          # החצי שבקודש – על רצפת העזרה
    box(bm, (X0, WN_OUT, Z_CHEL), (X1, YN, Z_TOP))       # החצי שבחול – על רצפת החיל
    box(bm, (X0, WN_IN, 38.5), (X1, WN_OUT, Z_TOP))      # הגג מעל הכותל
set_mesh(body, build_body)

R = 8.0; CX, CY = (X0 + X1) / 2, (WN_IN + WN_OUT) / 2
def build_dome(bm):
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=R)
    for v in [v for v in bm.verts if v.co.z < -1e-4]: bm.verts.remove(v)
    for v in bm.verts: v.co += Vector((CX, CY, Z_TOP - 0.02))
    # טבעת בסיס (תוף נמוך) – סוגרת את הכיפה מלמטה
    box(bm, (CX - R - 0.4, CY - R - 0.4, Z_TOP), (CX + R + 0.4, CY + R + 0.4, Z_TOP + 0.6))
set_mesh(roof, build_dome)
for o in (body, roof):
    o['T'] = 'T-264'; o['version'] = 'v38'; o['title_he'] = 'בית המוקד'
    o['source'] = 'מידות א,ו–ח; תמיד א,א: "חציו בקודש וחציו בחול", "בית המוקד כיפה ובית גדול היה"'
    o['design'] = 'רוחב 24 (v37), עומק 9+5+9, גובה 40, כיפה ברדיוס 8 – מידות מודל בלי מקור'
roof['title_he'] = 'כיפת בית המוקד'

lim = body.data.materials[0]
def new_obj(name, build, mat, props):
    o = D.objects.get(name)
    if o is None:
        o = D.objects.new(name, D.meshes.new(name)); sc.collection.objects.link(o)
    set_mesh_o = o
    bm = bmesh.new(); build(bm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = D.meshes.new(name + '_m'); bm.to_mesh(me); bm.free(); me.materials.append(mat); o.data = me
    for k, v in props.items(): o[k] = v
    return o

K = [  # (מפתח, שם, x-צד, y-צד, קודש/חול)
    ('tlaim',  'לשכת טלאי קרבן (מערבית-דרומית)', -1, -1, 'קודש'),
    ('lechem', 'לשכת עושי לחם הפנים (דרומית-מזרחית)', 1, -1, 'קודש'),
    ('avanim', 'לשכת אבני המזבח שגנזו בני חשמונאי (מזרחית-צפונית)', 1, 1, 'חול'),
    ('tevila', 'הלשכה שבה יורדים לבית הטבילה (צפונית-מערבית)', -1, 1, 'חול'),
]
LW, LD, P = 6.0, 5.0, 0.25
for key, he, sx, sy, kd in K:
    xa = (X0 - P, X0 + LW) if sx < 0 else (X1 - LW, X1 + P)
    ya = (YS - P, YS + LD) if sy < 0 else (YN - LD, YN + P)
    zb = Z_AZ if sy < 0 else Z_CHEL
    new_obj('moked_lishka_' + key, lambda bm, xa=xa, ya=ya, zb=zb: box(bm, (xa[0], ya[0], zb), (xa[1], ya[1], Z_TOP + 3.0)), lim,
            dict(T='T-264', version='v38', title_he=he, kedusha=kd, source='מידות א,ו "ארבע לשכות היו בבית המוקד ... שתים בקדש ושתים בחל"',
                 design='גוש פינה 6×5 בולט 0.25, גובה 43 – החלטת עיצוב (הלשכות "כקיטונות פתוחות לטרקלין" – הפנים לא בנוי)'))

wood = D.materials.get('milat_wood') or lim
new_obj('moked_door_azara', lambda bm: box(bm, (CX - 2.0, YS - P - 0.06, Z_AZ), (CX + 2.0, YS + 0.02, Z_AZ + 8.0)), wood,
        dict(T='T-264', version='v38', title_he='פתח בית המוקד לעזרה', source='מידות א,ז (לשון לא אומתה)', design='4×8 – מידת מודל (כפתחי לשכת הגזית, v36)'))
new_obj('moked_door_chel', lambda bm: box(bm, (CX - 2.0, YN - 0.02, Z_CHEL), (CX + 2.0, YN + P + 0.06, Z_CHEL + 8.0)), wood,
        dict(T='T-264', version='v38', title_he='פתח בית המוקד לחיל', source='מידות א,ז (לשון לא אומתה)', design='4×8 – מידת מודל'))

for nm in ('g-170__m_e0a82a_0.90_0.24_', 'g-170__m_ffffff_0.00_0.70_tex'):
    o = D.objects.get(nm)
    if o and not o.hide_render:
        o.hide_render = True; o.hide_viewport = True
        o['archived'] = 'v38 T-264: שער בית המוקד נבלע בבית המוקד, שבנוי עתה על הכותל (מידות א,ו–ז); שני פתחי הבית הם השער'
        for col in list(o.users_collection): col.objects.unlink(o)
        arc.objects.link(o)
print('T-264 moked rebuilt', [round(v, 2) for v in (X0, X1, YS, YN)])
bpy.ops.wm.save_mainfile(filepath=f)
print('saved', f)
