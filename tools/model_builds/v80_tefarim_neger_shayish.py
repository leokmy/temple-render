# v80 – סוכן א, סבב תחנה 6, 12.12.2026. שינויי חומר בלבד; שום מידה, מקום, רשת או שם עצם לא שונו.
# שימוש: python3 -I tools/model_builds/v80_tefarim_neger_shayish.py C:/.../model.blend   (שומר את הקובץ במקומו)
# T-1270: תפרי הלוחות ב-gold_ulam_chazit_v79 נקראו ממרחק כנדבכי אבן. הסיבה: מרקם הלבנים בהסטת חצי לוח בין שורה לשורה
#         (כמו בנייה) ותפר עמוק. תיקון: בלי הסטה (רשת לוחות ישרה), תפר דק יותר (0.008 → 0.004) ו-bump חלש (0.8 → 0.22, עומק 0.05 → 0.02).
#         bump בלבד; גודל הלוח (5 אמות) מידת מראה בלי מקור – לא ב-measures.json. מקור לציפוי: מידות ד,א; כלל הפרויקט "ציפוי הזהב בחזית האולם נשאר".
# T-1240: עורקי השיש "אחר הדלתות" (bayit_marble_achar_hadlatot_v78) בלטו ככתמים: גוון העורק 0.60 → 0.80 ומשקל מרקם השיש 0.14 → 0.07.
#         מקור: מידות ד,א ("חוץ מאחר הדלתות"). החומר נשאר שיש לבן לא מצופה.
# T-1239: בריח הנגר (neger_v75) נראה ורדרד ושטוח בחומר bronze הכללי. חומר נפרד neger_nechoshet_v80 – עותק של bronze בגוון נחושת כהה,
#         מתכתי מלא, חספוס בינוני ורקוע עדין ב-bump. המשנה (תמיד ג,ז: "העביר את הנגר") אינה מפרשת את חומר הנגר – החומר מידת מראה, לא הלכה.
import bpy, sys

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v80': print('already v80'); sys.exit(0)
assert sc.get('model_version') == 'v79', sc.get('model_version')

# ---------- T-1270 ----------
g = D.materials['gold_ulam_chazit_v79']; N = g.node_tree.nodes
br = N['v79_luchot']; print('luchot offset was', br.offset, 'mortar', br.inputs['Mortar Size'].default_value)
br.offset = 0.0; br.inputs['Mortar Size'].default_value = 0.004
N['v79_tefer_bump'].inputs['Strength'].default_value = 0.22; N['v79_tefer_bump'].inputs['Distance'].default_value = 0.02
g['T1270'] = 'v80: רשת לוחות בלי הסטה, תפר דק ו-bump חלש – ציפוי ולא נדבכים; מידות ד,א'

# ---------- T-1240 ----------
m = D.materials['bayit_marble_achar_hadlatot_v78']; N = m.node_tree.nodes
e = N['Color Ramp'].color_ramp.elements[0]; print('vein was', tuple(e.color)); e.color = (0.80, 0.795, 0.775, 1.0)
fx = [i for i in N['Mix.001'].inputs if i.name == 'Factor' and i.type == 'VALUE'][0]; print('mix was', fx.default_value); fx.default_value = 0.07
m['T1240'] = 'v80: עורקים עדינים יותר (גוון 0.80, משקל המרקם 0.07); מידות ד,א'

# ---------- T-1239 ----------
ng = D.objects['neger_v75']
assert [s.material.name for s in ng.material_slots] == ['bronze'], [s.material.name for s in ng.material_slots]
b = D.materials['bronze'].copy(); b.name = 'neger_nechoshet_v80'
nt = b.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
for nm in ('Base Color', 'Roughness'):
    for l in list(p.inputs[nm].links): L.remove(l)
p.inputs['Base Color'].default_value = (0.36, 0.20, 0.075, 1.0); p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = 0.38
geo = N.get('Geometry') or N.new('ShaderNodeNewGeometry')
no = N.new('ShaderNodeTexNoise'); no.name = 'v80_rikua'; no.inputs['Scale'].default_value = 6.0; no.inputs['Detail'].default_value = 3.0
bu = N.new('ShaderNodeBump'); bu.name = 'v80_rikua_bump'; bu.inputs['Strength'].default_value = 0.35; bu.inputs['Distance'].default_value = 0.02
L.new(geo.outputs['Position'], no.inputs['Vector']); L.new(no.outputs['Factor'], bu.inputs['Height'])
for l in list(p.inputs['Normal'].links): L.remove(l)
L.new(bu.outputs['Normal'], p.inputs['Normal'])
ng.material_slots[0].material = b
b['T1239'] = 'v80: נחושת כהה מרוקעת לבריח הנגר; חומר מידת מראה (תמיד ג,ז אינה מפרשת את החומר)'

sc['model_version'] = 'v80'
sc['v80_note'] = ('T-1270 ulam cladding seams: straight plate grid, thin weak-bump seams (Middot 4:1). '
                  'T-1240 marble behind the doors: subtler veins (Middot 4:1). '
                  'T-1239 neger bolt: own dark hammered copper material neger_nechoshet_v80 (appearance only; Tamid 3:7). '
                  'Materials only; no measure, mesh, location or object name changed')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v80')
