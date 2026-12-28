# v273 – סבב הענן 28.12.2026 02:35. מראה בלבד: מידות החוץ של השולחן (2x1 אמות, גובה 1.5 – הנחת מודל, M147; על רצפת העזרה z 16) לא משתנות.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v273_shulchan_shayish_kevesh_even.py work/model.blend [--test] [--out X.blend]
#
# ממצא 102 (ענן 27.12 20:35, V268b): שולחן השיש שבמערב הכבש (shulchan_shayish_maarav_kevesh) נראה ממרחק כשולחן עץ –
#   ארבע רגליים מחורטות, מסגרת ושלב תחתון (v61, T-700 – "עיצוב מסורתי, הנחת מודל אסתטית").
#   המקור: "ושנים במערב הכבש, אחד של שיש ואחד של כסף, על של שיש היו נותנין את האברים" (שקלים ו,ד; בתורת אמת "נותנים");
#   "ושני שלחנות היו במערב הכבש" (רמב"ם בית הבחירה ב,טו). צורת השולחן אינה מפורשת במקור.
#   הכרעה (בלי מקור לצורה): רגלי מחרטה ומסגרת הן צורה של נגרות, לא של אבן; שולחן שיש שעליו מניחים איברים – לוח על בסיס אבן מלא.
#   התיקון: הלוח ופס הפרופיל שמתחתיו (z 17.38–17.5) נשארים כמו שהם. הרגליים, המסגרת והשלבים מוחלפים בבסיס אבן מלא
#   (x ‎-83.39..-82.61, y 1.11..2.89 – בדיוק בקווי הרגליים מבחוץ, פחות 0.08) ובמסד נמוך (z 16.0–16.12) בקו הרגליים הישנות.
#   תיבת התחום של העצם (‎-83.5..-82.5, 1..3, 16..17.5) לא זזה: assert. החומר (marble_tavla_moked_v264, Object/Generated) לא משתנה.
#   הרשת הישנה נשמרת בקובץ (fake user, shulchan_shayish_maarav_kevesh_v61_archv273). צורת הבסיס – הנחת מודל, אינה מידה.
import bpy, bmesh, sys, mathutils

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v273' and not test: print('already v273'); sys.exit(0)
assert sc.get('model_version') == 'v272', sc.get('model_version')

ob = D.objects['shulchan_shayish_maarav_kevesh']
assert ob.data.users == 1 and not ob.modifiers
mw = ob.matrix_world.copy(); inv = mw.inverted()
def bbw(o):
    p = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    return [tuple(round(min(v[i] for v in p), 4) for i in range(3)), tuple(round(max(v[i] for v in p), 4) for i in range(3))]
bb0 = bbw(ob); mats0 = [m.name for m in ob.data.materials]
assert bb0 == [(-83.5, 1.0, 16.0), (-82.5, 3.0, 17.5)], bb0

old = ob.data
old_keep = old.copy(); old_keep.name = 'shulchan_shayish_maarav_kevesh_v61_archv273'; old_keep.use_fake_user = True

bm = bmesh.new(); bm.from_mesh(old)
# איים: שומרים רק את האיים שכולם מעל z 17.38 (הלוח ופס הפרופיל)
seen = set(); drop = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; comp = []; seen.add(v.index)
    while st:
        x = st.pop(); comp.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    if min((mw @ c.co).z for c in comp) < 17.379: drop += comp
nkeep = len(bm.verts) - len(drop)
bmesh.ops.delete(bm, geom=drop, context='VERTS')
assert nkeep == 16 and len(bm.verts) == 16, (nkeep, len(bm.verts))
top_old = sorted(tuple(round(c, 5) for c in v.co) for v in bm.verts)

def box(x0, y0, z0, x1, y1, z1, bev):
    r = bmesh.ops.create_cube(bm, size=1.0)
    vs = r['verts']
    for v in vs:
        w = mathutils.Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
        v.co = inv @ w
    if bev > 0:
        es = list({e for v in vs for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=es, offset=bev, segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)

box(-83.47, 1.03, 16.00, -82.53, 2.97, 16.12, 0.015)    # מסד, בקו הרגליים הישנות מבחוץ
box(-83.39, 1.11, 16.12, -82.61, 2.89, 17.38, 0.02)     # בסיס אבן מלא
box(-83.44, 1.06, 17.30, -82.56, 2.94, 17.38, 0.012)    # כרכוב צר מתחת לפס הפרופיל
for fc in bm.faces: fc.smooth = False; fc.material_index = 0
bm.normal_update()
me = D.meshes.new('shulchan_shayish_maarav_kevesh_v273')
bm.to_mesh(me); bm.free()
for m in old.materials: me.materials.append(m)
ob.data = me
assert bbw(ob) == bb0, (bbw(ob), bb0)
assert [m.name for m in ob.data.materials] == mats0
# הלוח העליון לא זז: אותם 16 קודקודים
top_new = sorted(tuple(round(c, 5) for c in v.co) for v in me.vertices if (mw @ v.co).z >= 17.379)
assert all(t in top_new for t in top_old), 'top moved'
ob['v273'] = 'בסיס אבן מלא במקום רגלי מחרטה ומסגרת (ממצא 102; מראה בלבד, מידות החוץ לא זזו); הרשת הישנה: shulchan_shayish_maarav_kevesh_v61_archv273'
ob['design'] = str(ob['design']) + '; v273: לוח על בסיס אבן מלא ומסד (צורה של אבן ולא של נגרות) – הנחת מודל'
print('verts', len(me.vertices), 'faces', len(me.polygons), 'old kept', old_keep.users)

if not test:
    sc['model_version'] = 'v273'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v273 ok', outp)
