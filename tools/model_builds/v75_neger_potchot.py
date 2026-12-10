# v75 – הנגר והפותחות של השער הגדול, והחור ושני המנעולים של הפשפש הצפוני (T-1057).
# סוכן א, סבב תחנה 1, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v75_neger_potchot.py work/model.blend   (שומר את הקובץ במקומו)
#
# מקורות (צורה בלבד – אין במקורות מידה לנגר, לפותחות, לחור או למנעולים; שום מידה קיימת לא שונתה):
#   תמיד ג,ז: "הגיע לשער הגדול, העביר את הנגר ואת הפותחות ופתחו".
#   ברטנורא שם: "נגר. בריח שמבריח מקצה הדלת לקצה הדלת"; "ואת הפותחות. המנעולים והמסגרות".
#   תמיד ג,ו: "ושני מפתחות, אחד יורד לאמת השחי ואחד פותח כיון".
#   פיה"מ לרמב"ם תמיד ג,ו: שני מנעולים בפשפש, "אחד בתחתית הפתח ... והאחד פותח אותו כנגד ידו והוא עומד".
#   ברטנורא תמיד ג,ו–ז: "מכניס אמת ידו בחור שבכותל עד בית השחי"; "על ידי חור שאצלו".
# הכרעות (entries/neger_vehapotchot.json): נגר = בריח רוחבי (פירוש ראשון בברטנורא, וכן יכין); שני המנעולים – בפשפש הצפוני (רמב"ם).
#
# מה נבנה:
#   neger_v75              – בריח רוחבי על גב (צד מערב, פנים ההיכל) הזוג הפנימי כשהוא סגור, y 40.4..49.6, עם ארבעה חבקים.
#                            hide_render=True: במצב הקבוע של המודל הדלתות פתוחות והנגר "הועבר". render_frames מציג אותו
#                            כשהשוט מבקש doors.in == 0 (אפשר לבטל ב-"neger": false).
#   potachat_v75_N / _S    – שתי פותחות (מנעולים) שטוחות על גב הכנפות, ליד קו המפגש. שמורות במצב הפתוח (בין הכנף לכותל,
#                            עובי 0.085 בתוך הרווח של 0.1), ונעות עם הכנפות דרך sc['heichal_door_hinges_v74'] (in_N_potachat, in_S_potachat).
#   pishpash_N_chor_v75    – החור שבכותל אצל הפשפש הצפוני (מדרום למסגרת, בפני הכותל שבאולם). חור חזותי: מסגרת אבן ומשטח כהה,
#                            בלי לנקב את רשת הכותל. גובה המרכז 1.6 אמה מעל הרצפה – הנחת מודל (היד יורדת ממנו אל המנעול התחתון).
#   pishpash_N_manul_tachton_v75 – המנעול התחתון, בפנים, בתחתית הפתח (על המזוזה הדרומית שבעובי הכותל).
#   pishpash_N_manul_elyon_v75   – המנעול השני, "כנגד ידו", 2 אמות מעל הרצפה, על פני הדלת (הדלת במודל פתוחה לאורך המזוזה הצפונית).
import bpy, sys, json

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v75': print('already v75'); sys.exit(0)
assert sc.get('model_version') == 'v74', sc.get('model_version')

col = D.collections.new('neger_potchot_v75'); sc.collection.children.link(col)
bronze = D.materials['bronze']; stone = D.materials['bayit_marble_white']
dark = D.materials.new('chor_afel_v75'); dark.use_nodes = True
_b = dark.node_tree.nodes.get('Principled BSDF')
_b.inputs['Base Color'].default_value = (0.012, 0.011, 0.010, 1.0); _b.inputs['Roughness'].default_value = 1.0; _b.inputs['Metallic'].default_value = 0.0

