# -*- coding: utf-8 -*-
"""live_shot.py (T-463, סוכן א, לילה כב) – "שוט חי" לטריילר: build_trailer.py --live <json>.
במקום פריים חווה סטטי (zoompan a→b) או תמונת GPT עם zoompan, כל חלון (t0) מורכב מקליפ אחד או יותר שהופקו במנוע
"תמונה חיה" tools/still_to_motion.py – פרלקסה 2.5D לפי עומק אמיתי (Blender – tools/blender_depth.py → <שם>_depth.npy)
או MiDaS לתמונות GPT, הבהוב אש, גצים, עשן, קרניים, אבק, רעד יד וטשטוש תנועה – עם ה-LUT של הפרויקט. הכותרות – עדיין
מ-build_trailer (BA Vilna, ריווח 0.2), מקובץ הכותרות; קובץ ה-live קובע רק את התמונה החיה של החלון.

פורמט ה-JSON:
{ "depth_dir": "work/v29/depth",                       # כאן מחפשים <frame>_depth.npy (ברירת מחדל לעומק של פריים חווה)
  "shots": [ { "t0": 5.5, "note": "...",
               "clips": [ {"frame": "TF_01_moked_a", "frames_dir": "work/fr/48251769283", "move": "dolly_in",
                           "fx": "fire,embers,smoke,dust", "w": 1},
                          {"image": "work/gpt/K05_kitot.png", "depth": "midas", "move": "dolly_in",
                           "fx": "fire,embers,rays,smoke", "w": 2, "gamma": 0.8, "crop": [0, 0.1, 0.75, 0.85],
                           "protect": "menorah", "amp": 1.0, "seed": 3, "rays_src": [0.35, 0.1]} ] } ] }
- frame: שם פריים (jpg) בתיקיית --frames של build_trailer (או frames_dir); depth "auto" (ברירת מחדל) = עומק Blender אם
  יש <depth_dir>/<frame>_depth.npy, אחרת MiDaS. image: תמונה חיצונית (GPT שנבדקה – לא במאגר); depth ברירת מחדל midas.
- w: משקל משך הקליפ בתוך החלון (5.5 ש'); בין קליפים – מעבר עמעום XF שניות.
- crop: [x0,y0,x1,y1] בשברים – חיתוך לפני הכול (למשל K13 בלי השולחן – הבודק ההלכתי, לילה כא).
- gamma: תיקון בהירות (K08 – 0.72, כמו ברצף GPT).
- caption: כתובית משנה לקליפ הזה בלבד (BA Vilna, ריווח 0.2, בראש המסך) – T-479, למשל "וקטורת" על K13.
- protect: "menorah" – המנורה מוקפאת (T-462: אזור קשיח בלי הבהוב/גצים, ובדיקת 7 נרות), אם המנוע תומך.
  T-472 (לילה כג): לפריים חווה ששמו מעיד על המנורה (menorah / hatava – TF_15_hatava5, TF_22_hatava2, V51_menorah_*)
  protect=menorah מופעל אוטומטית (MENORAH_RE); "protect": "" מבטל במפורש.
- lens: "all" או רשימה (haze,focus,bloom,ca,weave) – T-470 "עדשה ואוויר" עם העומק של הקליפ (Blender אמיתי כשיש npy);
  ברירת המחדל לכל החלון/הקובץ: "lens" ברמת הקובץ או build_trailer --lens all. "lens": "" מבטל לקליפ.
- T-472: קליפ שנכשל (נרות ≠ 7 במנורה מוגנת, או אדום רווי חדש – "אין דם") נשמר כ-<קליפ>.FAIL.mp4 ו**לא נכנס** לחלון;
  חלון שכל קליפיו נכשלו – שגיאה (אסור להעלות). הדוח המלא – build_trailer --report.
מפת האפקטים (מחייבת): אש/גצים/עשן – רק במקום שיש בו אש (מזבח, בית המוקד, אבוקות); קרניים – לשחר/ירח/שמש;
אבק + רעד – להמונים. "אין דם": כל קליפ נבדק – שבר האדום הרווי שנוסף מעבר למקור ≤ RED_MAX; נכשל – מופק שוב בלי
אש וגצים, ואם עדיין נכשל – שגיאה (אסור להעלות).
"""
# T-484/T-485/T-496 (סוכן א, לילה כד):
# - protect: "kohanim" / "menorah,kohanim" – דרך S.apply_protect (ראשי הכהנים מרוככים, הגוף זז כגוף אחד בלי אפקטים).
#   מסכת הכהנים מן המודל: "mask_static": <png>, או אוטומטית <depth_dir|frames_dir>/<frame>_kohanim.png (render_frames "masks") –
#   התיבות לריכוך הראש נגזרות מרכיבי המסכה; בלי מסכה – האיתור לפי צבע של still_to_motion.
# - "menorah_box": [x0,y0,x1,y1] בשברים של הפריים (אחרי crop) – תיבה ידנית כשה-detect_menorah אינו מאתר (V51_menorah_*, K13);
#   מנורה מוגנת שלא אותרה ואין לה תיבה – menorah_found=false בדוח (WARN).
# - FAIL גם על sharpen_bad (האזור המוגן חודד – פנים) ועל smoke_tilt_max > S.SMOKE_TILT_MAX (העמוד נוטה, אבות ה,ה).
# - "pillar" מוחלף ב-"smoke_column" (גרסה אחת עם בדיקת נטייה; pillar גולל רעש עם תפר – ממצא לילה כג).
import os, sys, json, hashlib, subprocess, inspect
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
XF = 0.4                 # מעבר בין קליפים בתוך חלון
RED_MAX = 0.002          # כמו still_to_motion.RED_MAX
FIRE_FX = {'fire', 'fire_soft', 'embers', 'smoke', 'pillar', 'smoke_column', 'firelight'}
import re as _re
MENORAH_RE = _re.compile(r'menorah|hatava', _re.I)   # T-472: שוטי המנורה – הגנה אוטומטית


