#!/usr/bin/env python3
# sfx_library.py – ספריית קולות העבודה (T-993, הממציא, לילה מה, 10.12.2026), באותו מנגנון של tools/gate_sound.py (T-952).
#
# שלושה רכיבים:
#  (1) mochni – "קול העץ שעשה בן קטין מוכני לכיור".
#      מקור: תמיד א,ד ("עד ששומעין קול העץ שעשה בן קטין מוכני לכיור, והן אומרים הגיע עת"); תמיד ג,ח ("מיריחו היו שומעין
#      קול העץ שעשה בן קטין מוכני לכיור"); יומא ג,י ("ואף הוא עשה מוכני לכיור, שלא יהיו מימיו נפסלין בלינה");
#      יומא לז,א ("מאי מוכני? אמר אביי: גילגלא דהוה משקעא ליה") – כל הלשונות אומתו מול data/texts.
#      הסדר בקול: הגלגל (עץ) מתחיל לסוב ← השרשרת/החבל נמשכים ← הכיור עולה מן המים (שכשוך) ← עצירה – נקישת עץ כבדה.
#      שרשרת המתכת, מספר הסיבובים והגבהים – עיצוב (אין תיאור במקור); "קול העץ" – העיקר, ולכן העץ גובר.
#  (2) magrefa – "קול המגריפה".
#      מקור: תמיד ה,ו ("נטל אחד את המגרפה וזורקה בין האולם ולמזבח. אין אדם שומע קול חברו בירושלים מקול המגרפה");
#      תמיד ג,ח; פירוש המשניות לרמב"ם תמיד ג,ח (T-866): "המגרפה הזאת הנזכרת היא מכלי הנגון... ועשרה נקבים היו בה וכל אחד
#      ואחד מוציא מיני זמר"; ערכין י,ב–יא,א ("מגריפה היתה במקדש, עשרה נקבים היו בה, כל אחד ואחד מוציא עשרה מיני זמר").
#      הכרעה – כרמב"ם: כלי שיר בעשרה נקבים. הדעה האחרת (מגרפת הדשן – ראה תוספות יום טוב שם, שדוחה אותה) – הערה בדוח.
#      הסדר: הזריקה (משב אוויר) ← הכלי נוחת על הרצפה ← עשרה קולות נפתחים יחד, קול גדול שמכסה הכל, והד ארוך.
#      הגבהים של עשרת הנקבים – עיצוב (המקור אינו מפרט); עשרה קולות נפרדים – מן המקור.
#  (2ב) kriat_hagever – "קריאת הגבר", קול גביני הכרוז (T-1020, לילה מו): tools/sfx_gever.py – קול אדם אחד רחוק, שלוש קריאות
#      בלי מילים מובחנות, בלי תרנגול (יומא כ,ב כרב; פיה"מ לרמב"ם תמיד ג,ח), בדיקות K1–K9.
#  (2ג) chatzotzrot / tekia – שתי חצוצרות של כסף (T-1040, לילה מז): tools/sfx_chatzotzrot.py, בדיקות C1–C9.
#  (2ה) tziltzal – הצלצל, צלצל אחד מן המקור; הקשה אחת – עיצוב (T-1102, תחנה 2; ניסוח T-1193): tools/sfx_shir.py, בדיקות Z1–Z5.
#  (2ד) shir_halviim – שיר הלויים (T-1039, לילה מז): tools/sfx_shir.py – צלצל, 12 קולות, 9 כנורות, 2 נבלים, תקיעה בכל פרק, בדיקות H1–H13.
#  (2ה) T-1034 (לילה מז): apply_sfx מודד את רמת הייחוס פעם אחת לפני כל קולות האירוע ומעביר ref_db לכל קול.
#  (3) חסימה: שופר וחליל אינם נשמעים ביום חול.
#      חליל: ערכין ב,ג ("ובשנים עשר יום בשנה החליל מכה לפני המזבח...") ורמב"ם כלי המקדש ג,ו – אומתו.
#      שופר: אין שופר בתמיד של חול; בחול התקיעות בחצוצרות (תמיד ז,ג: "ושתי חצוצרות של כסף בידם, תקעו והריעו ותקעו");
#      השופר במקדש – בראש השנה ובתעניות (ראש השנה ג,ג–ד). הערה: המשימה ייחסה גם את השופר לערכין ב,ג – שם אין שופר.
#      apply_sfx מסרב לכל sfx/כלי אסור ביום חול; check_cues מכשיל רמז עם כלי אסור (data/sound_map_cues.json).
#
# הקולות סינתטיים כולם (numpy/scipy, סינתזה מודלית מ-gate_sound), בלי קובץ קול חיצוני.
#
# שימוש:
#   python3 -I tools/sfx_library.py --kind mochni|magrefa|gate_gadol --video in.mp4 --out out.mp4 --at 12.3 [--shot_end 16]
#          [--report r.json] [--wav x.wav]
#   python3 -I tools/sfx_library.py --check_cues [data/sound_map_cues.json] [--day chol]
# בדיקות המוכני (M1–M7):
#   M1 סדר: גלגל < שרשרת < עליית הכיור (מים) < עצירה.
#   M2 אופי: "קול העץ" – בחלון הגלגל רוב האנרגיה 80–1500 הרץ; הסיבוב מחזורי (המעטפת מקופלת לפי הסיבוב: אמצע הסיבוב ≥4 dB מעל קצהו);
#      השרשרת מוסיפה מתכת (2–6 קה"ץ) יותר מבחלון העצירה; בעצירה רוב האנרגיה מתחת ל-300 הרץ.
#   M3 בתוך השוט. M4 המוזיקה נבלעת ≥10 dB. M5 ההד גווע (אין זנב שנשאר מעל −40 dB אחרי 2.5 ש'). M6 מחוץ לאירוע – כמו המקור.
#   M7 בלי קטימה (≤ −0.9 dBFS).
# בדיקות המגריפה (R1–R7):
#   R1 סדר: זריקה < נחיתה < הקול. R2 עשרה נקבים: בחלון הקול לפחות 10 שיאים נפרדים בתדרי היסוד, והקול טוני (שטיחות ספקטרלית
#   נמוכה מזו של משב הזריקה). R3 "אין אדם שומע קול חברו": בחלון הקול – הקול גבוה ≥12 dB ממה שנשאר מן המוזיקה.
#   R4 המוזיקה נבלעת ≥18 dB בזמן הקול. R5 בתוך השוט. R6 מחוץ לאירוע – כמו המקור. R7 בלי קטימה.
import os, sys, json, argparse, subprocess, tempfile
import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import gate_sound as G

