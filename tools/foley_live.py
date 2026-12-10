#!/usr/bin/env python3
# foley_live.py – "פולי חי": קול שנגזר מן התמונה (הממציא, לילה מו, 10.12.2026 – ההצעה הנבחרת לסבב: סרט "חי").
#
# הרעיון: עד עכשיו האש בסרט מהבהבת (still_to_motion: fire / firelight / embers) – אבל שותקת; הפסקול הוא מוזיקה ושלושה-ארבעה
# קולות אירוע. כאן הקול של האש **נקרא מן התמונה**: בכל פריים של השוט נמדדת בהירות האזור החם (האש/האבוקה), וההבהוב שלה
# (השינוי מפריים לפריים) מפעיל את קצב הפיצוצים (crackle) ואת עוצמת השאגה. כשהלהבה קופצת בתמונה – נשמע פיצוץ באותו רגע.
# כך כל שוט אש "חי" באוזן ובעין יחד, בלי קובץ קול חיצוני (סינתזה numpy/scipy).
#
# מפת האפקטים (מחייבת, כמו ב-live_shot): אש רק במקום שיש בו אש – רק שוט שה-fx שלו כולל אש, ורק אם בתמונה יש אזור חם (F0). הקול הוא מצע (bed) מתחת למוזיקה ולקריינות, לא אירוע.
# האש במקדש: המערכה על המזבח (תמיד ב,ד–ה), בית המוקד (תמיד א,א; א,ז), האבוקות (תמיד א,ג). אין כאן טענה הלכתית על הקול –
# עיצוב; רק התנאי "אש רק היכן שהיא נראית".
#
# בדיקות (F0–F6):
#   F0 יש אש בתמונה: חלק הפיקסלים החמים 0.1%–15% (רחב מזה – שמש/שמיים, לא אש). בנוסף apply_sfx מוסיף את הקול רק לשוט
#      שה-fx שלו כולל אש (FIRE_FX) – מפת האפקטים היא המקור, והתמונה – הבדיקה.
#   F1 סנכרון: מתאם בין עוצמת הפיצוצים (אנרגיה 1.5–6 קה"ץ בחלונות 0.2 ש', בלי הקצוות) לבין הבהוב התמונה ≥ 0.4.
#   F2 אופי: שאגה – רוב אנרגיית המצע מתחת ל-400 הרץ; פיצוצים – פס 1.5–6 קה"ץ "קוצני" (crest ≥ 4).
#   F3 בתוך השוט. F4 מצע: רמת האש 2–14 dB מתחת למוזיקה שלפני השוט. F5 מחוץ לאירוע – כמו המקור. F6 בלי קטימה.
import os, sys, subprocess
import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gate_sound as G

SR = G.SR
_lowpass, _rms_db, _band_frac = G._lowpass, G._rms_db, G._band_frac
HOT_MIN = 0.001     # אבוקה קטנה בפריים (K23, K15) ≈ 0.0015–0.003
HOT_MAX = 0.15      # אזור חם רחב מזה – שמיים/שמש בשקיעה או בזריחה, לא אש (K64: 0.31)
FIRE_FX = {'fire', 'fire_soft', 'firelight', 'embers', 'fire_shadow'}
SOURCE = 'עיצוב (פולי מן התמונה); אש רק היכן שהיא נראית: המערכה (תמיד ב,ד–ה), בית המוקד (תמיד א,א), האבוקות (תמיד א,ג)'
NOTE = 'קצב הפיצוצים ועוצמת השאגה נגזרים מהבהוב האזור החם בפריימים של השוט; סינתזה, בלי קובץ קול חיצוני'


