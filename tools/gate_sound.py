#!/usr/bin/env python3
# gate_sound.py – "קול שער הגדול שנפתח" (T-952, הממציא, לילה מד, 10.12.2026).
#
# מקור: תמיד ג,ז – "הגיע לשער הגדול, העביר את הנגר ואת הפותחות ופתחו. לא היה שוחט השוחט עד ששומע קול שער הגדול שנפתח";
#        תמיד ג,ח – "מיריחו היו שומעין קול שער הגדול שנפתח" (שניהם אומתו מול data/texts/Mishnah_Tamid.json).
#        השער הגדול – שער ההיכל (ברטנורא תמיד ג,ז), עשרים אמה על עשר (מידות ד,א; רמב"ם בית הבחירה ד,ז; M130–M131),
#        והדלתות הפנימיות נפתחות לתוך הבית (מידות ד,א).
#
# הקול מסונתז כולו ב-numpy/scipy (סינתזה מודלית: מהודים מנוסים בעירור "החלקה-הידבקות"), בלי שום קובץ קול חיצוני.
# הסדר לפי לשון המשנה: (1) הנגר נגרר ממקומו – חריקת מתכת ונקישה כבדה; (2) הפותחות – שתי נקישות מנעול;
# (3) שתי כנפות הדלת הענקיות נעות על ציריהן – גניחה נמוכה של עץ כבד; (4) הדלתות נחות – הלם עמוק,
# ואחריו הד ארוך של אולם אבן והד רחוק ומעומעם ("מיריחו היו שומעין" – עיצוב: הקול מתגלגל החוצה).
# העיצוב (גובה הצליל, משכים, החומר) – הנחת עיצוב, לא טענה הלכתית; הסדר והמשמעות – מן המשנה.
#
# המיקס: המוזיקה נבלעת (ducking) לפני הנגר, ואחרי ההלם – "שקט" (hush): המוזיקה נשארת כמעט דוממת בזמן שההד גווע,
# כמו ההמתנה של השוחט לקול (השחיטה עצמה אינה מוצגת), ורק אחר כך חוזרת בהדרגה.
#
# שימוש:
#   python3 -I tools/gate_sound.py --video in.mp4 --out out.mp4 [--at 41.6 --shot_end 46.6 | --ref_img K60.png]
#          [--report r.json] [--panel panel.png] [--wav gate.wav]
# בדיקות (קוד יציאה 1 כשיש FAIL):
#   G1 סדר המשנה בזמן: נגר < נקישת הנגר < פותחות < גניחת הדלתות < הלם.
#   G2 אופי: בחלון הנגר והפותחות – מתכת (1–5 קה"ץ) גוברת על החלון של ההלם; בגניחה – רוב האנרגיה מתחת ל-250 הרץ, ובהלם – מתחת
#      ל-400 הרץ (T-1009: מוד ההלם ב-251 הרץ יושב על הגבול הישן, והבדיקה נכשלה באקראי בזרעים ובמשכים מסוימים).
#   G3 הקול בתוך השוט: תחילת הנגר אחרי תחילת השוט, וההלם לפני סופו.
#   G4 המוזיקה נבלעת לפחות 12 dB מן הנגר עד ההלם.
#   G5 שקט אחרי ההלם: בחלון ה-hush המוזיקה לפחות 20 dB מתחת למקור.
#   G6 מחוץ לחלון האירוע הקול זהה למקור (הפרש ≤ 1e-4).
#   G7 אין קטימה: שיא המיקס ≤ −0.9 dBFS.
#   T-1009 (לילה מו) – שני זוגות דלתות (pairs=2, ברירת מחדל; מידות ד,א "שתים בפנים ושתים בחוץ"; רמב"ם בית הבחירה ד,ו–ז;
#   ברטנורא מידות ד,ב; data/decision_t992.md): הפותח פותח קודם את הפנימיות ("לתוך הבית") – הלם ראשון עמום (lowpass 180 הרץ,
#   −8 dB, בלי הד יריחו) – הולך כחמש אמות בעובי הפתח (פער 2–3 ש') ופותח את החיצונות ("לתוך הפתח") – גניחה קצרה והלם שני,
#   "קול שער הגדול" שהשוחט ממתין לו. G1 החדש: נגר < פותחות < גניחה < הלם1 < גניחה2 < הלם2.
#   G8 פער 2–3 ש', הלם2 ≥ הלם1 + 6 dB (הספק ההלם פחות הזנב שלפניו), הלם1 עמום (מעל 250 הרץ < 5%) ונשמע (≥3 dB מעל הגניחה שלפניו).
#   pairs=1 – כמו T-952.
import os, sys, json, argparse, subprocess, tempfile
import numpy as np
from scipy import signal

