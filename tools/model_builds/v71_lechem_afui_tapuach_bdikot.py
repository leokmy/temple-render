# v71 – מרקם לחם הפנים אפוי (T-931), התפוח כערמה בינונית מסומנת (T-940), ובדיקות לחם הפנים/הגפן/השרשרות (T-947, T-951).
# סוכן א, לילה מד, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v71_lechem_afui_tapuach_bdikot.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-931 (מנחות יא,א–ב – לישתן ועריכתן בחוץ ואפייתן בפנים; אסתטי בלבד, אין שינוי מידה):
#   החומר lechem_hapanim הוחלף בחומר "אפוי": קרום חום-זהוב (שלוש דרגות גוון ברעש בשני קני מידה), חלקים חשופים כהים יותר
#   והחלקים המוסתרים (פנים התיבה, בין החלות) בהירים יותר – לפי Ambient Occlusion; נקבוביות (Voronoi) ורעש בבליטה;
#   SSS קל (0.06) כבצק אפוי. בפריימי v70 הלחם נראה בצבע שמנת – ראה work/f43/V70_lechem_hapanim_karov.jpg.
#   החומר הקודם נשמר כ-archv71_lechem_hapanim_mat (fake user).
# T-940 (תמיד ב,ב "ותפוח היה באמצע המזבח, פעמים עליו כשלש מאות כור"; חולין צ,ב – "גוזמא"; רמב"ם תמידין ומוספין ב,יג):
#   התפוח במודל – ערמה בינונית של יום חול (בסיס 4.4×4.4, רום 0.9 אמה) – לא שונה; נרשמה כהנחת מודל על העצם (model_assumption)
#   ונבדקת ב-measure_guard (רום ≤ 1.5 אמה; ראשי הגזרים נוגעים בו – בדיקה קיימת מסבב 20, תמיד ב,ד).
# T-947 (רמב"ם בית הבחירה ג,טו; מנחות צד,ב; צז,א): בדיקה ב-measure_guard – החלה התחתונה על השולחן עצמו, בסיס הסניפין
#   ברצפת ההיכל (כבסיס השולחן), והסניפין אינם נשענים על השולחן. במודל v70 – כך (lechem_snifin z 22.0 = רגלי השולחן).
#   שוט השבת (הקנים לאורך השולחן, ה,יא) – T-930, לא בסבב זה.
# T-951 (מידות ג,ח – "גפן של זהב היתה עומדת על פתחו של היכל, ומדלה על גבי כלונסות"; לילה מז, סוכן ג: אין לה מקבילה
#   בספר היד – נבדקו כל ספרי הרמב"ם שב-data/texts, ואין בהם גפן הזהב ושרשרות האולם; המקור היחיד – המשנה):
#   נבדק: הגפן של זהב על גבי הכלונסות מעל פתח ההיכל קיימת (gefen__m_e0a82a_0.90_0.24_ + gefen_v59_*, T-647, v58–v59),
#   וארבע שרשרות הזהב בתקרת האולם קיימות (shalshelot_zahav_v68_1..4, v68). לא חסר – לא נוסף דבר; נוספה בדיקה ב-measure_guard
#   ותגית model_assumption על הגפן (מקומה ומידותיה – הנחת מודל, אין מידה במקור).
import bpy, sys

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v71': print('already v71'); sys.exit(0)
assert sc.get('model_version') == 'v70', sc.get('model_version')

