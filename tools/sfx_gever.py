#!/usr/bin/env python3
# sfx_gever.py – "קריאת הגבר": קול גביני הכרוז (T-1020, הממציא, לילה מו, 10.12.2026), באותו מנגנון של gate_sound / sfx_library.
#
# מקור (כל הלשונות אומתו מול data/texts):
#   תמיד א,ב – "פעמים שהוא בא מקריאת הגבר, או סמוך לו מלפניו או מלאחריו"; יומא א,ח – "בכל יום תורמין את המזבח בקריאת הגבר".
#   יומא כ,ב – "מאי קריאת הגבר? רב אמר: קרא גברא. רבי שילא אמר: קרא תרנגולא"; "תניא כותיה דרב: גביני כרוז מהו אומר:
#     עמדו כהנים לעבודתכם, ולוים לדוכנכם, וישראל למעמדכם. והיה קולו נשמע בשלש פרסאות".
#   תמיד ג,ח – "מיריחו היו שומעין קול גביני כרוז".
#   פיה"מ לרמב"ם תמיד ג,ח – "וגביני כרוז היה מכריז קודם עלות השחר... ולזה רמז בפרק ראשון שאמר קריאת הגבר כמו שנתבאר
#     בגמרת יומא" – הרמב"ם מפרש כרב: קריאת הגבר = קול הכרוז. ברטנורא תמיד ג,ח: "כהן ששמו גביני, שהיה מכריז בכל בקר".
# הכרעה: קול אדם אחד (כרב וכרמב"ם), בלי תרנגול. הדעה האחרת (ר' שילא – "קרא תרנגולא") – הערה בדוח בלבד.
#
# העיצוב: שלוש קריאות ארוכות – כנגד שלושת חלקי ההכרזה (כהנים / לוים / ישראל, יומא כ,ב) – אבל **בלי מילים מובחנות**:
#   קול גברי אחד (f0 ‎≈ 150–190 הרץ), תנועות בלבד (o→a), בלי עיצורים, רחוק (מסנן גבוהים, הד אבן, הד יריחו רחוק).
#   הסרט אינו "משמיע" את נוסח ההכרזה: הקריינות אומרת אותו אם צריך. גובה הצליל, המשכים והתנועות – עיצוב.
#
# בדיקות (K1–K9; קוד יציאה 1 כשיש FAIL):
#   K1 סדר: נשימה < קריאה1 < קריאה2 < קריאה3, ופער שקט בין הקריאות (≥5 dB מתחת לקריאה – שלוש קריאות נפרדות).
#   K2 קול אדם אחד: בכל קריאה f0 יחיד (אוטוקורלציה) בתחום 90–260 הרץ, והקול הרמוני (שיא אוטוקורלציה ≥ 0.5).
#   K3 לא תרנגול: מרכז הכובד הספקטרלי < 1200 הרץ ואנרגיה 2–6 קה"ץ < 8% (קריאת תרנגול: f0 ‎≈ 400–1000 ועיקרה 1–4 קה"ץ).
#   K4 בלי מילים מובחנות: מעטפת הקריאה אינה הברתית – אנרגיית האפנון 3–8 הרץ נמוכה ב-≥6 dB מ-0.3–2 הרץ,
#      ואין עיצורים (אנרגיה מעל 3 קה"ץ < 3%).
#   K5 רחוק: יחס הד/ישיר – 0.4 ש' אחרי סוף הקריאה האחרונה הרמה עדיין בתוך 24 dB (הד גדול), ו"מיריחו" – הד רחוק מעומעם.
#   K6 בתוך השוט. K7 המוזיקה נבלעת ≥8 dB בזמן הקריאות. K8 מחוץ לאירוע – כמו המקור. K9 בלי קטימה (≤ −0.9 dBFS).
import os, sys
import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gate_sound as G

SR = G.SR
_lowpass, _rms_db, _band_frac = G._lowpass, G._rms_db, G._band_frac

SOURCE = ('תמיד א,ב ("פעמים שהוא בא מקריאת הגבר"); יומא א,ח; יומא כ,ב ("רב אמר: קרא גברא... גביני כרוז מהו אומר: עמדו כהנים לעבודתכם, '
          'ולוים לדוכנכם, וישראל למעמדכם. והיה קולו נשמע בשלש פרסאות"); תמיד ג,ח ("מיריחו היו שומעין קול גביני כרוז"); '
          'פיה"מ לרמב"ם תמיד ג,ח (קריאת הגבר = גביני הכרוז); ברטנורא תמיד ג,ח')
