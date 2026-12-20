# v158 – סבב הענן 20.12.2026 05:35. מראה בלבד (תאורה): שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v158_or_medura_gavoha.py work/model.blend [--test] [--out X.blend]
#
# ממצא 38, המשך (A/B מקומי ב-TP23 1024x512/16 וב-CK1 640x360/16, עם מרקמים):
#   (1) פליטת הלשונות (moked_medura_tongue_v153) ×0.5 / ×0.8 וגוון צהוב יותר – כמעט אפס שינוי (ממוצע אזור האש 209,167,136 בכולם).
#       כלומר הלשונות אינן מקור הוורוד. גם הסתרת האובך (moked_medura_haze) לא שינתה.
#   (2) L_moked_medura (נקודתי 300W, 0.4 מ' מעל הגחלים) מאיר את הספסל ואת הכותל שמאחורי האש בבהירות שמשטיחה את האש לגוון סלמון.
#       150W ב-z 18.2: הכי טוב בעין, אבל visual_qa נכשל (שחור 8.28%). 210W ב-z 18.2: visual_qa עובר (שחור 7.05%),
#       הכותל שמאחורי האש כהה יותר והלשונות כתומות ובולטות.
# התיקון: L_moked_medura 300W → 210W, z 17.1 → 18.2 (1.5 מ' מעל הגחלים – כאור האש המתפזר, לא נורה על הגחלים). measure_guard: ≤400.
# מקור למקום כמו v153–v157: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); מידות א,ו ופירוש המשניות לרמב"ם שם.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v158' and not test: print('already v158'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v157', sc.get('model_version')
L = D.objects['L_moked_medura']
assert abs(L.data.energy - 300) < 1e-3 and abs(L.location.z - 17.1) < 1e-3, (L.data.energy, L.location.z)
L['v158_before'] = 'energy 300, z 17.1'
L.data.energy = 210; L.location.z = 18.2
L['v158'] = 'ממצא 38: אור המדורה 210W ב-z 18.2 (היה 300W ב-17.1) – הכותל שמאחורי האש כהה יותר והאש כתומה'
if not test:
    sc['model_version'] = 'v158'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v158 ok', outp)
