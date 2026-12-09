# -*- coding: utf-8 -*-
"""depth_transition.py (T-627, הממציא, לילה ל) – "מעבר עומק": המצלמה עוברת מתמונה לתמונה במקום עמעום שקופיות (xfade).

הבעיה: גם כשכל שוט חי (still_to_motion – פרלקסה, אש, גצים), בין שוט לשוט יש xfade=fade – שתי שקופיות שקופות זו על זו,
ושם נשברת התחושה של סרט ("שקופיות ומלאכה"). הכלי הזה מחבר שני שוטים חיים כאילו הייתה מצלמה אחת שעוברת ביניהם:
1. דחיפה דרך A: המצלמה ממשיכה להאיץ אל "נקודת עוגן" ב-A (למשל אור המערכה שמעבר לחומה) – תנועה תלוית-עומק (MiDaS):
   הקרוב גדל מהר יותר מן הרחוק ו"עף" מן הפריים, כמו בהליכה קדימה.
2. נחיתה ב-B: B נכנס כשהוא מוגדל סביב נקודת העוגן שלו (למשל אש המערכה עצמה) שממוקמת בדיוק על העוגן של A, ומאט אל מקומו –
   ההתאמה בין שני מקורות האור היא "חיתוך על אור" (match cut), לא עמעום.
3. סדר החילוף לפי העומק: פיקסל עובר מ-A ל-B לפי o = ½(1 − עומק A) + ½ עומק B – הקרוב של A נעלם ראשון, הרחוק של B נגלה ראשון.
4. גשר אור: הילה חמה סביב העוגן (צבע האש שב-A) שעולה ויורדת באמצע המעבר, וטשטוש תנועה (ממוצע תת-פריימים).
המעבר נבנה מן הפריימים החיים עצמם (זנב A וראש B ממשיכים לזוז), כך שהאש מהבהבת גם בתוכו.

הגנות (כמו --protect ב-still_to_motion; מקורות שם):
- --protect menorah,kohanim: המנורה והכהנים לא "נקרעים" – באזור המוגן העומק קשיח (rigidify) וסדר החילוף אחיד, כך שהדמות
  או המנורה מתחלפת כגוף אחד (נבדק: סטיית תקן של משקל B בתוך האזור המוגן ≤ --uniform_max).
- מנורה 7 נרות: כשהמנורה אותרה ב-A (או ב-B), בכל פריים שבו היא עדיין גלויה (משקל ≤ 0.1 לצד השני) נספרים 7 נרות.
- אין דם: אדום רווי חדש (שאינו ב-A או ב-B המעוותים) ≤ --red_max. אין פנים חדשות: האזור המוגן אינו חד יותר מן התערובת
  הליניארית שלו (≤ --sharpen_max). הכלי לא מוסיף דמויות ולא משנה תוכן – רק גאומטריה, סדר חילוף ואור.
- המדד "חיתוך": הקפיצה המרבית בין פריים לפריים בתוך המעבר (max_step) מול קפיצת חיתוך חד (cut_step) – חייב להיות קטן בהרבה.
כשל בבדיקה: <out>.FAIL.mp4 וקוד יציאה ≠ 0.

שימוש:
  python3 -I tools/depth_transition.py --a work/s2m/A.mp4 --b work/s2m/B.mp4 --dur 1.2 \
      --anchor_a auto --anchor_b auto --protect kohanim --out work/dt/AB.mp4 [--report r.json] [--before before.mp4]
  --a/--b: קליפ (mp4) או תמונה (png). --anchor_*: "x,y" בשברי 0–1 או auto (מרכז האש הגדולה ביותר / הנקודה הבהירה).
  --zoom_a / --zoom_b: עוצמת הדחיפה (ברירת מחדל 1.6 / 1.3). --bloom: עוצמת גשר האור (0 – בלי).
  --seg_only: כותב רק את קטע המעבר. --before: גם גרסת xfade רגילה באותו תזמון, להשוואה.
  T-629: --kohanim_boxes / --kohanim_boxes_b "x0,y0,x1,y1;..." או @shots/X.json (שברים), עם --kohanim_ref_a/_b <still.png>
  כשהתיבות סומנו על תמונת GPT המקורית (מועברות אל הפריים החי בהתאמת נקודות ORB); --kohanim_png בקרה.
"""
import argparse, json, math, os, sys
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import still_to_motion as S
import kohanim_boxes as KB

