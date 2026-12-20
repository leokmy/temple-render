# v162 – סבב הענן 20.12.2026 09:35. נתונים בלבד (תוויות מקור): שום מידה, שום קודקוד, חומר או עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v162_tavit_makor_medura.py work/model.blend [--test] [--out X.blend]
#
# הבודק ההלכתי (data/checker_2026-12-20_medura_v161.md, ע-1): תווית המקור של לשונות המדורה הישנות (v65, מוסתרות ונשמרות)
# מייחסת את מקום המדורה למידות א,ז – ושם רק שני שערי בית המוקד, בלי מדורה. התיקון כמו בתווית של v153:
# תמיד א,א ("ומדורה היתה שם"); מידות א,ו ופירוש המשניות לרמב"ם שם ולתמיד ג,ג. אותו תיקון בהערת הסצנה v65_note.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v162' and not test: print('already v162'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v161', sc.get('model_version')

NEW = 'תמיד א,א ("ומדורה היתה שם"); מידות א,ו ופירוש המשניות לרמב"ם שם ולתמיד ג,ג'
o = D.objects['fire__moked_medura_lehavot_v65']
old = o['source']
assert '; מידות א,ז – מקום' in old, old
o['source'] = old.replace('; מידות א,ז – מקום', '; ' + NEW + ' – מקום')
o['v162'] = 'תווית מקור: מידות א,ז -> ' + NEW + ' (הבודק ההלכתי 20.12.2026, ע-1)'

n = sc['v65_note']
assert 'במדורת בית המוקד, נפח 14→8 (משנה שבת א,יא; מידות א,ז)' in n
sc['v65_note'] = n.replace('במדורת בית המוקד, נפח 14→8 (משנה שבת א,יא; מידות א,ז)',
                           'במדורת בית המוקד, נפח 14→8 (משנה שבת א,יא; ' + NEW + ')')
sc['v162_note'] = 'v162: תיקון תווית המקור של המדורה (v65) ממידות א,ז לתמיד א,א; מידות א,ו ופיה"מ – נתונים בלבד'

if not test:
    sc['model_version'] = 'v162'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v162 ok', outp)
