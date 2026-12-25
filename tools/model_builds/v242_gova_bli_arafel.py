# v242 – סבב הענן 25.12.2026 08:35 (המשך). מראה בלבד: חומר נפח האש שעל המזבח (fire_volume_T104). שום עצם, מידה או מיקום אינם משתנים.
# הממצא (ממצא 82, V241a_esh_tzohorayim, ריצה 51741521849): בצהריים הלשונות הגבוהות של v241 נראות ככתמי ערפל כתום רך על הכותל
#   הרחוק, ולא כלשונות.
# הסיבה: ב-v241 שיפוע הסף (0.1 + 1.25 x (0.5-h)) נעשה שלילי היכן ש-h גבוה, ושם הסף יורד עם הגובה – כל העמוד עובר אותו
#   ונעשה נפח צפוף אחיד (ערפל) עד כיפת הנפח.
# התיקון (בחומר בלבד): השיפוע לא יורד מתחת ל-MIN: שיפוע = max(MIN, 0.1 + 1.25 x (0.5-h)). הסף תמיד עולה עם הגובה, ולכן גם
#   הלשון הגבוהה נגמרת בפסגות רעש ולא בערפל; השונות בגובה בין הלשונות נשארת.
# מקור: ויקרא ו,ו; רמב"ם תמידין ומוספין ב,א; ב,ד; יומא ד,ו – המערכות לא שונו. צורת הלהבה – החלטת עיצוב (מראה בלבד).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v242_gova_bli_arafel.py work/model.blend [--test] [--out X.blend] [--min 0.04]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def opt(n, d): return float(args[args.index(n) + 1]) if n in args else d
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
MIN = opt('--min', 0.04)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v242' and not test: print('already v242'); sys.exit(0)
assert sc.get('model_version') == 'v241', sc.get('model_version')
m = bpy.data.materials['fire_volume_T104']; T = m.node_tree; N = T.nodes
sl, m6 = N['v241_slope'], N['Math.006']
assert m6.inputs[1].links[0].from_node == sl
mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.name = mx.label = 'v242_min'
T.links.new(sl.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = MIN
T.links.new(mx.outputs[0], m6.inputs[1])
vols = [o for o in bpy.data.objects if o.type == 'MESH' and any(s.material == m for s in o.material_slots)]
snap = {o.name: (tuple(o.matrix_world.translation), tuple(o.dimensions), len(o.data.vertices)) for o in vols}
m['v242'] = 'שיפוע הסף לא יורד מתחת ל-%.2f – בלי ערפל בלשונות הגבוהות (מראה בלבד; ממצא 82)' % MIN
for o in vols: assert snap[o.name] == (tuple(o.matrix_world.translation), tuple(o.dimensions), len(o.data.vertices))
if not test:
    sc['model_version'] = 'v242'
    sc['v242_note'] = 'fire_volume_T104 material only: threshold height slope clamped to >= %.2f (v241 slope went negative and filled tall tongues as fog). Look only; no object or measure changed.' % MIN
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v242' if not test else 'test', outp)
