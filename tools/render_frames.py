# render_frames.py – מרנדר רשימת שוטים מהמודל המלא (Cycles, מעבד בלבד).
# שימוש:
#   python3 -I tools/render_frames.py --blend work/model.blend --shots shots/test_v23.json --out work/out \
#          [--tex work/tex] [--w 960 --h 540 --s 8] [--shard 0 --shards 1] [--only NAME,NAME]
# קובץ השוטים (JSON): רשימה של אובייקטים, כל אחד באחת משתי הצורות:
#   {"name":"S06_mizbeach_0.4", "marker":"S06_mizbeach", "at":0.4}                 – מצלמת הסצנה בסמן
#   {"name":"DUCHAN_a", "loc":[x,y,z], "target":[x,y,z], "lens":30, "frame":6000} – מצלמה חופשית
#   שדה רשות "cut": {"z":50, "prefix":["bayit__",...]} – חתך לרינדור בלבד (T-214): עותק זמני של הרשת של כל אובייקט ששמו מתחיל
#   באחת הקידומות נחתך במישור z (כל מה שמעליו מוסר), ואחרי הרינדור הרשת המקורית חוזרת. הקובץ לא משתנה; האור נכנס מלמעלה.
#   "cap": true | ["bayit__"] (T-857, v68) – מכסה בחומר chatach_cap_v68 על מישור החתך (הקירות מלאים, החללים פתוחים);
#   רשימה – רק לעצמים בקידומות האלה (עצם-מעטפת של חלל, כמו heichal, נסגר כולו במכסה – לא לכלול אותו).
#   שדה רשות "hide": ["prefix",...] – מוסתרים לרינדור השוט הזה בלבד (מוחזרים אחריו).
#   שדה רשות "world_scale": 0.25 (T-933, לילה מד) – מכפיל את אור השמיים לשוט הזה בלבד (לילה אמיתי – אור המערכה מקור יחיד).
#   שדה רשות "world_scale_camera": 1.0 (ענן 29.12.2026, ממצא 139) – עם world_scale: המכפיל לקרני המצלמה בלבד (Light Path ‏Is Camera Ray).
#   כך world_scale משמש אור ממלא לצד המוצל, והשמיים שבתמונה נשארים בעוצמתם (בפנורמה world_scale 2.0 הלבין את השמיים). בלי השדה – כמו קודם.
#   שדה רשות "world_scale_glossy": 1.0 (ענן 29.12.2026, ממצא 142) – עם world_scale: המכפיל לקרני ההשתקפות (Is Glossy Ray) בלבד,
#   כך שהאור הממלא אינו מגדיל את בהק השמים בציפוי הזהב ובמתכת. בלי השדה – כמו קודם.
#   שדה רשות "show": ["prefix",...] (v51) – עצמים מוסתרים (hide_render) מוצגים לשוט הזה בלבד, למשל המשתחווים yisrael_hisht_.
#   שדות רשות "clip_start" (ברירת מחדל 0.1) ו-"ortho_scale" (מצלמה אורתוגרפית).
#   שדה רשות "exposure" (ברירת מחדל: ‎-4 נעול; S09 ‎-2.5; FIRE ‎-3 – ממצא T-093).
#   שדה רשות "scene_time" (T-262): "dawn" | "morning" | "noon" | "sunset" | "night" | "auto" – חשיפה אוטומטית לפי שעת היום,
#   במקום תיקון ידני לכל שוט (שוטי השקיעה נכשלו "חשוך מדי" ב-‎-4 ותוקנו ידנית ל-‎-2.3). שוט חופשי בלי "frame" מקבל גם את
#   פריים התאורה של אותה שעה (SCENE_FRAME). שדה רשות "interior": true (בתוך ההיכל/האולם) מוסיף +2 (‎-4 → ‎-2, כמו שוטי ההיכל).
#   סדר הקדימות: "exposure" מפורש > "scene_time" > קידומת שם (S09/FIRE) > "auto" לפי גובה השמש בפריים (מעל 8° – ‎-4 כמו קודם).
#   שדה רשות "lamps_state" (T-393, מודל v50 ומעלה): before | hatava5 | 5of7 | hatava2 | 7of7 – מצב שבעת הנרות לפי סדר אביי
#   (יומא לג,א; תמיד ג,ט; ו,א): נר שטרם הוטב – להבה קטנה ואור עמום (sc['lamps_spec']: dim_scale, dim_energy, two). בלי השדה – כל השבע במלואן.
#   שדה רשות "lights": true (T-539, לילה כו) – נשמר <name>_lights.json: מקורות האש מן המודל (המערכות, אבוקות, נרות) –
#   u/v בפריים, z, גלוי/מוסתר (tools/blender_depth.fire_lights); live_shot מעביר אותם ל-firelight במקום האיתור לפי צבע.
#   שדה רשות "depth": true (T-461, לילה כב) – אחרי הרינדור נשמר גם <name>_depth.npy (מרחק לאורך ציר המצלמה; NaN = שמיים)
#   בהטלת קרניים (tools/blender_depth.ray_depth) עם אותן הסתרות/חיתוך, ברזולוציה נמוכה ("depth_w"/"depth_h", ברירת מחדל 320×180),
#   כך שפריים החווה הופך לשוט חי ב-build_trailer --live (still_to_motion) עם עומק אמיתי. רק למצלמה חופשית (loc/target).
#   שדה רשות "film_lens": "all" | "haze,focus,bloom,ca,weave" (T-475, לילה כג; גם "lens" כמחרוזת – אז אורך המוקד מ-"focal") – אחרי הרינדור מופעל tools/film_lens.apply ("עדשה ואוויר",
#   T-470) על הפריים עם העומק הגאומטרי האמיתי של השוט (ray_depth – גם בלי "depth": true; לא MiDaS): ערפל אווירי, עומק שדה,
#   הילה, סטייה כרומטית. רשות: "focus": "d0,d1" (disparity 0..1; ברירת מחדל אוטומטית), "lens_t" (0..1, רגע המיקוד; ברירת מחדל 1).
#   שוט מנורה (menorah/hatava בשם, או "protect": "menorah") – המנורה נשארת בפוקוס (מסכת still_to_motion.menorah_mask).
#   הפריים הגולמי נשמר ב-<out>/raw/<name>.jpg להשוואה לפני/אחרי (visual_qa), ונכתב <name>_lens.json – כדי ש-build_trailer --live
#   לא יחיל את העדשה פעם שנייה. דורש numpy+opencv (מותקן לבד אם חסר).
#   שדה רשות "figures" (לילה כג, ברכת כהנים בטריילר v31): דמויות לרינדור השוט הזה בלבד – מופעים זמניים של אוסף קיים במודל
#   [{"coll": "kohen_omed", "loc": [x, y] או [x, y, z], "rot": 90}, ...] (z חסר – בקרן אל הרצפה; rot במעלות, 90 = פניו מזרחה).
#   "pose": "birkat" (T-491, לילה כה) – עותק זמני של הדמות בנשיאת כפים, הידיים מעל הראש (tools/birkat_pose.py).
#   שדה רשות "place" (T-1419, תחנה 10): [{"prefix": קידומת, "delta": [dx,dy,dz]}] – הזזה זמנית של עצמים קיימים לשוט הזה בלבד (כלי הברכה).
#   המודל אינו משתנה ואינו נשמר; המופעים נמחקים אחרי השוט. רק אוספי דמויות שכבר עברו בדיקה (בגדי כהונה, יחפים, 3.5 אמות).
#   שדה רשות "masks": ["kohanim"] (T-484, לילה כד; גם "people") – באותה הטלת קרניים של העומק (בלי רינדור נוסף) נשמרת מסכה מן המודל
#   <name>_kohanim.png (לבן = הקרן הראשונה פוגעת בעצם מאוסף kohen_*; ברזולוציה "mask_w"/"mask_h", ברירת מחדל 640×360, מוגדלת
#   לגודל הפריים) לצד <name>_depth.npy (העומק נשמר באותה רזולוציה). live_shot/build_trailer מעבירים אותה כ-mask_static להגנת הכהנים
#   (protect "kohanim") – במקום האיתור לפי צבע, שבפריימי רינדור חלקי (TF_07 0/3). רק למצלמה חופשית (loc/target).
#   שדה רשות "torches" (T-543, סוכן א, לילה כז): [{"object": "kohen_kita_E_1", "frames": [f0, f1, step], "local": [x,y,z]?}] – אחרי
#   הרינדור מוטל מיקום להבת האבוקה (עצם מונפש, או מופע אוסף kohen_avuka – הלהבה avuka_flame שבתוכו) לכל פריים בטווח אל מצלמת
#   השוט ונשמר <name>_torch_path.json: torches[i].path בפורמט "t:x:y;..." (t שניות מ-f0, x,y שברי הפריים) ו-points [t,x,y,z,גלוי].
#   live_shot ("torch": true בקליפ) ממפה אותו לחיתוך, גוזר d מן העומק (z → disparity כמו depth_from_file) ומעביר ל-still_to_motion
#   (torches / --torch_path). מקור: רמב"ם בית הבחירה ח,יא "ושתי אבוקות של אור בידם"; תמיד א,ג.
#   שדה רשות "sun": {"az": מעלות מן המזרח נגד כיוון השעון (דרום ‎-90), "el": גובה} (ענן 16.12) – כיוון השמש לשוט הזה בלבד
#   (אור השמש וצומת השמיים יחד; העקומות המונפשות מושתקות ומוחזרות אחרי הרינדור).
#   שדה רשות "pano": true (T-1273, סוכן א, תחנה 7) – פנורמה 360×180: מצלמת PANORAMA/EQUIRECTANGULAR של Cycles ביחס 2:1 (רוחב --w או
#   "pano_w", גובה חצי ממנו – לשוט הזה בלבד). רק מצלמה חופשית (loc/target); המבט מאוזן (האופק ישר), מרכז התמונה לכיוון target.
#   lens אינו בשימוש. חלונות הלהבות של menorah_probe מוטלים בהטלת equirect (tools/pano_proj.py; בדיקה: tools/test_pano_proj.py).
#   אין film_lens/depth/masks/lights/torches לשוט פנורמה.
# shard/shards: מחלק את הרשימה בין מחשבים (חוות רינדור). כל מחשב מרנדר את השוטים i שבהם i % shards == shard.
import bpy, os, sys, json, time
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def arg(k, d=None):
    return a[a.index(k) + 1] if k in a else d
