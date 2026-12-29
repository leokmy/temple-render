# v301 – סבב הענן 29.12.2026 04:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v301_kiyum_afor.py work/model.blend [--test] [--out X.blend]
#        [--char 0.25] [--ash 1.2] [--bark 0.3] [--crack 0.25]
#
# ממצא 134 (ענן 29.12 03:35, V300k): עצי מערכת הקיום (fire__logs_T089_kiyum) שחורים לכל אורכם, כמו צינורות
#   (visual_qa: פיקסלים שחורים 15.1%). הסיבה: בחומר maarachah_wood_embers_v299 הקליפה עצמה כמעט שחורה
#   (Mix (Legacy): 0.07/0.045/0.03 ו-0.02/0.015/0.012) והפיחום (char_mix_v235) ×0.95 – על עצי הקיום, שכולם בגובה המשכב
#   ובלי להבה גדולה סביבם, אין שום מקום שהעץ נראה בו כעץ.
#   התיקון: עותק נפרד של החומר לעצי הקיום בלבד – maarachah_wood_embers_v301_kiyum:
#   (1) גוון הקליפה אפור-חום של עץ יבש (--bark) במקום כמעט שחור;
#   (2) הפיחום ×--char במקום 0.95 – כתמי פחם, לא פחם רציף;
#   (2ב) רשת סדקי הפיחום ×--crack במקום 0.8 – על קליפה בהירה היא נראית כרשת משבצות;
#   (3) אבק האפר על הפאות העליונות ×--ash במקום 0.6 – אפר לבנבן על עצים שבוערים לאט.
#   A/B מקומי 640x360/16 (V300k, --tex assets/tex): visual_qa שחורים 14.3% → 4.0%; ניסיונות: (0.17,0.55,0.9) כמעט בלי שינוי;
#   (0.28,0.25,1.1) בלי --crack חשף רשת משבצות של char_crack_v236 – לכן --crack.
#   גזרי המערכה הגדולה (fire__logs_T084) נשארים בחומר v299/v300 בלי שינוי.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד–ה, ט; יומא ד,ו (מחלוקת: ר"מ ארבע, ר' יוסי שלוש, ר' יהודה שתיים – אין מערכת קיום; יומא מה,א);
#   הרמב"ם פוסק שלוש, ומקומה לבחירה (ב,ט) – כמו measures.json. עצי המערכה – תמיד ב,ג–ה; רמב"ם ב,ז–ח.
#   הגוון, הפיחום והאפר – הנחת מודל חזותית.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
CH = arg('--char', 0.25); ASH = arg('--ash', 1.2); BK = arg('--bark', 0.3); CR = arg('--crack', 0.25)
assert 0.2 <= CH <= 0.95 and 0.3 <= ASH <= 1.5 and 0.05 <= BK <= 0.4 and 0 <= CR <= 0.8
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v301' and not test: print('already v301'); sys.exit(0)
assert sc.get('model_version') == 'v300', sc.get('model_version')
src = D.materials['maarachah_wood_embers_v299']
m = D.materials.get('maarachah_wood_embers_v301_kiyum') or src.copy()
m.name = 'maarachah_wood_embers_v301_kiyum'
N = m.node_tree.nodes
# (1) גוון הקליפה: יחס הצבעים של v235 נשמר, הבהירות עולה
mx = N['Mix (Legacy)']
mx.inputs['Color1'].default_value = (BK, BK * 0.82, BK * 0.66, 1)
mx.inputs['Color2'].default_value = (BK * 0.36, BK * 0.30, BK * 0.25, 1)
# (2) הפיחום על הקליפה
assert N['Math.097'].operation == 'MULTIPLY'
N['Math.097'].inputs[1].default_value = CH
# (2ב) רשת סדקי הפיחום (char_crack_v236, Voronoi קנה 14) – על קליפה בהירה היא נראית כרשת סדירה; מחלישים
assert N['Math.098'].operation == 'MULTIPLY'
N['Math.098'].inputs[1].default_value = CR
# (3) אבק האפר על הפאות העליונות
assert N['Math.102'].operation == 'MULTIPLY'
N['Math.102'].inputs[1].default_value = ASH
m['v301'] = (f'עצי הקיום: קליפה אפורה-חומה {BK}, פיחום ×{CH} (היה 0.95), סדקים ×{CR} (היה 0.8), אפר ×{ASH} (היה 0.6) – ממצא 134; מראה בלבד')
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
assert [s.material.name for s in ob.material_slots] in (['maarachah_wood_embers_v299'], ['maarachah_wood_embers_v301_kiyum'])
co0 = [tuple(round(c, 5) for c in v.co) for v in list(me.vertices)[::5]]
ob.material_slots[0].material = m
assert [tuple(round(c, 5) for c in v.co) for v in list(me.vertices)[::5]] == co0
assert [s.material.name for s in D.objects['fire__logs_T084'].material_slots] == ['maarachah_wood_embers_v299']
ob['v301'] = 'עצי הקיום בחומר נפרד maarachah_wood_embers_v301_kiyum (ממצא 134); מראה בלבד'
if not test:
    sc['model_version'] = 'v301'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v301 ok', outp, CH, ASH, BK, CR)
