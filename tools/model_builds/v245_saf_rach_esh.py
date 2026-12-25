# v245 – סבב הענן 25.12.2026 14:35. מראה בלבד: חומר נפח האש שעל המזבח (fire_volume_T104). שום עצם, מידה או מיקום אינם משתנים.
# הממצא (ממצא 83, V244a_gizrim_midarom_lemaala, ריצה 51771749023, x≈450–850, y≈150–450): מלמעלה הלהבות בין הגזרים נראות
#   כיריעות שקופות בשורות מדורגות חוזרות.
# הסיבה (סבב 13:35 שלל את מדרגות הצעידה בנפח – A/B זהה): הצפיפות היא clamp((רעש - סף) x 40) (Math.009) – סף כמעט קשה, ברוחב
#   0.025 ביחידות הרעש. על רעש שמתוח פי 5 בגובה (Mapping 3,3,0.6) משטחי הסף נעשים דפנות חדות, ומלמעלה רואים אותן כיריעות.
# התיקון (בחומר בלבד): במקום Math.009 – Map Range מסוג SMOOTHSTEP מ-[0, SOFT] אל [0,1] (ברירת מחדל SOFT 0.06),
#   הצפיפות (Math.027) והפליטה (Math.026) מוכפלות ב-DENS ו-EMIS כדי לפצות על השוליים הדלילים, ומיפוי הרעש בגובה 0.6 -> Z
#   (פחות מתיחה – פחות 'שערות' ארוכות ומקבילות). A/B מקומי: SOFT 0.10 בלי פיצוי – האש חלשה ועדיין מפוספסת.
# מקור: ויקרא ו,ו; רמב"ם תמידין ומוספין ב,א; ב,ד; יומא ד,ו – המערכות לא שונו. צורת הלהבה – החלטת עיצוב (מראה בלבד).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v245_saf_rach_esh.py work/model.blend [--test] [--out X.blend] [--soft 0.06] [--dens 1.3] [--emis 1.25] [--z 0.8]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def opt(n, d): return float(args[args.index(n) + 1]) if n in args else d
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
SOFT, DENS, EMIS, Z = opt('--soft', 0.06), opt('--dens', 1.3), opt('--emis', 1.25), opt('--z', 0.8)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v245' and not test: print('already v245'); sys.exit(0)
assert sc.get('model_version') == 'v244', sc.get('model_version')
m = bpy.data.materials['fire_volume_T104']; T = m.node_tree; N = T.nodes
m8, m9, m10, m27 = N['Math.008'], N['Math.009'], N['Math.010'], N['Math.027']
assert m9.inputs[0].links[0].from_node == m8 and abs(m9.inputs[1].default_value - 40.0) < 1e-6
assert m10.inputs[0].links[0].from_node == m9 and abs(m27.inputs[1].default_value - 0.2) < 1e-6
mr = N.new('ShaderNodeMapRange'); mr.name = mr.label = 'v245_soft'
mr.interpolation_type = 'SMOOTHSTEP'; mr.clamp = True
mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = SOFT
mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 1.0
T.links.new(m8.outputs[0], mr.inputs['Value'])
T.links.new(mr.outputs['Result'], m10.inputs[0])
m9.label = 'archived_v244 (unused)'
m27.inputs[1].default_value = 0.2 * DENS
m26 = N['Math.026']; assert abs(m26.inputs[1].default_value - 130.0) < 1e-6; m26.inputs[1].default_value = 130.0 * EMIS
mp = N['Mapping'].inputs['Scale']; assert tuple(round(x, 3) for x in mp.default_value) == (3.0, 3.0, 0.6); mp.default_value = (3.0, 3.0, Z)
vols = [o for o in bpy.data.objects if o.type == 'MESH' and any(s.material == m for s in o.material_slots)]
snap = {o.name: (tuple(o.matrix_world.translation), tuple(o.dimensions), len(o.data.vertices)) for o in vols}
m['v245'] = 'סף רך בפליטת האש: smoothstep ברוחב %.2f במקום x40, צפיפות x%.2f, פליטה x%.2f, מיפוי z %.2f (מראה בלבד; ממצא 83)' % (SOFT, DENS, EMIS, Z)
for o in vols: assert snap[o.name] == (tuple(o.matrix_world.translation), tuple(o.dimensions), len(o.data.vertices))
if not test:
    sc['model_version'] = 'v245'
    sc['v245_note'] = 'fire_volume_T104 material only: hard density threshold clamp((n-thr)*40) replaced by smoothstep over [0,%.2f]; density x%.2f, emission x%.2f, mapping z 0.6->%.2f. Look only; no object or measure changed.' % (SOFT, DENS, EMIS, Z)
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v245' if not test else 'test', outp)