SR = G.SR
_resonate, _stick_slip, _env, _lowpass, _rms_db, _band_frac = G._resonate, G._stick_slip, G._env, G._lowpass, G._rms_db, G._band_frac

# ---------- חסימת כלים ביום חול ----------
# ימים שבהם הכלי מותר (הכל מן המקור); 'chol' – יום חול רגיל של הסרט.
INSTRUMENT_DAYS = {
    'chalil': dict(he='חליל', days={'pesach_rishon_shechita', 'pesach_sheni_shechita', 'pesach_yt1', 'shavuot', 'sukkot'},
                   source='ערכין ב,ג ("ובשנים עשר יום בשנה החליל מכה לפני המזבח"); רמב"ם כלי המקדש ג,ו'),
    'shofar': dict(he='שופר', days={'rosh_hashana', 'taanit'},
                   source='בחול – חצוצרות (תמיד ז,ג); שופר במקדש – ראש השנה ותעניות (ראש השנה ג,ג–ד)'),
}
HE2KIND = {v['he']: k for k, v in INSTRUMENT_DAYS.items()}


def allowed(kind, day='chol'):
    """(ok, reason). kind – מפתח sfx או שם הכלי בעברית."""
    k = HE2KIND.get(kind, kind)
    if k in INSTRUMENT_DAYS:
        info = INSTRUMENT_DAYS[k]
        if day not in info['days']:
            return False, '%s אסור ביום %s – %s' % (info['he'], 'חול' if day == 'chol' else day, info['source'])
    return True, ''


def check_cues(cues, day='chol'):
    """רמזי הקול (data/sound_map_cues.json): FAIL על כל רמז עם כלי או sfx שאסור ביום הזה, וכל sfx שאינו בספרייה."""
    fails = []
    for c in cues:
        for v in (c.get('instrument'), c.get('sfx')):
            if not v: continue
            ok, why = allowed(v, day)
            if not ok: fails.append('%s: %s' % (c.get('id'), why))
        if c.get('sfx') and c['sfx'] not in SFX and HE2KIND.get(c['sfx'], c['sfx']) not in INSTRUMENT_DAYS:
            fails.append('%s: sfx לא מוכר %s' % (c.get('id'), c['sfx']))
    return fails


# ---------- (1) המוכני ----------
def mochni_timeline(span=3.2):
    k = span / 3.2
    return dict(galgal=(0.0, 2.75 * k), sharsheret=(0.22 * k, 2.75 * k), mayim=(1.45 * k, 3.05 * k), atzira=3.2 * k,
                rotation=0.62 * k)


