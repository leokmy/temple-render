# v335 – סבב הענן 30.12.2026 23:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום עצם ושום קודקוד לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v335_amud_ashan_tzfifut.py work/model.blend [--test] [--out X.blend] [--dens D]
#        (--dens לניסוי A/B בלבד; ברירת המחדל היא הנוסח שנבחר)
#
# ממצא 154 (TP11p, ריצה 52835724852): מרחוק (מבט על מן המזרח, שמש של עשר בבוקר) עמוד העשן הוא תפר דק על זהב האולם
#   ונמוג מעל הגג. v334 הרחיב את העמוד, ועדיין העמוד חלש מרחוק.
#   A/B מקומי (סבב 22:35, אור ערב; וסבב זה, שמש az ‎-35 el 47 – כמו TP11): מכפיל צפיפות הבסיס v59_base_density
#     0.7 (×1) / 1.4 (×2) / 1.75 (×2.5) – 360x540/16, 60 מ"מ מ-TP11 אל העמוד: ב-×1 העמוד נמוג מעט מעל הגג; ב-×2 וב-×2.5
#     הוא נמשך ברור הרחק מעל הגג. ומקרוב (V334a, 480x270/16) – לבדוק שאינו חוזר להיות "צינור לבן אטום" (ממצא 152, v332).
#   התיקון: v59_base_density 0.7 → DENS. השיפוע הרדיאלי הרך (v332), הגל בשפה, הרוחב (v334) והגובה – לא משתנים.
#   העמוד זקוף ואינו מתפזר – "ולא נצחה הרוח את עמוד העשן" (אבות ה,ה); "אין מזיזות אותו ממקומו" (יומא כא,א);
#     "ואבדורי לא הוה מיבדר" (יומא כא,ב). עוצמת העשן – הנחת מודל חזותית, בלי מקור למידה ובלי טענה למידה.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
DENS = float(args[args.index('--dens') + 1]) if '--dens' in args else 1.4
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v335test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v335' and not test: print('already v335'); sys.exit(0)
assert sc.get('model_version') == 'v334', sc.get('model_version')
def snap():
    return {o.name: (tuple(round(c, 5) for r in o.matrix_world for c in r),
                     tuple(round(c, 5) for v in o.data.vertices for c in v.co) if o.type == 'MESH' and o.name.startswith('smoke') else 0)
            for o in D.objects}
s0 = snap()
m = D.materials['smoke_maarachah_T104']; N = m.node_tree.nodes
n = N['v59_base_density']; assert n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 0.7) < 1e-6
assert 0.7 < DENS <= 1.75, DENS   # גבול: לא חוזרים לעומק האופטי של "הצינור האטום" (ממצא 152)
n.inputs[1].default_value = DENS
assert abs(N['Math.007'].inputs[1].default_value - 0.006) < 1e-6   # הרוחב של v334 לא משתנה
assert snap() == s0, 'עצם זז'
m['v335'] = 'עמוד העשן: צפיפות הבסיס 0.7→%s – נראה מרחוק מעל גג האולם (ממצא 154); מראה בלבד' % DENS
if not test: sc['model_version'] = 'v335'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v335 OK ->', outp, DENS)