# ================= T-931: לחם אפוי =================
old = D.materials['lechem_hapanim']
keep = old.copy(); keep.name = 'archv71_lechem_hapanim_mat'; keep.use_fake_user = True
m = old; nt = m.node_tree; N = nt.nodes; L = nt.links
for n in list(N): N.remove(n)
out = N.new('ShaderNodeOutputMaterial'); out.location = (900, 0)
bs = N.new('ShaderNodeBsdfPrincipled'); bs.location = (600, 0)
tc = N.new('ShaderNodeTexCoord'); tc.location = (-900, 0)
# כתמי אפייה – רעש גס (כ-6 ס"מ) ורעש דק
n1 = N.new('ShaderNodeTexNoise'); n1.name = 'v71_bake_coarse'; n1.location = (-600, 200)
n1.inputs['Scale'].default_value = 9.0; n1.inputs['Detail'].default_value = 6.0; n1.inputs['Roughness'].default_value = 0.6
n2 = N.new('ShaderNodeTexNoise'); n2.name = 'v71_bake_fine'; n2.location = (-600, -50)
n2.inputs['Scale'].default_value = 70.0; n2.inputs['Detail'].default_value = 4.0
mix = N.new('ShaderNodeMix'); mix.data_type = 'FLOAT'; mix.location = (-350, 150)
mix.inputs['Factor'].default_value = 0.3
L.new(tc.outputs['Object'], n1.inputs['Vector']); L.new(tc.outputs['Object'], n2.inputs['Vector'])
L.new(n1.outputs['Fac'], mix.inputs['A']); L.new(n2.outputs['Fac'], mix.inputs['B'])
ramp = N.new('ShaderNodeValToRGB'); ramp.location = (-150, 200)
cr = ramp.color_ramp; cr.interpolation = 'EASE'
cr.elements[0].position = 0.30; cr.elements[0].color = (0.075, 0.028, 0.008, 1)     # קרום כהה (שולי אפייה)
cr.elements[1].position = 0.72; cr.elements[1].color = (0.36, 0.17, 0.05, 1)      # זהוב בהיר
e = cr.elements.new(0.50); e.color = (0.18, 0.075, 0.02, 1)                       # חום-זהוב
L.new(mix.outputs['Result'], ramp.inputs['Fac'])
# Ambient Occlusion: פנים התיבה ובין החלות – פחות שחום (פנים בהיר)
ao = N.new('ShaderNodeAmbientOcclusion'); ao.location = (-150, -150); ao.samples = 8; ao.inputs['Distance'].default_value = 0.12
inner = (0.46, 0.29, 0.12, 1)
mx2 = N.new('ShaderNodeMix'); mx2.data_type = 'RGBA'; mx2.location = (250, 150)
inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.location = (50, -150); inv.inputs[0].default_value = 1.0
L.new(ao.outputs['AO'], inv.inputs[1])
clamp = N.new('ShaderNodeMath'); clamp.operation = 'MULTIPLY'; clamp.use_clamp = True; clamp.location = (150, -150)
clamp.inputs[1].default_value = 0.7
L.new(inv.outputs[0], clamp.inputs[0]); L.new(clamp.outputs[0], mx2.inputs['Factor'])
L.new(ramp.outputs['Color'], mx2.inputs['A']); mx2.inputs['B'].default_value = inner
L.new(mx2.outputs['Result'], bs.inputs['Base Color'])
# נקבוביות ובליטה
vor = N.new('ShaderNodeTexVoronoi'); vor.location = (-600, -300); vor.feature = 'F1'; vor.inputs['Scale'].default_value = 220.0
L.new(tc.outputs['Object'], vor.inputs['Vector'])
pr = N.new('ShaderNodeMapRange'); pr.location = (-350, -300)
pr.inputs['From Min'].default_value = 0.0; pr.inputs['From Max'].default_value = 0.18
pr.inputs['To Min'].default_value = 0.0; pr.inputs['To Max'].default_value = 1.0
L.new(vor.outputs['Distance'], pr.inputs['Value'])
hb = N.new('ShaderNodeMath'); hb.operation = 'MULTIPLY_ADD'; hb.location = (-150, -350)
L.new(n1.outputs['Fac'], hb.inputs[0]); hb.inputs[1].default_value = 0.6; L.new(pr.outputs['Result'], hb.inputs[2])
bump = N.new('ShaderNodeBump'); bump.location = (350, -250)
bump.inputs['Strength'].default_value = 0.35; bump.inputs['Distance'].default_value = 0.004
L.new(hb.outputs[0], bump.inputs['Height']); L.new(bump.outputs['Normal'], bs.inputs['Normal'])
# חספוס, SSS קל, ברק קלוש של קרום
rr = N.new('ShaderNodeMapRange'); rr.location = (250, -450)
rr.inputs['To Min'].default_value = 0.62; rr.inputs['To Max'].default_value = 0.85
L.new(n2.outputs['Fac'], rr.inputs['Value']); L.new(rr.outputs['Result'], bs.inputs['Roughness'])
bs.inputs['Subsurface Weight'].default_value = 0.06
bs.inputs['Subsurface Radius'].default_value = (0.6, 0.35, 0.18)
bs.inputs['Subsurface Scale'].default_value = 0.01
bs.inputs['Sheen Weight'].default_value = 0.15
bs.inputs['Sheen Tint'].default_value = (0.9, 0.7, 0.45, 1)
L.new(bs.outputs['BSDF'], out.inputs['Surface'])
m['T'] = 'T-931'; m['version'] = 'v71'
m['design'] = ('v71 (T-931): קרום אפוי חום-זהוב (3 גוונים, רעש גס+דק), חשוף כהה ופנים בהיר (AO), נקבוביות Voronoi, SSS 0.06 – '
               'אסתטי בלבד; מנחות יא,א–ב (אפייתן בפנים). הקודם: archv71_lechem_hapanim_mat')
