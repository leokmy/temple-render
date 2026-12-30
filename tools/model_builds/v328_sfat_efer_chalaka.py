# v328 – סבב הענן 30.12.2026 12:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום קודקוד ושום עצם לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v328_sfat_efer_chalaka.py work/model.blend [--test] [--out X.blend]
#
# ממצא 150 (V327b, ריצה 52723688032): מן הצד, שפת שכבת הגחלים והאפר שמתחת לגזרי המערכה הגדולה
#   (fire__ember_under_logs_v326) נראית משוננת כמדרגות, וכל גרגר אפר בשפה מוקף קו מתאר כהה.
#   הסיבות: (א) בסיס הדעיכה הוא תכונת הקודקוד v326_edge ברשת של 0.1 אמה, שמשולבת ליניארית במשולשים –
#   קווי הגובה שלה שבורים במשולשי הרשת, והגרגר החד (v327) מבליט את השבירה. (ב) השכבה יושבת 0.003 אמה
#   מעל ראש המזבח, וכל גרגר מטיל צל זעיר ומוסט על הסיד – זה קו המתאר הכהה.
#   התיקון (בעצם ובחומר שלו בלבד):
#   1. Subdivision (Catmull-Clark, 2 רמות) בעצם: התכונה v326_edge משתלבת חלק (גבול ההשתלבות, לא ליניארי במשולש).
#      השכבה שטוחה, ולכן הגובה לא משתנה; השפה החיצונית נכנסת מעט פנימה, ושם השקיפות ממילא מלאה.
#   2. עיוות הבסיס פנימה בלבד: מן הבסיס (אחרי מיפוי v327) מופחת רעש בקנה 2.2 ו-7 (עד 0.32 ביחידות בסיס,
#      כ-0.08 אמה) – קו השפה מתפתל באקראי ואינו עוקב אחרי הרשת; אין אפר נראה מחוץ לגבול המקורי.
#   3. מעבר השקיפות של הגרגר רך מעט יותר (0–0.09 במקום 0–0.06), והשער בגבול (על הבסיס הגולמי) נשאר.
#   4. העצם אינו מטיל צל (visible_shadow=False): שכבה שטוחה בעובי אפס 0.003 אמה מעל הסיד; צל הגזרים עליה נשאר.
#   מקורות לשכבה עצמה: ראה v326 (ויקרא ו,ו; משנה תמיד א,ד; רמב"ם תמידין ומוספין ב,א; ב,יב–יג; תמיד ב,ד).
#   קנה הרעש, עומק העיוות ורמת החלוקה – הנחות מודל חזותיות, בלי מקור למידה ובלי טענה למידה.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v328test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v328' and not test: print('already v328'); sys.exit(0)
assert sc.get('model_version') == 'v327', sc.get('model_version')

def snap():
    return {o.name: (tuple(round(c, 5) for c in o.matrix_world.translation), len(o.data.vertices) if o.type == 'MESH' else 0) for o in D.objects}
s0 = snap()
ob = D.objects['fire__ember_under_logs_v326']
co0 = [tuple(v.co) for v in ob.data.vertices]
mat = D.materials['ember_under_logs_v326']; nt = mat.node_tree; N = nt.nodes; L = nt.links
bs = N['Principled BSDF']
tc = next(n for n in N if n.type == 'TEX_COORD')
base = next(n for n in N if n.label == 'v327_base')
al = next(n for n in N if n.label == 'v327_alpha')

# 1. חלוקה חלקה
sd = ob.modifiers.new('v328_chaluka', 'SUBSURF'); sd.subdivision_type = 'CATMULL_CLARK'
sd.levels = 2; sd.render_levels = 2; sd.quality = 3; sd.use_limit_surface = True

# 2. עיוות הבסיס פנימה: wb = base - (0.22*n1 + 0.10*n2), n בתחום 0..1 בערך
n1 = N.new('ShaderNodeTexNoise'); n1.label = 'v328_ivut_gadol'; n1.inputs['Scale'].default_value = 2.2; n1.inputs['Detail'].default_value = 2
n2 = N.new('ShaderNodeTexNoise'); n2.label = 'v328_ivut_dak'; n2.inputs['Scale'].default_value = 7.0; n2.inputs['Detail'].default_value = 3
for n in (n1, n2): L.new(tc.outputs['Object'], n.inputs['Vector'])
w1 = N.new('ShaderNodeMath'); w1.operation = 'MULTIPLY'; L.new(n1.outputs['Fac'], w1.inputs[0]); w1.inputs[1].default_value = 0.22
w2 = N.new('ShaderNodeMath'); w2.operation = 'MULTIPLY_ADD'; L.new(n2.outputs['Fac'], w2.inputs[0]); w2.inputs[1].default_value = 0.10
L.new(w1.outputs['Value'], w2.inputs[2])
wb = N.new('ShaderNodeMath'); wb.operation = 'SUBTRACT'; wb.use_clamp = True; wb.label = 'v328_base_ivut'
L.new(base.outputs['Result'], wb.inputs[0]); L.new(w2.outputs['Value'], wb.inputs[1])
# הבסיס המעוות מחליף את הבסיס בחישוב הגרגר (b1) ובצבע השוליים (inv); השער (gate) נשאר על הבסיס הגולמי
moved = 0
for lk in list(base.outputs['Result'].links):
    tn = lk.to_node
    if tn == wb: continue
    if tn.type == 'MAP_RANGE':  # gate
        continue
    sock = lk.to_socket; L.remove(lk); L.new(wb.outputs['Value'], sock); moved += 1
assert moved == 2, moved

# 3. מעבר רך יותר
al.inputs['From Max'].default_value = 0.09

# 4. בלי צל מן השכבה
ob.visible_shadow = False

assert [tuple(v.co) for v in ob.data.vertices] == co0, 'קודקוד זז'
assert snap() == s0, 'עצם זז'
ob['v328'] = 'שפת השכבה חלקה (Subdivision ועיוות רעש פנימה), בלי צל גרגרים (ממצא 150); מראה בלבד'
if not test: sc['model_version'] = 'v328'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v328 OK ->', outp)
