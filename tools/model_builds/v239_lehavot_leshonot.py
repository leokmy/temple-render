# v239 – סבב הענן 25.12.2026 06:35. מראה בלבד: חומר נפח האש שעל המזבח (fire_volume_T104). שום עצם, מידה או מיקום אינם משתנים.
# הממצא (ממצא 79, V238a_esh_boker, ריצה 51719002928): בבוקר נפח האש נראה כערפל כתום אחיד שעוטף את הגזרים, ולא כלהבות.
# הסיבה: צפיפות הנפח היא (רעש - סף) x 8 – ניגוד נמוך, ולכן כמעט כל הנפח מעט צפוף; הרעש בקנה מידה גס (1.6) ומתוח
#   מעט בגובה (0.75), ולכן אין לשונות נפרדות. הפליטה (55 x צפיפות) מפוזרת על כל הנפח כאובך.
# התיקון (בחומר בלבד; הערכים נבחרו ב-A/B מקומי, 6 נוסחים): ניגוד הסף 8 -> 40, הסף בתחתית 0.27 -> 0.47 (קרוב לחציון הרעש 0.5),
#   עליית הסף עם הגובה 0.3 -> 0.1 – הנפח מתפרק ללשונות עם רווחים שקופים;
#   קנה המידה של הרעש (1.6,1.6,0.75) -> (3,3,0.4) – לשונות צרות ומתוחות כלפי מעלה; הפליטה והצפיפות מותאמות
#   כך שליבת הלהבה נשארת בבהירות דומה (פליטה 55 -> 130, צפיפות 0.4 -> 0.2);
#   ברמפת הצבע: האמצע (1,0.38,0.06) -> (1,0.30,0.035) והקצה החם (1,0.86,0.55) -> (1,0.62,0.16) – רווי ולא אפרסקי.
# מקור: "אש תמיד תוקד על המזבח לא תכבה" (ויקרא ו,ו); "ועצים בוערים... שלש מערכות" (רמב"ם תמידין ומוספין ב,א; ב,ד;
#   יומא ד,ו) – האש בוערת תמיד; המערכות, מקומן וגודלן לא השתנו. צורת הלהבה – החלטת עיצוב (מראה בלבד).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v239_lehavot_leshonot.py work/model.blend [--test] [--out X.blend]
#        [--k 40 --t 0.47 --sl 0.1 --xy 3 --z 0.4 --e 130 --d 0.2] [--ramp]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def opt(n, d): return float(args[args.index(n) + 1]) if n in args else d
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
K, T, XY, Z, E, D, SL = opt('--k', 40), opt('--t', 0.47), opt('--xy', 3.0), opt('--z', 0.4), opt('--e', 130), opt('--d', 0.2), opt('--sl', 0.1)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v239' and not test: print('already v239'); sys.exit(0)
assert sc.get('model_version') == 'v238', sc.get('model_version')
m = bpy.data.materials['fire_volume_T104']; N = m.node_tree.nodes
def setv(node, idx, old, new):
    s = N[node].inputs[idx]; assert not s.is_linked and abs(s.default_value - old) < 1e-3, (node, s.default_value); s.default_value = new
setv('Math.009', 1, 8.0, K)       # ניגוד הסף
setv('Math.007', 0, 0.27, T)      # הסף בתחתית
setv('Math.006', 1, 0.3, SL)      # עליית הסף עם הגובה
setv('Math.026', 1, 55.0, E)      # עוצמת הפליטה
setv('Math.027', 1, 0.4, D)       # צפיפות
RAMP = '--ramp' in args or not test
if RAMP:   # צבע: בליבה צהוב-כתום רווי במקום אפרסק בהיר (ביום הלהבה נראית רוויה מול האבן הלבנה)
    el = N['Color Ramp'].color_ramp.elements
    assert [round(e.position, 2) for e in el] == [0.0, 0.55, 1.0]
    assert tuple(round(c, 2) for c in el[2].color) == (1.0, 0.86, 0.55, 1.0), tuple(el[2].color)
    el[1].color = (1.0, 0.30, 0.035, 1.0); el[2].color = (1.0, 0.62, 0.16, 1.0)
mp = N['Mapping'].inputs['Scale']
assert tuple(round(x, 3) for x in mp.default_value) == (1.6, 1.6, 0.75), tuple(mp.default_value)
mp.default_value = (XY, XY, Z)
vols = [o for o in bpy.data.objects if o.type == 'MESH' and any(s.material == m for s in o.material_slots)]
snap = {o.name: (tuple(o.matrix_world.translation), tuple(o.dimensions), len(o.data.vertices)) for o in vols}
print('objects with fire_volume_T104:', sorted(snap))
m['v239'] = 'לשונות אש: ניגוד %.0f, סף %.2f, רעש (%.1f,%.1f,%.2f), פליטה %.0f, צפיפות %.2f (מראה בלבד; ממצא 79)' % (K, T, XY, XY, Z, E, D)
for o in vols: assert snap[o.name] == (tuple(o.matrix_world.translation), tuple(o.dimensions), len(o.data.vertices))
if not test:
    sc['model_version'] = 'v239'
    sc['v239_note'] = 'fire_volume_T104 material only: ramp mid/hot more saturated, threshold contrast 8->%.0f, threshold 0.27->%.2f, noise scale (1.6,1.6,0.75)->(%.1f,%.1f,%.2f), emission 55->%.0f, density 0.4->%.2f. Look only; no object or measure changed.' % (K, T, XY, XY, Z, E, D)
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v239' if not test else 'test', outp)
