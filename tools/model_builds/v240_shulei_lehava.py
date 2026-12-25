# v240 – סבב הענן 25.12.2026 07:35. מראה בלבד: חומר נפח האש שעל המזבח (fire_volume_T104). שום עצם, מידה או מיקום אינם משתנים.
# הממצא (ממצא 80, V239a_esh_tzohorayim, ריצה 51727164056): בצהריים מקרוב הלשונות נראות כווילון מסורק אחיד, וקצה הנפח האחורי
#   נראה כקו ישר.
# הסיבה: (1) הרעש מתוח מאוד בגובה (Mapping z=0.4) ובלי עיוות (Distortion 0), ולכן כל הלשונות מקבילות ושוות – "מסרק".
#   (2) מסכת השוליים (min(x,1-x,y,1-y) x 6, Math.005) כופלת את (רעש-סף) x 40; בניגוד 40 כל ערך מעט חיובי נעשה צפוף,
#   ולכן הנפח נקטע בחדות בדיוק בדופן התיבה – קו ישר.
# התיקון (בחומר בלבד): (1) Distortion 0 -> DIST ו-z 0.4 -> Z – הלשונות מתפתלות ושונות זו מזו;
#   (2) הסף עולה ליד השוליים: סף += (1 - clamp(שוליים x 6 / W)) x P – ליד הדופן רק פסגות הרעש עוברות את הסף, כך שגבול
#   האש נקבע ברעש (קרוע ולא ישר), והנפח מתדלדל לפני הדופן.
# מקור: "אש תמיד תוקד על המזבח לא תכבה" (ויקרא ו,ו); שלש המערכות (רמב"ם תמידין ומוספין ב,א; ב,ד; יומא ד,ו) – המערכות,
#   מקומן וגודלן לא השתנו. צורת הלהבה – החלטת עיצוב (מראה בלבד).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v240_shulei_lehava.py work/model.blend [--test] [--out X.blend]
#        [--dist 0.9 --z 0.6 --w 1.5 --p 0.3]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def opt(n, d): return float(args[args.index(n) + 1]) if n in args else d
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
DIST, Z, W, P = opt('--dist', 0.9), opt('--z', 0.6), opt('--w', 1.5), opt('--p', 0.3)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v240' and not test: print('already v240'); sys.exit(0)
assert sc.get('model_version') == 'v239', sc.get('model_version')
m = bpy.data.materials['fire_volume_T104']; T = m.node_tree; N = T.nodes
nz = N['Noise Texture'].inputs['Distortion']; assert not nz.is_linked and abs(nz.default_value) < 1e-6; nz.default_value = DIST
mp = N['Mapping'].inputs['Scale']
assert tuple(round(x, 3) for x in mp.default_value) == (3.0, 3.0, 0.4), tuple(mp.default_value)
mp.default_value = (3.0, 3.0, Z)
# (2) עליית הסף ליד השוליים: edge = clamp(Math.005 / W); pen = (1-edge) x P; thr = Math.007 + pen
m5, m7, m8 = N['Math.005'], N['Math.007'], N['Math.008']
assert m8.inputs[1].links[0].from_node == m7
def math(op, a=None, b=None, clamp=False, name=None):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp; n.name = n.label = name
    for i, v in ((0, a), (1, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: T.links.new(v, n.inputs[i])
    return n
e = math('DIVIDE', m5.outputs[0], W, True, 'v240_edge')
inv = math('SUBTRACT', 1.0, e.outputs[0], False, 'v240_inv')
pen = math('MULTIPLY', inv.outputs[0], P, False, 'v240_pen')
thr = math('ADD', m7.outputs[0], pen.outputs[0], False, 'v240_thr')
T.links.new(thr.outputs[0], m8.inputs[1])
vols = [o for o in bpy.data.objects if o.type == 'MESH' and any(s.material == m for s in o.material_slots)]
snap = {o.name: (tuple(o.matrix_world.translation), tuple(o.dimensions), len(o.data.vertices)) for o in vols}
print('objects with fire_volume_T104:', sorted(snap))
m['v240'] = 'שולי הלהבה: עיוות %.2f, z %.2f, סף השוליים +%.2f ברוחב %.2f (מראה בלבד; ממצא 80)' % (DIST, Z, P, W)
for o in vols: assert snap[o.name] == (tuple(o.matrix_world.translation), tuple(o.dimensions), len(o.data.vertices))
if not test:
    sc['model_version'] = 'v240'
    sc['v240_note'] = 'fire_volume_T104 material only: noise distortion 0->%.2f, mapping z 0.4->%.2f, threshold raised near volume edges by (1-clamp(edge/%.2f))*%.2f. Look only; no object or measure changed.' % (DIST, Z, W, P)
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v240' if not test else 'test', outp)
