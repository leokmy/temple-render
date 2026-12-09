# v36 – מבוסס על v35b (work/model.blend). לא מוחקים: כל אובייקט שהגאומטריה שלו משתנה נשמר קודם כעותק בקולקציה מוסתרת archive_v35.
# מערכת הצירים: x = מזרח (+), y = צפון (+), z = גובה; אמה = יחידה (6 טפחים).
#
# 1. T-107 – שני הכבשים הקטנים (זבחים סב:; רמב"ם בית הבחירה ב,יד):
#    רמב"ם: "ושני כבשים קטנים יוצאים ממנו, שבהם פונים ליסוד ולסובב ומובדלין מן המזבח כמלוא נימה" – אומת ע"י סוכן המקורות
#    במכון ממרא (M135, M136 ב-data/measures.json); הצד (סובב במזרח, יסוד במערב) – לפי רש"י זבחים סב: כפי שמובא בפרשנים (M135).
#    במקור אין מידה לרוחבם, לאורכם ולמקום יציאתם – כל אלה "מידת מודל בלי מקור" (מינימלית: רוחב אמה אחת).
#    הכרעה במודל:
#      • הכבש הקטן לסובב – במזרח הכבש (x ‎-63..-62), יורד מן הכבש צפונה בשיפוע הכבש עצמו ומגיע לגובה ראש הסובב (21.833)
#        מול פני המזבח התחתון (y 20.833) – ומובדל ממנו כמלא נימא (0.03, כמו "אויר מעט" של ראש הכבש ב-v35).
#        המזרח – כי עולת העוף נעשית בקרן דרומית-מזרחית (זבחים ו,ה; רמב"ם מעשה הקרבנות ו,כ – "בא לו לקרן דרומית מזרחית", אומת בלילה כח).
#      • הכבש הקטן ליסוד – במערב הכבש (x ‎-80..-79), יורד צפונה עד גובה ראש היסוד (16.833), ומשם משטח באותו גובה מערבה
#        עד היסוד שבקרן דרומית-מערבית (x ‎-85 – "ואוכל בדרום אמה אחת", מידות ג,א), מובדל ממנו ומן המזבח כמלא נימא.
#        המערב – כי שירי הדם נשפכים על יסוד דרומי (זבחים ה,ב ואילך) ויסוד דרומי יש רק בקרן מערבית.
#    שיפוע הכבשים הקטנים = שיפוע הכבש הגדול (8.833 על 31.637) – מידת מודל.
# 1ב. "אויר מעט" גם תחת ראש הכבש: מ-v35 הכבש (גוש מלא) הגיע עד y=21.637, ותחתיתו (z=16) חדרה לגוף המזבח התחתון (y 20.833–21.667)
#    לכל גובה הסובב. עכשיו: עד y=20.803 הכבש מלא עד הקרקע; מעל הסובב (y 20.803–21.637) הוא טס שתחתיתו 21.863 – כמלא נימא מעל ראש הסובב.
#    אורך, רוחב וגובה הכבש (M034–M037) לא שונו; measure_guard בודק אותם.
# 2. T-132 – סיד למזבח (מידות ג,ד: "ומסיידין אותו פעמיים בשנה"): לוח הסיד של GPT (T-132_altar_lime_plaster_gpt_v1, תיקייה 04)
#    אחרי tools/make_tileable.py, בהטלת BOX (בלי מתיחה על הפאות האנכיות), מוכפל ברמז קל של אבני השדה (T-041) שמתחת לסיד.
# 3. T-106 – לשכת הגזית "חציה בקודש וחציה בחול" ושני פתחים, אחד לקודש ואחד לחול (יומא כה.; רמב"ם בית הבחירה ה,יז –
#    אומת מול data/texts, לילה ל: "וחציה היה קדש וחציה היה חל"). הלשכה (y ‎-34..-16) כבר חצויה בדיוק בקו אמצע כותל העזרה הדרומי (‎-27.5..-22.5, מרכזו ‎-25) – 9 ו-9.
#    נוספו שני פתחים: בצפון (לעזרה – קודש), x ‎-39 מול עזרת ישראל, סף 13.5; בדרום (לחיל – חול), סף 6.
#    רוחב הפתחים 4 וגובהם 8 – מידת מודל בלי מקור; עומק השקע אמה, ובו דלת עץ.
import bpy, bmesh, sys
from mathutils import Vector
SRC = '/home/claude/temple-render/work/model.blend'; DST = sys.argv[-1]
TEX = '/home/claude/temple-render/work/tex/T-132_altar_lime_plaster_gpt_v1_tile.jpg'
bpy.ops.wm.open_mainfile(filepath=SRC)
arch = bpy.data.collections.new('archive_v35'); bpy.context.scene.collection.children.link(arch)
arch.hide_render = True; arch.hide_viewport = True
def archive_copy(o):
    c = o.copy()
    if o.data is not None: c.data = o.data.copy()
    for col in list(c.users_collection): col.objects.unlink(c)
    arch.objects.link(c); c.name = 'archv35_' + o.name; c.hide_render = True; return c
