# v95 – סוכן המודל, סבב תחנה 15.12.2026 20:35 (המשך, תחנת Windows). מראה בלבד; שום מידה שנבדקת לא שונתה.
# שימוש: python -X utf8 -I tools/model_builds/v95_peot_shchorot_kiyor_choma.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# ממצאי הבדיקה בעין של הסבב (r2035; ריצות 49609425176, 49613689548, 49613885553). העצמים נמצאו בהטלת קרן מן המצלמה של השוט
# (loc/target, הטלה equirect), והסיבה נבדקה בפאות עצמן:
# 1. פאות שחורות טהורות (0,0,0). הסיבה בכולן אחת: פאה כפולה באותו מישור בדיוק (coplanar) של עצם אחר או של אותו עצם. Cycles
#    מדלג בקרן היוצאת מנקודת פגיעה רק על אותו משולש עצמו, ולכן הפאה הכפולה שבאותו מישור חוסמת כל קרן צל וכל קרן החזר –
#    והנקודה יוצאת שחורה לגמרי. אין כאן חומר חסר (כל הפאות limestone_ashlar/limestone_warm/bayit_marble_white עם Principled).
#    א. TP14b/TP14c, תקרת המעבר של שער ניקנור מתחת למשקוף: nikanor__m_ffffff_0.00_0.90_tex – פאה (2 משולשים) ב-z=33.5,
#       x ‎-33.02..-28.02, y 40..50, הנורמל כלפי מעלה (הפוך), באותו מישור עם תחתית המשקוף nikanor__m_c2733e_0.80_0.35_
#       (z=33.5, x ‎-34..-27, y 38.8..51.2, נורמל כלפי מטה) שמכסה אותה כולה. התיקון: הפאה המיותרת נמחקת (פאות בלבד; הקודקודים
#       נשארים, ולכן תיבת הגבולות של העצם לא זזה). תחתית המשקוף נשארת והיא התקרה הנראית.
#    ב. TP16 (דרום) ו-TP19 (צפון), "פס שחור בצד מגדל": אלה הפינות המזרחיות של חומת העזרה, ולא מגדל שער – כותל המזרח של העזרה
#       (nikanor__m_ffffff, תיבה x ‎-33.02..-28.02, y ‎-27.5..117.5) סגור בקצותיו בפאות y=-27.5 ו-y=117.5, ואלה באותו מישור עם
#       הפנים החיצוניות של כותלי הדרום והצפון azara__m_ffffff_0.00_0.90_tex (x ‎-60..-28 / ‎-45..-28, z 6..38.49) – שמכסות אותן
#       כולן. רוחב הפס בפריים הוא בדיוק 5 האמות של הכותל. התיקון: שתי פאות הקצה של nikanor נמחקות (פאות בלבד). גם הכתם הקטן
#       ב-TP17 (x ‎-29.9, y ‎-27.5) הוא אותה פינה.
#    ג. TP13b (וכן TP14c, מאחור), מלבן שחור ברגל האולם משני צדי המעלות: bayit__m_ffffff_0.00_0.60_tex – הפאה המזרחית של גוש
#       הבית (x=-109, y 10..80, z 16..22) כפולה באותו מישור עם הפאה המזרחית של בסיס האולם באותו עצם (x=-109, y ‎-5..95), ושתיהן
#       עם נורמל הפוך (‎-x, כלפי פנים). המעלות (maalotUlam, y 15..75) מסתירות את האמצע, ולכן נראים רק y 10..15 ו-75..80.
#       התיקון: הפאה הכפולה (y 10..80) נמחקת, והנורמל של פאת הבסיס (y ‎-5..95) מתהפך החוצה (+x).
#    ד. TP13b, כתם קטן בראש פתח האולם: ulam__m_ffffff_0.00_0.60_tex – פאת תחתית אחת ב-z=62 לכל רוחב האולם (y ‎-5..95,
#       x ‎-114..-109, נורמל הפוך +z), באותו מישור עם תחתית המלתרה malterah_1 (x ‎-110.98..-108.38, y 34..56). התיקון: הפאה
#       מוחלפת בתקרת הפתח בלבד (y 35..55) בחלק שהמלתרה לא מכסה (x ‎-114..-110.98), עם נורמל כלפי מטה. מידת הפתח (40x20 –
#       מידות ג,ז) והמלתרות (measure_guard, סבב 10) לא זזו. חזית הזהב (gold_ulam_chazit_v79, T-1494/T-1531) לא נגעה.
# 2. נחושת הכיור (החומר bronze, v92): "הכתמים הלבנים" הם כתמי הפטינה – רעש בקנה 2.2 לאמה (כתם כחצי אמה) בסף 0.60–0.74,
#    לא מתכתי (0.15) ומחוספס (0.70). מול גוף הנחושת המתכתי, שמחזיר את סביבתו הכהה, הפטינה הירקרקה המוארת בשמש נראית
#    כאפור-לבן. נבדק בהשוואה: בלי הפטינה הכתמים נעלמים. (אין UV – המרקם במקדמי Object, קנה העצם 1.) התיקון: פטינה עדינה –
#    רעש בקנה 11 (כתם כעשירית אמה), סף 0.66–0.80 (פחות שטח), גוון כהה וחום-ירקרק (0.10,0.11,0.08), מתכתיות 0.55 וחספוס 0.50,
#    ועוצמת התערובת עד 0.6 – הנחושת מתעמעמת בנקודות קטנות ולא מנומרת. שם החומר וצבעי היציקה של v92 לא שונו.
# 3. החומה המזרחית מתחת לשער שושן: hbwall__m_ffffff_0.00_0.90_tex – פתח השער (y 40..50) פתוח מ-z ‎-20 (רגל החומה, הקרקע
#    ‎-20.5) עד המשקוף ב-20, והעצם shushan__m (x 250..251) מכסה רק 0..20. מתחת לסף (‎-20..0) נראה חור אל תוך ההר. התיקון: גוף
#    חומה בפתח מתחת לסף – פאה חיצונית ב-x=250, סף ב-z=0 ופאה פנימית ב-x=244, באותו חומר (limestone_ashlar, משבצת 0). אין שינוי
#    בגובה החומה (22 – measure_guard) ובמידות השער.
import bpy, bmesh, sys
from mathutils import Vector
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v95': print('already v95'); sys.exit(0)
assert sc.get('model_version') == 'v94', sc.get('model_version')
log = []
E = 1e-3