def effective(c, defaults=None):
    """T-472: הקליפ עם ברירות המחדל של החלון/הקובץ (lens) והגנת מנורה אוטומטית לפי שם הפריים."""
    c = dict(c)
    for k, v in (defaults or {}).items():
        if v is not None: c.setdefault(k, v)
    if 'protect' not in c and MENORAH_RE.search(str(c.get('frame') or '')): c['protect'] = 'menorah'
    fx = fx_list(c)
    if 'pillar' in fx:                                          # T-485: גרסה אחת – smoke_column
        fx = [('smoke_column' if x == 'pillar' else x) for x in fx]
        c['fx'] = ','.join(dict.fromkeys(fx))
    return c


def protect_list(c):
    p = c.get('protect') or ''
    return [x.strip() for x in (p.split(',') if isinstance(p, str) else p) if x.strip()]


def kohanim_mask_path(c, frames_dir, depth_dir):
    """T-484: מסכת הכהנים מן המודל לקליפ (mask_static מפורש, או <frame>_kohanim.png ליד העומק/הפריים)."""
    if c.get('mask_static'): return c['mask_static']
    if 'frame' not in c: return None
    for d in (depth_dir, c.get('frames_dir', frames_dir)):
        p = os.path.join(d, c['frame'] + '_kohanim.png')
        if os.path.exists(p): return p
    return None


def prep_mask(path, c, w, h):
    """המסכה באותו חיתוך של prep_image (crop ואז 16:9) – 0..1."""
    m = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if m is None: return None
    m = m.astype(np.float32) / 255
    if c.get('crop'):
        x0, y0, x1, y1 = c['crop']; ih, iw = m.shape[:2]
        m = m[int(y0 * ih):int(y1 * ih), int(x0 * iw):int(x1 * iw)]
    ih, iw = m.shape[:2]; r = w / h
    if iw / ih > r: cc = int(ih * r); m = m[:, (iw - cc) // 2:(iw - cc) // 2 + cc]
    else: cc = int(iw / r); m = m[(ih - cc) // 2:(ih - cc) // 2 + cc]
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (0, 0), 1.0)


def mask_boxes(m, min_px=40):
    """תיבות הדמויות מרכיבי המסכה (לריכוך הראש ב-soften_heads)."""
    n, _l, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8))
    return [(int(x), int(y), int(x + bw), int(y + bh)) for x, y, bw, bh, a in st[1:] if a >= min_px]


