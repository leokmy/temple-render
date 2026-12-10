#!/usr/bin/env python3
# sfx_shir.py – "ודברו הלוים בשיר": שיר הלויים על הדוכן כסינתזה (T-1039, הממציא, לילה מז, 10.12.2026),
# באותו מנגנון של gate_sound / sfx_library / sfx_gever, עם החצוצרות של tools/sfx_chatzotzrot.py (T-1040).
#
# מקור (כל הלשונות אומתו מול data/texts):
#   תמיד ז,ג – "והקיש בן ארזא בצלצל, ודברו הלוים בשיר. הגיעו לפרק, תקעו, והשתחוו העם. על כל פרק, תקיעה".
#   רמב"ם תמידין ומוספין ו,ז – "הקיש זה בצלצל ותקעו אלו בחצוצרות ודברו הלוים בשיר. הגיעו לפרק תקעו... וכל התקיעות
#     שעל התמיד תשע".
#   ערכין ב,ו – "אין פוחתין משנים עשר לוים עומדים על הדוכן"; "ולא היו אומרים בנבל וכנור אלא בפה, כדי לתן תבל בנעימה".
#   ערכין ב,ה – "אין פוחתין מתשעה כנורות, ומוסיפין עד לעולם. והצלצל לבד".
#   ערכין ב,ג – "אין פוחתין משני נבלין ולא מוסיפין על ששה"; "ובשנים עשר יום בשנה החליל מכה לפני המזבח" (לא ביום חול).
#   רמב"ם כלי המקדש ג,ג – "ואין אומרין שירה אלא בפה בלא כלי שעקר השירה שהיא עבודתם בפה. ואחרים היו עומדים שם מנגנין
#     בכלי שיר"; ג,ד – "ואין פוחתין משני נבלים ולא מוסיפין על ששה... ואין פוחתין מתשעה כנורות... והצלצל אחד בלבד"; ג,ו.
#   תמיד ז,ד – השיר של כל יום (תהלים כד, מח, פב, צד, פא, צג, צב). הסרט אינו משמיע את המילים: **בלי מילים מובחנות** –
#     תנועות בלבד; הקריינות אומרת את הפסוק אם צריך. המנגינה עצמה לא נמסרה – הלחן, הסולם והגבהים הם עיצוב.
# הכרעות:
#   – "עיקר השירה בפה" (רמב"ם): הקולות גוברים על הכלים (בדיקה H8), והכלים מלווים.
#   – 12 קולות בדיוק (המינימום; "ומוסיפין עד לעולם" – אפשר יותר), 9 כנורות, 2 נבלים, צלצל אחד, ושתי חצוצרות.
#   – התקיעה בתחילת כל פרק – כהכרעת הפרויקט (sound_map_cues, T-686: רמב"ם תמידין ומוספין ו,ז; תוספות סוכה נד,א).
#   – "צוערי הלוים" (ערכין ב,ו – הקטנים, "אין עולין למנין") – לא נכללו; אינם במניין שתים עשרה.
#
# בדיקות (H1–H13; קוד יציאה 1 כשיש FAIL). כל כלי מסווג **מן הקול שלו** (classify) – לא מן התווית:
#   H1 סדר: צלצל ← תקיעה ← השיר; בכל פרק – תקיעה ואחריה השיר.
#   H2 שנים עשר לוים: ≥12 ערוצים שמסווגים "קול"; ובסכום הקולות, בצליל הסיום הארוך – ≥12 שיאים נפרדים (12 גרונות).
#   H3 ≥9 כנורות (נפרטים, גבוהים). H4 נבלים 2–6 (נפרטים, נמוכים). H5 צלצל אחד בלבד, והוא ראשון.
#   H6 בלי חליל ביום חול (ערכין ב,ג) – אין ערוץ שמסווג "חליל", ו-sfx_library.allowed.
#   H7 חצוצרות: 2–120 (ערכין ב,ה; רמב"ם ג,ד), בגוון כסף (sfx_chatzotzrot.silver_ok), תקיעה בתחילת כל פרק.
#   H8 עיקר השירה בפה: בחלונות השיר הקולות ≥ הכלים + 3 dB.
#   H9 בלי מילים מובחנות: בכל גרון – אין אפנון הברתי (≤ −6 dB), ובסכום – אין עיצורים (מעל 3 קה"ץ < 3%).
#   H10 בתוך השוט. H11 המוזיקה נבלעת ≥10 dB. H12 מחוץ לאירוע – כמו המקור. H13 בלי קטימה.
import os, sys
import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gate_sound as G
import sfx_gever as V
import sfx_chatzotzrot as C

