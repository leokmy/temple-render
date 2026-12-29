# v302 – סבב הענן 29.12.2026 05:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v302_kiyum_shemesh.py work/model.blend [--test] [--out X.blend]
#        [--bark 0.15] [--char 0.5] [--crack 0.1] [--cap 0.5] [--sedek 0.3]
#
# ממצא 135 (ענן 29.12 04:35, V301m; אומת שוב בריצה 52436763979): בשמש נמוכה מן המזרח קליפת עצי הקיום
#   (fire__logs_T089_kiyum, חומר maarachah_wood_embers_v301_kiyum) בהירה ובז'ית כעץ טרי שלא נגע באש,
#   ורשת משבצות דקה (char_crack_v236) נראית עליה; החתכים עיגולים כהים עם רשת מצולעים סדירה (v300_sedek)
#   – הערה 1 של בודק v301.
#   התיקון, בחומר עצי הקיום בלבד (גזרי המערכה הגדולה, fire__logs_T084, בחומר v299 בלי שינוי):
#   (1) קליפה אפורה-חומה כהה יותר (--bark, היה 0.3) – עץ שעומד באש ומעושן, לא עץ טרי;
#   (2) הפיחום ×--char (היה 0.25) – כתמי פחם רחבים יותר;
#   (3) רשת סדקי הפיחום ×--crack (היה 0.25) – כמעט בלי משבצות;
#   (4) השחרת החתך Math.104 (בסיס) --cap (היה 0.72) – טבעות העץ נראות דרך הפחם, לא עיגול שחור;
#   (5) סדקי הפחם בחתך v300_sedek_kav --sedek (היה 0.55) – בלי רשת מצולעים סדירה.
#   A/B מקומי 640x360/16 (V301m/V301k, --tex assets/tex): (0.2,0.4) – הקליפה עדיין בז'ית; (0.12,0.6) – בצהריים שחור 6.6%;
#   (0.15,0.5) נבחר – בשמש נמוכה עץ מעושן אפור-חום, טבעות בחתך; visual_qa שחורים בצהריים 4.0% → 3.2%.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד–ה, ט; יומא ד,ו (מחלוקת: ר"מ ארבע, ר' יוסי שלוש,
#   ר' יהודה שתיים – אין מערכת קיום; יומא מה,א); הרמב"ם פוסק שלוש – כמו measures.json.
#   עצי המערכה – תמיד ב,ג–ה; רמב"ם ב,ז–ח. הגוון, הפיחום והסדקים – הנחת מודל חזותית.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
BK = arg('--bark', 0.15); CH = arg('--char', 0.5); CR = arg('--crack', 0.1); CAP = arg('--cap', 0.5); SDK = arg('--sedek', 0.3)
assert 0.08 <= BK <= 0.3 and 0.2 <= CH <= 0.95 and 0 <= CR <= 0.8 and 0.3 <= CAP <= 0.95 and 0 <= SDK <= 0.6
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v302' and not test: print('already v302'); sys.exit(0)
assert sc.get('model_version') == 'v301', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v301_kiyum']
N = m.node_tree.nodes
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
assert [s.material.name for s in ob.material_slots] == ['maarachah_wood_embers_v301_kiyum']
assert m.users == 1, m.users          # רק עצי הקיום משתמשים בחומר הזה
co0 = [tuple(round(c, 5) for c in v.co) for v in list(me.vertices)[::5]]
# (1)
mx = N['Mix (Legacy)']
mx.inputs['Color1'].default_value = (BK, BK * 0.82, BK * 0.66, 1)
mx.inputs['Color2'].default_value = (BK * 0.36, BK * 0.30, BK * 0.25, 1)
# (2)–(3)
assert N['Math.097'].operation == 'MULTIPLY' and N['Math.098'].operation == 'MULTIPLY'
N['Math.097'].inputs[1].default_value = CH
N['Math.098'].inputs[1].default_value = CR
# (4)
assert N['Math.104'].operation == 'ADD'
N['Math.104'].inputs[1].default_value = CAP
# (5)
N['v300_sedek_kav'].inputs['To Min'].default_value = SDK
m['v302'] = (f'עצי הקיום: קליפה {BK} (היה 0.3), פיחום ×{CH} (היה 0.25), סדקים ×{CR} (היה 0.25), '
             f'השחרת חתך {CAP} (היה 0.72), סדקי חתך {SDK} (היה 0.55) – ממצא 135; מראה בלבד')
assert [tuple(round(c, 5) for c in v.co) for v in list(me.vertices)[::5]] == co0
assert [s.material.name for s in D.objects['fire__logs_T084'].material_slots] == ['maarachah_wood_embers_v299']
ob['v302'] = 'עצי הקיום: קליפה מעושנת, פחות משבצות, חתך עם טבעות (ממצא 135); מראה בלבד'
if not test:
    sc['model_version'] = 'v302'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v302 ok', outp, BK, CH, CR, CAP, SDK)
