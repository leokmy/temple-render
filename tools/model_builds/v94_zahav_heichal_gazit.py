# v94 – סוכן המודל, סבב תחנה 15.12.2026 20:35 (תחנת Windows). מראה בלבד; שום מידה, רשת או מקום לא שונו.
# שימוש: python -X utf8 -I tools/model_builds/v94_zahav_heichal_gazit.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# ממצאים פתוחים 8–10 ב-data/station_state.md (סבב 19:34):
# 1. (ממצא 8) ההיכל מבפנים – TP10c (ריצה 49600425919, על v90): קירות הזהב כתומים ואחידים, ועליהם ארבעה-חמישה "כתמי ברק"
#    מטושטשים. הסיבות במודל:
#    א. gold_kotel_heichal_v82 (הקירות, heichal__m_e0a82a) ו-gold_cladding (heichal_gold_cladding, הציפוי העליון) – צבע בסיס אחיד
#       (0.90,0.66,0.28)/(0.94,0.70,0.30) וחספוס ממפת סלע אחת (0.30–0.48) – משטח אחד חלק בלי לוחות.
#    ב. הכתמים הם השתקפויות של מנורות המילוי הנקודתיות (L_heichal_fill 4000W, L_parochet 800W, L_ta_v66 900W; רדיוס 1.5) בזהב
#       המתכתי. אלה "אור הצגה" (אין להם מקור במקדש), אבל בהשתקפות הם נראים כמנורות תלויות שאינן קיימות.
#    ג. האור של המילוי כתום (1.0,0.78,0.50), כפול זהב – כתום.
#    חלונות: במודל אין פתחי חלונות בהיכל (heichal__m_e0a82a – 36 משולשים, תיבה סגורה). "חלונות שקופים ואטומים" (מלכים א ו,ד;
#    מנחות פו,ב) – רחבים מבחוץ וצרים מבפנים, "להוציא אורה לעולם", בלי מספר, מידה או גובה במקור. חלון הוא גאומטריה ולא מראה,
#    ולכן לא נפתח כאן (ממצא נשאר פתוח – ראו סוף). במקום זה האור הרך שנכנס מן הפתח (שערי ההיכל נפתחים בבוקר – תמיד ג,ז) מיוצג
#    במילוי בגוון אור יום חם-נייטרלי, שאינו נראה בהשתקפות.
#    התיקון: (1) זהב פחות כתום – צבע בסיס (0.92,0.74,0.40)/(0.94,0.76,0.42) (עדיין בתחום F0 של זהב; gold, gold_delet_chitzon_v85
#    וחזית האולם gold_ulam_chazit_v79 לא נוגעים – נעילות T-1494/T-1531 ו-measure_guard v85); (2) חספוס מגוון 0.20–0.46:
#    ליטוש מוברש אופקי (רעש מתוח) + רעש גדול של אזורים מבריקים/עמומים + מפת הסלע הקיימת בהשפעה קטנה; (3) תפרי לוחות (2.5 אמות,
#    כמו גב הדלתות v78 – מידת מראה בלי מקור; "ציפהו זהב" – מידות ד,א; רמב"ם בית הבחירה ד,ז) ב-bump עדין בלבד, ועליהם רקוע
#    עדין; הבדל זעיר בין לוח ללוח (±4% בהירות, בלי שינוי גוון); (4) מנורות המילוי L_heichal_fill, L_parochet, L_ta_v66:
#    visible_glossy=False (אין "מנורה" בהשתקפות), רדיוס 1.5 -> 4 (צל רך), גוון שלושתן (1.0,0.78,0.50) -> (1.0,0.88,0.74).
#    עוצמתן לא שונתה. הנרות (L_ner_*, L_menorah) נשארים משתקפים בזהב – זה אור אמיתי.
# 2. (ממצא 9) limestone_ashlar (71 עצמים: הכתלים, האכסדראות, מעלות האולם, הדוכן, גוף שער ניקנור ועוד) – אותו מבנה צמתים של
#    limestone_warm לפני v92 (שיש ברוויה 0.9, גוון (1.0,0.96,0.88), מרקם הרודיאני ×1.45 ב-85%) ולכן חום-חם בצל (TP14b של v93).
#    התיקון כמו v92: שיש ברוויה 0.38 ובהירות 1.24, גוון (0.98,0.97,0.95), מרקם הרודיאני ברוויה 0.32, וריאציית שמנת/אפור גדולה,
#    חספוס מט 0.60–0.88, Specular 0.35. בכוונה מעט חם יותר מן הרצפה (גזית, לא אבן שחוקה), כדי שהכתלים לא יתמזגו ברצפה.
# 3. (ממצא 10) הרצפה בין האולם למזבח (TP07d): ezratKohanim__ ב-azara_pavement_slabs. TP07d רונדר על v90 – לפני v91, שבו המישק
#    הפך לאבק-אבן לא מתכתי (0.36,0.33,0.29; Metallic 0; חספוס 0.9) והאבן לרוויה 0.45. במודל הנוכחי זה כבר כך (נבדק: אין קישור
#    ל-Metallic, Mix.001 B = 0.36/0.33/0.29) – אין מה לשנות; רק אימות (assert) ובדיקה בעין ב-640x320.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v94': print('already v94'); sys.exit(0)
assert sc.get('model_version') == 'v93', sc.get('model_version')
log = []

