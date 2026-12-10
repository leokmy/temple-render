#!/usr/bin/env python3
# sfx_chatzotzrot.py – "שתי חצוצרות של כסף" (T-1040, הממציא, לילה מז, 10.12.2026), באותו מנגנון של gate_sound / sfx_library.
#
# מקור (כל הלשונות אומתו מול data/texts):
#   במדבר י,ב – "עשה לך שתי חצוצרת כסף מקשה תעשה אתם"; במדבר י,י – "וביום שמחתכם... ותקעתם בחצצרת על עלתיכם".
#   תמיד ז,ג – "ושני כהנים עומדים על שלחן החלבים ושתי חצוצרות של כסף בידם, תקעו והריעו ותקעו... הגיעו לפרק, תקעו,
#     והשתחוו העם. על כל פרק, תקיעה. ועל כל תקיעה, השתחויה".
#   ערכין ב,ה – "אין פוחתין משתי חצוצרות, ומוסיפין עד לעולם"; רמב"ם כלי המקדש ג,ד ("ולא מוסיפין על עשרים ומאה").
#   רמב"ם כלי המקדש ג,ה – "החצוצרה היתה נעשית מן עשת של כסף... משאר מיני מתכות פסולה".
#   סוכה ה,ה – "שלש לפתיחת שערים, ותשע לתמיד של שחר"; רמב"ם כלי המקדש ז,ה; רמב"ם תמידין ומוספין ו,ו–ז
#     ("וכל התקיעות שעל התמיד תשע").
#   שופר – לא בחול: ראש השנה ג,ג ("שופר מאריך וחצוצרות מקצרות, שמצות היום בשופר") – השופר במקדש בראש השנה ובתעניות
#     (ג,ג–ד); בתמיד של חול – חצוצרות בלבד (sfx_library.INSTRUMENT_DAYS, jericho_check J3).
# הכרעה: שני כלים (לא אחד ולא יותר – "שני כהנים... ושתי חצוצרות"), אותו צליל בקירוב (שתי חצוצרות כאחת; הסטייה הקטנה
#   ביניהן – עיצוב: שני כלים בעבודת יד אינם מכוונים בדיוק, ונשמעת פעימה), תבנית תקיעה–תרועה–תקיעה.
# עיצוב (אין תיאור במקור): גובה הצליל (≈ 440 הרץ – כלי כסף צר וקצר), גוון "נחושתי" (הרמוניות רבות, בהירות שעולה עם העוצמה),
#   התרועה – תשעה צלילים קצרים ("שלש יבבות" × 3, לשון ר"ה ד,ט בשופר – הושאל כאן כעיצוב בלבד); אורך התקיעה ≥ אורך התרועה
#   (ר"ה ד,ט: "שיעור תקיעה כשלש תרועות" – נאמר בשופר; כאן – עיצוב שאינו סותר אף פירוש).
#
# בדיקות (C1–C9; קוד יציאה 1 כשיש FAIL):
#   C1 סדר: תקיעה < תרועה < תקיעה (בתבנית TRT), ופער שקט קצר בין החלקים.
#   C2 התקיעה רציפה (אין בה שבירה), התרועה שבורה – לפחות 6 פעימות נפרדות בחלון התרועה.
#   C3 שתי חצוצרות: בחלון התקיעה – שני שיאים ליד f0 בהפרש 1–8 הרץ (שני כלים), לא אחד ולא שלושה.
#   C4 כסף ולא שופר: f0 יציב (סטיית התקיעה ≤ 0.8%), בהיר (≥ 15% מעל 2 קה"ץ), הרמוני (אוטוקורלציה ≥ 0.8).
#      שופר סינתטי (גלישה, עמום, נשיפתי) נכשל – בקרה שלילית בבדיקות.
#   C5 אורך: כל תקיעה ≥ התרועה × 0.9.
#   C6 בתוך השוט. C7 המוזיקה נבלעת ≥ 8 dB. C8 מחוץ לאירוע – כמו המקור. C9 בלי קטימה (≤ −0.9 dBFS).
import os, sys
import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gate_sound as G

SR = G.SR
_lowpass, _rms_db, _band_frac = G._lowpass, G._rms_db, G._band_frac

SOURCE = ('תמיד ז,ג ("ושתי חצוצרות של כסף בידם, תקעו והריעו ותקעו"; "על כל פרק, תקיעה"); במדבר י,ב; י,י; ערכין ב,ה '
          '("אין פוחתין משתי חצוצרות"); רמב"ם כלי המקדש ג,ד–ה (מעשת של כסף); סוכה ה,ה ("ותשע לתמיד של שחר"); '
          'רמב"ם כלי המקדש ז,ה; רמב"ם תמידין ומוספין ו,ו–ז')
