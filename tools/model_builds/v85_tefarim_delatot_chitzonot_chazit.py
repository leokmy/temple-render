# v85 – סוכן א, סבב תחנה 12, 13.12.2026. שינויי חומר בלבד (ועוד שכבת UV אחת לשתי הדלתות החיצונות); שום מידה, מקום, רשת או שם של עצם לא שונו.
# שימוש: python3 -I tools/model_builds/v85_tefarim_delatot_chitzonot_chazit.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# T-1459 (אושר בידי הבודק ההלכתי, תחנה 11 – "אין מניעה הלכתית", בתנאי שנשאר זהב ובלי מסמרות/עיטור): הדלתות החיצונות של ההיכל
#   (heichal_door_out_N/S) היו בחומר gold החלק ונקראו בשמש כלוח אחד. חומר נפרד gold_delet_chitzon_v85 – עותק של gold (אותו צבע בסיס,
#   אותה מתכתיות, אותו חספוס) ועליו תפרי לוחות דקים ב-bump בלבד: רשת ישרה של לוחות 2.5×2.5 אמות (שני לוחות לרוחב הכנף, שמונה לגובהה),
#   תפר כ-0.04 אמה. בלי רקוע, בלי מסמרות, בלי עיטור. הרשת ממופה בשכבת UV (luchot_v85: u = המרחק מן הציר לאורך הכנף, v = הגובה), כדי
#   שהתפרים ינועו עם הכנף כשהיא נסגרת בשוט (doors) ולא "ישחו" עליה. מראה בלבד – בלי מקור (גודל הלוח אינו ב-measures.json).
#   מקור לזהב: מידות ד,א ("שכל הבית טוח בזהב חוץ מאחר הדלתות"; יכין שם: "שהדלתות של זהב היו"); ארבע הדלתות – רמב"ם בית הבחירה ד,ז.
# T-1494 (המנהל, תחנה 11): ציפוי הזהב של חזית האולם (gold_ulam_chazit_v79 – זו החזית שנראית ב-K68b_axis) נקרא ממרחק גוש חלק אחד:
#   התפר של v80 (0.02 אמה, bump חלש) קטן מפיקסל במרחק 70 אמה. כאן: תפר 0.004 → 0.008 (0.04 אמה), bump 0.22 → 0.35, ובעיקר הבדל עדין
#   בין לוח ללוח – כל לוח מקבל ערך אקראי קבוע שמכהה את צבע הבסיס עד 10% (אותו גוון זהב, מתכתיות 1.0) ומזיז את החספוס ±0.04, והתפר
#   עצמו כהה ב-30%. הרשת נשארת ישרה (בלי הסטה – ציפוי, לא נדבכים; T-1270) ולוח של 5 אמות. מראה בלבד – בלי מקור.
#   מקור לציפוי: מידות ד,א; כלל הפרויקט "ציפוי הזהב בחזית האולם נשאר".
# מוכנות ל-VR: לא נוספו פוליגונים ולא מרקמי תמונה (הכול צמתים פרוצדורליים; בייצוא GLB נשאר זהב אחיד כמו ב-v78/v79). נוספה שכבת UV
#   אחת (luchot_v85) על שתי הדלתות החיצונות (6 פוליגונים כל אחת).
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v85': print('already v85'); sys.exit(0)
assert sc.get('model_version') == 'v84', sc.get('model_version')