def faces_where(bm, mw, ax, val, lo, hi):
    """פאות שכל קודקודיהן במישור ax=val, ותיבת הגבולות שלהן בתוך lo..hi (עולם)."""
    out = []
    for p in bm.faces:
        vs = [mw @ v.co for v in p.verts]
        if max(abs(v[ax] - val) for v in vs) > E: continue
        if all(lo[k] - E <= min(v[k] for v in vs) and max(v[k] for v in vs) <= hi[k] + E for k in range(3)): out.append(p)
    return out

def edit(name, fn):
    o = bpy.data.objects[name]; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    nv = len(bm.verts); fn(o, bm)
    bm.normal_update(); bm.to_mesh(o.data); o.data.update(); bm.free()
    return nv

def wnormal(o, p): return (o.matrix_world.to_3x3() @ p.normal).normalized()

# ---------- 1א+1ב. nikanor__m_ffffff ----------
def fix_nikanor(o, bm):
    mw = o.matrix_world
    top = faces_where(bm, mw, 2, 33.5, (-33.02, 40.0, 33.5), (-28.02, 50.0, 33.5))
    assert len(top) == 2 and all(wnormal(o, p).z > 0.99 for p in top), len(top)
    capS = faces_where(bm, mw, 1, -27.5, (-33.02, -27.5, 6.0), (-28.02, -27.5, 38.49))
    capN = faces_where(bm, mw, 1, 117.5, (-33.02, 117.5, 6.0), (-28.02, 117.5, 38.49))
    assert len(capS) == 2 and len(capN) == 2, (len(capS), len(capN))
    bmesh.ops.delete(bm, geom=top + capS + capN, context='FACES_ONLY')
