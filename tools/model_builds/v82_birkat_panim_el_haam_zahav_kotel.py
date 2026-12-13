# v82 – סוכן א, סבב תחנה 8, 13.12.2026. סיבוב דמויות במקומן וחומר אחד חדש; שום מידה, מקום, רשת או שם עצם לא שונו.
# שימוש: python3 -I tools/model_builds/v82_birkat_panim_el_haam_zahav_kotel.py C:/.../model.blend   (שומר את הקובץ במקומו)
# T-1340: חמשת הכהנים שעל מעלות האולם (kohen_01_ulam_front, kohen_02_ulam_front_entering, kohen_03_ulam_front,
#         kohen_04_ulam_steps, kohen_05_ulam_steps) – כולם פנים אל העם, מזרחה (rotation_euler.z = 90°; חזית הדמות היא ‎-Y המקומי,
#         ומזרח הוא ‎+X). לפני: 90, ‎-90 (גבו אל העם), 106.7, 90, ‎-101.3 (גבו אל העם). המקום (location) והגובה (3.5 אמות) לא שונו.
#         הזווית הקודמת נשמרת ב-o['v81_rot_z_deg'].
#         מקור: תמיד ז,ב ("באו ועמדו על מעלות האולם... וברכו את העם"); סוטה לח,א ("פנים כנגד פנים"); רמב"ם תמידין ומוספין ו,ה.
# T-1345: זהב כותלי ההיכל – כתמי אור עגולים גדולים בפנורמה (השתקפות חדה של מקורות האור הנקודתיים). עצם הכותלים
#         heichal__m_e0a82a_0.90_0.24_ מקבל עותק של gold בשם gold_kotel_heichal_v82 שבו טווח החספוס 0.15–0.54 → 0.36–0.62
#         (השתקפות רכה ומפוזרת יותר). צבע הבסיס, המתכתיות והמרקם – בלי שינוי; החומר gold עצמו (כלי ההיכל, הדלתות) לא שונה.
#         מראה בלבד. מקור לציפוי: מידות ד,א; רמב"ם בית הבחירה ד,ז (כפי שהוא במודל; רצפת ההיכל – T-1317, לא נגעתי).
import bpy, sys, math
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v82': print('already v82'); sys.exit(0)
assert sc.get('model_version') == 'v81', sc.get('model_version')
NAMES = ['kohen_01_ulam_front', 'kohen_02_ulam_front_entering', 'kohen_03_ulam_front', 'kohen_04_ulam_steps', 'kohen_05_ulam_steps']
for n in NAMES:
    o = bpy.data.objects[n]
    loc0 = tuple(o.location); z0 = math.degrees(o.rotation_euler.z)
    assert abs(o.rotation_euler.x) < 1e-6 and abs(o.rotation_euler.y) < 1e-6
    o['v81_rot_z_deg'] = round(z0, 2)
    o.rotation_euler = (0.0, 0.0, math.radians(90.0))
    o['facing'] = 'east (el ha-am) – Tamid 7:2; Sotah 38a; Rambam Temidin 6:5 (T-1340)'
    assert tuple(o.location) == loc0
    print('rot', n, round(z0, 1), '-> 90.0', [round(v, 2) for v in loc0])
g = bpy.data.materials['gold']
w = bpy.data.objects['heichal__m_e0a82a_0.90_0.24_']
assert [s.material.name for s in w.material_slots] == ['gold']
g2 = g.copy(); g2.name = 'gold_kotel_heichal_v82'
mr = next(n for n in g2.node_tree.nodes if n.type == 'MAP_RANGE')
print('rough', mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value, '-> 0.36 0.62')
mr.inputs['To Min'].default_value = 0.36; mr.inputs['To Max'].default_value = 0.62
w.material_slots[0].material = g2
sc['model_version'] = 'v82'
sc['v82_note'] = ('T-1340 five kohanim on the ulam steps all face east, toward the people (rotation only, location unchanged; '
                  'Tamid 7:2; Sotah 38a; Rambam Temidin uMusafin 6:5). T-1345 heichal wall gold: copy material gold_kotel_heichal_v82, '
                  'roughness 0.36-0.62 (appearance only).')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v82')
