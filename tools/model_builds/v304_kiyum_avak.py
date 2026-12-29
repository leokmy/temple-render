# v304 – סבב הענן 29.12.2026 07:34. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v304_kiyum_avak.py work/model.blend [--test] [--out X.blend]
#        [--scale 70] [--max 0.07]
#
# ממצא 137 (ענן 29.12 06:34, V303m – שמש נמוכה): כתמי אבק האפר בחתכי עצי הקיום (v299_avak_mix) נראים ככתמים
#   בהירים מנומרים, כצבע או חזזית, ולא כאבק דק.
#   הסיבה: בחומר עצי הקיום (maarachah_wood_embers_v301_kiyum, העתק של v299) נשארה מסכת האבק של חתכי הגזרים הגדולים –
#   קנה 26 ומעבר חד (0.60–0.64) עד 0.18. החתך של עץ קיום קטן בהרבה מחתך גזר, ולכן אותו קנה נראה בו ככתמים גדולים.
#   התיקון, בחומר עצי הקיום בלבד (fire__logs_T084 נשאר בחומר v299 בלי שינוי):
#   (1) קנה הרעש --scale (היה 26) – גרגרים קטנים; (2) מעבר רך 0.56–0.70 (היה 0.60–0.64) – אבק מפוזר ולא כתם בעל שפה;
#   (3) עוצמה --max (היה 0.18) – אבק דק שמאפיר מעט את הפחם.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד–ה, ט; יומא ד,ו (מחלוקת: ר"מ ארבע, ר' יוסי שלוש,
#   ר' יהודה שתיים; יומא מה,א); הרמב"ם פוסק שלוש – כמו measures.json. עצי המערכה – תמיד ב,ג–ה; רמב"ם ב,ז–ח.
#   האבק – הנחת מודל חזותית.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
SC = arg('--scale', 70); MX = arg('--max', 0.07)
assert 30 <= SC <= 150 and 0.02 <= MX <= 0.18
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v304' and not test: print('already v304'); sys.exit(0)
assert sc.get('model_version') == 'v303', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v301_kiyum']
assert m.users == 1, m.users          # רק עצי הקיום משתמשים בחומר הזה
N = m.node_tree.nodes
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in list(me.vertices)[::5]]
nz = N['v299_avak_noise']; mk = N['v299_avak_mask']
assert abs(nz.inputs['Scale'].default_value - 26) < 0.01
assert abs(mk.inputs['To Max'].default_value - 0.18) < 0.001
nz.inputs['Scale'].default_value = SC
mk.inputs['From Min'].default_value = 0.56
mk.inputs['From Max'].default_value = 0.70
mk.inputs['To Max'].default_value = MX
# החומר של הגזרים הגדולים לא נגע
v299 = D.materials['maarachah_wood_embers_v299'].node_tree.nodes
assert abs(v299['v299_avak_noise'].inputs['Scale'].default_value - 26) < 0.01
assert [s.material.name for s in D.objects['fire__logs_T084'].material_slots] == ['maarachah_wood_embers_v299']
m['v304'] = f'עצי הקיום: אבק החתך בקנה {SC} (היה 26), מעבר רך 0.56–0.70, עד {MX} (היה 0.18) – ממצא 137; מראה בלבד'
assert [tuple(round(c, 5) for c in v.co) for v in list(me.vertices)[::5]] == co0
ob['v304'] = 'עצי הקיום: אבק דק בחתך ולא כתמים מנומרים (ממצא 137); מראה בלבד'
if not test:
    sc['model_version'] = 'v304'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v304 ok', outp, SC, MX)
