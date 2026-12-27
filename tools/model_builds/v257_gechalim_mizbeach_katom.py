# v257 – סבב הענן 27.12.2026 10:35. מראה בלבד (חומר): שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v257_gechalim_mizbeach_katom.py work/model.blend [--test] [--out X.blend]
#
# הערמה החומה-אדמדמה ליד הגזרים (בודק v224 הערה 3, בודק v235 הערה 4; בתור מאז 24.12): בתמונת הבדיקה V235a_gizrim_midarom_lemaala
# (ריצה 51695731012) יש מימין לגזרים, כלומר ממזרח להם (x≈-61), ערמה גרגרית בגוון חום-כתום-אדמדם. בדיקה ב-bpy: זה fire__ember_bed_T089
# (משכב הגחלים של המערכה הגדולה, 1.4x1.4, z 24.9–25.0), ולא התפוח (tapuach_ash_mound, אפור) ולא עצמי הארכיון (archive_T081 מוסתר ברינדור).
# הסיבה: החומר ember_bed_T089 הוא עדיין החומר המקורי – בסיס כמעט שחור, ורמפת Voronoi שמגיעה לאדום רווי (0.85,0.22,0.03) כבר ב-0.55,
# כך שרוב השטח פולט אדום בעוצמה 1.6. באור יום זה נראה כעפר אדמדם, ויש חשש שיתפרש כדם. v161 תיקן כבר את אותה בעיה במדורת בית המוקד
# (עותק moked_medura_bed_v161), והשאיר את המזבח כמות שהוא.
# התיקון: אותם ערכים של v161 גם על ember_bed_T089 – אפר-פחם כהה (0.06,0.055,0.05), זוהר כתום רק בסדקים שבין התאים (Voronoi 0.45–0.85),
# פליטה 1.0. המקור לגחלים ולמקום המערכה לא השתנה: תמיד א,ד ("ופנה את הגחלים הילך והילך"); ב,ד (מקום המערכה); רמב"ם תמידין ומוספין ב,ו–ח, יב (תוקן אחרי הבודק, data/checker_2026-12-27_v257_gechalim.md).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v257' and not test: print('already v257'); sys.exit(0)
assert sc.get('model_version') == 'v256', sc.get('model_version')

def r3(c): return tuple(round(x, 3) for x in c)

ob = D.objects['fire__ember_bed_T089']
m = D.materials['ember_bed_T089']
assert ob.material_slots[0].material == m and m.users == 1, (m.users,)
nt = m.node_tree
bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
cr = next(n for n in nt.nodes if n.type == 'VALTORGB')
vo = next(n for n in nt.nodes if n.type == 'TEX_VORONOI')
e = cr.color_ramp.elements
assert len(e) == 2 and r3(e[1].color[:3]) == (0.85, 0.22, 0.03), [r3(x.color) for x in e]
assert round(bs.inputs['Emission Strength'].default_value, 2) == 1.6
bs.inputs['Base Color'].default_value = (0.06, 0.055, 0.05, 1.0)   # אפר-פחם
bs.inputs['Emission Strength'].default_value = 1.0
vo.inputs['Scale'].default_value = 22.0
e[0].position = 0.0;  e[0].color = (0.0, 0.0, 0.0, 1.0)
e[1].position = 0.45; e[1].color = (0.0, 0.0, 0.0, 1.0)
e3 = e.new(0.62); e3.color = (0.75, 0.16, 0.01, 1.0)
e4 = e.new(0.85); e4.color = (1.0, 0.42, 0.07, 1.0)
m['v257'] = 'הערמה החומה-אדמדמה: משכב הגחלים במזבח – אפר-פחם כהה, זוהר כתום רק בסדקים (Voronoi 0.45–0.85), פליטה 1.6 -> 1.0, כמו v161'

if not test:
    sc['model_version'] = 'v257'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v257 ok', outp)
