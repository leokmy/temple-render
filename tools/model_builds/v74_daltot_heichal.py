# v74 – דלתות ההיכל (T-1026) ומצב הנרות found2 (T-1030 א).
# סוכן א, לילה מז, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v74_daltot_heichal.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-1026 – בדיקה (מידות ד,א; ברטנורא שם; רמב"ם בית הבחירה ד,ז; data/decision_t992.md):
#   (א) רוחב כל כנף – 5 אמות (M176): ארבע הכנפות 5.00 – תקין.
#   (ב) מקום הזוגות: כותל ההיכל x ‎-131 (פנים) עד ‎-125 (חוץ), עובי 6 (M052). הפנימיות – בסוף העובי מבפנים (צירים ב-x ‎-131), תקין.
#       החיצוניות היו x ‎-130.6..-125.6 – הציר 0.4 אמה מזרחה מסוף האמה החיצונה, והמרחק בין הזוגות 5.4.
#       ברטנורא מידות ד,א: "הדלתות החיצונות היו עומדות בסוף אמה החיצונה ... ומכסות חמש אמות של עובי הכותל".
#       תוקן: הוזזו 0.4 מערבה → x ‎-131..-126; הציר בסוף האמה החיצונה (‎-126), הכנף הפתוחה מכסה בדיוק את חמש האמות שבעובי, ובין הזוגות 5.
#   (ג) פתיחה: החיצוניות פתוחות "לתוך הפתח" (צמודות לפצימי הפתח, מערבה מן הציר), הפנימיות "לתוך הבית" (צמודות לפני הכותל
#       המזרחי מבפנים, y 35–40 ו-50–55) – שני הזוגות נפתחו מערבה, תקין. נוספו צירים (sc['heichal_door_hinges_v74']) לשוט התנועה T-1042.
#   (ד) M064 "כל הבית היה טוח בזהב חוץ מאחר הדלתות": heichal_gold_cladding אינו מכסה את x ‎-131.03 מתחת ל-z 42 ב-y 35–40, 50–55 – תקין.
# T-1030 (א) (תמיד ג,ט; ו,א "מצא שני נרות מזרחיים דולקים"; כסף משנה בית הבחירה ג,יב): lamps_spec.states – נוסף 'found2'
#   (נרות 3 ו-4 – "two" – דולקים בלהבה עמומה, חמשת האחרים בלי להבה), ו-'before' הועבר אליו (היה 'all_dim' – שבעה עמומים,
#   כמו שתוקן בסיור ב-T-1023). render_frames.set_lamps מממש את המצב.
import bpy, sys, json

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v74': print('already v74'); sys.exit(0)
assert sc.get('model_version') == 'v73', sc.get('model_version')

def bbx(o):
    xs = [(o.matrix_world @ v.co).x for v in o.data.vertices]; return min(xs), max(xs)

for nm in ('heichal_door_out_N', 'heichal_door_out_S'):
    o = D.objects[nm]; x0, x1 = bbx(o)
    dx = -126.0 - x1
    assert abs(dx + 0.4) < 0.02, (nm, x0, x1)
    o.location.x += dx
    o['T1026'] = 'v74: הציר בסוף האמה החיצונה (x -126), הכנף מכסה את 5 האמות שבעובי (x -131..-126) – ברטנורא מידות ד,א'
    print(nm, 'moved', round(dx, 3), '->', [round(v, 2) for v in bbx(o)])

# צירים (לשוט התנועה): pivot בעולם, open_axis – כיוון הכנף הפתוחה מן הציר; closed_deg – הסיבוב מן הפתוח אל הסגור
# (חיובי = נגד כיוון השעון במבט מלמעלה). פנימיות – 180° דרך המערב (לתוך הבית); חיצוניות – 90° (לתוך הפתח).
hinges = {
    'in_N':  dict(object='heichalDoor__m_e0a82a_0.90_0.24_', region=[[-131.4, 49.9, 21.9], [-131.0, 55.1, 42.1]], pivot=[-131.2, 50.0], closed_deg=180.0),
    'in_S':  dict(object='heichalDoor__m_e0a82a_0.90_0.24_', region=[[-131.4, 34.9, 21.9], [-131.0, 40.1, 42.1]], pivot=[-131.2, 40.0], closed_deg=-180.0),
    'out_N': dict(object='heichal_door_out_N', pivot=[-126.0, 49.905], closed_deg=90.0),
    'out_S': dict(object='heichal_door_out_S', pivot=[-126.0, 40.095], closed_deg=-90.0),
}
sc['heichal_door_hinges_v74'] = json.dumps(hinges)

L = json.loads(sc['lamps_spec'])
L['states']['found2'] = 'found2'; L['states']['before'] = 'found2'
L['T1030a'] = ('v74: found2 – נרות %s (two) דולקים בלהבה עמומה, חמשת האחרים בלי להבה; before = found2 (היה all_dim). '
               'תמיד ג,ט; ו,א "מצא שני נרות מזרחיים דולקים"; כסף משנה בית הבחירה ג,יב' % L['two'])
sc['lamps_spec'] = json.dumps(L, ensure_ascii=False)

sc['model_version'] = 'v74'
sc['v74_note'] = ('T-1026 outer heichal doors moved 0.4 west: hinge at x=-126 (end of the outer amah), open leaf covers x -131..-126 '
                  '(Bartenura Middot 4,1); door hinges for the opening shot; T-1030a lamps_spec found2 (lamps 3,4 dim, others unlit), before=found2')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v74')