def synth_mochni(span=3.2, seed=11, rt60=1.5, jericho=True, sr=SR):
    # הכיור בעזרה הפתוחה (בין האולם ולמזבח – מידות ג,ו) – הד קצר ודליל יותר מבתוך ההיכל (עיצוב)
    rng = np.random.default_rng(seed); T = mochni_timeline(span)
    n = int((span + rt60 + 1.5) * sr); dry = np.zeros(n)

    def put(sig, t0, g=1.0):
        i = int(t0 * sr); j = min(n, i + len(sig)); dry[i:j] += g * sig[:j - i]

    # הגלגל: בכל סיבוב – חריקת עץ (החלקה-הידבקות) שמתגברת ודועכת, דרך מהודי עץ (קורה וציר)
    a, b = T['galgal']; m = int((b - a) * sr); t_ = np.arange(m) / sr; per = T['rotation']
    ex = _stick_slip(m, 30, 44, rng, jitter=0.3) + 0.01 * rng.standard_normal(m)
    lobe = np.clip(np.sin(np.pi * ((t_ / per) % 1.0)), 0, 1) ** 6          # פעימה אחת לכל סיבוב
    wood = _resonate(ex * (0.015 + lobe), [165, 290, 455, 720, 1080], [0.16, 0.12, 0.09, 0.06, 0.04], [1.2, 1.0, 0.75, 0.45, 0.25])
    # נקישה קטנה של שן/בריח בכל סיבוב
    tick = np.zeros(m)
    for r in np.arange(per * 0.5, b - a, per): tick[int(r * sr)] = 1.0
    wood += 0.5 * _resonate(tick, [240, 610, 980], [0.07, 0.05, 0.03], [1, 0.6, 0.3])
    put(wood * _env(m, 0.3, 0.2) * 60.0, a)
    # השרשרת: חוליות מקישות (2–5 קה"ץ), שקטה מן העץ
    a, b = T['sharsheret']; m = int((b - a) * sr); x = np.zeros(m); t = 0.0
    while True:
        t += (1 / 16.0) * (0.6 + 0.8 * rng.random()); i = int(t * sr)
        if i >= m: break
        x[i] = 0.3 + 0.7 * rng.random()
    chain = _resonate(x, [2350, 3420, 4680, 2900], [0.035, 0.025, 0.02, 0.03], [1, 0.8, 0.5, 0.5])
    put(chain * _env(m, 0.2, 0.2) * 14.0, a)
    # המים: הכיור עולה מן הבור – שכשוך (רעש מסונן בתנועה איטית)
    a, b = T['mayim']; m = int((b - a) * sr); t_ = np.arange(m) / sr
    nz = rng.standard_normal(m); slosh = signal.lfilter(*signal.butter(2, [300 / (sr / 2), 1400 / (sr / 2)], 'band'), nz)
    slosh *= 0.5 + 0.5 * np.sin(2 * np.pi * 2.3 * t_ + rng.random() * 6) ** 2
    put(slosh * _env(m, 0.4, 0.3) * 0.12, a)
    # העצירה: הכיור הגיע למעלה – הלם עץ כבד
    m = int(1.6 * sr); imp = np.zeros(m); imp[0] = 1; imp[int(0.018 * sr)] = 0.45
    stop = _resonate(imp, [72, 118, 176, 262, 410], [0.45, 0.32, 0.22, 0.14, 0.08], [4.0, 3.0, 1.6, 0.5, 0.2])
    stop += 0.15 * _lowpass(rng.standard_normal(m) * np.exp(-np.arange(m) / (0.025 * sr)), 300)
    put(stop * 7.0, T['atzira'])
    out = _room(dry, rng, rt60, jericho, sr, wet_g=0.05)   # ה-IR מנורמל לאנרגיה כוללת, ובפס העץ הגבר שלו גבוה – לכן קטן
    return out.astype(np.float32), T


# ---------- (2) המגריפה ----------
MAGREFA_HOLES = [196.0, 220.0, 247.0, 294.0, 330.0, 392.0, 440.0, 494.0, 587.0, 659.0]   # עשרה נקבים (הגבהים – עיצוב)


def magrefa_timeline(throw=0.5, kol=3.4):
    return dict(zrika=(0.0, 0.42 * throw / 0.5), nechita=throw, kol=(throw + 0.06, throw + 0.06 + kol))


def synth_magrefa(throw=0.5, kol=3.4, seed=5, rt60=5.0, jericho=True, sr=SR):
    rng = np.random.default_rng(seed); T = magrefa_timeline(throw, kol)
    n = int((T['kol'][1] + rt60 + 1.5) * sr); dry = np.zeros(n)

    def put(sig, t0, g=1.0):
        i = int(t0 * sr); j = min(n, i + len(sig)); dry[i:j] += g * sig[:j - i]

    # הזריקה: משב אוויר – רעש פס עולה
    a, b = T['zrika']; m = int((b - a) * sr); t_ = np.arange(m) / sr
    nz = rng.standard_normal(m); f0 = 500 + 2500 * (t_ / t_[-1])
    wh = np.zeros(m); hop = int(0.01 * sr)
    for i in range(0, m, hop):
        bb, aa = signal.butter(2, [f0[i] * 0.6 / (sr / 2), min(f0[i] * 1.6, 20000) / (sr / 2)], 'band')
        wh[i:i + hop] = signal.lfilter(bb, aa, nz[max(0, i - 256):i + hop])[-len(nz[i:i + hop]):]
    put(wh * _env(m, 0.3, 0.05) * 0.5, a)
    # הנחיתה: כלי נחושת על רצפת אבן
    m = int(1.2 * sr); imp = np.zeros(m); imp[0] = 1; imp[int(0.006 * sr)] = -0.5
    clang = _resonate(imp, [380, 905, 1610, 2480, 3560], [0.35, 0.22, 0.15, 0.1, 0.07], [1, 0.9, 0.7, 0.5, 0.3])
    clang += 0.6 * _resonate(imp, [85, 140], [0.2, 0.12], [1, 0.6])
    put(clang * 3.0, T['nechita'])
    # הקול: עשרה נקבים – עשרה קולות צינור (הרמוניות אי-זוגיות חזקות), כניסה מדורגת, נפיחה ודעיכה, ויברטו קל
    a, b = T['kol']; m = int((b - a + 1.0) * sr); t_ = np.arange(m) / sr; L = b - a
    voices = np.zeros(m)
    for h, f in enumerate(MAGREFA_HOLES):
        on = 0.012 * h + 0.02 * rng.random()
        env = np.clip((t_ - on) / 0.08, 0, 1) * np.where(t_ < L, 1.0, np.exp(-(t_ - L) / 0.25))
        env *= 0.75 + 0.25 * np.exp(-t_ / 0.9)                       # התפרצות ראשונה חזקה
        vib = 1 + 0.004 * np.sin(2 * np.pi * (4.5 + 0.3 * h) * t_ + h)
        ph = 2 * np.pi * f * np.cumsum(vib) / sr
        tone = sum((1.0 / k ** (0.9 if k % 2 else 1.6)) * np.sin(k * ph) for k in range(1, 7))
        voices += env * tone * (1.0 - 0.03 * h)
    voices = np.tanh(2.2 * voices / (np.max(np.abs(voices)) + 1e-9))     # קול גדול: רוויה רכה – פחות שיאים, יותר עוצמה
    breath = signal.lfilter(*signal.butter(2, [800 / (sr / 2), 4000 / (sr / 2)], 'band'), rng.standard_normal(m)) * 0.04
    put((voices + breath * np.clip(t_ / 0.05, 0, 1) * np.where(t_ < L, 1, 0)) * 0.6, a)
    out = _room(dry, rng, rt60, jericho, sr)
    return out.astype(np.float32), T


