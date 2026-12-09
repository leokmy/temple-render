#!/usr/bin/env python3
# build_v51_am.py – מודל v51 (סוכן א, לילה יח, 9.12.2026): T-405 העם בעזרת ישראל בשעת השיר, ו-T-400 הצופה של "ברקאי".
# שימוש: python3 -I tools/build_v51_am.py work/model.blend work/model_v51.blend
#
# 1. שני פרוטוטיפים של ישראל (yisrael_A / yisrael_B): גוף הכהן (3.5 אמות, יחף) בבגד צמר צבוע – לא בגדי כהונה (בלי מגבעת, בלי אבנט,
#    בלי בגד לבן), בלי עיניים (בלי פנים מזוהות). ושני פרוטוטיפים של השתחוויה (yisrael_hisht_A/B) – "פישוט ידיים ורגליים"
#    (מגילה כב,ב "השתחואה — זו פישוט ידים ורגלים" – אומת, לילה כח): אותה דמות שוכבת על פניה, ראשה קדימה (‎-Y המקומי), תחתיתה בגובה 0.
# 2. 29 מישראל (yisrael_am_01..29) בעזרת ישראל (x ‎-44..-33, מידות ב,ו: אחת עשרה אמה), שלוש שורות (12, 12, ו-5 בשורה האחורית –
#    מול שער ניקנור המעבר פנוי), פניהם למערב (rz=-90),
#    מאחורי הדוכן; ובאותם מקומות 29 משתחווים (yisrael_hisht_01..29) – hide_render=True כברירת מחדל; שוט מראה אותם בשדה "show"
#    ומסתיר את העומדים ב-"hide" (render_frames). כלים א,ח: ישראל אינם נכנסים לעזרת כהנים אלא לצורך – בדיקה F18 ב-figure_census.
#    אבות ה,ה "עומדים צפופים ומשתחוים רוחים" (אומת, לילה כח): השורות 3.5 אמות זו מזו, כדי שהמשתחווים (3.5 אמות באורכם) לא ייגעו
#    זה בזה; בשורה – 3 אמות בין אדם לאדם.
# 3. kohen_tzofe_barkai – הצופה (kohen_omed) על ראש החומה המזרחית של הר הבית (גובה הרצפה נמדד בקרן: 22), פניו למזרח (rz=90).
#    תמיד ג,ב: "צאו וראו אם הגיע זמן השחיטה... האיר פני כל המזרח". מקום הצופה אינו מפורש במשנה – הנחת מודל (נרשם בשדה note).
# לא משנה שום מידה; measure_guard חייב לעבור.
import bpy, sys, math
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, DST = a[0], a[1]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
assert sc.get('model_version') == 'v50', sc.get('model_version')

ROOT = bpy.data.collections.new('am_yisrael_v51'); sc.collection.children.link(ROOT)
PROTOS = bpy.data.collections.new('yisrael_protos_v51'); ROOT.children.link(PROTOS)
lc = bpy.context.view_layer.layer_collection.children['am_yisrael_v51'].children['yisrael_protos_v51']; lc.exclude = True

base = bpy.data.collections['kohen_omed']
SKIP = ('eye_', 'avnet', 'migbaat')


def wool(name, rgb):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials['kohen_linen'].copy(); m.name = name
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for l in list(p.inputs['Base Color'].links): m.node_tree.links.remove(l)
    p.inputs['Base Color'].default_value = (*rgb, 1.0)
    if 'Roughness' in p.inputs:
        for l in list(p.inputs['Roughness'].links): m.node_tree.links.remove(l)
        p.inputs['Roughness'].default_value = 0.9
    if 'Sheen Weight' in p.inputs: p.inputs['Sheen Weight'].default_value = 0.3
    return m


def make_proto(name, mat, lying):
    c = bpy.data.collections.new(name); PROTOS.children.link(c)
    objs = []
    for o in base.all_objects:
        if o.type != 'MESH' or o.name.startswith(SKIP): continue
        n = o.copy(); n.data = o.data.copy(); n.name = '%s_%s' % (name, o.name.split('_kohen')[0])
        for i, s in enumerate(n.data.materials):
            if s and s.name == 'kohen_linen': n.data.materials[i] = mat
        c.objects.link(n); objs.append(n)
    if lying:
        # שוכב על פניו: סיבוב ‎-90° סביב ציר X (הראש – אל ‎-Y, קדימה), ואז מרכז הגוף לראשית ותחתיתו ל-0
        R = Matrix.Rotation(math.radians(-90), 4, 'X')
        for n in objs: n.data.transform(R @ n.matrix_world); n.matrix_world = Matrix.Identity(4)
        vs = [v.co for n in objs for v in n.data.vertices]
        z0 = min(v.z for v in vs); yc = (min(v.y for v in vs) + max(v.y for v in vs)) / 2
        T = Matrix.Translation((0, -yc, -z0))
        for n in objs: n.data.transform(T)
    return c