SR = G.SR
_lowpass, _rms_db, _band_frac = G._lowpass, G._rms_db, G._band_frac

SOURCE = ('תמיד ז,ג ("והקיש בן ארזא בצלצל, ודברו הלוים בשיר. הגיעו לפרק, תקעו"); תמיד ז,ד; ערכין ב,ג; ב,ה ("אין פוחתין '
          'מתשעה כנורות... והצלצל לבד"); ב,ו ("אין פוחתין משנים עשר לוים"; "ולא היו אומרים בנבל וכנור אלא בפה"); '
          'רמב"ם כלי המקדש ג,ג–ו; רמב"ם תמידין ומוספין ו,ז')
NOTE = ('12 קולות, 9 כנורות, 2 נבלים, צלצל אחד ושתי חצוצרות – מן המקור; בלי חליל ביום חול; עיקר השירה בפה (הקולות גוברים). '
        'הלחן, הסולם, הגבהים, התנועות וההד – עיצוב (המנגינה לא נמסרה); בלי מילים מובחנות')

N_VOICES, N_KINOR, N_NEVEL = 12, 9, 2
MIDI = lambda m: 440.0 * 2 ** ((m - 69) / 12)
FINAL = 50                    # D3 – צליל הסיום (עיצוב)
PHRASES = [[50, 53, 55, 57, 57, 55, 53, 52], [50, 52, 53, 55, 55, 53, 52, 50], [53, 55, 57, 57, 58, 57, 55, 52]]  # עיצוב
CENT_STEP = 40.0 / 11                         # פיזור טבעי של מקהלה – כל גרון בגובה מעט שונה; 12 קולות = ±20 סנט (עיצוב)
cents_for = lambda nv: (np.arange(nv) - (nv - 1) / 2) * CENT_STEP


def timeline(span=9.0, prakim=3, tekia=None):
    """tziltzal – הקשה (נקודה); perek_k – (תחילה, סוף) של הפרק; tekia_k – התקיעה בתחילתו; shir_k – השירה; hold_k – צליל הסיום."""
    P = (span - 0.25) / prakim
    tk = float(np.clip(0.2 * P, 0.45, 0.8)) if tekia is None else tekia
    T = dict(tziltzal=0.0); t = 0.25
    for k in range(1, prakim + 1):
        a = t; b = t + P
        T['perek%d' % k] = (round(a, 4), round(b, 4)); T['tekia%d' % k] = (round(a, 4), round(a + tk, 4))
        s0 = a + tk + 0.12; s1 = b - 0.1
        T['shir%d' % k] = (round(s0, 4), round(s1, 4))
        hold = max(1.1, 0.38 * (s1 - s0)); T['hold%d' % k] = (round(s1 - hold, 4), round(s1, 4))
        t = b
    T['end'] = round(t, 4); T['prakim'] = prakim
    return T


def _contour(notes, a, b, hold0, n, sr=SR, glide=0.06):
    """f0 בכל דגימה בחלון השירה (0 מחוץ לו): הצלילים בשווה עד hold0, ואחר כך צליל הסיום. גלישה רכה בין צלילים."""
    f = np.zeros(n); i0, i1, ih = int(a * sr), int(b * sr), int(hold0 * sr)
    L = ih - i0; seg = L / len(notes)
    for q, m in enumerate(notes):
        f[i0 + int(q * seg):i0 + int((q + 1) * seg)] = np.log(MIDI(m))
    f[ih:i1] = np.log(MIDI(FINAL))
    k = max(3, int(glide * sr)); ker = np.hanning(k); ker /= ker.sum()
    seg_ = f[i0:i1]; sm = np.convolve(np.pad(seg_, (k, k), mode='edge'), ker, 'same')[k:-k]
    out = np.zeros(n); out[i0:i1] = np.exp(sm); return out


