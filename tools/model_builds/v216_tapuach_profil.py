# v216 – סבב הענן 24.12.2026 08:34. מראה בלבד בתפוח: לא משתנים מקום, גובה מרבי, רוחב או חומר.
# הממצא (ממצא 58, בעין, V215a_tapuach_karov ו-V215a_tapuach_tzafon, 1280x720/64, ריצה 51529023715): במערב ובצפון שפת התפוח
#   עדיין נראית כשפה עבה וזקופה, עם פס חלק של מרקם ועם צל עמוק מתחתיה – כאילו הערמה צפה מעל גג המזבח.
# הסיבה: אחרי v214 הפרופיל במערב (z מקומי לפי רדיוס) הוא 0.75 ב-r1.1, 0.60 ב-r1.55, 0.36 ב-r1.9, 0.03 ב-r2.05 –
#   ירידה של 0.33 אמה ב-0.15 אמה (כ-65°) בין r1.9 ל-r2.05. ה-Subsurf מעגל אותה לבליטה.
# התיקון: בחצי המערבי ובצדדים (x מקומי <= -0.2, במעבר רך עד -0.6) הטבעת r≈1.55 יורדת ל-x0.75 והטבעת r≈1.9 ל-x0.42.
#   הפרופיל: 0.75, ~0.45, ~0.15, 0.03, 0 – שיפוע של 35°–40°, כזווית מנוחה של אפר. במזרח לא נוגעים (הגזרים, תמיד ב,ד).
# מקור: תמיד ב,ב ("והיו צוברין אותו על התפוח"). צורת הערמה – החלטת עיצוב (M073).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v216_tapuach_profil.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os, math
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
K155 = opt('--k155', 0.75); K19 = opt('--k19', 0.42); X0 = -0.2; X1 = -0.6
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v216' and not test: print('already v216'); sys.exit(0)
assert sc.get('model_version') == 'v215', sc.get('model_version')
o = bpy.data.objects['tapuach_ash_mound']; me = o.data
zmax0 = max(v.co.z for v in me.vertices)
bm = bmesh.new(); bm.from_mesh(me)
def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
n = [0, 0]
for v in bm.verts:
    if v.co.z <= 1e-4: continue
    w = smooth((v.co.x - X0) / (X1 - X0))
    if w <= 0: continue
    r = math.hypot(v.co.x, v.co.y)
    if 1.45 <= r < 1.7: v.co.z *= 1 - (1 - K155) * w; n[0] += 1
    elif 1.8 <= r < 2.0: v.co.z *= 1 - (1 - K19) * w; n[1] += 1
assert n[0] >= 6 and n[1] >= 8, n
bm.to_mesh(me); bm.free(); me.update()
assert abs(max(v.co.z for v in me.vertices) - zmax0) < 1e-6
print('lowered', n)
o['v216'] = 'פרופיל השפה במערב ובצדדים: r1.55 x%.2f, r1.9 x%.2f – שיפוע 35°–40° במקום בליטה; מראה בלבד (תמיד ב,ב)' % (K155, K19)
if not test:
    sc['model_version'] = 'v216'
    sc['v216_note'] = 'tapuach_ash_mound: west/side rim profile eased (r1.55 x0.75, r1.9 x0.42) – no bulging lip; east (log contact) untouched. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v216', outp)