# ---------- חלל משותף ----------
def _room(dry, rng, rt60, jericho, sr=SR, wet_g=0.5):
    n = len(dry); L = int(rt60 * 1.3 * sr); tt = np.arange(L) / sr; dec = np.exp(-6.91 * tt / rt60)
    wet = np.zeros((n, 2))
    for ch in range(2):
        nz = rng.standard_normal(L) * dec
        ir = 0.6 * _lowpass(nz, 2500) + 0.4 * _lowpass(nz, 600)
        for d, g in [(0.021, 0.45), (0.044, 0.3), (0.063 + 0.007 * ch, 0.28)]:
            ir[int(d * sr)] += g
        ir[:int(0.01 * sr)] = 0; ir /= np.sqrt(np.sum(ir ** 2))
        wet[:, ch] = signal.fftconvolve(dry, ir)[:n]
    out = np.stack([dry, dry], 1) * 0.72 + wet * wet_g
    if jericho:   # "מיריחו היו שומעין" (תמיד ג,ח) – הד רחוק מעומעם (עיצוב)
        for d, g in [(0.8, 0.12), (1.55, 0.06)]:
            i = int(d * sr); far = _lowpass(dry, 300, 4)[:n - i]
            out[i:, 0] += g * far; out[i:, 1] += g * 0.9 * far
    out /= np.max(np.abs(out)) + 1e-9
    return out


# ---------- מיקס כללי ----------
def mix_event(music, at, sfx, T, peak_t, peak_win, level_db, duck=None, sr=SR, ref_db=None):
    """sfx מתחיל ב-at. peak_t – זמן האירוע העיקרי (יחסי); רמת peak_win השניות שאחריו = מוזיקה לפני + level_db.
    ref_db (T-1034) – רמת "המוזיקה שלפני" שנמדדה בפסקול לפני כל קולות האירוע (apply_sfx); None – נמדדת כאן."""
    duck = dict(duck or {})
    n = len(music); t_main = at + peak_t
    g, info = G.duck_env(n, at, t_main, sr=sr, **duck)
    a0 = max(0, int((at - 3) * sr)); ref = _rms_db(music[a0:int(at * sr)]) if int(at * sr) > a0 else -20
    if ref_db is not None: ref = float(ref_db)
    bi = int(peak_t * sr); pk_rms = _rms_db(sfx[bi:bi + int(peak_win * sr)])
    sfx = sfx * 10 ** ((ref + level_db - pk_rms) / 20)
    out = music * g[:, None]
    i = int(at * sr); j = min(n, i + len(sfx)); out[i:j] += sfx[:j - i]
    pk = np.max(np.abs(out)); lim = 10 ** (-1.0 / 20)
    if pk > lim:
        seg = out[i:j]; seg *= lim / pk; out[i:j] = seg
    abs_T = {k: (tuple(round(at + x, 3) for x in v) if isinstance(v, tuple) else round(at + v, 3)) for k, v in T.items() if k != 'rotation'}
    return out.astype(np.float32), dict(at=round(at, 3), timeline=abs_T, duck=info, music_ref_db=round(ref, 1), level_db=level_db,
                                        sfx_len=round(len(sfx) / sr, 2), event_end=float(np.ceil(j / sr * 1000) / 1000), gain=g, sfx=sfx)


def mix_mochni(music, at, shot_end=None, span=None, seed=11, sr=SR, ref_db=None):
    if span is None:
        span = 3.2 if shot_end is None else float(np.clip(shot_end - 0.5 - at, 2.4, 3.2))
    x, T = synth_mochni(span, seed=seed, sr=sr)
    out, meta = mix_event(music, at, x, T, T['atzira'], 0.4, 3.0,
                          duck=dict(duck_db=-12.0, hush_db=-14.0, hush=0.8, back=1.4, pre=0.4), sr=sr, ref_db=ref_db)
    meta.update(kind='mochni', span=round(span, 3), rotation=T['rotation']); return out, meta