def _voice(f0c, env, cents, rng, vib_mask, sr=SR):
    act = f0c > 0; n = len(f0c); y = np.zeros(n)
    if not act.any(): return y
    t = np.arange(n) / sr
    vib = 1 + 0.004 * vib_mask * np.sin(2 * np.pi * (5.0 + 1.2 * rng.random()) * t + rng.random() * 6)
    f = np.where(act, f0c * 2 ** (cents / 1200) * vib, 0.0)
    ph = 2 * np.pi * np.cumsum(f) / sr + rng.random() * 6
    glott = sum(((-1) ** (k + 1)) / k * np.sin(k * ph) for k in range(1, 22))
    glott = _lowpass(glott, 2800, 2) * act
    glott += 0.012 * _lowpass(rng.standard_normal(n), 2200) * env
    idx = np.flatnonzero(act); a, b = idx[0], idx[-1] + 1
    y[a:b] = V._formant_filter(glott[a:b], V.VOWELS['o'], V.VOWELS['a'], sr=sr, hop=512)
    return y * env


def _pluck(f0, dur, tau0, rng, sr=SR, nh=10, bright=1.0):
    m = int(dur * sr); t = np.arange(m) / sr; y = np.zeros(m)
    for k in range(1, nh + 1):
        fk = k * f0 * (1 + 0.0004 * k * k)                     # מעט אי-הרמוניות של מיתר
        if fk > 12000: break
        y += (bright / k ** 1.1) * np.exp(-t * (1 + 0.55 * k) / tau0) * np.sin(2 * np.pi * fk * t + rng.random() * 6)
    y += 0.25 * _lowpass(rng.standard_normal(m), 5000) * np.exp(-t / 0.004)      # מגע האצבע/המפרט
    return y


def _cymbal(dur, rng, sr=SR):
    m = int(dur * sr); t = np.arange(m) / sr
    parts = [420, 715, 1130, 1580, 2210, 2870, 3650, 4410, 5320, 6250, 7400, 8800]   # אי-הרמוני (עיצוב)
    y = sum(np.exp(-t / (1.8 / (1 + 0.15 * i))) * np.sin(2 * np.pi * f * (1 + 0.002 * rng.standard_normal()) * t + rng.random() * 6) / (1 + 0.1 * i)
            for i, f in enumerate(parts))
    nz = signal.lfilter(*signal.butter(2, [3000 / (sr / 2), 11000 / (sr / 2)], 'band'), rng.standard_normal(m))
    return y + 1.2 * nz * np.exp(-t / 0.9)


def _flute(f0, dur, rng, sr=SR):
    """לבדיקה שלילית בלבד – חליל (אבוב של קנה): צליל רך, מעט הרמוניות, נשיפה."""
    m = int(dur * sr); t = np.arange(m) / sr; ph = 2 * np.pi * f0 * t
    y = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph) + 0.06 * _lowpass(rng.standard_normal(m), 3000)
    return y * np.clip(t / 0.12, 0, 1) * np.clip((dur - t) / 0.2, 0, 1)


