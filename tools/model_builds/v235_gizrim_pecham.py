# v235 – סבב הענן 25.12.2026 02:35. מראה בלבד בגזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (ממצא 76, V234b_gizrim_darom_shkia, ריצה 51687410182): הגזרים נראים כעצים חתוכים טריים – חומים באחידות, קצוות נקיים.
#   על מערכה בוערת העץ מפוחם ומשחיר סביב הגחלים ובקצוות.
# התיקון (בחומר בלבד; עותק maarachah_wood_embers_v235 מן v234):
#   מסכת פחם C = clamp(1.8 x מסכת הגחלים (Math.033: הסדקים מלמטה + טבעת הקצה) + 0.9 x כתמי רעש (קנה 4.5, מיפוי 0.36–0.52)
#     x (0.45 + 0.55 x צד תחתון, Map Range.005) + 0.7 x פאות הקצה (log_cap)). נוסח ראשון (רק הצד התחתון) כמעט לא נראה ב-A/B.
#   צבע הבסיס מתערבב אל פחם אפור-שחור ניטרלי (0.010, 0.0095, 0.009) בשיעור 0.9 x C (העץ עצמו כבר כהה: 0.02–0.07, חום רווי; בנוסח ב' הפחם ב-0.03 כמעט לא נבדל ממנו); החספוס 0.9 -> 0.9 + 0.08 x C (פחם מט).
#   הלהט (Emission) לא השתנה, ולכן הגחלים בולטות על רקע שחור.
# מקור: צורת המערכה הגדולה ורווח בין הגזרים (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז), מערכת קיום האש (ב,ד–ה) – לא משתנות.
#   מראה הפחם – החלטת עיצוב, מראה בלבד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v235_gizrim_pecham.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v235' and not test: print('already v235'); sys.exit(0)
assert sc.get('model_version') == 'v234', sc.get('model_version')
LOGS = ('fire__logs_T084', 'fire__logs_T089_kiyum')
before = {n: [tuple(v.co) for v in bpy.data.objects[n].data.vertices] for n in LOGS}
OLD = bpy.data.materials['maarachah_wood_embers_v234']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v235'
nt = NEW.node_tree; N = nt.nodes; L = nt.links

ember = N['Math.033']; assert ember.operation == 'ADD'
under = N['Map Range.005']; assert abs(under.inputs['From Min'].default_value - 0.15) < 1e-6
bsdf = N['Principled BSDF']; mix = N['Mix']
assert mix.blend_type == 'MULTIPLY' and bsdf.inputs['Base Color'].links[0].from_node == mix
assert not bsdf.inputs['Roughness'].links

def math(op, a, b, clamp=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]

tc = N.new('ShaderNodeTexCoord')
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4.5; nz.inputs['Detail'].default_value = 5.0
nz.inputs['Roughness'].default_value = 0.6
L.new(tc.outputs['Object'], nz.inputs['Vector'])
mr = N.new('ShaderNodeMapRange'); mr.clamp = True
mr.inputs['From Min'].default_value = 0.36; mr.inputs['From Max'].default_value = 0.52
L.new(nz.outputs['Fac'], mr.inputs['Value'])
cap = N['Attribute.006']; assert cap.attribute_name == 'log_cap'
patch = math('MULTIPLY', math('MULTIPLY', mr.outputs['Result'], math('ADD', math('MULTIPLY', under.outputs['Result'], 0.55), 0.45)), 0.9)
C = math('ADD', math('ADD', math('MULTIPLY', ember.outputs[0], 1.8), patch), math('MULTIPLY', cap.outputs['Fac'], 0.7), clamp=True)
C.node.name = 'char_mask_v235'

cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.blend_type = 'MIX'; cm.name = 'char_mix_v235'
L.new(math('MULTIPLY', C, 0.9), cm.inputs['Factor'])
L.new(mix.outputs['Result'], cm.inputs[6])
cm.inputs[7].default_value = (0.010, 0.0095, 0.009, 1.0)
L.new(cm.outputs['Result'], bsdf.inputs['Base Color'])
L.new(math('ADD', math('MULTIPLY', C, 0.08), 0.9), bsdf.inputs['Roughness'])

for n in LOGS:
    o = bpy.data.objects[n]
    for s in o.material_slots:
        if s.material == OLD: s.material = NEW
    assert all(s.material != OLD for s in o.material_slots)
    assert [tuple(v.co) for v in o.data.vertices] == before[n]
    o['v235'] = 'מסכת פחם: העץ משחיר סביב הגחלים, בפאות הקצה ובכתמים על כל הגזר (יותר בצד התחתון), והפחם מט (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה, ב,ז)'
OLD.use_fake_user = True
if not test:
    sc['model_version'] = 'v235'
    sc['v235_note'] = 'maarachah logs: char mask = clamp(1.8*ember mask + 0.9*noise4.5*(0.45+0.55*underside) + 0.7*log_cap); base color mixed to char (0.010,0.0095,0.009) by 0.9*C, roughness 0.9+0.08*C. Material copy maarachah_wood_embers_v235, v234 material kept (fake user). Vertices unchanged. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v235', outp)
