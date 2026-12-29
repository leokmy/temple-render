# v305 – סבב הענן 29.12.2026 08:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v305_kiyum_peham_elyon.py work/model.blend [--test] [--out X.blend]
#        [--top 0.7] [--z0 0.15] [--z1 0.75] [--pc 0.03] [--sheen 0.08] [--spec 0.25]
#
# ממצא 138 (ענן 29.12 07:34, V304n – צהריים, השמש מול המצלמה): עצי מערכת הקיום נראים כעץ אפור-בז' יבש שלא נשרף –
#   כמעט בלי השחרה, רק פסים כתומים דקים בתחתית (גם הערה 1 של בודק v304).
#   הסיבה: פיחום הקליפה (Math.097) הוחלש ל-×0.5 ב-v302 כדי שהצד המוצל לא ייראה שחור (ממצאים 134–136). כשהשמש מאירה
#   את הצד העליון ישירות, מה שנשאר הוא הקליפה הבהירה בלבד.
#   התיקון, בחומר עצי הקיום בלבד (maarachah_wood_embers_v301_kiyum; fire__logs_T084 בחומר v299 בלי שינוי):
#   מסכת פיחום נוספת לפי כיוון הנורמל כלפי מעלה (Z בין --z0 ל---z1), מפורקת ברעש כדי שלא תהיה פס אחיד,
#   בעוצמה --top, בצבע פחם --pc, כשכבה נפרדת אחרי שכבת האפר (ash_mix_v236) – ניסיון ראשון, שהוסיף לפיחום הקיים (Math.097),
#   כמעט לא שינה כלום (העליון 129→123), כי האפר שמעליו מאפיר אותו שוב. הפיחום הקיים בלי שינוי. הצד התחתון והמוצל – בלי שינוי, ולכן ממצא 136 לא חוזר.
#   החתכים (cap) אינם מושפעים: הנורמל שלהם אופקי.
#   ועוד: ברק הקליפה --spec (היה 0.5) ו-Sheen --sheen (היה 0.08) – ראו למטה.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד–ה, ט ("לקיים מצות האש"; "ומצית בה את האש"); יומא ד,ו (מחלוקת:
#   ר"מ ארבע, ר' יוסי שלוש, ר' יהודה שתיים; יומא מה,א); הרמב"ם פוסק שלוש – כמו measures.json.
#   עצי המערכה – תמיד ב,ג–ה; רמב"ם ב,ז–ח. פיחום הצד העליון – הנחת מודל חזותית (עץ על אש דולקת).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
TOP = arg('--top', 0.7); Z0 = arg('--z0', 0.15); Z1 = arg('--z1', 0.75); PC = arg('--pc', 0.03)
SH = arg('--sheen', 0.08); SP = arg('--spec', 0.25)
assert 0.0 <= SH <= 0.08 and 0.1 <= SP <= 0.5 and 0.1 <= TOP <= 0.8 and 0.01 <= PC <= 0.08 and -0.2 <= Z0 < Z1 <= 1.0
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v305' and not test: print('already v305'); sys.exit(0)
assert sc.get('model_version') == 'v304', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v301_kiyum']
assert m.users == 1, m.users          # רק עצי הקיום משתמשים בחומר הזה
T = m.node_tree; N = T.nodes; L = T.links
assert 'v305_top_mask' not in N
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
cm = N['char_mix_v235']; m97 = N['Math.097']
fac = cm.inputs['Factor'] if 'Factor' in cm.inputs else cm.inputs[0]
assert fac.is_linked and fac.links[0].from_node == m97
assert abs(m97.inputs[0].default_value - 0.5) < 0.001 or abs(m97.inputs[1].default_value - 0.5) < 0.001
x0 = m97.location.x; y0 = m97.location.y - 400
geo = N.new('ShaderNodeNewGeometry'); geo.name = 'v305_geo'; geo.location = (x0 - 800, y0)
sep = N.new('ShaderNodeSeparateXYZ'); sep.name = 'v305_nz'; sep.location = (x0 - 600, y0)
rz = N.new('ShaderNodeMapRange'); rz.name = 'v305_top_mask'; rz.location = (x0 - 400, y0)
rz.inputs['From Min'].default_value = Z0; rz.inputs['From Max'].default_value = Z1
rz.inputs['To Min'].default_value = 0.0; rz.inputs['To Max'].default_value = 1.0
tc = N.new('ShaderNodeTexCoord'); tc.name = 'v305_tc'; tc.location = (x0 - 800, y0 - 250)
nz = N.new('ShaderNodeTexNoise'); nz.name = 'v305_noise'; nz.location = (x0 - 600, y0 - 250)
nz.inputs['Scale'].default_value = 5.0; nz.inputs['Detail'].default_value = 4.0
rn = N.new('ShaderNodeMapRange'); rn.name = 'v305_noise_mask'; rn.location = (x0 - 400, y0 - 250)
rn.inputs['From Min'].default_value = 0.38; rn.inputs['From Max'].default_value = 0.58
rn.inputs['To Min'].default_value = 0.35; rn.inputs['To Max'].default_value = 1.0
mul = N.new('ShaderNodeMath'); mul.name = 'v305_mul'; mul.operation = 'MULTIPLY'; mul.location = (x0 - 200, y0)
mt = N.new('ShaderNodeMath'); mt.name = 'v305_top'; mt.operation = 'MULTIPLY'; mt.location = (x0, y0)
mt.inputs[1].default_value = TOP
pm = N.new('ShaderNodeMix'); pm.name = 'v305_peham_mix'; pm.data_type = 'RGBA'; pm.blend_type = 'MIX'
pm.location = (x0 + 200, y0 + 200)
pm.inputs[7].default_value = (PC, PC * 0.93, PC * 0.86, 1.0)       # B – פחם
cc = N['cap_char_mix_v237']; sm = N['v300_sedek_mix']
sA = sm.inputs[6]
assert sA.is_linked and sA.links[0].from_node == cc
L.new(geo.outputs['Normal'], sep.inputs[0]); L.new(sep.outputs['Z'], rz.inputs['Value'])
L.new(tc.outputs['Object'], nz.inputs['Vector']); L.new(nz.outputs['Fac'], rn.inputs['Value'])
L.new(rz.outputs['Result'], mul.inputs[0]); L.new(rn.outputs['Result'], mul.inputs[1])
L.new(mul.outputs[0], mt.inputs[0])
L.new(mt.outputs[0], pm.inputs[0])
L.new(cc.outputs[2], pm.inputs[6])                                  # A – מה שהיה (אחרי האפר והחתך)
L.new(pm.outputs[2], sA)
assert sA.links[0].from_node == pm and fac.links[0].from_node == m97   # הפיחום הקיים בלי שינוי
assert all(x.is_linked for x in (sep.inputs[0], rz.inputs['Value'], rn.inputs['Value'], mul.inputs[0], mul.inputs[1], mt.inputs[0], pm.inputs[0]))
# ברק הקליפה: בשמש מול המצלמה הצד העליון נראה בזווית חדה, ושם האפור בא בעיקר מן ה-Sheen (0.08, v303) ומן ה-Specular
# של הקליפה (0.5). A/B: בלעדיהם העליון 124→113 וחום יותר. אבל Sheen 0.03 הכפיל את השחורים בצהריים (V304k 5.6%→11.8%,
# חוזר ל-136) – לכן ה-Sheen נשאר 0.08 (ברירת המחדל) ורק ברק הקליפה יורד ל-0.25. נבחר (640x360/16): V304n עליון 129→118,
# V304m 109→99, V304k שחורים 5.6%→6.5%. בחתך (cap=1) הברק נשאר 0.08 כמו ב-v299: −0.17·1+0.25 (באופן כללי: (0.08−SP)·cap+SP).
bs = N['Principled BSDF']; sp = N['v299_spec']
assert sp.operation == 'MULTIPLY_ADD' and abs(sp.inputs[1].default_value + 0.42) < 1e-3 and abs(sp.inputs[2].default_value - 0.5) < 1e-3
assert abs(bs.inputs['Sheen Weight'].default_value - 0.08) < 1e-3
cap0 = -0.42 + 0.5
sp.inputs[2].default_value = SP; sp.inputs[1].default_value = cap0 - SP
assert abs(sp.inputs[1].default_value + sp.inputs[2].default_value - cap0) < 1e-6
bs.inputs['Sheen Weight'].default_value = SH
# החומר של הגזרים הגדולים לא נגע
v299 = D.materials['maarachah_wood_embers_v299'].node_tree.nodes
assert 'v305_top_mask' not in v299
assert [s.material.name for s in D.objects['fire__logs_T084'].material_slots] == ['maarachah_wood_embers_v299']
m['v305'] = f'עצי הקיום: שכבת פחם {PC} בצד הפונה מעלה (Z {Z0}–{Z1}, ×{TOP}, מפורקת ברעש) ; ברק הקליפה {SP} (היה 0.5), Sheen {SH} (היה 0.08) – ממצא 138; מראה בלבד'
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0   # כל הקודקודים (הערה 4 של בודק v304)
ob['v305'] = 'עצי הקיום: פיחום בצד העליון, כעץ על אש דולקת (ממצא 138); מראה בלבד'
if not test:
    sc['model_version'] = 'v305'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v305 ok', outp, TOP, Z0, Z1)