def synth_stems(span=9.0, prakim=3, seed=31, n_voices=N_VOICES, n_kinor=N_KINOR, n_nevel=N_NEVEL, n_tziltzal=1,
                n_trumpets=2, chalil=False, voice_gain=1.0, tekiot=True, sr=SR):
    rng = np.random.default_rng(seed); T = timeline(span, prakim)
    n = int((T['end'] + 0.4) * sr)
    st = dict(kol=[], kinor=[], nevel=[], tziltzal=[], chatzotzra=[], chalil=[])
    f0c = np.zeros(n); env = np.zeros(n); vmask = np.zeros(n); notes_at = []
    for k in range(1, prakim + 1):
        a, b = T['shir%d' % k]; h0 = T['hold%d' % k][0]; ph = PHRASES[(k - 1) % len(PHRASES)]
        nn = int(np.clip((h0 - a) / 0.34, 2, len(ph)))                        # צליל ≥ 0.34 ש' – לחן, לא הברות
        notes = ph[:nn - 1] + ph[-1:]
        f0c += _contour(notes, a, b, h0, n, sr)
        i0, i1 = int(a * sr), int(b * sr); t_ = np.arange(i1 - i0) / sr; d = (i1 - i0) / sr
        env[i0:i1] = np.clip(t_ / 0.18, 0, 1) ** 1.4 * np.clip((d - t_) / 0.3, 0, 1) * (0.9 + 0.1 * np.sin(np.pi * t_ / d))
        vmask[i0:int(h0 * sr)] = 1.0
        seg = (h0 - a) / len(notes)
        notes_at += [(a + q * seg, m, seg) for q, m in enumerate(notes)] + [(h0, FINAL, b - h0)]
    vmask = np.convolve(vmask, np.ones(int(0.1 * sr)) / int(0.1 * sr), 'same')
    cents = cents_for(n_voices)[rng.permutation(n_voices)]
    for v in range(n_voices):
        c = cents[v]
        lag = int(rng.uniform(0, 0.05) * sr)
        st['kol'].append(voice_gain * np.roll(_voice(f0c, env, c, rng, vmask, sr), lag) / np.sqrt(n_voices) * 3.2)
    # כנורות: כל כנור פורט את צליל הלחן באוקטבה (ובחמישית) – בהטיה קטנה בזמן; עיצוב
    for kk in range(n_kinor):
        y = np.zeros(n); det = 2 ** (rng.uniform(-6, 6) / 1200)
        for (t0, m, d) in notes_at:
            for sub in ((0.0, 12), (0.5, 19)) if d > 0.6 else ((0.0, 12),):
                tt = t0 + sub[0] * d + rng.uniform(0.008, 0.04); p = _pluck(MIDI(m + sub[1]) * det, 1.4, 0.55, rng, sr)
                i = int(tt * sr); j = min(n, i + len(p)); y[i:j] += p[:j - i] * (0.8 if sub[0] else 1.0)
        st['kinor'].append(y / np.sqrt(max(n_kinor, 1)) * 2.2)
    # נבלים: נמוכים – צליל הבסיס (D2 / A2) על כל צליל שני של הלחן ובצליל הסיום; עיצוב
    for kk in range(n_nevel):
        y = np.zeros(n); det = 2 ** (rng.uniform(-4, 4) / 1200)
        for q, (t0, m, d) in enumerate(notes_at):
            if q % 2 and m != FINAL: continue
            p = _pluck(MIDI(38 + (7 if (kk % 2 and q % 4 == 2) else 0)) * det, 1.6, 0.9, rng, sr, nh=8)
            i = int((t0 + rng.uniform(0.005, 0.03)) * sr); j = min(n, i + len(p))
            y[i:] *= np.exp(-np.arange(n - i) / (0.025 * sr))                 # הנגן משתיק את המיתר לפני הפריטה הבאה
            y[i:j] += p[:j - i]
        st['nevel'].append(y / np.sqrt(max(n_nevel, 1)) * 2.8)
    for q in range(n_tziltzal):   # "והצלצל לבד" – הקשה אחת; בבקרה השלילית – יותר
        y = np.zeros(n); p = _cymbal(2.6, rng, sr); i = int((T['tziltzal'] + 0.6 * q) * sr); j = min(n, i + len(p)); y[i:j] += p[:j - i]
        st['tziltzal'].append(y * 0.12)
    if tekiot and n_trumpets:
        for k in range(1, prakim + 1):
            a, b = T['tekia%d' % k]
            stems_t, _ = C.synth_dry('T', b - a, seed=seed + k, n_tr=n_trumpets, sr=sr)
            for q, s in enumerate(stems_t):
                if len(st['chatzotzra']) <= q: st['chatzotzra'].append(np.zeros(n))
                i = int(a * sr); j = min(n, i + len(s)); st['chatzotzra'][q][i:j] += s[:j - i] * 0.16
    if chalil:    # בקרה שלילית בלבד
        y = np.zeros(n); a, b = T['shir1']; p = _flute(MIDI(74), b - a, rng, sr); i = int(a * sr); y[i:i + len(p)] += p * 0.2
        st['chalil'].append(y)
    return st, T