def protect_setup(img, disp, c, frames_dir, depth_dir, S, w, h):
    """T-485: static/flames/img לפי protect. מחזיר (img, static, flames, info)."""
    prot = protect_list(c); info = {}
    static, flames = None, None
    if 'menorah' in prot and c.get('menorah_box'):
        x0, y0, x1, y1 = c['menorah_box']; box = (int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))
        static = S.menorah_mask(img, disp, box); flames = 7; info['menorah'] = list(box); info['menorah_manual'] = True
        prot = [p for p in prot if p != 'menorah']
    km = None
    if 'kohanim' in prot:
        mp = kohanim_mask_path(c, frames_dir, depth_dir)
        if mp: km = prep_mask(mp, c, w, h); info['kohanim_mask'] = mp
    if prot:
        kb = mask_boxes(km) if km is not None else None
        img, st2, fl2, inf2 = S.apply_protect(img, disp, ','.join(prot), static=km, kohanim_boxes=kb)
        if st2 is not None: static = st2 if static is None else np.maximum(static, st2)
        flames = flames or fl2; info.update({k: (list(map(int, v)) if k == 'menorah' and v is not None else v) for k, v in inf2.items()})
        if 'kohanim' in info: info['kohanim'] = [list(map(int, b)) for b in info['kohanim']]
    if 'menorah' in protect_list(c): info['menorah_found'] = info.get('menorah') is not None
    return img, static, flames, info


def load_live(path):
    d = json.load(open(path, encoding='utf-8'))
    if isinstance(d, list): d = {'shots': d}
    d.setdefault('depth_dir', 'work/s2m')
    return d


def live_by_t0(live):
    return {round(float(s['t0']), 2): s for s in live['shots']}


def clip_durations(clips, sd, xf=XF):
    """משכי הקליפים לפי המשקל: הסכום פחות המעברים = sd בדיוק."""
    ws = [float(c.get('w', 1)) for c in clips]
    tot = sd + xf * (len(clips) - 1)
    return [tot * w / sum(ws) for w in ws]


def clip_windows(clips, sd, xf=XF):
    """(התחלה, סוף) של כל קליפ בתוך החלון (שניות), כולל חפיפת המעברים – לכתובית משנה ("caption") של קליפ."""
    out, t = [], 0.0
    for d in clip_durations(clips, sd, xf):
        out.append((t, min(t + d, sd))); t += d - xf
    return out


def fx_list(c):
    fx = c.get('fx', '')
    return [x for x in (fx.split(',') if isinstance(fx, str) else fx) if x]


