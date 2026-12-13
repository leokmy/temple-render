# v86 – סוכן א, סבב תחנה 13, 13.12.2026. שינויי חומר בלבד; שום מידה, מקום, רשת או שם של עצם לא שונו; לא נוספו פוליגונים ולא מרקמים.
# שימוש: python3 -I tools/model_builds/v86_tefer_kehe_delatot_gavan_chazit_petach_ta_zahav.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# T-1530 (המנהל, תחנה 12): תפרי הלוחות של הדלתות החיצונות של ההיכל (gold_delet_chitzon_v85) לא נראו בפריים 1280x720 – תפר של 0.04 אמה
#   הוא כפיקסל אחד במרחק 20 אמה, ו-bump לבדו על מתכת חלקה בשמש ישירה אינו נקרא. כאן: התפר 0.04 → 0.075 אמה, קו כהה דק בתפר (צבע
#   הבסיס בתפר × 0.40 – אותו גוון זהב, כהה), bump 0.9 → 1.0 בעומק 0.06, והבדל עדין בין לוח ללוח (עד ‎-5% בצבע הבסיס, כמו בחזית האולם).
#   עדיין רשת ישרה של לוחות 2.5×2.5 אמות, בלי רקוע, בלי מסמרות, בלי עיטור (תנאי אישור הבודק ב-T-1459). מראה בלבד – בלי מקור.
#   מקור לזהב: מידות ד,א ("שכל הבית טוח בזהב חוץ מאחר הדלתות"); רמב"ם בית הבחירה ד,ז.
# T-1531 (המנהל, תחנה 12): חזית האולם (gold_ulam_chazit_v79) – הבדלי הגוון בין הלוחות התקבצו בפריים לכתם כהה. ההבדל הוקטן בחצי:
#   צבע הבסיס עד ‎-5% (היה ‎-10%), חספוס ±0.02 (היה ±0.04). התפר, ה-bump והרשת כמו ב-v85. ציפוי הזהב נשאר. מראה בלבד – בלי מקור.
# T-1525 (הבודק ההלכתי, תחנה 12; הכרעת T-1497): מסגרת הפתח מן התא להיכל (heichal_ta_petach_v66) הייתה בפועל בחומר השיש הלבן
#   bayit_marble_white (בקובץ הבנייה של v66 נכתב "משקוף זהב", אבל החומר הועתק ממסגרת הפשפש שהיא שיש). המסגרת כולה בולטת מן הכותל
#   הצפוני אל תוך ההיכל (y 54.7..55.07; פני הכותל המצופה ב-y 54.9), ולכן כולה "בפנים" – הוחלפה לחומר gold (הזהב החלק של הדלתות).
#   מקור: מידות ד,א ("שכל הבית טוח בזהב חוץ מאחר הדלתות") וברטנורא ויכין שם; מידות ד,ג ("ואחד להיכל"); רמב"ם בית הבחירה ד,ו.
#   לא שונה: דופן המעבר שבעובי הכותל (bayit__m_ffffff_0.00_0.60_tex, חומר bayit_pnim_mat_v68) – ראה T-1532 בקובץ התור.
# מוכנות ל-VR: 0 פוליגונים חדשים, 0 מרקמי תמונה חדשים; הכול צמתים פרוצדורליים (בייצוא GLB – זהב אחיד).
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v86': print('already v86'); sys.exit(0)
assert sc.get('model_version') == 'v85', sc.get('model_version')

def mix_mul(N, name):
    mx = N.new('ShaderNodeMix'); mx.name = name; mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = 1.0
    a = [s for s in mx.inputs if s.identifier == 'A_Color'][0]; b = [s for s in mx.inputs if s.identifier == 'B_Color'][0]
    r = [s for s in mx.outputs if s.identifier == 'Result_Color'][0]
    return mx, a, b, r