def mixdown(st, rt60=3.2, seed=31, jericho=True, sr=SR):
    """סטריאו: הלויים על הדוכן (מרכז, רחב), הכנורות והנבלים לצדדים, הצלצל במרכז; הד העזרה."""
    rng = np.random.default_rng(seed + 7); n = len(next(s for v in st.values() for s in v))
    dry = np.zeros((n, 2))
    for name, lst in st.items():
        for i, s in enumerate(lst):
            pan = 0.5 if name in ('tziltzal',) else (i + 0.5) / max(len(lst), 1)
            if name in ('kinor', 'nevel'): pan = 0.15 + 0.7 * pan
            dry[:, 0] += s * np.cos(pan * np.pi / 2) * 1.41; dry[:, 1] += s * np.sin(pan * np.pi / 2) * 1.41
    L = int(rt60 * 1.3 * sr); tt = np.arange(L) / sr; dec = np.exp(-6.91 * tt / rt60); out = dry * 0.7
    pad = int((rt60 + 0.3) * sr); out = np.vstack([out, np.zeros((pad, 2))]); dryp = np.vstack([dry, np.zeros((pad, 2))])
    for ch in range(2):
        nz = rng.standard_normal(L) * dec; ir = 0.55 * _lowpass(nz, 3500) + 0.45 * _lowpass(nz, 700)
        for d, g in [(0.028, 0.35), (0.057 + 0.006 * ch, 0.25), (0.094, 0.18)]: ir[int(d * sr)] += g
        ir[:int(0.012 * sr)] = 0; ir /= np.sqrt(np.sum(ir ** 2))
        out[:, ch] += 0.07 * signal.fftconvolve(dryp[:, ch], ir)[:len(dryp)]
    if jericho:   # "מיריחו היו שומעין... קול השיר" (תמיד ג,ח) – הד רחוק מעומעם (עיצוב)
        mono = dryp.mean(1)
        for d, g in [(0.9, 0.07), (1.7, 0.035)]:
            i = int(d * sr); far = _lowpass(mono, 350, 4)[:len(mono) - i]; out[i:, 0] += g * far; out[i:, 1] += g * 0.92 * far
    out /= np.max(np.abs(out)) + 1e-9
    return out.astype(np.float32)


def synth(span=9.0, prakim=3, seed=31, **kw):
    st, T = synth_stems(span, prakim, seed, **kw)
    return mixdown(st, seed=seed), T, st


# ---------- סיווג כל ערוץ מן הקול שלו ----------
def _frames_f0(x, sr=SR, win=0.06, hop=0.03, lo=60, hi=1000):
    w = int(win * sr); h = int(hop * sr); e_all = np.sqrt(np.mean(x ** 2)) + 1e-12; out = []
    for i in range(0, len(x) - w, h):
        s = x[i:i + w] - np.mean(x[i:i + w]); r = np.sqrt(np.mean(s ** 2))
        if r < 0.5 * e_all: continue
        c = signal.fftconvolve(s, s[::-1])[w - 1:]; c /= c[0] + 1e-20
        a, b = int(sr / hi), int(sr / lo); k = a + int(np.argmax(c[a:b]))
        h2 = k // 2
        if h2 > a and c[max(a, h2 - 3):h2 + 4].max() > 0.9 * c[k]: k = max(a, h2 - 3) + int(np.argmax(c[max(a, h2 - 3):h2 + 4]))
        out.append((sr / k, c[k]))
    return np.array(out) if out else np.zeros((0, 2))


def pluck_rate(x, sr=SR):
    """קצב הפריטות (לשנייה פעילה). פריטה = קפיצה של ≥4 dB בתוך 15 ms (כשהערוץ כבר נשמע, ≥ −24 dB) ואחריה דעיכה
    (≥1.5 dB בתוך 80 ms). קול אדם – עלייה רכה ואין קפיצות; חצוצרה – קפיצה בכניסה אבל הצליל מוחזק ואינו דועך."""
    k = int(0.005 * sr); wl = int(0.02 * sr); win = np.hanning(wl); win /= win.sum()
    e = np.sqrt(np.convolve(x ** 2, win, 'same')[::k])                       # חלון 20 ms – ארוך ממחזור הקול (אין אדווה)
    if e.max() <= 0: return 0.0
    db = 20 * np.log10(e / e.max() + 1e-6); active = db > -30
    n = 0; last = -99
    for i in np.flatnonzero((db[3:] - db[:-3] >= 4.0) & (db[3:] >= -24)):
        j = i + 3
        if j - last < 6: continue
        pk = db[j:j + 4].max(); tail = db[j + 4:j + 17]
        if len(tail) and tail.min() <= pk - 1.5: n += 1; last = j
    return float(n / (active.sum() * k / sr + 1e-9))


