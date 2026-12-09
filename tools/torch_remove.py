# -*- coding: utf-8 -*-
"""torch_remove.py (T-605, הממציא, לילה כט) – הסרת אבוקה מתמונה יחד עם האור שהיא הטילה: הזוהר על הקיר וההשתקפות ברצפה.

למה: בתמונת GPT של שתי הכיתות (K05) יש 5 אבוקות, והמשנה אומרת "ושתי אבוקות של אור בידם, ונחלקו לשתי כתות"
(תמיד א,ג; רמב"ם בית הבחירה ח,יא). patch_fill (T-582) מסיר את הלהבה, המקל והעשן – אבל הזוהר החם שהלהבה הטילה על
האבן סביבה נשאר, והחור הממולא יוצא כהה מן הטבעת המוארת שסביבו (lum_diff 0.170 בלילה כח). וגם הפס הכתום ברצפה
הרטובה מתחת לאבוקה נשאר – "השתקפות של אבוקה שאיננה".

השיטה (שלושה שלבים, בסדר הזה):
1. deglow – לכל אבוקה מוסרת (בסדר יורד של עוצמה): פרופיל רדיאלי לכל ערוץ צבע (חציון בטבעות של 4 פיקסלים) של התמונה
   המוחלקת, מסביב למרכז הלהבה – רק מפיקסלים שקרובים אליה יותר מאשר לכל אבוקה אחרת שעוד בתמונה (וורונוי), בלי החור,
   בלי פשתן לבן (הכהנים) ובלי שמיים כהים. רמת הרקע = חציון הפרופיל ברדיוס [0.75R, R]. רווח האור g_c(r) = P_c(r)/רקע − 1,
   מוחלק ומאולץ לרדת עם המרחק (מעטפת), ונעלם ברכות ב-R. התיקון כפלי – I_c /= 1 + g_c(r) – כך המרקם (תפרים, גרעין)
   נשמר והאור החם יורד: אור מוסף על משטח = אלבדו × (רקע + אבוקה). לכל ערוץ רווח משלו, ולכן גם הגוון החם יורד.
2. dereflect – השתקפות ברצפה רטובה: רכיבי אש (still_to_motion.fire_mask) שמתחת לאבוקה המוסרת (|dx| קטן, y גדול)
   ושאינם מתחת לאבוקה שנשארת. בכל שורה – רמת הרצפה משני צדי הפס (עמודות במרחק חצי-רוחב + שוליים), רווח = מוחלק/רקע − 1,
   ותיקון כפלי באותו אופן. הרצפה עצמה (המרצפות, הברק) נשארת.
3. fill – patch_fill.remove על התיבות (להבה, מקל) על התמונה אחרי שלבים 1–2, עם מיזוג פואסון; תיבה עם @dx,dy – מילוי
   בהזזה (העתקה מאותו עמוד מעל/מתחת). אחר כך regrain – גרעין הצילום (MAD של המעבר הגבוה) כמו בטבעת.

שופט (FAIL = קוד יציאה 1):
  patch_fill: tex_diff ≤ 0.15, lum_diff ≤ 0.08, אין "רוח" לבנה – לכל קבוצת חור לחוד (group_metrics: חציון, טבעת בלי
              פשתן ובלי חורים אחרים); מחוץ לחור – כמו התמונה אחרי deglow. --baseline: אותו שופט על מילוי בלי deglow.
  glow_resid – לכל אבוקה מוסרת: בהירות הדיסק r < 0.5R (בלי החור ובלי פשתן) / בהירות הטבעת [0.75R, R] ≤ 1 + GLOW_MAX
              (ובתמונה המקורית – לתיעוד, כדי לראות שהמדד אכן מבדיל).
  flames    – מספר מקורות האש אחרי ההסרה = --expect (2: אבוקה לכל כת), ספירה כמו T-536 (firelight_sources, השתקפות
              מתחת למקור – לא מקור); ורכיבי השתקפות "יתומים" (שאין מעליהם אבוקה) = 0.
  kept      – סביב האבוקות שנשארו (r < 0.25R) הבהירות לא ירדה ביותר מ-KEPT_MAX (התיקון לא "כיבה" את האבוקה השכנה).
מקור: משנה תמיד א,ג "ושתי אבוקות של אור בידם, ונחלקו לשתי כתות"; רמב"ם הלכות בית הבחירה ח,יא. הכלי רק מסיר.
התמונות של GPT אינן במאגר.

שימוש:
  python3 -I tools/torch_remove.py --img work/gpt/K05_kitot.png --torches "x,y;..." --boxes "x0,y0,x1,y1;..." \
      [--keep "x,y;..."] [--expect 2] [--R 0.17] --out work/gpt/K05_two.png [--compare cmp.jpg] [--report r.json]
  --torches: מרכזי הלהבות להסרה (שברים 0..1). --keep: מרכזי הלהבות שנשארות (ברירת מחדל – זיהוי אוטומטי).
  --R: רדיוס ההשפעה כשבר מרוחב התמונה (ברירת מחדל 0.17).
"""
import argparse, json, math, os, sys
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_fill as P