RED_MAX = 0.002
SHARPEN_MAX = 1.15
UNIFORM_MAX = 0.06
W_DISSOLVE = 0.45          # רוחב חלון החילוף לכל פיקסל (שבר מן המעבר)


def smooth(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def smoother(t):
    t = min(max(t, 0.0), 1.0); return t * t * t * (t * (6 * t - 15) + 10)


# ---------------------------------------------------------------- קלט
def read_clip(path, w, h):
    """רשימת פריימים float32 BGR 0..1 (תמונה – פריים אחד)."""
    if path.lower().endswith(('.png', '.jpg', '.jpeg')):
        return [S.load_img(path, w, h)]
    cap = cv2.VideoCapture(path); out = []
    while True:
        ok, fr = cap.read()
        if not ok: break
        if fr.shape[1] != w or fr.shape[0] != h: fr = S.crop16(fr, w, h)
        out.append(fr.astype(np.float32) / 255)
    cap.release()
    if not out: raise SystemExit('לא נקראו פריימים: ' + path)
    return out


def frame_at(frames, i):
    return frames[min(max(i, 0), len(frames) - 1)]


def auto_anchor(img):
    """מרכז רכיב האש הגדול ביותר (משוקלל בבהירות); אין אש – הנקודה הבהירה-והחמה ביותר אחרי טשטוש."""
    h, w = img.shape[:2]
    fm = S.fire_mask(img)
    n, lab, st, cen = cv2.connectedComponentsWithStats((fm > 0.5).astype(np.uint8))
    if n > 1:
        i = 1 + int(np.argmax(st[1:, 4]))
        v = img.max(axis=2) * (lab == i)
        ys, xs = np.nonzero(v)
        wt = v[ys, xs]
        return float((xs * wt).sum() / wt.sum()), float((ys * wt).sum() / wt.sum())
    warm = np.clip(img[..., 2] - img[..., 0], 0, 1) * img.max(axis=2)      # בהיר וחם – לא קיר לבן
    g = cv2.GaussianBlur(warm, (0, 0), max(3, w / 80))
    y, x = np.unravel_index(int(np.argmax(g)), g.shape)
    return float(x), float(y)


def parse_anchor(spec, img):
    h, w = img.shape[:2]
    if not spec or spec == 'auto': return auto_anchor(img)
    x, y = (float(t) for t in spec.split(','))
    return x * (w - 1), y * (h - 1)


class Side:
    """צד אחד של המעבר: עומק (קשיח באזור המוגן), מסכה מוגנת, מנורה."""
    def __init__(self, img, depth='midas', protect='', kohanim_boxes=None):
        self.h, self.w = img.shape[:2]
        if isinstance(depth, np.ndarray): d = depth.astype(np.float32)        # עומק נתון (בדיקות / blender_depth)
        elif depth == 'midas':
            try: d = S.depth_midas(img)
            except Exception as e:
                print('MiDaS לא זמין (%s) – עומק היוריסטי' % e, flush=True); d = S.depth_heuristic(img)
            d = S.refine_depth(img, d)
        elif depth == 'heuristic': d = S.refine_depth(img, S.depth_heuristic(img))
        else: d = S.refine_depth(img, S.depth_from_file(depth, (self.h, self.w)))
        _, static, flames, info = S.apply_protect(img, d, protect, kohanim_boxes=kohanim_boxes)
        self.static = static if static is not None else np.zeros((self.h, self.w), np.float32)
        self.disp = S.rigidify(d, static).astype(np.float32)
        self.flames, self.info = flames, info
        self.menorah = None
        if flames and info.get('menorah') is not None:
            self.menorah = S.menorah_mask(img, self.disp, info['menorah'])


# ---------------------------------------------------------------- גאומטריה
class Zoom:
    def __init__(self, w, h):
        self.X, self.Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))

    def maps(self, disp, anchor, z, off=(0.0, 0.0), it=2):
        """מפה אחורית להגדלה תלוית-עומק סביב anchor: s(p) = 1 + z·(0.3 + 0.7·d(p)); off – הזזת העוגן במסך.
        q = anchor + off + s·(p − anchor) → p = anchor + (q − anchor − off)/s, בנקודת שבת (it איטרציות) כדי ש-d נדגם במקור."""
        ax, ay = anchor
        qx, qy = self.X - ax - off[0], self.Y - ay - off[1]
        px, py = ax + qx, ay + qy
        for _ in range(it):
            d = cv2.remap(disp, px.astype(np.float32), py.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            s = 1.0 + z * (0.3 + 0.7 * d)
            px, py = ax + qx / s, ay + qy / s
        return px.astype(np.float32), py.astype(np.float32)


def remap(img, mx, my, border=cv2.BORDER_REFLECT, value=0):
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=border, borderValue=value)


