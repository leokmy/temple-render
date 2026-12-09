# v46 – "לילה אמיתי" (T-355) והאוחזים בטלה מבין זוכי האברים (T-347). סוכן א, לילה יד, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v46_laila_ochzim.py work/model.blend   (שומר את הקובץ במקומו)
#
# T-355 – מה היה עד v45: בפריימים 1–960 מנורת השמש ‎-5.9° ואנרגיה 0, אבל שמי Nishita נשארו עם שמש ‎-0.5° (זוהר טרום-זריחה במזרח),
#   והלילה נשען על חשיפה ‎+2 – יצא אור דמדומים כחלחל, לא לילה. המקורות (אומתו – lashon_verified):
#   תמיד א,ג – "ושתי אבוקות של אור בידם"; תמיד א,ד – "לאור המערכה"; תמיד ב,ד – המערכה הגדולה; יומא א,ח.
#   מה נעשה (מפתחות CONSTANT בלבד, כמו השמש – מ-961 הכול חוזר בדיוק למצב v45):
#   1. שמי Nishita: בפריים 1 השמש ‎-8° (במקום ‎-0.5°) ועוצמת הרקע LAILA_SKY (שמי לילה כהים); מ-961 – כמו קודם (1.0).
#   2. L_laila_maaracha – אור חם רך (נקודה ברדיוס 3 אמות) מעל המערכה הגדולה, דולק רק ב-1–960: "לאור המערכה". המיקום – מרכז
#      fire__volume_T104_gedolah; לא שונו מידות המזבח והמערכות. L_altar_fire הקיים נשאר כמות שהוא.
#   3. אבוקות שתי הכתות (avuka_light_v41, באב-הטיפוס kohen_avuka): נורת נקודה חלשה – האנרגיה לא שונתה (120W) בלילה; מ-961 – 0
#      (באור יום אין צורך באבוקות, והכתות ממילא רק בשוטי לילה).
#   הכיול: SCENE_EXP['night'] ב-render_frames כויל מחדש מול visual_qa (ראה README, v46).
# T-347 – תמיד ד,א "מי שזכו באברים אוחזין בו" (לשון אומתה); רמב"ם תמידין ומוספין א,י (אוחזין ידיו ורגליו).
#   kohen_ochez_tamid_N/W קורבו אל הטלה, ידיהם מעל הרגליים: W ממערב ופניו למזרח – ברגליים הקדמיות ("ידיו"); N מצפון-מערב ופניו לדרום – באחוריות.
#   כל אחד קיבל role/station/payis_n של מעלי האברים (data/payis_roles.json: 5 "הראש והרגל", 6 "שתי הידיים").
#   נוסף אוחז שלישי kohen_ochez_tamid_S (7 – העוקץ והרגל) מצפון לזנב, פניו לדרום – הנחת מודל: המשנה אינה מונה כמה אוחזים.
#   התנוחה – עמידה של kohen_omed (אין עדיין אב-טיפוס כורע; משימה המשך). אין דם, אין חבל ("מעקדין", לא "כופתין").
# ארכיון: המקומות הקודמים של האוחזים נשמרים כמאפיין _v45_loc; אוסף archive_v45 (ריק, עם הערה) לפי הנוהג.
import bpy, sys, math, os
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
LAILA_SKY = float(os.environ.get('LAILA_SKY', 0.1))
LAILA_FIRE = float(os.environ.get('LAILA_FIRE', 18000))
LAILA_ELEV = math.radians(-8.0)
LAILA_TORCH = float(os.environ.get('LAILA_TORCH', 400))
LAILA_EXP = float(os.environ.get('LAILA_EXP', 1.0))

arc = D.collections.get('archive_v45') or D.collections.new('archive_v45')
arc['note'] = 'v46: לא הוחלפה גאומטריה של v45 – נוספו אור לילה (T-355) ומקומות האוחזים (T-347; הקודמים ב-_v45_loc)'
arc.hide_render = True

def fcurves(idblock):
    ad = idblock.animation_data
    out = []
    for l in ad.action.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out

def key_const(idblock, owner, prop, pairs, path):
    for fr, v in pairs:
        setattr(owner, prop, v); owner.keyframe_insert(prop, frame=fr)
    for fc in fcurves(idblock):
        if fc.data_path == path:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ---------- T-355: שמי לילה ----------
w = sc.world; nt = w.node_tree
sky = nt.nodes['Sky Texture']
for fc in fcurves(nt):
    if fc.data_path == 'nodes["Sky Texture"].sun_elevation':
        for k in fc.keyframe_points:
            if int(k.co[0]) == 1: k.co[1] = LAILA_ELEV; k.handle_left[1] = k.handle_right[1] = LAILA_ELEV