GLOW_MAX = 0.12      # שארית זוהר מותרת בדיסק הפנימי מול הטבעת החיצונה
KEPT_MAX = 0.10      # ירידה מרבית בבהירות סביב אבוקה שנשארת
R_FRAC = 0.17
BIN = 4


def _smooth(img, s):
    return cv2.GaussianBlur(img, (0, 0), s)


def _stat_mask(img, hole):
    """פיקסלים שמותר למדוד בהם את פרופיל האור: לא החור, לא פשתן לבן (הכהנים מוארים אחרת – גוף, לא קיר), לא שמיים כהים."""
    v = img.max(axis=2)
    return (~hole) & (~P.linen_mask(img)) & (v > 0.03)


def radial_gain(sm, ok, cx, cy, R, others=(), bin_px=BIN):
    """פרופיל רווח האור של מקור ב-(cx,cy): מחזיר מערך g[bin, ערוץ] (≥0, יורד), ורשימת הרדיוסים."""
    h, w = ok.shape
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    r = np.hypot(xx - cx, yy - cy)
    sel = ok & (r < R)
    for ox, oy in others:                    # וורונוי: רק פיקסלים שקרובים למקור הזה יותר מאשר לאחר
        sel &= r < np.hypot(xx - ox, yy - oy)
    nb = int(math.ceil(R / bin_px))
    bi = np.minimum((r[sel] / bin_px).astype(np.int64), nb - 1)
    vals = sm[sel]
    prof = np.full((nb, sm.shape[2]), np.nan, np.float32)
    order = np.argsort(bi, kind='stable'); bi_s = bi[order]; v_s = vals[order]
    edges = np.searchsorted(bi_s, np.arange(nb + 1))
    for b in range(nb):
        a, z = edges[b], edges[b + 1]
        if z - a >= 6: prof[b] = np.median(v_s[a:z], axis=0)
    rb = (np.arange(nb) + 0.5) * bin_px
    far = (rb >= 0.75 * R) & np.isfinite(prof[:, 0])
    if far.sum() < 2:
        return np.zeros((nb, sm.shape[2]), np.float32), rb
    bg = np.median(prof[far], axis=0)
    g = prof / np.maximum(bg, 1e-4) - 1
    # השלמת סלים ריקים (קרוב ללהבה הכל חור) מן הסל התקין הקרוב החיצוני
    for c in range(g.shape[1]):
        col = g[:, c]
        good = np.isfinite(col)
        if not good.any(): g[:, c] = 0; continue
        idx = np.where(good)[0]
        col[~good] = np.interp(np.where(~good)[0], idx, col[idx])
        col = np.clip(col, 0, None)
        col = np.convolve(np.pad(col, 2, mode='edge'), np.ones(5) / 5, mode='valid')
        col = np.maximum.accumulate(col[::-1])[::-1]          # מעטפת יורדת
        g[:, c] = col
    taper = np.clip((R - rb) / (0.25 * R), 0, 1) ** 2          # דעיכה רכה עד 0 ב-R
    g *= taper[:, None]
    return g.astype(np.float32), rb


