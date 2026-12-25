# v241 – סבב הענן 25.12.2026 08:35. מראה בלבד: חומר נפח האש שעל המזבח (fire_volume_T104). שום עצם, מידה או מיקום אינם משתנים.
# הממצא (ממצא 81, V240a_esh_boker, ריצה 51733855898): ראשי לשונות האש בגובה כמעט אחיד לאורך כל המערכה, כמו דשא גזום.
# הסיבה: הסף עולה עם הגובה באופן לינארי ואחיד בכל הנפח (Math.006: z x 0.1), וכיפת הגובה (1-z², Math.012) זהה בכל מקום,
#   ולכן כל הלשונות נקטעות באותו גובה.
# התיקון (בחומר בלבד): רעש בתדר נמוך h (קואורדינטות העצם, קנה מידה של גזר עד שניים) משנה את שיפוע הסף:
#   שיפוע = 0.1 + K x (0.5 - h) x 2. היכן ש-h גבוה הסף כמעט אינו עולה – לשון גבוהה; היכן ש-h נמוך הוא עולה מהר – לשון נמוכה.
# מקור: "אש תמיד תוקד על המזבח לא תכבה" (ויקרא ו,ו); שלש המערכות (רמב"ם תמידין ומוספין ב,א; ב,ד; יומא ד,ו) – המערכות,
#   מקומן וגודלן לא השתנו. צורת הלהבה – החלטת עיצוב (מראה בלבד).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v241_gova_lehavot.py work/model.blend [--test] [--out X.blend]
#        [--k 0.25 --s 0.5]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def opt(n, d): return float(args[args.index(n) + 1]) if n in args else d
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
K, S = opt('--k', 0.25), opt('--s', 0.5)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v241' and not test: print('already v241'); sys.exit(0)
assert sc.get('model_version') == 'v240', sc.get('model_version')
m = bpy.data.materials['fire_volume_T104']; T = m.node_tree; N = T.nodes
m6, m7 = N['Math.006'], N['Math.007']
assert m6.operation == 'MULTIPLY' and abs(m6.inputs[1].default_value - 0.1) < 1e-6 and not m6.inputs[1].is_linked
assert m7.inputs[1].links[0].from_node == m6
def math(op, a=None, b=None, clamp=False, name=None):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp; n.name = n.label = name
    for i, v in ((0, a), (1, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: T.links.new(v, n.inputs[i])
    return n
nz = N.new('ShaderNodeTexNoise'); nz.name = nz.label = 'v241_gova'
nz.inputs['Scale'].default_value = S; nz.inputs['Detail'].default_value = 1.0
nz.inputs['Roughness'].default_value = 0.5; nz.inputs['Distortion'].default_value = 0.0
T.links.new(N['Texture Coordinate'].outputs['Object'], nz.inputs['Vector'])
# h סביב 0.5; מתיחה פי 2.5 כדי שיהיה טווח אמיתי בין לשונות גבוהות לנמוכות
c = math('SUBTRACT', 0.5, nz.outputs['Fac'], False, 'v241_c')        # 0.5 - h
sl = math('MULTIPLY', c.outputs[0], 2.0 * 2.5 * K, False, 'v241_k')   # K x (0.5-h) x 2 x 2.5
slope = math('ADD', 0.1, sl.outputs[0], False, 'v241_slope')
slope.use_clamp = False
z = N['Separate XYZ'].outputs['Z']
T.links.new(slope.outputs[0], m6.inputs[1])
vols = [o for o in bpy.data.objects if o.type == 'MESH' and any(s.material == m for s in o.material_slots)]
snap = {o.name: (tuple(o.matrix_world.translation), tuple(o.dimensions), len(o.data.vertices)) for o in vols}
print('objects with fire_volume_T104:', sorted(snap))
m['v241'] = 'גובה הלהבות משתנה: שיפוע הסף 0.1 + %.2f x (0.5-h) x 5, רעש בקנה %.2f (מראה בלבד; ממצא 81)' % (K, S)
for o in vols: assert snap[o.name] == (tuple(o.matrix_world.translation), tuple(o.dimensions), len(o.data.vertices))
if not test:
    sc['model_version'] = 'v241'
    sc['v241_note'] = 'fire_volume_T104 material only: threshold height slope 0.1 -> 0.1 + %.2f*(0.5-h)*5, h = low-frequency noise (object coords, scale %.2f). Look only; no object or measure changed.' % (K, S)
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v241' if not test else 'test', outp)
