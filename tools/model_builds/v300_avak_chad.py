# v300 – סבב הענן 29.12.2026 03:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v300_avak_chad.py work/model.blend [--test] [--out X.blend]
#        [--scale 26] [--lo 0.6] [--hi 0.64] [--avak 0.18] [--sedek 0.55]
#
# ממצא 133 (ענן 29.12 02:35, V299c): בשמש גבוהה כתמי אבק האפר על חתכי הגזרים נראים כערפל לבנבן ורך.
#   הסיבה: v299_avak_mask – רעש בקנה 9 ומעבר רך 0.5–0.68, עד 0.35: כתמים גדולים ומטושטשים כאדים.
#   התיקון (בחומר maarachah_wood_embers_v299 עצמו – ממשיכים אותו):
#   (1) כתמי האבק: קנה --scale, מעבר חד --lo..--hi, עד --avak. גרגרי אפר קטנים וחדים במקום ערפל.
#   (2) סדקי פחם דקים בחתך (Voronoi Distance to Edge, קנה 16, קווים 0.008–0.022, מעוותים ברעש): הצבע ×(1 − --sedek) בתוך הסדק, ורק בחתך (log_cap).
#       עץ שנשרף בקצהו נסדק בסדקים רדיאליים ובמשבצות – "עור תנין" של פחם.
#   (3) הערת הבודק 2 (v299): fire__logs_T089_kiyum (עצי הקיום) עובר גם הוא לחומר v299/v300 – באותו גובה (z 24.84–25.78)
#       ועם אותה תכונת log_cap, ולכן "קרבה לגחלים" נכונה גם שם. maarachah_wood_embers_v237 נשאר בקובץ.
#   מקורות: עצי המערכה ומערכה שנייה של קטורת – תמיד ב,ב–ה; רמב"ם תמידין ומוספין ב,ד–ח, יב–יג.
#   מערכת קיום האש – יומא ד,ו (ר"מ: ארבע; ר"י: שלוש; ר"י: שתיים); הרמב"ם ב,ד–ה פוסק שלוש, ומקומה לבחירה (ב,ט) – כמו measures.json.
#   הגוון והסדקים – הנחת מודל חזותית.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
SC = arg('--scale', 26); LO = arg('--lo', 0.6); HI = arg('--hi', 0.64); AVK = arg('--avak', 0.18); SDK = arg('--sedek', 0.55)
assert 12 <= SC <= 60 and 0.4 <= LO < HI <= 0.9 and 0 <= AVK <= 0.35 and 0 <= SDK <= 0.8
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v300' and not test: print('already v300'); sys.exit(0)
assert sc.get('model_version') == 'v299', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v299']
nt = m.node_tree; N = nt.nodes; L = nt.links
# (1)
nz = N['v299_avak_noise']; mr = N['v299_avak_mask']
nz.inputs['Scale'].default_value = SC; nz.inputs['Detail'].default_value = 6.0
mr.inputs['From Min'].default_value = LO; mr.inputs['From Max'].default_value = HI
mr.inputs['To Max'].default_value = AVK
# (2) סדקים: לפני ערבוב האבק (האבק יושב גם בסדק – אפר נאסף בסדקים)
av = N['v299_avak_mix']; attr = N['v299_cap']; tc = N['v299_tc']
if 'v300_sedek_vor' not in N:
    src = av.inputs[6].links[0].from_socket
    vor = N.new('ShaderNodeTexVoronoi'); vor.name = 'v300_sedek_vor'
    vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 16.0
    vor.inputs['Randomness'].default_value = 0.9
    wn = N.new('ShaderNodeTexNoise'); wn.name = 'v300_sedek_ivut'; wn.inputs['Scale'].default_value = 3.0
    L.new(tc.outputs['Object'], wn.inputs['Vector'])
    wm = N.new('ShaderNodeVectorMath'); wm.name = 'v300_sedek_add'; wm.operation = 'MULTIPLY_ADD'
    wm.inputs[1].default_value = (0.12, 0.12, 0.12)
    L.new(wn.outputs['Color'], wm.inputs[0]); L.new(tc.outputs['Object'], wm.inputs[2])
    L.new(wm.outputs[0], vor.inputs['Vector'])
    ln = N.new('ShaderNodeMapRange'); ln.name = 'v300_sedek_kav'
    ln.inputs['From Min'].default_value = 0.008; ln.inputs['From Max'].default_value = 0.022
    ln.inputs['To Min'].default_value = SDK; ln.inputs['To Max'].default_value = 0.0; ln.clamp = True
    L.new(vor.outputs['Distance'], ln.inputs['Value'])
    mc = N.new('ShaderNodeMath'); mc.name = 'v300_sedek_cap'; mc.operation = 'MULTIPLY'
    L.new(ln.outputs['Result'], mc.inputs[0]); L.new(attr.outputs['Fac'], mc.inputs[1])
    dk = N.new('ShaderNodeMix'); dk.name = 'v300_sedek_mix'; dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'
    dk.inputs[7].default_value = (0, 0, 0, 1)
    L.new(mc.outputs[0], dk.inputs[0]); L.new(src, dk.inputs[6]); L.new(dk.outputs[2], av.inputs[6])
else:
    N['v300_sedek_kav'].inputs['To Min'].default_value = SDK
m['v300'] = (f'אבק אפר: קנה {SC}, מעבר {LO}–{HI}, עד {AVK} (היה 9, 0.5–0.68, 0.35); '
             f'סדקי פחם דקים בחתך ×{1-SDK:.2f} (ממצא 133; מראה בלבד)')
# (3)
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
assert [s.material.name for s in ob.material_slots] in (['maarachah_wood_embers_v237'], ['maarachah_wood_embers_v299'])
assert 'log_cap' in me.attributes
co0 = [tuple(round(c, 5) for c in v.co) for v in list(me.vertices)[::5]]
ob.material_slots[0].material = m
assert [tuple(round(c, 5) for c in v.co) for v in list(me.vertices)[::5]] == co0
ob['v300'] = 'עצי הקיום בחומר maarachah_wood_embers_v299 (חתכים מפוחמים); מראה בלבד'
D.objects['fire__logs_T084']['v300'] = 'אבק חד וסדקי פחם בחתך; מראה בלבד'
assert D.materials.get('maarachah_wood_embers_v237') is not None
D.materials['maarachah_wood_embers_v237'].use_fake_user = True   # לא מוחקים: נשמר בקובץ גם בלי משתמש
if not test:
    sc['model_version'] = 'v300'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v300 ok', outp, SC, LO, HI, AVK, SDK)
