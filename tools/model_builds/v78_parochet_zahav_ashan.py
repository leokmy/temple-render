# v78 – סוכן א, סבב תחנה 4, 12.12.2026. שינויי חומר בלבד; שום מידה, מקום או שם עצם לא שונו.
# שימוש: python3 -I tools/model_builds/v78_parochet_zahav_ashan.py C:/.../model.blend   (שומר את הקובץ במקומו)
# T-1196: ה"כותל המערבי הוורדרד-מפוספס" שבשוט לחם הפנים הוא הפרוכת (parochet_outer/inner, חומר parochet_weave), לא כותל:
#         גל מסור בתדר 140 עם ארבעה צבעים קבועים יצר פסים דקים מרוחב פיקסל (מוארה) שהתמזגו לוורוד אחיד. הוחלף באריג של
#         חוטים עבים באותם ארבעה צבעים בדיוק (תכלת, ארגמן, תולעת שני, שש – שמות כו,לא; שקלים ח,ה; יומא עא,ב) בחלוקה שווה,
#         עם קפלי בד (bump בלבד). כותלי ההיכל עצמם (gold / gold_cladding) לא שונו – מלכים א ו,כ–כב; מידות ד,א.
# T-1158: גב הזוג הפנימי של דלתות ההיכל – חומר זהב נפרד gold_delet_pnim_v78 (עותק של gold עם תפרי לוחות ורקוע, bump בלבד),
#         וכתמי השיש ב"אחר הדלתות" – חומר bayit_marble_achar_hadlatot_v78 (עותק של חומר השיש הפנימי bayit_pnim_mat_v68, עורקים עדינים).
#         מקור: מידות ד,א ("כל הבית טוח בזהב חוץ מאחר הדלתות"); תמיד ג,ז.
# T-1197: עמוד העשן – צפיפות הבסיס 0.7 → 1.25 (v59_base_density). אבות ה,ה. הציר, הרדיוס והגובה לא שונו.
import bpy, sys
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v78': print('already v78'); sys.exit(0)
assert sc.get('model_version') == 'v77', sc.get('model_version')

# ---------- T-1196: הפרוכת ----------
m = D.materials['parochet_weave']; nt = m.node_tree; N = nt.nodes; L = nt.links
bsdf = N['Principled BSDF']; ramp = N['Color Ramp']
cols = [tuple(e.color) for e in ramp.color_ramp.elements]; assert len(cols) == 4
N.remove(N['Wave Texture'])
geo = N.new('ShaderNodeNewGeometry')
mp = N.new('ShaderNodeMapping'); mp.name = 'v78_thread_map'; mp.inputs['Scale'].default_value = (0.0, 70.0, 9.0)
vor = N.new('ShaderNodeTexVoronoi'); vor.name = 'v78_threads'; vor.inputs['Scale'].default_value = 1.0
sep = N.new('ShaderNodeSeparateColor'); sep.name = 'v78_thread_pick'
L.new(geo.outputs['Position'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], vor.inputs['Vector'])
L.new(vor.outputs['Color'], sep.inputs['Color']); L.new(sep.outputs['Red'], ramp.inputs['Factor'])
ramp.color_ramp.interpolation = 'CONSTANT'
for e, p, c in zip(ramp.color_ramp.elements, (0.0, 0.25, 0.5, 0.75), cols): e.position = p; e.color = c
# קפלי בד: גל אנכי רחב (מחזור כ-1.5 אמה) – bump והצללה קלה בלבד
fmap = N.new('ShaderNodeMapping'); fmap.name = 'v78_fold_map'; fmap.inputs['Scale'].default_value = (0.0, 1.0, 0.04)
wav = N.new('ShaderNodeTexWave'); wav.name = 'v78_folds'; wav.wave_type = 'BANDS'; wav.bands_direction = 'Y'; wav.wave_profile = 'SIN'
wav.inputs['Scale'].default_value = 0.21; wav.inputs['Distortion'].default_value = 1.2; wav.inputs['Detail'].default_value = 1.0
L.new(geo.outputs['Position'], fmap.inputs['Vector']); L.new(fmap.outputs['Vector'], wav.inputs['Vector'])
shade = N.new('ShaderNodeMapRange'); shade.name = 'v78_fold_shade'
shade.inputs['To Min'].default_value = 0.62; shade.inputs['To Max'].default_value = 1.0
L.new(wav.outputs['Factor'], shade.inputs['Value'])
mix = N.new('ShaderNodeMix'); mix.name = 'v78_fold_mul'; mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
mix.inputs['Factor'].default_value = 1.0
# כל חוט שזור מארבעת המינים (יומא עא,ב) – הגוון נמשך 50% אל ממוצע ארבעת הצבעים, כך שהאריג מעורב ולא מנומר
avg = tuple(sum(c[i] for c in cols) / 4.0 for i in range(3)) + (1.0,)
hz = N.new('ShaderNodeMix'); hz.name = 'v78_shazur'; hz.data_type = 'RGBA'; hz.inputs['Factor'].default_value = 0.5
hz.inputs['B'].default_value = avg; L.new(ramp.outputs['Color'], hz.inputs['A'])
L.new(hz.outputs['Result'], mix.inputs['A']); L.new(shade.outputs['Result'], mix.inputs['B'])
L.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
bmp = N.new('ShaderNodeBump'); bmp.name = 'v78_fold_bump'; bmp.inputs['Strength'].default_value = 0.8; bmp.inputs['Distance'].default_value = 0.25
L.new(wav.outputs['Factor'], bmp.inputs['Height'])
bmp2 = N.new('ShaderNodeBump'); bmp2.name = 'v78_thread_bump'; bmp2.inputs['Strength'].default_value = 0.2; bmp2.inputs['Distance'].default_value = 0.01
L.new(vor.outputs['Distance'], bmp2.inputs['Height']); L.new(bmp.outputs['Normal'], bmp2.inputs['Normal'])
L.new(bmp2.outputs['Normal'], bsdf.inputs['Normal'])
bsdf.inputs['Roughness'].default_value = 0.9
bsdf.inputs['Sheen Weight'].default_value = 0.2; bsdf.inputs['Sheen Tint'].default_value = (0.55, 0.3, 0.5, 1.0)
m['T1196'] = 'v78: אריג חוטים עבים בארבעת הצבעים (שמות כו,לא; שקלים ח,ה) במקום פסי גל דקים שיצרו מוארה ורודה; קפלים ב-bump בלבד; מידות הפרוכת לא שונו'

