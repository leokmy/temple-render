# v163 – סבב הענן 20.12.2026 10:35. מראה בלבד: שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v163_lehavot_nirot.py work/model.blend [--test] [--out X.blend]
#
# הערה 3 מן הבדיקה ההלכתית (data/checker_2026-12-20_medura_v161.md): בפריים TP23m לשונות המדורה כמעט לא נראות,
#   והאש נראית כערימת גחלים בלבד.
# הסיבה (נבדק בצמתים של moked_medura_tongue_v153): האטימות המרבית 0.6, ואחרי דעיכת v159 (smoothstep 0.05–0.85)
#   כבר באמצע הלשון היא כ-0.3; עוצמת הפליטה 0.4–1.6 בלבד – פחות מן הגחלים (1.2) שמתחתיהן.
# התיקון (חומר בלבד, השם moked_medura_tongue_v153 נשאר כי measure_guard בודק אותו):
#   (א) מכפיל האטימות 0.6 → 0.9.
#   (ב) הדעיכה מתחילה גבוה יותר: smoothstep 0.12–0.90 במקום 0.05–0.85 – גוף הלשון מלא, והקצה עדיין נמוג (לא חוד חד).
#   (ג) רמפת הצבע רוויה יותר (כתום-אדום), והפליטה (1-h)*0.6+0.5, כלומר 0.5–1.1 (הייתה 0.4–1.6).
#   A/B מקומי (640x360/16, מצלמה צמודה למדורה, חשיפה 1.4): פליטה ×2 בגוון הקודם נשרפה ב-AgX לעמודים לבנים-ורודים
#   (גם בגוון צהוב יותר). רק בגוון רווי ובפליטה מתונה הלשונות כתומות ונראות בבירור מעל הגחלים.
#   מקור למקום ולקיום המדורה כמו v153–v162: משנה שבת א,יא; תמיד א,א כפירוש המשניות לרמב"ם מידות א,ו ותמיד ג,ג.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v163' and not test: print('already v163'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v162', sc.get('model_version')

m = D.materials['moked_medura_tongue_v153']; nt = m.node_tree; N = nt.nodes
assert 'v163' not in m
assert abs(N['Math.022'].inputs[1].default_value - 0.6) < 1e-4
assert abs(N['Math.019'].inputs[1].default_value - 1.2) < 1e-4 and abs(N['Math.020'].inputs[1].default_value - 0.4) < 1e-4
N['Math.022'].inputs[1].default_value = 0.9
N['v159_top'].inputs['From Min'].default_value = 0.12
N['v159_top'].inputs['From Max'].default_value = 0.90
N['Math.019'].inputs[1].default_value = 0.6
N['Math.020'].inputs[1].default_value = 0.5
E = N['Color Ramp'].color_ramp.elements; assert len(E) == 5
for e, c in zip(E, [(1.0, 0.42, 0.06), (1.0, 0.32, 0.03), (0.95, 0.18, 0.01), (0.7, 0.07, 0.0), (0.45, 0.03, 0.0)]):
    e.color = (*c, 1.0)
m['v163'] = 'הערה 3 של הבודק: הלשונות נראות – אטימות 0.6→0.9, דעיכה 0.12–0.90, רמפה רוויה, פליטה 0.5–1.1'
if not test:
    sc['model_version'] = 'v163'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v163 ok', outp)
