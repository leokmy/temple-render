# v204 – סבב הענן 23.12.2026 16:34. מראה (חומר) בלבד: שום קודקוד, מידה או מקום לא השתנו.
# הממצא (הערת הבודק 5, data/checker_2026-12-23_machlokot_tp03.md; בעין, TP03f על v149, סבב הענן 23.12 16:34):
#   המעלות העליונות של חמש עשרה המעלות נבלעות זו בזו כמשטח קמור אחד ("כיפה"). הסיבה: מעל גובה העין (3.2 אמות) השלחים
#   מוסתרים ונראים רק הזקפים, באותו חומר ובאותה תאורה, עם שפה חדה לגמרי בלי שום קו – אין סימן היכן נגמרת מעלה.
#   באבן אמיתית שולי המדרגה מעוגלים מעט (שחיקה וסיתות), ולכן יש בכל שפה קו אור-צל דק.
# התיקון: עותק של limestone_ashlar בשם v204_maalot15_even רק לעצם maalot15 (שאר 67 המשתמשים בחומר לא משתנים),
#   וצומת Bevel (רדיוס 0.03 אמה, כסנטימטר וחצי) כנורמל הבסיס של שרשרת ה-Bump (herod_bump). לא נוגע בגוון ובמרקם.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v204_maalot15_shulayim.py work/model.blend [--test] [--out X.blend] [--r 0.03]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
R = float(args[args.index('--r') + 1]) if '--r' in args else 0.03
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v204' and not test: print('already v204'); sys.exit(0)
assert sc.get('model_version') == 'v203', sc.get('model_version')
o = bpy.data.objects['maalot15__m_ffffff_0.00_0.70_tex']
assert len(o.data.materials) == 1 and o.data.materials[0].name == 'limestone_ashlar'
m = o.data.materials[0].copy(); m.name = 'v204_maalot15_even'
o.data.materials[0] = m
N = m.node_tree.nodes; L = m.node_tree.links
hb = N['herod_bump']
assert not hb.inputs['Normal'].is_linked
b = N.new('ShaderNodeBevel'); b.name = b.label = 'v204_bevel'; b.samples = 8
b.inputs['Radius'].default_value = R
b.location = (hb.location.x - 200, hb.location.y - 200)
L.new(b.outputs['Normal'], hb.inputs['Normal'])
m['v204'] = ('שולי חמש עשרה המעלות: Bevel %.3f אמה בנורמל (עותק של limestone_ashlar לעצם maalot15 בלבד), '
             'כדי שכל מעלה תיראה מעל גובה העין (מידות ב,ה; הערת הבודק 5); מראה בלבד' % R)
if not test:
    sc['model_version'] = 'v204'
    sc['v204_note'] = 'maalot15: own copy of limestone_ashlar with Bevel normal r=%.3f (step edges read). Look only.' % R
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v204', outp, R)