def apply_gain(img, g, rb, cx, cy):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    r = np.hypot(xx - cx, yy - cy)
    out = img.copy()
    for c in range(img.shape[2]):
        gm = np.interp(r, rb, g[:, c], right=0).astype(np.float32)
        out[..., c] = img[..., c] / (1 + gm)
    return out


def _gain_map(g, rb, cx, cy, shape):
    h, w = shape[:2]
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    r = np.hypot(xx - cx, yy - cy)
    return np.stack([np.interp(r, rb, g[:, c], right=0).astype(np.float32) for c in range(g.shape[1])], -1)


def keep_flame_mask(img, keep, R):
    """להבות האבוקות שנשארות (רכיבי fire_mask שמרכזם קרוב לנקודת keep), מורחבות ומרוככות – 1 = לא לגעת."""
    import still_to_motion as S
    h, w = img.shape[:2]
    fm = (S.fire_mask(img) > 0.3).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(fm)
    m = np.zeros((h, w), np.float32)
    for i in range(1, n):
        if any(math.hypot(cen[i][0] - kx, cen[i][1] - ky) < 0.12 * R for kx, ky in keep): m[lab == i] = 1
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    return np.clip(cv2.GaussianBlur(m, (0, 0), 3) * 1.5, 0, 1)


def deglow(img, hole, torches, keep, R, calib=True):
    """מודל אור מוסף: I = A·(B + Σ L_s). לכל מקור (מוסר ונשאר) – רווח g_s = L_s/B מפרופיל רדיאלי בתא הוורונוי שלו.
    הסרת המקורות T: I' = I · (1 + Σ_keep g) / (1 + Σ_T s_t·g_t + Σ_keep g) – כך ליד אבוקה שנשארת האור שלה נשאר, ורק
    תרומת המוסרת יורדת (תיקון כפלי פשוט "כיבה" את השכנה ב-15–23%). כיול: לכל אבוקה מוסרת מקדם s_t ∈ [0, 1.5]
    (חיפוש בינארי) כך שבתא שלה הדיסק הפנימי והטבעת החיצונה שווים בבהירות (glow_ratio = 1) – בלי שארית ובלי "חור" כהה
    (בלי כיול, שני סבבי אומדן נתנו 0.78–0.94: הסרה עודפת)."""
    work = P.telea(img, hole) if hole.any() else img.copy()     # הלהבה עצמה לא נכנסת לפרופיל
    sm = _smooth(work, 3)
    ok = _stat_mask(work, hole)
    kp = keep_flame_mask(img, keep, R)[..., None]
    allsrc = list(torches) + list(keep)
    maps, profs = [], []
    for i, t in enumerate(allsrc):
        others = [o for j, o in enumerate(allsrc) if j != i]
        g, rb = radial_gain(sm, ok, t[0], t[1], R, others)
        maps.append(_gain_map(g, rb, t[0], t[1], img.shape))
        if i < len(torches):
            profs.append(dict(x=round(t[0], 1), y=round(t[1], 1), peak_gain=[round(float(v), 3) for v in g.max(axis=0)]))
    G_keep = sum(maps[len(torches):], np.zeros(img.shape, np.float32))
    sc = [1.0] * len(torches)

    def render(sc):
        G = G_keep + sum((sc[i] * maps[i] for i in range(len(torches))), np.zeros(img.shape, np.float32))
        fac = (1 + G_keep) / (1 + G)
        fac = fac * (1 - kp) + kp                     # הלהבה של אבוקה שנשארת – מקור אור, לא משטח מואר: לא משתנה
        return img * fac
    if calib:
        for rnd in range(2):
            for i, t in enumerate(torches):
                others = [o for j, o in enumerate(allsrc) if j != i]
                lo, hi = 0.0, 1.5
                for _ in range(10):
                    mid = 0.5 * (lo + hi); sc[i] = mid
                    gr = glow_ratio(render(sc), hole, t[0], t[1], R, others)
                    if gr > 1.0: lo = mid
                    else: hi = mid
                sc[i] = 0.5 * (lo + hi)
    for i, pf in enumerate(profs): pf['scale'] = round(sc[i], 3)
    return render(sc), profs


