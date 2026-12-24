# v220 – סבב הענן 24.12.2026 12:34. מראה בלבד בתפוח: לא משתנים מקום, גובה מרבי, רוחב, תיבה או חומר.
# הממצא (ממצא 62, בעין, V219a_tapuach_tzafon, 1280x720/64, ריצה 51558787325): בצפון קו המתאר של הערמה עולה כמעט אנכית
#   מגג המזבח, וקו המגע בין הערמה לגג חד – הערמה נראית כגוש מונח ולא כאפר שנצבר.
# הסיבה (במספרים, רשת tapuach_ash_mound לפני Subsurf): v216 ריכך רק את החצי המערבי (x מקומי <= -0.2). בצפון ובדרום (x≈0)
#   הפרופיל נשאר: 0.59–0.64 ב-r1.55, 0.37–0.51 ב-r1.9, 0.18–0.21 ב-r2.1, ו-0 ב-r2.17 – ירידה של 0.18 אמה ב-0.05 אמה בשפה.
# התיקון: אותו פרופיל של v216 (r1.55 x0.75, r1.9 x0.42) ועוד הטבעת r2.0–2.2 x0.35, בכל ההיקף שמערבה מ-x=+0.3,
#   במעבר רך עד x=+0.8. מזרחה מזה (מגע ראשי הגזרים, תמיד ב,ד) לא נוגעים. קודקודים שכבר הונמכו ב-v216 מקבלים רק את ההפרש.
# מקור: "החלו מעלין באפר על גבי התפוח" (תמיד ב,ב); "ומעלין אותו ערמה על גבי התפוח" (רמב"ם תמידין ומוספין ב,יג).
#   צורת הערמה – החלטת עיצוב (M073). (בודק 24.12 12:34: הלשון "והיו צוברין אותו על התפוח" שבקבצי v213–v216 אינה במשנה.)
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v220_tapuach_tzafon.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os, math
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
K155 = 0.75; K19 = 0.42; K21 = opt('--k21', 0.35)
OX0, OX1 = -0.2, -0.6          # v216
NX0, NX1 = opt('--x1', 0.8), opt('--x0', 0.3)   # v220: 0 ב-x>=0.8, מלא ב-x<=0.3
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v220' and not test: print('already v220'); sys.exit(0)
assert sc.get('model_version') == 'v219', sc.get('model_version')
o = bpy.data.objects['tapuach_ash_mound']; me = o.data
zmax0 = max(v.co.z for v in me.vertices)
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; box0 = (min(xs), max(xs), min(ys), max(ys))
bm = bmesh.new(); bm.from_mesh(me)
def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
n = [0, 0, 0]
for v in bm.verts:
    if v.co.z <= 1e-4: continue
    wn = smooth((v.co.x - NX0) / (NX1 - NX0))
    if wn <= 0: continue
    wo = smooth((v.co.x - OX0) / (OX1 - OX0))
    r = math.hypot(v.co.x, v.co.y)
    if 1.45 <= r < 1.7: K, i, old = K155, 0, True
    elif 1.8 <= r < 2.0: K, i, old = K19, 1, True
    elif 2.0 <= r < 2.2: K, i, old = K21, 2, False
    else: continue
    cur = (1 - (1 - K) * wo) if old else 1.0
    tgt = 1 - (1 - K) * max(wn, wo if old else 0)
    if tgt < cur - 1e-6: v.co.z *= tgt / cur; n[i] += 1
assert n[0] >= 4 and n[1] >= 6 and n[2] >= 4, n
bm.to_mesh(me); bm.free(); me.update()
assert abs(max(v.co.z for v in me.vertices) - zmax0) < 1e-6
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
assert (min(xs), max(xs), min(ys), max(ys)) == box0
print('lowered', n)
o['v220'] = 'פרופיל השפה בצפון ובדרום כמו במערב (r1.55 x0.75, r1.9 x0.42, r2.1 x%.2f) – שיפוע אפר במקום קו מתאר זקוף; מראה בלבד (תמיד ב,ב)' % K21
if not test:
    sc['model_version'] = 'v220'
    sc['v220_note'] = 'tapuach_ash_mound: v216 rim profile extended to north/south (x<=+0.3, fade to +0.8) plus r2.1 ring x%.2f; east log contact untouched. Look only.' % K21
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v220', outp)
