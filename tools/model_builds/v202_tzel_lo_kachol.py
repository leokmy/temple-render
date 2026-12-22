# v202 – סבב הענן 22.12.2026 17:35. מראה (תאורה) בלבד: שום קודקוד, מידה, מקום, חומר או שם עצם לא השתנו – רק צמתים בעולם (world "sky").
# הממצא (TP31f, וקודם TP30b–TP30c): כותל שיש בהיר בצל נראה כחלחל. הסיבה: אור השמים (Sky Texture, Multiple Scattering) הוא
#   המקור היחיד לתאורת הצל, והוא כחול ורווי; על שיש לבן הכחול הזה נקרא כ"פלסטיק קר". בעין אנושית (ובצילום עם איזון לבן)
#   הצל על אבן בהירה ניטרלי יותר, גם בגלל ההחזר החם מן הרצפה והכתלים המוארים.
# התיקון: לקרניים שאינן קרני מצלמה בלבד (תאורה, החזר) צבע השמים מתערבב עם עותק לא רווי שלו, במשקל K (ברירת מחדל 0.4).
#   השמים הנראים במצלמה לא משתנים (Is Camera Ray = 1 → משקל 0). Hue/Sat משמר את Value (הערוץ הגבוה), ולכן אור השמים
#   בצל מעט בהיר יותר (ב-A/B: בהירות ממוצעת 71.5→80.4 ב-K 0.4) – מקובל, כי בצל אמיתי יש גם החזר מן הרצפה והכתלים.
#   הסדר: Mix (שמים+עננים) → v202_desat (Saturation 0) → v202_mix (Factor = K × (1 - Is Camera Ray)) → Background Color.
# A/B מקומי 640x360/16 במצלמת TP31: K = 0 (v201) / 0.4 / 0.7 – ראו data/station_log.md.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v202_tzel_lo_kachol.py work/model.blend [--test] [--out X.blend] [--k 0.4] [--lo 4] [--hi 40]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
K = float(args[args.index('--k') + 1]) if '--k' in args else 0.4
LO = float(args[args.index('--lo') + 1]) if '--lo' in args else 4.0
HI = float(args[args.index('--hi') + 1]) if '--hi' in args else 40.0
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v202' and not test: print('already v202'); sys.exit(0)
assert sc.get('model_version') == 'v201', sc.get('model_version')
w = sc.world; nt = w.node_tree; N = nt.nodes; L = nt.links
mix, bg, lp = N['Mix'], N['Background'], N['Light Path']
assert 'v202_mix' not in N
lk = bg.inputs['Color'].links[0]; assert lk.from_node == mix
src = lk.from_socket
L.remove(lk)
x0, y0 = bg.location.x, bg.location.y - 350
ds = N.new('ShaderNodeHueSaturation'); ds.name = ds.label = 'v202_desat'; ds.location = (x0 - 500, y0)
ds.inputs['Saturation'].default_value = 0.0
L.new(src, ds.inputs['Color'])
inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.name = inv.label = 'v202_not_cam'; inv.location = (x0 - 500, y0 - 200)
inv.inputs[0].default_value = 1.0; L.new(lp.outputs['Is Camera Ray'], inv.inputs[1])
kk = N.new('ShaderNodeMath'); kk.operation = 'MULTIPLY'; kk.name = kk.label = 'v202_k'; kk.location = (x0 - 330, y0 - 200)
kk.inputs[1].default_value = K; L.new(inv.outputs[0], kk.inputs[0])
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = mx.label = 'v202_mix'; mx.location = (x0 - 160, y0)
# דיסקת השמש נמצאת בתוך Sky Texture (אנרגיית מנורת השמש 0), ולכן מסכה לפי עוצמה: בהירות > HI (דיסקת השמש) – משקל 0,
#   כדי שהאור הישיר החם (וזהב החזית) לא יקורר. השמים עצמם (בהירות סביב 0.1–1) מקבלים K מלא.
bw = N.new('ShaderNodeRGBToBW'); bw.name = bw.label = 'v202_bw'; bw.location = (x0 - 500, y0 - 380)
L.new(src, bw.inputs['Color'])
mr = N.new('ShaderNodeMapRange'); mr.name = mr.label = 'v202_lo_shemesh'; mr.location = (x0 - 330, y0 - 380); mr.clamp = True
mr.inputs['From Min'].default_value = LO; mr.inputs['From Max'].default_value = HI
mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
L.new(bw.outputs[0], mr.inputs['Value'])
k2 = N.new('ShaderNodeMath'); k2.operation = 'MULTIPLY'; k2.name = k2.label = 'v202_k_mask'; k2.location = (x0 - 160, y0 - 300)
L.new(kk.outputs[0], k2.inputs[0]); L.new(mr.outputs['Result'], k2.inputs[1])
L.new(k2.outputs[0], mx.inputs['Factor'])
L.new(src, mx.inputs[6]); L.new(ds.outputs['Color'], mx.inputs[7])
L.new(mx.outputs[2], bg.inputs['Color'])
w['v202'] = ('צל לא כחול: לקרני תאורה בלבד צבע השמים מתערבב עם עותק לא רווי במשקל %.2f, בלי דיסקת השמש (בהירות %.0f–%.0f); השמים הנראים לא השתנו; מראה בלבד' % (K, LO, HI))
if not test:
    sc['model_version'] = 'v202'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v202', outp, K)