SR = 48000
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # sfx_library (T-993)


# ---------- סינתזה ----------
def _resonate(x, freqs, decays, gains, sr=SR):
    """בנק מהודים דו-קוטביים (סינתזה מודלית). decays – זמן דעיכה ל-1/e בשניות."""
    y = np.zeros_like(x)
    for f, d, g in zip(freqs, decays, gains):
        r = np.exp(-1.0 / (d * sr)); w = 2 * np.pi * f / sr
        b = [(1 - r * r) * np.sin(w)]; a = [1.0, -2 * r * np.cos(w), r * r]
        y += g * signal.lfilter(b, a, x)
    return y


def _stick_slip(n, rate0, rate1, rng, jitter=0.25, sr=SR):
    """רכבת הלמים של החלקה-הידבקות: קצב משתנה rate0→rate1 (הרץ), עם רעד; עוצמת כל הלם אקראית."""
    x = np.zeros(n); t = 0.0
    while True:
        frac = t * sr / max(n, 1)
        rate = rate0 + (rate1 - rate0) * frac
        t += (1.0 / rate) * (1 + jitter * (rng.random() - 0.5) * 2)
        i = int(t * sr)
        if i >= n: break
        x[i] = 0.4 + 0.6 * rng.random()
    return x


def _env(n, a=0.05, r=0.1, sr=SR):
    e = np.ones(n); na = max(1, int(a * sr)); nr = max(1, int(r * sr))
    e[:na] = np.linspace(0, 1, na) ** 2; e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def _lowpass(x, fc, order=2, sr=SR):
    b, a = signal.butter(order, fc / (sr / 2), 'low'); return signal.lfilter(b, a, x)


def split_span(span, pairs=2):
    """T-1009: span = מתחילת הנגר עד ההלם האחרון. בשני זוגות – (span1, gap): span1 עד ההלם הראשון (הזוג הפנימי),
    gap – ההליכה של כחמש אמות בעובי הפתח עד הזוג החיצוני (2–3 ש', decision_t992)."""
    if pairs == 1: return span, 0.0
    gap = float(np.clip(0.42 * span, 2.0, 3.0)); return span - gap, gap


def timeline(span=4.6, pairs=1):
    """זמני האירועים (שניות מתחילת הרמז). span = מתחילת הנגר עד ההלם (האחרון). היחסים קבועים – סדר המשנה.
    pairs=2 (T-1009; מידות ד,א–ב; רמב"ם בית הבחירה ד,ו–ז; data/decision_t992.md): הנגר והפותחות, גניחת הזוג הפנימי וההלם
    הראשון (boom1, עמום); אחריו פער 2–3 ש', גניחה קצרה של הזוג החיצוני (delatot2) וההלם השני – boom, "קול שער הגדול"."""
    s1, gap = split_span(span, pairs)
    k = s1 / 4.6
    T = dict(nagar=(0.0, 0.95 * k), nagar_clunk=0.95 * k, potchot=(1.25 * k, 1.47 * k), delatot=(1.70 * k, 4.6 * k), boom=4.6 * k)
    if pairs == 2:
        g2 = min(1.2, 0.5 * gap)
        T.update(boom1=s1, delatot2=(span - g2, span), boom=span)
    return T


BOOM1_DB = -8.0      # T-1009: ההלם הפנימי – עמום, 8 dB מתחת להלם החיצוני, בלי הד יריחו
BOOM1_LP = 180.0     # הרץ
INNER_DB = -9.0      # גניחת הזוג הפנימי ורעם הרצפה שלו – בתוך ההיכל (עיצוב)