def mix_magrefa(music, at, shot_end=None, kol=None, seed=5, sr=SR, ref_db=None):
    if kol is None:
        kol = 3.4 if shot_end is None else float(np.clip(shot_end - 0.4 - (at + 0.56), 1.6, 3.4))
    x, T = synth_magrefa(0.5, kol, seed=seed, sr=sr)
    out, meta = mix_event(music, at, x, T, T['kol'][0], min(1.0, kol), 9.0,
                          duck=dict(duck_db=-12.0, hush_db=-22.0, hush=kol, back=1.2, pre=0.3), sr=sr, ref_db=ref_db)
    meta.update(kind='magrefa', kol=round(kol, 3)); return out, meta


# ---------- בדיקות ----------
def _common(music, out, meta, shot, start_key, end_t, sr=SR):
    T = meta['timeline']; st = T[start_key][0] if isinstance(T[start_key], tuple) else T[start_key]
    in_shot = True if not shot else (shot[0] <= st and end_t <= shot[1])
    pre = int((meta['duck']['duck_from'] - 0.01) * sr); post = int(round(max(meta['duck']['back_by'], meta['event_end']) * sr))
    diff = max(float(np.max(np.abs(out[:max(pre, 0)] - music[:max(pre, 0)]))) if pre > 0 else 0.0,
               float(np.max(np.abs(out[post:] - music[post:]))) if post < len(out) else 0.0)
    i, j = int(meta['at'] * sr), int(meta['event_end'] * sr)
    pk = 20 * np.log10(np.max(np.abs(out[i:j])) + 1e-12)
    return in_shot, diff, round(float(pk), 2)


def _gain_db(g, a, b, sr=SR):
    s = g[int(a * sr):int(b * sr)]; return round(float(20 * np.log10(s.max() + 1e-12)), 1) if len(s) else 0.0


