# v303 – סבב הענן 29.12.2026 06:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v303_kiyum_tzel.py work/model.blend [--test] [--out X.blend]
#        [--pecham 0.04] [--sedek 0.015] [--sheen 0.08]
#
# ממצא 136 (ענן 29.12 05:34, V302k – צהריים, השמש מאחור): הצד המוצל של עצי הקיום (fire__logs_T089_kiyum,
#   חומר maarachah_wood_embers_v301_kiyum) כמעט שחור ואחיד – נראה כצינור ולא כעץ.
#   הסיבה: צבע הפחם בחומר (char_mix_v235, B) 0.007 וצבע סדקי הפחם (char_crack_v236, B) 0.003 – שחור כמעט מוחלט.
#   פחם עץ אמיתי מחזיר כ-3%–5% מן האור, ויש לו ברק אפרפר-כסוף (קרום אפר דק) בזווית צרה. בצל, שבו מגיע רק אור
#   השמיים והרצפה, ההבדל בין 0.007 ל-0.03 הוא ההבדל בין חור שחור לעץ שרוף שרואים בו מרקם.
#   התיקון, בחומר עצי הקיום בלבד (גזרי המערכה הגדולה, fire__logs_T084, בחומר v299 בלי שינוי):
#   (1) צבע הפחם --pecham (היה 0.007); (2) צבע סדקי הפחם --sedek (היה 0.003);
#   (3) Sheen --sheen בגוון אפור (היה 0) – ברק קרום האפר בזווית צרה, שנותן לגזר צורה בצד המוצל.
#   צמתי החתך (cap_char_mix_v237, v300_sedek_mix) לא שונו, אבל החתך מקבל את צבע הפחם שלפניהם בשרשרת, ולכן גם הוא מתבהר
#   מעט (הערה 2 של בודק v303: בצהריים 8→13, בשמש נמוכה 40→55).
#   A/B מקומי 640x360/16 (V302k צהריים, V302m שמש נמוכה, --tex assets/tex): (0.03,0.012,0.3) ו-(0.045,0.018,0.45) – בצהריים
#   טוב, אבל ה-Sheen מלבין את הקליפה בשמש נמוכה לבז' של עץ טרי (חוזר לממצא 135); (0.04,0.015,0.08) נבחר – בצהריים
#   אפור-פחם שרואים בו מרקם, ובשמש נמוכה עדיין עץ מעושן אפור-חום.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד–ה, ט; יומא ד,ו (מחלוקת: ר"מ ארבע, ר' יוסי שלוש,
#   ר' יהודה שתיים – אין מערכת קיום; יומא מה,א); הרמב"ם פוסק שלוש – כמו measures.json.
#   עצי המערכה – תמיד ב,ג–ה; רמב"ם ב,ז–ח. הגוון והברק – הנחת מודל חזותית (החזר אור של פחם עץ).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
PC = arg('--pecham', 0.04); SD = arg('--sedek', 0.015); SH = arg('--sheen', 0.08)
assert 0.007 <= PC <= 0.06 and 0.003 <= SD <= 0.03 and 0 <= SH <= 0.6
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v303' and not test: print('already v303'); sys.exit(0)
assert sc.get('model_version') == 'v302', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v301_kiyum']
N = m.node_tree.nodes
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
assert [s.material.name for s in ob.material_slots] == ['maarachah_wood_embers_v301_kiyum']
assert m.users == 1, m.users          # רק עצי הקיום משתמשים בחומר הזה
co0 = [tuple(round(c, 5) for c in v.co) for v in list(me.vertices)[::5]]
cm = N['char_mix_v235'].inputs['B']; cr = N['char_crack_v236'].inputs['B']
assert abs(cm.default_value[0] - 0.007) < 0.002 and abs(cr.default_value[0] - 0.003) < 0.002
cm.default_value = (PC, PC * 0.95, PC * 0.88, 1)
cr.default_value = (SD, SD * 0.95, SD * 0.9, 1)
b = N['Principled BSDF']
b.inputs['Sheen Weight'].default_value = SH
b.inputs['Sheen Roughness'].default_value = 0.6
b.inputs['Sheen Tint'].default_value = (0.55, 0.55, 0.56, 1)
m['v303'] = (f'עצי הקיום: צבע פחם {PC} (היה 0.007), סדקי פחם {SD} (היה 0.003), Sheen {SH} (היה 0) – ממצא 136; מראה בלבד')
assert [tuple(round(c, 5) for c in v.co) for v in list(me.vertices)[::5]] == co0
assert [s.material.name for s in D.objects['fire__logs_T084'].material_slots] == ['maarachah_wood_embers_v299']
ob['v303'] = 'עצי הקיום: פחם בהחזר אור אמיתי וברק אפר – הצד המוצל אינו שחור (ממצא 136); מראה בלבד'
if not test:
    sc['model_version'] = 'v303'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v303 ok', outp, PC, SD, SH)
