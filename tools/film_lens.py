# -*- coding: utf-8 -*-
"""film_lens.py (T-470, הממציא, לילה כב) – "עדשה ואוויר": שכבת צילום קולנועית מונחית-עומק לפריימי רינדור ולתמונות GPT.

למה: פריים Blender ב-32 דגימות נראה "חד בכל מקום, בלי אוויר" – כמו מודל, לא כמו מקום. מצלמת קולנוע אמיתית רואה אחרת:
  haze  – פרספקטיבה אווירית: האוויר בין המצלמה לרחוק (עשן המערכה, אבק העזרה, אובך הבוקר) מבהיר ומרכך את הרחוק,
          והאור "נשפך" באוויר סביב מקורות בהירים (פיזור נפחי). מונפש ברעש איטי – האוויר זז.
  focus – עומק שדה ומיקוד נודד (rack focus): מן הקרוב אל הנושא (או להפך) במהלך השוט, עם בוקה עגול (גרעין דיסק).
          האזור המוגן (--mask_static / --protect menorah, T-462) תמיד בפוקוס – כך ספירת 7 הנרות נשמרת.
  bloom – הילה סביב אורות (הלציה חמה-כתומה של פילם, לא אדומה – אין דם, T-464).
  ca    – סטייה כרומטית עדינה בשולי הפריים (עדשה אמיתית).
  weave – "ריקוד" עדין של הפילם בשער המצלמה (תת-פיקסל) והבהוב חשיפה של אחוז.
  red_cap (T-720, לילה לד) – אחרי haze/bloom: רוויית אדום חדשה מוגבלת (red_guard) – אור העדשה על פרוכת ארגמן לא יהפוך לאדום
          רווי שלא היה במקור (אין דם, T-464). מכבים ב---lens ...  ו-o['red_cap']=0.
הכלי אינו מוסיף ואינו מוחק תוכן: רק אוויר, עדשה ואור. כל מספר כאן הוא עיצוב צילום, לא מידה.

שימוש: מתוך still_to_motion.py – `--lens all` או `--lens haze,focus,bloom` ו-`--focus 0.85,0.35`;
       או לפריים בודד: python3 -I tools/film_lens.py --img in.jpg --depth <npy|png|midas|heuristic> --out out.jpg [--lens all] [--t 0.5]
"""
import math, sys, os
import numpy as np
import cv2

ALL = ('haze', 'focus', 'bloom', 'ca', 'weave')
DEFAULTS = dict(haze=0.38, bloom=0.30, ca=0.0016, weave=0.35, coc=0.0075, red_cap=0.64)


def _ease(t): return 0.5 - 0.5 * math.cos(math.pi * min(max(t, 0.0), 1.0))


def parse(spec, focus=None, disp=None):
    """spec: 'all' או רשימה מופרדת בפסיקים; focus: 'd0,d1' (disparity 0..1). מחזיר מילון אפשרויות ל-apply."""
    on = set(ALL) if spec.strip() == 'all' else {s.strip() for s in spec.split(',') if s.strip()}
    bad = on - set(ALL)
    if bad: raise SystemExit('film_lens: אפקט לא מוכר %s (אפשר: %s)' % (','.join(sorted(bad)), ','.join(ALL)))
    o = dict(DEFAULTS, on=on)
    if focus:
        o['f0'], o['f1'] = [float(v) for v in focus.split(',')]
    elif disp is not None:
        o['f0'], o['f1'] = auto_focus(disp)
    else:
        o['f0'], o['f1'] = 0.8, 0.4
    return o


def auto_focus(disp):
    """מיקוד נודד אוטומטי: מן הקדמה (אחוזון 92 של העומק בשליש התחתון) אל הנושא (חציון העומק במרכז הפריים)."""
    h, w = disp.shape
    fg = float(np.quantile(disp[int(h * 0.66):], 0.92))
    subj = float(np.median(disp[int(h * 0.3):int(h * 0.7), int(w * 0.35):int(w * 0.65)]))
    if abs(fg - subj) < 0.12: fg = min(1.0, subj + 0.3)
    return fg, subj


def disc(r):
    r = max(0.5, float(r)); n = int(math.ceil(r)) * 2 + 1
    y, x = np.mgrid[:n, :n] - n // 2
    k = np.clip(r + 0.5 - np.sqrt(x * x + y * y), 0, 1).astype(np.float32)   # שוליים רכים
    return k / k.sum()


