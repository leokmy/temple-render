# v268 – סבב הענן 27.12.2026 20:35. מראה בלבד: שום מידה, שום קודקוד ושום עצם גאומטרי לא שונו.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v268_shulchanot_mitbachayim_kesef.py work/model.blend [--test] [--out X.blend]
#
# ממצא 101: שמונת שולחנות בית המטבחיים (shulchanot__m_ffffff_0.00_0.70_tex) היו בחומר limestone_ashlar (גזית),
#   אבל "שלשה עשר שלחנות היו במקדש, שמונה של שיש בבית המטבחיים, שעליהן מדיחין את הקרבים" (שקלים ו,ד; רמב"ם בית הבחירה ה,יד – נבדקו מול data/texts).
#   הם מקבלים את חומר השיש של v264 (marble_tavla_moked_v264). המיקום, המספר והגודל לא משתנים (assert על הקודקודים).
# ממצא 100: שולחן הכסף שבמערב הכבש (shulchan_kesef_maarav_kevesh, החומר silver_shulchan_v61, משתמש יחיד) נראה בז'-עצי:
#   חספוס 0.34–0.55 מחזיר את הרצפה החמה. מראה בלבד: בסיס 0.66→0.82 (ניטרלי-קריר), חספוס 0.18–0.30, קרוב ל-silver_klei_sharet (0.22).
# גוון השיש והכסף – הנחת מודל חזותית, לא מידה.
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v268' and not test: print('already v268'); sys.exit(0)
assert sc.get('model_version') == 'v267', sc.get('model_version')

# ממצא 101
mat = D.materials['marble_tavla_moked_v264']
ob = D.objects['shulchanot__m_ffffff_0.00_0.70_tex']
assert [s.material.name for s in ob.material_slots] == ['limestone_ashlar'], ob.material_slots[:]
co0 = [tuple(v.co) for v in ob.data.vertices]; mw0 = [tuple(r) for r in ob.matrix_world]
ob.material_slots[0].link = 'OBJECT'  # המש עשוי להיות משותף; משנים רק לעצם הזה
ob.material_slots[0].material = mat
ob['v268'] = 'ממצא 101: שיש (שקלים ו,ד) – חומר marble_tavla_moked_v264; מראה בלבד'
assert [tuple(v.co) for v in ob.data.vertices] == co0 and [tuple(r) for r in ob.matrix_world] == mw0

# ממצא 100
s = D.materials['silver_shulchan_v61']
assert s.users == 1
nt = s.node_tree.nodes
p = [n for n in nt if n.type == 'BSDF_PRINCIPLED'][0]
mr = nt['Map Range']
assert not p.inputs['Base Color'].links and abs(mr.inputs['To Min'].default_value - 0.34) < 1e-4
p.inputs['Base Color'].default_value = (0.82, 0.82, 0.80, 1.0)
mr.inputs['To Min'].default_value = 0.18
mr.inputs['To Max'].default_value = 0.30
s['v268'] = 'ממצא 100: בסיס 0.82, חספוס 0.18–0.30 (מראה בלבד)'
D.objects['shulchan_kesef_maarav_kevesh']['v268'] = s['v268']

if not test:
    sc['model_version'] = 'v268'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v268 ok', outp)