def boxes(name, mat, bs, note):
    """עצם אחד מכמה תיבות [(x0,y0,z0,x1,y1,z1), ...] – קואורדינטות עולם, 6 פאות לתיבה."""
    vs = []; fs = []
    for (x0, y0, z0, x1, y1, z1) in bs:
        n = len(vs)
        vs += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        fs += [(n, n + 3, n + 2, n + 1), (n + 4, n + 5, n + 6, n + 7), (n, n + 1, n + 5, n + 4), (n + 1, n + 2, n + 6, n + 5), (n + 2, n + 3, n + 7, n + 6), (n + 3, n, n + 4, n + 7)]
    me = D.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    o = D.objects.new(name, me); me.materials.append(mat); col.objects.link(o)
    o['T1057'] = note
    return o

# --- הנגר (מצב סגור): הכנפות הסגורות x -131.3..-131.1, y 40..45 / 45..50; הגב – x -131.3, לצד פנים ההיכל ---
Z0 = 24.0   # 2 אמות מעל רצפת ההיכל (z 22) – כנגד היד; הנחת מודל
bar = [(-131.56, 40.4, Z0, -131.36, 49.6, Z0 + 0.3)]
for yc in (41.5, 44.0, 46.0, 48.5):                                   # חבקים: שתי לחיים ופס חיצוני סביב הבריח
    bar += [(-131.60, yc - 0.07, Z0 - 0.07, -131.30, yc + 0.07, Z0 - 0.0),
            (-131.60, yc - 0.07, Z0 + 0.3, -131.30, yc + 0.07, Z0 + 0.37),
            (-131.62, yc - 0.07, Z0 - 0.07, -131.56, yc + 0.07, Z0 + 0.37)]
neger = boxes('neger_v75', bronze, bar, 'v75: נגר – בריח מקצה הדלת לקצה הדלת על גב הזוג הפנימי הסגור (תמיד ג,ז; ברטנורא שם). מוסתר כשהדלתות פתוחות ("העביר את הנגר"). חומר וגובה – הנחת מודל')
neger.hide_render = True; neger.hide_viewport = True
neger['show_when'] = 'doors.in == 0'

# --- הפותחות: מקום במצב סגור (על הגב, ליד קו המפגש y 45), ושמירה במצב הפתוח (סיבוב 180° סביב הציר) ---
H = json.loads(sc['heichal_door_hinges_v74'])
def to_open(b, pv):
    x0, y0, z0, x1, y1, z1 = b; px, py = pv
    xa, xb = sorted((2 * px - x0, 2 * px - x1)); ya, yb = sorted((2 * py - y0, 2 * py - y1))
    return (xa, ya, z0, xb, yb, z1)
T = 0.085
closed = {'N': [(-131.3 - T, 45.05, 24.75, -131.3, 45.55, 25.15), (-131.3 - T - 0.02, 45.22, 24.90, -131.3 - T, 45.38, 25.0)],
          'S': [(-131.3 - T, 44.45, 23.15, -131.3, 44.95, 23.55), (-131.3 - T - 0.02, 44.62, 23.30, -131.3 - T, 44.78, 23.4)]}
closed = {k: [(b[0], b[1], b[2], b[3], b[4], b[5]) for b in v] for k, v in closed.items()}
for k, bs in closed.items():
    pv = H['in_' + k]['pivot']
    # כדי שהעצם לא ייכנס לכותל במצב הפתוח: לוחית המנעול 0.085 והכפתור 0.02 נכנסים ברווח שבין הכנף (x -131.1) לכותל (-131.0) – הכפתור שקוע בלוחית
    ob = [to_open(b, pv) for b in bs]
    ob = [(max(b[0], -131.1), b[1], b[2], min(b[3], -131.005), b[4], b[5]) for b in ob]
    o = boxes('potachat_v75_' + k, bronze, ob, 'v75: פותחת (מנעול) על גב הכנף ה%s של הזוג הפנימי, ליד קו המפגש; שמורה במצב הפתוח ונעה עם הכנף (תמיד ג,ז; ברטנורא: "המנעולים והמסגרות"). מקום וגודל – הנחת מודל' % ('צפונית' if k == 'N' else 'דרומית'))
    H['in_%s_potachat' % k] = dict(object=o.name, pivot=pv, closed_deg=H['in_' + k]['closed_deg'])