def noise(h, w, t, seed, scale=96):
    g0 = np.random.RandomState(seed * 7 + int(math.floor(t))).rand(h // scale + 3, w // scale + 3).astype(np.float32)
    g1 = np.random.RandomState(seed * 7 + int(math.floor(t)) + 1).rand(h // scale + 3, w // scale + 3).astype(np.float32)
    f = _ease(t - math.floor(t)); g = g0 * (1 - f) + g1 * f
    return cv2.resize(g, ((w // scale + 3) * scale, (h // scale + 3) * scale), interpolation=cv2.INTER_CUBIC)[:h, :w]


def haze(col, disp, ts, amt, seed):
    """פרספקטיבה אווירית + פיזור אור באוויר. צבע האוויר = ממוצע הרחוק והבהיר בתמונה (כך שבלילה הוא כהה-חם ובבוקר בהיר)."""
    h, w = disp.shape
    far = 1.0 - np.clip(disp, 0, 1)
    lum = col.mean(axis=2)
    sel = far > np.quantile(far, 0.8)
    air = col[sel].mean(axis=0) if sel.any() else col.reshape(-1, 3).mean(axis=0)
    air = np.clip(air * 0.6 + col.reshape(-1, 3).mean(axis=0) * 0.6 + 0.04, 0, 1).astype(np.float32)
    n = noise(h, w, ts * 0.25, seed, 128)                           # האוויר זז לאט
    dens = amt * (1 - np.exp(-2.2 * far ** 1.3)) * (0.75 + 0.5 * n)
    # פיזור: האור המקומי נשפך באוויר – טשטוש רחב של הבהירות, נחלש עם הקרבה
    sc = cv2.GaussianBlur(np.clip(lum - 0.45, 0, 1), (0, 0), max(4, w * 0.025)) * (0.35 + 0.65 * far)
    a = np.clip(dens, 0, 0.85)[..., None]
    out = col * (1 - a) + air[None, None, :] * a
    return out + (sc * amt * 0.9)[..., None] * (air / max(float(air.max()), 1e-3))[None, None, :]


def focus(col, disp, f, coc_max, keep=None, levels=(0, 1.2, 2.5, 4.2, 6.5, 9.5)):
    """עומק שדה: רדיוס הטשטוש ∝ |disp − f| (בקרוב חזק יותר), בוקה עגול. levels – רדיוסים בפיקסלים (לפי 1280)."""
    h, w = disp.shape
    rmax = coc_max * w
    coc = np.abs(disp - f) * rmax * np.where(disp > f, 1.35, 1.0)
    if keep is not None: coc = coc * (1 - np.clip(keep * 1.5, 0, 1))
    coc = cv2.GaussianBlur(coc.astype(np.float32), (0, 0), 2.0)       # בלי קפיצות בין רמות
    lv = [l * w / 1280 for l in levels]
    stack = [col] + [cv2.filter2D(col, -1, disc(r), borderType=cv2.BORDER_REFLECT) for r in lv[1:]]
    out = np.zeros_like(col)
    c = np.clip(coc, 0, lv[-1])
    for i in range(len(lv) - 1):
        a, b = lv[i], lv[i + 1]
        wgt_lo = np.clip((b - c) / (b - a), 0, 1) * (c >= a) * (c < b)
        wgt_hi = np.clip((c - a) / (b - a), 0, 1) * (c >= a) * (c < b)
        out += stack[i] * wgt_lo[..., None] + stack[i + 1] * wgt_hi[..., None]
    out += stack[-1] * (c >= lv[-1])[..., None]
    return out


def bloom(col, amt):
    h, w = col.shape[:2]
    hi = cv2.resize(np.clip(col - 0.72, 0, None), (w // 4, h // 4), interpolation=cv2.INTER_AREA)   # רבע רזולוציה – מהיר
    b = cv2.GaussianBlur(hi, (0, 0), w * 0.0015) * 0.6 + cv2.GaussianBlur(hi, (0, 0), w * 0.00625) * 0.9
    b = cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR)
    tint = np.array([0.80, 0.93, 1.0], np.float32)                  # BGR: כתום-חם, לא אדום (T-464)
    return col + b * amt * 2.2 * tint


RED_HUE = 6          # T-720: רצועת האדום (OpenCV 0..180): גוון ≤ 6 או ≥ 174 (0–12°, 348–360°) – רחבה מעט מבדיקת "אין דם" (0–8°)


def red_guard(out, ref, cap=DEFAULTS['red_cap']):
    """T-720 (הממציא, לילה לד): העדשה (bloom/haze) מוסיפה אור כתום על פרוכת ארגמן כהה – והתוצאה עלולה לעבור לאדום רווי
    (גוון 0–8°, S > 0.7) שלא היה במקור: "אדום חדש" (K19 – 0.23% מול סף 0.20%). כאן: בכל פיקסל שגוונו ברצועת האדום ושרווייתו
    אחרי העדשה > cap – הרוויה מוגבלת ל-max(הרוויה שלפני העדשה, cap), בלי לשנות גוון ובהירות (הערוץ המרבי נשאר).
    אדום רווי שכבר היה במקור (ref) – לא נוגעים בו; פיקסל שהאוויר (haze) הזיז את גוונו מארגמן או מכתום אל האדום – מוגבל. מקור: אין דם – החלטת מיכאל; T-464."""
    o = np.clip(out, 0, None).astype(np.float32)
    mx = o.max(axis=2); mn = o.min(axis=2)
    s = (mx - mn) / np.maximum(mx, 1e-6)
    i8 = np.clip(o * 255, 0, 255).astype(np.uint8)
    hue = cv2.cvtColor(i8, cv2.COLOR_BGR2HSV)[..., 0]
    red = ((hue <= RED_HUE) | (hue >= 180 - RED_HUE)) & (s > cap) & (mx > 0.15)
    if not red.any(): return out, 0.0
    r = np.clip(ref, 0, None).astype(np.float32)
    rmx = r.max(axis=2); s_ref = (rmx - r.min(axis=2)) / np.maximum(rmx, 1e-6)
    rhue = cv2.cvtColor(np.clip(r * 255, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)[..., 0]
    ref_red = ((rhue <= 4) | (rhue >= 176)) & (s_ref > 0.7) & (rmx > 50 / 255)   # אדום רווי שכבר נראה (כמו red_mask) – נשאר
    tgt = np.where(ref_red, np.inf, cap)               # גוון שזז אל האדום (ארגמן/כתום → אדום) – מוגבל
    k = np.where(red, np.minimum(1.0, tgt / np.maximum(s, 1e-6)), 1.0)[..., None]
    res = mx[..., None] - (mx[..., None] - o) * k
    return np.where(red[..., None], res, out).astype(np.float32), float((red & (s > tgt)).mean())


def chroma(col, e):
    """סטייה כרומטית רדיאלית: הערוץ האדום מוגדל מעט, הכחול מוקטן – רק בשוליים (מרכז ללא שינוי)."""
    h, w = col.shape[:2]; cx, cy = (w - 1) / 2, (h - 1) / 2
    out = col.copy()
    for ch, s in ((2, 1 + e), (0, 1 - e)):
        M = np.float32([[1 / s, 0, cx * (1 - 1 / s)], [0, 1 / s, cy * (1 - 1 / s)]])
        out[..., ch] = cv2.warpAffine(col[..., ch], M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out


def weave(col, ts, amt, seed):
    h, w = col.shape[:2]
    r = np.random.RandomState(seed + 4242); ph = r.rand(4) * 6.283
    dx = amt * (0.6 * math.sin(ts * 2.3 + ph[0]) + 0.4 * math.sin(ts * 5.9 + ph[1])) * w / 1280
    dy = amt * (0.6 * math.sin(ts * 1.9 + ph[2]) + 0.4 * math.sin(ts * 6.7 + ph[3])) * w / 1280
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    out = cv2.warpAffine(col, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out * (1 + 0.012 * amt * math.sin(ts * 17.0 + ph[0]))


def apply(col, disp, ts, dur, o, seed=1, static=None):
    """col: BGR float 0..1 (אחרי אפקטי האש), disp: עומק מעוות לאותו פריים (1 = קרוב). מחזיר col חדש."""
    on = o['on']; t = ts / max(dur, 1e-6)
    disp = np.clip(disp, 0, 1).astype(np.float32)
    ref = col
    if 'haze' in on: col = haze(col, disp, ts, o['haze'], seed)
    if 'focus' in on:
        f = o['f0'] + (o['f1'] - o['f0']) * _ease((t - 0.15) / 0.6)    # המיקוד נודד בין 15% ל-75% מן השוט
        col = focus(col, disp, f, o['coc'], keep=static)
    if 'bloom' in on: col = bloom(col, o['bloom'])
    if 'ca' in on: col = chroma(col, o['ca'])
    if 'weave' in on: col = weave(col, ts, o['weave'], seed)
    if o.get('red_cap') and on & {'haze', 'bloom'}:            # T-720: בלי אדום רווי חדש מן העדשה
        if 'weave' in on: ref = weave(ref, ts, o['weave'], seed)   # אותה הזזה – השוואה פיקסל מול פיקסל
        col, o['_red_fixed'] = red_guard(col, ref, o['red_cap'])
    return col.astype(np.float32)


def main(argv=None):
    import argparse
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import still_to_motion as S
    ap = argparse.ArgumentParser(description='film_lens – עדשה ואוויר לפריים בודד (T-470)')
    ap.add_argument('--img', required=True); ap.add_argument('--depth', default='midas'); ap.add_argument('--out', required=True)
    ap.add_argument('--lens', default='all'); ap.add_argument('--focus', default=None); ap.add_argument('--t', type=float, default=1.0)
    ap.add_argument('--w', type=int, default=1280); ap.add_argument('--h', type=int, default=720)
    A = ap.parse_args(argv)
    img = S.load_img(A.img, A.w, A.h)
    disp = S.refine_depth(img, S.get_depth(A.depth, img))
    o = parse(A.lens, A.focus, disp)
    out = apply(img, disp, A.t, 1.0, o)
    cv2.imwrite(A.out, np.clip(out * 255, 0, 255).astype(np.uint8))
    print('film_lens: %s → %s (%s, מיקוד %.2f→%.2f)' % (A.img, A.out, ','.join(sorted(o['on'])), o['f0'], o['f1']))


if __name__ == '__main__':
    main()
