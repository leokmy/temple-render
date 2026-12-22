# v193 – סבב הענן 22.12.2026 09:35. מראה בלבד; שום מידה, מקום או רשת של עצם קיים לא זזו.
# הממצא (V190c, V191; ריצה 50983166654): פס זהב צר על הקיר הלבן בצד הצפוני של כנף האולם, בגובה 109–110.2.
# הסיבה: רצועת הכרכוב של האולם (חלק מ-ulam__m_e0a82a, x ‎-131.6..-108.4, y ‎-5.6..95.6, z 109–110.2) היא המשך הכרכוב של
#   הבית (bayit__m_e0a82a, שיש). כל הגוש בחומר הזהב של החזית (gold_ulam_chazit_v79), ולכן גם החלק שעובר לאורך הצדדים
#   (צפון ודרום) של כנף האולם יוצא זהוב על קיר השיש. measure_guard נועל את הגוש לחומר אחד בלבד (v85), ולכן אין מחליפים בו חומר.
# התיקון: מעטפת שיש דקה (bayit_marble_white, כמו הכרכוב של הבית) סביב החלק הצדדי של הרצועה, בכל צד:
#   x ‎-131.62..-109.0 (עד פני ציפוי הזהב של החזית, שמתחיל ב-‎-109.0), עובי 0.02 מעבר לפני הרצועה למעלה, למטה ובחוץ,
#   והפאה הפנימית שקועה 0.02 בקיר. כך אין פאות חופפות, והזהב נשאר רק בחזית (כולל קצה הרצועה בחזית, x ‎-109.0..-108.4).
# מקור: ציפוי הזהב הוא של החזית – כלל הפרויקט "ציפוי הזהב בחזית האולם נשאר"; הקירות הצדדיים של הבית מבחוץ שיש
#   (במודל: bayit_marble_white). אין בזה שינוי מידה: עובי 0.02 אמה הוא מעטפת מראה.
# מוכנות ל-VR: שתי תיבות של 6 פאות, בלי מרקם חדש (החומר הקיים, לפי מיקום בעולם).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v193_karkov_ulam_tzdadim_shayish.py work/model.blend [--out X.blend]
import bpy, bmesh, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v193': print('already v193'); sys.exit(0)
assert sc.get('model_version') == 'v192', sc.get('model_version')

G = bpy.data.objects['ulam__m_e0a82a_0.90_0.24_']
mw = G.matrix_world
vs = [mw @ v.co for v in G.data.vertices]
band = [v for v in vs if v.z > 108.99 and v.x < -109.01]
x0 = min(v.x for v in band); y0 = min(v.y for v in band); y1 = max(v.y for v in band)
z0 = min(v.z for v in band); z1 = max(v.z for v in band)
assert abs(x0 + 131.6) < 1e-3 and abs(y0 + 5.6) < 1e-3 and abs(y1 - 95.6) < 1e-3 and abs(z0 - 109.0) < 1e-3 and abs(z1 - 110.2) < 1e-3, (x0, y0, y1, z0, z1)
MAT = bpy.data.materials['bayit_marble_white']
E = 0.02
X0, X1 = x0 - E, -109.0
boxes = {'N': (95.0 - E, y1 + E), 'S': (y0 - E, -5.0 + E)}
col = G.users_collection[0]
for side, (ya, yb) in boxes.items():
    name = 'ulam_karkov_tzad_%s_v193' % side
    assert bpy.data.objects.get(name) is None
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = X0 if v.co.x < 0 else X1
        v.co.y = ya if v.co.y < 0 else yb
        v.co.z = (z0 - E) if v.co.z < 0 else (z1 + E)
    bm.to_mesh(me); bm.free()
    me.materials.append(MAT)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob['info'] = 'ulam'
    ob['source'] = 'v193: מעטפת שיש לחלק הצדדי (%s) של רצועת הכרכוב של האולם; הזהב רק בחזית (כלל הפרויקט). מראה בלבד, בלי שינוי מידה.' % ('צפון' if side == 'N' else 'דרום')
sc['model_version'] = 'v193'
bpy.ops.wm.save_mainfile(filepath=outp)
print('saved v193', outp)
