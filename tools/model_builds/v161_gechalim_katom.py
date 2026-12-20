# v161 – סבב הענן 20.12.2026 08:35. מראה בלבד (חומרים): שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v161_gechalim_katom.py work/model.blend [--test] [--out X.blend]
#
# ממצא 38, המשך (אחרי v160): בבדיקה בעין של TP23l (ריצה 50587414557) ערימת הגחלים במדורה נראית ורדרדה-סלמון ובהירה כמעט לבן,
# לא כגחלי עצים. הסיבה: (1) בחומר ember_bed_T089 רמפת Voronoi מגיעה לצבע המלא כבר ב-0.55, כך שרוב השטח זוהר, וגוון
# אדום רווי (0.85,0.22,0.03) יוצא ורדרד אחרי מיפוי הטונים; (2) ברמפת moked_gechalim_v157 ובגוף האש moked_bsis_esh_v157
# האדום עמוק מאוד (0.55,0.035,0 / 0.7,0.06,0.005) ויוצא ורוד; (3) פליטה חזקה (2.5) רוויה ללבן-ורדרד בחשיפה 1.4.
# A/B מקומי 1024x512/16: אובך המוקד (moked_haze_v54) ולשונות האש אינם הגורם – נבדק בהסתרה.
# התיקון: למשכב המדורה (fire__moked_medura_bed) עותק חומר משלו – רוב השטח אפר-פחם כהה, זוהר כתום רק בסדקים שבין התאים.
# החומר המקורי ember_bed_T089 נשאר כמות שהוא על מזבח העולה (fire__ember_bed_T089). רמפת הגחלים וגוף האש מוזזים לכתום, והפליטה יורדת (גחלים 2.5→1.2, משכב 1.6→1.0).
# מקור למקום כמו v153–v160: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); מידות א,ו ופירוש המשניות לרמב"ם שם.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v161' and not test: print('already v161'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v160', sc.get('model_version')

def r3(c): return tuple(round(x, 3) for x in c)

# 1. משכב המדורה – חומר משלו
bed = D.objects['fire__moked_medura_bed']
src = D.materials['ember_bed_T089']
assert bed.material_slots[0].material == src
m = src.copy(); m.name = 'moked_medura_bed_v161'
for s in bed.material_slots:
    if s.material == src: s.material = m
nt = m.node_tree
bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
cr = next(n for n in nt.nodes if n.type == 'VALTORGB')
vo = next(n for n in nt.nodes if n.type == 'TEX_VORONOI')
bs.inputs['Base Color'].default_value = (0.06, 0.055, 0.05, 1.0)   # אפר-פחם
bs.inputs['Emission Strength'].default_value = 1.0
vo.inputs['Scale'].default_value = 22.0
e = cr.color_ramp.elements
e[0].position = 0.0;  e[0].color = (0.0, 0.0, 0.0, 1.0)
e[1].position = 0.45; e[1].color = (0.0, 0.0, 0.0, 1.0)
e3 = e.new(0.62); e3.color = (0.75, 0.16, 0.01, 1.0)
e4 = e.new(0.85); e4.color = (1.0, 0.42, 0.07, 1.0)
m['v161'] = 'ממצא 38: משכב המדורה – אפר-פחם כהה, זוהר כתום רק בסדקים (Voronoi 0.45–0.85), פליטה 1.0. עותק של ember_bed_T089'

# 2. רמפת הגחלים
g = D.materials['moked_gechalim_v157']
ge = next(n for n in g.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements
assert r3(ge[1].color[:3]) == (0.55, 0.035, 0.0) and r3(ge[2].color[:3]) == (1.0, 0.3, 0.03), [r3(x.color) for x in ge]
ge[1].color = (0.7, 0.13, 0.005, 1.0)
ge[2].color = (1.0, 0.45, 0.08, 1.0)
gbs = next(n for n in g.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
assert round(gbs.inputs['Emission Strength'].default_value, 2) == 2.5
gbs.inputs['Emission Strength'].default_value = 1.2
g['v161'] = 'ממצא 38: רמפה כתומה יותר (0.55,0.035,0 -> 0.7,0.13,0.005; 1.0,0.3,0.03 -> 1.0,0.45,0.08), פליטה 2.5 -> 1.2'

# 3. גוף האש הנמוך
b = D.materials['moked_bsis_esh_v157']
em = next(n for n in b.node_tree.nodes if n.type == 'EMISSION')
assert r3(em.inputs['Color'].default_value[:3]) == (0.7, 0.06, 0.005)
em.inputs['Color'].default_value = (0.9, 0.24, 0.025, 1.0)
b['v161'] = 'ממצא 38: גוף האש כתום-אדום (0.7,0.06,0.005 -> 0.9,0.24,0.025)'

if not test:
    sc['model_version'] = 'v161'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v161 ok', outp)