def red_frac(bgr8):
    hsv = cv2.cvtColor(bgr8, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    return float((((h <= 4) | (h >= 176)) & (s > 178) & (v > 60)).mean())


def red_area(bgr8):
    """שבר האדום הרווי אחרי שחיקה 3×3 – קווים דקים (חוט הסיקרא, מידות ג,א; פסי האבנט) אינם נספרים, כמו av_sync_board V1."""
    hsv = cv2.cvtColor(bgr8, cv2.COLOR_BGR2HSV)
    m = (((hsv[..., 0] <= 4) | (hsv[..., 0] >= 176)) & (hsv[..., 1] > 178) & (hsv[..., 2] > 60)).astype(np.uint8)
    return float(cv2.erode(m, np.ones((3, 3), np.uint8)).mean())


def red_added(src8, out8):
    """כמה אדום רווי נוסף בפריים לעומת המקור (שבר מן הפריים). לא לפי מיקום – הפרלקסה מזיזה אדום קיים (חוט הסיקרא),
    וזה אינו "אדום חדש"; נמדד גידול השטח הכולל."""
    return max(0.0, red_area(out8) - red_area(src8))


def clip_source(c, frames_dir):
    if 'image' in c: return c['image']
    d = c.get('frames_dir', frames_dir)
    return os.path.join(d, c['frame'] + '.jpg')


def model_lights(c, frames_dir, depth_dir, disp, w, h):
    """T-539 (סוכן א, לילה כו): מקורות האש מן המודל – <frame>_lights.json (render_frames "lights": true) – ממופים
    לחיתוך של prep_image (crop ואז 16:9). רק גלויים ובתוך התמונה. d – ה-disparity של התמונה במקום המקור."""
    if 'frame' not in c or c.get('firelight_model') is False: return None
    for d in (depth_dir, c.get('frames_dir', frames_dir)):
        p = os.path.join(d, c['frame'] + '_lights.json')
        if os.path.exists(p): break
    else:
        return None
    L = json.load(open(p, encoding='utf-8'))
    fw, fh = float(L.get('w', w)), float(L.get('h', h))
    x0, y0, x1, y1 = c.get('crop') or (0, 0, 1, 1)
    cw, ch = (x1 - x0) * fw, (y1 - y0) * fh; r = w / h
    if cw / ch > r: ox, oy, cw = (cw - ch * r) / 2, 0.0, ch * r
    else: ox, oy, ch = 0.0, (ch - cw / r) / 2, cw / r
    out = []
    for s in L.get('lights', []):
        if not s.get('visible'): continue
        x = ((s['u'] - x0) * fw - ox) / cw * w; y = ((s['v'] - y0) * fh - oy) / ch * h
        if not (0 <= x < w and 0 <= y < h): continue
        out.append(dict(x=float(x), y=float(y), d=float(disp[int(y), int(x)]), w=max(float(s.get('wu', 0)) * fw / cw * w, 4.0),
                        rel=float(s.get('rel', 1.0)), name=s.get('name', ''), kind=s.get('kind', '')))
    if not out: return None
    top = max(s['rel'] for s in out)
    for s in out: s['rel'] = s['rel'] / top
    return out


def _z_to_disp(depth_npy):
    """T-543: אותה נרמול כמו still_to_motion.depth_from_file – כדי ש-d של האבוקה יתאים ל-disparity של התמונה."""
    z = np.load(depth_npy).astype(np.float32)
    far = np.nanmax(z) if np.isfinite(z).any() else 1.0
    d = 1.0 / np.maximum(np.where(np.isfinite(z), z, far * 4), 1e-3)
    lo, hi = np.percentile(d, 0.5), np.percentile(d, 99.5)
    return lambda zz: float(np.clip((1.0 / max(zz, 1e-3) - lo) / max(hi - lo, 1e-9), 0, 1))


def torch_paths(c, frames_dir, depth_dir, w, h):
    """T-543 (סוכן א, לילה כז): מסלולי האבוקות לקליפ – רשימת [(t, x, y, d|None)] בשברי התמונה אחרי crop ו-16:9.
    "torch": true – מן <frame>_torch_path.json (render_frames "torches"); "torch_path": "t:x:y[:d];..." או רשימה – ידני.
    d: מן z של המודל דרך <frame>_depth.npy (אם יש), אחרת None (still_to_motion לוקח מן העומק בנקודה)."""
    import still_to_motion as S
    raw = []
    tp = c.get('torch_path')
    if tp: raw += [[(t, x, y, d) for t, x, y, d in S.parse_torch_path(s)] for s in (tp if isinstance(tp, list) else [tp])]
    if c.get('torch') and 'frame' in c:
        for dd in (depth_dir, c.get('frames_dir', frames_dir)):
            p = os.path.join(dd, c['frame'] + '_torch_path.json')
            if os.path.exists(p): break
        else:
            raise SystemExit('live: "torch": true אבל אין %s_torch_path.json (render_frames "torches")' % c['frame'])
        T = json.load(open(p, encoding='utf-8'))
        fw, fh = float(T.get('w', w)), float(T.get('h', h))
        x0, y0, x1, y1 = c.get('crop') or (0, 0, 1, 1)
        cw, ch = (x1 - x0) * fw, (y1 - y0) * fh; r = w / h
        if cw / ch > r: ox, oy, cw = (cw - ch * r) / 2, 0.0, ch * r
        else: ox, oy, ch = 0.0, (ch - cw / r) / 2, cw / r
        dn = os.path.join(depth_dir, c['frame'] + '_depth.npy')
        zd = _z_to_disp(dn) if os.path.exists(dn) else None
        for tr in T.get('torches', []):
            pts = []
            for t, u, v, z, _vis in tr['points']:
                pts.append((float(t), ((u - x0) * fw - ox) / cw, ((v - y0) * fh - oy) / ch, zd(z) if zd else None))
            if pts: raw.append(pts)
    return raw


AVODA_ONE_LIGHT = {'trumat_hadeshen'}   # T-545: "ולא נר בידו, אלא מהלך לאור המערכה" (תמיד א,ד)


def avoda_fail(c, n_torches=0, n_fire_src=0):
    """T-545 (סוכן א + הבודק, לילה כז): קליפ שמסומן avoda=trumat_hadeshen עם אבוקה נעה או עם יותר ממקור אור אש אחד – FAIL."""
    if c.get('avoda') not in AVODA_ONE_LIGHT: return None
    if n_torches: return 'תרומת הדשן עם אבוקה (%d) – "ולא נר בידו" (תמיד א,ד)' % n_torches
    if n_fire_src > 1: return 'תרומת הדשן עם %d מקורות אור אש – "מהלך לאור המערכה" בלבד (תמיד א,ד)' % n_fire_src
    return None


def clip_depth_spec(c, depth_dir):
    dp = c.get('depth', 'auto')
    if dp == 'auto':
        if 'frame' in c:
            p = os.path.join(depth_dir, c['frame'] + '_depth.npy')
            if os.path.exists(p): return p
        return 'midas'
    return dp


def prep_image(path, c, w, h):
    """קריאה + crop + gamma + חיתוך 16:9 ושינוי גודל (כמו still_to_motion.load_img)."""
    im = cv2.imread(path, cv2.IMREAD_COLOR)
    if im is None: raise SystemExit('live: תמונה לא נקראה: %s' % path)
    im = im.astype(np.float32) / 255
    if c.get('crop'):
        x0, y0, x1, y1 = c['crop']; ih, iw = im.shape[:2]
        im = im[int(y0 * ih):int(y1 * ih), int(x0 * iw):int(x1 * iw)]
    if c.get('gamma'): im = np.clip(im, 0, 1) ** float(c['gamma'])
    ih, iw = im.shape[:2]; r = w / h
    if iw / ih > r: cc = int(ih * r); im = im[:, (iw - cc) // 2:(iw - cc) // 2 + cc]
    else: cc = int(iw / r); im = im[(ih - cc) // 2:(ih - cc) // 2 + cc]
    return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)


def clip_key(c, dur, frames_dir, depth_dir, lut):
    src = clip_source(c, frames_dir); dp = clip_depth_spec(c, depth_dir)
    st = [json.dumps({k: v for k, v in c.items() if k != 'caption'}, sort_keys=True), '%.3f' % dur, str(lut)]
    for p in (src, dp):
        st.append('%s:%s' % (p, os.path.getsize(p) if os.path.exists(p) else '-'))
    return hashlib.sha1('|'.join(st).encode()).hexdigest()[:12]


def render_clip(c, dur, out, frames_dir, depth_dir, lut, w=1280, h=720, fps=25, log=print):
    """מפיק קליפ חי אחד ל-out (mp4, עם LUT). מחזיר דוח: red_added מקסימלי, fx בפועל, עומק."""
    import still_to_motion as S
    src = clip_source(c, frames_dir)
    img = prep_image(src, c, w, h)
    dspec = clip_depth_spec(c, depth_dir)
    disp = S.refine_depth(img, S.get_depth(dspec, img))
    params = inspect.signature(S.render_shot).parameters
    src8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    fx = fx_list(c)
    lens_o = None
    if c.get('lens') and 'lens' in params:
        import film_lens
        lens_o = film_lens.parse(c['lens'], c.get('focus'), disp)
    menorah_box = None
    pinfo = {}
    torches = torch_paths(c, frames_dir, depth_dir, w, h)          # T-543
    why = avoda_fail(c, n_torches=len(torches))                    # T-545: לפני הרינדור – אבוקה בתרומת הדשן
    if why:
        log('live: FAIL – %s: %s' % (os.path.basename(src), why))
        return dict(src=src, depth=dspec, fx=fx, frames=0, red_added=0.0, ok=False, avoda_fail=why, fail_clip=None,
                    protect=c.get('protect') or '', lens=c.get('lens') or '', torches=len(torches))
    if c.get('avoda') in AVODA_ONE_LIGHT: c = dict(c, firelight_src_max=1)   # T-545: מקור אחד – המערכה
    if protect_list(c) and 'static' in params:
        img, pstatic, pflames, pinfo = protect_setup(img, disp, c, frames_dir, depth_dir, S, w, h)   # T-485
        menorah_box = pinfo.get('menorah')
    for attempt in range(2):
        kw = {}
        if pinfo:
            if pstatic is not None: kw['static'] = pstatic
            if pflames: kw['flames'] = pflames
            if pflames and pinfo.get('menorah') is not None and 'flame_box' in params:
                kw['flame_box'] = tuple(pinfo['menorah'])     # לילה כד: ספירת הנרות בתיבת המנורה בלבד – לא במסכת הכהנים המאוחדת (K13: 8)
        if lens_o is not None: kw['lens'] = lens_o
        if 'firelight' in fx and 'firelight_src' in params:
            ml = model_lights(c, frames_dir, depth_dir, disp, w, h)
            if ml: kw['firelight_src'] = ml
        if c.get('firelight_src_max') and 'firelight_src_max' in params: kw['firelight_src_max'] = int(c['firelight_src_max'])   # T-535 (לילה כו)
        if torches and 'torches' in params:                         # T-543: אבוקה נעה מן המודל
            kw['torches'] = [dict(path=p) for p in torches]
            if c.get('torch_draw') is False: kw['torch_draw'] = False
            if c.get('torch_amp') is not None: kw['torch_amp'] = float(c['torch_amp'])
        rep = {}
        if 'report' in params: kw['report'] = rep
        rs = tuple(c['rays_src']) if c.get('rays_src') else None
        gen = S.render_shot(img, disp, None, c.get('move', 'dolly_in'), fx, dur, fps, float(c.get('amp', 1.0)),
                            int(c.get('seed', 1)), int(c.get('layers', 4)), int(c.get('subframes', 2)), rs, **kw)
        worst = [0.0]
        def watch(g):
            for i, fr in enumerate(g):
                if i % 6 == 0: worst[0] = max(worst[0], red_added(src8, fr))
                yield fr
        n = S.write_video(watch(gen), out, w, h, fps, lut)
        tilt_max = getattr(S, 'SMOKE_TILT_MAX', 2.0)
        ok = (worst[0] <= RED_MAX and not rep.get('red_bad') and not rep.get('flames_bad') and not rep.get('sharpen_bad')
              and float(rep.get('smoke_tilt_max', 0) or 0) <= tilt_max
              # T-534: אור האש – החשיפה לא "נושמת" ואין קצוות חדשים על הכהנים
              and float(rep.get('firelight_expo_max', 0) or 0) <= getattr(S, 'FIRELIGHT_EXPO_MAX', 1)
              and float(rep.get('firelight_protect_hf', 0) or 0) <= getattr(S, 'FIRELIGHT_PROTECT_HF', 1)
              # T-543: האור עוקב אחרי האבוקה ואינו חזק מדי על הכהן המוגן
              and float(rep.get('torch_track_err_max', 0) or 0) <= getattr(S, 'TORCH_TRACK_MAX', 1)
              and float(rep.get('torch_protect_ratio', 0) or 0) <= getattr(S, 'FIRELIGHT_PROTECT_K', 1) + getattr(S, 'TORCH_PROTECT_EPS', 0))
        av = avoda_fail(c, 0, len(rep.get('firelight_sources') or []))   # T-545: אחרי הרינדור – מספר מקורות האש בפועל
        if av: ok = False
        r = dict(sharpen_bad=[list(x) for x in rep.get('sharpen_bad', [])][:6], sharpen_max_seen=round(float(rep.get('sharpen_max_seen', 0) or 0), 3),
                 smoke_tilt_max=round(float(rep.get('smoke_tilt_max', 0) or 0), 2), smoke_column=rep.get('smoke_column'),
                 firelight_expo_max=round(float(rep.get('firelight_expo_max', 0) or 0), 4),
                 firelight_protect_hf=round(float(rep.get('firelight_protect_hf', 0) or 0), 5),
                 firelight_sources=rep.get('firelight_sources'), firelight_amp=rep.get('firelight_amp'), firelight_from=rep.get('firelight_from'),
                 kohanim=pinfo.get('kohanim'), kohanim_mask=pinfo.get('kohanim_mask'), menorah_found=pinfo.get('menorah_found'),
                 menorah_manual=bool(pinfo.get('menorah_manual')),
                 src=src, depth=dspec, fx=fx, frames=n, red_added=round(worst[0], 5), flames_bad=[list(map(int, x)) for x in rep.get('flames_bad', [])],
                 flames_source=rep.get('flames_source'), protect=c.get('protect') or '', menorah_box=[int(v) for v in menorah_box] if menorah_box is not None else None,
                 lens=c.get('lens') or '', attempt=attempt + 1, ok=ok,
                 torches=len(torches), torch_track_err_max=rep.get('torch_track_err_max'), torch_protect_ratio=rep.get('torch_protect_ratio'),
                 torch_frames_visible=rep.get('torch_frames_visible'), avoda=c.get('avoda'), avoda_fail=av)
        if ok: return r
        if av: break                                                # T-545: אין טעם לנסות שוב – זו שאלה הלכתית, לא אפקט
        log('live: %s – אדום/נרות/חידוד/נטייה נכשלו (%s) – מפיק שוב בלי אש וגצים' % (os.path.basename(src), {k: r[k] for k in ('red_added', 'flames_bad', 'sharpen_bad', 'smoke_tilt_max')}))
        fx = [x for x in fx if x not in FIRE_FX]
    # T-472: נכשל גם בלי אש – הקליפ נשמר כ-.FAIL.mp4 ואינו נכנס לטריילר
    bad = out[:-4] + '.FAIL.mp4'
    os.replace(out, bad)
    log('live: FAIL – %s (red_added %.4f, נרות %s) → %s – לא ייכנס' % (src, worst[0], r['flames_bad'][:4], bad))
    r.update(ok=False, fail_clip=bad)
    return r


def build_slot(spec, sd, out, frames_dir, depth_dir, lut, cache_dir, w=1280, h=720, fps=25, log=print, defaults=None):
    """מרכיב את החלון: קליפים חיים (במטמון לפי מפתח) → xfade → out (sd שניות, בלי כותרת). מחזיר רשימת דוחות.
    T-472: defaults – ברירות מחדל לקליפים (lens); קליפ שנכשל (.FAIL.mp4) מוצא, והמשקלים של הנותרים ממלאים את החלון."""
    defaults = dict(defaults or {})
    if spec.get('lens') is not None: defaults['lens'] = spec['lens']
    clips = [effective(c, defaults) for c in spec['clips']]
    os.makedirs(cache_dir, exist_ok=True)
    reps = []
    for _round in range(2):
        durs = clip_durations(clips, sd)
        parts, reps, failed = [], [], []
        for c, d in zip(clips, durs):
            p = os.path.join(cache_dir, 'clip_%s.mp4' % clip_key(c, d, frames_dir, depth_dir, lut))
            jp = p[:-4] + '.json'
            if not (os.path.exists(p) and os.path.exists(jp)) or not json.load(open(jp, encoding='utf-8')).get('ok', True):
                r = render_clip(c, d, p, frames_dir, depth_dir, lut, w, h, fps, log)
                json.dump(r, open(jp, 'w', encoding='utf-8'), ensure_ascii=False)
            r = json.load(open(jp, encoding='utf-8')); r['clip'] = p; r['dur'] = round(d, 3)
            r['caption'] = c.get('caption')
            reps.append(r)
            if r.get('ok', True): parts.append(p)
            else: failed.append(c)
            log('live %.1f: %s (%.2f ש\', %s, עומק %s, עדשה %s, מנורה %s, red+ %.4f)%s' % (spec['t0'], os.path.basename(r['src']), d,
                ','.join(r['fx']), os.path.basename(str(r['depth'])), r.get('lens') or '-', r.get('protect') or '-', r['red_added'],
                '' if r.get('ok', True) else ' – FAIL, הוצא'))
        if not failed: break
        clips = [c for c in clips if c not in failed]
        if not clips: raise SystemExit('live %.1f: כל הקליפים נכשלו (נרות/אין דם) – אסור להעלות' % spec['t0'])
        spec = dict(spec, clips=clips, dropped=[str(c.get('frame') or c.get('image')) for c in failed])
    durs = clip_durations(clips, sd)
    parts = [r['clip'] for r in reps if r.get('ok', True)]
    inp = sum([['-i', p] for p in parts], [])
    if len(parts) == 1:
        fc = '[0:v]trim=duration=%.3f,setpts=PTS-STARTPTS[v]' % sd
    else:
        fc, prev, off = [], '0:v', 0.0
        for i in range(1, len(parts)):
            off += durs[i - 1] - XF
            lab = 'x%d' % i
            fc.append('[%s][%d:v]xfade=transition=fade:duration=%.3f:offset=%.3f[%s]' % (prev, i, XF, off, lab))
            prev = lab
        fc = ';'.join(fc) + ';[%s]trim=duration=%.3f,setpts=PTS-STARTPTS[v]' % (prev, sd)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *inp, '-filter_complex', fc, '-map', '[v]', '-r', str(fps),
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], check=True)
    return reps