def reflection_mask(img, torches, keep, fm=None, dx_frac=0.03, min_dy=0.15):
    """רכיבי אש שמתחת לאבוקה מוסרת ואינם מתחת לאבוקה שנשארת – השתקפויות שצריך להסיר."""
    import still_to_motion as S
    h, w = img.shape[:2]
    fm = S.fire_mask(img) if fm is None else fm
    n, lab, st, cen = cv2.connectedComponentsWithStats((fm > 0.5).astype(np.uint8))
    out = np.zeros((h, w), bool); comps = []
    for i in range(1, n):
        if st[i, 4] < 6: continue
        x, y = cen[i]
        def under(t): return abs(x - t[0]) < dx_frac * w and y > t[1] + min_dy * h
        allt = [(t, True) for t in torches] + [(k, False) for k in keep]
        near = min(allt, key=lambda tt: abs(x - tt[0][0]))
        if near[1] and under(near[0]):
            out |= lab == i; comps.append([int(v) for v in st[i]])
    return out, comps


def dereflect(img, rmask, pad=None):
    """פס ההשתקפות: בכל שורה – רקע הרצפה מן העמודות משני צדי הפס; תיקון כפלי ברווח המוחלק."""
    if not rmask.any(): return img.copy()
    h, w = rmask.shape
    out = img.copy()
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(rmask.astype(np.uint8), np.ones((1, 61), np.uint8), iterations=1))
    sm = _smooth(img, 2)
    for i in range(1, n):
        x, y, bw, bh, _ = st[i]
        half = bw / 2.0; cx = x + half
        p = pad if pad is not None else max(6, int(0.6 * bw))
        y0, y1 = max(0, y - int(0.15 * bh)), min(h, y + bh + int(0.15 * bh))
        xl0, xl1 = int(max(0, cx - half - p - 10)), int(max(1, cx - half - p))
        xr0, xr1 = int(min(w - 1, cx + half + p)), int(min(w, cx + half + p + 10))
        xa, xb = int(max(0, cx - half - p)), int(min(w, cx + half + p))
        if xb <= xa: continue
        bgL = np.median(sm[y0:y1, xl0:xl1], axis=1) if xl1 > xl0 else None
        bgR = np.median(sm[y0:y1, xr0:xr1], axis=1) if xr1 > xr0 else None
        bg = bgL if bgR is None else (bgR if bgL is None else 0.5 * (bgL + bgR))     # (שורות, ערוצים)
        bg = cv2.GaussianBlur(bg[:, None, :], (0, 0), 3)[:, 0, :]
        reg = sm[y0:y1, xa:xb]
        g = np.clip(reg / np.maximum(bg[:, None, :], 1e-4) - 1, 0, None)
        g = cv2.GaussianBlur(g, (0, 0), 2.5)
        # חלון אופקי רך: 1 במרכז הפס, 0 בשוליים
        xs = np.arange(xa, xb)
        win = np.clip(1 - (np.abs(xs - cx) - half) / max(p, 1), 0, 1)[None, :, None]
        ys = np.arange(y0, y1)
        top = (ys - y0) if y0 > 0 else np.full_like(ys, 10 ** 6)          # בשפת התמונה – בלי דעיכה (הפס נמשך מחוץ לפריים)
        bot = (y1 - 1 - ys) if y1 < h else np.full_like(ys, 10 ** 6)
        winy = np.clip(np.minimum(top, bot) / max(4, 0.1 * (y1 - y0)), 0, 1)[:, None, None]
        out[y0:y1, xa:xb] = out[y0:y1, xa:xb] / (1 + g * win * winy)
    return out


