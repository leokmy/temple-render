# v119 – סבב הענן, 16.12.2026 14:50. מראה בלבד; שום מידה ושום גאומטריה לא שונו. רק החומר zayit_alva_v97 (צמרות הזית).
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v119_zayit_kav_mitar.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 11 (המשך v117/v118), נראה ב-TP20h (ריצה 49788157481): קו המתאר של כל צמרת הוא כיפה עגולה וחלקה ("ברוקולי"),
#   כי החורים של v117 (קנה 0.75, כ-1.3 אמה) קטנים מכדי לשבור את הקו. צמרת זית בוגר נקראת מרחוק כקו מתאר משונן,
#   עם "אונות" של אשכולות ורווחים גדולים ביניהן.
#   התיקון א': מסכת אונות בקנה גדול (Noise 0.22 על קואורדינטות העצם – אונות של כ-4.5 אמות) בטבעת השוליים הרחבה
#   (Facing 0.30–0.70 → סף 0–0.85, על רעש מנורמל 0.38–0.62 → 0–1). במקום שהרעש הגדול נמוך מן הסף – אונה שלמה נחתכת. נכפל במסכת v118
#   (פאה אחורית שקופה בקרני מצלמה), כך שהחתך נפתח באמת אל מה שמאחור. אותה מסכה גם בצל.
# ממצא 25 (שארית, TP20h): שברים כהים מעטים – פאות קדמיות של גוש שכן בתוך האשכול, בצל עמוק.
#   התיקון ב': עלי זית דקים ומעבירים אור; 18% Translucent בצבע העלווה (מעט בהיר יותר). בשמש כמעט אין שינוי;
#   בצד הצל העלים מוארים מעט מאחור, ולא שחורים.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v119': print('already v119'); sys.exit(0)
assert sc.get('model_version') == 'v118', sc.get('model_version')
m = bpy.data.materials['zayit_alva_v97']; nt = m.node_tree; N = nt.nodes; L = nt.links
bsdf = N['Principled BSDF']; tc = N['Texture Coordinate']; out = N['Material Output']
prev = N['v118_alpha']; lw = N['v117_facing']
assert bsdf.inputs['Alpha'].links[0].from_node == prev

# --- א': אונות בקו המתאר ---
mr = N.new('ShaderNodeMapRange'); mr.name = 'v119_taba_rechava'
mr.inputs['From Min'].default_value = 0.30; mr.inputs['From Max'].default_value = 0.70
mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 0.85
L.new(lw.outputs['Facing'], mr.inputs['Value'])
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v119_onot'
nz.inputs['Scale'].default_value = 0.22; nz.inputs['Detail'].default_value = 2.0; nz.inputs['Roughness'].default_value = 0.5
L.new(tc.outputs['Object'], nz.inputs['Vector'])
# Fac של Noise צר (כ-0.38–0.62); נרמול ל-0..1 כדי שהסף ייתן חיתוך של ממש
nn = N.new('ShaderNodeMapRange'); nn.name = 'v119_onot_norm'
nn.inputs['From Min'].default_value = 0.38; nn.inputs['From Max'].default_value = 0.62
L.new(nz.outputs['Fac'], nn.inputs['Value'])
gt = N.new('ShaderNodeMath'); gt.name = 'v119_ona'; gt.operation = 'GREATER_THAN'
L.new(nn.outputs['Result'], gt.inputs[0]); L.new(mr.outputs['Result'], gt.inputs[1])
fin = N.new('ShaderNodeMath'); fin.name = 'v119_alpha'; fin.operation = 'MULTIPLY'
L.new(prev.outputs['Value'], fin.inputs[0]); L.new(gt.outputs['Value'], fin.inputs[1])

# --- ב': העברת אור בעלים ---
# האלפא עוברת ל-Mix Shader עם Transparent, כדי שגם החלק השקוף-למחצה (Translucent) ייחתך בחורים.
bsdf.inputs['Alpha'].default_value = 1.0
L.remove(bsdf.inputs['Alpha'].links[0])
col_link = bsdf.inputs['Base Color'].links[0]
tr = N.new('ShaderNodeBsdfTranslucent'); tr.name = 'v119_translucent'
hsv = N.new('ShaderNodeHueSaturation'); hsv.name = 'v119_translucent_tzeva'
hsv.inputs['Value'].default_value = 1.35; hsv.inputs['Saturation'].default_value = 1.1
L.new(col_link.from_socket, hsv.inputs['Color']); L.new(hsv.outputs['Color'], tr.inputs['Color'])
mx = N.new('ShaderNodeMixShader'); mx.name = 'v119_mix_translucent'; mx.inputs['Fac'].default_value = 0.18
L.new(bsdf.outputs['BSDF'], mx.inputs[1]); L.new(tr.outputs['BSDF'], mx.inputs[2])
tp = N.new('ShaderNodeBsdfTransparent'); tp.name = 'v119_transparent'
ma = N.new('ShaderNodeMixShader'); ma.name = 'v119_mix_alpha'
L.new(fin.outputs['Value'], ma.inputs['Fac'])
L.new(tp.outputs['BSDF'], ma.inputs[1]); L.new(mx.outputs['Shader'], ma.inputs[2])
L.new(ma.outputs['Shader'], out.inputs['Surface'])

sc['model_version'] = 'v119'
bpy.ops.wm.save_mainfile(filepath=f)
print('v119 ok')
