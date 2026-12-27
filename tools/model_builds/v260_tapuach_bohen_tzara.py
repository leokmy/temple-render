# v260 – סבב הענן 27.12.2026 11:35. מראה בלבד, חומר בלבד: כיוונון v259 בערמת האפר שעל התפוח. אין שינוי בקודקודים.
# הממצא (בעין, V259a_tapuach_karov / V259a_tapuach_tzafon, ריצה 52091443863): בצפון השוליים נבלעים בגג טוב יותר מב-V258a,
#   אבל בדרום רצועת המעבר (0.15 אמה, הגרגור ב-15% בלבד) נראית כ"חצאית" חלקה בלי מרקם סביב הערמה, וקו החוץ שלה עדיין חד.
# התיקון: רצועה צרה יותר – 0.08 אמה (v259_toe, From Max), והגרגור בבסיס 45% (v259_bump_fac, To Min) במקום 15%.
# מקור: "החלו מעלין באפר על גבי התפוח" (תמיד ב,ב); רמב"ם תמידין ומוספין ב,יג. מראה האפר – החלטת עיצוב (M073).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v260_tapuach_bohen_tzara.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
H = opt('--h', 0.08); BUMP0 = opt('--bump0', 0.45)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v260' and not test: print('already v260'); sys.exit(0)
assert sc.get('model_version') == 'v259', sc.get('model_version')
N = bpy.data.materials['ash_T089_tapuach_v213'].node_tree.nodes
N['v259_toe'].inputs['From Max'].default_value = H
N['v259_bump_fac'].inputs['To Min'].default_value = BUMP0
bpy.data.objects['tapuach_ash_mound']['v260'] = 'רצועת המעבר בשולי התפוח צרה יותר (%.2f אמה) והגרגור בבסיס %d%% – בלי "חצאית" חלקה; מראה בלבד (תמיד ב,ב)' % (H, round(BUMP0 * 100))
if not test:
    sc['model_version'] = 'v260'
    sc['v260_note'] = 'ash_T089_tapuach_v213: v259 toe blend tuned – height 0-%.2f, bump x%.2f at base. Material only, look only.' % (H, BUMP0)
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v260', outp)