# ---------- 1. זהב ההיכל מבפנים ----------
def zahav_pnim(mn, base):
    m = bpy.data.materials[mn]; nt = m.node_tree; N = nt.nodes; L = nt.links
    pb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    old = tuple(round(c, 2) for c in pb.inputs['Base Color'].default_value[:3])
    for l in list(pb.inputs['Roughness'].links): L.remove(l)
    rough_src = None
    rmr = N.get('Map Range')
    if rmr is not None and rmr.inputs['Value'].is_linked: rough_src = rmr     # מפת הסלע / הרעש הקיימים (0..1 אחרי Map Range)
    geo = N.get('Geometry') or N.new('ShaderNodeNewGeometry')
    tc = N.new('ShaderNodeTexCoord'); tc.location = (-1400, -400)
    # מערכת צירים של הקיר: u = x+y (לאורך כל קיר, צפון/דרום ומזרח/מערב), v = z
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs['Vector'])
    add = N.new('ShaderNodeMath'); add.operation = 'ADD'; L.new(sep.outputs['X'], add.inputs[0]); L.new(sep.outputs['Y'], add.inputs[1])
    uv = N.new('ShaderNodeCombineXYZ'); uv.name = 'v94_kir_uv'; L.new(add.outputs[0], uv.inputs['X']); L.new(sep.outputs['Z'], uv.inputs['Y'])
    # לוחות 2.5x2.5 אמות (מראה בלבד, כמו v78)
    br = N.new('ShaderNodeTexBrick'); br.name = 'v94_luchot'; br.offset = 0.0; br.squash = 1.0
    br.inputs['Scale'].default_value = 0.4; br.inputs['Mortar Size'].default_value = 0.010; br.inputs['Mortar Smooth'].default_value = 0.6
    br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0; br.inputs['Bias'].default_value = 0.0
    br.inputs['Color1'].default_value = (0.96, 0.96, 0.96, 1); br.inputs['Color2'].default_value = (1.04, 1.04, 1.04, 1)
    br.inputs['Mortar'].default_value = (0.0, 0.0, 0.0, 1)
    L.new(uv.outputs['Vector'], br.inputs['Vector'])
    # הבדל זעיר בין לוח ללוח (בהירות בלבד) – Color של הלבנה (המישק עצמו נשאר בצבע הלוח: Fac מחזיר את הלבנה)
    cb = N.new('ShaderNodeRGB'); cb.name = 'v94_zahav_basis'; cb.outputs[0].default_value = (*base, 1.0)
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.name = 'v94_luach_gavan'; mx.inputs['Factor'].default_value = 1.0
    sepc = N.new('ShaderNodeSeparateColor'); L.new(br.outputs['Color'], sepc.inputs['Color'])
    mxv = N.new('ShaderNodeMath'); mxv.operation = 'MAXIMUM'; L.new(sepc.outputs['Red'], mxv.inputs[0]); mxv.inputs[1].default_value = 0.96  # במישק (0) – כלוח כהה
    L.new(cb.outputs[0], mx.inputs[6]); L.new(mxv.outputs[0], mx.inputs[7])
    L.new(mx.outputs[2], pb.inputs['Base Color'])
    # חספוס: ליטוש מוברש אופקי + אזורים מבריקים/עמומים + מפה קיימת
    bm = N.new('ShaderNodeMapping'); bm.name = 'v94_brush_map'; bm.inputs['Scale'].default_value = (0.3, 0.3, 8.0)
    L.new(geo.outputs['Position'], bm.inputs['Vector'])
    nb = N.new('ShaderNodeTexNoise'); nb.name = 'v94_brush'; nb.inputs['Scale'].default_value = 2.5; nb.inputs['Detail'].default_value = 7.0
    nb.inputs['Roughness'].default_value = 0.6; L.new(bm.outputs['Vector'], nb.inputs['Vector'])
    nl = N.new('ShaderNodeTexNoise'); nl.name = 'v94_ezorim'; nl.inputs['Scale'].default_value = 0.12; nl.inputs['Detail'].default_value = 2.0
    L.new(geo.outputs['Position'], nl.inputs['Vector'])
    a1 = N.new('ShaderNodeMath'); a1.operation = 'MULTIPLY_ADD'; L.new(nl.outputs['Fac'], a1.inputs[0]); a1.inputs[1].default_value = 0.6
    a2 = N.new('ShaderNodeMath'); a2.operation = 'MULTIPLY_ADD'; L.new(nb.outputs['Fac'], a2.inputs[0]); a2.inputs[1].default_value = 0.3
    L.new(a2.outputs[0], a1.inputs[2])
    if rough_src is not None:
        a2.inputs[2].default_value = 0.0
        a3 = N.new('ShaderNodeMath'); a3.operation = 'MULTIPLY'; L.new(rough_src.outputs['Result'], a3.inputs[0]); a3.inputs[1].default_value = 0.25
        L.new(a3.outputs[0], a2.inputs[2])   # Map Range הקיים מחזיר כ-0.3–0.5 -> תרומה 0.08–0.12
    else:
        a2.inputs[2].default_value = 0.10
    rr = N.new('ShaderNodeMapRange'); rr.name = 'v94_rough'; rr.inputs['From Min'].default_value = 0.35; rr.inputs['From Max'].default_value = 0.85
    rr.inputs['To Min'].default_value = 0.20; rr.inputs['To Max'].default_value = 0.46; rr.clamp = True
    L.new(a1.outputs[0], rr.inputs['Value']); L.new(rr.outputs['Result'], pb.inputs['Roughness'])
    # תפרים (bump עדין) ורקוע
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(br.outputs['Fac'], inv.inputs[1])
    b1 = N.new('ShaderNodeBump'); b1.name = 'v94_tefer_bump'; b1.inputs['Strength'].default_value = 0.30; b1.inputs['Distance'].default_value = 0.02
    L.new(inv.outputs[0], b1.inputs['Height'])   # לוח גבוה, תפר שקוע
    vh = N.new('ShaderNodeTexVoronoi'); vh.name = 'v94_rikua'; vh.inputs['Scale'].default_value = 3.5; L.new(geo.outputs['Position'], vh.inputs['Vector'])
    b2 = N.new('ShaderNodeBump'); b2.name = 'v94_rikua_bump'; b2.inputs['Strength'].default_value = 0.05; b2.inputs['Distance'].default_value = 0.02
    L.new(vh.outputs['Distance'], b2.inputs['Height']); L.new(b1.outputs['Normal'], b2.inputs['Normal'])
    for l in list(pb.inputs['Normal'].links): L.remove(l)
    L.new(b2.outputs['Normal'], pb.inputs['Normal'])
    pb.inputs['Base Color'].default_value = (*base, 1.0)
    pb.inputs['Metallic'].default_value = 1.0
    m['v94'] = ('זהב ההיכל מבפנים: גוון פחות כתום %s, חספוס מגוון 0.20–0.46 (מוברש ואזורים), תפרי לוחות 2.5 אמות ורקוע ב-bump '
                'עדין בלבד (מראה בלבד; מידות ד,א)' % (base,))
    log.append('%s: base %s -> %s, roughness varied 0.20-0.46 (brush+zones+old map), plate seams 2.5 bump 0.30, hammer 0.05' % (mn, old, base))