BLEND = arg('--blend', 'work/model.blend'); SHOTS = arg('--shots'); OUT = arg('--out', 'work/out')
TEX = arg('--tex', os.path.join(os.path.dirname(os.path.abspath(BLEND)), 'tex'))
W, H, S = int(arg('--w', 960)), int(arg('--h', 540)), int(arg('--s', 8))
SHARD, SHARDS = int(arg('--shard', 0)), int(arg('--shards', 1)); ONLY = arg('--only')
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND))
# קישור מחדש של כל המרקמים לפי שם הקובץ – המודל נשמר עם נתיבים של מכולה אחרת
miss = []
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    p = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(p): im.filepath = p; im.reload()
    else: miss.append(os.path.basename(im.filepath))
if miss: print('WARN missing textures:', miss, flush=True)

sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 24; sc.cycles.seed = 7; sc.cycles.samples = S
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
sc.render.threads_mode = 'AUTO'
if os.environ.get('TEMPLE_THREADS'):  # המנוע המקומי מגביל ליבות, כדי שהמטען יספיק
    sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['TEMPLE_THREADS'])
try: sc.render.use_persistent_data = True   # T-069: אותה סצנה בין פריימים – בלי בנייה מחדש
except Exception: pass

EXP = {'default': -4.0, 'S09': -2.5, 'FIRE': -3.0}
# T-262: חשיפה לפי שעת היום. הערכים כוילו מול visual_qa: יום ‎-4 (v23–v37), שקיעה ‎-2.3 (v37_fix, ריצה 48126194824 – עברה).
# תאורת הסצנה קפיצית (מפתחות CONSTANT): פריימים 1–960 – השמש ‎-6° ואנרגיה 0 (לילה; ב-‎-1.2 יצא פריים שחור לגמרי, ממוצע 0.001,
# בדיקה מקומית 8.12); מ-961 – השמש 12° במזרח ("האיר פני כל המזרח", הזריחה של הסרט); 8641 – 18.6°; 10801 – 25°; 13681 – 1.9° במערב.
# לכן "dawn" = פריים 961 (אור ראשון מן המזרח) ולא פריים 1. "night" (פריים 1) כויל בריצה 48138204865: ‎+1 → בהירות 58.7, ‎+3 → 120.5 –
# נבחר ‎+2 (באמצע). "dawn" ‎-3.6 עבר בכל 18 שוטי החוץ של t266 (בהירות 40–190).
SCENE_EXP = {'dawn': -3.6, 'morning': -4.0, 'noon': -4.0, 'sunset': -2.3, 'night': 2.0}
SCENE_FRAME = {'dawn': 961, 'morning': 8641, 'noon': 10801, 'sunset': 13700, 'night': 1}
INTERIOR = 2.0
# T-355 (v46): "לילה אמיתי" – המודל נושא את חשיפת הלילה שלו (sc['night_exposure']; v46: 0 – אור המערכה והאבוקות, שמיים כהים).
if 'night_exposure' in bpy.context.scene: SCENE_EXP['night'] = float(bpy.context.scene['night_exposure'])
SUN = next((o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN' and not o.hide_render), None)
def sun_elev():
    if SUN is None: return 45.0
    import math
    d = SUN.matrix_world.to_3x3() @ Vector((0, 0, -1)); return math.degrees(math.asin(max(-1.0, min(1.0, -d.z))))
def auto_exp(e):
    """לפי גובה השמש במעלות: מעל 8° – ‎-4 (כמו קודם); 1.9° – ‎-2.3; מתחת לאופק – +2 (לילה, כויל בריצה 48138204865); ביניהם – קו ישר."""
    pts = [(-6.0, SCENE_EXP['night']), (1.9, -2.3), (8.0, -4.0)]   # v46: הלילה מן המודל (night_exposure)
    if e <= pts[0][0]: return pts[0][1]
    if e >= pts[-1][0]: return pts[-1][1]
    for (e0, x0), (e1, x1) in zip(pts, pts[1:]):
        if e0 <= e <= e1: return x0 + (x1 - x0) * (e - e0) / (e1 - e0)
def expo(sh):
    """נקרא אחרי frame_set – כדי ש-auto יקרא את גובה השמש של הפריים."""
    add = INTERIOR if sh.get('interior') else 0.0
    if 'exposure' in sh: return float(sh['exposure']), 'exposure'
    st = sh.get('scene_time')
    if st and st != 'auto':
        if st not in SCENE_EXP: raise SystemExit('scene_time לא מוכר: %r (מותר: %s, auto)' % (st, ', '.join(SCENE_EXP)))
        return SCENE_EXP[st] + add, 'scene_time=' + st
    if not st:
        for p, v in EXP.items():
            if p != 'default' and sh['name'].startswith(p): return v, 'prefix ' + p
    e = sun_elev(); return round(auto_exp(e) + add, 2), 'auto (sun %.1f°)' % e

# T-393: מצב הנרות לשוט (lamps_state). המודל (v50+) נושא את המפתח ב-sc['lamps_spec'] ושבע להבות menorah_flames_n1..n7.
LSPEC = json.loads(sc.get('lamps_spec', '{}') or '{}')
FLAMES = {o['ner']: o for o in bpy.data.objects if o.name.startswith('menorah_flames_n') and 'ner' in o}
NER_L = {o['ner']: o for o in bpy.data.objects if o.name.startswith('L_ner_') and o.type == 'LIGHT' and 'ner' in o}
NER_E0 = {i: o.data.energy for i, o in NER_L.items()}
NER_HR0 = {i: o.hide_render for i, o in FLAMES.items()}
def set_lamps(state):
    """מחזיר את רשימת הנרות העמומים (לרישום); None = כל השבע במלואן.
    T-1030 (א) (סוכן א, לילה מז; מודל v74): 'found2' – נרות two (3,4) דולקים בלהבה עמומה, חמשת האחרים בלי להבה
    ("מצא שני נרות מזרחיים דולקים" – תמיד ו,א; ג,ט; כסף משנה בית הבחירה ג,יב). במודל ישן בלי המצב – 'found2' מתקבל גם כך."""
    for i, o in FLAMES.items(): o.scale = (1, 1, 1); o.hide_render = NER_HR0[i]
    for i, o in NER_L.items(): o.data.energy = NER_E0[i]
    if not state or not LSPEC or len(FLAMES) != 7: return []
    mode = LSPEC['states'].get(state, 'found2' if state == 'found2' else None)
    if mode is None: raise SystemExit('lamps_state לא מוכר: %r (מותר: %s)' % (state, ', '.join(LSPEC['states'])))
    dim = list(range(1, 8)) if mode == 'all_dim' else (list(LSPEC['two']) if mode in ('five', 'found2') else [])
    if mode == 'found2':
        for i in range(1, 8):
            if i in dim: continue
            FLAMES[i].hide_render = True
            if i in NER_L: NER_L[i].data.energy = 0.0
    k = float(LSPEC['dim_scale'])
    for i in dim:
        FLAMES[i].scale = (k, k, k)
        if i in NER_L: NER_L[i].data.energy = NER_E0[i] * float(LSPEC['dim_energy'])
    return dim

MENORAH_OCC = ('menorah', 'L_ner_')   # T-900: הקרן אל הלהבה פוגעת בלהבה עצמה, בנר או בגביע – אינם מסתירים


def menorah_probe(sh, dim):
    """T-900 (הממציא, לילה מב): הטלת שבע להבות המנורה (menorah_flames_n1..n7) אל המצלמה של השוט, אחרי הרינדור.
    לכל נר: ner, bbox (פיקסלים, בגודל שרונדר), bbox_full (בגודל מלא – בלי dim_scale; חלון המדידה ב-visual_qa), dim
    (עמום לפי lamps_state), in_frame, visible (קרן מן המצלמה אל מרכז הלהבה אינה נחסמת). None אם אף להבה אינה בפריים
    (ושם השוט אינו של מנורה/היכל – לשוט כזה נכתב הקובץ גם כשהמנורה מחוץ לפריים, כדי ש-visual_qa ידע שנבדק).
    visual_qa (menorah_check) בודק בתמונה עצמה שבכל חלון יש להבה לוהטת, ושהעמומים – ורק הם – קטנים.
    "שבעת נרותיה מעכבין זה את זה" (רמב"ם בית הבחירה ג,ז); הטבת חמש ושתיים (יומא לג,א; תמיד ג,ט; ו,א)."""
    import re
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Matrix
    cam = sc.camera
    if cam is None or not FLAMES: return None
    dg = bpy.context.evaluated_depsgraph_get(); co = cam.matrix_world.translation
    W, H = sc.render.resolution_x, sc.render.resolution_y      # T-1273: גודל הפריים של השוט הזה (פנורמה – 2:1)
    pano = cam.data.type == 'PANO'
    if pano:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import pano_proj as PP
        inv = cam.matrix_world.inverted()
    def bbox(cs):
        if pano:                              # T-1273: הטלת equirect; להבה שחוצה את תפר התמונה (מאחור) – בלי חלון
            uv = [PP.equirect_uv(inv @ c) for c in cs]
            if any(q is None for q in uv) or max(q[0] for q in uv) - min(q[0] for q in uv) > 0.5: return None
            xs = [q[0] * W for q in uv]; ys = [q[1] * H for q in uv]
            return [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)]
        ps = [world_to_camera_view(sc, cam, c) for c in cs]
        if any(p.z <= 0.05 for p in ps): return None
        xs = [p.x * W for p in ps]; ys = [(1 - p.y) * H for p in ps]
        return [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)]
    out = []
    for i in sorted(FLAMES):
        o = FLAMES[i]; mw = o.matrix_world
        sc_ = o.scale.copy(); un = Matrix.Diagonal((1 / max(sc_.x, 1e-6), 1 / max(sc_.y, 1e-6), 1 / max(sc_.z, 1e-6), 1))
        cs = [mw @ Vector(c) for c in o.bound_box]; cf = [mw @ un @ Vector(c) for c in o.bound_box]
        b, bf = bbox(cs), bbox(cf)
        ctr = sum(cs, Vector()) / 8
        inf = bool(b) and 0 <= (b[0] + b[2]) / 2 < W and 0 <= (b[1] + b[3]) / 2 < H
        vis = False
        if inf:
            d = ctr - co; dist = d.length
            hit, hp, _n, _i, ob, _m = sc.ray_cast(dg, co, d.normalized(), distance=dist)
            nm = getattr(ob, 'original', ob).name if (hit and ob is not None) else ''
            vis = (not hit) or (hp - co).length >= dist * 0.97 or nm.startswith(MENORAH_OCC)
        out.append(dict(ner=int(i), bbox=b, bbox_full=bf, dim=i in (dim or []), in_frame=inf, visible=bool(vis),
                        hidden=bool(o.hide_render), scale=round(float(sc_.z), 3)))
    if not any(f['in_frame'] for f in out) and not re.search(r'menorah|hatava|nerot|heichal', sh['name'], re.I): return None
    return dict(shot=sh['name'], w=W, h=H, lamps_state=sh.get('lamps_state'), n_model=len(FLAMES), dim=list(dim or []),
                flames=out, source='רמב"ם בית הבחירה ג,ז; יומא לג,א; תמיד ג,ט; ו,א')


