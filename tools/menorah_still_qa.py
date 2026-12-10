#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""menorah_still_qa.py – T-927 + T-926 (הממציא, לילה מג): ספירת שבעת נרות המנורה בתמונות GPT/Gemini ובקליפים החיים שנבנו מהן.

הבעיה: menorah_qa (T-900) סופר נרות רק בפריימי Blender, כי החלונות באים מן המודל (_menorah.json). לתמונות GPT/Gemini –
שהן לב הסרט הפוטוריאליסטי – אין מודל, והספירה נעשתה עד היום **בעין** ('lamps_visual': 7 בקובצי השוטים). בעין פוספסו בעבר
K18b (6 נרות, אין נר בקנה האמצעי) ו-K41b-1 (8 ראשי קנים), ונתפסו רק במזל. גם בקליפ החי (lamps7, הדלקה מחדש ב-lamp_heads)
לא נבדק אם בסוף התנועה עדיין נראה הדפוס הנכון: שניים דולקים בכניסה, ואחריהם נר שנדלק מנר חברו.

כאן הספירה נעשית מן התמונה עצמה, בלי מודל:
  1. find_menorah – חיפוש שורה של שבעה "גביעים מוזהבים בולטים" (זהב פחות הרקע המטושטש – קיר מוזהב אחיד אינו נספר)
     במרווחים כמעט שווים (מקדם שונות ≤ 0.25 – גם במבט שלושה-רבעים). השורה העליונה מבין החזקות – הגביעים (לא הכפתורים
     שבקנים). אחר כך: האם השרשרת נמשכת לראש שמיני באותו מרווח (FAIL – "שמונה ראשי קנים", כמו K41b-1).
  2. heads – לכל קנה: ראש הגביע (שפת הזהב העליונה בעמודה) – כמו lamps7.find_heads_by_cups, אבל מן השורה שנמצאה.
  3. lit – בחלון צר מעל כל ראש: רכיב "ליבה לוהטת" (V>0.9, רוויה<0.45) צר וגבוה – להבה, לא ברק על הזהב.
     נמדד על 6 תמונות GPT אמיתיות (K33b, K41b, K19, K41, K33, K03): להבה – גובה 15–33 פיקסלים (ב-1280), ברק – ≤ 9.
  4. stray – להבה בשורת הנרות שאינה על אף ראש קנה (נר שמיני, נר צף) – FAIL.
  5. הדפוס (משמאל לימין במסך) מול הציפייה: '0001100' מפורש, 'all' (שבעה דולקים), 'found2' (שניים סמוכים – "מצא שני נרות
     מזרחיים דולקין"). בלי ציפייה – שבעה או שניים סמוכים תקינים, וכל דפוס אחר – אזהרה (אמצע ההטבה; לבודק).
  check_clip (T-926) – דגימת פריימים מקליפ חי (mp4) בטווח זמן, ספירה בכל פריים, והשוואה ל-LitSchedule של lamps7
  (lamps_lit + lamps_ignite): בכל רגע "יציב" (אף נר אינו באמצע הדלקה) מספר הדולקים שנראו = הנדרש, ואף נר עמום אינו נבלע.

הלכה (מחייב):
- "ועשית את נרתיה שבעה" (שמות כה,לז); "שבעת נרותיה מעכבין זה את זה" (רמב"ם בית הבחירה ג,ז) – ספירה של 7 בדיוק, 3+1+3.
- "נכנס ומצא שני נרות מזרחיים דולקין" (תמיד ג,ט; ו,א) – שניים סמוכים. איזה צמד "מזרחי" – פרשנות (T-718); כאן נבדק רק שהם סמוכים.
- "כל נר שכבה ... ומדליק נר שכבה. והדלקת הנרות היא הטבתם" (רמב"ם תמידין ומוספין ג,יב); "מדליקו מנר חברו" (שם ג,יג)
  – אחרי ההטבה שבעה דולקים.

שימוש:
  python3 tools/menorah_still_qa.py GPT_K33b.png [--expect found2|all|0001100] [--box x0,y0,x1,y1] [--overlay out.jpg]
  python3 tools/menorah_still_qa.py --clip teaser.mp4 --t0 28.4 --t1 33.4 --lit 0001100 --ignite 99,99,99,99,2.2 [--box ...]
"""
import os, sys, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cv2
import lamps7 as L7

WORK_W, WORK_H = 1280, 720
SCORE_MIN = 5.0          # ציון שורה מזערי (חציון עוצמת הגביעים × (1 − שונות)); נמדד: מנורות 7.2–14.0, תמונה בלי מנורה 2.9
CV_MAX = 0.25            # מקדם השונות של המרווחים (מבט שלושה-רבעים: 0.05–0.20)
EXTRA_REL, EXTRA_TOL, EXTRA_CV = 0.70, 0.15, 0.10   # ראש שמיני: עוצמה ≥ 70% מחציון השבעה, מרווח ±15%, והשמונה סדירים (שונות ≤ 0.10)
# (נמדד: עמוד או כף שכנים במרחק 1.2 מרווח – שונות 0.11–0.16; שמונה קנים אמיתיים – סדירים כמו השבעה)
HOT_V, HOT_S = 0.90, 0.45
HOT_V_MIN, HOT_S_GRADED = 0.72, 0.52   # T-926: קליפ מדורג – ראה hot_threshold
LIT_H_REL, LIT_H_MIN, LIT_ASPECT, LIT_AREA_REL = 0.18, 8, 1.4, 0.012
WEAK_WARN_REL = 0.40                      # ליבה קטנה מ-40% מן החזקה – אזהרת "חלש" (נבלע בהילה?)
WEAK_H_REL, WEAK_AREA_REL = 0.11, 0.30   # T-926: להבה חלשה – גובה ≥ 0.11 מרווח ושטח ≥ 30% מן החזקה (ברק על כף: 15%)


def to_work(img):
    """BGR uint8/float → BGR float 0..1 בגודל העבודה (1280×720), וגורם ההמרה (sx, sy) מן המקור."""
    a = img.astype(np.float32) / 255.0 if img.dtype == np.uint8 else img.astype(np.float32)
    h, w = a.shape[:2]
    if (w, h) != (WORK_W, WORK_H):
        a = cv2.resize(a, (WORK_W, WORK_H), interpolation=cv2.INTER_AREA)
    return a, (WORK_W / float(w), WORK_H / float(h))


def _pop(img):
    g = L7._gold(img)
    return np.clip(g - cv2.GaussianBlur(g, (0, 0), 0.012 * img.shape[1]), 0, 1)


def _peaks(p, sep, rel=0.30):
    m = float(p.max())
    if m <= 0: return []
    c = [i for i in range(1, len(p) - 1) if p[i] >= p[i - 1] and p[i] > p[i + 1] and p[i] > rel * m]
    c.sort(key=lambda i: -p[i]); out = []
    for i in c:
        if all(abs(i - j) >= sep for j in out): out.append(i)
    return sorted(out)


def rows(img, box=None):
    """כל השורות המועמדות: רצף של 7 שיאי זהב במרווח כמעט שווה. מחזיר רשימת dict (score, y0, xs, sp, cv, extra)."""
    H, W = img.shape[:2]
    pop = _pop(img)
    if box is not None:
        x0, y0b, x1, y1b = [int(round(t)) for t in box]
        m = np.zeros_like(pop); m[max(0, y0b):min(H, y1b), max(0, x0):min(W, x1)] = 1; pop = pop * m
        ys = range(max(0, y0b), max(1, min(H, y1b) - int(0.05 * H)), max(1, int(0.0125 * H)))
    else:
        ys = range(0, int(0.75 * H), int(0.0125 * H))
    bh = int(0.05 * H); out = []
    for y0 in ys:
        prof = cv2.GaussianBlur(pop[y0:y0 + bh].sum(0).astype(np.float32)[None, :], (0, 0), 2.0)[0]
        pk = _peaks(prof, int(0.02 * W))
        for i in range(len(pk) - 6):
            xs = np.array(pk[i:i + 7]); d = np.diff(xs); mu = float(d.mean())
            if not (0.025 * W < mu < 0.10 * W): continue
            cv_ = float(d.std() / mu)
            if cv_ > CV_MAX: continue
            med = float(np.median(prof[xs]))
            extra = []
            for j in (i - 1, i + 7):            # ראש שמיני באותו מרווח ובאותה עוצמה – "שמונה קנים"
                if 0 <= j < len(pk):
                    dd = abs(pk[j] - (xs[0] if j < i else xs[-1]))
                    xs8 = np.sort(np.append(xs, pk[j])); cv8 = float(np.diff(xs8).std() / np.diff(xs8).mean())
                    if abs(dd - mu) <= EXTRA_TOL * mu and prof[pk[j]] >= EXTRA_REL * med and cv8 <= EXTRA_CV:
                        extra.append(int(pk[j]))
            out.append(dict(score=med * (1 - cv_), y0=int(y0), bh=bh, xs=[int(x) for x in xs], sp=mu, cv=cv_, extra=extra))
    return out


def find_menorah(img, box=None):
    """השורה של המנורה: השורה בעלת הציון הגבוה (≥ SCORE_MIN); ראשי הקנים – head_tops (מטפסים בעמודה עד שפת הגביע)."""
    rs = rows(img, box)
    if not rs: return None
    best = max(r['score'] for r in rs)
    if best < SCORE_MIN: return None
    r = dict(max(rs, key=lambda r: r['score']))   # נמדד: השורה החזקה ביותר היא שורת הקנים בכל 5 התמונות (העליונה – לפעמים עמוד שכן)
    r['heads'] = head_tops(img, r)
    return r


def head_tops(img, r):
    """לכל קנה – שפת הגביע העליונה: הולכים מעלה מן השורה כל עוד יש זהב בולט בעמודה (רציף, בלי לקפוץ לקיר שמעליו)."""
    pop = _pop(img); H = img.shape[0]; sp = r['sp']; out = []
    glow = cv2.dilate(_hot(img), np.ones((7, 7), np.uint8)) > 0     # ליבת הלהבה אינה "זהב" – לא לטפס דרכה
    pop = pop * (~glow)
    y_start = r['y0'] + r['bh'] // 2; lim = int(max(0, y_start - 2.5 * sp))

    def climb(colv, thr):
        y, top, gap = y_start, y_start, 0
        while y > lim:
            y -= 1
            if colv[y] >= thr: top = y; gap = 0
            else:
                gap += 1
                if gap > max(3, int(0.12 * sp)): return top, False
        return top, True                     # הגיע לתקרה בלי לעצור – כנראה קיר מוזהב רציף

    for x in r['xs']:
        xa, xb = int(max(0, x - 0.15 * sp)), int(x + 0.15 * sp + 1)
        colv = pop[:, xa:xb].max(1)
        top, runaway = climb(colv, 0.3 * max(float(colv[r['y0']:r['y0'] + r['bh']].max()), 1e-6))
        if runaway:                          # קיר זהב מאחור: ממוצע העמודה (גרעין הקיר אינו "גביע")
            colm = pop[:, xa:xb].mean(1)
            top, _ = climb(colm, 0.35 * max(float(colm[r['y0']:r['y0'] + r['bh']].max()), 1e-6))
        out.append((float(x), float(top)))
    return _rim_line(out, sp)


def _rim_line(heads, sp, tol=0.25):
    """שפות הגביעים על קו אחד (גם במבט שלושה-רבעים – כמעט ישר): קו Theil-Sen דרך הראשים; ראש שחורג ממנו ביותר
    מ-0.25 מרווח (טיפס אל הילת הלהבה הזהובה – נמדד ב-K33: 30 פיקסלים מעל הגביע) מוצב על הקו."""
    xs = np.array([x for x, _ in heads]); ys = np.array([y for _, y in heads])
    sl = [(ys[j] - ys[i]) / (xs[j] - xs[i]) for i in range(len(xs)) for j in range(i + 1, len(xs)) if xs[j] != xs[i]]
    b = float(np.median(sl)) if sl else 0.0
    a = float(np.median(ys - b * xs))
    return [(float(x), float(y) if abs(y - (a + b * x)) <= tol * sp else float(a + b * x)) for x, y in zip(xs, ys)]


def _hot(img, v_thr=HOT_V, s_thr=HOT_S):
    v = img.max(2); s = (v - img.min(2)) / np.maximum(v, 1e-6)
    return ((v > v_thr) & (s < s_thr)).astype(np.uint8)


def hot_threshold(img, heads, sp):
    """T-926: אחרי LUT, עדשה ודחיסה (הקליפ החי) ליבת הלהבה יורדת ל-V≈0.87 ורוויה 0.40–0.43 (נמדד בטיזר v24, K41b).
    הסף יחסי לשיא שבחלונות הנרות: 0.9×שיא, בין HOT_V_MIN ל-HOT_V; הרוויה – עד HOT_S_GRADED כשהסף ירד."""
    v = img.max(2); H, W = v.shape; pk = 0.0
    for x, y in heads:
        w = v[int(max(0, y - 1.3 * sp)):int(min(H, y + 0.45 * sp)), int(max(0, x - 0.3 * sp)):int(min(W, x + 0.3 * sp + 1))]
        if w.size: pk = max(pk, float(w.max()))
    t = float(np.clip(0.9 * pk, HOT_V_MIN, HOT_V))
    return t, (HOT_S if t >= HOT_V else HOT_S_GRADED)


def flame_at(hot, x, y, sp):
    """להבה מעל ראש קנה: רכיב לוהט צר וגבוה בחלון x±0.3sp, מ-y−1.0sp עד y+0.3sp. מחזיר dict (lit, h, w, area, cx, top)."""
    H, W = hot.shape
    xa, xb = int(max(0, x - 0.3 * sp)), int(min(W, x + 0.3 * sp + 1))
    ya, yb = int(max(0, y - 1.3 * sp)), int(min(H, y + 0.45 * sp))
    best = dict(lit=False, h=0, w=0, area=0)
    if xb <= xa or yb <= ya: return best
    n, lab, st, cen = cv2.connectedComponentsWithStats(hot[ya:yb, xa:xb])
    for k in range(1, n):
        a, hh, ww = int(st[k, 4]), int(st[k, 3]), int(st[k, 2])
        if a > best['area']:
            best = dict(lit=False, h=hh, w=ww, area=a, cx=xa + float(cen[k][0]), top=ya + int(st[k, 1]))
    best['lit'] = bool(best['h'] >= max(LIT_H_MIN, LIT_H_REL * sp) and best['h'] >= LIT_ASPECT * max(best['w'], 1)
                       and best['area'] >= LIT_AREA_REL * sp * sp)
    return best


def stray_flames(hot, heads, sp):
    """להבות בשורת הנרות שאינן מעל אף ראש קנה (נר שמיני, נר "צף" בין הקנים)."""
    H, W = hot.shape
    xs = [x for x, _ in heads]; ys = [y for _, y in heads]
    xa, xb = int(max(0, min(xs) - 1.5 * sp)), int(min(W, max(xs) + 1.5 * sp))
    ya, yb = int(max(0, min(ys) - 1.0 * sp)), int(min(H, max(ys) + 0.3 * sp))
    n, lab, st, cen = cv2.connectedComponentsWithStats(hot[ya:yb, xa:xb])
    out = []
    for k in range(1, n):
        hh, ww, a = int(st[k, 3]), int(st[k, 2]), int(st[k, 4])
        if not (hh >= max(LIT_H_MIN, LIT_H_REL * sp) and hh >= LIT_ASPECT * ww and a >= LIT_AREA_REL * sp * sp): continue
        cx = xa + float(cen[k][0])
        if min(abs(cx - x) for x in xs) > 0.35 * sp: out.append(round(cx, 1))
    return out


def parse_expect(spec):
    if spec in (None, '', 'auto'): return None
    if spec == 'all': return '1111111'
    if spec == 'found2': return 'found2'
    s = ''.join(c for c in str(spec) if c in '01')
    if len(s) != 7: raise ValueError('expect: 7 ספרות 0/1, all או found2 – לא %r' % spec)
    return s


def adjacent_pair(pat):
    idx = [i for i, c in enumerate(pat) if c == '1']
    return len(idx) == 2 and idx[1] - idx[0] == 1


def check_img(img, expect=None, box=None):
    """img: BGR (כל גודל). box – בגודל העבודה 1280×720. מחזיר dict: found, heads, pattern, n_lit, fail, warn, summary."""
    a, _ = to_work(img)
    exp = parse_expect(expect)
    r = find_menorah(a, box)
    out = dict(found=r is not None, fail=[], warn=[], heads=[], pattern=None, n_lit=None, expect=exp)
    if r is None:
        out['summary'] = 'מנורה: לא אותרה שורת שבעה גביעים'
        if exp: out['fail'].append('מנורה צפויה (%s) ולא אותרה שורה של שבעה ראשי קנים (רמב"ם בית הבחירה ג,ז)' % exp)
        return out
    sp = r['sp']; vt, stt = hot_threshold(a, r['heads'], sp); hot = _hot(a, vt, stt)
    fl = [flame_at(hot, x, y, sp) for x, y in r['heads']]
    amax = max([f['area'] for f in fl if f['lit']] or [0])
    for f in fl:   # T-926: להבה חלשה ליד חזקה (בקליפ המדורג ליבת הנר השני קטנה פי 2) – דולקת, ונרשמת כ"חלשה"
        if not f['lit'] and amax and f['h'] >= WEAK_H_REL * sp and f['h'] >= LIT_ASPECT * max(f['w'], 1) and f['area'] >= WEAK_AREA_REL * amax:
            f['lit'] = True
        if f['lit'] and amax and f['area'] < WEAK_WARN_REL * amax: f['weak'] = True
    pat = ''.join('1' if f['lit'] else '0' for f in fl)
    out.update(heads=[(round(x, 1), round(y, 1)) for x, y in r['heads']], sp=round(sp, 1), cv=round(r['cv'], 3),
               score=round(r['score'], 2), hot_v=round(vt, 3), pattern=pat, n_lit=pat.count('1'), flames=fl, extra=r['extra'])
    if r['extra']:
        out['fail'].append('ראש קנה שמיני באותו מרווח (x=%s) – מנורה של 7 בדיוק, 3+1+3 (שמות כה,לז; רמב"ם בית הבחירה ג,ז)'
                           % ','.join(map(str, r['extra'])))
    st = stray_flames(hot, r['heads'], sp)
    out['stray'] = st
    if st: out['fail'].append('להבה שאינה על ראש קנה (x=%s) – נר נוסף על שבעה (רמב"ם בית הבחירה ג,ז)' % ','.join(map(str, st)))
    if exp == 'found2':
        if not adjacent_pair(pat):
            out['fail'].append('צפויים שני נרות סמוכים דולקים ("מצא שני נרות מזרחיים דולקין" – תמיד ו,א), נמצא %s' % pat)
    elif exp:
        if pat != exp:
            out['fail'].append('דפוס הנרות %s ולא %s כנדרש (תמיד ג,ט; רמב"ם תמידין ומוספין ג,יב)' % (pat, exp))
    elif pat.count('1') == 0:
        out['warn'].append('אף נר אינו דולק בתמונה – לבודק (תמיד ו,א: נמצאו דולקין)')
    elif pat != '1111111' and not adjacent_pair(pat):
        out['warn'].append('דפוס %s – לא שבעה ולא שניים סמוכים (אמצע ההטבה?) – לבודק' % pat)
    weak = [i + 1 for i, f in enumerate(fl) if f.get('weak')]
    if weak: out['warn'].append('נר %s (משמאל) חלש – ליבתו פחות ממחצית החזק; לוודא שאינו נבלע בהילה' % ','.join(map(str, weak)))
    out['summary'] = 'מנורה: 7 ראשי קנים, דפוס %s (%d דולקים)%s' % (pat, pat.count('1'), ', צפוי %s' % exp if exp else '')
    return out


def overlay(img, res, path):
    a, _ = to_work(img)
    o = np.clip(a * 255, 0, 255).astype(np.uint8).copy()
    for (x, y), f in zip(res.get('heads', []), res.get('flames', [])):
        c = (60, 220, 60) if f['lit'] else (160, 160, 160)
        cv2.circle(o, (int(x), int(y)), 9, c, 2)
        cv2.line(o, (int(x), int(y) - 12), (int(x), int(y - res['sp'])), c, 1)
    for x in res.get('stray', []) + res.get('extra', []):
        cv2.circle(o, (int(x), int(min(y for _, y in res['heads']))), 14, (40, 40, 255), 3)
    cv2.imwrite(path, o)
    return path


# ------------------------------------------------------------------------------------------------ T-926: הקליפ החי
def check_clip(video, t0, t1, lit=None, ignite=(), box=None, step=0.2, settle_tol=0.15):
    """דגימת פריימים בטווח [t0, t1] של הקליפ; זמן השוט = t − t0. בכל פריים יציב (LitSchedule.settled) – הדפוס שנראה
    מול הנדרש: מספר הדולקים שווה, וכל נר שאמור להיות כבוי – כבוי (לא נבלע בהילה ולא "נדלק" מעצמו). ראשי הקנים
    מאותרים מחדש בכל פריים (המצלמה נעה), בתוך box (אם ניתן) או סביב המיקום הקודם."""
    sched = L7.LitSchedule(L7.parse_lit(lit, 7) if lit else [1] * 7, [float(t) for t in ignite] if ignite else ())
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    rows_, prev = [], box
    t = t0
    while t <= t1 + 1e-6:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps)))
        ok, fr = cap.read()
        if not ok: break
        a, _ = to_work(fr)
        ts = t - t0
        need = ''.join('1' if sched.frac(i, ts) >= 0.5 else '0' for i in range(7))
        res = check_img(fr, None, prev)
        if not res['found'] and prev is not None: res = check_img(fr, None, None)
        row = dict(t=round(t, 2), ts=round(ts, 2), need=need, seen=res['pattern'], settled=sched.settled(ts, settle_tol),
                   found=res['found'], fail=list(res['fail']))
        if res['found']:
            xs = [x for x, _ in res['heads']]; ys = [y for _, y in res['heads']]; sp = res['sp']
            prev = (min(xs) - 1.2 * sp, min(ys) - 1.5 * sp, max(xs) + 1.2 * sp, max(ys) + 2.5 * sp)
            if row['settled'] and res['pattern'] != need:
                row['fail'].append('t=%.2f: נראה %s, נדרש %s (LitSchedule)' % (ts, res['pattern'], need))
        else:
            row['fail'].append('t=%.2f: המנורה לא אותרה בפריים' % ts)
        rows_.append(row)
        t += step
    cap.release()
    n_ok = sum(1 for r in rows_ if not r['fail'])
    fails = [f for r in rows_ for f in r['fail']]
    return dict(frames=len(rows_), ok=n_ok, rows=rows_, fail=fails,
                summary='קליפ: %d/%d פריימים תקינים (נדרש בתחילה %s)' % (n_ok, len(rows_), rows_[0]['need'] if rows_ else '-'))


def _box(s):
    return [float(v) for v in s.split(',')] if s else None


def main(argv):
    ap = argparse.ArgumentParser(description='ספירת שבעת נרות המנורה בתמונות GPT/Gemini ובקליפים החיים (T-927, T-926)')
    ap.add_argument('images', nargs='*')
    ap.add_argument('--expect', default=None, help="'0001100', all, found2")
    ap.add_argument('--box', default=None, help='x0,y0,x1,y1 ב-1280×720')
    ap.add_argument('--overlay', default=None, help='תיקייה לתמונות סימון')
    ap.add_argument('--clip'); ap.add_argument('--t0', type=float, default=0); ap.add_argument('--t1', type=float, default=5)
    ap.add_argument('--lit', default=None); ap.add_argument('--ignite', default='')
    ap.add_argument('--step', type=float, default=0.2)
    ap.add_argument('--json', default=None)
    A = ap.parse_args(argv)
    bad, allres = 0, {}
    if A.clip:
        r = check_clip(A.clip, A.t0, A.t1, A.lit, [t for t in A.ignite.split(',') if t.strip()], _box(A.box), A.step)
        print(('FAIL' if r['fail'] else 'PASS'), os.path.basename(A.clip), '|', r['summary'])
        for row in r['rows']:
            print('   t=%5.2f נדרש %s נראה %s %s%s' % (row['ts'], row['need'], row['seen'], '' if row['settled'] else '(בהדלקה) ',
                                                 '✗' if row['fail'] else '✓'))
        bad += bool(r['fail']); allres[A.clip] = r
    for p in A.images:
        img = cv2.imread(p)
        if img is None: print('לא נקרא:', p); bad += 1; continue
        r = check_img(img, A.expect, _box(A.box))
        bad += bool(r['fail'])
        print(('FAIL' if r['fail'] else 'PASS'), os.path.basename(p), '|', r['summary'], '|', '; '.join(r['fail'] + r['warn']) or 'תקין')
        if A.overlay and r['found']:
            os.makedirs(A.overlay, exist_ok=True)
            overlay(img, r, os.path.join(A.overlay, os.path.splitext(os.path.basename(p))[0] + '_menorah_qa.jpg'))
        r.pop('flames', None); allres[p] = r
    if A.json:
        with open(A.json, 'w', encoding='utf-8') as f: json.dump(allres, f, ensure_ascii=False, indent=1)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