zahav_pnim('gold_kotel_heichal_v82', (0.92, 0.74, 0.40))
zahav_pnim('gold_cladding', (0.94, 0.76, 0.42))

# מנורות המילוי בהיכל – לא נראות בהשתקפות, צל רך, גוון אור יום חם-נייטרלי (העוצמה לא שונתה).
# נבדקו שתי חלופות ב-640x320 (temple-station/checks): (א) visible_glossy=False לשלושתן – הכתמים נעלמו; הקירות כהים יותר
# (משקפים את הרצפה והתקרה), ובחשיפה +1 נראים זהב מוברש ומגוון. (ב) L_heichal_fill נשאר בהשתקפות ברדיוס 9 – בהיר, אבל
# הכתמים חזרו כעיגולים רכים גדולים. נבחרה (א), כי הממצא הוא הכתמים; החשיפה של שוט ההיכל (TP10c: exposure -1) – לשוט הבא 0.
for ln, glossy, rad in (('L_heichal_fill', False, 4.0), ('L_parochet', False, 4.0), ('L_ta_v66', False, 4.0)):
    o = bpy.data.objects[ln]
    log.append('%s: glossy %s->%s, radius %.1f->%.1f, color %s->(1.0,0.88,0.74), energy %.0f kept' % (
        ln, o.visible_glossy, glossy, o.data.shadow_soft_size, rad, tuple(round(c, 2) for c in o.data.color), o.data.energy))
    o.visible_glossy = glossy; o.data.shadow_soft_size = rad; o.data.color = (1.0, 0.88, 0.74)
    o['v94'] = ('אור הצגה: %s, רדיוס %.0f, גוון אור יום חם-נייטרלי; העוצמה לא שונתה (מראה בלבד)'
                % ('ברק רחב ורך בזהב' if glossy else 'לא נראה בהשתקפות הזהב (visible_glossy=False)', rad))