NOTE = ('שני כלים בגוון כסף, בלי שופר (ראש השנה ג,ג – השופר ביום מצוותו בלבד); גובה הצליל, הגוון, תשעת צלילי התרועה '
        'והסטייה בין שני הכלים – עיצוב')

F0 = 440.0          # עיצוב
DETUNE = 3.6        # הרץ – פעימה בין שני הכלים (עיצוב)


def timeline(pattern='TRT', tekia=0.9, terua=None, gap=0.14):
    """פריסה יחסית. pattern: 'TRT' (תקיעה תרועה תקיעה) או 'T' (תקיעה אחת – "על כל פרק, תקיעה")."""
    terua = tekia if terua is None else terua
    T = {}; t = 0.0; nt = 0
    for ch in pattern:
        if ch == 'T':
            nt += 1; T['tekia%d' % nt] = (round(t, 4), round(t + tekia, 4)); t += tekia + gap
        elif ch == 'R':
            T['terua'] = (round(t, 4), round(t + terua, 4)); t += terua + gap
    T['end'] = round(t - gap, 4)
    return T


def _brass(dur, f0, amp_env, rng, sr=SR, scoop=0.05, nh=28):
    """צליל כלי נשיפה ממתכת: הרמוניות רבות, בהירות שעולה עם העוצמה, "גלישה" קצרה מלמטה בכניסה."""
    m = int(dur * sr); t = np.arange(m) / sr
    contour = f0 * (1 - 0.035 * np.exp(-t / scoop))                                   # בלי ויברטו – כלי חצוצרה
    ph = 2 * np.pi * np.cumsum(contour) / sr + rng.random() * 6
    e = amp_env[:m]
    y = np.zeros(m)
    for k in range(1, nh + 1):
        if k * f0 > 16000: break
        tilt = (k ** -0.75) * np.clip(e, 0, 1) ** (0.08 * (k - 1))     # בהירות עולה עם העוצמה (כלי נחושת/כסף)
        y += tilt * np.sin(k * ph + 0.3 * k)
    y += 0.01 * _lowpass(rng.standard_normal(m), 6000) * e            # רחש נשיפה קל
    return y * e


def _env_note(m, a=0.035, r=0.06, sr=SR):
    t = np.arange(m) / sr; dur = m / sr
    return np.clip(t / a, 0, 1) ** 1.3 * np.clip((dur - t) / r, 0, 1)


def synth_dry(pattern='TRT', tekia=0.9, terua=None, seed=23, n_tr=2, sr=SR):
    """(stems[n_tr], T) – כל חצוצרה בנפרד, יבש."""
    rng = np.random.default_rng(seed); T = timeline(pattern, tekia, terua)
    n = int((T['end'] + 0.3) * sr); stems = []
    for i in range(n_tr):
        f0 = F0 + DETUNE * (i - (n_tr - 1) / 2)
        y = np.zeros(n); lag = 0.012 * i                                    # שני כהנים – כניסה כמעט יחד
        for k, v in T.items():
            if k == 'end': continue
            a, b = v
            if k.startswith('tekia'):
                m = int((b - a) * sr); e = _env_note(m) * (0.85 + 0.15 * np.clip(np.arange(m) / (0.3 * sr), 0, 1))
                s = _brass(b - a, f0, e, rng, sr)
                i0 = int((a + lag) * sr); j = min(n, i0 + m); y[i0:j] += s[:j - i0]
            else:   # תרועה: תשעה צלילים קצרים (עיצוב), בשלוש קבוצות של שלושה
                L = b - a; nb = 9; slot = L / nb; dn = slot * 0.62
                for q in range(nb):
                    m = int(dn * sr); e = _env_note(m, a=0.015, r=0.025)
                    s = _brass(dn, f0, e * (0.92 if q % 3 else 1.0), rng, sr, scoop=0.02)
                    i0 = int((a + q * slot + lag) * sr); j = min(n, i0 + m); y[i0:j] += s[:j - i0]
        stems.append(y)
    return stems, T


def synth(pattern='TRT', tekia=0.9, terua=None, seed=23, rt60=2.4, jericho=False, sr=SR):
    """סטריאו רטוב: שני הכלים – אחד מימין ואחד משמאל (תמיד ז,ג: "אחד מימינו ואחד משמאלו" של בן ארזא)."""
    stems, T = synth_dry(pattern, tekia, terua, seed, sr=sr)
    rng = np.random.default_rng(seed + 1)
    n = len(stems[0]) + int((rt60 + 0.5) * sr)
    dry = np.zeros((n, 2)); dry[:len(stems[0]), 0] = stems[0] * 0.8 + stems[1] * 0.45; dry[:len(stems[0]), 1] = stems[1] * 0.8 + stems[0] * 0.45
    L = int(rt60 * 1.3 * sr); tt = np.arange(L) / sr; dec = np.exp(-6.91 * tt / rt60); out = dry * 0.75
    for ch in range(2):
        nz = rng.standard_normal(L) * dec; ir = 0.6 * _lowpass(nz, 4000) + 0.4 * _lowpass(nz, 900)
        ir[:int(0.015 * sr)] = 0; ir /= np.sqrt(np.sum(ir ** 2))
        out[:, ch] += 0.06 * signal.fftconvolve(dry[:, ch], ir)[:n]
    out /= np.max(np.abs(out)) + 1e-9
    return out.astype(np.float32), T, stems