sc['heichal_door_hinges_v74'] = json.dumps(H)

# --- הפשפש הצפוני: מסגרת y 62.7..65.3 בפני הכותל x -125 (האולם ממזרח), הפתח y 63..65, הדלת פתוחה לאורך y 64.88..65 ---
def bbo(n):
    o = D.objects[n]; vs = [o.matrix_world @ v.co for v in o.data.vertices]
    return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
fa, fb = bbo('heichal_pishpash_N_frame'); da, db = bbo('heichal_pishpash_N')
assert abs(fa[1] - 62.7) < 0.05 and abs(fb[0] + 124.75) < 0.05, (fa, fb)
assert abs(da[1] - 64.88) < 0.05 and abs(da[0] + 126.76) < 0.05, (da, db)
XF = -125.0; yc = fa[1] - 0.45; zc = 22.0 + 1.6; h = 0.2
chor = boxes('pishpash_N_chor_v75', stone,
             [(XF, yc - h - 0.08, zc - h - 0.08, XF + 0.06, yc + h + 0.08, zc - h),      # מסגרת: תחתון
              (XF, yc - h - 0.08, zc + h, XF + 0.06, yc + h + 0.08, zc + h + 0.08),      # עליון
              (XF, yc - h - 0.08, zc - h, XF + 0.06, yc - h, zc + h),                    # דרומי
              (XF, yc + h, zc - h, XF + 0.06, yc + h + 0.08, zc + h),                    # צפוני
              (XF, yc - h, zc - h, XF + 0.015, yc + h, zc + h)],                         # פנים החור – משטח כהה
             'v75: החור שבכותל אצל הפשפש הצפוני – "מכניס אמת ידו בחור שבכותל עד בית השחי" (ברטנורא תמיד ג,ו; ג,ז "חור שאצלו"). חור חזותי (לא נוקב ברשת הכותל); מקום וגובה – הנחת מודל')
chor.data.materials.append(dark)
for p in chor.data.polygons[24:30]: p.material_index = 1
boxes('pishpash_N_manul_tachton_v75', bronze, [(-125.55, 63.0, 22.25, -125.15, 63.09, 22.6), (-125.42, 63.09, 22.38, -125.28, 63.4, 22.46)],
      'v75: המנעול התחתון של הפשפש הצפוני – "אחד בתחתית הפתח" (פיה"מ תמיד ג,ו), "למטה בפנים בתחתיתו של פתח" (ברטנורא): על המזוזה הדרומית שבעובי הכותל, עם בריח קצר. הנחת מודל למקום המדויק')
boxes('pishpash_N_manul_elyon_v75', bronze, [(-126.66, 64.80, 23.85, -126.36, 64.88, 24.2), (-126.55, 64.78, 23.97, -126.47, 64.80, 24.08)],
      'v75: המנעול השני של הפשפש הצפוני – "פותח כיון", "כנגד ידו והוא עומד" (תמיד ג,ו; פיה"מ שם): לוחית מנעול 2 אמות מעל הרצפה, בקצה החופשי של הדלת (הדלת במודל פתוחה). הנחת מודל למקום המדויק')

sc['neger_potchot_v75'] = json.dumps(dict(
    objects=['neger_v75', 'potachat_v75_N', 'potachat_v75_S', 'pishpash_N_chor_v75', 'pishpash_N_manul_tachton_v75', 'pishpash_N_manul_elyon_v75'],
    polys={o.name: len(o.data.polygons) for o in col.objects}, textures='none (bronze, bayit_marble_white, chor_afel_v75 – no image added)',
    source='Tamid 3:6-7; Bartenura there; Rambam PhM Tamid 3:6', measures_changed=0), ensure_ascii=False)
sc['model_version'] = 'v75'
sc['v75_note'] = ('T-1057 neger (cross bar, hidden while the doors are open) and two potchot on the back of the inner heichal doors; '
                  'north pishpash: wall hole beside it, lower lock inside at the bottom, second lock at hand height. Shape only, no measure changed')
print('polys', {o.name: len(o.data.polygons) for o in col.objects})
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v75')