def synth(span=4.6, seed=7, rt60=4.2, jericho=True, pairs=1, sr=SR):
    """מחזיר (stereo float32 [n,2], timeline). אורך: span + הד ~ rt60. pairs=2 – שני זוגות דלתות (T-1009)."""
    rng = np.random.default_rng(seed); T = timeline(span, pairs)
    n = int((span + rt60 + 1.5) * sr); dry = np.zeros(n); outer = np.zeros(n)

    def put(sig, t0, buf=None):
        buf = dry if buf is None else buf
        i = int(t0 * sr); j = min(n, i + len(sig)); buf[i:j] += sig[:j - i]

    # (1) הנגר – מוט כבד נגרר בתוך טבעותיו: החלקה-הידבקות מהירה דרך מהודי מתכת, עוצמה עולה
    a, b = T['nagar']; m = int((b - a) * sr)
    ex = _stick_slip(m, 38, 64, rng) + 0.02 * rng.standard_normal(m)
    bar = _resonate(ex, [410, 1130, 2210, 3480, 4720], [0.12, 0.09, 0.06, 0.04, 0.03], [1.0, 0.8, 0.55, 0.35, 0.2])
    bar += 0.6 * _resonate(ex, [118, 196], [0.18, 0.12], [1, 0.7])          # גוף העץ שהנגר חוצה
    put(bar * _env(m, 0.25, 0.05) * np.linspace(0.6, 1.0, m) * 70.0, a)   # ≈ −26 dB מול ההלם (נמדד)
    # נקישת הנגר כשהוא יוצא ומונח
    m = int(1.2 * sr); imp = np.zeros(m); imp[0] = 1; imp[int(0.012 * sr)] = 0.5
    clunk = _resonate(imp, [96, 180, 342, 655, 1280, 2410], [0.5, 0.35, 0.22, 0.12, 0.07, 0.04], [1.2, 1.0, 0.8, 0.6, 0.4, 0.25])
    clunk += 0.3 * _lowpass(rng.standard_normal(m) * np.exp(-np.arange(m) / (0.03 * sr)), 900)
    put(clunk * 3.0, T['nagar_clunk'])
    # (2) הפותחות – שתי נקישות מנעול חדות
    for k, t in enumerate(T['potchot']):
        m = int(0.4 * sr); imp = np.zeros(m); imp[0] = 1; imp[int(0.004 * sr)] = -0.6
        click = _resonate(imp, [1850, 2930, 4100, 610], [0.06, 0.04, 0.03, 0.09], [1, 0.8, 0.5, 0.6])
        put(click * (2.6 if k == 0 else 3.0), t)
    # (3) הדלתות – שתי כנפות של עשר אמות על ציריהן: גניחה נמוכה (קצב החלקה 9–18 הרץ) דרך מהודי עץ כבד, ורעם רצפה
    a, b = T['delatot']
    gin = 1.0
    if pairs == 2:   # T-1009: הזוג הפנימי – בתוך ההיכל, שקט יותר, והכנפות נבלמות רגע לפני ההלם, כדי שההלם העמום יישמע
        b -= 0.35; gin = 10 ** (INNER_DB / 20)
    m = int((b - a) * sr); t_ = np.arange(m) / sr
    for side, (r0, r1, det) in enumerate([(16, 9, 1.0), (13, 11, 1.07)]):      # שתי כנפות, מעט שונות
        ex = _stick_slip(m, r0, r1, rng, jitter=0.35) + 0.015 * rng.standard_normal(m)
        groan = _resonate(ex, [62 * det, 93 * det, 141 * det, 205 * det, 318 * det, 470 * det],
                          [0.4, 0.33, 0.25, 0.18, 0.12, 0.08], [1.3, 1.1, 0.9, 0.6, 0.35, 0.2])
        groan *= 0.55 + 0.45 * np.sin(np.pi * t_ / (b - a)) ** 0.7               # תאוצה ובלימה
        put(groan * _env(m, 0.35, 0.25) * 0.9 * gin, a + 0.06 * side)
    rumble = _lowpass(rng.standard_normal(m), 110, 4) * _env(m, 0.6, 0.4)
    put(rumble * 0.8 * gin, a)
    # (4) ההלם – הכנפות נחות: מודים נמוכים ארוכים ותת-קול
    m = int(3.5 * sr); imp = np.zeros(m); imp[0] = 1; imp[int(0.035 * sr)] = 0.8         # שתי כנפות כמעט יחד
    boom = _resonate(imp, [34, 51, 77, 109, 163, 251], [2.0, 1.6, 1.1, 0.8, 0.5, 0.3], [2.2, 1.8, 1.3, 0.9, 0.5, 0.3])
    boom += 0.5 * _lowpass(rng.standard_normal(m) * np.exp(-np.arange(m) / (0.06 * sr)), 400)
    if pairs == 1:
        put(boom * 5.0, T['boom'])
    else:
        # הזוג הפנימי נח – הלם עמום (lowpass, −8 dB); נשמע בתוך ההיכל ואינו יוצא "מיריחו"
        put(_lowpass(boom, BOOM1_LP, 4) * 5.0 * 10 ** (BOOM1_DB / 20), T['boom1'])
        # (5) הזוג החיצוני: גניחה קצרה – הכנפות נפתחות לתוך הפתח (מידות ד,א) – וההלם החיצוני, "קול שער הגדול"
        a, b = T['delatot2']; m2 = int((b - a - 0.18) * sr)      # הכנפות נעצרות רגע לפני ההלם (בלי צלצול עץ בתוך ההלם)
        for side, (r0, r1, det) in enumerate([(18, 10, 1.04), (15, 12, 1.1)]):
            ex = _stick_slip(m2, r0, r1, rng, jitter=0.35) + 0.015 * rng.standard_normal(m2)
            groan = _resonate(ex, [66 * det, 99 * det, 150 * det, 218 * det, 330 * det],
                              [0.38, 0.3, 0.22, 0.16, 0.1], [1.3, 1.1, 0.9, 0.55, 0.3])
            put(groan * _env(m2, 0.2, 0.15) * 0.9, a + 0.05 * side, outer)
        put(_lowpass(rng.standard_normal(m2), 110, 4) * _env(m2, 0.3, 0.12) * 0.8, a, outer)   # רעם הרצפה, כבזוג הפנימי
        put(boom * 5.0, T['boom'], outer)

    # הד אולם אבן: תגובת דחף סינתטית סטריאו (רעש בדעיכה מעריכית, מתכהה עם הזמן) + החזרות מוקדמות
    L = int(rt60 * 1.3 * sr); tt = np.arange(L) / sr; dec = np.exp(-6.91 * tt / rt60)
    wet = np.zeros((n, 2))
    for ch in range(2):
        nz = rng.standard_normal(L) * dec
        ir = 0.6 * _lowpass(nz, 2500) + 0.4 * _lowpass(nz, 600)
        for d, g in [(0.023, 0.5), (0.041, 0.35), (0.067 + 0.006 * ch, 0.3), (0.089, 0.22)]:
            ir[int(d * sr)] += g
        ir[:int(0.01 * sr)] = 0; ir /= np.sqrt(np.sum(ir ** 2))
        wet[:, ch] = signal.fftconvolve(dry + outer, ir)[:n]
    out = np.stack([dry + outer, dry + outer], 1) * 0.7 + wet * 0.55
    if jericho:   # הקול מתגלגל החוצה: שני הדים רחוקים מעומעמים (עיצוב). בשני זוגות – רק הזוג החיצוני
        src = dry if pairs == 1 else outer
        for d, g in [(0.85, 0.16), (1.65, 0.08)]:
            i = int(d * sr); far = _lowpass(src, 260, 4)[:n - i]
            out[i:, 0] += g * far; out[i:, 1] += g * 0.9 * far
    out /= np.max(np.abs(out)) + 1e-9
    return out.astype(np.float32), T


