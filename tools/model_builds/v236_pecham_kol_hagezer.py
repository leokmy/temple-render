# v236 – סבב הענן 25.12.2026 03:35. מראה בלבד בגזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (ממצא 76, V235a_gizrim_midarom_lemaala, ריצה 51695731012): בצהריים הגזרים העליונים עדיין חומים-אפורים באחידות, כעץ טרי.
#   הסיבה: כתמי הפחם של v235 צרים (מיפוי רעש 0.36–0.52) ומוחלשים בצד העליון (0.45), ומסכת הגחלים כמעט לא נוגעת בפני הגזר העליונים.
# התיקון (בחומר בלבד; עותק maarachah_wood_embers_v236 מן v235):
#   כתמי פחם רחבים על כל הגזר: רעש בקנה 3.0, מיפוי 0.30–0.50, משקל 1.1 x (0.75 + 0.25 x צד תחתון), במקום כתמי v235.
#   קשקשי פחם ("עור תנין"): Voronoi Distance-to-Edge בקנה 14, קווים דקים שמשחירים עוד את אזורי הפחם.
#   אפר אפור (0.16, 0.155, 0.15, בשיעור 0.6; בנוסח ראשון 0.30 נראה כשלג) בכתמים קטנים ונדירים רק בתוך הפחם ורק בפנים הפונות למעלה (נורמל z > 0.3) – כך נראה עץ שבער.
#   פחם מעט כהה יותר (0.007) ובשיעור 0.95 x C. הלהט (Emission) לא השתנה.
# מקור: צורת המערכה הגדולה ורווח בין הגזרים (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז), מערכת קיום האש (ב,ד–ה) – לא משתנות.
#   מראה הפחם והאפר – החלטת עיצוב, מראה בלבד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v236_pecham_kol_hagezer.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v236' and not test: print('already v236'); sys.exit(0)
assert sc.get('model_version') == 'v235', sc.get('model_version')
LOGS = ('fire__logs_T084', 'fire__logs_T089_kiyum')
before = {n: [tuple(v.co) for v in bpy.data.objects[n].data.vertices] for n in LOGS}
OLD = bpy.data.materials['maarachah_wood_embers_v235']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v236'
nt = NEW.node_tree; N = nt.nodes; L = nt.links

ember = N['Math.033']; assert ember.operation == 'ADD'
under = N['Map Range.005']
cap = N['Attribute.006']; assert cap.attribute_name == 'log_cap'
bsdf = N['Principled BSDF']; cm = N['char_mix_v235']
assert bsdf.inputs['Base Color'].links[0].from_node == cm

def math(op, a, b, clamp=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]

tc = N.new('ShaderNodeTexCoord')
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6.0
nz.inputs['Roughness'].default_value = 0.62
L.new(tc.outputs['Object'], nz.inputs['Vector'])
mr = N.new('ShaderNodeMapRange'); mr.clamp = True
mr.inputs['From Min'].default_value = 0.30; mr.inputs['From Max'].default_value = 0.50
L.new(nz.outputs['Fac'], mr.inputs['Value'])
patch = math('MULTIPLY', math('MULTIPLY', mr.outputs['Result'], math('ADD', math('MULTIPLY', under.outputs['Result'], 0.25), 0.75)), 1.1)
C = math('ADD', math('ADD', math('MULTIPLY', ember.outputs[0], 1.8), patch), math('MULTIPLY', cap.outputs['Fac'], 0.7), clamp=True)
C.node.name = 'char_mask_v236'

# קשקשי פחם
vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 14.0
vo.inputs['Randomness'].default_value = 1.0
L.new(tc.outputs['Object'], vo.inputs['Vector'])
crack = N.new('ShaderNodeMapRange'); crack.clamp = True
crack.inputs['From Min'].default_value = 0.0; crack.inputs['From Max'].default_value = 0.06
crack.inputs['To Min'].default_value = 1.0; crack.inputs['To Max'].default_value = 0.0
L.new(vo.outputs['Distance'], crack.inputs['Value'])
crackC = math('MULTIPLY', crack.outputs['Result'], C)

cm.inputs[7].default_value = (0.007, 0.0066, 0.0062, 1.0)
for l in list(cm.inputs['Factor'].links): L.remove(l)
L.new(math('MULTIPLY', C, 0.95), cm.inputs['Factor'])
# מוסיפים שחור בקווים
cm2 = N.new('ShaderNodeMix'); cm2.data_type = 'RGBA'; cm2.blend_type = 'MIX'; cm2.name = 'char_crack_v236'
L.new(math('MULTIPLY', crackC, 0.8), cm2.inputs['Factor'])
L.new(cm.outputs['Result'], cm2.inputs[6]); cm2.inputs[7].default_value = (0.003, 0.003, 0.003, 1.0)
# אפר בפנים העליונות
geo = N.new('ShaderNodeNewGeometry')
sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
up = N.new('ShaderNodeMapRange'); up.clamp = True
up.inputs['From Min'].default_value = 0.3; up.inputs['From Max'].default_value = 0.8
L.new(sep.outputs['Z'], up.inputs['Value'])
nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 11.0; nz2.inputs['Detail'].default_value = 4.0
L.new(tc.outputs['Object'], nz2.inputs['Vector'])
am = N.new('ShaderNodeMapRange'); am.clamp = True
am.inputs['From Min'].default_value = 0.62; am.inputs['From Max'].default_value = 0.70
L.new(nz2.outputs['Fac'], am.inputs['Value'])
ash = math('MULTIPLY', math('MULTIPLY', math('MULTIPLY', am.outputs['Result'], up.outputs['Result']), math('SUBTRACT', C, 0.4, clamp=True)), 1.4, clamp=True)
ash.node.name = 'ash_mask_v236'
cm3 = N.new('ShaderNodeMix'); cm3.data_type = 'RGBA'; cm3.blend_type = 'MIX'; cm3.name = 'ash_mix_v236'
L.new(math('MULTIPLY', ash, 0.6), cm3.inputs['Factor'])
L.new(cm2.outputs['Result'], cm3.inputs[6]); cm3.inputs[7].default_value = (0.16, 0.155, 0.15, 1.0)
L.new(cm3.outputs['Result'], bsdf.inputs['Base Color'])

for n in LOGS:
    o = bpy.data.objects[n]
    for s in o.material_slots:
        if s.material == OLD: s.material = NEW
    assert all(s.material != OLD for s in o.material_slots)
    assert [tuple(v.co) for v in o.data.vertices] == before[n]
    o['v236'] = 'פחם בכתמים רחבים על כל הגזר, קשקשי פחם ואפר אפור בפנים העליונות (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה, ב,ז)'
OLD.use_fake_user = True
if not test:
    sc['model_version'] = 'v236'
    sc['v236_note'] = 'maarachah logs: char patches noise3.0 map0.30-0.50 *1.1*(0.75+0.25*under); char 0.007 by 0.95*C; voronoi edge crack lines (scale 14) black in char; grey ash (0.16, x0.6, noise 0.62-0.70) speckles on up-facing faces inside char. Material copy maarachah_wood_embers_v236, v235 kept (fake user). Vertices unchanged. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v236', outp)