def picture_flicker(video, t0, t1, fps=25, w=160, h=90):
    """(t, bright, flick, hot_frac): בהירות האזור החם בכל פריים, ההבהוב (|נגזרת| מוחלקת קלות, מנורמל 0..1) וחלק הפיקסלים החמים."""
    raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-ss', '%.3f' % t0, '-t', '%.3f' % (t1 - t0), '-i', video,
                          '-vf', f'fps={fps},scale={w}:{h}', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(float)
    if not len(F): return np.zeros(0), np.zeros(0), np.zeros(0), 0.0
    R, Gc, B = F[..., 0], F[..., 1], F[..., 2]
    hot = (R > 200) & (R > B * 1.6) & (Gc > 90) & (R >= Gc)          # צבעי אש: אדום-כתום בהיר
    mask = hot.mean(0) > 0.15                                         # האזור שחם ברוב השוט
    hot_frac = float(mask.mean())
    lum = (0.3 * R + 0.59 * Gc + 0.11 * B)
    bright = lum[:, mask].mean(1) if mask.any() else lum.reshape(len(F), -1).mean(1)
    d = np.abs(np.diff(bright, prepend=bright[0]))
    d = np.convolve(d, np.ones(2) / 2, 'same')
    flick = d / (np.percentile(d, 95) + 1e-9); flick = np.clip(flick, 0, 1.5)
    t = t0 + np.arange(len(F)) / fps
    return t, bright, flick, hot_frac


def synth_fire(dur, flick, bright, fps=25, seed=23, sr=SR):
    """מצע אש: שאגה (רעש נמוך, עוצמה לפי הבהירות), לחישה, ופיצוצים בקצב לפי ההבהוב. מחזיר (stereo, crackle_times)."""
    rng = np.random.default_rng(seed); n = int(dur * sr); tt = np.arange(n) / sr
    fi = np.interp(tt, np.arange(len(flick)) / fps, flick) if len(flick) else np.zeros(n)
    bn = (bright - bright.min()) / (np.ptp(bright) + 1e-9) if len(bright) else np.zeros(1)
    bi = np.interp(tt, np.arange(len(bn)) / fps, bn) if len(bright) else np.zeros(n)
    roar = _lowpass(_lowpass(rng.standard_normal(n), 260, 4), 260, 2)
    roar *= (0.65 + 0.35 * _lowpass(bi, 3, 2)) * (1 + 0.25 * _lowpass(rng.standard_normal(n), 4, 2) * 6)
    roar /= np.sqrt(np.mean(roar ** 2)) + 1e-12
    hiss = signal.lfilter(*signal.butter(2, [1200 / (sr / 2), 3500 / (sr / 2)], 'band'), rng.standard_normal(n))
    hiss /= np.sqrt(np.mean(hiss ** 2)) + 1e-12
    y = 1.0 * roar + 0.06 * hiss
    # פיצוצים: תהליך פואסון בקצב 1 + 22·flick (לשנייה)
    rate = 0.5 + 34.0 * fi ** 1.5; times = []
    p = rate / sr; draws = rng.random(n) < p
    for i in np.flatnonzero(draws):
        if times and i - times[-1] < int(0.012 * sr): continue
        times.append(i)
        m = int(rng.uniform(0.008, 0.03) * sr); k = np.arange(m)
        click = rng.standard_normal(m) * np.exp(-k / (0.0025 * sr))
        f = rng.uniform(1800, 4500); r = np.exp(-1 / (0.004 * sr)); w = 2 * np.pi * f / sr
        click = signal.lfilter([1 - r], [1, -2 * r * np.cos(w), r * r], click) * 30
        click += 0.4 * rng.standard_normal(m) * np.exp(-k / (0.001 * sr))
        amp = rng.uniform(0.6, 1.6) * (0.25 + fi[i])
        j = min(n, i + m); y[i:j] += amp * click[:j - i]
    fade = np.minimum(1, np.minimum(tt / 0.4, (dur - tt) / 0.4)).clip(0, 1)
    y *= fade
    pan = 0.15 * np.sin(2 * np.pi * 0.07 * tt + rng.random() * 6)
    out = np.stack([y * (1 - pan), y * (1 + pan)], 1)
    return (out / (np.max(np.abs(out)) + 1e-9)).astype(np.float32), np.array(times) / sr


