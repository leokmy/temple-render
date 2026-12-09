# -*- coding: utf-8 -*-
"""patch_fill.py (T-582, הממציא, לילה כח) – הסרת דמות או חפץ מתמונה במילוי בהעתקת מרקם (PatchMatch רב-שלבי).

למה: inpaint של OpenCV (TELEA/FSR) מורח צבע מן השפה פנימה – על אבן מסותתת, על רצפה רטובה עם השתקפויות ועל כבש
"חלק" הוא משאיר כתם מרוח שהעין קולטת מיד (כך נכשל ניסיון הסרת שני הכהנים שעל הכבש ב-K02, לילה כז). כאן כל פיקסל
בחור נבנה מטלאים אמיתיים של התמונה עצמה: לכל טלא (7×7) באזור החור נמצא הטלא הדומה לו ביותר מחוץ לחור (PatchMatch –
Barnes 2009: התפשטות + חיפוש אקראי, וקטורי ב-numpy), והחור מתמלא בהצבעה ממושקלת של כל הטלאים החופפים (Wexler 2007),
מן הרזולוציה הגסה אל העדינה. כך עוברים אל החור התפרים בין האבנים, הגרעין והברק – לא ממוצע שלהם.

בקרה (FAIL = קוד יציאה 1):
  tex_diff  – |אנרגיית הלפלסיאן באזור הממולא − בטבעת שסביבו| / בטבעת ≤ 0.15 (TEX_MAX): אין "כתם חלק" (סף T-582).
  lum_diff  – |בהירות האזור − בהירות הטבעת| / בהירות הטבעת ≤ 0.08 (LUM_MAX): אין "חור" כהה/בהיר.
  white_frac – שבר הפיקסלים "פשתן לבן" (בהיר ולא רווי) באזור ≤ פי 1.5 מן הטבעת + 0.01 (בהסרת כהן: לא נשאר "רוח" של בגד).
  outside   – מחוץ למסכה התמונה לא השתנתה (הפרש מרבי 0).
גם מילוי TELEA נמדד באותם מדדים (telea_tex_diff) – לתיעוד ולבדיקה שהמדד אכן מבדיל ביניהם.

שימוש:
  python3 -I tools/patch_fill.py --img in.png --boxes "x0,y0,x1,y1;..." [--src "x0,y0,x1,y1;..."] [--mode box|figure]
      --out out.png [--compare cmp.jpg] [--report r.json] [--mask_png m.png]
  --boxes: תיבות להסרה, בשברים 0..1 (כמו --kohanim_boxes ב-still_to_motion); --mask: png (לבן = להסיר) במקום תיבות.
  --mode figure: בתוך התיבה רק הדמות – פיקסלים בהירים-לא-רווים (פשתן) ומה שמחובר אליהם, כולל צל ורגליים (הרחבה).
  --split x0,y0,x1,y1: קו מבנה (שפת הכבש מול קיר המזבח) – כל צד של הקו ממולא רק מטלאים של אותו צד.
  --src: תיבות שמהן מותר להעתיק (למשל רק משטח הכבש); ברירת מחדל – כל הסביבה.
מקור (למה מסירים את הכהנים מן הכבש בשוט הבדיקה): משנה תמיד א,ג–ד – הכיתות בודקות את העזרה לאור האבוקות, ורק אחר כך
"מי שזכה לתרום את המזבח" עולה; בשעת הבדיקה עוד לא עלה איש לכבש. הכלי אינו מוסיף דבר לתמונה – רק מסיר.
התמונות של GPT אינן במאגר.
"""
import argparse, json, math, os, sys
import numpy as np
import cv2

TEX_MAX = 0.15
LUM_MAX = 0.08
PATCH = 7


# ---------------------------------------------------------------- מסכות
def boxes_mask(shape, boxes):
    h, w = shape[:2]
    m = np.zeros((h, w), bool)
    for x0, y0, x1, y1 in boxes:
        m[int(round(y0 * h)):int(round(y1 * h)), int(round(x0 * w)):int(round(x1 * w))] = True
    return m


def parse_boxes(s):
    if not s: return []
    return [tuple(float(v) for v in b.split(',')) for b in s.split(';') if b.strip()]