def classify(x, sr=SR):
    """'kol' / 'kinor' / 'nevel' / 'tziltzal' / 'chatzotzra' / 'chalil' / 'other' – לפי הקול בלבד."""
    if np.sqrt(np.mean(x ** 2)) < 1e-7: return 'other', {}
    act = x[np.abs(x) > 0] if np.any(x) else x
    fr = _frames_f0(x, sr); pr = pluck_rate(x, sr)
    f0 = float(np.median(fr[:, 0])) if len(fr) else 0.0; hs = float(np.median(fr[:, 1])) if len(fr) else 0.0
    cen = V.centroid(act[:min(len(act), 30 * sr)], sr); hf = _band_frac(x, 2000, 12000, sr)
    info = dict(f0=round(f0, 1), harmonic=round(hs, 2), plucks_per_s=round(pr, 2), centroid=round(cen, 0), above_2k=round(hf, 3))
    if hf >= 0.35 and cen > 2200: return 'tziltzal', info          # מתכת אי-הרמונית, רוב האנרגיה בגבוהים
    if pr >= 0.3:
        return ('nevel' if cen < 250 else 'kinor'), info                # הנבל נמוך מן הכנור
    if f0 <= 350: return 'kol', info
    if hf >= 0.15: return 'chatzotzra', info
    return 'chalil', info


def count_voices(vsum, T, sr=SR, harm=12):
    """כמה גרונות בצליל הסיום הארוך ביותר: שיאים נפרדים סביב ההרמוניה harm של צליל הסיום."""
    k = max(range(1, T['prakim'] + 1), key=lambda q: T['hold%d' % q][1] - T['hold%d' % q][0])
    a, b = T['hold%d' % k]; seg = vsum[int((a + 0.2) * sr):int((b - 0.08) * sr)]
    return C.count_sources(seg, MIDI(FINAL), sr, harm=harm, span_hz=MIDI(FINAL) * (2 ** (110 / 1200) - 1), prom_db=6.0, min_sep=1.0)


# ---------- מיקס ובדיקות ----------
def mix(music, at, shot_end=None, span=None, prakim=3, level_db=4.0, seed=31, sr=SR, ref_db=None, **kw):
    import sfx_library as L
    if span is None:
        span = 9.0 if shot_end is None else float(np.clip(shot_end - 0.4 - at, 5.4, 12.0))
    x, T, st = synth(span, prakim, seed, **kw)
    Tm = {k: v for k, v in T.items() if k != 'prakim'}
    a1, b1 = T['shir1']
    out, meta = L.mix_event(music, at, x, Tm, a1, min(2.0, b1 - a1), level_db,
                            duck=dict(duck_db=-12.0, hush_db=-16.0, hush=T['end'] - a1, back=1.6, pre=0.3), sr=sr, ref_db=ref_db)
    meta['timeline']['prakim'] = T['prakim']
    meta.update(kind='shir_halviim', span=round(span, 3), stems=st); return out, meta