bg = nt.nodes['Background'].inputs['Strength']
key_const(nt, bg, 'default_value', [(1, LAILA_SKY), (961, 1.0)], 'nodes["Background"].inputs[1].default_value')

# ---------- T-355: אור המערכה בלילה ----------
def bb(o):
    v = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]
g1, g2 = bb(D.objects['fire__volume_T104_gedolah'])
lo = D.objects.get('L_laila_maaracha')
if lo is None:
    ld = D.lights.new('L_laila_maaracha', 'POINT'); lo = D.objects.new('L_laila_maaracha', ld); sc.collection.objects.link(lo)
ld = lo.data; ld.color = (1.0, 0.55, 0.22); ld.shadow_soft_size = 3.0
lo.location = ((g1[0] + g2[0]) / 2, (g1[1] + g2[1]) / 2, g2[2] + 5.0)   # גבוה מעל האש – מאיר את העזרה ולא שורף את ראש המזבח
lo['T'] = 'T-355'; lo['version'] = 'v46'; lo['source'] = 'תמיד א,ד – "לאור המערכה"; תמיד ב,ד – המערכה הגדולה'
lo['laila_only'] = True
key_const(ld, ld, 'energy', [(1, LAILA_FIRE), (961, 0.0)], 'energy')

# ---------- T-355: אבוקות – רק בלילה ----------
av = D.lights['avuka_light_v41']
key_const(av, av, 'energy', [(1, LAILA_TORCH), (961, 0.0)], 'energy')

# ---------- T-347: האוחזים ----------
t = D.objects['tale_tamid']; mw = t.matrix_world
col = D.collections['tamid_shechita_v45']
kc = D.collections['kohen_omed']
# רגלי הטלה (מקומי, מן v45): קדמיות y≈0.23–0.43, אחוריות y≈1.33–1.55, הפרסות ב-x≈-0.92 (מערב)
fore = mw @ Vector((-0.85, 0.33, 0.12)); hind = mw @ Vector((-0.85, 1.45, 0.12))
REACH = 0.62                      # הידיים של kohen_omed כ-0.6 אמה לפני מרכז הגוף
def place(name, x, y, rz, n, rid, he):
    k = D.objects.get(name)
    if k is None:
        k = D.objects.new(name, None); k.instance_type = 'COLLECTION'; k.instance_collection = kc; col.objects.link(k)
    else:
        k['_v45_loc'] = tuple(round(v, 3) for v in k.location)
    k.location = (x, y, t.location.z - 0.0); k.rotation_euler = (0, 0, rz)
    k['role'] = he; k['payis_n'] = n; k['payis_role'] = rid; k['station'] = 'shechita'
    k['source'] = 'תמיד ד,א – "מי שזכו באברים אוחזין בו"; רמב"ם תמידין ומוספין א,י'
    k['T'] = 'T-347'; k['version'] = 'v46'; k['pose'] = 'עמידה (אין אב-טיפוס כורע) – הנחת מודל'
    return k
# פנים (sin rz, -cos rz): rz=+pi/2 → מזרח
place('kohen_ochez_tamid_W', fore.x - REACH, fore.y, math.pi / 2, 6, 'yadayim',
      'אוחז בידיו (הרגליים הקדמיות) – מזוכי האברים: שתי הידיים (תמיד ד,א; ג,א)')
place('kohen_ochez_tamid_N', hind.x + 0.15, hind.y + REACH + 0.1, 0.0, 5, 'rosh_regel',
      'אוחז ברגליו (האחוריות) – מזוכי האברים: הראש והרגל (תמיד ד,א; ג,א)')
tail = mw @ Vector((0.02, 1.9, 0.4))
place('kohen_ochez_tamid_S', hind.x + 1.65, tail.y + 0.75, 0.0, 7, 'oketz_regel',
      'אוחז שלישי מצפון לגוף – מזוכי האברים (תמיד ד,א); מספר האוחזים – הנחת מודל')
for nm in ('kohen_ochez_tamid_W', 'kohen_ochez_tamid_N', 'kohen_ochez_tamid_S'):
    k = D.objects[nm]; print('OCHEZ', nm, tuple(round(v, 2) for v in k.location), round(math.degrees(k.rotation_euler[2])))

sc['night_exposure'] = LAILA_EXP      # render_frames: scene_time night קורא את החשיפה מן המודל (v45 ומטה – ‎+2)
sc['model_version'] = 'v46'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
print('saved v46', f, 'sky', LAILA_SKY, 'fire', LAILA_FIRE)