# ---------------------------------------------------------------- מדדים
def regrain(orig, filled, hole, seed=0):
    """גרעין: למילוי (טלאים + פואסון) יש פחות "גרעין" מן התמונה (רעש הצילום של GPT). מוסיפים רעש גאוסי בגודל גרעין
    (σ 0.6 פיקסל), כך שסטיית התקן של המעבר הגבוה (תמונה − טשטוש σ1) בחור תשתווה לזו שבטבעת – לכל ערוץ. מקובל בקומפוזיטינג."""
    if not hole.any(): return filled
    rng = np.random.default_rng(seed)
    hp = lambda im: im - cv2.GaussianBlur(im, (0, 0), 1.0)
    ys, xs = np.nonzero(hole); size = max(int(np.ptp(ys)) + 1, int(np.ptp(xs)) + 1)
    ring = P._ring(hole, max(6, int(0.3 * size))) & ~P.linen_mask(orig)
    a, b = hp(orig), hp(filled)
    out = filled.copy()
    for c in range(filled.shape[2]):
        mad = lambda v: 1.4826 * float(np.median(np.abs(v - np.median(v))))     # חסין לשפות (מבנה, לא גרעין)
        s_r, s_i = mad(a[..., c][ring]), mad(b[..., c][hole])
        add = math.sqrt(max(s_r ** 2 - s_i ** 2, 0))
        if add <= 0: continue
        n = cv2.GaussianBlur(rng.normal(0, 1, hole.shape).astype(np.float32), (0, 0), 0.6)
        n *= add / max(mad(hp(n)[hole]), 1e-6)
        out[..., c] = np.where(hole, np.clip(filled[..., c] + n, 0, 1), filled[..., c])
    return out


