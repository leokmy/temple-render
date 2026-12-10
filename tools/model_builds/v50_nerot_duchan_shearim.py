# v50 – שבע להבות נפרדות, הדוכן (9 כינורות), וסגירת החללים השחורים בצדי בתי השערים. סוכן א, לילה יז, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v50_nerot_duchan_shearim.py work/model.blend   (שומר את הקובץ במקומו)
#
# אף מידה מספרית לא שונתה. מה שנעשה:
# T-393: menorah_flames (רשת אחת, 7 להבות) פוצלה לשבעה אובייקטים menorah_flames_n1..n7 – להבה לכל נר, לפי מקום L_ner_i
#   (שמות ל,ז–ח; תמיד ג,ט; ו,א). צורת המנורה (קנים עגולים) והנרות לא נגעו. המקור – archive_v49/archv49_menorah_flames.
#   sc['lamps_spec'] – מפתח למצב הנרות בשוט (shot.lamps_state, T-368): before – כל השבע "מן הערב" (להבה קטנה ועמומה);
#   hatava5/5of7 – חמש מוטבות במלואן ושתיים עמומות; hatava2/7of7 – כל השבע במלואן. סדר אביי: חמש נרות ← זריקת התמיד ← שתי נרות
#   (יומא לג,א; תמיד ג,ט; ו,א – אומת). השתיים שנשארות להטבה השנייה – נר 4 (האמצעי, "נר מערבי" בשיטת צפון–דרום;
#   כך בזוהר פנחס שבערך menorah) ונר 3 שלידו – הנחת מודל (אושרה ב-T-718, בודק לילה לג: רמב"ם בית הבחירה ג,ח; ג,יב). הנרות אינם כבים (תמיד ו,א – "מצא... דולקין"), רק עמומים.
# T-392: החללים השחורים בצדי בתי השערים (שוט V49_chel_maalot_south): הפאות הדרומיות/הצפוניות של גושי הרצפה
#   azara__..._0.70 (z 6–13.47) ו-ezratKohanim (z 13.5–16) חפפו בדיוק את פני חומת העזרה (y ‎-27.5 / 117.5) – משטחים מתלכדים,
#   Cycles הצל אותם לשחור. הפאות האלה (בתוך עובי החומה, ובפתח השער – מאחורי המעלות) הוסרו; הקודקודים נשארו, ולכן כל
#   תיבה ומידה נשארו כשהיו. המקור – archive_v49.
# T-380: על הדוכן (מידות ב,ו – מעלה אמה ועליה שלש מעלות של חצי אמה; נבדק ב-measure_guard מסבב 24): 12 לויים שרים, 2 נבלים,
#   צלצל אחד (בן ארזא) – ו-10 כינורות → 9, כדי שמה שרואים יתאים לשכבת השיר בפסקול (T-369/T8: 9 כינורות). ערכין ב,ה "אין
#   פוחתין מתשעה כינורות" – 9 ו-10 כשרים שניהם; זו התאמה, לא תיקון. הכינור levi_kinor_N5 – לארכיון; הנבל levi_nevel_N6
#   עבר למקומו (y 53.2) – מקום על הדוכן, לא מידה. סה"כ 24 לויים על הדוכן (12 שרים + 12 מנגנים); "אין פוחתין משנים עשר" (ערכין ב,ו)
#   – מינימום; לא הופחתו.
import bpy, bmesh, sys, json
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v50': print('already v50'); sys.exit(0)
assert sc.get('model_version') == 'v49', sc.get('model_version')

arc = D.collections.get('archive_v49') or D.collections.new('archive_v49')
if arc.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(arc)
arc.hide_render = True; arc.hide_viewport = True
arc['note'] = 'v50: להבות המנורה כרשת אחת; גושי הרצפה עם הפאות החופפות לחומה; הכינור העשירי'

def archive(o, why):
    c = o.copy()
    if o.data is not None: c.data = o.data.copy()
    c.name = 'archv49_' + o.name
    for col in list(c.users_collection): col.objects.unlink(c)
    arc.objects.link(c); c.hide_render = True; c.hide_viewport = True; c['archived'] = why
    return c

# ---------- T-393: שבע להבות ----------
fl = D.objects['menorah_flames']
archive(fl, 'v50 (T-393): פוצלה לשבע להבות menorah_flames_n1..n7')
lights = {i: D.objects['L_ner_%d' % i] for i in range(1, 8)}
mw = fl.matrix_world
groups = {i: [] for i in range(1, 8)}
for p in fl.data.polygons:
    c = mw @ p.center
    i = min(lights, key=lambda k: abs(lights[k].location.y - c.y))
    groups[i].append(p.index)
