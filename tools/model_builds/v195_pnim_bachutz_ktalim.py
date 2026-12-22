# v195 – סבב הענן 22.12.2026 10:34. מראה בלבד; שום מידה, מקום או רשת של עצם קיים לא זזו.
# הממצא (V193, V194; בלוח מן הסבב של 09:35): מרקם האבן בכותלי הבית לא אחיד – הפאה הצפונית של הבית ובגב הכתפיים של
#   האולם נראים כתמים כהים כמפה, והפאות האחרות באבנים חלקות.
# הסיבה (בדיקת פאות ב-bayit__m_ffffff_0.00_0.60_tex): פאות חיצוניות קיבלו את חומר הפנים bayit_pnim_mat_v68 (לוח מוגדל
#   עם כתמים) ולא את bayit_marble_white שבפאות הדרום והמערב:
#   * פאת הצפון של הבית (נורמל ‎+Y, y ‏80), x ‎-209..-131, z ‏22–115 – כולה חשופה (התאים בתוך הבית, y ‏23–67);
#   * גב הכתפיים (נורמל ‎-X, x ‎-131), y ‎-5..10 ו-80..95, z ‏22–115. הפאות 32/33 חוצות גם את הפנים (y ‏10–80), ולכן לא
#     משנים להן חומר אלא מכסים את החלק החיצוני.
#   אבחון מקומי: כיבוי מרקם T-133 או העורקים לא שינה את הכתמים; הם נעלמים רק בחומר אחר.
# התיקון: מעטפות שיש דקות (בולטות 0.02, שקועות 0.06 בכותל) בחומר bayit_marble_white, כמו ב-v193/v194: bayit_shell_tzafon_v195,
#   ulam_gav_katef_N_v195, ulam_gav_katef_S_v195. רשת הבית וחומר הפנים לא שונו.
# בנוסף (הערת הבודק של v193): ייחוס ציפוי הזהב בחזית האולם – "כלל הפרויקט", לא מידות ד,א (המשנה שם בבית מבפנים).
#   נוספה תכונת source לחומר gold_ulam_chazit_v79; התכונות הישנות נשארות כתיעוד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v195_pnim_bachutz_ktalim.py work/model.blend [--out X.blend]
import bpy, bmesh, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v195': print('already v195'); sys.exit(0)
assert sc.get('model_version') == 'v194', sc.get('model_version')
E = 0.02
MAT = bpy.data.materials['bayit_marble_white']
col = bpy.data.objects['ulam_karkov_gav_N_v194'].users_collection[0]
# קצוות המעטפות: 0.03 פנימה או לתוך גוש מלא – שלא יהיו פאות חופפות באותו כיוון (measure_guard, T-413; סבולת 0.01).
D = 0.03
boxes = {
    'bayit_shell_tzafon_v195': ((-209.0 + D, -131.0 + D), (80.0 - 2 * D, 80.0 + E), (22.0 + D, 115.0 - D), 'פאת הצפון של הבית'),
    'ulam_gav_katef_N_v195': ((-131.0 - E, -131.0 + 2 * D), (80.0 - D, 95.0 - 2 * D), (22.0 + D, 115.0 - D), 'גב הכתף הצפונית של האולם'),
    'ulam_gav_katef_S_v195': ((-131.0 - E, -131.0 + 2 * D), (-5.0 + 2 * D, 10.0 + D), (22.0 + D, 115.0 - D), 'גב הכתף הדרומית של האולם'),
}
for name, ((x0, x1), (y0, y1), (z0, z1), desc) in boxes.items():
    assert bpy.data.objects.get(name) is None
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = x0 if v.co.x < 0 else x1
        v.co.y = y0 if v.co.y < 0 else y1
        v.co.z = z0 if v.co.z < 0 else z1
    bm.to_mesh(me); bm.free(); me.materials.append(MAT)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    ob['info'] = 'bayit'
    ob['source'] = 'v195: מעטפת שיש ל%s – הפאה קיבלה בטעות את חומר הפנים (bayit_pnim_mat_v68); אבן אחידה כמו פאות הדרום והמערב. מראה בלבד.' % desc
g = bpy.data.materials['gold_ulam_chazit_v79']
key = 'source' if 'source' not in g.keys() else 'source_v195'
g[key] = 'v195: ציפוי הזהב בחזית האולם – כלל הפרויקט ("ציפוי הזהב בחזית האולם נשאר"). מידות ד,א ("שכל הבית טוח בזהב חוץ מאחר הדלתות") עוסקת בבית מבפנים ואינה מקור לחזית (הערת הבודק, data/checker_2026-12-22_v193_karkov_ulam.md).'
sc['model_version'] = 'v195'
bpy.ops.wm.save_mainfile(filepath=outp)
print('saved v195', outp)