# ---------- T-1158: גב הזוג הפנימי + שיש "אחר הדלתות" ----------
door = D.objects['heichalDoor__m_e0a82a_0.90_0.24_']
assert [s.material.name for s in door.material_slots] == ['gold']
g = D.materials['gold'].copy(); g.name = 'gold_delet_pnim_v78'
nt = g.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']; geo = N['Geometry']
b.inputs['Base Color'].default_value = (0.83, 0.56, 0.17, 1.0)
mr = N['Map Range']; mr.inputs['To Min'].default_value = 0.16; mr.inputs['To Max'].default_value = 0.36
sp = N.new('ShaderNodeSeparateXYZ'); cb = N.new('ShaderNodeCombineXYZ'); cb.name = 'v78_yz'
L.new(geo.outputs['Position'], sp.inputs['Vector']); L.new(sp.outputs['Y'], cb.inputs['X']); L.new(sp.outputs['Z'], cb.inputs['Y'])
br = N.new('ShaderNodeTexBrick'); br.name = 'v78_luchot'; br.offset = 0.0; br.squash = 1.0
br.inputs['Scale'].default_value = 0.4; br.inputs['Mortar Size'].default_value = 0.012; br.inputs['Mortar Smooth'].default_value = 0.6
br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0
L.new(cb.outputs['Vector'], br.inputs['Vector'])
inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(br.outputs['Factor'], inv.inputs[1])
b1 = N.new('ShaderNodeBump'); b1.name = 'v78_tefer_bump'; b1.inputs['Strength'].default_value = 0.9; b1.inputs['Distance'].default_value = 0.03
L.new(inv.outputs['Value'], b1.inputs['Height'])
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v78_rikua'; nz.inputs['Scale'].default_value = 5.0; nz.inputs['Detail'].default_value = 3.0
L.new(geo.outputs['Position'], nz.inputs['Vector'])
b2 = N.new('ShaderNodeBump'); b2.name = 'v78_rikua_bump'; b2.inputs['Strength'].default_value = 0.22; b2.inputs['Distance'].default_value = 0.02
L.new(nz.outputs['Factor'], b2.inputs['Height']); L.new(b1.outputs['Normal'], b2.inputs['Normal']); L.new(b2.outputs['Normal'], b.inputs['Normal'])
door.material_slots[0].material = g
g['T1158'] = 'v78: ציפוי הזהב של גב הזוג הפנימי – תפרי לוחות (2.5 אמות, מידת מראה בלי מקור) ורקוע ב-bump בלבד; מידות ד,א; תמיד ג,ז'

