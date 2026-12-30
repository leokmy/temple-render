# v322 – סבב הענן 30.12.2026 06:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v322_kiyum_katze_pratim.py work/model.blend [--test --out X.blend] [--k 0.35]
#
# ממצא 148: ב-V321ka קצה העץ השני בשורה העליונה של מערכת הקיום (fire__logs_T089_kiyum) חלק וחסר פרטים – משטח אפור-שחור אחיד.
#   הסיבה: v320 (ב) דיכא את סדקי הקצה תחת האפר (עוצמת הסדק × 1-0.85·af/ASH), כי בעץ הזה נראו החישורים של ממצא 146/147.
#   v321 מצא את שורש החישורים (גיבוב White Noise על ערך שה-Subdivision משרבב) ותיקן אותו, ולכן הדיכוי כבר אינו נחוץ,
#   ורק מחליק את העץ המאובק ביותר. וגם האפר עצמו היה שכבה אחידה על כל הקצה.
#   התיקון: (א) K 0.85→0.35 – הסדקים נשארים נראים מתחת לאפר; (ב) פירוק האפר לכתמים: ash_f × map_range(Noise על
#   קואורדינטות האובייקט, רציף – בלי גיבוב), כך שהאפר יושב בכתמים ובין הכתמים נראה הפחם. אותו מקדם מזין גם את v320_chk_sup.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד; ב,ה; ב,ט; משנה יומא ד,ו; בבלי יומא מה,א. עצי המערכה – משנה תמיד ב,ג.
#   מראה קצה העץ – הנחת מודל חזותית.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
assert not (test and '--out' not in args), '--test דורש --out (כדי לא לדרוס את הקלט)'
K = float(args[args.index('--k') + 1]) if '--k' in args else 0.35
NS = float(args[args.index('--ns') + 1]) if '--ns' in args else 6.0
assert 0.0 <= K < 0.85
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v322' and not test: print('already v322'); sys.exit(0)
assert sc.get('model_version') == 'v321', sc.get('model_version')
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
nt = D.materials['maarachah_wood_embers_v301_kiyum'].node_tree; N = nt.nodes; L = nt.links
af = N['v319_ash_f']; sup = N['v320_chk_sup']; am = N['v319_ash_mix']; tc = N['v319_tc']
ASH = N['v319_ash_mr'].inputs['To Max'].default_value
assert am.inputs['Factor'].links[0].from_node == af and sup.inputs[0].links[0].from_node == af
# (א) פחות דיכוי של הסדקים
sup.inputs[1].default_value = -K / ASH
# (ב) כתמי אפר: רעש רציף על קואורדינטות האובייקט
nz = N.new('ShaderNodeTexNoise'); nz.name = nz.label = 'v322_ash_noise'
nz.noise_dimensions = '3D'; nz.inputs['Scale'].default_value = NS; nz.inputs['Detail'].default_value = 6.0
nz.inputs['Roughness'].default_value = 0.6
nz.location = (af.location.x - 200, af.location.y - 300)
L.new(tc.outputs['Object'], nz.inputs['Vector'])
mr = N.new('ShaderNodeMapRange'); mr.name = mr.label = 'v322_ash_patch'; mr.clamp = True
mr.inputs['From Min'].default_value = 0.42; mr.inputs['From Max'].default_value = 0.62
mr.inputs['To Min'].default_value = 0.15; mr.inputs['To Max'].default_value = 1.25
mr.location = (af.location.x, af.location.y - 300)
L.new(nz.outputs['Fac'], mr.inputs['Value'])
a2 = N.new('ShaderNodeMath'); a2.name = a2.label = 'v322_ash_f'; a2.operation = 'MULTIPLY'
a2.location = (af.location.x + 180, af.location.y - 300)
L.new(af.outputs[0], a2.inputs[0]); L.new(mr.outputs['Result'], a2.inputs[1])
L.new(a2.outputs[0], am.inputs['Factor']); L.new(a2.outputs[0], sup.inputs[0])
assert am.inputs['Factor'].links[0].from_node == a2 and sup.inputs[0].links[0].from_node == a2
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v322'] = f'עצי הקיום: הסדקים נראים מתחת לאפר (K {K}) והאפר בכתמים (רעש רציף, קנה {NS}) – קצה העץ המאובק אינו חלק (ממצא 148); מראה בלבד'
if not test:
    sc['model_version'] = 'v322'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v322 OK')