# ---------- מיקום השוט ----------
def _gray_small(img, w=64, h=36):
    from PIL import Image
    a = np.asarray(img.convert('L').resize((w, h), Image.BILINEAR), float)
    a -= a.mean(); return a / (np.linalg.norm(a) + 1e-9)


def locate(video, ref_img, fps=5):
    """מאתר את חלון השוט בסרטון לפי דמיון לתמונת המקור (מתאם גווני אפור 64×36). מחזיר (start, end, peak)."""
    from PIL import Image
    w, h = 64, 36
    raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', video, '-vf', f'fps={fps},scale={w}:{h},format=gray',
                          '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(float)
    F -= F.mean((1, 2), keepdims=True); F /= np.linalg.norm(F.reshape(len(F), -1), axis=1)[:, None, None] + 1e-9
    R = _gray_small(Image.open(ref_img), w, h)
    c = (F * R).sum((1, 2)); k = int(np.argmax(c)); thr = max(0.45, 0.6 * c[k])
    i = k
    while i > 0 and c[i - 1] >= thr: i -= 1
    j = k
    while j < len(c) - 1 and c[j + 1] >= thr: j += 1
    return i / fps, (j + 1) / fps, float(c[k])


# ---------- קול ----------
def read_audio(path, sr=SR):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', path, '-vn', '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def _smooth_ramp(n):
    return 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, max(n, 1)))