P = {}
for tag, rgb in (('A', (0.16, 0.085, 0.045)), ('B', (0.06, 0.08, 0.15))):   # צמר חום וכחול כהה – שלא ייראו כבגדי כהונה הלבנים
    m = wool('yisrael_wool_' + tag, rgb)
    P['stand_' + tag] = make_proto('yisrael_' + tag, m, False)
    P['hisht_' + tag] = make_proto('yisrael_hisht_' + tag, m, True)

FLOOR = 13.5   # עזרת ישראל – נמדד בקרן (ezratIsr)
dg = bpy.context.evaluated_depsgraph_get()
def floor_at(x, y, top=20.0):   # מתחת לכרכוב שער ניקנור (37.3)
    r = sc.ray_cast(dg, Vector((x, y, top)), Vector((0, 0, -1)))
    return r[1].z, (r[4].name if r[0] else None)

XS = [-40.55, -36.95, -33.4]   # שלוש שורות: המשתחווה בשורה הראשונה (ראשו ב-x ‎-43.98) והעומד בשורה האחרונה (גבו ב-‎-33.07) בתוך עזרת ישראל (‎-44..-33) – F18
YS = [24.0 + 3.0 * i for i in range(12)]  # 12 בשורה, ‎24–57 (מול שער ניקנור והמזבח)
k = 0
for r, x in enumerate(XS):
    for j, y in enumerate(YS):
        if r == len(XS) - 1 and 33.2 < y < 56.8: continue   # מסגרת שער ניקנור בולטת לעזרת ישראל (x ‎-34, y 34–56) – המעבר נשאר פנוי
        k += 1
        z, hit = floor_at(x, y)
        assert hit and hit.startswith('ezratIsr') and abs(z - FLOOR) < 0.01, (x, y, z, hit)
        tag = 'A' if (r + j) % 2 == 0 else 'B'
        for kind, hide in (('am', False), ('hisht', True)):
            e = bpy.data.objects.new('yisrael_%s_%02d' % (kind, k), None)
            e.instance_type = 'COLLECTION'; e.instance_collection = P[('stand_' if kind == 'am' else 'hisht_') + tag]
            # המשתחווה: הרגליים במקום שעמד, והגוף נשטח קדימה (מערבה) – מרכז הגוף ב-x פחות 1.75 אמה.
            e.location = (x if kind == 'am' else x - 1.75, y, z)
            e.rotation_euler = (0, 0, math.radians(-90))
            e.hide_render = hide; e.hide_viewport = hide
            e['station'] = 'shir'; e['role'] = 'העם בעזרת ישראל' + (' – משתחווים' if hide else '')
            e['source'] = 'תמיד ז,ג (הגיעו לפרק, תקעו, והשתחוו העם); כלים א,ח; אבות ה,ה (אומת)'
            ROOT.objects.link(e)

# הצופה של ברקאי
z, hit = floor_at(247.0, 70.0, 80.0)
assert hit and hit.startswith('hbwall'), hit
w = bpy.data.objects.new('kohen_tzofe_barkai', None)
w.instance_type = 'COLLECTION'; w.instance_collection = base
w.location = (247.0, 70.0, z); w.rotation_euler = (0, 0, math.radians(90))
w['station'] = 'barkai'; w['role'] = 'הצופה – "האיר פני כל המזרח"'
w['source'] = 'תמיד ג,ב; יומא ג,א (כח,א)'
w['note'] = 'מקום הצופה (ראש החומה המזרחית) – הנחת מודל; המשנה אומרת רק "צאו וראו"'
ROOT.objects.link(w)

sc['model_version'] = 'v51'
sc['v51_note'] = 'T-405: 29 מישראל בעזרת ישראל (עומדים) + 29 משתחווים (מוסתרים; show/hide בשוט); T-400: kohen_tzofe_barkai על החומה המזרחית'
bpy.ops.wm.save_as_mainfile(filepath=DST, compress=False)   # לא דחוס – xz -9e דוחס טוב יותר (models/temple_current.blend.xz)
print('saved', DST, 'figures', k, 'watcher z', z)
