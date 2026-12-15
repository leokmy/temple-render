# v93 – סוכן המודל (גל שני), סבב תחנה 15.12.2026 19:34 (תחנת Windows). מראה בלבד; שום מידה ושום גאומטריה לא שונו.
# שימוש: python -X utf8 -I tools/model_builds/v93_nechoshet_nikanor.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# הרפרנסים: data/gpt_keyframes_review.md, "סבב תחנה 15.12.2026 19:34" (T08 Gemini – נחושת מוברשת בגוון זהב-דבש, ירוקת בתחתית
# הכנפות, משקופי אבן קרם מטה; T07 GPT – אלון ישן וסדוק; T09 Gemini – אבני שדה שלמות ניכרות בתבליט מתחת לסיד).
#
# 1. דלתות ניקנור (nikanor_door_N/S) – החומר corinthian_bronze. השם נשאר (shot_matrules ו-measure_guard מחייבים אותו – M012),
#    וגם צומת המרקם bronze_tex (T-056) נשאר הצומת הראשון מסוג תמונה (measure_guard בודק בו גוון 28–48° – "נחושתן מצהיבת").
#    הצמתים נבנו מחדש: נחושת קורינתית "שהיתה מצהיבה כזהב" (יומא לח,א; מידות ב,ג – כל השערים נשתנו לזהב חוץ משער ניקנור):
#    Metallic 1, בסיס זהב-דבש (צהוב ובהיר מנחושת הכיור, אבל פחות רווי וכהה מן הזהב של v90), חספוס 0.30–0.45 לפי ליטוש מוברש
#    אנכי ורקוע עדין, מרקם T-056 רק כווריאציית בהירות, ירוקת (לא מתכתית, מחוספסת) בתחתית הכנפות ובכתמים מעטים, ותפרי לוחות אנכיים
#    ב-bump בלבד (מראה בלבד, בלי מקור; כמו T08).
# 2. גוף השער nikanor__m_c2733e (המזוזות, המשקוף והקירות שסביב הפתח; x -34..-27, y 34..56, z 13.5..35) חלק עד כה את
#    corinthian_bronze – ולכן נראה ב-TP14 כמרקם חום-זהוב מנומר. הצבע c2733e הוא צבע הייבוא של המודל המקורי, ואין לו מקור:
#    מידות ב,ג מדבר בדלתות ("ונעשו לו נסים בדלתותיו"; "כל השערים... נשתנו להיות של זהב חוץ משערי נקנור"), ואין במודל ולא
#    בנתונים הכרעה ש"השער מצופה". לכן הגוף מקבל limestone_ashlar – גזית קרם מטה כשאר הכתלים. נדבך הזהב שמעליו
#    (nikanor__m_e0a82a, gold) לא שונה.
# 3. סיד המזבח (altar_lime_plaster; v88 – מרקם 2 אמות, תבליט רך): תבליט עדין מאוד של אבני שדה שלמות מתחת לסיד –
#    "אבנים שלמות" (מידות ג,ד), "ומלבנים אותן פעמים בשנה". Voronoi (מרחק לשפה) בגודל כאמה, כרית רכה לכל אבן, Bump בעוצמה 0.05
#    משורשר לפני ה-Bump הקיים. בכוונה חלש – כדי שלא יחזור מראה "הנייר המקומט" ש-v88 הסיר.
# 4. עץ המוכני (etz_mukheni_v92): אלון ישן וסדוק – חספוס 0.72–0.95 (במקום מפת החספוס הגולמית), נורמל 0.6 -> 0.85,
#    וסדקים דקים לאורך הסיבים (רעש מתוח, מכהה בלבד).
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v93': print('already v93'); sys.exit(0)
assert sc.get('model_version') == 'v92', sc.get('model_version')
log = []

# ---------- 1. corinthian_bronze ----------
m = bpy.data.materials['corinthian_bronze']; nt = m.node_tree; N = nt.nodes; L = nt.links
tex = N['bronze_tex']; assert [n for n in N if n.type == 'TEX_IMAGE'][0] == tex
for n in list(N):
    if n != tex: N.remove(n)