def duck_env(n, t_in, t_boom, duck_db=-15.0, hush_db=-26.0, hush=1.6, back=1.8, pre=0.45, sr=SR):
    """מעטפת עוצמת המוזיקה: 1 ← duck (עד הנגר) ← hush (מן ההלם) ← חזרה הדרגתית."""
    g = np.ones(n); d = 10 ** (duck_db / 20); q = 10 ** (hush_db / 20)
    i0, i1 = int((t_in - pre) * sr), int(t_in * sr)
    b0 = int((t_boom - 0.15) * sr); b1 = int(t_boom * sr); h1 = int((t_boom + hush) * sr); r1 = int((t_boom + hush + back) * sr)
    seg = lambda a, b: slice(max(a, 0), min(b, n))
    def ramp(a, b, v0, v1):
        s = seg(a, b)
        if s.stop > s.start:
            r = _smooth_ramp(b - a)[s.start - a: s.stop - a]; g[s] = v0 + (v1 - v0) * r
    ramp(i0, i1, 1.0, d); g[seg(i1, b0)] = d; ramp(b0, b1, d, q); g[seg(b1, h1)] = q; ramp(h1, r1, q, 1.0)
    return g, dict(duck_from=round(t_in - pre, 3), hush=(round(t_boom, 3), round(t_boom + hush, 3)), back_by=round(t_boom + hush + back, 3))


def _band_frac(x, lo, hi, sr=SR):
    if len(x) < 64: return 0.0
    f, P = signal.welch(x, sr, nperseg=min(8192, len(x)))
    tot = P.sum() + 1e-20; return float(P[(f >= lo) & (f < hi)].sum() / tot)


def _rms_db(x):
    return float(20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-12))


SPAN_RANGE = {1: (3.2, 4.6), 2: (4.6, 7.2)}    # pairs=2: span1 ≥ 2.6 ופער 2–3 ש'


def mix(music, at, shot_end=None, span=None, gate_db=4.0, seed=7, pairs=2, sr=SR, ref_db=None, **duck):
    """music [n,2]; at – תחילת הנגר (שניות). span – אם None: נקבע כך שההלם (האחרון) 0.55 ש' לפני shot_end
    (pairs=1: בין 3.2 ל-4.6; pairs=2 – ברירת המחדל, T-1009: בין 4.6 ל-7.2)."""
    lo, hi = SPAN_RANGE[pairs]
    if span is None:
        span = hi if shot_end is None else float(np.clip(shot_end - 0.55 - at, lo, hi))
    gate, T = synth(span, seed=seed, pairs=pairs, sr=sr)
    n = len(music); t_boom = at + T['boom']
    g, info = duck_env(n, at, t_boom, sr=sr, **duck)
    # עוצמת השער: רמת ה-RMS של 400 ms החזקים בהלם = רמת המוזיקה המקורית בסביבה + gate_db
    a0 = max(0, int((at - 3) * sr)); ref = _rms_db(music[a0:int(at * sr)]) if int(at * sr) > a0 else -20
    if ref_db is not None: ref = float(ref_db)   # T-1034: רמת ייחוס מן הפסקול שלפני כל קולות האירוע
    bi = int(T['boom'] * sr); peak_rms = _rms_db(gate[bi:bi + int(0.4 * sr)])
    gate = gate * 10 ** ((ref + gate_db - peak_rms) / 20)
    out = music * g[:, None]
    i = int(at * sr); j = min(n, i + len(gate)); out[i:j] += gate[:j - i]
    pk = np.max(np.abs(out))
    lim = 10 ** (-1.0 / 20)
    if pk > lim:   # מגביל רך: מקטין רק את קטע האירוע (מחוץ לו – כמו המקור)
        seg = out[i:j]; seg *= lim / pk; out[i:j] = seg
    abs_T = {k: (tuple(round(at + x, 3) for x in v) if isinstance(v, tuple) else round(at + v, 3)) for k, v in T.items()}
    return out.astype(np.float32), dict(at=round(at, 3), span=round(span, 3), pairs=pairs, timeline=abs_T, duck=info, music_ref_db=round(ref, 1),
                                        gate_len=round(len(gate) / sr, 2), event_end=float(np.ceil(j / sr * 1000) / 1000), gain=g, gate=gate)