n0 = len(bpy.data.objects['nikanor__m_ffffff_0.00_0.90_tex'].data.vertices)
edit('nikanor__m_ffffff_0.00_0.90_tex', fix_nikanor)
assert len(bpy.data.objects['nikanor__m_ffffff_0.00_0.90_tex'].data.vertices) == n0
# הכיסוי נשאר: תחתית המשקוף ופני כותלי העזרה
o = bpy.data.objects['nikanor__m_c2733e_0.80_0.35_']
assert any(abs((o.matrix_world @ o.data.vertices[p.vertices[0]].co).z - 33.5) < E and wnormal(o, p).z < -0.99 for p in o.data.polygons)
log.append('nikanor__m_ffffff: deleted coplanar passage-top face z=33.5 (under lintel soffit) and end caps y=-27.5 / 117.5 (under azara wall faces); verts kept')

# ---------- 1ג. bayit: פאה כפולה ברגל האולם ----------
def fix_bayit(o, bm):
    mw = o.matrix_world
    dup = faces_where(bm, mw, 0, -109.0, (-109.0, 10.0, 16.0), (-109.0, 80.0, 22.0))
    dup = [p for p in dup if abs(min((mw @ v.co).y for v in p.verts) - 10.0) < E]
    base = faces_where(bm, mw, 0, -109.0, (-109.0, -5.0, 16.0), (-109.0, 95.0, 22.0))
    base = [p for p in base if abs(min((mw @ v.co).y for v in p.verts) + 5.0) < E and abs(max((mw @ v.co).y for v in p.verts) - 95.0) < E]
    assert len(dup) == 2 and len(base) == 2, (len(dup), len(base))
    for p in base:
        assert (mw.to_3x3() @ p.normal).x < -0.99
        p.normal_flip()
    bmesh.ops.delete(bm, geom=dup, context='FACES_ONLY')
edit('bayit__m_ffffff_0.00_0.60_tex', fix_bayit)
log.append('bayit__m_ffffff: deleted duplicate east face x=-109 (y 10..80); ulam-base east face (y -5..95) normal flipped to +x')

# ---------- 1ד. ulam: תחתית ב-z=62 ----------
def fix_ulam(o, bm):
    mw = o.matrix_world
    bot = faces_where(bm, mw, 2, 62.0, (-114.0, -5.0, 62.0), (-109.0, 95.0, 62.0))
    bot = [p for p in bot if abs(min((mw @ v.co).y for v in p.verts) + 5.0) < E and abs(max((mw @ v.co).y for v in p.verts) - 95.0) < E]
    assert len(bot) == 2, len(bot)
    mi = bot[0].material_index
    bmesh.ops.delete(bm, geom=bot, context='FACES_ONLY')
    inv = mw.inverted()
    q = [bm.verts.new(inv @ Vector(c)) for c in ((-114.0, 35.0, 62.0), (-110.98, 35.0, 62.0), (-110.98, 55.0, 62.0), (-114.0, 55.0, 62.0))]
    nf = bm.faces.new(q); nf.material_index = mi
    bm.normal_update()
    if (mw.to_3x3() @ nf.normal).z > 0: nf.normal_flip()
mt = bpy.data.objects['malterah_1']; mz = [mt.matrix_world @ v.co for v in mt.data.vertices]
assert abs(min(v.x for v in mz) + 110.98) < 0.01 and min(v.y for v in mz) <= 35.0 and max(v.y for v in mz) >= 55.0 and abs(min(v.z for v in mz) - 62.0) < E
edit('ulam__m_ffffff_0.00_0.60_tex', fix_ulam)
log.append('ulam__m_ffffff: full-width bottom z=62 (coplanar with malterah_1 bottom) replaced by opening soffit x -114..-110.98, y 35..55, normal down')