NOTE = ('הכרעה כרב וכרמב"ם – קול אדם (הכרוז), בלי תרנגול; הדעה האחרת – ר\' שילא ("קרא תרנגולא", יומא כ,ב), הערה בלבד. '
        'שלוש קריאות כנגד שלושת חלקי ההכרזה, בלי מילים מובחנות (תנועות בלבד); גובה הקול, המשכים וההד – עיצוב')


def gever_timeline(span=4.2):
    """שלוש קריאות. span – מתחילת הנשימה עד סוף הקריאה השלישית (2.4–4.2)."""
    k = span / 4.2
    return dict(neshima=(0.0, 0.22 * k), kria=[(0.25 * k, 1.35 * k), (1.8 * k, 2.8 * k), (3.25 * k, 4.2 * k)], end=4.2 * k)


# תנועות (F1, F2, F3, F4) – קול גברי; o → a (פתיחה), בלי עיצורים
VOWELS = {'o': (480, 860, 2450, 3300), 'a': (720, 1150, 2500, 3400), 'e': (520, 1700, 2500, 3400)}


def _formant_filter(src, f_from, f_to, bw=(80, 100, 140, 180), gains=(1.0, 0.6, 0.25, 0.12), sr=SR, hop=256):
    """מסנן פורמנטים משתנה בזמן (מעבר ליניארי בין שתי תנועות), בקטעים קצרים עם מצב רציף."""
    n = len(src); y = np.zeros(n)
    for fi in range(4):
        zi = None; out = np.zeros(n)
        for i in range(0, n, hop):
            fr = i / max(n - 1, 1); f = f_from[fi] + (f_to[fi] - f_from[fi]) * fr
            r = np.exp(-np.pi * bw[fi] / sr); w = 2 * np.pi * f / sr
            b = [1 - r]; a = [1.0, -2 * r * np.cos(w), r * r]
            if zi is None: zi = np.zeros(2)
            out[i:i + hop], zi = signal.lfilter(b, a, src[i:i + hop], zi=zi)
        y += gains[fi] * out
    return y


def _voice_phrase(dur, f0, rng, vowel=('o', 'a'), sr=SR):
    """קריאה אחת: עלייה מהירה, צליל ארוך (ויברטו קל), נפילה בסוף – מקור גרוני (מסור מסונן) דרך פורמנטים."""
    m = int(dur * sr); t = np.arange(m) / sr
    contour = f0 * (0.86 + 0.14 * np.clip(t / 0.18, 0, 1)) * (1 - 0.12 * np.clip((t - (dur - 0.3)) / 0.3, 0, 1) ** 1.5)
    contour *= 1 + 0.012 * np.sin(2 * np.pi * 5.2 * t + rng.random() * 6) + 0.004 * rng.standard_normal(m).cumsum() / np.sqrt(m)
    ph = 2 * np.pi * np.cumsum(contour) / sr
    glott = sum(((-1) ** (k + 1)) / k * np.sin(k * ph) for k in range(1, 26))      # מסור – מקור גרוני
    glott = _lowpass(glott, 3000, 2)                                               # מדרון ספקטרלי של קול קורא
    glott += 0.02 * _lowpass(rng.standard_normal(m), 2500) * (1 + np.sin(ph))     # נשיפה קלה
    y = _formant_filter(glott, VOWELS[vowel[0]], VOWELS[vowel[1]], sr=sr)
    env = np.clip(t / 0.12, 0, 1) ** 1.5 * np.clip((dur - t) / 0.35, 0, 1) ** 1.2
    env *= 1 + 0.08 * np.exp(-((t - 0.35) / 0.2) ** 2)                            # דחיפה קלה בתחילת הקריאה
    return y * env