def checks(music, out, meta, shot=None, sr=SR):
    T = meta['timeline']; fails = []; res = {}
    seq = [T['nagar'][0], T['nagar_clunk'], T['potchot'][0], T['potchot'][1], T['delatot'][0], T['boom']]
    two = meta.get('pairs', 1) == 2
    if two:   # T-1009: נגר < פותחות < גניחה < הלם1 < גניחה2 < הלם2
        seq = seq[:-1] + [T['boom1'], T['delatot2'][0], T['boom']]
    res['G1_order'] = all(a < b for a, b in zip(seq, seq[1:]))
    gate = meta['gate'][:, 0]; at = meta['at']
    w = lambda a, b: gate[int((a - at) * sr): int((b - at) * sr)]
    g8 = True
    if two:   # G8 שני זוגות: פער 2–3 ש', ההלם החיצוני חזק מן הפנימי ב-≥6 dB, הפנימי עמום (מעט מעל 250 הרץ)
        gap = T['boom'] - T['boom1']
        def thud(t):   # עוצמת ההלם עצמו: הספק 400 ms מן ההלם פחות ההספק שלפניו (זנב הגניחה וההד) – dB
            p = np.mean(np.square(w(t, t + 0.4))) - np.mean(np.square(w(t - 0.35, t - 0.05)))
            return float(10 * np.log10(max(p, 1e-24)))
        b1 = thud(T['boom1']); b2 = thud(T['boom'])
        hi1 = _band_frac(w(T['boom1'], T['boom1'] + 0.6), 250, 5000)
        res['G8_two_pairs'] = dict(gap=round(gap, 2), boom1_db=round(b1, 1), boom2_db=round(b2, 1), boom2_over_boom1=round(b2 - b1, 1),
                                   boom1_hf=round(hi1, 4))
        aud1 = _rms_db(w(T['boom1'], T['boom1'] + 0.4)) - _rms_db(w(T['boom1'] - 0.35, T['boom1'] - 0.05))
        res['G8_two_pairs']['boom1_over_tail'] = round(aud1, 1)
        g8 = 2.0 - 1e-6 <= gap <= 3.0 + 1e-6 and b2 - b1 >= 6 and hi1 < 0.05 and aud1 >= 3
    metal = _band_frac(w(T['nagar'][0], T['potchot'][1] + 0.1), 1000, 5000)
    metal_boom = _band_frac(w(T['boom'], T['boom'] + 1.0), 1000, 5000)
    low_boom = _band_frac(w(T['boom'], T['boom'] + 1.0), 20, 400)   # T-1009: עד 400 הרץ – למוד ההלם ב-251 הרץ (על הגבול) ולרעש ההלם
    low_doors = _band_frac(w(T['delatot'][0] + 0.3, T['delatot'][1] - 0.1), 20, 250)
    res['G2_character'] = dict(metal_nagar=round(metal, 3), metal_boom=round(metal_boom, 3), low_boom=round(low_boom, 3), low_doors=round(low_doors, 3))
    g2 = metal > 2 * metal_boom and low_boom > 0.5 and low_doors > 0.5
    if shot:
        g3 = shot[0] <= T['nagar'][0] and T['boom'] <= shot[1]
        res['G3_in_shot'] = dict(shot=[round(shot[0], 2), round(shot[1], 2)], ok=g3)
    else: g3 = True
    g = meta['gain']
    seg_duck = g[int(T['nagar'][0] * sr): int((T['boom'] - 0.2) * sr)]
    duck_db = 20 * np.log10(seg_duck.max() + 1e-12) if len(seg_duck) else 0
    h0, h1 = meta['duck']['hush']; seg_h = g[int(h0 * sr): int(h1 * sr)]
    hush_db = 20 * np.log10(seg_h.max() + 1e-12) if len(seg_h) else 0
    res['G4_duck_db'] = round(float(duck_db), 1); res['G5_hush_db'] = round(float(hush_db), 1)
    pre = int((meta['duck']['duck_from'] - 0.01) * sr); post = int(round(max(meta['duck']['back_by'], meta['event_end']) * sr))
    diff = max(float(np.max(np.abs(out[:max(pre, 0)] - music[:max(pre, 0)]))) if pre > 0 else 0.0,
               float(np.max(np.abs(out[post:] - music[post:]))) if post < len(out) else 0.0)
    res['G6_outside_diff'] = diff
    i, j = int(meta['at'] * sr), int(meta['event_end'] * sr)      # קטימה שהאירוע הוסיף (מחוץ לו – המקור כמות שהוא)
    pk = 20 * np.log10(np.max(np.abs(out[i:j])) + 1e-12); res['G7_peak_dbfs'] = round(float(pk), 2)
    for name, ok in [('G1 סדר: נגר ← פותחות ← דלתות ← הלם', res['G1_order']), ('G2 אופי: מתכת בנגר, נמוך בהלם ובדלתות', g2),
                     ('G3 הקול בתוך השוט', g3), ('G4 המוזיקה נבלעת ≥12 dB', duck_db <= -12), ('G5 שקט אחרי ההלם ≥20 dB', hush_db <= -20),
                     ('G6 מחוץ לאירוע – כמו המקור', diff <= 1e-4), ('G7 בלי קטימה בחלון האירוע', pk <= -0.9),
                     ('G8 שני זוגות: פער 2–3 ש\', הלם2 ≥ הלם1 + 6 dB, הלם1 עמום ונשמע', g8)]:
        if not ok: fails.append(name)
    res['fails'] = fails; return res