# ---------- בקרה שלילית: שופר סינתטי ----------
def synth_shofar(dur=1.2, seed=3, sr=SR):
    rng = np.random.default_rng(seed); m = int(dur * sr); t = np.arange(m) / sr
    f = 300 * (1 + 0.09 * np.clip(t / 0.5, 0, 1)) * (1 + 0.012 * np.sin(2 * np.pi * 3 * t))     # גלישה ורעד – קרן
    ph = 2 * np.pi * np.cumsum(f) / sr
    y = sum(np.sin(k * ph) / k ** 1.8 for k in range(1, 8))
    y = _lowpass(y, 1400, 2) + 0.12 * _lowpass(rng.standard_normal(m), 3000)
    return y * _env_note(m, 0.12, 0.2)


# ---------- ניתוח ----------
def f0_track(x, sr=SR, win=0.06, hop=0.02, lo=200, hi=900):
    out = []
    w = int(win * sr); h = int(hop * sr)
    for i in range(0, len(x) - w, h):
        s = x[i:i + w] - np.mean(x[i:i + w])
        if np.sqrt(np.mean(s ** 2)) < 1e-4: continue
        c = signal.fftconvolve(s, s[::-1])[w - 1:]; c /= c[0] + 1e-20
        a, b = int(sr / hi), int(sr / lo); k = a + int(np.argmax(c[a:b]))
        if 1 <= k < len(c) - 1:   # ריבוע לשיפור
            y0, y1, y2 = c[k - 1], c[k], c[k + 1]; d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2 + 1e-20); k = k + d
        out.append(sr / k)
    return np.array(out)


def autocorr_strength(x, sr=SR, lo=200, hi=900):
    x = x - x.mean(); m = len(x)
    c = signal.fftconvolve(x, x[::-1])[m - 1:]; c /= c[0] + 1e-20
    a, b = int(sr / hi), int(sr / lo); return float(c[a + int(np.argmax(c[a:b]))])