# ---------- T-1459 ----------
g = D.materials['gold'].copy(); g.name = 'gold_delet_chitzon_v85'
nt = g.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
uv = N.new('ShaderNodeUVMap'); uv.name = 'v85_uv'; uv.uv_map = 'luchot_v85'
br = N.new('ShaderNodeTexBrick'); br.name = 'v85_luchot'
br.offset = 0.0; br.offset_frequency = 2; br.squash = 1.0; br.squash_frequency = 2
br.inputs['Scale'].default_value = 0.4; br.inputs['Mortar Size'].default_value = 0.016; br.inputs['Mortar Smooth'].default_value = 0.0
br.inputs['Bias'].default_value = 0.0; br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0
inv = N.new('ShaderNodeMath'); inv.name = 'v85_inv'; inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
bu = N.new('ShaderNodeBump'); bu.name = 'v85_tefer_bump'; bu.inputs['Strength'].default_value = 0.9; bu.inputs['Distance'].default_value = 0.03
L.new(uv.outputs['UV'], br.inputs['Vector']); L.new(br.outputs['Factor'], inv.inputs[1]); L.new(inv.outputs['Value'], bu.inputs['Height'])
assert not p.inputs['Normal'].is_linked and not p.inputs['Base Color'].is_linked
L.new(bu.outputs['Normal'], p.inputs['Normal'])
g['T1459'] = 'v85: הדלתות החיצונות של ההיכל – תפרי לוחות דקים (2.5 אמות, מידת מראה בלי מקור) ב-bump בלבד, בלי רקוע/מסמרות/עיטור; הזהב כ-gold; מידות ד,א; רמב"ם בית הבחירה ד,ז'
for nm in ('heichal_door_out_N', 'heichal_door_out_S'):
    o = D.objects[nm]; me = o.data
    assert [s.material.name for s in o.material_slots] == ['gold'], nm
    assert me.users == 1, (nm, me.users)
    lay = me.uv_layers.get('luchot_v85') or me.uv_layers.new(name='luchot_v85')
    mw = o.matrix_world
    for lp in me.loops:
        w = mw @ me.vertices[lp.vertex_index].co
        lay.data[lp.index].uv = (w.x + 131.0, w.z - 22.0)      # הכנף פתוחה במודל: שוכבת לאורך x (‎-131..‎-126), גובה 22..42
    o.material_slots[0].material = g
    o['v85'] = 'T-1459: gold_delet_chitzon_v85 – plate seams (bump only, UV luchot_v85); look only, no source'
    print(nm, 'polys', len(me.polygons), 'uv layers', [u.name for u in me.uv_layers])

# ---------- T-1494 ----------
m = D.materials['gold_ulam_chazit_v79']; nt = m.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
br = N['v79_luchot']; tb = N['v79_tefer_bump']
print('ulam: mortar was', br.inputs['Mortar Size'].default_value, 'bump', tb.inputs['Strength'].default_value, 'offset', br.offset)
assert br.offset == 0.0
br.inputs['Mortar Size'].default_value = 0.008; tb.inputs['Strength'].default_value = 0.35
br.inputs['Bias'].default_value = 0.0
br.inputs['Color1'].default_value = (1.0, 1.0, 1.0, 1.0); br.inputs['Color2'].default_value = (0.90, 0.90, 0.90, 1.0)
br.inputs['Mortar'].default_value = (0.70, 0.70, 0.70, 1.0)
base = tuple(p.inputs['Base Color'].default_value); assert not p.inputs['Base Color'].is_linked
rgb = N.new('ShaderNodeRGB'); rgb.name = 'v85_zahav_basis'; rgb.outputs[0].default_value = base
mx = N.new('ShaderNodeMix'); mx.name = 'v85_luach_gavan'; mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
mx.inputs['Factor'].default_value = 1.0
L.new(rgb.outputs[0], mx.inputs['A']); L.new(br.outputs['Color'], mx.inputs['B']); L.new(mx.outputs['Result'], p.inputs['Base Color'])
rl = p.inputs['Roughness'].links[0]; src = rl.from_socket
sep = N.new('ShaderNodeSeparateColor'); sep.name = 'v85_luach_erech'
ma = N.new('ShaderNodeMath'); ma.name = 'v85_luach_chispus'; ma.operation = 'MULTIPLY_ADD'      # (ערך הלוח) * -0.8 + 0.76 → ‎-0.04..+0.04 (בתפר +0.20)
ma.inputs[1].default_value = -0.8; ma.inputs[2].default_value = 0.76
ad = N.new('ShaderNodeMath'); ad.name = 'v85_chispus_sach'; ad.operation = 'ADD'; ad.use_clamp = True
L.new(br.outputs['Color'], sep.inputs[0]); L.new(sep.outputs[0], ma.inputs[0])
L.remove(rl); L.new(src, ad.inputs[0]); L.new(ma.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], p.inputs['Roughness'])
m['T1494'] = 'v85: תפר 0.04 אמה, bump 0.35, והבדל עדין בין לוח ללוח (צבע הבסיס עד ‎-10%, חספוס ±0.04) – שהציפוי ייקרא לוחות גם ממרחק; אותו גוון זהב, מתכתיות 1.0; מראה בלבד, בלי מקור; מידות ד,א'

sc['model_version'] = 'v85'
sc['v85_note'] = ('T-1459 outer heichal doors: gold_delet_chitzon_v85 (copy of gold + thin plate seams by bump only, UV luchot_v85; no rivets, no ornament). '
                  'T-1494 ulam facade cladding gold_ulam_chazit_v79: wider seam, subtle per-plate tone/roughness variation. Look only; no measure changed (Middot 4:1).')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v85')