def checks(music, out, meta, shot=None, day='chol', sr=SR):
    import sfx_library as L
    T = meta['timeline']; at = meta['at']; st = meta['stems']; res = {}; fails = []; P = T['prakim']
    rel = lambda v: (v[0] - at, v[1] - at)
    # סיווג כל ערוץ מן הקול שלו
    labels = {}
    for name, lst in st.items():
        for i, s in enumerate(lst):
            lab, _ = classify(s, sr); labels.setdefault(lab, 0); labels[lab] += 1
    res['classified'] = labels
    order = T['tziltzal'] <= T['tekia1'][0] < T['shir1'][0] and all(
        T['tekia%d' % k][1] <= T['shir%d' % k][0] and (k == 1 or T['shir%d' % (k - 1)][1] <= T['tekia%d' % k][0]) for k in range(1, P + 1))
    res['H1_order'] = order
    vsum = sum(st['kol']) if st['kol'] else np.zeros(10)
    Tr = {k: (rel(v) if isinstance(v, tuple) else v) for k, v in T.items() if k.startswith('hold') or k == 'prakim'}
    nv, f0s = count_voices(vsum, Tr, sr) if st['kol'] else (0, [])
    res['H2_voices'] = dict(classified=labels.get('kol', 0), throats_in_hold=nv)
    h2 = labels.get('kol', 0) >= 12 and nv >= 12
    h3 = labels.get('kinor', 0) >= 9; h4 = 2 <= labels.get('nevel', 0) <= 6
    tz = [s for s in st['tziltzal']]
    tz_first = True
    if tz:
        k = int(0.001 * sr); e = np.abs(tz[0]); i0 = int(np.argmax(e > 0.1 * e.max()))
        tz_first = i0 / sr <= T['tekia1'][0] - at + 0.02
    h5 = labels.get('tziltzal', 0) == 1 and len(st['tziltzal']) == 1 and tz_first
    ok_day, why = L.allowed('chalil', day) if labels.get('chalil') else (True, '')
    h6 = labels.get('chalil', 0) == 0 or ok_day
    res['H6_no_chalil'] = dict(chalil=labels.get('chalil', 0), why=why)
    sil = []
    for s in st['chatzotzra']:
        a, b = rel(T['tekia1']); sil.append(C.silver_ok(s[int((a + 0.12) * sr):int((b - 0.05) * sr)], sr)[0])
    starts = all(np.sqrt(np.mean(sum(st['chatzotzra'])[int(rel(T['tekia%d' % k])[0] * sr):int(rel(T['tekia%d' % k])[1] * sr)] ** 2)) > 1e-4
                 for k in range(1, P + 1)) if st['chatzotzra'] else False
    h7 = 2 <= labels.get('chatzotzra', 0) <= 120 and all(sil) and starts
    res['H7_trumpets'] = dict(count=labels.get('chatzotzra', 0), silver=sil, tekia_each_perek=starts)
    inst = sum(s for nm in ('kinor', 'nevel', 'chalil') for s in st[nm]) if any(st[nm] for nm in ('kinor', 'nevel', 'chalil')) else np.zeros_like(vsum)
    vv = []; ii = []
    for k in range(1, P + 1):
        a, b = rel(T['shir%d' % k]); vv.append(vsum[int(a * sr):int(b * sr)]); ii.append(inst[int(a * sr):int(b * sr)])
    dv = _rms_db(np.concatenate(vv)) - _rms_db(np.concatenate(ii))
    res['H8_voice_over_instruments_db'] = round(dv, 1); h8 = dv >= 3.0
    kl = max(range(1, P + 1), key=lambda q: T['shir%d' % q][1] - T['shir%d' % q][0]); a, b = rel(T['shir%d' % kl])
    # כל גרון בנפרד: מילים נהגות בפי כל זמר; הפעימות בין 12 גרונות (מקהלה) אינן הברות ואינן נמדדות כאן
    mr = max(V.mod_ratio_db(v[int(a * sr):int(b * sr)]) for v in st['kol']) if st['kol'] else 0.0; cons = _band_frac(np.concatenate(vv), 3000, 12000, sr)
    res['H9_no_words'] = dict(mod_3_8_vs_0_2_db=round(mr, 1), above_3k=round(cons, 4)); h9 = mr <= -6 and cons < 0.03
    in_shot, diff, pk = L._common(music, out, meta, shot, 'tekia1', T['end'], sr)
    if shot: in_shot = in_shot and shot[0] <= T['tziltzal']
    res['H10_in_shot'] = in_shot; res['H11_duck_db'] = L._gain_db(meta['gain'], T['shir1'][0], T['end'] - 0.3, sr)
    res['H12_outside_diff'] = diff; res['H13_peak_dbfs'] = pk
    for name, ok in [('H1 סדר: צלצל ← תקיעה ← שיר, בכל פרק תקיעה', order), ('H2 שנים עשר לוים (≥12 קולות, ≥12 גרונות בצליל הסיום)', h2),
                     ('H3 ≥9 כנורות', h3), ('H4 נבלים 2–6', h4), ('H5 צלצל אחד בלבד, ראשון', h5), ('H6 בלי חליל ביום חול', h6),
                     ('H7 חצוצרות 2–120 בגוון כסף, תקיעה בכל פרק', h7), ('H8 עיקר השירה בפה (קולות ≥ כלים + 3 dB)', h8),
                     ('H9 בלי מילים מובחנות', h9), ('H10 הקול בתוך השוט', in_shot), ('H11 המוזיקה נבלעת ≥10 dB', res['H11_duck_db'] <= -10),
                     ('H12 מחוץ לאירוע – כמו המקור', diff <= 1e-4), ('H13 בלי קטימה', pk <= -0.9)]:
        if not ok: fails.append(name)
    res['fails'] = fails; return res


if __name__ == '__main__':
    import argparse, json
    ap = argparse.ArgumentParser(); ap.add_argument('--wav', required=True); ap.add_argument('--span', type=float, default=9.0)
    ap.add_argument('--prakim', type=int, default=3)
    A = ap.parse_args()
    from scipy.io import wavfile
    x, T, _ = synth(A.span, A.prakim); wavfile.write(A.wav, SR, (x * 0.9).astype(np.float32)); print(json.dumps(T))
