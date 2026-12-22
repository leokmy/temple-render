# v196 – סבב הענן 22.12.2026 11:34. תיעוד בלבד; שום מידה, מקום, רשת או חומר מוצג לא שונו.
# הערות הבודק של v195 (data/checker_2026-12-22_v195_pnim_bachutz.md), לא מעכבות:
#   1. בתכונות הישנות של gold_ulam_chazit_v79 (T1231, T1270, T1294, T1494, T1531) כתוב "מידות ד,א" כמקור.
#      לא מוחקים: מוסיפים לכל אחת הפניה לתכונת source של v195.
#   2. בתכונת source: "בהיכל מבפנים" ולא "בבית מבפנים". התכונה של v195 נשמרת כ-source_v195_orig, והנוסח המתוקן ב-source.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v196_hafnaya_zahav_chazit.py work/model.blend [--out X.blend]
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][0]
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v196': print('already v196'); sys.exit(0)
assert sc.get('model_version') == 'v195', sc.get('model_version')
g = bpy.data.materials['gold_ulam_chazit_v79']
REF = ' | v196: המקור לציפוי החזית – ראו תכונת source (כלל הפרויקט); מידות ד,א עוסקת בהיכל מבפנים.'
for k in ('T1231', 'T1270', 'T1294', 'T1494', 'T1531'):
    assert k in g.keys(), k
    if REF not in g[k]:
        g[k] = g[k] + REF
old = g['source']
assert old.startswith('v195:'), old
g['source_v195_orig'] = old
g['source'] = old.replace('עוסקת בבית מבפנים', 'עוסקת בהיכל מבפנים') + ' (v196: נוסח "בהיכל מבפנים", הערת הבודק של v195.)'
sc['model_version'] = 'v196'
bpy.ops.wm.save_mainfile(filepath=outp)
print('saved v196', outp)
