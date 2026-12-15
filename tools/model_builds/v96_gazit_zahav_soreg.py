# v96 – סוכן המודל, סבב תחנה 15.12.2026 20:35 (שלב אחרון, תחנת Windows). מראה בלבד; שום מידה, רשת או מקום לא שונו.
# שימוש: python -X utf8 -I tools/model_builds/v96_gazit_zahav_soreg.py C:/.../model.blend   (שומר את הקובץ במקומו)
# השראה: פיגמה T11–T15 (data/gpt_keyframes_review.md, סוף הקובץ; T14 GPT לאבן, T13 Gemini לזהב, T12 לסורג).
# 1. limestone_ashlar: נמדד (ממוצע 4000 דגימות של המרקמים דרך שרשרת הצמתים של v94) אלבדו ליניארי כ-(0.72,0.58,0.40), רוויה
#    sRGB כ-0.23 – חם/חום מדי (ובבדיקת TP14d של v95 כותלי מעבר שער ניקנור חומים). היעד מ-T14: ליניארי (0.60,0.54,0.45),
#    רוויה sRGB עד 0.13. התיקון: גוון ה-Mix (0.98,0.97,0.95) מחושב מחדש לפי היחס (ראו tint למטה); וריאציית הנויז של v94
#    (0.90..1.0, חמה) הופכת לסימטרית ±0.04 נייטרלית; חספוס 0.60–0.88 -> 0.62 (זיז) .. 0.85 (מנוקר) – בחומר אין מסכת זיז/מנוקר
#    נפרדת, ולכן הטווח ממופה על מפת החספוס הקיימת.
# 2. זהב ההיכל (gold_kotel_heichal_v82, gold_cladding): הגוון של v94 נשאר. היסט חספוס ±0.06 לכל לוח (Brick נוסף באותם צירים
#    ובאותם לוחות 2.5 אמות), bump הריקוע 0.05 -> 0.08, הכהיה 18% בתפרים ו-18% בתחתית הקיר (0.6 אמה ≈ 30 ס"מ מעל רצפת ההיכל
#    z=22, מעבר רך).
# 3. הסורג (soreg__m_ffffff, החומר soreg_plain – משמש רק אותו): עץ (0.18,0.13,0.09) בשונות גוון קלה, חספוס 0.8, בלי ה-bump
#    ההרודיאני של האבן. גאומטריה ומידה (10 טפחים – מידות ב,ג; measure_guard) לא נגעו.
# חזית האולם (gold_ulam_chazit_v79, T-1494/T-1531), gold, gold_delet_chitzon_v85 – לא נגעו.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v96': print('already v96'); sys.exit(0)
assert sc.get('model_version') == 'v95', sc.get('model_version')
log = []

# ---------- 1. limestone_ashlar ----------
m = bpy.data.materials['limestone_ashlar']; N = m.node_tree.nodes; L = m.node_tree.links
mu = N['Mix']; old = tuple(mu.inputs[7].default_value[:3])
cur = (0.72, 0.58, 0.40); want = (0.60, 0.54, 0.45)          # כולל וריאציית v94 הישנה (ממוצע 0.95,0.94,0.91)
oldvar = (0.95, 0.9375, 0.9125)
tint = tuple(round(old[i] * want[i] / cur[i] * oldvar[i], 3) for i in range(3))   # הווריאציה החדשה ממוצעה 1.0
mu.inputs[7].default_value = (*tint, 1.0)
E = N['v94_var_ramp'].color_ramp.elements
E[0].color = (0.96, 0.96, 0.96, 1.0); E[1].color = (1.04, 1.04, 1.04, 1.0)
r = N['v94_rough']; r.inputs['To Min'].default_value = 0.62; r.inputs['To Max'].default_value = 0.85
m['v96'] = 'גזית: אלבדו ליניארי כ-(0.60,0.54,0.45), פחות רווי וחם; שונות ±0.04 נייטרלית; חספוס 0.62–0.85 (מראה בלבד; פיגמה T14)'
log.append('limestone_ashlar tint %s -> %s; variation ramp -> 0.96..1.04 neutral; roughness 0.60-0.88 -> 0.62-0.85' % (tuple(round(c, 3) for c in old), tint))

