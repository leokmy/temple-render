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
מפת האפקטים (מחייבת): אש/גצים/עשן – רק במקום שיש בו אש (מזבח, בית המוקד, אבוקות); קרניים – לשחר/ירח/שמש;
אבק + רעד – להמונים. "אין דם": כל קליפ נבדק – שבר האדום הרווי שנוסף מעבר למקור ≤ RED_MAX; נכשל – מופק שוב בלי
אש וגצים, ואם עדיין נכשל – שגיאה (אסור להעלות).
"""
import os, sys, json, hashlib, subprocess, inspect
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
XF = 0.4                 # מעבר בין קליפים בתוך חלון
RED_MAX = 0.002          # כמו still_to_motion.RED_MAX
FIRE_FX = {'fire', 'fire_soft', 'embers', 'smoke'}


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
    for attempt in range(2):
        kw = {}
        if c.get('protect') == 'menorah' and 'static' in params and hasattr(S, 'detect_menorah'):
            box = S.detect_menorah(img)
            if box is not None:
                m = np.zeros((h, w), np.float32); x0, y0, x1, y1 = [int(v) for v in box]; m[y0:y1, x0:x1] = 1
                kw['static'] = cv2.GaussianBlur(m, (0, 0), 3); kw['flames'] = 7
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
        ok = worst[0] <= RED_MAX and not rep.get('red_bad') and not rep.get('flames_bad')
        r = dict(src=src, depth=dspec, fx=fx, frames=n, red_added=round(worst[0], 5), flames_bad=rep.get('flames_bad', []),
                 attempt=attempt + 1, ok=ok)
        if ok: return r
        log('live: %s – אדום/נרות נכשלו (%s) – מפיק שוב בלי אש וגצים' % (os.path.basename(src), r))
        fx = [x for x in fx if x not in FIRE_FX]
    raise SystemExit('live: אין דם – הקליפ %s נכשל גם בלי אש (red_added %.4f): אסור להעלות' % (src, worst[0]))


def build_slot(spec, sd, out, frames_dir, depth_dir, lut, cache_dir, w=1280, h=720, fps=25, log=print):
    """מרכיב את החלון: קליפים חיים (במטמון לפי מפתח) → xfade → out (sd שניות, בלי כותרת). מחזיר רשימת דוחות."""
    clips = spec['clips']; durs = clip_durations(clips, sd)
    os.makedirs(cache_dir, exist_ok=True)
    parts, reps = [], []
    for c, d in zip(clips, durs):
        p = os.path.join(cache_dir, 'clip_%s.mp4' % clip_key(c, d, frames_dir, depth_dir, lut))
        jp = p[:-4] + '.json'
        if not (os.path.exists(p) and os.path.exists(jp)):
            r = render_clip(c, d, p, frames_dir, depth_dir, lut, w, h, fps, log)
            json.dump(r, open(jp, 'w', encoding='utf-8'), ensure_ascii=False)
        r = json.load(open(jp, encoding='utf-8')); r['clip'] = p; reps.append(r); parts.append(p)
        log('live %.1f: %s (%.2f ש\', %s, עומק %s, red+ %.4f)' % (spec['t0'], os.path.basename(r['src']), d,
            ','.join(r['fx']), os.path.basename(str(r['depth'])), r['red_added']))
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
