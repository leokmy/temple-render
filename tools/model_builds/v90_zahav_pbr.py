# v90 – סוכן המודל, סבב תחנה 15.12.2026 18:55 (תחנת Windows). מראה בלבד: רק ערכי חומר (צבע, מתכתיות, חספוס, הבדל בין לוחות).
#   שום רשת, מידה, מקום או עצם לא שונו.
# שימוש: python -X utf8 -I tools/model_builds/v90_zahav_pbr.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# ממצא 2 (station_state; פנורמות TP04, TP07 ו-TP10b): הזהב נראה שטוח וכתום, כמו צבע ולא כמו מתכת.
#   הסיבה: צבעי הבסיס של חומרי הזהב כתומים וכהים – בחזית האולם (0.64,0.32,0.022) כפול צבע הלוח, ובשאר (0.80,0.52,0.16) –
#   ואילו F0 של זהב אמיתי ב-sRGB לינארי הוא בערך (1.00,0.77,0.34). בנוסף Metallic 0.9 (מתכת אמיתית 1.0), והחספוס
#   בחזית 0.30–0.48, ולכן ההשתקפות מרוחה. בחזית גם כמעט אין הבדל בין לוח ללוח (0.95–1.0), אף שהיא עשויה לוחות
#   מרוקעים ("ציפוי זהב", מידות ד,א; ראו T02 בפיגמה: לוחות עם תפרים ווריאציית ברק).
#   התיקון (בכל חומרי הזהב חוץ מצבע חזית האולם, הנעול – ראו סעיף 2): צבע בסיס קרוב ל-F0 של זהב, עם גוון מעט חם, כי זהב בן מאות שנים אינו מראה חדשה; Metallic 1.0; חספוס מתון יותר
#   (לא מראה, כדי שלא יישרף בשמש של בוקר).
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v90': print('already v90'); sys.exit(0)
assert sc.get('model_version') == 'v89', sc.get('model_version')

GOLD = (0.94, 0.70, 0.30, 1.0)          # זהב מעט חם (F0 של זהב טהור כ-1.00,0.77,0.34)
GOLD_WALL = (0.90, 0.66, 0.28, 1.0)     # כותלי ההיכל מבפנים – מעט עמום יותר (באור הנרות, בלי "אולם מראות")
log = []

def P(mn):
    m = bpy.data.materials[mn]
    return m, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

def set_rough_range(m, lo, hi, name='Map Range'):
    mr = m.node_tree.nodes[name]; assert mr.type == 'MAP_RANGE'
    old = (round(mr.inputs['To Min'].default_value, 2), round(mr.inputs['To Max'].default_value, 2))
    mr.inputs['To Min'].default_value = lo; mr.inputs['To Max'].default_value = hi
    log.append('%s rough %s -> (%.2f, %.2f)' % (m.name, old, lo, hi))

def set_bc(p, m, c):
    bc = p.inputs['Base Color']; assert not bc.is_linked, m.name
    log.append('%s bc %s -> %s' % (m.name, tuple(round(x, 2) for x in bc.default_value[:3]), c[:3])); bc.default_value = c

def set_met(p, m):
    mt = p.inputs['Metallic']; assert not mt.is_linked
    if mt.default_value != 1.0: log.append('%s metallic %.2f -> 1' % (m.name, mt.default_value)); mt.default_value = 1.0

# 1. החומר "gold" (66 עצמים: המנורה, השולחן, מזבח הזהב, הבזיכים, הכלים וכו')
m, p = P('gold'); set_bc(p, m, GOLD); set_met(p, m); set_rough_range(m, 0.14, 0.36)
# 2. חזית האולם (gold_ulam_chazit_v79): צבע הבסיס (0.64/0.32/0.022) והבדל הלוחות (עד 5%) נעולים ב-measure_guard
#    (T-1494, T-1531; מראה בלבד) – לא נוגעים בהם. בבדיקה ראשונה של v90 הם שונו ו-measure_guard נכשל (2 FAIL), ולכן הוחזרו.
#    כאן רק החספוס: הלוחות מבריקים מעט יותר.
m, p = P('gold_ulam_chazit_v79')
set_rough_range(m, 0.22, 0.38)
set_met(p, m)
# 3. כותלי ההיכל מבפנים (gold_kotel_heichal_v82)
m, p = P('gold_kotel_heichal_v82'); set_bc(p, m, GOLD_WALL); set_met(p, m); set_rough_range(m, 0.30, 0.48)
# 4. דלתות ההיכל (חוץ ופנים), ציפוי, שולחן הזהב שבאולם
m, p = P('gold_delet_chitzon_v85'); r = m.node_tree.nodes['v86_zahav_basis']
log.append('%s basis -> %s' % (m.name, GOLD[:3])); r.outputs[0].default_value = GOLD; set_met(p, m); set_rough_range(m, 0.16, 0.40)
m, p = P('gold_delet_pnim_v78'); set_bc(p, m, GOLD_WALL); set_met(p, m)
m, p = P('gold_cladding'); set_bc(p, m, GOLD); set_met(p, m)
m, p = P('zahav_shulchan_ulam_v69b'); set_bc(p, m, GOLD); set_met(p, m)
# 5. הגפן והזהב המרוקע (zahav_mrukka_v72): הקצה הכהה של הרמפה היה כתום-חום (0.62,0.36,0.09)
m, p = P('zahav_mrukka_v72'); ramp = next(n for n in m.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements
log.append('%s ramp0 %s -> (0.74,0.50,0.17)' % (m.name, tuple(round(x, 2) for x in ramp[0].color[:3]))); ramp[0].color = (0.74, 0.50, 0.17, 1.0)

for m in bpy.data.materials:
    if m.name.startswith(('gold', 'zahav')): m['v90'] = 'זהב PBR: צבע בסיס קרוב ל-F0 של זהב, Metallic 1, חספוס מתון (מראה בלבד)'
sc['model_version'] = 'v90'
sc['v90_note'] = 'Gold PBR: base colours near gold F0 (0.94,0.70,0.30), metallic 1.0, moderate roughness, ulam facade colour unchanged (guard T-1494), only its roughness. Look only.'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('\n'.join(log)); print('saved v90')