def mix(music, at, shot_end, video, level_db=-7.0, seed=23, sr=SR, fps=25):
    """at – תחילת השוט (אחרי המעבר), shot_end – סופו. הקול מכסה את כל השוט, כמצע."""
    t, bright, flick, hot = picture_flicker(video, at, shot_end, fps=fps)
    dur = shot_end - at
    x, crackles = synth_fire(dur, flick, bright, fps=fps, seed=seed, sr=sr)
    n = len(music); i = int(at * sr); j = min(n, i + len(x))
    a0 = max(0, int((at - 3) * sr)); ref = max(_rms_db(music[a0:i]) if i > a0 else -20, -32.0)   # מוזיקה כמעט שקטה – רצפה
    x = x * 10 ** ((ref + level_db - _rms_db(x)) / 20)
    g = np.ones(n); dk = 10 ** (-3.0 / 20); ramp = int(0.4 * sr)
    seg = np.full(j - i, dk); seg[:ramp] = np.linspace(1, dk, min(ramp, len(seg)))[:len(seg[:ramp])]
    seg[-ramp:] = np.linspace(dk, 1, min(ramp, len(seg)))[-len(seg[-ramp:]):]
    g[i:j] = seg
    out = music * g[:, None]; out[i:j] += x[:j - i]
    pk = np.max(np.abs(out[i:j])); lim = 10 ** (-1.0 / 20)
    if pk > lim: out[i:j] *= lim / pk
    return out.astype(np.float32), dict(kind='esh', at=round(at, 3), shot_end=round(shot_end, 3), hot_frac=round(hot, 4), music_ref_db=round(ref, 1),
                                        level_db=level_db, timeline=dict(esh=(round(at, 3), round(shot_end, 3))), crackles=len(crackles),
                                        event_end=float(np.ceil(j / sr * 1000) / 1000), sfx=x, gain=g, flick=flick, fps=fps)


def checks(music, out, meta, shot=None, sr=SR):
    res = {}; fails = []; at = meta['at']; x = meta['sfx'][:, 0]; fps = meta['fps']
    res['F0_hot_frac'] = meta['hot_frac']; f0 = HOT_MIN <= meta['hot_frac'] <= HOT_MAX
    # F1: אנרגיית פס הפיצוצים בחלונות 0.1 ש' מול ההבהוב
    hb = signal.sosfilt(signal.butter(4, [1500 / (sr / 2), 6000 / (sr / 2)], 'band', output='sos'), x)
    k = int(0.2 * sr); nb = len(hb) // k                               # חלונות 0.2 ש', בלי 0.4 ש' בכל קצה (עמעום/מעבר)
    ae = np.sqrt((hb[:nb * k].reshape(nb, -1) ** 2).mean(1))
    fl = meta['flick']; per = int(round(0.2 * fps)); nf = min(nb, len(fl) // per)
    pe = fl[:nf * per].reshape(nf, per).mean(1) if nf else np.zeros(0)
    ae, pe = ae[2:nf - 2], pe[2:nf - 2]
    c = float(np.corrcoef(ae, pe)[0, 1]) if len(pe) > 5 and pe.std() > 0 and ae.std() > 0 else 0.0
    res['F1_sync_corr'] = round(c, 3)
    low = _band_frac(x, 20, 400); crest = float(np.max(np.abs(hb)) / (np.sqrt(np.mean(hb ** 2)) + 1e-12))
    res['F2_character'] = dict(low=round(low, 3), crackle_crest=round(crest, 1), crackles=meta['crackles'])
    lvl = _rms_db(meta['sfx']) - meta['music_ref_db']; res['F4_bed_db'] = round(lvl, 1)
    in_shot = True if not shot else (shot[0] <= at + 1e-6 and meta['shot_end'] <= shot[1] + 1e-6)
    i, j = int(at * sr), int(round(meta['event_end'] * sr))
    diff = max(float(np.max(np.abs(out[:i] - music[:i]))) if i else 0.0, float(np.max(np.abs(out[j:] - music[j:]))) if j < len(out) else 0.0)
    pk = round(float(20 * np.log10(np.max(np.abs(out[i:j])) + 1e-12)), 2)
    res['F5_outside_diff'] = diff; res['F6_peak_dbfs'] = pk
    for name, ok in [('F0 יש אש בתמונה (0.1%–15% חם; רחב מזה – שמש)', f0), ('F1 סנכרון פיצוצים–הבהוב ≥ 0.4', c >= 0.4), ('F2 אופי: שאגה נמוכה ופיצוצים', low > 0.5 and crest >= 4),
                     ('F3 בתוך השוט', in_shot), ('F4 מצע: 2–14 dB מתחת למוזיקה', -14 <= lvl <= -2), ('F5 מחוץ לאירוע – כמו המקור', diff <= 1e-4),
                     ('F6 בלי קטימה', pk <= -0.9)]:
        if not ok: fails.append(name)
    res['fails'] = fails; return res