def marble_variant(src):
    mw = D.materials[src].copy(); mw.name = 'bayit_marble_achar_hadlatot_v78'
    N = mw.node_tree.nodes
    N['Mix.001'].inputs['Factor'].default_value = 0.14
    N['Mapping.001'].inputs['Scale'].default_value = (0.3, 0.3, 0.3)
    mw['T1158'] = 'v78: שיש "אחר הדלתות" (מידות ד,א) – עורקים עדינים במקום כתמי הלוח המוגדל; רק הפאות הפנימיות שמצדי הפתח; עותק של ' + src
    return mw
mw = None
dg = bpy.context.evaluated_depsgraph_get(); done = {}
for y in (37.5, 52.5):
    o0 = Vector((-140.0, y, 30.0))
    for _ in range(6):   # הזוג הפנימי שמור במודל פתוח ומקופל על הכותל – ממשיכים מעבר לו אל פני הכותל
        h, loc, nor, idx, ob, mat = sc.ray_cast(dg, o0, Vector((1, 0, 0)))
        if not h or ob.name != door.name: break
        o0 = loc + Vector((0.01, 0, 0))
    assert h and abs(loc.x + 131.0) < 0.6, (h, loc)
    mname = ob.material_slots[ob.data.polygons[idx].material_index].material.name
    print('achar hadlatot y=%.1f: %s / %s at x=%.2f' % (y, ob.name, mname, loc.x))
    assert mname in ('bayit_marble_white', 'bayit_pnim_mat_v68'), mname
    if mw is None: mw = marble_variant(mname)
    if ob.name not in done:
        ob.data.materials.append(mw); done[ob.name] = len(ob.data.materials) - 1
    si = done[ob.name]; M = ob.matrix_world; n = 0
    for p in ob.data.polygons:
        c = M @ p.center; nw = (M.to_3x3() @ p.normal).normalized()
        if abs(c.x - loc.x) < 0.05 and nw.x < -0.9 and 34.9 <= c.y <= 55.1 and 21.9 <= c.z <= 62.1 and abs(c.y - y) < 3.0:
            p.material_index = si; n += 1
    hp = ob.data.polygons[idx]; ws = [M @ ob.data.vertices[v].co for v in hp.vertices]
    bb = [round(min(w[i] for w in ws), 2) for i in range(3)] + [round(max(w[i] for w in ws), 2) for i in range(3)]
    print('   hit face bbox:', bb)
    # הפאה שנפגעה עצמה – רק אם כולה בתוך פנים ההיכל (y 35–55, z 22–62), כדי לא לגעת בשום משטח אחר
    if hp.material_index != si and bb[1] >= 34.9 and bb[4] <= 55.1 and bb[2] >= 21.9 and bb[5] <= 62.1:
        hp.material_index = si; n += 1
    print('   faces reassigned:', n)

# ---------- T-1197: עמוד העשן ----------
sm = D.materials['smoke_maarachah_T104']; bd = sm.node_tree.nodes['v59_base_density']
k = [i for i in bd.inputs if not i.is_linked][0]; assert abs(k.default_value - 0.7) < 1e-6, k.default_value
k.default_value = 1.25
sm['T1197'] = 'v78: צפיפות הבסיס 0.7 → 1.25 (עמוד העשן נראה כמעט שקוף בשוט העזרה הרחב); אבות ה,ה; ציר, רדיוס וגובה לא שונו'

sc['model_version'] = 'v78'
sc['v78_note'] = ('T-1196 parochet_weave: coarse four-colour thread weave (Ex 26:31; Shekalim 8:5) replaces the sub-pixel saw stripes; folds by bump only. '
                  'T-1158 inner heichal doors: gold_delet_pnim_v78 (plate seams + hammering, bump only); marble behind the doors: bayit_marble_achar_hadlatot_v78 (Middot 4:1). '
                  'T-1197 smoke column base density 0.7 -> 1.25 (Avot 5:5). Materials only; no measure, location or object name changed')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v78')
