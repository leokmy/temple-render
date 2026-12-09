# v42 – T-283: הפייס בלשכת הגזית – הכהנים עומדים בעיגול (יומא כה,א; תמיד א,ב; ג,א). סוכן א, לילה ט, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v42_payis_gazit.py work/model.blend   (שומר את הקובץ במקומו)
#
# המקורות (במילים שלנו; יומא כה,א ותמיד ג,א – אומת מול data/texts, לילה ל): הפייסות היו בלשכת הגזית, "חציה בקודש וחציה בחול" (יומא כה,א; רמב"ם בית
#   הבחירה ה,יז); הכהנים עומדים בעיגול ("בהקיפה"), והממונה בא ונוטל את המצנפת מראשו של אחד מהם, ומשם מתחיל למנות (יומא כה,א – לא כב,א:
#   "והכהנים מוקפין ועומדין כמין כוליאר, והממונה בא ונוטל מצנפת מראשו של אחד מהן" – אומת מול data/texts, לילה ל); "אמר להם הממונה: בואו והפיסו" (תמיד ג,א – הפייס השני; הראשון – תמיד א,ב).
# במודל: עשרה כהנים (המספר – הנחת מודל) עומדים באליפסה על הרצפה של חצי הלשכה שבקודש (בחלקה המזרחי, מפלס עזרת ישראל 13.5 –
#   M010; החצי שבחול נשאר במפלס החיל, כבמודל v38), פניהם אל המרכז, והממונה עומד בתוך העיגול. כל כהן – גוף kohen_B
#   (3.5 אמות, יחפים, בגדי כהונה: כתונת, אבנט, מגבעת; בלי פנים מזוהות) בלי העצים. הממונה – אב-הטיפוס kohen_avuka (v41):
#   הפייס הראשון היה לפני עלות השחר, והאור באבוקה – הנחת מודל לתאורה (תמיד א,ג מזכיר אבוקות בכתות, לא בפייס).
# ארכיון: לא הוחלפה גאומטריה – נוצר האוסף archive_v41 (ריק, עם הערה) לפי הנוהג.
import bpy, sys, math
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene

def bbox(o):
    v = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]

arc = D.collections.get('archive_v41') or D.collections.new('archive_v41')
arc['note'] = 'v42: לא הוחלפה גאומטריה של v41 – נוסף עיגול הפייס בלשכת הגזית (T-283) בלבד'
arc.hide_render = True

protos = D.collections.get('kohen_protos') or D.collections.new('kohen_protos')
KB = D.collections['kohen_B']
cP = D.collections.get('kohen_omed')
if cP is None:                                   # כהן עומד – גוף kohen_B בלי העצים
    cP = D.collections.new('kohen_omed'); protos.children.link(cP)
    for o in KB.objects:
        if not o.name.startswith('log'): cP.objects.link(o)
cP.hide_render = False
cA = D.collections['kohen_avuka']

g1, g2 = bbox(D.objects['gazit__m_ffffff_0.00_0.90_tex'])
WS = -22.5                                       # כותל העזרה הדרומי (measure_guard v38)
# חצי הלשכה שבקודש יושב על שני מפלסים: עזרת ישראל (13.5, M010) במזרח ועזרת כהנים (16, M020) במערב (הגבול x≈-45).
# העיגול כולו על מפלס עזרת ישראל – החצי המזרחי (x ‎-45..‎-35), כדי שכולם יעמדו על רצפה אחת.
cx = -40.0; cy = (WS + g2[1]) / 2
RX, RY, N = 3.1, 1.85, 10

dg = bpy.context.evaluated_depsgraph_get()
def floor_z(x, y):
    hit, loc, n, i, ob, mw = sc.ray_cast(dg, Vector((x, y, 20.0)), Vector((0, 0, -1)))
    return (loc.z, ob.name) if hit else (13.5, None)

pc = D.collections.get('payis_v42') or D.collections.new('payis_v42')
if pc.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(pc)
for o in list(pc.objects): D.objects.remove(o, do_unlink=True)

def place(name, coll, x, y, rot, title):
    z, ob = floor_z(x, y)
    e = D.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = coll
    e.location = (x, y, z); e.rotation_euler = (0, 0, rot)
    e['T'] = 'T-283'; e['version'] = 'v42'; e['title_he'] = title; e['height_amot'] = 3.5; e['floor_obj'] = ob or ''
    e['source'] = 'יומא כב,א; כה,א; תמיד א,ב; ג,א (יומא כה,א ותמיד ג,א – אומת מול data/texts, לילה ל); מספר הכהנים – הנחת מודל'
    pc.objects.link(e); return e, z, ob

out = []
for i in range(N):
    a = 2 * math.pi * (i + 0.5) / N
    x, y = cx + RX * math.cos(a), cy + RY * math.sin(a)
    dx, dy = cx - x, cy - y                     # פונה אל המרכז; הגוף פונה במקור ל-‎-y
    rot = math.atan2(dx, -dy)
    e, z, ob = place('kohen_payis_%02d' % (i + 1), cP, x, y, rot, 'כהן בעיגול הפייס – לשכת הגזית')
    out.append((e.name, round(x, 2), round(y, 2), round(z, 2), ob))
m, z, ob = place('kohen_payis_memune', cA, cx + 1.2, cy, math.atan2(-1, 0), 'הממונה – "בואו והפיסו" (תמיד ג,א)')
m['note'] = 'הממונה בתוך העיגול; האבוקה בידו – הנחת מודל לתאורת הפייס שלפני עלות השחר'
out.append((m.name, round(cx + 1.2, 2), round(cy, 2), round(z, 2), ob))
for p in out: print('PAYIS', p)
pc['center'] = (cx, cy); pc['radii'] = (RX, RY)
pc['note'] = 'עיגול הפייס (יומא כה,א). הלשכה חציה בקודש וחציה בחול; העיגול בחצי שבקודש – הנחת מודל.'

sc['model_version'] = 'v42'
bpy.ops.wm.save_mainfile(filepath=f)
print('BUILT v42', f)