# ---------- 2. limestone_ashlar – כמו limestone_warm ב-v92 ----------
m = bpy.data.materials['limestone_ashlar']; nt = m.node_tree; N = nt.nodes; L = nt.links
pb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
h = N['Hue/Saturation/Value']
log.append('limestone_ashlar marble sat/val %.2f/%.2f -> 0.38/1.24' % (h.inputs['Saturation'].default_value, h.inputs['Value'].default_value))
h.inputs['Saturation'].default_value = 0.38; h.inputs['Value'].default_value = 1.24
mu = N['Mix']; assert mu.blend_type == 'MULTIPLY'
log.append('limestone_ashlar tint %s -> (0.98,0.97,0.95)' % (tuple(round(c, 2) for c in mu.inputs[7].default_value[:3]),))
mu.inputs[7].default_value = (0.98, 0.97, 0.95, 1.0)
ht = N['herod_tex']; vm = N['Vector Math']
hd = N.new('ShaderNodeHueSaturation'); hd.name = 'v94_herod_desat'; hd.location = (ht.location.x + 200, ht.location.y - 150)
hd.inputs['Saturation'].default_value = 0.32; hd.inputs['Value'].default_value = 1.0
lk = [l for l in L if l.to_node == vm and l.from_node == ht]; assert len(lk) == 1
L.remove(lk[0]); L.new(ht.outputs['Color'], hd.inputs['Color']); L.new(hd.outputs['Color'], vm.inputs[0])
log.append('limestone_ashlar herodian texture saturation -> 0.32')
geo = N['Geometry']; hm = N['herod_mul']
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v94_var_noise'; nz.inputs['Scale'].default_value = 0.06
nz.inputs['Detail'].default_value = 3.0; nz.inputs['Roughness'].default_value = 0.55
L.new(geo.outputs['Position'], nz.inputs['Vector'])
cr = N.new('ShaderNodeValToRGB'); cr.name = 'v94_var_ramp'; E = cr.color_ramp.elements
E[0].position = 0.35; E[0].color = (0.90, 0.90, 0.89, 1.0); E[1].position = 0.65; E[1].color = (1.0, 0.975, 0.935, 1.0)
L.new(nz.outputs['Fac'], cr.inputs['Fac'])
vmix = N.new('ShaderNodeMix'); vmix.name = 'v94_var_mul'; vmix.data_type = 'RGBA'; vmix.blend_type = 'MULTIPLY'
vmix.inputs['Factor'].default_value = 1.0
bl = pb.inputs['Base Color'].links[0]; assert bl.from_node == hm
L.remove(bl); L.new(hm.outputs[2], vmix.inputs[6]); L.new(cr.outputs['Color'], vmix.inputs[7]); L.new(vmix.outputs[2], pb.inputs['Base Color'])
log.append('limestone_ashlar + large cream/grey variation (noise 0.06)')
rl = pb.inputs['Roughness'].links[0]; src = rl.from_socket; L.remove(rl)
mr = N.new('ShaderNodeMapRange'); mr.name = 'v94_rough'; mr.inputs['To Min'].default_value = 0.60; mr.inputs['To Max'].default_value = 0.88
L.new(src, mr.inputs['Value']); L.new(mr.outputs['Result'], pb.inputs['Roughness'])
pb.inputs['Specular IOR Level'].default_value = 0.35
log.append('limestone_ashlar roughness -> 0.60..0.88, specular 0.35 (matte)')
m['v94'] = 'גזית ירושלמית בהירה ומטה: פחות רוויה, בהירה יותר, וריאציית שמנת/אפור – כמו limestone_warm ב-v92 (מראה בלבד)'

# ---------- 3. azara_pavement_slabs – אימות v91 בלבד ----------
m = bpy.data.materials['azara_pavement_slabs']; N = m.node_tree.nodes
pb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
assert not pb.inputs['Metallic'].is_linked and pb.inputs['Metallic'].default_value == 0.0
assert tuple(round(c, 2) for c in N['Mix.001'].inputs[7].default_value[:3]) == (0.36, 0.33, 0.29)
assert abs(N['Hue/Saturation/Value'].inputs['Saturation'].default_value - 0.45) < 1e-4
log.append('azara_pavement_slabs: v91 dusty joints verified (no metallic, joint 0.36/0.33/0.29, sat 0.45) – unchanged')

sc['model_version'] = 'v94'
sc['v94_note'] = ('Heichal interior gold (gold_kotel_heichal_v82, gold_cladding): less orange, varied roughness 0.20-0.46, 2.5-amah plate '
                  'seams bump; heichal fill lights hidden from glossy, soft, neutral-warm; limestone_ashlar paler/matte like v92 '
                  'limestone_warm; azara pavement v91 verified. Look only.')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('\n'.join(log)); print('saved v94')