print('T-931 bread material rebuilt')

# ================= T-940: התפוח =================
tp = D.objects['tapuach_ash_mound']
tp['source'] = 'תמיד ב,ב "ותפוח היה באמצע המזבח"; ב,ד (ראשי הגזרין נוגעים בתפוח); רמב"ם תמידין ומוספין ב,יג; חולין צ,ב – "שלש מאות כור" גוזמא'
tp['model_assumption'] = ('ערמה בינונית של יום חול: בסיס 4.4×4.4 אמות, רום 0.9 אמה – הנחת מודל (אין מידה במקור); '
                          'לא "שלש מאות כור" (גוזמא, חולין צ,ב). M073')
tp['measure_id'] = 'M073'; tp['T940'] = 'v71: נבדק – ערמה בינונית, ראשי הגזרים נוגעים בו (measure_guard סבב 20)'
print('T-940 tapuach annotated')

# ================= T-951: הגפן והשרשרות – תיוג =================
g = D.objects['gefen__m_e0a82a_0.90_0.24_']
g['source'] = 'מידות ג,ח "וגפן של זהב היתה עומדת על פתחו של היכל ומדלה על גבי כלונסות"'
g['model_assumption'] = 'מקום (מעל פתח ההיכל, x ‎-125..‎-117, z 42–47) וגודל – הנחת מודל, אין מידה במקור'
g['T951'] = 'v71: נבדק – קיימת (v58–v59, T-647) על גבי הכלונסות; לא נוסף דבר'
for i in range(1, 5):
    D.objects['shalshelot_zahav_v68_%d' % i]['T951'] = 'v71: נבדק – קיימות ארבע (v68)'
print('T-951 gefen/shalshelot verified & tagged')

# ================= T-947: תיוג הסניפין =================
D.objects['lechem_snifin']['T947'] = 'v71: בסיס הסניפין ברצפת ההיכל (z 22.0, כבסיס השולחן) – עומדים בקרקע (מנחות צז,א)'

sc['model_version'] = 'v71'
sc['v71_note'] = ('T-931 lechem_hapanim baked crust material (AO inner, voronoi pores, SSS 0.06); T-940 tapuach tagged model_assumption '
                  '(medium heap 4.4x4.4x0.9, M073); T-951 gefen+shalshelot verified (no change); T-947 snifin on floor verified; '
                  'old bread material archv71_lechem_hapanim_mat')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v71')
