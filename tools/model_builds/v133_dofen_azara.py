# v133 – סבב הענן, 17.12.2026 19:35. מראה בלבד: שום קודקוד ושום מידה לא שונו; רק שיוך חומר לפאות אנכיות.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v133_dofen_azara.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 40 (ענן 18:35, TP25 בלשכת בית שמניה): פס בהיר ומפוספס אנכית בתחתית הכותל המערבי של הלשכה.
# אובחן בהטלת קרניים מ-(‎-8,‎-4,9.2): זו הפאה המזרחית של רצפת העזרה המוגבהת (azara__m_ffffff_0.00_0.70_tex, x=-28,
#   z 6.0–13.47 – ההפרש בין עזרת הנשים לעזרת ישראל), והיא בחומר הרצפה azara_pavement_slabs. החומר מוטל ב-UV (FLAT),
#   ולכן בפאה אנכית מרקם הלוחות נמתח לפסים. מעליה (z 13.5 ומעלה) כותל העזרה (nikanor, limestone_ashlar).
# התיקון: לפאות האנכיות (|n.z| < 0.3) בכל העצמים שבחומר azara_pavement_slabs – חומר הכתלים limestone_warm
#   (מוטל ב-BOX, כמו כותלי העזרה azara__m_ffffff_0.00_0.90_tex). פאות הרצפה (האופקיות) נשארות כמות שהן.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v133' and not test: print('already v133'); sys.exit(0)
assert sc.get('model_version') == 'v132', sc.get('model_version')
PAV = bpy.data.materials['azara_pavement_slabs']; WALL = bpy.data.materials['limestone_warm']
tot = 0
for ob in bpy.data.objects:
    if ob.type != 'MESH' or not any(s.material == PAV for s in ob.material_slots): continue
    me = ob.data
    if me.users > 1: print('skip shared mesh', ob.name); continue
    pav_idx = {i for i, s in enumerate(ob.material_slots) if s.material == PAV}
    R = ob.matrix_world.to_3x3()
    vert = [p for p in me.polygons if p.material_index in pav_idx and abs((R @ p.normal).normalized().z) < 0.3]
    if not vert: continue
    wi = next((i for i, s in enumerate(ob.material_slots) if s.material == WALL), None)
    if wi is None:
        me.materials.append(WALL); wi = len(ob.material_slots) - 1
    for p in vert: p.material_index = wi
    tot += len(vert); print(ob.name, 'vertical faces ->', WALL.name, len(vert))
print('total', tot)
if not test:
    sc['model_version'] = 'v133'
bpy.ops.wm.save_mainfile(filepath=f)
print('v133 ok', sc.get('model_version'))
