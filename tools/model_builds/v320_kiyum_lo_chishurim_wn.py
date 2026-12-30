# v320 – סבב הענן 30.12.2026 04:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v320_kiyum_lo_chishurim_wn.py work/model.blend [--test --out X.blend]
#
# ממצא 146: בקצוות עצי הקיום (fire__logs_T089_kiyum) נראו ב-V319ka פסים רדיאליים דקים שמתכנסים למרכז.
#   האבחנה (A/B מקומי 960x540/16, שבעה נוסחים): הפסים אינם בבליטה, לא בסדקי v314/v316, לא בטבעות v314 ולא בסדקי
#   הוורונוי הישנים – הם מופיעים רק מצומת v319 ואילך. הסיבה: v319_wn (White Noise) קיבל את log_c (מרכז העץ, תכונת
#   קודקוד). log_c שונה מעט מקודקוד לקודקוד בטבעת הקצה (אלפיות אמה), ו-White Noise הוא גיבוב – כל הבדל זעיר נותן ערך
#   אקראי אחר. פאת הקצה (24 צלעות) מחולקת ב-Subdivision למניפה, והערך המשורבב בין הקודקודים קופץ מגזרה לגזרה: "חישורים".
#   התיקון: White Noise חד-ממדי על log_var – ערך קבוע לכל עץ (נבדק: min==max בכל עץ) ושונה בין עץ לעץ. כך לכל עץ
#   גוון ואפר אחידים כפי שכוון ב-v319, בלי פסים.
#   (ג) האפר המרבי 0.15 במקום 0.30 (ההצעה בממצא 146): בעץ המאובק ביותר האפר הבהיר הגביר כל דגם עדין שמתחתיו.
#   (ב) בעץ שהאפר בו חזק נחשפו סדקי v314/v316 כחישורים סדירים – האפר מכסה אותם (עוצמת הסדק בצבע ובבליטה × 1-0.85·af/ASH).
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד; ב,ה; ב,ט; משנה יומא ד,ו; בבלי יומא מה,א. עצי המערכה – משנה תמיד ב,ג.
#   גוון קצה העץ – הנחת מודל חזותית.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
assert not (test and '--out' not in args), '--test דורש --out (כדי לא לדרוס את הקלט)'
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v320' and not test: print('already v320'); sys.exit(0)
assert sc.get('model_version') == 'v319', sc.get('model_version')
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
# log_var קבוע בכל עץ (רכיב קשיר)
import collections
adj = collections.defaultdict(set)
for e in me.edges: a, b = e.vertices; adj[a].add(b); adj[b].add(a)
lv = me.attributes['log_var'].data; seen = set(); nlog = 0; vals = []
for s in range(len(me.vertices)):
    if s in seen: continue
    st = [s]; seen.add(s); comp = []
    while st:
        x = st.pop(); comp.append(x)
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    vv = {round(lv[i].value, 6) for i in comp}
    assert len(vv) == 1, ('log_var לא קבוע בעץ', vv); nlog += 1; vals.append(vv.pop())
assert len(set(vals)) == nlog, 'log_var אינו שונה בין העצים'
print('עצים:', nlog)
nt = D.materials['maarachah_wood_embers_v301_kiyum'].node_tree; N = nt.nodes; L = nt.links
wn = N['v319_wn']; old = N['v319_log_c']
assert wn.inputs['Vector'].is_linked and wn.inputs['Vector'].links[0].from_node == old
va = N.new('ShaderNodeAttribute'); va.name = va.label = 'v320_log_var'; va.attribute_name = 'log_var'
va.location = (old.location.x, old.location.y - 120)
for l in list(wn.inputs['Vector'].links): L.remove(l)
wn.noise_dimensions = '1D'
L.new(va.outputs['Fac'], wn.inputs['W'])
old.mute = True  # נשאר בעץ הצמתים לתיעוד (לא מוחקים), מנותק
# (ב) בעץ שהאפר בו חזק נחשפים סדקי הקצה הרדיאליים של v314/v316 כחישורי גלגל סדירים. האפר מכסה את הסדקים:
#     עוצמת הסדק בצבע (v314_chk_mix) ובבליטה (v314_chk_h) כופלת ב-1 - K*af/ASH, כש-af הוא עוצמת האפר של v319 (0..ASH בפני הקצה).
K = 0.85
af = N['v319_ash_f']; chk = N['v314_chk']; cm = N['v314_chk_mix']
ASH_NEW = float(args[args.index('--ash') + 1]) if '--ash' in args else 0.15
assert 0.0 < ASH_NEW <= 0.30
N['v319_ash_mr'].inputs['To Max'].default_value = ASH_NEW  # (ג) אפר עד 0.15 במקום 0.30 – ההצעה בממצא 146
ASH = ASH_NEW
assert cm.inputs['Factor'].links[0].from_node == chk
sup = N.new('ShaderNodeMath'); sup.name = sup.label = 'v320_chk_sup'; sup.operation = 'MULTIPLY_ADD'; sup.use_clamp = True
sup.inputs[1].default_value = -K / ASH; sup.inputs[2].default_value = 1.0
sup.location = (af.location.x, af.location.y - 150)
L.new(af.outputs[0], sup.inputs[0])
cf = N.new('ShaderNodeMath'); cf.name = cf.label = 'v320_chk_f'; cf.operation = 'MULTIPLY'
cf.location = (chk.location.x + 150, chk.location.y - 150)
L.new(chk.outputs[0], cf.inputs[0]); L.new(sup.outputs[0], cf.inputs[1])
L.new(cf.outputs[0], cm.inputs['Factor'])
assert cm.inputs['Factor'].links[0].from_node == cf
ch = N['v314_chk_h']  # גם בבליטה: החישורים נראים בעיקר בצל של הסדק
assert ch.inputs[0].links[0].from_node == chk
L.new(cf.outputs[0], ch.inputs[0])
assert wn.inputs['W'].is_linked and wn.inputs['W'].links[0].from_node == va
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v320'] = f'עצי הקיום: הערך האקראי לכל עץ מ-log_var (קבוע בעץ) במקום log_c, והאפר מכסה את סדקי הקצה (K {K}, אפר עד {ASH}) – בלי פסים רדיאליים בקצה (ממצא 146); מראה בלבד'
if not test:
    sc['model_version'] = 'v320'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v320 OK')