def linen_mask(img):
    """פשתן לבן: בהיר (V>0.55) ולא רווי (S<0.28). img BGR float 0..1."""
    hsv = cv2.cvtColor(np.clip(img * 255, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    return (hsv[..., 2] > 140) & (hsv[..., 1] < 72)


def figure_mask(img, box_mask, grow=0.18):
    """בתוך התיבות: רכיבי פשתן (גוף, מצנפת) + הרחבה ביחס לגודל הרכיב (ראש, ידיים, רגליים יחפות, צל קצר על האבן)."""
    lin = (linen_mask(img) & box_mask).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(lin)
    out = np.zeros(box_mask.shape, np.uint8)
    for i in range(1, n):
        if st[i, 4] < 6: continue
        comp = (lab == i).astype(np.uint8)
        k = 2 * int(round(max(2, grow * max(st[i, 2], st[i, 3])))) + 1
        x, y, bw, bh = st[i, :4]
        comp = cv2.dilate(comp, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        # רגליים וצל: הארכה מטה ב-12% מגובה הרכיב
        ext = int(round(0.12 * bh))
        comp[y + bh:y + bh + ext, max(0, x - k // 2):x + bw + k // 2] = 1
        out |= comp
    return (out > 0) & cv2.dilate(box_mask.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)


# ---------------------------------------------------------------- PatchMatch
class _Level:
    def __init__(self, img, hole, src_ok, r):
        self.r = r
        self.h, self.w = hole.shape
        self.img = img.astype(np.float32)
        self.hole = hole
        k = 2 * r + 1
        # מרכז מקור תקין: כל החלון מחוץ לחור, בתוך התמונה ובתוך אזור המקור
        known = (~hole) & src_ok
        er = cv2.erode(known.astype(np.uint8), np.ones((k, k), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0)
        er[:r, :] = 0; er[-r:, :] = 0; er[:, :r] = 0; er[:, -r:] = 0
        self.valid = er.astype(bool)
        if self.valid.sum() < 4:          # חור גדול מאזור המקור ברמה הזו – כל מה שמחוץ לחור
            er = cv2.erode((~hole).astype(np.uint8), np.ones((k, k), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0)
            er[:r, :] = 0; er[-r:, :] = 0; er[:, :r] = 0; er[:, -r:] = 0
            self.valid = er.astype(bool)
        self.vy, self.vx = np.nonzero(self.valid)
        tg = cv2.dilate(hole.astype(np.uint8), np.ones((k, k), np.uint8)).astype(bool)
        tg[:r, :] = 0; tg[-r:, :] = 0; tg[:, :r] = 0; tg[:, -r:] = 0
        self.ty, self.tx = np.nonzero(tg)
        self.tidx = -np.ones((self.h, self.w), np.int64)
        self.tidx[self.ty, self.tx] = np.arange(len(self.ty))
        offs = np.arange(-r, r + 1)
        self.oy, self.ox = [a.ravel() for a in np.meshgrid(offs, offs, indexing='ij')]
        # משקל טלא בהצבעה: טלאים שרובם מחוץ לחור (ידועים) – אמינים יותר
        hf = hole.astype(np.float32)
        self.tconf = 1.0 - cv2.blur(hf, (k, k))[self.ty, self.tx]

    def dist(self, sy, sx):
        I = self.img
        d = np.zeros(len(self.ty), np.float32)
        for oy, ox in zip(self.oy, self.ox):
            df = I[self.ty + oy, self.tx + ox] - I[sy + oy, sx + ox]
            d += (df * df).sum(-1)
        return d

    def random_src(self, n, rng):
        j = rng.integers(0, len(self.vy), n)
        return self.vy[j].copy(), self.vx[j].copy()

    def snap(self, sy, sx, rng):
        sy = np.clip(sy, 0, self.h - 1); sx = np.clip(sx, 0, self.w - 1)
        bad = ~self.valid[sy, sx]
        if bad.any():
            ry, rx = self.random_src(int(bad.sum()), rng)
            sy[bad], sx[bad] = ry, rx
        return sy, sx

    def improve(self, sy, sx, d, cy, cx):
        ok = self.valid[np.clip(cy, 0, self.h - 1), np.clip(cx, 0, self.w - 1)] & (cy >= 0) & (cy < self.h) & (cx >= 0) & (cx < self.w)
        cy = np.where(ok, cy, sy); cx = np.where(ok, cx, sx)
        dc = self.dist(cy, cx)
        b = ok & (dc < d)
        sy[b], sx[b], d[b] = cy[b], cx[b], dc[b]
        return int(b.sum())

    def patchmatch(self, sy, sx, rng, iters=5):
        d = self.dist(sy, sx)
        for it in range(iters):
            # התפשטות: השכן (בכל ארבעת הכיוונים ובקפיצות 1,2,4) מציע את המקור שלו מוזז בחזרה
            for step in (4, 2, 1):
                for dy, dx in ((0, step), (0, -step), (step, 0), (-step, 0)):
                    ny, nx = self.ty + dy, self.tx + dx
                    inb = (ny >= 0) & (ny < self.h) & (nx >= 0) & (nx < self.w)
                    j = np.where(inb, self.tidx[np.clip(ny, 0, self.h - 1), np.clip(nx, 0, self.w - 1)], -1)
                    has = j >= 0
                    cy = np.where(has, sy[np.maximum(j, 0)] - dy, -1)
                    cx = np.where(has, sx[np.maximum(j, 0)] - dx, -1)
                    self.improve(sy, sx, d, cy, cx)
            # חיפוש אקראי בחלון הולך וקטן
            R = max(self.h, self.w)
            while R >= 1:
                cy = (sy + rng.integers(-R, R + 1, len(sy))).astype(np.int64)
                cx = (sx + rng.integers(-R, R + 1, len(sx))).astype(np.int64)
                self.improve(sy, sx, d, cy, cx)
                R //= 2
            # ועוד ניחוש אקראי גלובלי אחד (מונע היתקעות במינימום מקומי)
            ry, rx = self.random_src(len(sy), rng)
            self.improve(sy, sx, d, ry, rx)
        return d

    def vote(self, sy, sx, d, best=False):
        """כל פיקסל בחור = ממוצע ממושקל של הפיקסלים המתאימים בכל הטלאים החופפים אותו. best=True (המעבר האחרון ברמה
        העדינה): הפיקסל נלקח מן הטלא החופף שהתאמתו הטובה ביותר – בלי מיצוע, כדי שהמרקם יישאר חד (תפרים, גרעין)."""
        I = self.img
        if best:
            out = I.copy()
            bd = np.full((self.h, self.w), np.inf, np.float32)
            dn = d / (0.15 + self.tconf)
            for oy, ox in zip(self.oy, self.ox):
                yy, xx = self.ty + oy, self.tx + ox
                b = dn < bd[yy, xx]
                bd[yy[b], xx[b]] = dn[b]
                out[yy[b], xx[b]] = I[sy[b] + oy, sx[b] + ox]
            m = self.hole & np.isfinite(bd)
            res = I.copy(); res[m] = out[m]
            return res
        acc = np.zeros((self.h, self.w, I.shape[2]), np.float64)
        wsum = np.zeros((self.h, self.w), np.float64)
        npx = len(self.oy)
        s2 = max(float(np.percentile(d, 25)) / npx, 1e-5)
        wt = np.exp(-d / (2 * npx * s2)) * (0.15 + self.tconf)
        for oy, ox in zip(self.oy, self.ox):
            yy, xx = self.ty + oy, self.tx + ox
            np.add.at(acc, (yy, xx), I[sy + oy, sx + ox] * wt[:, None])
            np.add.at(wsum, (yy, xx), wt)
        out = I.copy()
        m = self.hole & (wsum > 0)
        out[m] = (acc[m] / wsum[m][:, None]).astype(np.float32)
        return out


def _pyr_mask(m, shape):
    return cv2.resize(m.astype(np.float32), (shape[1], shape[0]), interpolation=cv2.INTER_AREA) > 0.001


def patch_fill(img, hole, src=None, patch=PATCH, em_iters=(6, 4), pm_iters=4, seed=0, margin=None, return_info=False):
    """חורים רחוקים זה מזה (כמה אבוקות בתמונה אחת) – כל קבוצה ממולאת לחוד, בחיתוך משלה."""
    n, lab = cv2.connectedComponents(cv2.dilate(hole.astype(np.uint8), np.ones((41, 41), np.uint8)))
    if n <= 2:
        return _patch_fill1(img, hole, src, patch, em_iters, pm_iters, seed, margin, return_info)
    out = img.astype(np.float32).copy(); infos = []
    for i in range(1, n):
        hi = hole & (lab == i)
        if not hi.any(): continue
        out, inf = _patch_fill1(out, hi, src, patch, em_iters, pm_iters, seed + i, margin, True)
        infos.append(inf)
    info = dict(levels=max(f['levels'] for f in infos), groups=len(infos), crops=[f['crop'] for f in infos], patch=patch)
    return (out, info) if return_info else out


def _patch_fill1(img, hole, src=None, patch=PATCH, em_iters=(6, 4), pm_iters=4, seed=0, margin=None, return_info=False):
    """img: BGR float32 0..1 (h×w×3); hole: bool (True = להסיר); src: bool (True = מותר להעתיק) או None.
    עובד על חיתוך סביב החור (שוליים ≈ פי 2.5 מגודלו) – מהיר, והמרקם נלקח מן הסביבה הקרובה. מחזיר תמונה (ו-info)."""
    img = img.astype(np.float32)
    H, W = hole.shape
    ys, xs = np.nonzero(hole)
    if len(ys) == 0:
        return (img.copy(), dict(levels=0)) if return_info else img.copy()
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    size = max(y1 - y0, x1 - x0)
    mg = int(margin if margin is not None else max(48, 1.5 * size))
    cy0, cy1, cx0, cx1 = max(0, y0 - mg), min(H, y1 + mg), max(0, x0 - mg), min(W, x1 + mg)
    C = img[cy0:cy1, cx0:cx1].copy()
    Hc = hole[cy0:cy1, cx0:cx1].copy()
    Sc = np.ones_like(Hc) if src is None else src[cy0:cy1, cx0:cx1].copy()
    r = patch // 2
    # פירמידה: עד שהחור ברמה הגסה קטן מכ-3 טלאים
    L = 0
    while size / 2 ** L > 2.5 * patch and min(C.shape[:2]) / 2 ** (L + 1) > 6 * patch: L += 1
    pyr = [C]
    for _ in range(L): pyr.append(cv2.pyrDown(pyr[-1]))
    holes = [Hc] + [_pyr_mask(Hc, p.shape) for p in pyr[1:]]
    srcs = [Sc] + [cv2.resize(Sc.astype(np.uint8), (p.shape[1], p.shape[0]), interpolation=cv2.INTER_NEAREST).astype(bool) for p in pyr[1:]]
    rng = np.random.default_rng(seed)
    # רמה גסה: ניחוש התחלתי מ-TELEA (רק כנקודת פתיחה – הטלאים מחליפים אותו)
    g = pyr[L]; gh = holes[L]
    g8 = np.clip(g * 255, 0, 255).astype(np.uint8)
    est = cv2.inpaint(g8, gh.astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float32) / 255
    sy = sx = None
    info = dict(levels=L + 1, crop=[int(cx0), int(cy0), int(cx1), int(cy1)], patch=patch)
    for lev in range(L, -1, -1):
        base = pyr[lev].copy()
        hl = holes[lev]
        if lev < L:
            up = cv2.resize(est, (base.shape[1], base.shape[0]), interpolation=cv2.INTER_LINEAR)
            base[hl] = up[hl]
        else:
            base[hl] = est[hl]
        Lv = _Level(base, hl, srcs[lev], r)
        if sy is None:
            sy, sx = Lv.random_src(len(Lv.ty), rng)
        else:
            # הגדלת שדה ההתאמות מן הרמה הקודמת: מקור ×2 + ההיסט המקומי
            py, px = prev
            pty, ptx = np.minimum(Lv.ty // 2, prev_shape[0] - 1), np.minimum(Lv.tx // 2, prev_shape[1] - 1)
            j = prev_tidx[pty, ptx]
            has = j >= 0
            sy = np.where(has, py[np.maximum(j, 0)] * 2 + (Lv.ty - pty * 2), -1)
            sx = np.where(has, px[np.maximum(j, 0)] * 2 + (Lv.tx - ptx * 2), -1)
            sy, sx = Lv.snap(sy.astype(np.int64), sx.astype(np.int64), rng)
            # שחזור ראשון ברמה הזו מן הפיקסלים העדינים של המקורות (לא מן ההגדלה המטושטשת) – כך הפרטים (תפרים) נכנסים
            Lv.img = Lv.vote(sy, sx, np.ones(len(sy), np.float32))
        n_em = em_iters[0] if lev == L else em_iters[1]
        for e in range(n_em):
            d = Lv.patchmatch(sy, sx, rng, pm_iters if e == 0 else max(2, pm_iters // 2))
            Lv.img = Lv.vote(sy, sx, d, best=(lev == 0 and e == n_em - 1))
        est = Lv.img
        prev, prev_tidx, prev_shape = (sy, sx), Lv.tidx, (Lv.h, Lv.w)
    out = img.copy()
    blk = out[cy0:cy1, cx0:cx1]
    blk[Hc] = est[Hc]
    if return_info: return out, info
    return out


def lum_match(orig, filled, hole):
    """מיזוג פואסון (Pérez 2003): בתוך החור נשמרים השיפועים של המילוי (המרקם – תפרים, גרעין), והערכים נקבעים כך
    שבשפת החור הם נמשכים בדיוק מן התמונה המקורית. כך ההארה של הסביבה (זוהר האש על הקיר, השתקפות) עוברת לתוך החור
    בלי "מלבן" כהה או בהיר, גם כשהטלאים באו מאזור מואר אחרת. פתרון ישיר (scipy.sparse) לכל ערוץ."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import spsolve
    H, W = hole.shape
    hb = hole.copy(); hb[0, :] = hb[-1, :] = False; hb[:, 0] = hb[:, -1] = False
    ys, xs = np.nonzero(hb)
    n = len(ys)
    if n == 0: return filled
    idx = -np.ones((H, W), np.int64); idx[ys, xs] = np.arange(n)
    rows, cols, vals = [np.arange(n)], [np.arange(n)], [np.full(n, 4.0)]
    b = np.zeros((n, filled.shape[2]), np.float64)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        qy, qx = ys + dy, xs + dx
        b += filled[ys, xs].astype(np.float64) - filled[qy, qx]
        j = idx[qy, qx]
        inn = j >= 0
        rows.append(np.nonzero(inn)[0]); cols.append(j[inn]); vals.append(np.full(int(inn.sum()), -1.0))
        b[~inn] += orig[qy[~inn], qx[~inn]]
    A = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)).tocsr()
    out = filled.copy()
    for c in range(filled.shape[2]):
        out[ys, xs, c] = np.clip(spsolve(A, b[:, c]), 0, 1)
    return out


# ---------------------------------------------------------------- מדדים
def _ring(hole, px):
    k = 2 * px + 1
    return cv2.dilate(hole.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))).astype(bool) & ~hole


def fill_metrics(orig, filled, hole):
    """tex_diff, lum_diff, white (אזור/טבעת), outside_max. הלפלסיאן נמדד בתוך החור בלבד (מרחק ≥ 2 מן השפה, כדי שהתפר
    עצמו לא ייחשב) ובטבעת ברוחב פי 0.5 מגודל החור (לפחות 8)."""
    ys, xs = np.nonzero(hole)
    size = max(ys.max() - ys.min() + 1, xs.max() - xs.min() + 1)
    ring = _ring(hole, max(8, int(0.5 * size)))
    inner = cv2.erode(hole.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    if inner.sum() < 9: inner = hole
    g = cv2.cvtColor(np.clip(filled, 0, 1).astype(np.float32), cv2.COLOR_BGR2GRAY)
    lap = np.abs(cv2.Laplacian(g, cv2.CV_32F, ksize=3))
    e_in, e_ring = float(lap[inner].mean()), float(lap[ring].mean())
    l_in, l_ring = float(g[hole].mean()), float(g[ring].mean())
    wl = linen_mask(filled)
    return dict(tex_in=round(e_in, 5), tex_ring=round(e_ring, 5),
                tex_diff=round(abs(e_in - e_ring) / max(e_ring, 1e-6), 4),
                lum_diff=round(abs(l_in - l_ring) / max(l_ring, 1e-6), 4),
                white_in=round(float(wl[hole].mean()), 4), white_ring=round(float(wl[ring].mean()), 4),
                outside_max=round(float(np.abs(filled - orig)[~hole].max()) if (~hole).any() else 0.0, 6),
                hole_px=int(hole.sum()))


def judge(m, tex_max=TEX_MAX, lum_max=LUM_MAX):
    fails = []
    if m['tex_diff'] > tex_max: fails.append('tex_diff %.3f > %.2f (מרקם מרוח/שונה מן הסביבה)' % (m['tex_diff'], tex_max))
    if m['lum_diff'] > lum_max: fails.append('lum_diff %.3f > %.2f (חור בהיר/כהה)' % (m['lum_diff'], lum_max))
    if m['white_in'] > 1.5 * m['white_ring'] + 0.01: fails.append('white %.3f מול %.3f (נשאר "רוח" של בגד לבן)' % (m['white_in'], m['white_ring']))
    if m['outside_max'] > 0: fails.append('השתנה פיקסל מחוץ למסכה')
    return fails


def telea(img, hole):
    i8 = np.clip(img * 255, 0, 255).astype(np.uint8)
    ys, xs = np.nonzero(hole)
    size = max(ys.max() - ys.min() + 1, xs.max() - xs.min() + 1)
    t = cv2.inpaint(i8, hole.astype(np.uint8), max(3.0, 0.1 * size), cv2.INPAINT_TELEA).astype(np.float32) / 255
    out = img.copy(); out[hole] = t[hole]
    return out


def side_mask(shape, line):
    """line = (x0,y0,x1,y1) בשברים: True לפיקסלים משמאל לכיוון הקו (מכפלה וקטורית חיובית בקואורדינטות תמונה)."""
    h, w = shape[:2]
    x0, y0, x1, y1 = line[0] * w, line[1] * h, line[2] * w, line[3] * h
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    return ((x1 - x0) * (yy - y0) - (y1 - y0) * (xx - x0)) > 0


def split_fill(img, hole, line, src=None, seed=0, patch=PATCH, feather=1.5):
    """מילוי לפי קו מבנה (שפת הכבש, פינת קיר): כל צד של הקו ממולא רק מטלאים של אותו צד – כך השפה נמשכת ישרה בתוך
    החור ואין "זליגה" של מרקם הכבש אל הקיר. שני מעברים (צד א, צד ב) ומיזוג רך לאורך הקו."""
    A = side_mask(img.shape, line)
    sa = A if src is None else (A & src)
    sb = ~A if src is None else (~A & src)
    fa, ia = patch_fill(img, hole, src=sa, seed=seed, patch=patch, return_info=True)
    fb, ib = patch_fill(img, hole, src=sb, seed=seed + 1, patch=patch, return_info=True)
    a = cv2.GaussianBlur(A.astype(np.float32), (0, 0), feather)[..., None]
    out = img.copy()
    mix = fa * a + fb * (1 - a)
    out[hole] = mix[hole]
    return out, dict(ia, split=list(line), passes=2)


def remove(img, boxes=None, mask=None, mode='box', src_boxes=None, seed=0, patch=PATCH, split=None, lum=True):
    """נוח: מחזיר (filled, hole, report). img BGR float 0..1. split: קו מבנה (x0,y0,x1,y1 שברים) או None."""
    if mask is None:
        bm = boxes_mask(img.shape, boxes)
        hole = figure_mask(img, bm) if mode == 'figure' else bm
    else:
        hole = mask.astype(bool)
    src = boxes_mask(img.shape, src_boxes) if src_boxes else None
    if split:
        filled, info = split_fill(img, hole, split, src=src, seed=seed, patch=patch)
    else:
        filled, info = patch_fill(img, hole, src=src, seed=seed, patch=patch, return_info=True)
    if lum:
        filled = lum_match(img, filled, hole)
    m = fill_metrics(img, filled, hole)
    mt = fill_metrics(img, telea(img, hole), hole)
    fails = judge(m)
    rep = dict(tool='patch_fill', task='T-582', info=info, metrics=m, fails=fails, ok=not fails,
               telea_tex_diff=mt['tex_diff'], telea_lum_diff=mt['lum_diff'], telea_fails=judge(mt),
               tex_max=TEX_MAX, lum_max=LUM_MAX)
    return filled, hole, rep


def compare_sheet(img, hole, filled, path, zoom_pad=0.6):
    """לפני | TELEA | טלאים – חיתוך מוגדל סביב החור, עם קו המסכה במקור."""
    ys, xs = np.nonzero(hole)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    s = max(y1 - y0, x1 - x0)
    p = int(zoom_pad * s) + 10
    H, W = hole.shape
    a, b, c, d = max(0, y0 - p), min(H, y1 + p), max(0, x0 - p), min(W, x1 + p)
    t = telea(img, hole)
    tiles = []
    for k, im in enumerate((img, t, filled)):
        crop = np.clip(im[a:b, c:d] * 255, 0, 255).astype(np.uint8).copy()
        if k == 0:
            cnt, _ = cv2.findContours(hole[a:b, c:d].astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(crop, cnt, -1, (0, 200, 255), 1)
        sc = 360.0 / crop.shape[0]
        tiles.append(cv2.resize(crop, (int(crop.shape[1] * sc), 360), interpolation=cv2.INTER_CUBIC))
    sheet = np.concatenate([np.pad(tl, ((0, 0), (0, 6), (0, 0))) for tl in tiles], 1)
    cv2.imwrite(path, sheet, [cv2.IMWRITE_JPEG_QUALITY, 92])
    return sheet


def main(argv=None):
    ap = argparse.ArgumentParser(description='T-582 הסרת דמות/חפץ במילוי טלאים (PatchMatch)')
    ap.add_argument('--img', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--boxes', default=None); ap.add_argument('--mask', default=None)
    ap.add_argument('--mode', default='box', choices=['box', 'figure'])
    ap.add_argument('--src', default=None, help='תיבות מקור מותרות (שברים)')
    ap.add_argument('--split', default=None, help='קו מבנה x0,y0,x1,y1 (שברים): כל צד ממולא רק מאותו צד (שפת הכבש)')
    ap.add_argument('--no_lum', action='store_true', help='בלי מיזוג פואסון בשפת החור (lum_match)')
    ap.add_argument('--patch', type=int, default=PATCH); ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--compare', default=None); ap.add_argument('--report', default=None); ap.add_argument('--mask_png', default=None)
    A = ap.parse_args(argv)
    img = cv2.imread(A.img, cv2.IMREAD_COLOR).astype(np.float32) / 255
    mask = cv2.imread(A.mask, cv2.IMREAD_GRAYSCALE) > 127 if A.mask else None
    filled, hole, rep = remove(img, parse_boxes(A.boxes), mask, A.mode, parse_boxes(A.src), A.seed, A.patch,
                              parse_boxes(A.split)[0] if A.split else None, not A.no_lum)
    cv2.imwrite(A.out, np.clip(filled * 255 + 0.5, 0, 255).astype(np.uint8))
    if A.mask_png: cv2.imwrite(A.mask_png, hole.astype(np.uint8) * 255)
    if A.compare: compare_sheet(img, hole, filled, A.compare)
    if A.report:
        with open(A.report, 'w', encoding='utf-8') as f: json.dump(rep, f, ensure_ascii=False, indent=1)
    m = rep['metrics']
    print('patch_fill: tex_diff %.3f (TELEA %.3f) lum_diff %.3f white %.3f/%.3f → %s' % (
        m['tex_diff'], rep['telea_tex_diff'], m['lum_diff'], m['white_in'], m['white_ring'], 'PASS' if rep['ok'] else 'FAIL: ' + '; '.join(rep['fails'])))
    return 0 if rep['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