def rotation_contrast(x, per, sr=SR, binw=0.01):
    """מחזוריות הסיבוב: מעטפת פס 100–1200 הרץ (סדר 4) מקופלת לפי תקופת הסיבוב (מתחילת הגלגל) – יחס (dB) בין אמצע הסיבוב
    (פאזה 0.35–0.65, שם החריקה) לבין קצהו (פאזה <0.1 או >0.9)."""
    sos = signal.butter(4, [100 / (sr / 2), 1200 / (sr / 2)], 'band', output='sos')
    e = np.abs(signal.sosfilt(sos, x)); k = int(binw * sr)
    e = e[:len(e) // k * k].reshape(-1, k).mean(1)
    ph = ((np.arange(len(e)) + 0.5) * binw / per) % 1.0
    mid = e[(ph > 0.35) & (ph < 0.65)]; edge = e[(ph < 0.1) | (ph > 0.9)]
    if not len(mid) or not len(edge): return 0.0
    return float(20 * np.log10((mid.mean() + 1e-12) / (edge.mean() + 1e-12)))


def checks_mochni(music, out, meta, shot=None, sr=SR):
    T = meta['timeline']; at = meta['at']; x = meta['sfx'][:, 0]; res = {}; fails = []
    seq = [T['galgal'][0], T['sharsheret'][0], T['mayim'][0], T['atzira']]
    res['M1_order'] = all(a < b for a, b in zip(seq, seq[1:]))
    w = lambda a, b: x[max(0, int((a - at) * sr)): int((b - at) * sr)]
    wood = _band_frac(w(T['galgal'][0] + 0.1, T['mayim'][0]), 80, 1500)
    rc = rotation_contrast(w(T['galgal'][0], T['mayim'][0]), meta['rotation'])
    metal_g = _band_frac(w(T['sharsheret'][0] + 0.1, T['mayim'][0]), 2000, 6000)
    metal_s = _band_frac(w(T['atzira'], T['atzira'] + 0.8), 2000, 6000)
    low_s = _band_frac(w(T['atzira'], T['atzira'] + 0.8), 20, 300)
    res['M2_character'] = dict(wood=round(wood, 3), rotation_contrast_db=round(rc, 1), metal_chain=round(metal_g, 4),
                               metal_stop=round(metal_s, 4), low_stop=round(low_s, 3))
    m2 = wood > 0.6 and rc >= 4 and metal_g > 2 * metal_s and low_s > 0.5
    in_shot, diff, pk = _common(music, out, meta, shot, 'galgal', T['atzira'], sr)
    res['M3_in_shot'] = in_shot
    res['M4_duck_db'] = _gain_db(meta['gain'], T['galgal'][0], T['atzira'] - 0.2, sr)
    tail = x[int((T['atzira'] - at + 2.5) * sr):]
    res['M5_tail_db'] = round(_rms_db(tail) - _rms_db(w(T['atzira'], T['atzira'] + 0.4)), 1) if len(tail) > sr // 10 else -99.0
    res['M6_outside_diff'] = diff; res['M7_peak_dbfs'] = pk
    for name, ok in [('M1 סדר: גלגל ← שרשרת ← מים ← עצירה', res['M1_order']), ('M2 אופי: קול העץ, סיבוב, שרשרת, עצירה נמוכה', m2),
                     ('M3 הקול בתוך השוט', in_shot), ('M4 המוזיקה נבלעת ≥10 dB', res['M4_duck_db'] <= -10),
                     ('M5 ההד גווע (≤ −40 dB אחרי 2.5 ש\')', res['M5_tail_db'] <= -40),
                     ('M6 מחוץ לאירוע – כמו המקור', diff <= 1e-4), ('M7 בלי קטימה', pk <= -0.9)]:
        if not ok: fails.append(name)
    res['fails'] = fails; return res


def _flatness(x, sr=SR):
    f, P = signal.welch(x, sr, nperseg=min(4096, len(x))); P = P[(f > 100) & (f < 8000)] + 1e-20
    return float(np.exp(np.mean(np.log(P))) / np.mean(P))


def count_holes(x, sr=SR):
    """כמה מעשרת תדרי היסוד בולטים בספקטרום (≥12 dB מעל החציון המקומי)."""
    f, P = signal.welch(x, sr, nperseg=min(16384, len(x))); dB = 10 * np.log10(P + 1e-20); hit = 0
    for f0 in MAGREFA_HOLES:
        k = int(np.argmin(np.abs(f - f0))); loc = dB[max(0, k - 40):k + 40]
        if dB[max(0, k - 2):k + 3].max() >= np.median(loc) + 12: hit += 1
    return hit


def checks_magrefa(music, out, meta, shot=None, sr=SR):
    T = meta['timeline']; at = meta['at']; x = meta['sfx'][:, 0]; res = {}; fails = []
    res['R1_order'] = T['zrika'][0] < T['zrika'][1] <= T['nechita'] < T['kol'][0]
    w = lambda a, b: x[max(0, int((a - at) * sr)): int((b - at) * sr)]
    kolw = w(T['kol'][0] + 0.1, T['kol'][1])
    holes = count_holes(kolw); fl_kol = _flatness(kolw); fl_zr = _flatness(w(T['zrika'][0] + 0.05, T['zrika'][1]))
    res['R2_character'] = dict(holes=holes, flatness_kol=round(fl_kol, 4), flatness_zrika=round(fl_zr, 4))
    r2 = holes >= 10 and fl_kol < 0.5 * fl_zr
    k0, k1 = int(T['kol'][0] * sr), int(T['kol'][1] * sr)
    bed = music[k0:k1] * meta['gain'][k0:k1, None]                    # מה שנשאר מן המוזיקה בזמן הקול
    res['R3_over_music_db'] = round(_rms_db(out[k0:k1] - bed) - _rms_db(bed), 1)
    res['R4_duck_db'] = _gain_db(meta['gain'], T['kol'][0], T['kol'][1], sr)
    in_shot, diff, pk = _common(music, out, meta, shot, 'zrika', T['kol'][1], sr)
    res['R5_in_shot'] = in_shot; res['R6_outside_diff'] = diff; res['R7_peak_dbfs'] = pk
    for name, ok in [('R1 סדר: זריקה ← נחיתה ← הקול', res['R1_order']), ('R2 עשרה נקבים, קול טוני', r2),
                     ('R3 קול גדול – מכסה את המוזיקה ב-≥12 dB', res['R3_over_music_db'] >= 12), ('R4 המוזיקה נבלעת ≥18 dB', res['R4_duck_db'] <= -18),
                     ('R5 הקול בתוך השוט', in_shot), ('R6 מחוץ לאירוע – כמו המקור', diff <= 1e-4), ('R7 בלי קטימה', pk <= -0.9)]:
        if not ok: fails.append(name)
    res['fails'] = fails; return res


SOURCES = {
    'mochni': 'תמיד א,ד ("עד ששומעין קול העץ שעשה בן קטין מוכני לכיור, והן אומרים הגיע עת"); תמיד ג,ח; יומא ג,י; יומא לז,א ("גילגלא דהוה משקעא ליה")',
    'magrefa': 'תמיד ה,ו ("אין אדם שומע קול חברו בירושלים מקול המגרפה"); תמיד ג,ח; פיה"מ לרמב"ם תמיד ג,ח (כלי נגון, עשרה נקבים); ערכין י,ב–יא,א',
}
NOTES = {
    'mochni': 'השרשרת, הסיבובים, השכשוך והגבהים – עיצוב; "קול העץ" – מן המשנה, ולכן העץ גובר בבדיקה M2',
    'magrefa': 'הכרעה כרמב"ם (פיה"מ תמיד ג,ח): כלי שיר בעשרה נקבים. הדעה האחרת – מגרפת הדשן (מובאת ונדחית בתוספות יום טוב תמיד ה,ו). '
               'גובהי עשרת הנקבים – עיצוב; ערכין יא,א – "וסימניך מתניתא גוזמא", ולכן לא מנסים "מאה מיני זמר"',
}
SFX = {
    'gate_gadol': 'קול שער הגדול שנפתח (תמיד ג,ז–ח) – tools/gate_sound.py',
    'kriat_hagever': 'קריאת הגבר – קול גביני הכרוז, בלי תרנגול (תמיד א,ב; ג,ח; יומא כ,ב כרב; פיה"מ לרמב"ם תמיד ג,ח) – tools/sfx_gever.py',
    'mochni': 'קול העץ שעשה בן קטין מוכני לכיור (תמיד א,ד; ג,ח; יומא לז,א)',
    'magrefa': 'קול המגריפה (תמיד ה,ו; ג,ח; פיה"מ לרמב"ם; ערכין יא,א)',
}
import sfx_gever   # T-1020 (לילה מו)
import sfx_chatzotzrot, sfx_shir   # T-1040, T-1039 (לילה מז)
SOURCES['kriat_hagever'] = sfx_gever.SOURCE; NOTES['kriat_hagever'] = sfx_gever.NOTE
SFX['chatzotzrot'] = 'שתי חצוצרות של כסף – תקיעה, תרועה, תקיעה (תמיד ז,ג; במדבר י,ב; ערכין ב,ה) – tools/sfx_chatzotzrot.py'
SFX['tekia'] = 'אות אחת בשתי החצוצרות לכל פרק, קיצור של תקיעה-תרועה-תקיעה – "הגיעו לפרק, תקעו" (תמיד ז,ג; רמב"ם תמידין ומוספין ו,ה; ו,ז) – tools/sfx_chatzotzrot.py'
SFX['shir_halviim'] = 'שיר הלויים: צלצל, 12 קולות, 9 כנורות, 2 נבלים, תקיעה בכל פרק (תמיד ז,ג; ערכין ב,ג–ו; רמב"ם כלי המקדש ג,ג–ד) – tools/sfx_shir.py'
SOURCES['chatzotzrot'] = SOURCES['tekia'] = sfx_chatzotzrot.SOURCE; NOTES['chatzotzrot'] = NOTES['tekia'] = sfx_chatzotzrot.NOTE
SOURCES['shir_halviim'] = sfx_shir.SOURCE; NOTES['shir_halviim'] = sfx_shir.NOTE
# T-1102 (תחנה 2): הצלצל כקול עצמאי – הקשה אחת (רמז S25_tziltzal); במיקס מונע-רמזים השיר מקבל tekiot=False, tziltzal=False ו-plan
# T-1193 (תחנה 4): ניסוח בלבד – "הקשה אחת" אינה לשון המשנה; מן המקור – צלצל אחד, וההקשה האחת – עיצוב (כמו sfx_shir.TZ_NOTE)
SFX['tziltzal'] = 'הצלצל – "והקיש בן ארזא בצלצל" (תמיד ז,ג); צלצל אחד – מן המקור (ערכין ב,ה; רמב"ם כלי המקדש ג,ד "והצלצל אחד בלבד"); הקשה אחת – עיצוב – tools/sfx_shir.py'
SOURCES['tziltzal'] = sfx_shir.TZ_SOURCE; NOTES['tziltzal'] = sfx_shir.TZ_NOTE
MIX = {'mochni': (mix_mochni, checks_mochni), 'magrefa': (mix_magrefa, checks_magrefa), 'kriat_hagever': (sfx_gever.mix, sfx_gever.checks),
       'chatzotzrot': (sfx_chatzotzrot.mix, sfx_chatzotzrot.checks),
       'tekia': (lambda m, at, shot_end=None, ref_db=None: sfx_chatzotzrot.mix(m, at, shot_end, pattern='T', ref_db=ref_db), sfx_chatzotzrot.checks),
       'shir_halviim': (sfx_shir.mix, sfx_shir.checks), 'tziltzal': (sfx_shir.mix_tziltzal, sfx_shir.checks_tziltzal)}


def apply_to_video(kind, video, out, at, shot_end=None, report=None, wav=None, shot=None, kbps=128, ref_db=None):
    if kind == 'gate_gadol':
        return G.apply_to_video(video, out, at, shot_end=shot_end, report=report, wav=wav, shot=shot, kbps=kbps, ref_db=ref_db)
    mixf, chkf = MIX[kind]
    music = G.read_audio(video)
    mixed, meta = mixf(music, at, shot_end=shot_end, ref_db=ref_db)
    res = chkf(music, mixed, meta, shot=shot)
    tmp = tempfile.mkdtemp(prefix='sfx_'); raw = os.path.join(tmp, 'mix.f32'); mixed.tofile(raw)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', video, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', f'{kbps}k', '-shortest', '-movflags', '+faststart', out],
                   check=True)
    os.remove(raw); os.rmdir(tmp)
    if wav:
        from scipy.io import wavfile
        wavfile.write(wav, SR, (meta['sfx'] * 0.9 / (np.max(np.abs(meta['sfx'])) + 1e-9)).astype(np.float32))
    rep = {k: v for k, v in meta.items() if k not in ('gain', 'sfx', 'stems')}
    rep.update(checks=res, video=video, out=out, source=SOURCES[kind], design=NOTES[kind] + '; סינתזה מודלית, בלי קובץ קול חיצוני')
    if report: json.dump(rep, open(report, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return rep


def _apply_foley(video, shots, spans, xfade, reps):
    """פולי חי – לפני קולות האירוע, כדי שהם יימדדו מעל המצע ויבליעו אותו (נמצא ב-J4, לילה מו)."""
    # פולי חי (הממציא, לילה מו): "foley": "esh" – מצע אש שנגזר מהבהוב התמונה (tools/foley_live.py), רק בשוט שה-fx שלו כולל אש
    import foley_live as FL
    for k, sh in enumerate(shots):
        if sh.get('foley') != 'esh': continue
        if not FL.FIRE_FX & set(sh.get('fx') or []):
            reps.append({'shot': sh.get('img'), 'kind': 'esh', 'error': 'נחסם: אש רק במקום שיש בו אש – ל-fx של השוט אין אש'}); continue
        st, d = spans[k]; s0 = st + (xfade / 2 if k > 0 else 0.0); end = st + d - xfade / 2
        music = G.read_audio(video)
        mixed, meta = FL.mix(music, s0, end, video); res = FL.checks(music, mixed, meta, shot=(s0, end))
        if not res['fails']:
            tmpd = tempfile.mkdtemp(prefix='foley_'); raw = os.path.join(tmpd, 'mix.f32'); mixed.tofile(raw)
            tmpv = os.path.join(tmpd, 'v.mp4')
            subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', video, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw,
                            '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmpv], check=True)
            os.replace(tmpv, video); os.remove(raw); os.rmdir(tmpd)
        reps.append(dict(shot=sh.get('img'), kind='esh', at=meta['at'], timeline=meta['timeline'], checks=res))
        print('foley', sh.get('img'), 'esh', 'FAIL ' + ', '.join(res['fails']) if res['fails'] else 'PASS', flush=True)


def apply_sfx(video, shots, spans, xfade=1.0, lead=0.35, report_dir=None, day='chol'):
    """לכל שוט עם "sfx" – מוסיף את הקול במקומו (הקובץ מוחלף; התמונה מועתקת). sfx אסור ביום (שופר/חליל בחול) – נחסם בלי שינוי.
    FAIL בבדיקות – הקובץ נשאר כמו שהיה ונרשם."""
    reps = []
    _apply_foley(video, shots, spans, xfade, reps)
    # T-1034: "המוזיקה שלפני" נמדדת פעם אחת, בפסקול שאחרי הפולי ולפני כל קולות האירוע – כך שקול שבא מיד אחרי שקט (hush)
    # של קול אחר אינו נחלש (נמצא ב-J4: מוכני 1–3 ש' אחרי השער יצא חלש ב-5–8 dB)
    base = G.read_audio(video) if any(sh.get('sfx') for sh in shots) else None
    for k, sh in enumerate(shots):
        kind = sh.get('sfx')
        if not kind: continue
        ok, why = allowed(kind, day)
        if not ok:
            reps.append({'shot': sh.get('img'), 'error': 'נחסם: ' + why}); print('sfx', sh.get('img'), kind, 'BLOCKED', why, flush=True); continue
        if kind not in SFX: reps.append({'shot': sh.get('img'), 'error': 'sfx לא מוכר: %s' % kind}); continue
        st, d = spans[k]; s0 = st + (xfade / 2 if k > 0 else 0.0); end = st + d - xfade / 2
        tmp = os.path.splitext(video)[0] + '_sfx%02d.mp4' % k
        rp = os.path.join(report_dir, 'sfx_%s.json' % sh.get('img')) if report_dir else None
        at = s0 + lead; a0 = max(0, int((at - 3) * SR))
        ref_db = _rms_db(base[a0:int(at * SR)]) if base is not None and int(at * SR) > a0 else None
        rep = apply_to_video(kind, video, tmp, at, shot_end=end, report=rp, shot=(s0, end), ref_db=ref_db)
        rep['ref_db'] = None if ref_db is None else round(ref_db, 1)
        rep['shot'] = sh.get('img'); rep['kind'] = kind
        if rep['checks']['fails']: os.remove(tmp)
        else: os.replace(tmp, video)
        reps.append({k2: v for k2, v in rep.items() if k2 in ('shot', 'kind', 'at', 'span', 'kol', 'timeline', 'checks', 'ref_db', 'music_ref_db')})
        print('sfx', sh.get('img'), kind, 'FAIL ' + ', '.join(rep['checks']['fails']) if rep['checks']['fails'] else 'PASS', flush=True)
    if reps:   # T-1022: קובץ צמוד לסרט – post_build_check.sh / jericho_check.py בודקים שכל קול נשמע בסרט הסופי
        try:
            json.dump(dict(video=os.path.basename(video), day=day, reports=reps), open(os.path.splitext(video)[0] + '.sfx.json', 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
        except OSError as e:
            print('sfx: קובץ צמוד לא נכתב', e, flush=True)
    return reps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kind', choices=sorted(SFX) + sorted(INSTRUMENT_DAYS)); ap.add_argument('--video'); ap.add_argument('--out')
    ap.add_argument('--at', type=float); ap.add_argument('--shot_end', type=float); ap.add_argument('--day', default='chol')
    ap.add_argument('--report'); ap.add_argument('--wav')
    ap.add_argument('--check_cues', nargs='?', const=os.path.join(ROOT, 'data', 'sound_map_cues.json'))
    A = ap.parse_args()
    if A.check_cues:
        cues = json.load(open(A.check_cues, encoding='utf-8'))['cues']; f = check_cues(cues, A.day)
        print('\n'.join(f) if f else 'PASS – %d רמזים, אין כלי אסור ביום %s; sfx: %s' % (len(cues), 'חול' if A.day == 'chol' else A.day, ', '.join(sorted({c['sfx'] for c in cues if c.get('sfx')}))))
        sys.exit(1 if f else 0)
    ok, why = allowed(A.kind, A.day)
    if not ok: print('BLOCKED', why); sys.exit(2)
    shot = (A.at - 0.35, A.shot_end) if A.shot_end else None
    rep = apply_to_video(A.kind, A.video, A.out, A.at, shot_end=A.shot_end, report=A.report, wav=A.wav, shot=shot)
    print(json.dumps(rep['checks'], ensure_ascii=False)); print('FAIL' if rep['checks']['fails'] else 'PASS', A.out)
    sys.exit(1 if rep['checks']['fails'] else 0)


if __name__ == '__main__':
    main()
