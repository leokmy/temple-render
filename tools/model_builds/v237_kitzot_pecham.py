# v237 – סבב הענן 25.12.2026 04:34. מראה בלבד בקצוות גזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (ממצא 78, V236a_gizrim_darom ו-V236a_gizrim_midarom_lemaala, ריצה 51703608532): גוף הגזרים כהה ומפוחם (v236 עבר),
#   אבל פני הקצה (חתך הגזר) נקיים ובהירים, עם טבעות שנה חדות – כעץ שנוסר עכשיו, לא כגזר שבוער על המערכה.
#   הסיבה: על פני הקצה (log_cap) מסכת הפחם רק 0.7 x 0.95, ולכן צבע הטבעות הבהיר עובר; הבליטה (Bump) של הטבעות נשארת חדה.
# התיקון (בחומר בלבד; עותק maarachah_wood_embers_v237 מן v236):
#   בסוף שרשרת הצבע: ערבוב נוסף אל פחם 0.008 בפני הקצה, בשיעור log_cap x (0.40 + 0.35 x רעש) – הקצה משחיר בכתמים.
#   הבליטה בפני הקצה נחלשת מעט (80%), כדי שסדקי ההתייבשות יישארו. החספוס והלהט (Emission) לא השתנו.
#   A/B מקומי: בנוסח ראשון (0.62+0.30, בליטה 45%, חספוס 0.97) הקצה נראה אפור-חלק כגומי, בלי סדקים – לכן רוכך.
# מקור: צורת המערכה הגדולה ורווח בין הגזרים (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז), מערכת קיום האש (ב,ד–ה) – לא משתנות.
#   מראה הקצה החרוך – החלטת עיצוב, מראה בלבד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v237_kitzot_pecham.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v237' and not test: print('already v237'); sys.exit(0)
assert sc.get('model_version') == 'v236', sc.get('model_version')
LOGS = ('fire__logs_T084', 'fire__logs_T089_kiyum')
before = {n: [tuple(v.co) for v in bpy.data.objects[n].data.vertices] for n in LOGS}
OLD = bpy.data.materials['maarachah_wood_embers_v236']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v237'
nt = NEW.node_tree; N = nt.nodes; L = nt.links
cap = N['Attribute.006']; assert cap.attribute_name == 'log_cap'
bsdf = N['Principled BSDF']; ash = N['ash_mix_v236']
assert bsdf.inputs['Base Color'].links[0].from_node == ash
bump = bsdf.inputs['Normal'].links[0].from_node; assert bump.bl_idname == 'ShaderNodeBump'

def math(op, a, b, clamp=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]

capf = cap.outputs['Fac']
tc = N.new('ShaderNodeTexCoord')
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7.0; nz.inputs['Detail'].default_value = 5.0
L.new(tc.outputs['Object'], nz.inputs['Vector'])
fac = math('MULTIPLY', capf, math('ADD', math('MULTIPLY', nz.outputs['Fac'], 0.35), 0.40), clamp=True)
fac.node.name = 'cap_char_v237'
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'; mx.name = 'cap_char_mix_v237'
L.new(fac, mx.inputs['Factor'])
L.new(ash.outputs['Result'], mx.inputs[6]); mx.inputs[7].default_value = (0.008, 0.0075, 0.007, 1.0)
L.new(mx.outputs['Result'], bsdf.inputs['Base Color'])
# בליטה רכה בקצה
st = bump.inputs['Strength']
if st.links:
    src = st.links[0].from_socket
    L.new(math('MULTIPLY', src, math('SUBTRACT', 1.0, math('MULTIPLY', capf, 0.20))), st)
else:
    L.new(math('MULTIPLY', math('SUBTRACT', 1.0, math('MULTIPLY', capf, 0.20)), st.default_value), st)
for n in LOGS:
    o = bpy.data.objects[n]
    for s in o.material_slots:
        if s.material == OLD: s.material = NEW
    assert all(s.material != OLD for s in o.material_slots)
    assert [tuple(v.co) for v in o.data.vertices] == before[n]
    o['v237'] = 'פני הקצה של הגזרים חרוכים: פחם כהה, טבעות רכות (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה, ב,ז)'
OLD.use_fake_user = True
if not test:
    sc['model_version'] = 'v237'
    sc['v237_note'] = 'maarachah log end caps: final mix to char 0.008 by log_cap*(0.40+0.35*noise7); bump strength *(1-0.20*cap). Material copy maarachah_wood_embers_v237, v236 kept (fake user). Vertices unchanged. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v237', outp)