# ---------- 3. hbwall: גוף החומה מתחת לסף שער שושן ----------
def fix_hbwall(o, bm):
    mw = o.matrix_world; inv = mw.inverted()
    # הפתח באמת פתוח: אין פאה ב-x=250 בתחום y 40..50 מתחת ל-20
    assert not faces_where(bm, mw, 0, 250.0, (250.0, 40.0, -20.0), (250.0, 50.0, 20.0))
    V = lambda x, y, z: bm.verts.new(inv @ Vector((x, y, z)))
    e = [V(250, 40, -20), V(250, 50, -20), V(250, 50, 0), V(250, 40, 0)]
    w = [V(244, 40, -20), V(244, 50, -20), V(244, 50, 0), V(244, 40, 0)]
    fe = bm.faces.new([e[0], e[1], e[2], e[3]]); ft = bm.faces.new([e[3], e[2], w[2], w[3]]); fw = bm.faces.new([w[3], w[2], w[1], w[0]])
    bm.normal_update()
    for fc, want in ((fe, Vector((1, 0, 0))), (ft, Vector((0, 0, 1))), (fw, Vector((-1, 0, 0)))):
        fc.material_index = 0
        if (mw.to_3x3() @ fc.normal).dot(want) < 0: fc.normal_flip()
o = bpy.data.objects['hbwall__m_ffffff_0.00_0.90_tex']
zmax_e = max((o.matrix_world @ v.co).z for v in o.data.vertices if (o.matrix_world @ v.co).x > 243.9)
assert o.material_slots[0].material.name == 'limestone_ashlar'
edit('hbwall__m_ffffff_0.00_0.90_tex', fix_hbwall)
assert max((o.matrix_world @ v.co).z for v in o.data.vertices if (o.matrix_world @ v.co).x > 243.9) == zmax_e
log.append('hbwall: closed the Shushan gate opening below the sill (x 244..250, y 40..50, z -20..0): outer face, sill at 0, inner face; limestone_ashlar')

# ---------- 2. bronze – פטינה עדינה ----------
m = bpy.data.materials['bronze']; N = m.node_tree.nodes; L = m.node_tree.links
n1 = N['v92_patina_noise']; assert abs(n1.inputs['Scale'].default_value - 2.2) < 1e-4
n1.inputs['Scale'].default_value = 11.0; n1.inputs['Detail'].default_value = 6.0
El = N['v92_patina_mask'].color_ramp.elements; El[0].position = 0.66; El[1].position = 0.80
El[1].color = (0.6, 0.6, 0.6, 1.0)                     # עוצמת הפטינה עד 0.6
N['v92_patina_col'].inputs[7].default_value = (0.10, 0.11, 0.08, 1.0)
N['v92_metal_mix'].inputs[3].default_value = 0.55
N['v92_rough_mix'].inputs[3].default_value = 0.50
m['v95'] = 'פטינה עדינה: כתם כעשירית אמה (קנה 11), סף 0.66–0.80, עוצמה עד 0.6, חום-ירקרק כהה, מתכתיות 0.55, חספוס 0.50 – בלי כתמים לבנים (מראה בלבד)'
log.append('bronze: patina scale 2.2 -> 11, ramp 0.60-0.74 -> 0.66-0.80 (max 0.6), colour (0.10,0.11,0.08), metallic 0.55, rough 0.50')

sc['model_version'] = 'v95'
sc['v95_note'] = ('Pure-black faces fixed (coplanar duplicates): Nikanor passage top z=33.5 and east-wall end caps deleted; bayit duplicate '
                  'east face at the ulam foot deleted, base face flipped; ulam bottom z=62 replaced by opening soffit clear of malterah_1. '
                  'Kiyor bronze patina fine and subtle. Shushan gate opening closed below the sill (-20..0) in wall stone. Look only.')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('\n'.join(log)); print('saved v95')