def count_pulses(x, sr=SR, thr_db=-12.0):
    """פעימות נפרדות: מעטפת 5 ms, מעל סף יחסי לשיא; פעימה = קטע רציף מעל הסף."""
    k = int(0.005 * sr); e = np.sqrt(np.mean(x[:len(x) // k * k].reshape(-1, k) ** 2, 1))
    db = 20 * np.log10(e + 1e-12); on = db > db.max() + thr_db
    return int(np.sum(on[1:] & ~on[:-1]) + (1 if len(on) and on[0] else 0))


def count_sources(x, f_ref, sr=SR, harm=3, span_hz=14.0, prom_db=8.0, min_sep=1.2):
    """כמה כלים מנגנים יחד: שיאים נפרדים סביב ההרמוניה harm של f_ref (חלון האן, ריפוד אפסים)."""
    m = len(x); N = 1 << int(np.ceil(np.log2(m * 8)))
    X = np.abs(np.fft.rfft((x - x.mean()) * np.hanning(m), N)); f = np.fft.rfftfreq(N, 1 / sr)
    c = harm * f_ref; sel = (f > c - span_hz * harm / 2) & (f < c + span_hz * harm / 2)
    dB = 20 * np.log10(X[sel] + 1e-12); df = f[1] - f[0]
    pk, _ = signal.find_peaks(dB, prominence=prom_db, distance=max(1, int(min_sep / df)))
    pk = [p for p in pk if dB[p] >= dB.max() - 20]
    return len(pk), sorted(round(float(f[sel][p] / harm), 2) for p in pk)


def character(x, sr=SR):
    """(f0_dev, bright, harmonic) של צליל ממושך."""
    tr = f0_track(x, sr)
    dev = float(np.std(tr) / (np.mean(tr) + 1e-9)) if len(tr) > 3 else 1.0
    return dev, _band_frac(x, 2000, 12000, sr), autocorr_strength(x, sr)


def silver_ok(x, sr=SR):
    dev, br, hs = character(x, sr)
    return dev <= 0.008 and br >= 0.15 and hs >= 0.8, dict(f0_dev=round(dev, 4), bright=round(br, 3), harmonic=round(hs, 3))


# ---------- מיקס ובדיקות ----------
def mix(music, at, shot_end=None, pattern='TRT', tekia=None, level_db=4.0, seed=23, sr=SR, ref_db=None):
    import sfx_library as L
    if tekia is None:
        k = len(pattern) if pattern != 'TRT' else 3
        tekia = 0.9 if shot_end is None else float(np.clip((shot_end - 0.45 - at - 0.14 * (k - 1)) / k, 0.45, 0.9))
    x, T, stems = synth(pattern, tekia, seed=seed, sr=sr)
    Tm = {k: v for k, v in T.items() if k != 'end'}
    out, meta = L.mix_event(music, at, x, Tm, T['tekia1'][0], T['tekia1'][1] - T['tekia1'][0], level_db,
                            duck=dict(duck_db=-10.0, hush_db=-12.0, hush=T['end'], back=1.2, pre=0.3), sr=sr, ref_db=ref_db)
    meta['timeline']['end'] = round(at + T['end'], 3)
    meta.update(kind='chatzotzrot', pattern=pattern, tekia_len=round(tekia, 3), stems=stems); return out, meta


def checks(music, out, meta, shot=None, sr=SR):
    import sfx_library as L
    T = meta['timeline']; at = meta['at']; res = {}; fails = []
    st = meta['stems']; dry = st[0] + st[1]
    w = lambda y, a, b: y[max(0, int((a - at) * sr)): int((b - at) * sr)]
    teks = sorted([k for k in T if k.startswith('tekia')]); parts = [T[k] for k in teks] + ([T['terua']] if 'terua' in T else [])
    parts.sort()
    order = all(p[1] < q[0] for p, q in zip(parts, parts[1:]))
    if meta['pattern'] == 'TRT': order = order and T['tekia1'][1] < T['terua'][0] and T['terua'][1] < T['tekia2'][0]
    res['C1_order'] = order
    tek_pulses = [count_pulses(w(dry, T[k][0] + 0.02, T[k][1] - 0.02)) for k in teks]
    ter_pulses = count_pulses(w(dry, T['terua'][0], T['terua'][1] + 0.02)) if 'terua' in T else None
    res['C2_pulses'] = dict(tekiot=tek_pulses, terua=ter_pulses)
    c2 = all(p == 1 for p in tek_pulses) and (ter_pulses is None or ter_pulses >= 6)
    k1 = T['tekia1']; mid = w(dry, k1[0] + 0.15, k1[1] - 0.05)
    nsrc, fpk = count_sources(mid, F0)
    res['C3_two_trumpets'] = dict(count=nsrc, f0s=fpk); c3 = nsrc == 2 and len(fpk) == 2 and 1.0 <= abs(fpk[1] - fpk[0]) <= 8.0
    ok4, info4 = silver_ok(w(st[0], k1[0] + 0.12, k1[1] - 0.05))
    res['C4_silver_not_shofar'] = info4
    lens = [T[k][1] - T[k][0] for k in teks]; tl = (T['terua'][1] - T['terua'][0]) if 'terua' in T else 0
    res['C5_len'] = dict(tekiot=[round(v, 3) for v in lens], terua=round(tl, 3)); c5 = all(v >= 0.9 * tl for v in lens)
    in_shot, diff, pk = L._common(music, out, meta, shot, 'tekia1', T['end'], sr)
    res['C6_in_shot'] = in_shot; res['C7_duck_db'] = L._gain_db(meta['gain'], T['tekia1'][0], T['end'], sr)
    res['C8_outside_diff'] = diff; res['C9_peak_dbfs'] = pk
    for name, ok in [('C1 סדר: תקיעה ← תרועה ← תקיעה', order), ('C2 תקיעה רציפה, תרועה שבורה (≥6 פעימות)', c2),
                     ('C3 שתי חצוצרות (שני מקורות, 1–8 הרץ)', c3), ('C4 כסף ולא שופר (יציב, בהיר, הרמוני)', ok4),
                     ('C5 תקיעה ≥ תרועה', c5), ('C6 הקול בתוך השוט', in_shot), ('C7 המוזיקה נבלעת ≥8 dB', res['C7_duck_db'] <= -8),
                     ('C8 מחוץ לאירוע – כמו המקור', diff <= 1e-4), ('C9 בלי קטימה', pk <= -0.9)]:
        if not ok: fails.append(name)
    res['fails'] = fails; return res


if __name__ == '__main__':
    import argparse, json
    ap = argparse.ArgumentParser(); ap.add_argument('--wav', required=True); ap.add_argument('--pattern', default='TRT')
    ap.add_argument('--tekia', type=float, default=0.9)
    A = ap.parse_args()
    from scipy.io import wavfile
    x, T, _ = synth(A.pattern, A.tekia); wavfile.write(A.wav, SR, (x * 0.9).astype(np.float32)); print(json.dumps(T))
