# v233 – סבב הענן 24.12.2026 23:34. מראה בלבד בגזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (ממצא 74, הבודק ובעין ב-V232a, ריצה 51663300731): הפסים הכתומים-זוהרים (הגחלים בסדקים) חוזרים באותה תבנית
#   ובאותה עוצמה לאורך כל הגזרים, ולכן נראים כדוגמה מודפסת ולא כגחלים.
# הסיבה: עוצמת הלהט לכל גזר היא (1-log_var) במיפוי 0.55–1.35 בלבד – כל הגזרים לוהטים, ולאורך כל הגזר באותה מידה.
# התיקון (בחומר בלבד; עותק maarachah_wood_embers_v233):
#   1. גורם לכל גזר שאינו קשור לגוון: fract(log_var*7.31+0.17), במיפוי 0.08–1.0 בחזקת 1.6 – כשליש מן הגזרים כמעט לא לוהטים.
#   2. גורם לאורך הגזר: רעש בקנה 0.9 על המרחק לאורך הציר (log_a) עם היסט לכל גזר, במיפוי 0.42–0.72 -> 0–1 –
#      הלהט מופיע בכתמים, בחלקים מן הגזר, ולא לכל אורכו.
#   3. המקדם הכללי של הלהט 6 -> 5.
# העיקום האחיד של הגזר העליון (חלק א של ממצא 74) לא טופל כאן: זה גאומטריה, ומחייב בדיקה מול measure_guard. נשאר לסבב הבא.
# מקור: צורת המערכה הגדולה ורווח בין הגזרים (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז), מערכת קיום האש (ב,ד–ה) – לא משתנות.
#   מראה הגחלים – החלטת עיצוב, מראה בלבד (אין מקור למראה העצים).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v233_gizrim_gechalim_shonim.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v233' and not test: print('already v233'); sys.exit(0)
assert sc.get('model_version') == 'v232', sc.get('model_version')
LOGS = ('fire__logs_T084', 'fire__logs_T089_kiyum')
before = {n: [tuple(v.co) for v in bpy.data.objects[n].data.vertices] for n in LOGS}
OLD = bpy.data.materials['maarachah_wood_embers_v229']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v233'
nt = NEW.node_tree; N = nt.nodes; L = nt.links

def one(lst, what):
    assert len(lst) == 1, (what, len(lst)); return lst[0]
def m(op, a, b, clamp=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
def attr(name, kind='Fac'):
    a = N.new('ShaderNodeAttribute'); a.attribute_name = name; a.attribute_type = 'GEOMETRY'
    return a.outputs[kind]

bs = one([n for n in N if n.bl_idname == 'ShaderNodeBsdfPrincipled'], 'bsdf')
es = bs.inputs['Emission Strength']
src = es.links[0].from_socket
# 3. המקדם הכללי 6 -> 5
k6 = one([n for n in N if n.bl_idname == 'ShaderNodeMath' and n.operation == 'MULTIPLY' and not n.inputs[1].links
          and abs(n.inputs[1].default_value - 6.0) < 1e-6], 'emission x6')
k6.inputs[1].default_value = 5.0
# 1. גורם לכל גזר
lv = attr('log_var')
h = m('FRACT', m('ADD', m('MULTIPLY', lv, 7.31), 0.17), 0.0)
per = m('ADD', m('MULTIPLY', m('POWER', h, 1.6), 0.92), 0.08)
# 2. גורם לאורך הגזר: המרחק לאורך הציר = dot(P_obj - log_c, log_a)
tc = N.new('ShaderNodeTexCoord')
d = N.new('ShaderNodeVectorMath'); d.operation = 'SUBTRACT'
L.new(tc.outputs['Object'], d.inputs[0]); L.new(attr('log_c', 'Vector'), d.inputs[1])
ax = N.new('ShaderNodeVectorMath'); ax.operation = 'DOT_PRODUCT'
L.new(d.outputs['Vector'], ax.inputs[0]); L.new(attr('log_a', 'Vector'), ax.inputs[1])
cx = N.new('ShaderNodeCombineXYZ')
L.new(ax.outputs['Value'], cx.inputs['X'])
L.new(m('MULTIPLY', lv, 53.0), cx.inputs['Y'])
nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '3D'
nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 1.0
L.new(cx.outputs['Vector'], nz.inputs['Vector'])
mr = N.new('ShaderNodeMapRange'); mr.clamp = True
mr.inputs['From Min'].default_value = 0.42; mr.inputs['From Max'].default_value = 0.72
L.new(nz.outputs['Fac'], mr.inputs['Value'])
along = m('MULTIPLY', mr.outputs['Result'], mr.outputs['Result'])
out = m('MULTIPLY', m('MULTIPLY', src, per), along)
L.new(out, es)

for n in LOGS:
    o = bpy.data.objects[n]
    for s in o.material_slots:
        if s.material == OLD: s.material = NEW
    assert all(s.material != OLD for s in o.material_slots)
    assert [tuple(v.co) for v in o.data.vertices] == before[n]
    o['v233'] = 'הלהט בסדקים שונה מגזר לגזר (כשליש כמעט בלי להט) ומופיע בכתמים לאורך הגזר ולא לכל אורכו (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה, ב,ז)'
OLD.use_fake_user = True
if not test:
    sc['model_version'] = 'v233'
    sc['v233_note'] = 'maarachah logs: ember emission now x per-log factor (fract(log_var*7.31+.17)^1.6 -> 0.08..1) x patchy noise along the log axis (scale 0.9); global factor 6->5. Material copy maarachah_wood_embers_v233, old v229 material kept (fake user). Vertices unchanged. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v233', outp)
