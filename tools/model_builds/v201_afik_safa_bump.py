# v201 – סבב הענן 22.12.2026 16:35. מראה בלבד: שום קודקוד, מידה, מקום או שם עצם לא השתנו – רק צמתים בחומר bayit_marble_white
#   (כותלי הבית, האולם והתאים), ומחרוזת תיעוד אחת בחומר.
# "אפיק שפה ועייל שפה" (בבלי סוכה נא,ב; בבא בתרא ד,א – בנין הורדוס), ורש"י (סוכה נא,ב): "אפיק שפה – שורה של אבנים נכנסה ושורה יוצאה"
#   (אומת מול data/texts/Rashi_on_Sukkah.json). זו הבא בתור מסבב 15:35.
# הכרעה: מראה בלבד, בלי שינוי עובי הכותל. אין במקורות שיעור לבליטה, ועובי הכתלים (מידות ד,ז) נעול ב-measure_guard.
#   לכן הבליטה נעשית ב-Bump בחומר בלבד (נורמל, לא תזוזה): הנדבך הזוגי (מרמרא, הלבן לפי v200) "יוצא", והאי-זוגי (שישא) "נכנס".
#   איזה נדבך יוצא – פירוש הפרויקט. טעם הגמרא (סוכה נא,ב): "כי היכי דלקבל סידא"; הורדוס "סבר למשעייה בדהבא" ורבנן אמרו "שבקיה" – בלי ציפוי זהב, ולכן האבן חשופה בלי זהב בכתלים מבחוץ. עומק המראה DIST (ברירת מחדל 0.08 אמה, כ-4 ס"מ) ורוחב השיפוע EDGE (0.06 אמה; חצי מזה בכל שפה). A/B מקומי 640x360/16 במעבר שמאחורי הבית: 0 / 0.04 / 0.08 – ב-0.04 כמעט לא נראה בצל, ב-0.08 קו צל דק מתחת לנדבך היוצא; נבחר 0.08.
#   רק בפאות זקופות (Math.012 = |nz|<0.5), כדי שהגגות לא יושפעו.
# המימוש: t = fract((z-0.06)/2) – המקום בתוך הנדבך (Math.005 כבר מחשב (z-0.06)/2); e = clamp(min(t,1-t)/(EDGE/2));
#   height = (1-זוגיות) × e × זקוף → Bump (Distance DIST) → Normal של Principled BSDF.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v201_afik_safa_bump.py work/model.blend [--test] [--out X.blend] [--dist 0.08] [--edge 0.06]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
DIST = float(args[args.index('--dist') + 1]) if '--dist' in args else 0.08
EDGE = float(args[args.index('--edge') + 1]) if '--edge' in args else 0.06
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v201' and not test: print('already v201'); sys.exit(0)
assert sc.get('model_version') == 'v200', sc.get('model_version')

m = bpy.data.materials['bayit_marble_white']
nt = m.node_tree; N = nt.nodes; L = nt.links
div, par, vert = N['Math.005'], N['Math.007'], N['Math.012']
assert div.operation == 'DIVIDE' and abs(div.inputs[1].default_value - 2.0) < 1e-6
assert par.operation == 'FLOORED_MODULO' and vert.operation == 'LESS_THAN'
bsdf = N['Principled BSDF']
assert not bsdf.inputs['Normal'].is_linked
x0, y0 = div.location.x, div.location.y - 500
def math(op, a=None, b=None, name='', clamp=False, dx=0):
    n = N.new('ShaderNodeMath'); n.operation = op; n.name = n.label = 'v201_' + name
    n.location = (x0 + dx, y0); n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n
t = math('FRACT', div.outputs[0], name='t', dx=0)
omt = math('SUBTRACT', 1.0, t.outputs[0], name='1mt', dx=160)
mn = math('MINIMUM', t.outputs[0], omt.outputs[0], name='min', dx=320)
e = math('DIVIDE', mn.outputs[0], (EDGE / 2.0) / 2.0, name='edge', clamp=True, dx=480)  # EDGE/2 אמה בכל שפה; t ביחידות של נדבך (2 אמות)
out = math('SUBTRACT', 1.0, par.outputs[0], name='yotze', dx=640)
h1 = math('MULTIPLY', e.outputs[0], out.outputs[0], name='h1', dx=800)
h = math('MULTIPLY', h1.outputs[0], vert.outputs[0], name='height', dx=960)
bump = N.new('ShaderNodeBump'); bump.name = bump.label = 'v201_afik_safa'
bump.location = (x0 + 1120, y0)
bump.inputs['Strength'].default_value = 1.0
bump.inputs['Distance'].default_value = DIST
L.new(h.outputs[0], bump.inputs['Height'])
L.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
m['v201'] = ('"אפיק שפה ועייל שפה" (סוכה נא,ב; רש"י: "שורה של אבנים נכנסה ושורה יוצאה") – Bump בלבד, בלי שינוי עובי הכותל; '
             'הנדבך הלבן יוצא (פירוש הפרויקט); עומק מראה %.3f אמה, שיפוע %.3f אמה; מראה בלבד' % (DIST, EDGE))
if not test:
    sc['model_version'] = 'v201'

TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v201', outp, DIST, EDGE)
