# v215 – סבב הענן 24.12.2026 08:34. מראה בלבד בתפוח: לא משתנים מקום, גובה מרבי או חומר.
# הממצא (ממצא 57, בעין, V214a_tapuach_tzafon, 1280x720/64, ריצה 51520644031): בצד המזרחי של התפוח, מתחת לראשי הגזרים,
#   נשארה דופן זקופה של כ-0.2 אמה, חלקה, שנראית כחתך של עוגה.
# הסיבה: v214 לא נגע במזרח (x מקומי > -0.2), כי measure_guard בודק שכל שורת גזרים תחתונה נוגעת בפני התפוח
#   (פער -0.1..0.1) בגובה השורה (z מקומי 0.18–0.42). בדופן הזו הקודקודים העליונים ב-r≈2.1–2.2 בגובה ~0.2,
#   והקודקודים התחתונים ב-r≈2.13–2.2 בגובה 0 – כמעט אנכית.
# התיקון: לא מורידים את הקודקודים העליונים (הם פני התפוח שהגזרים נוגעים בהם). במקומם, רק במזרח, הקודקודים של הבסיס
#   (z=0, r>=2.1) יוצאים החוצה PUSH=0.30 אמה, במעבר רך לפי x (מלא מ-x מקומי 0.6), והטבעת העליונה (r>=2.0) נכנסת PULL=0.05,
#   כי ה-Subsurf נמשך אל הבסיס שיצא ומוציא את פני המגע. נוסו: 0.45 (פער -0.12 בשורה y 34.75 – נכשל), 0.25/0 (-0.096, גבולי), 0.30/0.05 (-0.084). הדופן הופכת למדרון של אפר שנשפך
#   אל הגג ומתחת לראשי הגזרים, כמו ערמה שנצברת סביב עצים. הבסיס במזרח מגיע ל-r≈2.2+PUSH; הרוחב הכולל עדיין קטן מ-6 (T-940, M073).
# מקור: תמיד ב,ב ("והיו צוברין אותו על התפוח"); תמיד ב,ד (ראשי הגזרים נוגעים בתפוח – הבדיקה לא שונתה). צורת הערמה – החלטת עיצוב (M073).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v215_tapuach_mizrach.py work/model.blend [--test] [--out X.blend] [--push 0.30] [--pull 0.05]
import bpy, bmesh, sys, os, math
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
PUSH = opt('--push', 0.30); PULL = opt('--pull', 0.05); X0 = opt('--x0', -0.2); X1 = opt('--x1', 0.6)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v215' and not test: print('already v215'); sys.exit(0)
assert sc.get('model_version') == 'v214', sc.get('model_version')

o = bpy.data.objects['tapuach_ash_mound']; me = o.data
zmax0 = max(v.co.z for v in me.vertices)
bm = bmesh.new(); bm.from_mesh(me)
def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
moved = 0; rmax = 0
for v in bm.verts:
    r = math.hypot(v.co.x, v.co.y)
    w = smooth((v.co.x - X0) / (X1 - X0))
    if w <= 0: continue
    if v.co.z > 1e-4:
        # הטבעת העליונה (r>=2.0) נכנסת מעט פנימה, כדי שה-Subsurf, שנמשך אל הבסיס שיצא, ישאיר את פני המגע במקומם
        if r >= 2.0 and PULL > 0: k = (r - PULL * w) / r; v.co.x *= k; v.co.y *= k
        continue
    if r < 2.1: continue
    k = (r + PUSH * w) / r
    v.co.x *= k; v.co.y *= k; moved += 1; rmax = max(rmax, r * k)
assert moved >= 8, moved
bm.to_mesh(me); bm.free(); me.update()
assert abs(max(v.co.z for v in me.vertices) - zmax0) < 1e-6
print('moved base verts', moved, 'max base r', round(rmax, 3))
o['v215'] = 'בסיס התפוח במזרח יצא עד %.2f אמה (מדרון אפר מתחת לראשי הגזרים, במקום דופן זקופה); פני התפוח שהגזרים נוגעים בהם לא זזו; מראה בלבד (תמיד ב,ב; ב,ד)' % PUSH
if not test:
    sc['model_version'] = 'v215'
    sc['v215_note'] = 'tapuach_ash_mound: east base ring pushed outward (soft ash slope under the log ends instead of a vertical wall); the surface the logs touch is unchanged. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v215', outp)