def plan(e, A):
    """פרמטרי המצלמה בזמן e∈[0,1]: דחיפה מאיצה ב-A, נחיתה מאטה ב-B, והעוגן נודד מעוגן A לעוגן B."""
    zA = A['zoom_a'] * e ** 1.4               # הדחיפה מתחילה ברכות (המשך תנועת השוט) ומאיצה
    zB = A['zoom_b'] * (1 - e) ** 1.4         # הנחיתה מאטה עד עצירה
    m = smoother(e)
    pa, pb = A['pa'], A['pb']
    offB = ((pa[0] - pb[0]) * (1 - m), (pa[1] - pb[1]) * (1 - m))     # העוגן של B יושב על העוגן של A ונודד למקומו
    offA = ((pb[0] - pa[0]) * m * 0.35, (pb[1] - pa[1]) * m * 0.35)     # A נגרר מעט לכיוון – אותה תנועת מצלמה
    anchor_now = (pa[0] + (pb[0] - pa[0]) * m, pa[1] + (pb[1] - pa[1]) * m)
    return zA, zB, offA, offB, anchor_now


def order_map(dAw, dBw, protA, protB):
    """סדר החילוף: נמוך = מתחלף ראשון. A קרוב ו-B רחוק – ראשונים. אזור מוגן – אחיד (0.5): מתחלף כגוף אחד."""
    o = 0.5 * (1 - dAw) + 0.5 * dBw
    o = cv2.GaussianBlur(o.astype(np.float32), (0, 0), 3)
    p = np.clip(np.maximum(protA, protB) * 1.5, 0, 1)
    p = np.maximum(cv2.GaussianBlur(cv2.dilate((p > 0.3).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 3), p)
    return (o * (1 - p) + 0.5 * p).astype(np.float32), p


def weight_b(e, o, W=W_DISSOLVE):
    return smooth((e - o * (1 - W)) / W).astype(np.float32)


def fire_color(img, anchor, r=None):
    h, w = img.shape[:2]; r = r or max(6, int(w / 40))
    x, y = int(round(anchor[0])), int(round(anchor[1]))
    c = img[max(0, y - r):y + r, max(0, x - r):x + r].reshape(-1, 3)
    if c.size == 0: return np.array([0.35, 0.65, 1.0], np.float32)
    c = c[c.max(axis=1) >= np.quantile(c.max(axis=1), 0.7)].mean(axis=0)
    c = c / max(float(c.max()), 1e-3)
    return np.clip(c, 0.15, 1).astype(np.float32)


def bloom_layer(w, h, anchor, e, color, amp):
    if amp <= 0: return None
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    sig = 0.16 * w * (0.6 + 0.8 * e)
    g = np.exp(-((X - anchor[0]) ** 2 + (Y - anchor[1]) ** 2) / (2 * sig * sig))
    b = amp * math.sin(math.pi * e) ** 1.5
    return (g * b)[..., None] * color[None, None, :]


# ---------------------------------------------------------------- בדיקות
def red_new(out, aw, bw):
    src = S.red_mask(aw) | S.red_mask(bw)
    rs = cv2.dilate(src.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    return float((S.red_mask(out) & ~rs).mean())


def luma(img):
    return img[..., 0] * 0.114 + img[..., 1] * 0.587 + img[..., 2] * 0.299


# ---------------------------------------------------------------- המעבר
def transition(fa, fb, sa, sb, A, rep):
    """fa: N פריימים מזנב A, fb: N פריימים מראש B. מחזיר N פריימים float32 ומעדכן rep."""
    N = len(fa); h, w = fa[0].shape[:2]
    Z = Zoom(w, h); col = fire_color(fa[0], A['pa'])
    sub = max(1, int(A.get('subframes', 3)))
    rep.update(frames=N, red_max_seen=0.0, red_bad=[], sharpen_max_seen=0.0, sharpen_bad=[], uniform_max_seen=0.0,
               uniform_bad=[], flames_bad=[], flames_checked=0, wb_mean=[])
    out_frames = []
    for i in range(N):
        e = (i + 1) / (N + 1)
        accA = accB = None; maps0 = None
        for k in range(sub):            # טשטוש תנועה: תת-פריימים לאורך המסלול (רק הגאומטריה)
            ek = min(max(e + (k - (sub - 1) / 2) * 0.5 / (N + 1), 0.0), 1.0)
            zA, zB, offA, offB, _ = plan(ek, A)
            mxa, mya = Z.maps(sa.disp, A['pa'], zA, offA); mxb, myb = Z.maps(sb.disp, A['pb'], zB, offB)
            ca, cb = remap(fa[i], mxa, mya), remap(fb[i], mxb, myb)
            accA = ca if accA is None else accA + ca; accB = cb if accB is None else accB + cb
            if k == (sub - 1) // 2: maps0 = (mxa, mya, mxb, myb)
        aw, bw = accA / sub, accB / sub
        mxa, mya, mxb, myb = maps0
        dAw, dBw = remap(sa.disp, mxa, mya, cv2.BORDER_REPLICATE), remap(sb.disp, mxb, myb, cv2.BORDER_REPLICATE)
        pA = remap(sa.static, mxa, mya, cv2.BORDER_CONSTANT); pB = remap(sb.static, mxb, myb, cv2.BORDER_CONSTANT)
        o, _ = order_map(dAw, dBw, pA, pB)
        wb = weight_b(e, o)
        lin = aw * (1 - wb[..., None]) + bw * wb[..., None]
        _, _, _, _, anc = plan(e, A)
        bl = bloom_layer(w, h, anc, e, col, A.get('bloom', 0.35))
        out = lin if bl is None else 1 - (1 - np.clip(lin, 0, 1)) * (1 - bl)
        out = np.clip(out, 0, 1).astype(np.float32)
        # --- בדיקות
        rn = red_new(out, aw, bw); rep['red_max_seen'] = max(rep['red_max_seen'], rn)
        if rn > A.get('red_max', RED_MAX): rep['red_bad'].append(i)
        for prot in (pA, pB):
            if prot.max() < 0.5: continue
            sel = prot > 0.5
            n, lab = cv2.connectedComponents(sel.astype(np.uint8))
            for c in range(1, n):
                cm = lab == c
                if cm.sum() < 20: continue
                sd = float(wb[cm].std()); rep['uniform_max_seen'] = max(rep['uniform_max_seen'], sd)
                if sd > A.get('uniform_max', UNIFORM_MAX): rep['uniform_bad'].append(i)
            r = S.hf_energy(out, prot) / max(S.hf_energy(lin, prot), 1e-6)
            rep['sharpen_max_seen'] = max(rep['sharpen_max_seen'], r)
            if r > A.get('sharpen_max', SHARPEN_MAX): rep['sharpen_bad'].append(i)
        for side, mm, mx, my, visible in ((sa, sa.menorah, mxa, mya, lambda m: float(wb[m].mean()) <= 0.1),
                                           (sb, sb.menorah, mxb, myb, lambda m: float(wb[m].mean()) >= 0.9)):
            if mm is None: continue
            mw = remap(mm, mx, my, cv2.BORDER_CONSTANT) > 0.5
            if mw.sum() < 30 or not visible(mw): continue
            ys, xs = np.nonzero(mw)
            rep['flames_checked'] += 1
            got = S.count_lamps(out, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
            if got != side.flames: rep['flames_bad'].append((i, got))
        rep['wb_mean'].append(round(float(wb.mean()), 4))
        out_frames.append(out)
    return out_frames


def side_boxes(spec, ref, frame, protect):
    """T-629: תיבות ידניות לצד אחד (פיקסלים בפריים frame), או None – האיתור האוטומטי של still_to_motion.
    spec: "x0,y0,x1,y1;..." בשברים או @file.json. ref: התמונה (png) שעליה סומנו התיבות – אז הן מועברות לפריים
    של הקליפ (שעבר דולי/פרלקסה) בהתאמת נקודות (kohanim_boxes.map_boxes); בלי ref – השברים הם של הפריים עצמו."""
    if not spec or 'kohanim' not in (protect or '').split(','): return None
    h, w = frame.shape[:2]
    if ref:
        im = S.load_img(ref, w, h)
        return KB.map_boxes(im, frame, KB.parse_boxes(spec, w, h))
    return KB.parse_boxes(spec, w, h)


def steps(frames):
    return [float(np.abs(luma(frames[k + 1]) - luma(frames[k])).mean()) for k in range(len(frames) - 1)]


def run(A):
    w, h = A.w, A.h
    fa_all, fb_all = read_clip(A.a, w, h), read_clip(A.b, w, h)
    N = int(round(A.dur * A.fps))
    if len(fa_all) == 1: fa_all = fa_all * N
    if len(fb_all) == 1: fb_all = fb_all * N
    if len(fa_all) < N or len(fb_all) < N: raise SystemExit('הקליפים קצרים מן המעבר (%d פריימים)' % N)
    fa, fb = fa_all[-N:], fb_all[:N]
    kba = side_boxes(getattr(A, 'kohanim_boxes', None), getattr(A, 'kohanim_ref_a', None), fa[0], A.protect)
    kbb = side_boxes(getattr(A, 'kohanim_boxes_b', None), getattr(A, 'kohanim_ref_b', None), fb[-1], A.protect)
    sa = Side(fa[0], A.depth, A.protect, kohanim_boxes=kba); sb = Side(fb[-1], A.depth, A.protect, kohanim_boxes=kbb)
    if getattr(A, 'kohanim_png', None):
        sheet = np.concatenate([fa[0], fb[-1]], axis=1)
        KB.draw_boxes(sheet, list(sa.info.get('kohanim') or []) + [(b[0] + w, b[1], b[2] + w, b[3]) for b in (sb.info.get('kohanim') or [])],
                      A.kohanim_png)
    P = dict(pa=parse_anchor(A.anchor_a, fa[-1]), pb=parse_anchor(A.anchor_b, fb[0]), zoom_a=A.zoom_a, zoom_b=A.zoom_b,
             bloom=A.bloom, subframes=A.subframes, red_max=A.red_max, sharpen_max=A.sharpen_max, uniform_max=A.uniform_max)
    rep = dict(task='T-627', a=os.path.basename(A.a), b=os.path.basename(A.b), dur=A.dur, fps=A.fps,
               anchor_a=[round(P['pa'][0] / (w - 1), 4), round(P['pa'][1] / (h - 1), 4)],
               anchor_b=[round(P['pb'][0] / (w - 1), 4), round(P['pb'][1] / (h - 1), 4)],
               protect=A.protect, menorah_a=sa.menorah is not None, menorah_b=sb.menorah is not None,
               kohanim_a=len(sa.info.get('kohanim') or []), kohanim_b=len(sb.info.get('kohanim') or []),
               kohanim_manual_a=kba is not None, kohanim_manual_b=kbb is not None)
    seg = transition(fa, fb, sa, sb, P, rep)
    full = seg if A.seg_only else fa_all[:-N] + seg + fb_all[N:]
    j0 = 0 if A.seg_only else len(fa_all) - N
    pre = [fa_all[-N - 1]] if not A.seg_only and len(fa_all) > N else []      # T-629: גם כש-A תמונה (בדיוק N פריימים)
    win = pre + seg + ([fb_all[N]] if not A.seg_only and len(fb_all) > N else [])
    st = steps(win)
    rep['max_step'] = round(max(st), 5) if st else 0.0
    rep['cut_step'] = round(float(np.abs(luma(fb_all[0]) - luma(fa_all[-1])).mean()), 5)
    xf = [fa[i] * (1 - (i + 1) / (N + 1)) + fb[i] * ((i + 1) / (N + 1)) for i in range(N)]
    rep['xfade_max_step'] = round(max(steps(pre + xf)), 5)
    rep['segment_start_frame'] = j0; rep['total_frames'] = len(full)
    fails = []
    if rep['red_bad']: fails.append('אדום רווי חדש (אין דם) ב-%d פריימים' % len(rep['red_bad']))
    if rep['sharpen_bad']: fails.append('האזור המוגן חודד ב-%d פריימים' % len(rep['sharpen_bad']))
    if rep['uniform_bad']: fails.append('דמות/מנורה נקרעה (חילוף לא אחיד) ב-%d פריימים' % len(rep['uniform_bad']))
    if rep['flames_bad']: fails.append('מספר הנרות שונה מ-7 ב-%d פריימים' % len(rep['flames_bad']))
    if rep['cut_step'] > 0.02 and rep['max_step'] > 0.5 * rep['cut_step']:
        fails.append('המעבר קופץ כמו חיתוך (max_step %.4f, cut %.4f)' % (rep['max_step'], rep['cut_step']))
    rep['fails'] = fails; rep['ok'] = not fails
    out = A.out if not fails else A.out[:-4] + '.FAIL.mp4'
    S.write_video(((np.clip(f, 0, 1) * 255).astype(np.uint8) for f in full), out, w, h, A.fps, A.lut)
    if A.before:
        bf = fa_all[:-N] + [x.astype(np.float32) for x in xf] + fb_all[N:]
        S.write_video(((np.clip(f, 0, 1) * 255).astype(np.uint8) for f in bf), A.before, w, h, A.fps, A.lut)
    rep['out'] = out
    rep.pop('wb_mean_full', None)
    if A.report:
        with open(A.report, 'w', encoding='utf-8') as f: json.dump(rep, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != 'wb_mean'}, ensure_ascii=False))
    return 0 if not fails else 2


def main(argv=None):
    ap = argparse.ArgumentParser(description='T-627 מעבר עומק בין שני שוטים חיים')
    ap.add_argument('--a', required=True); ap.add_argument('--b', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--dur', type=float, default=1.2); ap.add_argument('--fps', type=int, default=25)
    ap.add_argument('--w', type=int, default=1280); ap.add_argument('--h', type=int, default=720)
    ap.add_argument('--anchor_a', default='auto'); ap.add_argument('--anchor_b', default='auto')
    ap.add_argument('--zoom_a', type=float, default=1.6); ap.add_argument('--zoom_b', type=float, default=1.3)
    ap.add_argument('--bloom', type=float, default=0.35); ap.add_argument('--subframes', type=int, default=3)
    ap.add_argument('--depth', default='midas'); ap.add_argument('--protect', default='')
    ap.add_argument('--red_max', type=float, default=RED_MAX); ap.add_argument('--sharpen_max', type=float, default=SHARPEN_MAX)
    ap.add_argument('--uniform_max', type=float, default=UNIFORM_MAX)
    ap.add_argument('--seg_only', action='store_true'); ap.add_argument('--before', default=None)
    ap.add_argument('--lut', default=None); ap.add_argument('--report', default=None)
    # T-629 (לילה לא): כהנים מוגנים בתיבות ידניות (בלילה האיתור האוטומטי מחמיץ – K05: 1/8)
    ap.add_argument('--kohanim_boxes', default=None, help='תיבות כהנים ב-A: "x0,y0,x1,y1;..." (שברים) או @file.json')
    ap.add_argument('--kohanim_boxes_b', default=None, help='תיבות כהנים ב-B (כמו --kohanim_boxes)')
    ap.add_argument('--kohanim_ref_a', default=None, help='התמונה שעליה סומנו תיבות A (png) – מועברות לפריים של הקליפ')
    ap.add_argument('--kohanim_ref_b', default=None, help='התמונה שעליה סומנו תיבות B (png)')
    ap.add_argument('--kohanim_png', default=None, help='תמונת בקרה: התיבות המוגנות ב-A וב-B זו לצד זו')
    return run(ap.parse_args(argv))


if __name__ == '__main__':
    sys.exit(main())