# ---------- T-1530 ----------
g = D.materials['gold_delet_chitzon_v85']; nt = g.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
br = N['v85_luchot']; bu = N['v85_tefer_bump']
assert not p.inputs['Base Color'].is_linked
base = tuple(p.inputs['Base Color'].default_value)
br.inputs['Mortar Size'].default_value = 0.03          # 0.03 / 0.4 = 0.075 אמה
br.inputs['Color1'].default_value = (1.0, 1.0, 1.0, 1.0); br.inputs['Color2'].default_value = (0.95, 0.95, 0.95, 1.0)
br.inputs['Mortar'].default_value = (0.40, 0.40, 0.40, 1.0)
bu.inputs['Strength'].default_value = 1.0; bu.inputs['Distance'].default_value = 0.06
rgb = N.new('ShaderNodeRGB'); rgb.name = 'v86_zahav_basis'; rgb.outputs[0].default_value = base
mx, a, b, r = mix_mul(N, 'v86_tefer_kehe')
L.new(rgb.outputs[0], a); L.new(br.outputs['Color'], b); L.new(r, p.inputs['Base Color'])
g['T1530'] = 'v86: תפר 0.075 אמה, קו כהה דק בתפר (צבע הבסיס × 0.40), bump 1.0, הבדל עדין בין לוח ללוח (עד ‎-5%) – שהלוחות ייקראו ב-1280x720; בלי רקוע/מסמרות/עיטור; מראה בלבד, בלי מקור; מידות ד,א'
print('doors: seam 0.075, dark line 0.40, links', [(l.from_socket.identifier, l.to_socket.identifier) for l in nt.links if l.to_node == mx or l.from_node == mx])

# ---------- T-1531 ----------
m = D.materials['gold_ulam_chazit_v79']; nt = m.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
br = N['v79_luchot']; old = N['v85_luach_gavan']
ids = [(l.from_socket.identifier, l.to_socket.identifier) for l in nt.links if l.to_node == old or l.from_node == old]
print('ulam v85 mix links were', ids)
if not any(t == 'A_Color' for _, t in ids):            # v85 קישר לפי שם – לוודא שהקישור הוא לשקעי הצבע; אם לא, לקשר מחדש
    for l in [l for l in nt.links if l.to_node == old or l.from_node == old]: L.remove(l)
    a = [s for s in old.inputs if s.identifier == 'A_Color'][0]; b = [s for s in old.inputs if s.identifier == 'B_Color'][0]
    r = [s for s in old.outputs if s.identifier == 'Result_Color'][0]
    L.new(N['v85_zahav_basis'].outputs[0], a); L.new(br.outputs['Color'], b); L.new(r, p.inputs['Base Color'])
    print('ulam mix relinked to colour sockets')
assert tuple(round(x, 2) for x in br.inputs['Color2'].default_value)[:3] == (0.9, 0.9, 0.9)
br.inputs['Color2'].default_value = (0.95, 0.95, 0.95, 1.0)
ma = N['v85_luach_chispus']; assert ma.operation == 'MULTIPLY_ADD'
ma.inputs[1].default_value = -0.8; ma.inputs[2].default_value = 0.78      # ערך הלוח 1.0 → ‎-0.02, 0.95 → +0.02 (בתפר 0.7 → +0.22)
m['T1531'] = 'v86: הבדל הגוון בין לוח ללוח הוקטן בחצי (צבע הבסיס עד ‎-5%, חספוס ±0.02) – שלא יתקבץ לכתם; תפר, bump ורשת כב-v85; ציפוי הזהב נשאר; מראה בלבד, בלי מקור; מידות ד,א'

# ---------- T-1525 ----------
o = D.objects['heichal_ta_petach_v66']; me = o.data
assert [s.material.name for s in o.material_slots] == ['bayit_marble_white'], [s.material.name for s in o.material_slots]
assert me.users == 1 and len(me.polygons) == 18
o.material_slots[0].material = D.materials['gold']
o['v86'] = 'T-1525: המסגרת כולה בתוך ההיכל (y 54.7..55.07) – חומר gold במקום bayit_marble_white'
o['source'] = 'מידות ד,ג "ואחד להיכל"; מידות ד,ב; הזהב – מידות ד,א "שכל הבית טוח בזהב חוץ מאחר הדלתות" (ברטנורא ויכין שם)'
print('ta_petach', [s.material.name for s in o.material_slots], 'polys', len(me.polygons))

sc['model_version'] = 'v86'
sc['v86_note'] = ('T-1530 outer heichal doors gold_delet_chitzon_v85: wider seam + thin dark seam line + subtle per-plate tone. '
                  'T-1531 ulam facade gold_ulam_chazit_v79: per-plate variation halved. T-1525 heichal_ta_petach_v66: gold instead of white marble (Middot 4:1). '
                  'Look/material only; no measure changed.')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v86')