HAIR = 0.03
SOV, YES, FLOOR = 21.833, 16.833, 16.0          # ראש הסובב, ראש היסוד, רצפת עזרת כהנים (נמדדו ב-v35)
FACE_LOW = 20.833                                # פני המזבח התחתון בדרום (y)
K_Y0, K_Y1, K_TOP = -10.0, 21.637, 24.833
SLOPE = (K_TOP - FLOOR) / (K_Y1 - K_Y0)
kev = bpy.data.objects['kevesh__m_ffffff_0.00_1.00_tex']
mat_lime = bpy.data.materials['altar_lime_plaster']
col = kev.users_collection[0]

def prism(name, x0, x1, prof):
    """פריזמה לאורך x; prof – מצולע ב-(y,z) נגד כיוון השעון במבט ממזרח. UV לפי העולם (y,z)/6."""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
    W = [bm.verts.new((x0, y, z)) for y, z in prof]; E = [bm.verts.new((x1, y, z)) for y, z in prof]
    n = len(prof)
    bm.faces.new(list(reversed(W))); bm.faces.new(E)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((W[i], W[j], E[j], E[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        for l in f.loops:
            c = l.vert.co; l[uv].uv = ((c.y + c.x) / 6.0, c.z / 6.0)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.data.materials.append(mat_lime); return o

# ---------- 1ב. ראש הכבש מעל הסובב – טס, כמלא נימא מעליו ----------
archive_copy(kev)
YC = FACE_LOW - HAIR
zc = FLOOR + SLOPE * (YC - K_Y0)
prof = [(K_Y0, FLOOR), (YC, FLOOR), (YC, SOV + HAIR), (K_Y1, SOV + HAIR), (K_Y1, K_TOP)]
newk = prism('tmp_kevesh', -79.0, -63.0, prof)
kev.data = newk.data
mw = kev.matrix_world.inverted()
for v in kev.data.vertices: v.co = mw @ v.co
kev.data.update(); bpy.data.objects.remove(newk)
kev['fix_v36'] = 'T-107: תחת ראש הכבש מעל הסובב – אויר כמלא נימא (טס שתחתיתו %.3f); אורך/רוחב/גובה לא שונו (M034–M037)' % (SOV + HAIR)
print('kevesh rebuilt; slope', round(SLOPE, 5))

# ---------- 1. T-107: שני הכבשים הקטנים ----------
WID = 1.0   # רוחב – מידת מודל בלי מקור
def branch(z_target, y_end):
    # יורד צפונה מן הכבש: z(y) = z_k(y0) - SLOPE*(y-y0); z(y_end)=z_target  =>  y0
    y0 = ((z_target - FLOOR) / SLOPE + y_end + K_Y0) / 2.0
    z0 = FLOOR + SLOPE * (y0 - K_Y0)
    return y0, z0
# לסובב – במזרח
ys_end = FACE_LOW - HAIR
y0s, z0s = branch(SOV, ys_end)
ks = prism('kevesh_katan_sovev__m_ffffff_0.00_1.00_tex', -63.0, -63.0 + WID,
           [(y0s, FLOOR), (ys_end, FLOOR), (ys_end, SOV), (y0s, z0s)])
ks['source'] = 'זבחים סב:; רמב"ם בית הבחירה ב,יד – "שני כבשים קטנים... שבהן פונין ליסוד ולסובב, ומובדלין מן המזבח כמלא נימא"'
ks['model_measure'] = 'מידת מודל בלי מקור: רוחב 1, שיפוע כשיפוע הכבש, יציאה מן הכבש ב-y=%.3f (גובה %.3f); מגיע לראש הסובב %.3f' % (y0s, z0s, SOV)
ks['side'] = 'מזרח – לעולת העוף בקרן דרומית-מזרחית'
# ליסוד – במערב: יורד עד ראש היסוד, ומשם משטח מערבה עד היסוד הדרומי (x -85)
LAND_Y0 = ys_end - WID          # משטח ברוחב אמה לאורך פני המזבח
y0y, z0y = branch(YES, LAND_Y0)
ky = prism('kevesh_katan_yesod__m_ffffff_0.00_1.00_tex', -79.0 - WID, -79.0,
           [(y0y, FLOOR), (LAND_Y0, FLOOR), (LAND_Y0, YES), (y0y, z0y)])
kl = prism('kevesh_katan_yesod_landing__m_ffffff_0.00_1.00_tex', -85.0 + HAIR, -79.0 - WID,
           [(LAND_Y0, FLOOR), (ys_end, FLOOR), (ys_end, YES), (LAND_Y0, YES)])
# המשטח מן הכבש הקטן ועד היסוד, וגם מול הכבש הקטן עצמו (עד פני המזבח)
kl2 = prism('kevesh_katan_yesod_landing2__m_ffffff_0.00_1.00_tex', -79.0 - WID, -79.0,
            [(LAND_Y0, FLOOR), (ys_end, FLOOR), (ys_end, YES), (LAND_Y0, YES)])
for o in (ky, kl, kl2):
    o['source'] = ks['source']
    o['model_measure'] = 'מידת מודל בלי מקור: רוחב 1, שיפוע כשיפוע הכבש, יציאה מן הכבש ב-y=%.3f (גובה %.3f); משטח בגובה ראש היסוד %.3f עד היסוד הדרומי (x -85) כמלא נימא' % (y0y, z0y, YES)
    o['side'] = 'מערב – לשירי הדם על יסוד דרומי, שיש רק בקרן דרומית-מערבית (מידות ג,א)'
print('kevesh katan sovev: y0 %.3f z0 %.3f -> y %.3f z %.3f' % (y0s, z0s, ys_end, SOV))
print('kevesh katan yesod: y0 %.3f z0 %.3f -> y %.3f z %.3f; landing x %.3f..%.3f' % (y0y, z0y, LAND_Y0, YES, -85 + HAIR, -79))

# ---------- 2. T-132: הסיד ----------
nt = mat_lime.node_tree; N = nt.nodes
img = bpy.data.images.load(TEX); img.name = 'T-132_altar_lime_plaster_gpt_v1_tile.jpg'
tx = N.new('ShaderNodeTexImage'); tx.name = 'T132_lime'; tx.image = img; tx.projection = 'BOX'; tx.projection_blend = 0.25
mp2 = N.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (0.5, 0.5, 0.5)   # לוח אחד = 2 אמות
nt.links.new(N['Geometry'].outputs['Position'], mp2.inputs['Vector']); nt.links.new(mp2.outputs['Vector'], tx.inputs['Vector'])
N['Image Texture'].projection = 'BOX'; N['Image Texture'].projection_blend = 0.25
N['Image Texture.001'].projection = 'BOX'; N['Image Texture.001'].projection_blend = 0.25
mx = N['Mix']   # A = צבע בסיס, B = אבני השדה, factor 0.22
mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 0.35
nt.links.new(tx.outputs['Color'], mul.inputs['A']); nt.links.new(N['Image Texture'].outputs['Color'], mul.inputs['B'])
for l in list(nt.links):
    if l.to_node == mx and l.to_socket.name == 'B': nt.links.remove(l)
nt.links.new(mul.outputs['Result'], mx.inputs['B']); mx.inputs['Factor'].default_value = 0.85
mat_lime['T132'] = 'v36: סיד GPT T-132 (מידות ג,ד – מסיידין פעמיים בשנה), BOX; אבני השדה T-041 ב-35% מתחת לסיד'

# ---------- 3. T-106: לשכת הגזית – שני פתחים ----------
gz = bpy.data.objects['gazit__m_ffffff_0.00_0.90_tex']; archive_copy(gz)
DW, DH, DD = 4.0, 8.0, 1.0      # מידת מודל בלי מקור
XN, XS = -39.0, -45.0   # הצפוני מול עזרת ישראל (x -44..-33, רצפה 13.5) – לא מול הדוכן (x -46..-44); הדרומי באמצע הלשכה
def cutter(y0, y1, z0, XC):
    me = bpy.data.meshes.new('gz_cut'); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    c = bpy.data.objects.new('gz_cut', me); bpy.context.scene.collection.objects.link(c)
    c.scale = (DW, y1 - y0, DH); c.location = (XC, (y0 + y1) / 2, z0 + DH / 2); return c
c1 = cutter(-16.0 - DD, -16.0 + 0.5, 13.5, XN)     # צפון – אל העזרה (קודש)
c2 = cutter(-34.0 - 0.5, -34.0 + DD, 6.0, XS)      # דרום – אל החיל (חול)
bpy.context.view_layer.update()
for c in (c1, c2):
    m = gz.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = gz; bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(c)
gz['fix_v36'] = 'T-106: שני פתחים – לקודש (צפון, סף 13.5) ולחול (דרום, סף 6); יומא כה.; רמב"ם בית הבחירה ה,יז. רוחב 4 גובה 8 – מידת מודל בלי מקור'
wood = bpy.data.materials['milat_wood']
def door(name, y, z0, side, XC):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    d = bpy.data.objects.new(name, me); gz.users_collection[0].objects.link(d)
    d.scale = (DW - 0.02, 0.12, DH - 0.02); d.location = (XC, y, z0 + DH / 2); d.data.materials.append(wood)
    d['source'] = 'יומא כה.; רמב"ם בית הבחירה ה,יז – "ושני פתחים היו לה, אחד לקודש ואחד לחול"'; d['side'] = side
    bpy.context.view_layer.update(); return d
door('gazit_door_kodesh', -16.0 - DD + 0.07, 13.5, 'פתח לקודש – אל העזרה (מול עזרת ישראל)', XN)
door('gazit_door_chol', -34.0 + DD - 0.07, 6.0, 'פתח לחול – אל החיל (שם ישבה הסנהדרין, בחצי שבחול)', XS)

# ---------- 4. תיקוני בקרת השוטים (shot_audit) שנמצאו בסבב זה ----------
# 4א. הדוכן (y ‎-17..107) נכנס אמה לתוך לשכת הגזית (פניה הצפוניים y ‎-16) – ונראה דרך הפתח החדש. קצהו הדרומי עד ‎-16, בלי פאת קצה
#     (צמודה לכותל הלשכה, בלתי נראית). אין לדוכן מידת אורך במקור (מידות ב,ו – רק הגובה; measure_guard בודק את הגובה בלבד).
du = bpy.data.objects['duchan__m_ffffff_0.00_0.70_tex']; archive_copy(du); mw = du.matrix_world; inv = mw.inverted()
bm = bmesh.new(); bm.from_mesh(du.data); nmv = 0
for v in bm.verts:
    w = mw @ v.co
    if abs(w.y + 17.0) < 1e-3 and -55.0 < w.x < -35.0: w.y = -16.0; v.co = inv @ w; nmv += 1
cap = [f for f in bm.faces if all(abs((mw @ v.co).y + 16.0) < 1e-3 for v in f.verts)]
bmesh.ops.delete(bm, geom=cap, context='FACES_ONLY'); bm.to_mesh(du.data); bm.free(); du.data.update()
du['fix_v36'] = 'הקצה הדרומי עד פני לשכת הגזית (y -16) – לא בתוכה; %d קודקודים, %d פאות קצה הוסרו' % (nmv, len(cap))
print('duchan trimmed', nmv, len(cap))
# 4ב. מצלמת S06 – מאז v34 (T-212, הזזה של 12.5 דרומה) תחילת המסלול (y ‎-18.5) עברה בתוך לשכת הגזית. נקודת הפתיחה – y ‎-12 (מחוץ ללשכה).
cam = bpy.data.objects['S06_mizbeach']; act = cam.animation_data.action
for fc in [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]:
    if fc.data_path == 'location' and fc.array_index == 1:
        k = fc.keyframe_points[0]; d = -12.0 - k.co.y; k.co.y += d; k.handle_left.y += d; k.handle_right.y += d; fc.update()
cam['fix_v36'] = 'תחילת המסלול y -12 (הייתה -18.5 – בתוך לשכת הגזית)'
# 4ג. הכהנים העולים בכבש (06, 07) – כפות הרגליים שקעו 0.075 בכבש (shot_audit) – מוגבהים 0.08.
for nm in ('kohen_06_kevesh_up_east', 'kohen_07_kevesh_up_east'):
    o = bpy.data.objects[nm]; o.location.z += 0.08; o['fix_v36'] = 'הוגבה 0.08 – כפות הרגליים על פני הכבש'
bpy.ops.wm.save_as_mainfile(filepath=DST, compress=False)
print('BUILT', DST)
