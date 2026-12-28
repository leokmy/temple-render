# v298 – סבב הענן 29.12.2026 01:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v298_efer_kehe.py work/model.blend [--test] [--out X.blend]
#        [--ash 0.7] [--spec 0.25] [--avak 0.7]
#
# ממצא 131 (ענן 29.12 00:35, V297c): בשמש גבוהה (el 62) חלק מן הפירורים עדיין אפורים-בהירים, כאבן ולא כפחם מאובק.
#   הסיבה: החזר גבוה בצד המואר של ash_crumbs_v296 (צבע 0.8×0.5×0.82 ו-Specular 0.5) ושל אבק האפר (0.16) בפירורי הגחלים.
#   התיקון: חומרים חדשים (הקודמים נשארים בקובץ):
#   (1) ash_crumbs_v298 (עותק של v296): צבע הבסיס כפול --ash נוסף (סה"כ ×0.82×0.7), Specular 0.5→--spec – אפר דחוס ומט.
#   (2) ember_crumbs_v298 (עותק של v296): צבע אבק האפר כפול --avak (0.16→כ-0.11) – אבק כהה ולא חצץ.
#   מקורות: גחלים ואפר על המערכה – תמיד א,ד; ב,ב; רמב"ם תמידין ומוספין ב,יב–יג. הגוון – הנחת מודל חזותית.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
ASH = arg('--ash', 0.7); SPEC = arg('--spec', 0.25); AVK = arg('--avak', 0.7)
assert 0.4 <= ASH <= 1 and 0 <= SPEC <= 0.5 and 0.4 <= AVK <= 1
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v298' and not test: print('already v298'); sys.exit(0)
assert sc.get('model_version') == 'v297', sc.get('model_version')
ob = D.objects['fire__ember_crumbs_v274']; me = ob.data
assert [s.material.name for s in ob.material_slots] == ['ember_crumbs_v296', 'ash_crumbs_v296']
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
# (1) פירורי האפר
a = D.materials.get('ash_crumbs_v298') or D.materials['ash_crumbs_v296'].copy()
a.name = 'ash_crumbs_v298'
N = a.node_tree.nodes
k = round(0.82 * ASH, 4)
N['v296_hachaha'].inputs[7].default_value = (k, k, k, 1)
N['Principled BSDF'].inputs['Specular IOR Level'].default_value = SPEC
a['v298'] = f'אפר כהה ומט: צבע כפול {k} (היה 0.82), Specular {SPEC} (היה 0.5) (ממצא 131; מראה בלבד)'
ob.material_slots[1].material = a
# (2) אבק האפר בפירורי הגחלים
m = D.materials.get('ember_crumbs_v298') or D.materials['ember_crumbs_v296'].copy()
m.name = 'ember_crumbs_v298'
N = m.node_tree.nodes
c0 = (0.16, 0.155, 0.15)
N['v295_avak'].inputs[7].default_value = (c0[0] * AVK, c0[1] * AVK, c0[2] * AVK, 1)
m['v298'] = f'אבק האפר כפול {AVK} (ממצא 131; מראה בלבד)'
ob.material_slots[0].material = m
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v298'] = 'פירורי האפר כהים ומטים, אבק האפר כהה (ash_crumbs_v298, ember_crumbs_v298); מראה בלבד'
if not test:
    sc['model_version'] = 'v298'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v298 ok', outp, ASH, SPEC, AVK)
