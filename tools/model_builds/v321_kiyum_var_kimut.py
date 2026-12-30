# v321 – סבב הענן 30.12.2026 05:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v321_kiyum_var_kimut.py work/model.blend [--test --out X.blend]
#
# ממצא 147: ב-V320ka, בקצה העץ השני בשורה העליונה של מערכת הקיום (fire__logs_T089_kiyum), נראו חישורים סדירים כחישורי גלגל.
#   האבחנה (A/B מקומי, תקריב 800x450 של הקצה, ועוד פליטה של צמתי ביניים):
#   בלי Bump – נשארים; בלי Displace v318 – נשארים; נורמל קצה מתוקן ומסכות הנורמל – נשארים; log_c/log_r קבועים – נשארים;
#   בלי Subdivision v315 – נעלמים. בפליטה: v319_hsv נקי, ו-v319_ash_mix (Base Color) מפוספס – כלומר מקדם האפר v319_ash_f.
#   הסיבה: v320 העביר את v319_wn (White Noise) ל-log_var, שקבוע בכל עץ, אבל Catmull-Clark משרבב גם תכונת קבועה בשגיאות
#   ציפה זעירות (~1e-7) ששונות מגזרה לגזרה במניפת פאת הקצה, ו-White Noise הוא גיבוב – כל הבדל זעיר נותן ערך אקראי אחר.
#   העץ הזה בולט, כי בו טווח האפר רחב. זה אותו מנגנון של ממצא 146, שהגיע דרך ה-Subdivision ולא דרך log_c.
#   התיקון: floor(log_var·1000) לפני ה-White Noise. ערכי log_var של ששת העצים ·1000: 200.55, 520.80, 616.10, 622.52, 901.74,
#   908.65 – החלק השברי רחוק מ-0 ומ-1 (מינימום 0.098), ולכן השגיאה (~1e-4 אחרי ההכפלה) אינה משנה את התוצאה, והעצים נשארים שונים.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד; ב,ה; ב,ט; משנה יומא ד,ו; בבלי יומא מה,א. עצי המערכה – משנה תמיד ב,ג.
import bpy, sys, math
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
assert not (test and '--out' not in args), '--test דורש --out (כדי לא לדרוס את הקלט)'
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v321' and not test: print('already v321'); sys.exit(0)
assert sc.get('model_version') == 'v320', sc.get('model_version')
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
Q = 1000.0
vals = sorted({d.value for d in me.attributes['log_var'].data})
assert len(vals) == 6, vals
fl = [math.floor(v * Q) for v in vals]
assert len(set(fl)) == len(vals), ('הכימות מאחד עצים', fl)
for v in vals:
    fr = v * Q - math.floor(v * Q); assert 0.05 < fr < 0.95, ('קרוב מדי לגבול הכימות', v)
nt = D.materials['maarachah_wood_embers_v301_kiyum'].node_tree; N = nt.nodes; L = nt.links
wn = N['v319_wn']; va = N['v320_log_var']
assert wn.inputs['W'].links[0].from_node == va
m = N.new('ShaderNodeMath'); m.name = m.label = 'v321_var_q'; m.operation = 'MULTIPLY'; m.inputs[1].default_value = Q
m.location = (va.location.x + 180, va.location.y)
fn = N.new('ShaderNodeMath'); fn.name = fn.label = 'v321_var_floor'; fn.operation = 'FLOOR'
fn.location = (va.location.x + 360, va.location.y)
for l in list(wn.inputs['W'].links): L.remove(l)
L.new(va.outputs['Fac'], m.inputs[0]); L.new(m.outputs[0], fn.inputs[0]); L.new(fn.outputs[0], wn.inputs['W'])
assert wn.inputs['W'].links[0].from_node == fn
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v321'] = 'עצי הקיום: הערך האקראי לכל עץ מ-floor(log_var·1000) – בלי חישורים משגיאות הציפה של ה-Subdivision (ממצא 147); מראה בלבד'
if not test:
    sc['model_version'] = 'v321'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v321 OK')