# ---------- 2. זהב ההיכל ----------
FLOOR = 22.0
def zahav(mn):
    m = bpy.data.materials[mn]; N = m.node_tree.nodes; L = m.node_tree.links
    pb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    br = N['v94_luchot']; uv = N['v94_kir_uv']; rr = N['v94_rough']; gv = N['v94_luach_gavan']; geo = N['Geometry']
    # היסט חספוס לכל לוח
    b2 = N.new('ShaderNodeTexBrick'); b2.name = 'v96_luach_rough'
    for k in ('offset', 'squash', 'offset_frequency', 'squash_frequency'): setattr(b2, k, getattr(br, k))
    for k in ('Scale', 'Mortar Size', 'Mortar Smooth', 'Bias', 'Brick Width', 'Row Height'): b2.inputs[k].default_value = br.inputs[k].default_value
    b2.inputs['Color1'].default_value = (0.44, 0.44, 0.44, 1); b2.inputs['Color2'].default_value = (0.56, 0.56, 0.56, 1)
    b2.inputs['Mortar'].default_value = (0.5, 0.5, 0.5, 1)
    L.new(uv.outputs['Vector'], b2.inputs['Vector'])
    s2 = N.new('ShaderNodeSeparateColor'); L.new(b2.outputs['Color'], s2.inputs['Color'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.name = 'v96_rough_ofs'; ad.use_clamp = True
    L.new(rr.outputs['Result'], ad.inputs[0])
    sb = N.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'; L.new(s2.outputs['Red'], sb.inputs[0]); sb.inputs[1].default_value = 0.5
    L.new(sb.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], pb.inputs['Roughness'])
    # ריקוע
    N['v94_rikua_bump'].inputs['Strength'].default_value = 0.08
    # הכהיה: תפרים ותחתית
    sm = N.new('ShaderNodeMath'); sm.operation = 'MULTIPLY_ADD'; L.new(br.outputs['Fac'], sm.inputs[0])
    sm.inputs[1].default_value = -0.18; sm.inputs[2].default_value = 1.0          # בתפר (Fac=1) – 0.82
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs['Vector'])
    zb = N.new('ShaderNodeMapRange'); zb.name = 'v96_tachtit'; zb.interpolation_type = 'SMOOTHSTEP'; zb.clamp = True
    zb.inputs['From Min'].default_value = FLOOR; zb.inputs['From Max'].default_value = FLOOR + 0.6
    zb.inputs['To Min'].default_value = 0.82; zb.inputs['To Max'].default_value = 1.0
    L.new(sep.outputs['Z'], zb.inputs['Value'])
    dm = N.new('ShaderNodeMath'); dm.operation = 'MULTIPLY'; L.new(sm.outputs[0], dm.inputs[0]); L.new(zb.outputs['Result'], dm.inputs[1])
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.name = 'v96_hachaya'; dk.inputs['Factor'].default_value = 1.0
    out = pb.inputs['Base Color'].links[0]; assert out.from_node == gv
    L.remove(out); L.new(gv.outputs[2], dk.inputs[6]); L.new(dm.outputs[0], dk.inputs[7]); L.new(dk.outputs[2], pb.inputs['Base Color'])
    m['v96'] = 'זהב: היסט חספוס ±0.06 לכל לוח, ריקוע 0.08, הכהיה 18% בתפרים ובתחתית (0.6 אמה); הגוון של v94 נשאר (מראה בלבד; פיגמה T13)'
    log.append('%s: per-plate roughness +-0.06, hammer bump 0.05->0.08, seams and bottom 0.6 amah darkened 18%%; base colour kept' % mn)
zahav('gold_kotel_heichal_v82'); zahav('gold_cladding')

# ---------- 3. הסורג – עץ ----------
m = bpy.data.materials['soreg_plain']; N = m.node_tree.nodes; L = m.node_tree.links
assert [o.name for o in bpy.data.objects if any(s.material == m for s in o.material_slots)] == ['soreg__m_ffffff_0.00_0.90_tex']
pb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
for l in list(pb.inputs['Base Color'].links) + list(pb.inputs['Roughness'].links): L.remove(l)
for l in [l for l in L if l.from_node == N['herod_bump']]: L.remove(l)
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v96_etz_noise'; nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 4.0
mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 1.0, 12.0)   # סיבים לאורך
L.new(N['Geometry'].outputs['Position'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], nz.inputs['Vector'])
cr = N.new('ShaderNodeValToRGB'); cr.name = 'v96_etz_ramp'; E = cr.color_ramp.elements
E[0].position = 0.35; E[0].color = (0.16, 0.115, 0.08, 1); E[1].position = 0.65; E[1].color = (0.20, 0.145, 0.10, 1)
L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], pb.inputs['Base Color'])
pb.inputs['Roughness'].default_value = 0.8; pb.inputs['Base Color'].default_value = (0.18, 0.13, 0.09, 1)
m['v96'] = 'סורג עץ (0.18,0.13,0.09) בשונות קלה, חספוס 0.8 (מראה בלבד; פיגמה T12; מידות ב,ג – הגובה לא נגע)'
log.append('soreg_plain: stone -> wood (0.18,0.13,0.09) +- slight grain variation, roughness 0.8, herodian bump unlinked')

sc['model_version'] = 'v96'
sc['v96_note'] = ('limestone_ashlar less warm (linear albedo ~0.60/0.54/0.45), neutral +-0.04 variation, roughness 0.62-0.85; heichal gold '
                  'per-plate roughness +-0.06, hammer bump 0.08, seams/bottom darkened 18%; soreg wood. Look only (Figma T12-T14).')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('\n'.join(log)); print('saved v96')