def panel(out_png, music, out, meta, t0, t1, sr=SR):
    """לוח הדגמה 1280×200: מעטפת המוזיקה המקורית (אפור) מול המיקס (זהב), סימוני האירועים."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1280, 200; im = Image.new('RGB', (W, H), (14, 12, 10)); d = ImageDraw.Draw(im)
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    except Exception: font = ImageFont.load_default()
    from PIL import features
    heb = (lambda s: s) if features.check('raqm') else (lambda s: s[::-1])   # בלי raqm – היפוך פשוט
    i0, i1 = int(t0 * sr), int(t1 * sr); bins = W
    def env(x):
        x = np.abs(x[i0:i1].mean(1)); k = max(1, len(x) // bins)
        return np.array([x[i * k:(i + 1) * k].max() if len(x[i * k:(i + 1) * k]) else 0 for i in range(bins)])
    em, eo = env(music), env(out); s = max(em.max(), eo.max()) + 1e-9
    d.text((W - 70, 30), heb('מקור'), font=font, fill=(150, 150, 150)); d.text((W - 90, 118), heb('עם השער'), font=font, fill=(214, 168, 72))
    for x in range(W):   # שני נתיבים: המקור למעלה, המיקס למטה
        h = int(38 * em[x] / s); d.line([(x, 70 - h), (x, 70 + h)], fill=(110, 110, 110))
        h = int(38 * eo[x] / s); d.line([(x, 155 - h), (x, 155 + h)], fill=(214, 168, 72))
    X = lambda t: int((t - t0) / (t1 - t0) * W)
    T = meta['timeline']
    marks = [('הנגר', T['nagar'][0]), ('הפותחות', T['potchot'][0]), ('הדלתות', T['delatot'][0])]
    if 'boom1' in T: marks += [('הפנימיות', T['boom1']), ('החיצונות', T['delatot2'][0])]
    for k, (lab, t) in enumerate(marks + [('ונפתח', T['boom']), ('שקט', meta['duck']['hush'][0] + 0.3)]):
        x = X(t); y = 2 + 16 * (k % 2); d.line([(x, y + 14), (x, H - 4)], fill=(240, 230, 210))
        d.text((x + 3, y), heb(lab), font=font, fill=(240, 230, 210))
    im.save(out_png)


def apply_to_video(video, out, at, shot_end=None, report=None, panel_png=None, wav=None, shot=None, kbps=128, pairs=2, ref_db=None):
    music = read_audio(video)
    mixed, meta = mix(music, at, shot_end=shot_end, pairs=pairs, ref_db=ref_db)
    res = checks(music, mixed, meta, shot=shot)
    tmp = tempfile.mkdtemp(prefix='gate_')
    raw = os.path.join(tmp, 'mix.f32')
    mixed.tofile(raw)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', video, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', f'{kbps}k', '-shortest', '-movflags', '+faststart', out],
                   check=True)
    if wav:
        from scipy.io import wavfile
        wavfile.write(wav, SR, (meta['gate'] * 0.9 / (np.max(np.abs(meta['gate'])) + 1e-9)).astype(np.float32))
    if panel_png:
        panel(panel_png, music, mixed, meta, max(0, at - 3), min(len(music) / SR, meta['duck']['back_by'] + 2))
    rep = {k: v for k, v in meta.items() if k not in ('gain', 'gate')}; rep.update(checks=res, video=video, out=out,
           source='תמיד ג,ז ("העביר את הנגר ואת הפותחות ופתחו. לא היה שוחט השוחט עד ששומע קול שער הגדול שנפתח"); תמיד ג,ח; מידות ד,א; ברטנורא תמיד ג,ז'
                  + ('; שני זוגות (T-1009): מידות ד,א–ב; רמב"ם בית הבחירה ד,ו–ז; ברטנורא מידות ד,ב; data/decision_t992.md' if pairs == 2 else ''),
           design='גובה הצליל, החומר, המשכים וההד – עיצוב (סינתזה מודלית), בלי קובץ קול חיצוני')
    if report: json.dump(rep, open(report, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return rep


SFX = {'gate_gadol': 'קול שער הגדול שנפתח (תמיד ג,ז–ח)'}


def apply_sfx(video, shots, spans, xfade=1.0, lead=0.35, report_dir=None, day='chol'):
    """T-952 → T-993: לכל שוט עם "sfx" – מוסיף את הקול במקומו (הקובץ מוחלף; התמונה מועתקת בלי קידוד).
    הספרייה המלאה ב-tools/sfx_library.py: gate_gadol (כאן), mochni, magrefa; שופר וחליל נחסמים ביום חול (ערכין ב,ג; תמיד ז,ג).
    spans[k] = (תחילת השוט כולל המעבר הנכנס, משך). מחזיר רשימת דוחות; FAIL בבדיקות – הקובץ נשאר בלי השינוי ונרשם."""
    import sfx_library
    return sfx_library.apply_sfx(video, shots, spans, xfade=xfade, lead=lead, report_dir=report_dir, day=day)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--at', type=float, help='תחילת הנגר (שניות); אחרת לפי --ref_img'); ap.add_argument('--shot_end', type=float)
    ap.add_argument('--ref_img', help='תמונת השוט (K60) לאיתור החלון בסרטון'); ap.add_argument('--lead', type=float, default=0.35)
    ap.add_argument('--report'); ap.add_argument('--panel'); ap.add_argument('--wav')
    ap.add_argument('--pairs', type=int, choices=(1, 2), default=2, help='T-1009: שני זוגות דלתות (ברירת מחדל) או זוג אחד')
    A = ap.parse_args()
    shot = None
    if A.at is None:
        if not A.ref_img: raise SystemExit('צריך --at או --ref_img')
        s0, s1, pk = locate(A.video, A.ref_img); shot = (s0, s1)
        print('השוט אותר: %.2f–%.2f (מתאם %.2f)' % (s0, s1, pk), flush=True)
        at, end = s0 + A.lead, s1
    else:
        at, end = A.at, A.shot_end
        if A.shot_end: shot = (A.at - A.lead, A.shot_end)
    rep = apply_to_video(A.video, A.out, at, shot_end=end, report=A.report, panel_png=A.panel, wav=A.wav, shot=shot, pairs=A.pairs)
    c = rep['checks']
    print(json.dumps({k: c[k] for k in c}, ensure_ascii=False))
    print('FAIL' if c['fails'] else 'PASS', rep['out'])
    sys.exit(1 if c['fails'] else 0)


if __name__ == '__main__':
    main()