def synth(span=4.2, seed=19, rt60=3.0, jericho=True, distance_lp=2300.0, sr=SR):
    rng = np.random.default_rng(seed); T = gever_timeline(span)
    n = int((span + rt60 + 1.5) * sr); dry = np.zeros(n)

    def put(sig, t0, g=1.0):
        i = int(t0 * sr); j = min(n, i + len(sig)); dry[i:j] += g * sig[:j - i]

    # נשימה לפני הקריאה – רעש רך ונמוך
    a, b = T['neshima']; m = int((b - a) * sr)
    put(_lowpass(rng.standard_normal(m), 900) * G._env(m, 0.5 * (b - a), 0.05) * 0.02, a)
    f0s = (168.0, 176.0, 160.0)                                                     # שלוש קריאות, מעט שונות
    vw = (('o', 'a'), ('e', 'a'), ('o', 'o'))
    for (a, b), f0, v in zip(T['kria'], f0s, vw):
        p = _voice_phrase(b - a, f0, rng, v, sr)
        put(p / (np.max(np.abs(p)) + 1e-9), a)
    # מרחק: הגבוהים נבלעים באוויר (מסנן נמוכים), הד העזרה ואבן הבניין
    dry = _lowpass(dry, distance_lp, 2)
    L = int(rt60 * 1.3 * sr); tt = np.arange(L) / sr; dec = np.exp(-6.91 * tt / rt60)
    wet = np.zeros((n, 2))
    for ch in range(2):
        nz = rng.standard_normal(L) * dec
        ir = 0.5 * _lowpass(nz, 1800) + 0.5 * _lowpass(nz, 500)
        for d, g in [(0.034, 0.4), (0.071 + 0.009 * ch, 0.3), (0.12, 0.22)]:
            ir[int(d * sr)] += g
        ir[:int(0.02 * sr)] = 0; ir /= np.sqrt(np.sum(ir ** 2))
        wet[:, ch] = signal.fftconvolve(dry, ir)[:n]
    out = np.stack([dry, dry], 1) * 0.45 + wet * 0.09                              # רחוק: הרבה הד ביחס לישיר (ה-IR מנורמל לאנרגיה)
    if jericho:   # "קולו נשמע בשלש פרסאות" / "מיריחו היו שומעין" – הד רחוק מעומעם (עיצוב)
        for d, g in [(0.7, 0.1), (1.4, 0.05)]:
            i = int(d * sr); far = _lowpass(dry, 400, 4)[:n - i]
            out[i:, 0] += g * far; out[i:, 1] += g * 0.92 * far
    out /= np.max(np.abs(out)) + 1e-9
    return out.astype(np.float32), T


# ---------- ניתוח ----------
def f0_autocorr(x, sr=SR, lo=70, hi=1200):
    """(f0, חוזק השיא המנורמל) – אוטוקורלציה על חלון אמצעי."""
    x = x - x.mean(); m = len(x)
    if m < sr // 20: return 0.0, 0.0
    c = signal.fftconvolve(x, x[::-1])[m - 1:]; c /= c[0] + 1e-20
    a, b = int(sr / hi), int(sr / lo); k = a + int(np.argmax(c[a:b]))
    # העדפת תקופה קצרה יותר אם שיא בחצייה כמעט שווה (שגיאת אוקטבה)
    h = k // 2
    if h > a and c[h - 3:h + 4].max() > 0.9 * c[k]: k = h - 3 + int(np.argmax(c[h - 3:h + 4]))
    return float(sr / k), float(c[k])


def centroid(x, sr=SR):
    f, P = signal.welch(x, sr, nperseg=min(4096, len(x))); return float((f * P).sum() / (P.sum() + 1e-20))


def mod_ratio_db(x, sr=SR):
    """אפנון הברתי: הספק מעטפת 3–8 הרץ מול 0.3–2 הרץ (dB). דיבור ברור – גבוה; קריאה ממושכת בלי מילים – נמוך."""
    e = np.abs(signal.hilbert(_lowpass(x, 2500)))
    k = sr // 100; e = e[:len(e) // k * k].reshape(-1, k).mean(1)                 # מעטפת ב-100 הרץ
    e = e - e.mean()
    if len(e) < 64: return 0.0
    f, P = signal.welch(e, 100, nperseg=min(256, len(e)))
    hi = P[(f >= 3) & (f <= 8)].sum(); lo = P[(f >= 0.3) & (f <= 2)].sum()
    return float(10 * np.log10((hi + 1e-20) / (lo + 1e-20)))