def group_metrics(orig, filled, hi, hole_all):
    """כמו patch_fill.fill_metrics לקבוצת חור אחת, אבל הטבעת היא הרקע שהמילוי ממשיך: בלי פשתן לבן (ראשי הכהנים והכתפיים
    שליד המקל – שפות חדות ובהירות שאינן חלק מן הקיר) ובלי חורים אחרים. outside – רק בסביבת הקבוצה."""
    ys, xs = np.nonzero(hi)
    size = max(ys.max() - ys.min() + 1, xs.max() - xs.min() + 1)
    lin = cv2.dilate(P.linen_mask(orig).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    ring = P._ring(hi, max(8, int(0.5 * size))) & ~lin & ~hole_all
    inner = cv2.erode(hi.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    if inner.sum() < 9: inner = hi
    g = cv2.cvtColor(np.clip(filled, 0, 1).astype(np.float32), cv2.COLOR_BGR2GRAY)
    lap = np.abs(cv2.Laplacian(g, cv2.CV_32F, ksize=3))
    # חציון ולא ממוצע: בטבעת שליד אבוקה יש ידיים וכתפיים מוארות (לא פשתן) ושפות חדות של דמויות – הם אינם הקיר שהמילוי
    # ממשיך, וממוצע נגרר אחריהם (לילה כט: ממוצע הטבעת 0.144 מול חציון הקיר ≈ 0.12)
    e_in, e_ring = float(np.median(lap[inner])), float(np.median(lap[ring]))
    l_in, l_ring = float(np.median(g[hi])), float(np.median(g[ring]))
    wl = P.linen_mask(filled)
    near = P._ring(hi, max(8, int(0.5 * size)))
    return dict(tex_in=round(e_in, 5), tex_ring=round(e_ring, 5),
                tex_diff=round(abs(e_in - e_ring) / max(e_ring, 1e-6), 4),
                lum_in=round(l_in, 4), lum_ring=round(l_ring, 4),
                lum_diff=round(abs(l_in - l_ring) / max(l_ring, 1e-6), 4),
                white_in=round(float(wl[hi].mean()), 4), white_ring=round(float(wl[ring].mean()), 4),
                outside_max=round(float(np.abs(filled - orig)[near & ~hole_all].max()) if (near & ~hole_all).any() else 0.0, 6),
                hole_px=int(hi.sum()))


def glow_ratio(img, hole, cx, cy, R, others=()):
    """בהירות הדיסק הפנימי (0.08R–0.5R) / הטבעת החיצונה (0.75R–R), בלי החור ובלי פשתן; others – רק בתא הוורונוי."""
    h, w = hole.shape
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    r = np.hypot(xx - cx, yy - cy)
    ok = (~hole) & (~P.linen_mask(img))
    for ox, oy in others: ok &= r < np.hypot(xx - ox, yy - oy)
    g = cv2.cvtColor(np.clip(img, 0, 1).astype(np.float32), cv2.COLOR_BGR2GRAY)
    inn = ok & (r < 0.5 * R) & (r > 0.08 * R); far = ok & (r >= 0.75 * R) & (r < R)
    if inn.sum() < 20 or far.sum() < 20: return 1.0
    return float(np.median(g[inn]) / max(np.median(g[far]), 1e-4))


def count_flames(img, floor_y=0.62):
    """כמו T-536: מקורות אש (רכיבי fire_mask בשטח ≥ 0.02% מן הפריים – לא פירורי אור על עמוד; השתקפות ישר מתחת למקור
    אינה מקור). להבת אבוקה גבוהה מרוחבה (h ≥ 0.9w) – זוהר אופקי באופק (אש המזבח שמאחורי החומה) אינו אבוקה.
    רכיב מתחת לקו הרצפה (floor_y) שלא נפסל כהשתקפות של מקור – השתקפות יתומה."""
    import still_to_motion as S
    fm = S.fire_mask(img)
    h, w = img.shape[:2]
    mp = int(0.0002 * h * w)
    n, lab, st, _ = cv2.connectedComponentsWithStats((fm > 0.5).astype(np.uint8))
    tall = np.zeros(h * w, bool).reshape(h, w)
    for i in range(1, n):
        if st[i, 4] >= mp and (st[i, 3] >= 0.9 * st[i, 2] or st[i, 1] > floor_y * h): tall |= lab == i
    src = S.firelight_sources(tall.astype(np.float32), img, np.zeros((h, w), np.float32), max_n=50, min_px=mp)
    flames = [s for s in src if s['y'] < floor_y * h]
    # השתקפות שיש מעליה אבוקה (|dx| < 3% מן הרוחב) – שייכת לה; אחרת יתומה
    orphan = [s for s in src if s['y'] >= floor_y * h and not any(abs(s['x'] - f['x']) < 0.03 * w for f in flames)]
    return flames, orphan


def auto_keep(img, torches, tol):
    flames, _ = count_flames(img)
    return [(s['x'], s['y']) for s in flames if all(math.hypot(s['x'] - t[0], s['y'] - t[1]) > tol for t in torches)]


def remove_torches(img, torches_f, boxes, keep_f=None, expect=None, R_frac=R_FRAC, seed=0, baseline=False, shifts=None):
    h, w = img.shape[:2]
    torches = [(x * w, y * h) for x, y in torches_f]
    R = R_frac * w
    keep = [(x * w, y * h) for x, y in keep_f] if keep_f else auto_keep(img, torches, 0.02 * w)
    hole = P.boxes_mask(img.shape, boxes)
    rmask, rcomps = reflection_mask(img, torches, keep)
    dg, profs = deglow(img, hole, torches, keep, R)
    dr = dereflect(dereflect(dg, rmask), rmask)      # פעמיים: פסים סמוכים מאירים זה את רקע זה
    dr_before_shift = dr.copy()
    # מילוי בהזזה (קירות עמודים אנכיים: ההמשך הטבעי הוא העמוד עצמו מעל/מתחת) – לתיבות עם @dx,dy
    shole = np.zeros_like(hole)
    tmp = dr.copy()
    for bx, sh in zip(boxes, shifts or [None] * len(boxes)):
        if not sh: continue
        hb = P.boxes_mask(img.shape, [bx]); shole |= hb
        dx, dy = int(round(sh[0] * w)), int(round(sh[1] * h))
        ys, xs = np.nonzero(hb)
        tmp[ys, xs] = dr_before_shift[np.clip(ys + dy, 0, h - 1), np.clip(xs + dx, 0, w - 1)]
    if shole.any():
        dr = np.where(shole[..., None], P.lum_match(dr, tmp, shole), dr)     # מיזוג פואסון אחד לכל תיבות ההזזה
    ph = hole & ~shole
    if ph.any():
        filled, _, rep = P.remove(dr, mask=ph, seed=seed)
    else:
        filled, rep = dr.copy(), dict(fails=[], metrics={})
    n0, lab0 = cv2.connectedComponents(cv2.dilate(hole.astype(np.uint8), np.ones((41, 41), np.uint8)))
    for i in range(1, n0):
        hi = hole & (lab0 == i)
        if hi.any(): filled = regrain(dr, filled, hi, seed + i)
    dr_ref = dr.copy(); dr_ref[shole] = dr_before_shift[shole]
    dr = dr_ref
    # מדדי המילוי לכל קבוצת חורים לחוד (טבעת סביב כל אבוקה) – בחור מאוחד הטבעת הייתה מכסה חצי פריים
    n, lab = cv2.connectedComponents(cv2.dilate(hole.astype(np.uint8), np.ones((41, 41), np.uint8)))
    groups, gfails = [], []
    for i in range(1, n):
        hi = hole & (lab == i)
        if not hi.any(): continue
        m = group_metrics(dr, filled, hi, hole); f = P.judge(m)
        ys, xs = np.nonzero(hi)
        groups.append(dict(box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], metrics=m, fails=f))
        gfails += ['קבוצה %d: %s' % (len(groups), x) for x in f]
    rep['groups'] = groups
    rep['metrics_union'] = rep['metrics']
    worst = max(groups, key=lambda g: (g['metrics']['lum_diff'] / P.LUM_MAX, g['metrics']['tex_diff'] / P.TEX_MAX))
    rep['metrics'] = dict(worst['metrics'], lum_diff=max(g['metrics']['lum_diff'] for g in groups),
                          tex_diff=max(g['metrics']['tex_diff'] for g in groups))
    rep['fails'] = gfails
    allsrc = list(torches) + list(keep)
    oth = lambda i: [o for j, o in enumerate(allsrc) if j != i]
    glow_before = [round(glow_ratio(img, hole, x, y, R, oth(i)), 3) for i, (x, y) in enumerate(torches)]
    glow_after = [round(glow_ratio(filled, hole, x, y, R, oth(i)), 3) for i, (x, y) in enumerate(torches)]
    flames, orphan = count_flames(filled)
    kept_drop = []
    for kx, ky in keep:
        yy, xx = np.mgrid[:h, :w].astype(np.float32)
        d = (np.hypot(xx - kx, yy - ky) < 0.25 * R) & ~hole
        a = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)[d].mean(); b = cv2.cvtColor(filled, cv2.COLOR_BGR2GRAY)[d].mean()
        kept_drop.append(round(float(1 - b / max(a, 1e-4)), 4))
    fails = list(rep['fails'])
    for i, gr in enumerate(glow_after):
        if gr > 1 + GLOW_MAX: fails.append('glow_resid %.3f > %.2f באבוקה %d (הזוהר נשאר)' % (gr, 1 + GLOW_MAX, i))
        if gr < 1 - GLOW_MAX: fails.append('glow_resid %.3f < %.2f באבוקה %d (הוסר יותר מדי – "בור" כהה)' % (gr, 1 - GLOW_MAX, i))
    if expect is not None and len(flames) != expect:
        fails.append('flames %d ≠ %d (ספירת האבוקות אחרי ההסרה)' % (len(flames), expect))
    if orphan: fails.append('%d השתקפויות יתומות ברצפה (אין מעליהן אבוקה)' % len(orphan))
    for i, kd in enumerate(kept_drop):
        if kd > KEPT_MAX: fails.append('kept %d: האבוקה שנשארת התעמעמה ב-%.1f%%' % (i, 100 * kd))
    rep.update(tool='torch_remove', task='T-605', fails=fails, ok=not fails, R_px=round(R, 1),
               torches=[[round(x, 1), round(y, 1)] for x, y in torches], keep=[[round(x, 1), round(y, 1)] for x, y in keep],
               profiles=profs, reflections=rcomps, glow_before=glow_before, glow_after=glow_after,
               flames=[[round(s['x'], 1), round(s['y'], 1)] for s in flames], orphan_reflections=len(orphan),
               kept_drop=kept_drop, glow_max=GLOW_MAX, kept_max=KEPT_MAX,
               source='משנה תמיד א,ג "ושתי אבוקות של אור בידם, ונחלקו לשתי כתות"; רמב"ם בית הבחירה ח,יא')
    # השוואה: מה היה קורה בלי deglow (שיטת לילה כח)
    if baseline:
        f0, _, rep0 = P.remove(img, mask=hole, seed=seed)
        lds = [group_metrics(img, f0, hole & (lab == i), hole)['lum_diff'] for i in range(1, n) if (hole & (lab == i)).any()]
        rep['without_deglow'] = dict(lum_diff=max(lds), lum_diff_groups=lds, ok=max(lds) <= P.LUM_MAX)
    else:
        rep['without_deglow'] = dict(lum_diff=float('nan'), tex_diff=float('nan'), ok=None)
    return filled, hole, rep