home = fl.users_collection[0]
for i, idx in groups.items():
    bm = bmesh.new(); bm.from_mesh(fl.data)
    keep = set(idx)
    bmesh.ops.delete(bm, geom=[f_ for f_ in bm.faces if f_.index not in keep], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    me = D.meshes.new('menorah_flames_n%d' % i); bm.to_mesh(me); bm.free()
    for m in fl.data.materials: me.materials.append(m)
    o = D.objects.new('menorah_flames_n%d' % i, me); o.matrix_world = mw.copy(); home.objects.link(o)
    # ציר הסיבוב/הקנה – בבסיס הלהבה, כדי ש"עמום" יקטין את הלהבה כלפי הפתילה
    vs = [o.matrix_world @ v.co for v in me.vertices]
    base = Vector((sum(v.x for v in vs) / len(vs), sum(v.y for v in vs) / len(vs), min(v.z for v in vs)))
    me.transform(__import__('mathutils').Matrix.Translation(o.matrix_world.inverted() @ base * -1))
    o.location = base
    o['ner'] = i; o['T'] = 'T-393'; o['version'] = 'v50'
    o['source'] = 'שמות כה,לז; תמיד ג,ט; ו,א; יומא לג,א (סדר ההטבה – אומת)'
    lights[i]['ner'] = i
    print('flame', i, len(idx), 'faces at y', round(base.y, 3))
D.objects.remove(fl)
TWO = [3, 4]
sc['lamps_spec'] = json.dumps(dict(
    T='T-393', two=TWO, dim_scale=0.55, dim_energy=0.3,
    states={'before': 'all_dim', 'hatava5': 'five', '5of7': 'five', 'hatava2': 'all', '7of7': 'all'},
    source='יומא לג,א; תמיד ג,ט; ו,א (אומת); השתיים – נר 4 (האמצעי, "נר מערבי" בשיטת צפון–דרום) ונר 3 – הנחת מודל'),
    ensure_ascii=False)

# ---------- T-392: פאות חופפות לחומת העזרה ----------
WALL_Y = (-27.5, 117.5)
removed = {}
for nm in ('azara__m_ffffff_0.00_0.70_tex', 'ezratKohanim__m_ffffff_0.00_0.70_tex'):
    o = D.objects[nm]
    archive(o, 'v50 (T-392): לפני הסרת הפאות שחפפו את פני חומת העזרה (חלל שחור בצדי בתי השערים)')
    me = o.data.copy(); o.data = me
    bm = bmesh.new(); bm.from_mesh(me); M = o.matrix_world; R = M.to_3x3()
    kill = []
    for f_ in bm.faces:
        ws = [M @ v.co for v in f_.verts]; n = (R @ f_.normal).normalized()
        for wy in WALL_Y:
            if all(abs(p.y - wy) < 0.02 for p in ws) and abs(abs(n.y) - 1) < 0.01: kill.append(f_); break
    removed[nm] = len(kill)
    bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
    bm.to_mesh(me); bm.free()
    o['T392'] = 'v50: הוסרו %d פאות שחפפו את פני חומת העזרה (y ‎-27.5/117.5) – קודקודים ומידות לא שונו' % len(kill)
print('T-392 removed faces', removed)
assert all(v >= 1 for v in removed.values()), removed

# ---------- T-380: 9 כינורות ----------
k = D.objects['levi_kinor_N5']; nv = D.objects['levi_nevel_N6']
y5 = k.location.y
archive(k, 'v50 (T-380): הכינור העשירי – הותאם לשכבת השיר (9 כינורות, T-369); ערכין ב,ה "אין פוחתין מתשעה"')
D.objects.remove(k)
nv['moved_v50'] = 'y %.2f → %.2f (מקום הכינור שהועבר לארכיון; מקום על הדוכן, לא מידה)' % (nv.location.y, y5)
nv.location.y = y5
du = D.collections['duchan_leviim_v30']
du['v50'] = 'T-380: 12 שרים, 9 כינורות, 2 נבלים, צלצל אחד (בן ארזא) – ערכין ב,ג–ו; מידות ב,ו'
sc['duchan_census'] = json.dumps(dict(shar=12, kinor=9, nevel=2, tziltzal=1, T='T-380',
                                      source='ערכין ב,ג (נבלים 2–6); ב,ה (כינורות 9 ומעלה; "והצלצל לבד"); ב,ו (12 לויים ומעלה)'), ensure_ascii=False)
sc['model_version'] = 'v50'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
print('saved v50', f)