out = N.new('ShaderNodeOutputMaterial'); out.location = (1200, 0)
pb = N.new('ShaderNodeBsdfPrincipled'); pb.location = (900, 0); L.new(pb.outputs[0], out.inputs['Surface'])
tc = N.new('ShaderNodeTexCoord'); tc.location = (-1200, 0)
mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.35, 0.35, 0.35)
L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], tex.inputs['Vector'])
sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs['Vector'])      # Z: 0 בתחתית הכנף, 1 בראשה
# ליטוש מוברש אנכי: רעש מתוח מאוד לאורך z (במרחב האובייקט)
bm_ = N.new('ShaderNodeMapping'); bm_.name = 'v93_brush_map'; bm_.inputs['Scale'].default_value = (6.0, 6.0, 0.25)
L.new(tc.outputs['Object'], bm_.inputs['Vector'])
nb = N.new('ShaderNodeTexNoise'); nb.name = 'v93_brush_noise'; nb.inputs['Scale'].default_value = 3.0
nb.inputs['Detail'].default_value = 6.0; nb.inputs['Roughness'].default_value = 0.55; L.new(bm_.outputs['Vector'], nb.inputs['Vector'])
# רקוע עדין: Voronoi קטן
vh = N.new('ShaderNodeTexVoronoi'); vh.name = 'v93_hammer'; vh.inputs['Scale'].default_value = 7.0
L.new(tc.outputs['Object'], vh.inputs['Vector'])
# גוון: זהב-דבש, שני גוונים לפי הליטוש; מרקם T-056 כבהירות בלבד (±12%)
c1 = N.new('ShaderNodeMix'); c1.data_type = 'RGBA'; c1.name = 'v93_honey'
L.new(nb.outputs['Fac'], c1.inputs['Factor']); c1.inputs[6].default_value = (0.72, 0.49, 0.21, 1); c1.inputs[7].default_value = (0.90, 0.66, 0.31, 1)
bw = N.new('ShaderNodeRGBToBW'); L.new(tex.outputs['Color'], bw.inputs['Color'])
tl = N.new('ShaderNodeMapRange'); tl.name = 'v93_tex_lum'; tl.inputs['From Min'].default_value = 0.2; tl.inputs['From Max'].default_value = 0.8
tl.inputs['To Min'].default_value = 0.88; tl.inputs['To Max'].default_value = 1.06; L.new(bw.outputs['Val'], tl.inputs['Value'])
cl = N.new('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'MULTIPLY'; cl.inputs['Factor'].default_value = 1.0
L.new(c1.outputs[2], cl.inputs[6]); L.new(tl.outputs['Result'], cl.inputs[7])
# מסכת ירוקת: תחתית הכנף (z<~0.15, דועכת) כפול רעש, ועוד כתמים מעטים בכל הגובה
npn = N.new('ShaderNodeTexNoise'); npn.name = 'v93_patina_noise'; npn.inputs['Scale'].default_value = 1.6
npn.inputs['Detail'].default_value = 8.0; npn.inputs['Roughness'].default_value = 0.65; L.new(tc.outputs['Object'], npn.inputs['Vector'])
low = N.new('ShaderNodeMapRange'); low.name = 'v93_low'; low.interpolation_type = 'SMOOTHSTEP'
low.inputs['From Min'].default_value = 0.16; low.inputs['From Max'].default_value = 0.0; L.new(sep.outputs['Z'], low.inputs['Value'])
pn = N.new('ShaderNodeMapRange'); pn.name = 'v93_patina_thr'; pn.interpolation_type = 'SMOOTHSTEP'
pn.inputs['From Min'].default_value = 0.42; pn.inputs['From Max'].default_value = 0.66; L.new(npn.outputs['Fac'], pn.inputs['Value'])
pl = N.new('ShaderNodeMath'); pl.operation = 'MULTIPLY'; L.new(low.outputs['Result'], pl.inputs[0]); L.new(pn.outputs['Result'], pl.inputs[1])
ps = N.new('ShaderNodeMapRange'); ps.name = 'v93_patina_spots'; ps.interpolation_type = 'SMOOTHSTEP'
ps.inputs['From Min'].default_value = 0.70; ps.inputs['From Max'].default_value = 0.80; ps.inputs['To Max'].default_value = 0.55
L.new(npn.outputs['Fac'], ps.inputs['Value'])
pm = N.new('ShaderNodeMath'); pm.operation = 'MAXIMUM'; pm.use_clamp = True; pm.name = 'v93_patina_mask'
L.new(pl.outputs[0], pm.inputs[0]); L.new(ps.outputs['Result'], pm.inputs[1])
pc = N.new('ShaderNodeMix'); pc.data_type = 'RGBA'; pc.name = 'v93_patina_col'
L.new(pm.outputs[0], pc.inputs['Factor']); L.new(cl.outputs[2], pc.inputs[6]); pc.inputs[7].default_value = (0.17, 0.27, 0.20, 1)
L.new(pc.outputs[2], pb.inputs['Base Color'])
# חספוס 0.30–0.45 (מוברש), בירוקת 0.75
rr = N.new('ShaderNodeMapRange'); rr.name = 'v93_rough'; rr.inputs['To Min'].default_value = 0.30; rr.inputs['To Max'].default_value = 0.45
L.new(nb.outputs['Fac'], rr.inputs['Value'])
r2 = N.new('ShaderNodeMix'); r2.data_type = 'FLOAT'; L.new(pm.outputs[0], r2.inputs['Factor']); L.new(rr.outputs['Result'], r2.inputs[2]); r2.inputs[3].default_value = 0.75
L.new(r2.outputs[0], pb.inputs['Roughness'])
mt = N.new('ShaderNodeMix'); mt.data_type = 'FLOAT'; L.new(pm.outputs[0], mt.inputs['Factor']); mt.inputs[2].default_value = 1.0; mt.inputs[3].default_value = 0.2
L.new(mt.outputs[0], pb.inputs['Metallic'])
# תפרי לוחות אנכיים (שלושה לוחות לכנף) – Wave לאורך x של Generated, ב-bump בלבד; ועליו רקוע וליטוש
wv = N.new('ShaderNodeTexWave'); wv.name = 'v93_seams'; wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.wave_profile = 'SAW'
wv.inputs['Scale'].default_value = 3.0 * 3.14159265 / 10.0; wv.inputs['Distortion'].default_value = 0.0; wv.inputs['Detail'].default_value = 0.0  # מחזור 2π/(20·scale) = 1/3 מרוחב הכנף
L.new(tc.outputs['Generated'], wv.inputs['Vector'])
sm = N.new('ShaderNodeMapRange'); sm.name = 'v93_seam_line'; sm.interpolation_type = 'SMOOTHSTEP'
sm.inputs['From Min'].default_value = 0.0; sm.inputs['From Max'].default_value = 0.03; L.new(wv.outputs['Fac'], sm.inputs['Value'])
b1 = N.new('ShaderNodeBump'); b1.name = 'v93_seam_bump'; b1.inputs['Strength'].default_value = 0.35; b1.inputs['Distance'].default_value = 0.01
L.new(sm.outputs['Result'], b1.inputs['Height'])
b2 = N.new('ShaderNodeBump'); b2.name = 'v93_hammer_bump'; b2.inputs['Strength'].default_value = 0.06; b2.inputs['Distance'].default_value = 0.02
L.new(vh.outputs['Distance'], b2.inputs['Height']); L.new(b1.outputs['Normal'], b2.inputs['Normal'])
b3 = N.new('ShaderNodeBump'); b3.name = 'v93_brush_bump'; b3.inputs['Strength'].default_value = 0.04; b3.inputs['Distance'].default_value = 0.01
L.new(nb.outputs['Fac'], b3.inputs['Height']); L.new(b2.outputs['Normal'], b3.inputs['Normal'])
L.new(b3.outputs['Normal'], pb.inputs['Normal'])
m['v93'] = 'נחושת קורינתית מצהיבה כזהב (יומא לח,א): זהב-דבש, Metallic 1, חספוס 0.30–0.45 מוברש/מרוקע, ירוקת בתחתית, תפרי לוחות ב-bump (מראה בלבד)'
log.append('corinthian_bronze rebuilt: honey-gold PBR, rough 0.30-0.45, patina low, seams bump; bronze_tex kept as first image node')

# ---------- 2. גוף שער ניקנור -> גזית ----------
g = bpy.data.objects['nikanor__m_c2733e_0.80_0.35_']
st = bpy.data.materials['limestone_ashlar']
log.append('nikanor gate body %s: %s -> limestone_ashlar' % (g.name, [s.material.name for s in g.material_slots]))
for s in g.material_slots: s.material = st
g['v93'] = 'גוף השער (מזוזות ומשקוף) גזית limestone_ashlar במקום corinthian_bronze (צבע ייבוא c2733e בלי מקור; מידות ב,ג – רק הדלתות נחושת)'
users = [o.name for o in bpy.data.objects if o.type == 'MESH' and any(s.material == m for s in o.material_slots)]
assert sorted(users) == ['nikanor_door_N', 'nikanor_door_S'], users

# ---------- 3. altar_lime_plaster – אבני שדה שלמות מתחת לסיד ----------
m = bpy.data.materials['altar_lime_plaster']; nt = m.node_tree; N = nt.nodes; L = nt.links
ob = N['Bump']; geo = N['Geometry']; assert not ob.inputs['Normal'].is_linked
vo = N.new('ShaderNodeTexVoronoi'); vo.name = 'v93_avanim_shlemot'; vo.feature = 'DISTANCE_TO_EDGE'
vo.inputs['Scale'].default_value = 1.0; vo.inputs['Randomness'].default_value = 0.9
L.new(geo.outputs['Position'], vo.inputs['Vector'])
pw = N.new('ShaderNodeMapRange'); pw.name = 'v93_pillow'; pw.interpolation_type = 'SMOOTHSTEP'
pw.inputs['From Min'].default_value = 0.0; pw.inputs['From Max'].default_value = 0.22; L.new(vo.outputs['Distance'], pw.inputs['Value'])
sb = N.new('ShaderNodeBump'); sb.name = 'v93_avanim_bump'; sb.inputs['Strength'].default_value = 0.05; sb.inputs['Distance'].default_value = 0.04
L.new(pw.outputs['Result'], sb.inputs['Height']); L.new(sb.outputs['Normal'], ob.inputs['Normal'])
m['v93'] = 'תבליט עדין מאוד של אבני שדה שלמות מתחת לסיד (Voronoi כאמה, Bump 0.05; מידות ג,ד "אבנים שלמות"; מראה בלבד)'
log.append('altar_lime_plaster: + whole field-stone pillow relief under plaster (voronoi scale 1, bump 0.05) chained before existing Bump')

# ---------- 4. etz_mukheni_v92 – אלון ישן וסדוק ----------
m = bpy.data.materials['etz_mukheni_v92']; nt = m.node_tree; N = nt.nodes; L = nt.links
wpb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
rl = wpb.inputs['Roughness'].links[0]; src = rl.from_socket; L.remove(rl)
bw = N.new('ShaderNodeRGBToBW'); L.new(src, bw.inputs['Color'])
mr = N.new('ShaderNodeMapRange'); mr.name = 'v93_rough'; mr.inputs['To Min'].default_value = 0.72; mr.inputs['To Max'].default_value = 0.95
L.new(bw.outputs['Val'], mr.inputs['Value']); L.new(mr.outputs['Result'], wpb.inputs['Roughness'])
N['Normal Map'].inputs['Strength'].default_value = 0.85
# סדקים: רעש מתוח לאורך הסיבים (x – ציר הגלגל והתוף ולאורך הקורות), סף חד, מכהה עד 45%
cm = N.new('ShaderNodeMapping'); cm.name = 'v93_crack_map'; cm.inputs['Scale'].default_value = (0.6, 9.0, 9.0)
L.new(N['Texture Coordinate'].outputs['Object'], cm.inputs['Vector'])
cn = N.new('ShaderNodeTexNoise'); cn.name = 'v93_crack_noise'; cn.inputs['Scale'].default_value = 2.5; cn.inputs['Detail'].default_value = 4.0
L.new(cm.outputs['Vector'], cn.inputs['Vector'])
cr = N.new('ShaderNodeMapRange'); cr.name = 'v93_crack_line'; cr.interpolation_type = 'SMOOTHSTEP'
cr.inputs['From Min'].default_value = 0.47; cr.inputs['From Max'].default_value = 0.50; cr.inputs['To Min'].default_value = 0.55; cr.inputs['To Max'].default_value = 1.0
ab = N.new('ShaderNodeMath'); ab.operation = 'SUBTRACT'; ab.inputs[0].default_value = 0.5; L.new(cn.outputs['Fac'], ab.inputs[1])
ab2 = N.new('ShaderNodeMath'); ab2.operation = 'ABSOLUTE'; L.new(ab.outputs[0], ab2.inputs[0])
ab3 = N.new('ShaderNodeMath'); ab3.operation = 'SUBTRACT'; ab3.inputs[0].default_value = 0.5; L.new(ab2.outputs[0], ab3.inputs[1])   # 0.5 על קו הסדק
L.new(ab3.outputs[0], cr.inputs['Value'])
inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.55; L.new(cr.outputs['Result'], inv.inputs[1])  # 1.0 מחוץ לסדק, 0.55 בסדק
mix = N['Mix']; bl = wpb.inputs['Base Color'].links[0]; assert bl.from_node == mix; L.remove(bl)
dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.0; dk.name = 'v93_crack_dark'
L.new(mix.outputs[2], dk.inputs[6]); L.new(inv.outputs[0], dk.inputs[7]); L.new(dk.outputs[2], wpb.inputs['Base Color'])
m['v93'] = 'אלון ישן וסדוק: חספוס 0.72–0.95, נורמל 0.85, סדקים דקים לאורך הסיבים (מראה בלבד)'
log.append('etz_mukheni_v92: roughness 0.72..0.95, normal 0.85, fine grain cracks')

sc['model_version'] = 'v93'
sc['v93_note'] = ('corinthian_bronze honey-gold PBR (Nikanor doors, patina low, seams); Nikanor gate body -> limestone_ashlar; '
                  'altar lime faint whole field-stone relief; mukheni old cracked oak rough>=0.72. Look only.')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('\n'.join(log)); print('saved v93')