def parse_boxes_shift(s):
    """'x0,y0,x1,y1[@dx,dy];...' → (תיבות, הזזות או None). @dx,dy – מילוי בהזזה (שברים) במקום טלאים."""
    boxes, shifts = [], []
    for b in s.split(';'):
        if not b.strip(): continue
        if '@' in b:
            bb, sh = b.split('@'); shifts.append(tuple(float(v) for v in sh.split(',')))
        else:
            bb = b; shifts.append(None)
        boxes.append(tuple(float(v) for v in bb.split(',')))
    return boxes, shifts


def parse_pts(s):
    if not s: return []
    return [tuple(float(v) for v in p.split(',')) for p in s.split(';') if p.strip()]


def compare(img, out, path, label_h=0):
    a = np.clip(img * 255, 0, 255).astype(np.uint8); b = np.clip(out * 255, 0, 255).astype(np.uint8)
    sc = 760.0 / a.shape[1]
    a = cv2.resize(a, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA); b = cv2.resize(b, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    cv2.imwrite(path, np.concatenate([a, np.zeros((a.shape[0], 8, 3), np.uint8), b], 1), [cv2.IMWRITE_JPEG_QUALITY, 92])


def main(argv=None):
    ap = argparse.ArgumentParser(description='T-605 הסרת אבוקה עם הזוהר וההשתקפות שלה')
    ap.add_argument('--img', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--torches', required=True); ap.add_argument('--boxes', required=True)
    ap.add_argument('--keep', default=None); ap.add_argument('--expect', type=int, default=None)
    ap.add_argument('--R', type=float, default=R_FRAC); ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--compare', default=None); ap.add_argument('--report', default=None)
    ap.add_argument('--baseline', action='store_true', help='גם מילוי בלי deglow (שיטת לילה כח) – להשוואה')
    A = ap.parse_args(argv)
    img = cv2.imread(A.img, cv2.IMREAD_COLOR).astype(np.float32) / 255
    boxes, shifts = parse_boxes_shift(A.boxes)
    out, hole, rep = remove_torches(img, parse_pts(A.torches), boxes, parse_pts(A.keep) or None,
                                    A.expect, A.R, A.seed, A.baseline, shifts)
    cv2.imwrite(A.out, np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8))
    if A.compare: compare(img, out, A.compare)
    if A.report:
        with open(A.report, 'w', encoding='utf-8') as f: json.dump(rep, f, ensure_ascii=False, indent=1)
    m = rep['metrics']
    print('torch_remove: lum_diff %.3f (בלי deglow %s) tex_diff %.3f glow %s→%s flames %d orphan %d kept_drop %s → %s' % (
        m['lum_diff'], rep['without_deglow'].get('lum_diff'), m['tex_diff'], rep['glow_before'], rep['glow_after'],
        len(rep['flames']), rep['orphan_reflections'], rep['kept_drop'], 'PASS' if rep['ok'] else 'FAIL: ' + '; '.join(rep['fails'])))
    return 0 if rep['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