# ---------- מיקס ובדיקות ----------
def mix(music, at, shot_end=None, span=None, seed=19, level_db=2.0, sr=SR, ref_db=None):
    import sfx_library as L
    if span is None:
        span = 4.2 if shot_end is None else float(np.clip(shot_end - 0.45 - at, 2.4, 4.2))
    x, T = synth(span, seed=seed, sr=sr)
    Tm = dict(neshima=T['neshima'], kria1=T['kria'][0], kria2=T['kria'][1], kria3=T['kria'][2])
    # רמה: RMS הקריאה הראשונה = מוזיקה + level_db (קול רחוק אבל ברור – "נשמע בשלש פרסאות")
    out, meta = L.mix_event(music, at, x, Tm, T['kria'][0][0], T['kria'][0][1] - T['kria'][0][0], level_db,
                            duck=dict(duck_db=-10.0, hush_db=-12.0, hush=T['end'] - T['kria'][0][0], back=1.4, pre=0.35), sr=sr, ref_db=ref_db)
    meta.update(kind='kriat_hagever', span=round(span, 3)); return out, meta


def checks(music, out, meta, shot=None, sr=SR):
    import sfx_library as L
    T = meta['timeline']; at = meta['at']; x = meta['sfx'][:, 0]; res = {}; fails = []
    ks = [T['kria1'], T['kria2'], T['kria3']]
    w = lambda a, b: x[max(0, int((a - at) * sr)): int((b - at) * sr)]
    order = T['neshima'][0] < ks[0][0] and all(p[1] < q[0] for p, q in zip(ks, ks[1:]))
    gaps = [round(_rms_db(w(p[1] + 0.05, q[0] - 0.02)) - _rms_db(w(*p)), 1) for p, q in zip(ks, ks[1:])]
    res['K1_order'] = dict(order=order, gap_db=gaps); k1 = order and all(g <= -5 for g in gaps)
    f0 = []; st = []
    for a, b in ks:
        mid = w(a + 0.25 * (b - a), b - 0.25 * (b - a)); f, s = f0_autocorr(mid); f0.append(round(f, 1)); st.append(round(s, 2))
    res['K2_voice'] = dict(f0=f0, strength=st); k2 = all(90 <= f <= 260 for f in f0) and all(s >= 0.5 for s in st)
    allk = np.concatenate([w(*p) for p in ks])
    cen = centroid(allk); hf = _band_frac(allk, 2000, 6000)
    res['K3_not_rooster'] = dict(centroid=round(cen, 1), band_2_6k=round(hf, 4)); k3 = cen < 1200 and hf < 0.08
    mr = mod_ratio_db(w(ks[0][0], ks[-1][1])); cons = _band_frac(allk, 3000, 12000)
    res['K4_no_words'] = dict(mod_3_8_vs_0_2_db=round(mr, 1), above_3k=round(cons, 4)); k4 = mr <= -6 and cons < 0.03
    e3 = ks[-1][1]; tail = _rms_db(w(e3 + 0.4, e3 + 0.6)) - _rms_db(w(e3 - 0.6, e3 - 0.2))
    res['K5_far_tail_db'] = round(tail, 1); k5 = tail >= -24
    in_shot, diff, pk = L._common(music, out, meta, shot, 'neshima', e3, sr)
    res['K6_in_shot'] = in_shot; res['K7_duck_db'] = L._gain_db(meta['gain'], ks[0][0], e3, sr)
    res['K8_outside_diff'] = diff; res['K9_peak_dbfs'] = pk
    for name, ok in [('K1 סדר: נשימה ← שלוש קריאות נפרדות', k1), ('K2 קול אדם אחד (f0 90–260, הרמוני)', k2),
                     ('K3 לא תרנגול (מרכז < 1200 הרץ, 2–6 קה"ץ < 8%)', k3), ('K4 בלי מילים מובחנות (אין אפנון הברתי, אין עיצורים)', k4),
                     ('K5 רחוק – הד גדול אחרי הקריאה', k5), ('K6 הקול בתוך השוט', in_shot), ('K7 המוזיקה נבלעת ≥8 dB', res['K7_duck_db'] <= -8),
                     ('K8 מחוץ לאירוע – כמו המקור', diff <= 1e-4), ('K9 בלי קטימה', pk <= -0.9)]:
        if not ok: fails.append(name)
    res['fails'] = fails; return res


if __name__ == '__main__':
    import argparse, json
    ap = argparse.ArgumentParser(); ap.add_argument('--wav', required=True); ap.add_argument('--span', type=float, default=4.2)
    A = ap.parse_args()
    from scipy.io import wavfile
    x, T = synth(A.span); wavfile.write(A.wav, SR, (x * 0.9).astype(np.float32)); print(json.dumps(T))
