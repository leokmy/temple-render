# v221 – סבב הענן 24.12.2026 13:35. מראה בלבד בתפוח: לא משתנים מקום, גובה מרבי, רוחב, תיבה, חומר או טבעת הבסיס (z=0).
# הממצא (ממצא 63, בעין, V220a_tapuach_tzafon / V220a_tapuach_karov, ריצה 51567319708): אחרי v220 קו המתאר משתפל, אבל קו
#   המגע בין הערמה לגג נראה כקו חד וכהה, ובדרום-מערב השפה נראית כשפת כרית.
# הסיבה (במספרים, רשת tapuach_ash_mound לפני Subsurf): הטבעת r2.05–2.15 עומדת על 0.18–0.245, וטבעת הבסיס r2.17–2.2 על 0 –
#   ירידה של כ-0.24 אמה ב-0.05–0.07 אמה. אחרי Subsurf זו "כתף" עם צל מגע, ולא אפר שנפרש ונעלם על הגג.
# התיקון: בוהן קעורה – הטבעת r2.0–2.2 עוד x0.30 והטבעת r1.8–2.0 עוד x0.75, באותו תחום של v220 (מערבה מ-x=+0.3, מעבר רך
#   עד +0.8). מזרחה מ-x=+0.8 – מגע ראשי הגזרים (תמיד ב,ד) – לא שונה (בתחום המעבר זז קודקוד אחד ב-x=+0.556, בהנמכה חלקית; בודק 24.12 13:35). טבעת הבסיס, הרוחב והגובה המרבי נשמרים (אסרטים).
#   קודקודים נמוכים מ-0.03 לא זזים (בניסיון ראשון הם ירדו ל-0.003, ו-measure_guard מצא פאות מישוריות עם הגג, T-413).
# מקור: "החלו מעלין באפר על גבי התפוח" (תמיד ב,ב); "ומעלין אותו ערמה על גבי התפוח" (רמב"ם תמידין ומוספין ב,יג).
#   צורת הערמה – החלטת עיצוב (M073).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v221_bohen_tapuach.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os, math
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
K21 = opt('--k21', 0.30); K19 = opt('--k19', 0.75)
NX0, NX1 = 0.8, 0.3   # כמו v220: 0 ב-x>=0.8, מלא ב-x<=0.3
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v221' and not test: print('already v221'); sys.exit(0)
assert sc.get('model_version') == 'v220', sc.get('model_version')
o = bpy.data.objects['tapuach_ash_mound']; me = o.data
zmax0 = max(v.co.z for v in me.vertices)
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; box0 = (min(xs), max(xs), min(ys), max(ys))
base0 = sorted((round(v.co.x, 6), round(v.co.y, 6)) for v in me.vertices if v.co.z <= 1e-4)
bm = bmesh.new(); bm.from_mesh(me)
def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
n = [0, 0]
for v in bm.verts:
    if v.co.z < 0.03: continue   # טבעת הבוהן (z≈0.011–0.014) נשארת: הנמכה שלה יוצרת פאות כמעט מישוריות עם הגג (T-413)
    w = smooth((v.co.x - NX0) / (NX1 - NX0))
    if w <= 0: continue
    r = math.hypot(v.co.x, v.co.y)
    if 2.0 <= r < 2.2: K, i = K21, 0
    elif 1.8 <= r < 2.0: K, i = K19, 1
    else: continue
    v.co.z *= 1 - (1 - K) * w; n[i] += 1
assert n[0] >= 4 and n[1] >= 6, n
bm.to_mesh(me); bm.free(); me.update()
assert abs(max(v.co.z for v in me.vertices) - zmax0) < 1e-6
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
assert (min(xs), max(xs), min(ys), max(ys)) == box0
assert sorted((round(v.co.x, 6), round(v.co.y, 6)) for v in me.vertices if v.co.z <= 1e-4) == base0
print('lowered', n)
o['v221'] = 'בוהן קעורה בשולי התפוח (r2.1 x%.2f, r1.9 x%.2f, בלי המזרח) – האפר נפרש על הגג בלי כתף וקו צל; מראה בלבד (תמיד ב,ב)' % (K21, K19)
if not test:
    sc['model_version'] = 'v221'
    sc['v221_note'] = 'tapuach_ash_mound: concave toe – r2.0-2.2 ring x%.2f, r1.8-2.0 x%.2f (x<=+0.3, fade to +0.8); base ring, box, max height and east log contact untouched. Look only.' % (K21, K19)
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v221', outp)