def _cv2():
    try:
        import cv2; return cv2
    except ImportError:
        import subprocess
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'opencv-python-headless'], check=False)
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', 'opencv-python-headless'], check=False)
        import cv2; return cv2


def film_lens_of(sh):
    v = sh.get('film_lens') or (sh['lens'] if isinstance(sh.get('lens'), str) else None)
    return v or None


def lens_post(sh, out, D=None):
    """T-475: film_lens.apply על הפריים שרונדר, עם עומק ray_depth אמיתי של אותו שוט. הגולמי – raw/<name>.jpg."""
    import re, shutil, numpy as np
    cv2 = _cv2()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_depth as BD, film_lens, still_to_motion as S
    tl = time.time()
    if D is None:
        BD._vis_for_shot({})
        D = BD.ray_depth(sc, dict(sh, lens=cd.lens), int(sh.get('depth_w', 320)), int(sh.get('depth_h', 180)))
    raw_dir = os.path.join(OUT, 'raw'); os.makedirs(raw_dir, exist_ok=True)
    raw = os.path.join(raw_dir, sh['name'] + '.jpg'); shutil.copyfile(out, raw)
    img = cv2.imread(raw, cv2.IMREAD_COLOR).astype(np.float32) / 255
    tmp = os.path.join(raw_dir, sh['name'] + '_depth.npy'); np.save(tmp, D)
    disp = S.refine_depth(img, S.depth_from_file(tmp, img.shape[:2]))
    static = None
    if sh.get('protect') == 'menorah' or (sh.get('protect') is None and re.search(r'menorah|hatava', sh['name'], re.I)):
        box = S.detect_menorah(img)
        if box is not None: static = S.menorah_mask(img, disp, box)
    spec = film_lens_of(sh)
    o = film_lens.parse(spec, sh.get('focus'), disp)
    res = film_lens.apply(img, disp, float(sh.get('lens_t', 1.0)), 1.0, o, seed=int(sh.get('seed', 1)), static=static)
    cv2.imwrite(out, np.clip(res * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    json.dump(dict(lens=spec, focus=[round(o['f0'], 3), round(o['f1'], 3)], t=float(sh.get('lens_t', 1.0)),
                   depth='ray_depth %dx%d' % (D.shape[1], D.shape[0]), menorah_protected=static is not None, raw='raw/' + sh['name'] + '.jpg'),
              open(os.path.join(OUT, sh['name'] + '_lens.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('lens %s %s %.1fs (focus %.2f→%.2f, menorah %s)' % (sh['name'], spec, time.time() - tl, o['f0'], o['f1'], static is not None), flush=True)


TORCH_OCC = ('fire__', 'avuka_', 'menorah_flames')     # עצמים שאינם "מסתירים" את האבוקה (הלהבה והמקל עצמם)


def torch_point(o, local=None):
    """מיקום הלהבה של האבוקה בעולם: עצם רגיל – מרכז התיבה שלו; מופע אוסף (kohen_kita_*) – הלהבה שבתוך האוסף
    (avuka_flame*, ואם אין – avuka_light*) דרך matrix_world של המופע; local מפורש גובר."""
    mw = o.matrix_world
    if local is not None: return mw @ Vector(local)
    if o.instance_type == 'COLLECTION' and o.instance_collection is not None:
        objs = list(o.instance_collection.all_objects)
        for pre in ('avuka_flame', 'avuka_light'):
            f = next((x for x in objs if x.name.startswith(pre)), None)
            if f is not None:
                ctr = sum((f.matrix_world @ Vector(c) for c in f.bound_box), Vector()) / 8 if f.type == 'MESH' else f.matrix_world.translation
                return mw @ ctr
        raise SystemExit('torches: במופע %s אין avuka_flame/avuka_light' % o.name)
    return sum((mw @ Vector(c) for c in o.bound_box), Vector()) / 8 if o.type == 'MESH' else mw.translation.copy()


def torch_paths(sh, W, H):
    """T-543 (סוכן א, לילה כז): "torches": [{"object": name, "frames": [f0, f1, step?], "local": [x,y,z]?}] – לכל פריים בטווח
    מוטל מיקום הלהבה אל מצלמת השוט (אותה הטלה כמו blender_depth.fire_lights). מחזיר רשימה: object, fps, path ('t:x:y;...'),
    points [[t, x, y, z, visible], ...]. visible – קרן מן המצלמה אל הלהבה אינה נחסמת (למעט הלהבה והמקל)."""
    loc = Vector(sh['loc']); fwd = (Vector(sh['target']) - loc).normalized()
    q = fwd.to_track_quat('-Z', 'Y'); right = q @ Vector((1, 0, 0)); up = q @ Vector((0, 1, 0))
    hw = 36.0 / 2 / cd.lens; hh = hw * H / W
    fps = float(sc.render.fps) / float(sc.render.fps_base or 1)
    out = []
    for tq in sh['torches']:
        o = bpy.data.objects.get(tq['object'])
        if o is None: raise SystemExit('torches: אין עצם %r' % tq['object'])
        fr = tq.get('frames') or [sc.frame_current, sc.frame_current]
        f0, f1 = int(fr[0]), int(fr[1]); st = int(fr[2]) if len(fr) > 2 else max(1, (f1 - f0) // 24 or 1)
        pts = []
        for f in list(range(f0, f1 + 1, st)) + ([f1] if (f1 - f0) % st else []):
            sc.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            p = torch_point(o, tq.get('local')); v = p - loc; z = v.dot(fwd)
            if z <= 0.05: continue
            x, y = (v.dot(right) / z / hw + 1) / 2, (1 - v.dot(up) / z / hh) / 2
            dist = v.length; hit, hp, _n, _i, ob, _m = sc.ray_cast(dg, loc, v.normalized(), distance=dist)
            nm = getattr(ob, 'original', ob).name if (hit and ob is not None) else ''
            vis = (not hit) or (hp - loc).length >= dist * 0.97 or nm.startswith(TORCH_OCC)
            pts.append([round((f - f0) / fps, 3), round(x, 4), round(y, 4), round(z, 3), int(bool(vis))])
        out.append(dict(object=o.name, fps=fps, frames=[f0, f1, st], points=pts,
                        path=';'.join('%g:%g:%g' % (p[0], p[1], p[2]) for p in pts)))
    return out


marks = sorted([(m.frame, m.name) for m in sc.timeline_markers])
for mk in sc.timeline_markers: mk.camera = None
cd = bpy.data.cameras.new('rf_cam'); kc = bpy.data.objects.new('rf_cam', cd); sc.collection.objects.link(kc)

shots = json.load(open(SHOTS, encoding='utf-8'))
mine = [sh for i, sh in enumerate(shots) if i % SHARDS == SHARD and (not ONLY or sh['name'] in ONLY.split(','))]
print('shard %d/%d: %d shots' % (SHARD, SHARDS, len(mine)), flush=True)
def _fcurves(idblock):
    ad = getattr(idblock, 'animation_data', None)
    if not ad or not ad.action: return []
    a = ad.action
    if hasattr(a, 'layers') and a.layers:
        return [fc for l in a.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
    return list(getattr(a, 'fcurves', []))


def sun_override(spec):
    """ענן 16.12: כיוון שמש לשוט אחד. מחזיר את העקומות שהושתקו (להחזרה אחרי הרינדור)."""
    if not spec: return []
    import math
    sun = bpy.data.objects.get('sun')
    if sun is None: raise SystemExit('sun: אין עצם sun במודל')
    az, el = math.radians(float(spec['az'])), math.radians(float(spec['el']))
    muted = [fc for fc in _fcurves(sun) if fc.data_path == 'rotation_euler']
    sky = None
    if sc.world and sc.world.node_tree:
        sky = next((n for n in sc.world.node_tree.nodes if n.type == 'TEX_SKY'), None)
        muted += [fc for fc in _fcurves(sc.world.node_tree) if fc.data_path in ('nodes["%s"].sun_rotation' % (sky.name if sky else ''),
                                                                            'nodes["%s"].sun_elevation' % (sky.name if sky else ''))]
    for fc in muted: fc.mute = True
    z = az + math.pi / 2                      # כמו המודל: בפריים 10801 z=1.312 ↔ az ‎-15°; שמיים: sun_rotation = π − z
    sun.rotation_euler = (math.pi / 2 - el, 0.0, z)
    if sky is not None: sky.sun_rotation = (math.pi - z) % (2 * math.pi); sky.sun_elevation = el
    return muted


for sh in mine:
    out = os.path.join(OUT, sh['name'] + '.jpg')
    if os.path.exists(out): continue
    t = time.time(); D = None
    if 'marker' in sh:
        f0, f1 = [(m[0], marks[i + 1][0] if i + 1 < len(marks) else sc.frame_end + 1)
                  for i, m in enumerate(marks) if m[1] == sh['marker']][0]
        sc.frame_set(f0 + int(float(sh.get('at', 0)) * (f1 - f0 - 1)))
        sc.camera = bpy.data.objects[sh['marker']]
    else:
        sc.frame_set(int(sh.get('frame', SCENE_FRAME.get(sh.get('scene_time'), sc.frame_current))))
        kc.location = sh['loc']
        kc.rotation_euler = (Vector(sh['target']) - Vector(sh['loc'])).to_track_quat('-Z', 'Y').to_euler()
        cd.lens = float(sh['lens']) if isinstance(sh.get('lens'), (int, float)) else float(sh.get('focal', 35)); sc.camera = kc
    # ענן (סבב 16.12 22:35): "sun": {"az": מעלות, "el": מעלות} – כיוון השמש לשוט הזה בלבד (אור השמש וצומת השמיים יחד).
    # az נמדד מן המזרח (+x) נגד כיוון השעון: צפון 90, דרום ‎-90. הצורך: ב-'noon' השמש במזרח בגובה 25° (בערך 08:30), ורחבת
    # הר הבית שממזרח לחיל כולה בצל הסטיו המזרחי. העקומות המונפשות מושתקות לשוט ומוחזרות אחריו; המודל אינו משתנה.
    sun_muted = sun_override(sh.get('sun'))
    if sun_muted: print('sun %s az %s el %s' % (sh['name'], sh['sun'].get('az'), sh['sun'].get('el')), flush=True)
    dim = set_lamps(sh.get('lamps_state'))
    if sh.get('lamps_state'): print('lamps %s %s: dim %s' % (sh['name'], sh['lamps_state'], dim), flush=True)
    ev, why = expo(sh); sc.view_settings.exposure = ev
    print('exposure %s %.2f (%s)' % (sh['name'], ev, why), flush=True)
    cd.clip_start = float(sh.get('clip_start', 0.1))
    # v89 (סוכן המודל, סבב 15.12): מצלמה חדשה ב-bpy נוצרת עם clip_end 1000 – כל מה שמעבר ל-1000 אמה (העיר, ground_terrain,
    # טבעת ההרים ground_ofek_harim_v89) נחתך, ומתחת לאופק נראו שמי העולם שמתחת לאופק כ"ים" (TP11). ברירת מחדל 60000; שדה רשות "clip_end".
    cd.clip_end = float(sh.get('clip_end', 60000.0))
    if 'ortho_scale' in sh: cd.type = 'ORTHO'; cd.ortho_scale = float(sh['ortho_scale'])
    else: cd.type = 'PERSP'
    PANO = bool(sh.get('pano'))               # T-1273: פנורמה equirectangular 2:1
    if PANO:
        if 'loc' not in sh or 'target' not in sh or 'marker' in sh or 'ortho_scale' in sh:
            raise SystemExit('pano: נדרשים loc ו-target בלבד (בלי marker/ortho_scale): %s' % sh['name'])
        if film_lens_of(sh) or sh.get('depth') or sh.get('masks') or sh.get('lights') or sh.get('torches'):
            raise SystemExit('pano: film_lens/depth/masks/lights/torches אינם נתמכים בפנורמה: %s' % sh['name'])
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import pano_proj as PP
        cd.type = 'PANO'
        if hasattr(cd, 'panorama_type'): cd.panorama_type = 'EQUIRECTANGULAR'
        else: cd.cycles.panorama_type = 'EQUIRECTANGULAR'
        kc.rotation_euler = Vector(PP.level_dir(sh['loc'], sh['target'])).to_track_quat('-Z', 'Y').to_euler()
        sc.render.resolution_x, sc.render.resolution_y = PP.pano_size(W, sh.get('pano_w'))
        print('pano %s %dx%d' % (sh['name'], sc.render.resolution_x, sc.render.resolution_y), flush=True)
    else:
        sc.render.resolution_x = W; sc.render.resolution_y = H
    swapped = []
    hidden = [o for o in bpy.data.objects if sh.get('hide') and o.name.startswith(tuple(sh['hide'])) and not o.hide_render]
    # T-968 (סוכן א, לילה מה): אוספים המסומנים hide_at_night (המון ישראל, הלוים על הדוכן, השחיטה) – מוסתרים בשוטי לילה
    # (תמיד א,ב – תרומת הדשן קודם קריאת הגבר). "crowd_at_night": true – משאיר אותם.
    if sh.get('scene_time') == 'night' and not sh.get('crowd_at_night'):
        def _coll_objs(c):
            for o in c.objects: yield o
            for ch in c.children: yield from _coll_objs(ch)
        _nh = [o for c in bpy.data.collections if c.get('hide_at_night') for o in _coll_objs(c) if not o.hide_render and o not in hidden]
        if _nh: print('night hide %s: %d' % (sh['name'], len(_nh)), flush=True)
        hidden += _nh
    # T-1003 (סוכן א, לילה מו): אוסף עם "hide_except" (רשימת scene_time) – מוצג רק בשוטים שזמנם ברשימה (שתי הכיתות באבוקות –
    # לילה בלבד, תמיד א,ג; הפייס – לילה, שחר ובוקר, תמיד א,ב; ג,א; ה,ב). שוט בלי scene_time – ללא שינוי. "keep_colls": [...] – עוקף.
    if sh.get('scene_time'):
        def _coll_objs2(c):
            for o in c.objects: yield o
            for ch in c.children: yield from _coll_objs2(ch)
        _xh = [o for c in bpy.data.collections if c.get('hide_except') is not None and sh['scene_time'] not in list(c['hide_except'])
               and c.name not in sh.get('keep_colls', []) for o in _coll_objs2(c) if not o.hide_render and o not in hidden]
        if _xh: print('time hide %s (%s): %d' % (sh['name'], sh['scene_time'], len(_xh)), flush=True)
        hidden += _xh
    for o in hidden: o.hide_render = True
    # v51 (T-405): "show" – מציג לשוט הזה בלבד עצמים שמוסתרים כברירת מחדל (המשתחווים yisrael_hisht_), ומסתיר אותם שוב אחריו
    shown = [o for o in bpy.data.objects if sh.get('show') and o.name.startswith(tuple(sh['show'])) and o.hide_render]
    for o in shown: o.hide_render = False
    # T-1057 (סוכן א, תחנה 1): הנגר (neger_v75) מוסתר במודל כי הדלתות פתוחות; כשהשוט מבקש זוג פנימי סגור (doors.in == 0)
    # הוא מוצג לשוט הזה בלבד, אלא אם כן "neger": false ("העביר את הנגר" – תמיד ג,ז).
    if sh.get('doors') and float(sh['doors'].get('in', 1.0)) == 0.0 and sh.get('neger', True):
        _ng = [o for o in bpy.data.objects if o.name.startswith('neger_v75') and o.hide_render and o not in shown]
        for o in _ng: o.hide_render = False
        shown += _ng
    # T-1111 (סוכן א, תחנה 2): החור שבכותל אצל הפשפש הצפוני הוא דעת הברטנורא ותפארת ישראל (T-1151; בפיה"מ לרמב"ם תמיד ג,ו אין חור) ומוסתר במודל;
    # "chor_bartenura": true מציג אותו לשוט הזה בלבד – שוט כזה חייב להיות מסומן "ברטנורא ותפארת ישראל; לפיה"מ לרמב"ם אין חור" בכל מקום שהוא מוצג.
    if sh.get('chor_bartenura'):
        _cb = [o for o in bpy.data.objects if o.name.startswith('pishpash_N_chor_bartenura') and o.hide_render and o not in shown]
        for o in _cb: o.hide_render = False
        shown += _cb
    # T-933 (סוכן א, לילה מד): "world_scale" – מכפיל את אור השמיים (צבע ה-Background של העולם) לשוט הזה בלבד, בצומת כפל זמני
    # בין ה-Mix ל-Background (העוצמה עצמה מונפשת ולכן אינה ניתנת לשינוי ישיר). ללילה אמיתי: 0.2–0.35 – השמיים כהים, אור המערכה עיקר.
    ws_node = None
    if sh.get('world_scale') is not None and sc.world and sc.world.node_tree:
        wnt = sc.world.node_tree; bgn = next((n for n in wnt.nodes if n.type == 'BACKGROUND'), None)
        if bgn is not None and bgn.inputs['Color'].is_linked:
            lk = bgn.inputs['Color'].links[0]; src = lk.from_socket; wnt.links.remove(lk)
            ws_node = wnt.nodes.new('ShaderNodeMix'); ws_node.data_type = 'RGBA'; ws_node.blend_type = 'MULTIPLY'
            ws_node.inputs['Factor'].default_value = 1.0; k = float(sh['world_scale'])
            _si = {x.identifier: x for x in ws_node.inputs}; _so = {x.identifier: x for x in ws_node.outputs}
            _si['B_Color'].default_value = (k, k, k, 1.0)
            _extra = []; _kout = None              # _kout: שקע שמוציא את המכפיל (None – קבוע k)
            if sh.get('world_scale_glossy') is not None:   # ממצא 142: השתקפות השמים במתכת (הזהב) בלי אור ממלא
                kg = float(sh['world_scale_glossy'])
                lpg = wnt.nodes.new('ShaderNodeLightPath'); mg = wnt.nodes.new('ShaderNodeMix'); mg.data_type = 'RGBA'; mg.blend_type = 'MIX'
                _gi = {x.identifier: x for x in mg.inputs}; _go = {x.identifier: x for x in mg.outputs}
                _gi['A_Color'].default_value = (k, k, k, 1.0); _gi['B_Color'].default_value = (kg, kg, kg, 1.0)
                wnt.links.new(lpg.outputs['Is Glossy Ray'], _gi['Factor_Float']); _kout = _go['Result_Color']
                _extra += [lpg.name, mg.name]
                print('world_scale_glossy %s %.3f' % (sh['name'], kg), flush=True)
            if sh.get('world_scale_camera') is not None:   # ממצא 139: אור ממלא שאינו נראה במצלמה
                _kcm = float(sh['world_scale_camera'])   # לא kc: זה שם אובייקט המצלמה (שוט שני בשארד נפל)
                lp = wnt.nodes.new('ShaderNodeLightPath'); mx = wnt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
                _mi = {x.identifier: x for x in mx.inputs}; _mo = {x.identifier: x for x in mx.outputs}
                _mi['A_Color'].default_value = (k, k, k, 1.0); _mi['B_Color'].default_value = (_kcm, _kcm, _kcm, 1.0)
                if _kout is not None: wnt.links.new(_kout, _mi['A_Color'])
                wnt.links.new(lp.outputs['Is Camera Ray'], _mi['Factor_Float']); _kout = _mo['Result_Color']
                _extra += [lp.name, mx.name]
                print('world_scale_camera %s %.3f' % (sh['name'], _kcm), flush=True)
            if _kout is not None:
                wnt.links.new(_kout, _si['B_Color']); ws_node['extra'] = '|'.join(_extra)
            wnt.links.new(src, _si['A_Color']); wnt.links.new(_so['Result_Color'], bgn.inputs['Color'])
            ws_node['src'] = src.node.name + '|' + src.identifier
            print('world_scale %s %.3f' % (sh['name'], k), flush=True)
    temp_figs = []
    for fg in sh.get('figures', []):          # לילה כג: דמויות זמניות לשוט (instance של אוסף קיים)
        import math
        col = bpy.data.collections.get(fg['coll'])
        if col is None: raise SystemExit('figures: אין אוסף %r' % fg['coll'])
        if fg.get('pose') == 'birkat':        # T-491 (לילה כה): נשיאת כפים – ידיים מעל הראש (tools/birkat_pose.py)
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import birkat_pose as BP
            col = BP.posed_collection(col)
        x, y = fg['loc'][0], fg['loc'][1]
        if len(fg['loc']) > 2: z = fg['loc'][2]
        else:
            dg = bpy.context.evaluated_depsgraph_get()
            hit = sc.ray_cast(dg, Vector((x, y, 200.0)), Vector((0, 0, -1)))
            z = hit[1].z if hit[0] else 16.0
        e = bpy.data.objects.new('tmpfig_%s_%d' % (sh['name'], len(temp_figs)), None)
        e.instance_type = 'COLLECTION'; e.instance_collection = col
        e.location = (x, y, z); e.rotation_euler = (0, 0, math.radians(float(fg.get('rot', 90))))
        sc.collection.objects.link(e); temp_figs.append(e)
    if temp_figs: print('figures %s: %d' % (sh['name'], len(temp_figs)), flush=True)
    # T-1419 (סוכן א, תחנה 10): "place" – הזזה זמנית לשוט הזה בלבד של עצמים קיימים (כלי הברכה שלרגלי הכהנים, כשהדמויות הזמניות
    # עומדות במקום אחר מן הדמויות שבמודל): [{"prefix": קידומת שם, "delta": [dx, dy, dz]}]. המודל אינו משתנה; המקום חוזר אחרי הרינדור.
    placed = []
    for _pl in sh.get('place', []):
        from mathutils import Matrix as _Mx
        _po = [o for o in bpy.data.objects if o.name.startswith(_pl['prefix'])]
        if not _po: raise SystemExit('place: אין עצם בקידומת %r' % _pl['prefix'])
        for o in _po:
            placed.append((o, o.matrix_basis.copy())); o.matrix_basis = _Mx.Translation(Vector(_pl['delta'])) @ o.matrix_basis
    if placed: print('place %s: %d' % (sh['name'], len(placed)), flush=True)
    # T-1042 (סוכן א, לילה מז): "xform" – סיבוב זמני סביב ציר אנכי לשוט הזה בלבד (דלתות נפתחות): רשימה של
    # {"object": שם, "pivot": [x, y] (עולם), "deg": זווית (חיובי = נגד כיוון השעון מלמעלה), "region": [[x0,y0,z0],[x1,y1,z1]] (רשות –
    # רק קודקודים בתוך התיבה, לעצם שמחזיק כמה כנפות)}. עותק זמני של הרשת; המקורית חוזרת אחרי הרינדור (כמו "cut").
    # "doors": {"in": p, "out": p} – קיצור לפי sc['heichal_door_hinges_v74'] (p = 0 סגור .. 1 פתוח; מודל v74).
    import math as _m
    _xf = list(sh.get('xform', []))
    if sh.get('doors') and sc.get('heichal_door_hinges_v74'):
        for _k, _h in json.loads(sc['heichal_door_hinges_v74']).items():
            _p = float(sh['doors'].get(_k.split('_')[0], 1.0))
            if _p < 1.0: _xf.append(dict(object=_h['object'], pivot=_h['pivot'], deg=_h['closed_deg'] * (1.0 - _p), region=_h.get('region')))
    _xmesh = {}
    for _x in _xf:
        _o = bpy.data.objects[_x['object']]
        if _o.name not in _xmesh:
            _xmesh[_o.name] = _o.data; m = _o.data.copy(); _o.data = m
        m = _o.data; mw = _o.matrix_world; inv = mw.inverted()
        a = _m.radians(float(_x['deg'])); ca, sa = _m.cos(a), _m.sin(a); px, py = _x['pivot']; rg = _x.get('region')
        for v in m.vertices:
            w = mw @ v.co
            if rg and not all(rg[0][i] <= w[i] <= rg[1][i] for i in range(3)): continue
            dx, dy = w.x - px, w.y - py
            v.co = inv @ Vector((px + dx * ca - dy * sa, py + dx * sa + dy * ca, w.z))
        m.update()
    for _n, _d in _xmesh.items(): swapped.append((bpy.data.objects[_n], _d))
    if _xf: print('xform %s: %d' % (sh['name'], len(_xf)), flush=True)
    if 'cut' in sh:
        import bmesh
        cz = float(sh['cut']['z']); pre = tuple(sh['cut']['prefix'])
        for o in bpy.data.objects:
            if o.type != 'MESH' or not o.name.startswith(pre) or o.hide_render: continue
            bm = bmesh.new(); bm.from_mesh(o.data); inv = o.matrix_world.inverted()
            co = inv @ Vector((0, 0, cz)); no = (inv.to_3x3().transposed() @ Vector((0, 0, 1))).normalized()
            r_ = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
            m = o.data.copy()
            _cp = sh['cut'].get('cap')
            if _cp and (_cp is True or o.name.startswith(tuple(_cp))):          # T-857 (v68); רשימת קידומות – מכסה רק להן (עצם-מעטפת כמו heichal נסגר כולו): מכסה על מישור החתך – הקירות נראים מלאים, החללים פתוחים (scanfill עם חורים)
                ce = [e for e in r_['geom_cut'] if isinstance(e, bmesh.types.BMEdge) and e.is_valid]
                capm = bpy.data.materials.get('chatach_cap_v68')
                if ce:
                    ci = 0
                    if capm is not None:
                        if capm.name not in [x.name for x in m.materials if x]: m.materials.append(capm)
                        ci = [x.name if x else '' for x in m.materials].index(capm.name)
                    try:
                        tf = bmesh.ops.triangle_fill(bm, use_beauty=False, use_dissolve=False, edges=ce)
                        for fc in tf['geom']:
                            if isinstance(fc, bmesh.types.BMFace): fc.material_index = ci
                    except Exception as ex: print('cap failed', o.name, ex, flush=True)
            bm.to_mesh(m); bm.free(); swapped.append((o, o.data)); o.data = m
        print('cut', cz, len(swapped), flush=True)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    try:                                      # T-900: חלונות שבע הלהבות לבדיקת visual_qa (שוט שהמנורה בפריים)
        MP = menorah_probe(sh, dim)
        if MP:
            json.dump(MP, open(os.path.join(OUT, sh['name'] + '_menorah.json'), 'w'), ensure_ascii=False, indent=1)
            print('menorah %s: %d בפריים, %d גלויים, עמומים %s' % (sh['name'], sum(f['in_frame'] for f in MP['flames']),
                  sum(f['visible'] for f in MP['flames']), MP['dim']), flush=True)
    except Exception as ex: print('menorah_probe failed', sh['name'], ex, flush=True)
    if sh.get('lights') and 'loc' in sh:      # T-539: מקורות האש מן המודל ל-firelight (במקום איתור לפי צבע)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import blender_depth as BD
        BD._vis_for_shot({})
        LT = BD.fire_lights(sc, dict(sh, lens=cd.lens), W, H)
        json.dump(dict(shot=sh['name'], w=W, h=H, lens=cd.lens, lights=LT), open(os.path.join(OUT, sh['name'] + '_lights.json'), 'w'),
                  ensure_ascii=False, indent=1)
        print('lights %s %d (%d גלויים)' % (sh['name'], len(LT), sum(1 for x in LT if x['visible'])), flush=True)
    if sh.get('torches') and 'loc' in sh:     # T-543: מסלול האבוקה מן המודל (רמב"ם בית הבחירה ח,יא "ושתי אבוקות של אור בידם")
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import blender_depth as BD
        BD._vis_for_shot({})
        f_shot = sc.frame_current
        TP = torch_paths(sh, W, H)
        sc.frame_set(f_shot)
        json.dump(dict(shot=sh['name'], w=W, h=H, lens=cd.lens, frame=f_shot, torches=TP,
                       format='t:x:y (x,y שברי הפריים; t שניות מפריים ההתחלה); z – מרחק לאורך ציר המצלמה (אמות), ה-disparity נגזר ב-live_shot מן העומק'),
                  open(os.path.join(OUT, sh['name'] + '_torch_path.json'), 'w'), ensure_ascii=False, indent=1)
        print('torches %s %s' % (sh['name'], ', '.join('%s:%d נק\' (%d גלויות)' % (t['object'], len(t['points']), sum(p[4] for p in t['points'])) for t in TP)), flush=True)
    if (sh.get('depth') or sh.get('masks')) and 'loc' in sh:      # T-461 / T-484
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import blender_depth as BD, numpy as np
        BD._vis_for_shot({})                # hide_render (אחרי hide/show של השוט) → נראות לתצוגה, ש-ray_cast רואה
        td = time.time()
        if sh.get('masks'):
            D, MK = BD.ray_depth(sc, dict(sh, lens=cd.lens), int(sh.get('mask_w', 640)), int(sh.get('mask_h', 360)), masks=list(sh['masks']))
            cv2 = _cv2()
            for cl, m in MK.items():
                big = cv2.resize(m, (W, H), interpolation=cv2.INTER_NEAREST)
                cv2.imwrite(os.path.join(OUT, '%s_%s.png' % (sh['name'], cl)), big)
                print('mask %s %s %.2f%%' % (sh['name'], cl, 100 * (m > 0).mean()), flush=True)
        else:
            D = BD.ray_depth(sc, dict(sh, lens=cd.lens), int(sh.get('depth_w', 320)), int(sh.get('depth_h', 180)))
        np.save(os.path.join(OUT, sh['name'] + '_depth.npy'), D)
        print('depth %s %.1fs hit %.1f%%' % (sh['name'], time.time() - td, 100 * np.isfinite(D).mean()), flush=True)
    if film_lens_of(sh) and 'loc' in sh:     # T-475: עדשה ואוויר עם עומק אמיתי
        lens_post(sh, out, D)
    for o, d in reversed(swapped): m = o.data; o.data = d; bpy.data.meshes.remove(m)
    if sun_muted:
        for fc in sun_muted: fc.mute = False
        sc.frame_set(sc.frame_current)
    for o in hidden: o.hide_render = False
    for o in shown: o.hide_render = True
    if ws_node is not None:                   # T-933: החזרת העולם
        wnt = sc.world.node_tree; bgn = next(n for n in wnt.nodes if n.type == 'BACKGROUND')
        nm, ident = ws_node['src'].split('|'); src = next(o for o in wnt.nodes[nm].outputs if o.identifier == ident)
        for _xn in (ws_node.get('extra') or '').split('|'):
            if _xn and _xn in wnt.nodes: wnt.nodes.remove(wnt.nodes[_xn])
        wnt.nodes.remove(ws_node); wnt.links.new(src, bgn.inputs['Color'])
    for o, _mb in placed: o.matrix_basis = _mb
    for e in temp_figs: bpy.data.objects.remove(e, do_unlink=True)
    print('R %s %.1fs' % (sh['name'], time.time() - t), flush=True)
print('DONE', flush=True)
