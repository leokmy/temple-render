#!/usr/bin/env python3
# temp_track.py – T-363: פסקול זמני ("temp track") לאנימטיק תמיד של שחר (הממציא, סבב לילה טו, 9.12.2026).
#
# קורא את רשימת הרמזים של מפת הקול (data/sound_map_cues.json, או work/sound_map/cues.json), ומסנתז לכל רמז צליל פשוט
# ב-ffmpeg בלבד (lavfi: aevalsrc/anoisesrc + מסננים) – בלי דגימות, בלי קבצים של אחרים, בלי הוצאה:
#   מגריפה – חבטה עמוקה; שער הגדול/מוכני – חריקת עץ; צלצל – צלצול מתכת; חצוצרה – צליל ארוך (תקיעה-תרועה-תקיעה);
#   שיר – אקורד קולות ממושך (בלי חליל – ערכין ב,ג); קריאה – צליל קול; דיבור – רחש קולות; קול עבודה – רחש/נקישה; אווירה – רחש.
# כל צליל ממוקם בזמנו (adelay) ונבדק בנפרד (stem): תחילת הצליל ±40ms מ-t0.
#
# שקט: רמז מסוג "שקט" משתיק את כל השכבות האחרות בחלונו (עם דהייה של 0.15 ש׳) – בשחיטה ובזריקה אין שום קול (אין דם),
#   וכך גם בפרישת העם (הקטרה) וברגע הסודרין. נבדק במיקס: RMS בחלון השקט מתחת ל-‎-60 dBFS.
# הנמכת הקריינות: כשניתן --narration (קובץ קול של הקריינות), הוא מונמך בכל חלון רמז לפי duck_narration_db.
#   בלי --narration – מעטפת ההנמכה נכתבת לדוח (duck_envelope) לשימוש עתידי, ואין שכבת קריינות (האנימטיק v41 שקט).
#
# פלט (ברירת מחדל work/temp_track/): temp_track.wav (48kHz סטריאו), temp_track.m4a (AAC 160k), report.json.
# --video <mp4> --mux-out <mp4>: מערבב את הפסקול לתוך הווידאו (העתקת וידאו, AAC), באורך הווידאו.
# שימוש: python3 -I tools/temp_track.py [--cues data/sound_map_cues.json] [--out work/temp_track] [--narration n.wav] [--video v.mp4 --mux-out o.mp4]
# קוד יציאה 1 אם בדיקה נכשלה.
import os, sys, json, argparse, subprocess, wave, math
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
LEVEL_DB = {0: -90, 1: -28, 2: -21, 3: -14, 4: -9, 5: -4}   # level 0–5 של מפת הקול ← dBFS שיא בערך
SILENCE_KIND = 'שקט'
SILENCE_DBFS = -60.0
ONSET_TOL = 0.04


def ff(args):
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-loglevel', 'error', '-y'] + args, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('ffmpeg נכשל: ' + r.stderr[-800:])


def harmonics(f, n, decay=0.6, vib=''):
    ph = f'(2*PI*{f}*t{vib})'
    return '+'.join(f'{decay**(k-1):.3f}*sin({k}*{ph})' for k in range(1, n + 1))


def recipe(c):
    """מחזיר (מקור lavfi, שרשרת מסננים, תיאור) לפי סוג הרמז. dur – משך בשניות (לפחות 0.4)."""
    cid, kind, ins = c['id'], c['kind'], c.get('instrument') or ''
    d = max(0.4, c['t1'] - c['t0'])
    env = lambda a, r: f'afade=t=in:d={a},afade=t=out:st={max(0.01, d - r):.3f}:d={r}'
    if 'magrefa' in cid and kind == 'קול עבודה':
        src = f"aevalsrc='(sin(2*PI*(38+30*exp(-8*t))*t)*exp(-2.2*t)+0.35*sin(2*PI*76*t)*exp(-5*t))':s={SR}:d={d:.3f}"
        return src, 'lowpass=f=400,' + env(0.004, 0.3), 'חבטה עמוקה (מגריפה)'
    if 'shaar' in cid or 'mochni' in cid:
        # חריקת עץ: שן מסור נמוך עם גובה משתנה ורעד – ציר כבד
        f0 = 70 if 'shaar' in cid else 120
        src = (f"aevalsrc='(mod(t*{f0}*(1+0.25*sin(2*PI*0.7*t)),1)-0.5)*(0.6+0.4*sin(2*PI*11*t))':s={SR}:d={d:.3f}")
        return src, 'bandpass=f=600:w=900,' + env(0.08, 0.25), 'חריקת עץ (שער/מוכני)'
    if ins == 'צלצל':
        src = (f"aevalsrc='(sin(2*PI*620*t)+0.7*sin(2*PI*1490*t)+0.5*sin(2*PI*2630*t)+0.3*sin(2*PI*3910*t))*exp(-2.6*t)/2.5':s={SR}:d={d:.3f}")
        return src, env(0.002, 0.2), 'צלצול מתכת (צלצל)'
    if ins == 'חצוצרה':
        vib = '+0.004*sin(2*PI*5*t)'
        tone = harmonics(466, 7, 0.62, vib)
        if 'trt' in cid or d > 1.8:
            # תקיעה – תרועה – תקיעה: שלושה חלקים; התרועה – שברים קצרים
            a, b = d * 0.36, d * 0.64
            gate = f"(lt(t,{a:.3f})+between(t,{a:.3f},{b:.3f})*gt(sin(2*PI*7*t),0)+gt(t,{b:.3f}))"
            src = f"aevalsrc='({tone})*{gate}/3':s={SR}:d={d:.3f}"
            return src, 'lowpass=f=4200,' + env(0.03, 0.15), 'חצוצרה: תקיעה-תרועה-תקיעה'
        src = f"aevalsrc='({tone})/3':s={SR}:d={d:.3f}"
        return src, 'lowpass=f=4200,' + env(0.04, 0.2), 'תקיעה ארוכה'
    if ins == 'שיר':
        # שיר הלויים – אקורד קולות ממושך (קולות אדם; בלי חליל ביום חול – ערכין ב,ג)
        chord = '+'.join(f"sin(2*PI*{f}*t+0.6*sin(2*PI*5.2*t))" for f in (147, 220, 294, 370))
        src = f"aevalsrc='({chord})/4*(0.8+0.2*sin(2*PI*0.25*t))':s={SR}:d={d:.3f}"
        return src, 'lowpass=f=2500,' + env(0.8, 1.2), 'אקורד קולות (שיר)'
    if kind == 'קריאה':
        src = f"aevalsrc='({harmonics(196, 10, 0.75, '+0.01*sin(2*PI*5.5*t)')})/4':s={SR}:d={d:.3f}"
        return src, 'bandpass=f=700:w=600,' + env(0.06, 0.4), 'קריאה (צליל קול)'
    if kind == 'דיבור':
        src = f"anoisesrc=c=pink:r={SR}:d={d:.3f}:a=0.8"
        return src, "bandpass=f=900:w=1400,volume='0.5+0.5*sin(2*PI*4.3*t)':eval=frame," + env(0.1, 0.3), 'רחש קולות (דיבור)'
    if kind == 'קול עבודה':
        if 'kiyor' in cid:
            return f"anoisesrc=c=white:r={SR}:d={d:.3f}:a=0.6", 'highpass=f=900,lowpass=f=6000,' + env(0.05, 0.2), 'מים זורמים'
        if 'etzim' in cid:
            src = f"aevalsrc='sin(2*PI*180*t)*exp(-30*mod(t,1.3))':s={SR}:d={d:.3f}"
            return src, 'lowpass=f=900,' + env(0.003, 0.3), 'נקישות עץ'
        if 'machta' in cid or 'gechalim' in cid:
            return f"anoisesrc=c=white:r={SR}:d={d:.3f}:a=0.5", 'bandpass=f=3500:w=2500,' + env(0.02, 0.2), 'גריפת גחלים/מתכת'
        return f"anoisesrc=c=pink:r={SR}:d={d:.3f}:a=0.5", 'lowpass=f=2500,' + env(0.1, 0.3), 'רחש עבודה'
    # אווירה ושאר
    return f"anoisesrc=c=brown:r={SR}:d={d:.3f}:a=0.7", 'lowpass=f=900,' + env(min(0.8, d / 3), min(1.0, d / 3)), 'רחש אווירה'


# ---------------------------------------------------------------------------------------------------------------
# T-369 (הממציא, לילה טז): שכבת "שיר" מלאה – במקום אקורד אחד, הרכב הלויים כפי שהמשנה מונה אותו:
#   12 קולות (ערכין ב,ו: "אין פוחתין משנים עשר לוים עומדין על הדוכן" – לא אומת), שונים בגובה ובכניסה;
#   9 כינורות בפריטה מסונתזת (ערכין ב,ה: "אין פוחתין מתשעה כנורות" – לא אומת);
#   2 נבלים נמוכים (ערכין ב,ג: "אין פוחתין משני נבלים" – לא אומת);
#   צלצל אחד (ערכין ב,ה: "והצלצל לבד" – לא אומת) – אם יש במפת הקול רמז צלצל נפרד (בן ארזא, תמיד ז,ג) הוא הצלצל
#   האחד, ובתוך השיר אין צלצל נוסף; אחרת – הקשה אחת בראש השיר;
#   בלי חליל ביום חול (ערכין ב,ג: החליל מכה לפני המזבח שנים עשר יום בשנה – אומת);
#   "עיקר השירה בפה" (רמב"ם כלי המקדש ג,ג – לא אומת): הקולות מעל הכלים ב-6dB (RMS).
# בכל פרק (רמזי tekiot_prakim בתוך חלון השיר) הקולות נחים רגע – "הגיעו לפרק, תקעו" (תמיד ז,ג).
# הסינתזה ב-numpy (חיבורי הרמוניות), דטרמיניסטית (seed קבוע) – בלי דגימות חיצוניות.
SHIR_VOICES, SHIR_KINNOROT, SHIR_NEVALIM, SHIR_TZILTZAL, SHIR_CHALIL = 12, 9, 2, 1, 0
SHIR_VOICE_OVER_DB = 6.0
# סולם (דורי על ר) – מדרגות בחצאי טונים מ-D3 (146.8Hz); כל קול שר את הלחן בגובה אחר (אוקטבה/קווינטה/טרצה) – הטרופוניה
SHIR_MELODY = [0, 2, 3, 5, 7, 5, 3, 2, 0, 3, 2, 0]          # מדרגה לכל צעד (בחצאי טונים)
SHIR_VOICE_OFFS = [0, 0, 7, 7, 12, -5, -5, 3, 10, 0, 12, -12]   # גובה הקול ביחס ללחן (12 קולות שונים: בס–טנור)


def _pluck(t, f, decay, n=10, bright=0.35):
    """פריטת מיתר: סכום הרמוניות דועכות (הרמוניה גבוהה דועכת מהר) – קירוב ל-Karplus-Strong, וקטורי."""
    y = np.zeros_like(t)
    for k in range(1, n + 1):
        if f * k > SR / 2.2: break
        y += (bright ** (k - 1) + 0.15 / k) * np.sin(2 * np.pi * f * k * t) * np.exp(-t * decay * (1 + 0.45 * (k - 1)))
    return y * (t >= 0)


def shir_ensemble(c, cues):
    """מחזיר (אות מונו, מטא-נתונים של השכבות) לרמז השיר."""
    d = max(0.4, c['t1'] - c['t0'])
    n = int(round(d * SR)); t = np.arange(n) / SR
    rng = np.random.default_rng(369)
    prakim = sorted(x['t0'] - c['t0'] for x in cues if 'prakim' in x['id'] and c['t0'] <= x['t0'] < c['t1'])
    # שער פרקים: הקולות נחים 0.35 ש׳ לפני כל תקיעה ועד סופה
    gate = np.ones(n)
    for p in prakim:
        gate = np.minimum(gate, np.clip(np.maximum((p - 0.35 - t) / 0.12, (t - p - 0.9) / 0.12), 0, 1))
    step = d / len(SHIR_MELODY)
    base = 146.83
    layers = []
    mel = np.array(SHIR_MELODY, float)[np.minimum(len(SHIR_MELODY) - 1, (t / step).astype(int))]
    k = int(0.06 * SR); cs = np.concatenate([[0], np.cumsum(mel)])        # גלישה רכה בין מדרגות (ממוצע נע)
    lo = np.clip(np.arange(n) - k // 2, 0, n); hi = np.clip(np.arange(n) + k // 2, 0, n)
    mel = (cs[hi] - cs[lo]) / np.maximum(1, hi - lo)
    # --- 12 קולות ---
    voices = np.zeros(n)
    for v in range(SHIR_VOICES):
        entry = 0.0 if v == 0 else float(rng.uniform(0.15, 1.6))       # כניסות מדורגות
        det = float(rng.uniform(-0.012, 0.012))                          # סטייה קטנה בכיוון – קולות אדם
        vr, vd = float(rng.uniform(4.6, 6.0)), float(rng.uniform(0.006, 0.012))
        semis = mel + SHIR_VOICE_OFFS[v]
        f = base * 2 ** (semis / 12) * (1 + det) * (1 + vd * np.sin(2 * np.pi * vr * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = np.zeros(n)
        f_mean = float(np.mean(f))
        for h in range(1, 14):                                               # תנועה "א": פורמנטים ~700/1150/2600Hz
            fh = f_mean * h
            amp = (np.exp(-((fh - 700) / 260) ** 2) + 0.6 * np.exp(-((fh - 1150) / 300) ** 2)
                   + 0.25 * np.exp(-((fh - 2600) / 500) ** 2) + 0.08 / h)
            y += amp * np.sin(h * ph)
        env = np.clip((t - entry) / 0.25, 0, 1) * np.clip((d - t) / 0.9, 0, 1) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.3 * t + v))
        y = y * env / (np.max(np.abs(y)) or 1)
        voices += y
        layers.append({'layer': 'קול', 'n': v + 1, 'entry_s': round(entry, 2), 'pitch_hz': round(base * 2 ** (SHIR_VOICE_OFFS[v] / 12) * (1 + det), 1)})
    voices *= gate
    # --- 9 כינורות: פריטות בקצב הלחן, כל כינור בגובה ובהיסט משלו ---
    instr = np.zeros(n)
    for kk in range(SHIR_KINNOROT):
        off = [12, 19, 24, 15, 12, 17, 24, 19, 22][kk]
        lag = float(rng.uniform(0, 0.12)); every = [1, 2, 1, 2, 1, 3, 2, 1, 2][kk]
        for i in range(0, len(SHIR_MELODY), every):
            t0 = i * step + lag
            if t0 >= d - 0.1: continue
            f = base * 2 ** ((SHIR_MELODY[i] + off) / 12)
            instr += 0.55 * _pluck(t - t0, f, decay=3.2, n=9, bright=0.42)
        layers.append({'layer': 'כינור', 'n': kk + 1, 'pitch_hz': round(base * 2 ** (off / 12), 1), 'every_steps': every})
    # --- 2 נבלים נמוכים: מיתר נמוך ארוך בתחילת כל פרק ---
    for kk in range(SHIR_NEVALIM):
        f = base * 2 ** ([-12, -5][kk] / 12)
        starts = [0.0] + [p + 0.9 for p in prakim if p + 0.9 < d - 0.3]
        for s in starts:
            instr += 1.3 * _pluck(t - s - 0.05 * kk, f, decay=0.9, n=8, bright=0.55)
        layers.append({'layer': 'נבל', 'n': kk + 1, 'pitch_hz': round(f, 1), 'strikes': len(starts)})
    # --- צלצל: אחד בלבד ---
    ext = [x['id'] for x in cues if x.get('instrument') == 'צלצל']
    if ext:
        layers.append({'layer': 'צלצל', 'n': 1, 'external_cue': ext[0], 'note': 'הצלצל של בן ארזא (תמיד ז,ג) – רמז נפרד; אין צלצל נוסף בתוך השיר'})
    else:
        tz = sum(a * np.sin(2 * np.pi * fq * t) for a, fq in ((1, 620), (0.7, 1490), (0.5, 2630), (0.3, 3910))) * np.exp(-2.6 * t)
        instr += 0.6 * tz
        layers.append({'layer': 'צלצל', 'n': 1, 'external_cue': None})
    # יחס: הקולות מעל הכלים ב-6dB (RMS) – עיקר השירה בפה
    rv = float(np.sqrt(np.mean(voices ** 2))) or 1e-9
    ri = float(np.sqrt(np.mean(instr ** 2))) or 1e-9
    instr *= (rv / ri) * 10 ** (-SHIR_VOICE_OVER_DB / 20)
    ri2 = float(np.sqrt(np.mean(instr ** 2))) or 1e-9
    y = voices + instr
    a = min(int(0.02 * SR), n); y[:a] *= np.linspace(0, 1, a)
    meta = {'layers': layers, 'counts': {'קולות': SHIR_VOICES, 'כינורות': SHIR_KINNOROT, 'נבלים': SHIR_NEVALIM,
                                          'צלצל': 1, 'חליל': SHIR_CHALIL},
            'voices_over_instruments_db': round(20 * math.log10(rv / ri2), 2), 'prakim_rests_s': [round(p, 2) for p in prakim]}
    return y.astype(np.float32), meta


def write_wav(p, x):
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x / (np.max(np.abs(x)) or 1) * 0.9, -1, 1) * 32767).astype('<i2').tobytes())


def read_wav(p):
    with wave.open(p, 'rb') as w:
        n, ch = w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype='<i2').astype(np.float32) / 32768.0
    return a.reshape(-1, ch).mean(axis=1)


def dbfs(x):
    r = float(np.sqrt(np.mean(x ** 2))) if len(x) else 0.0
    return -120.0 if r <= 1e-6 else 20 * math.log10(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cues', default=os.path.join(ROOT, 'data', 'sound_map_cues.json'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'work', 'temp_track'))
    ap.add_argument('--narration')
    ap.add_argument('--video')
    ap.add_argument('--mux-out')
    ap.add_argument('--duration', type=float)
    ap.add_argument('--shir', choices=['full', 'chord'], default='full', help='full – הרכב הלויים (T-369); chord – האקורד של v1')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    stems_dir = os.path.join(a.out, 'stems'); os.makedirs(stems_dir, exist_ok=True)
    cues = json.load(open(a.cues, encoding='utf-8'))['cues']
    total = a.duration
    if not total and a.video:
        total = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.video]).decode())
    total = total or (max(c['t1'] for c in cues) + 1.0)

    silences = [(c['t0'], c['t1'], c['id']) for c in cues if c['kind'] == SILENCE_KIND]
    # מסנן השתקה: בכל חלון שקט עוצמה 0 (עם דהייה של 0.15 ש׳ בצדדים)
    def mute_expr():
        if not silences: return '1'
        parts = [f"clip(max((({s0}-t)/0.15),((t-{s1}+0.1)/0.1)),0,1)" for s0, s1, _ in silences]
        return '*'.join(parts)
    MUTE = f"volume='{mute_expr()}':eval=frame"

    checks, stems, shir_meta = [], [], []
    for i, c in enumerate(cues):
        if c['kind'] == SILENCE_KIND:
            continue
        if c.get('in_narration'):
            checks.append({'id': c['id'], 'check': 'בקריינות', 'status': 'INFO', 'note': 'הדיבור נמצא בנוסח הקריינות – אין שכבת סינתזה'})
            continue
        gain_db = LEVEL_DB.get(int(c.get('level', 1)), -30)
        stem = os.path.join(stems_dir, f'{i:02d}_{c["id"].replace("#", "_")}.wav')
        delay_ms = int(round(c['t0'] * 1000))
        raw = stem[:-4] + '_raw.wav'
        if c.get('instrument') == 'שיר' and a.shir == 'full':
            y, meta = shir_ensemble(c, cues); write_wav(raw, y)
            desc = 'הרכב הלויים: 12 קולות, 9 כינורות, 2 נבלים, צלצל אחד (שיר)'
            shir_meta.append(dict(meta, id=c['id']))
        else:
            src, chain, desc = recipe(c)
            ff(['-f', 'lavfi', '-i', src, '-af', chain, '-ar', str(SR), '-ac', '1', raw])
        r = read_wav(raw); pk = float(np.max(np.abs(r))) or 1.0
        g = gain_db - 20 * math.log10(pk)          # נרמול שיא, ואז רמת הרמז
        ff(['-i', raw, '-af',
            f'volume={g:.2f}dB,adelay={delay_ms}|{delay_ms},apad,atrim=0:{total:.3f},aformat=channel_layouts=stereo,{MUTE}',
            '-ar', str(SR), '-ac', '2', stem])
        os.remove(raw)
        x = read_wav(stem)
        nz = np.flatnonzero(np.abs(x) > 0.01 * float(np.max(np.abs(x)) or 1))   # ‎-40dB מן השיא של הרמז
        onset = nz[0] / SR if len(nz) else None
        # רמז שמתחיל בתוך חלון שקט – נשמע רק בסוף השקט (למשל רחש האברים אחרי הזריקה)
        expect = c['t0']
        for s0, s1, _ in silences:
            if s0 <= expect < s1: expect = s1 - 0.1   # עליית ההשתקה – 0.1 ש׳
        tol = ONSET_TOL + (0.1 if expect != c['t0'] else 0)
        ok = onset is not None and abs(onset - expect) <= tol
        st = 'PASS' if ok else 'FAIL'
        checks.append({'id': c['id'], 'check': 'T1 תחילת הצליל בזמנו', 'status': st, 't0': c['t0'], 'expected': round(expect, 3),
                       'onset': None if onset is None else round(float(onset), 3), 'sound': desc, 'level_dbfs': round(dbfs(x[int(c['t0'] * SR):int(max(c['t1'], c['t0'] + 0.4) * SR)]), 1)})
        stems.append(stem)

    mix = os.path.join(a.out, 'temp_track.wav')
    ins = sum((['-i', s] for s in stems), [])
    n = len(stems)
    fc = ''.join(f'[{k}:a]' for k in range(n)) + f'amix=inputs={n}:normalize=0:duration=longest,alimiter=limit=0.89[m]'
    extra_inputs, duck_env = [], []
    for c in cues:
        if c.get('duck_narration_db', 0) < 0:
            duck_env.append({'t0': c['t0'], 't1': max(c['t1'], c['t0'] + 0.4), 'db': c['duck_narration_db'], 'id': c['id']})
    if a.narration:
        vol = ','.join(f"volume={e['db']}dB:enable='between(t,{e['t0']},{e['t1']})'" for e in duck_env) or 'anull'
        extra_inputs = ['-i', a.narration]
        fc = fc.replace('[m]', '[fx]') + f';[{n}:a]aformat=channel_layouts=stereo,aresample={SR},{vol}[nar];[fx][nar]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89[m]'
    ff(ins + extra_inputs + ['-filter_complex', fc, '-map', '[m]', '-t', f'{total:.3f}', '-ar', str(SR), mix])
    m4a = os.path.join(a.out, 'temp_track.m4a')
    ff(['-i', mix, '-c:a', 'aac', '-b:a', '160k', m4a])

    x = read_wav(mix)
    for s0, s1, sid in silences:
        lvl = dbfs(x[int((s0 + 0.15) * SR):int(max(s0 + 0.2, s1 - 0.15) * SR)])
        checks.append({'id': sid, 'check': 'T2 שקט מלא (אין דם; פרישה; סודרין)', 'status': 'PASS' if lvl < SILENCE_DBFS else 'FAIL', 'mix_dbfs': round(lvl, 1)})
    peak = float(np.max(np.abs(x)))
    checks.append({'id': 'mix', 'check': 'T3 שיא המיקס מתחת ל-‎-1 dBFS', 'status': 'PASS' if peak < 0.9 else 'FAIL', 'peak': round(peak, 3)})
    # T4: קול חזק (level 5) נשמע ברור מעל האווירה – לפחות ‎-24 dBFS בחלונו
    for c in cues:
        if int(c.get('level', 0)) == 5:
            lvl = dbfs(x[int(c['t0'] * SR):int(max(c['t1'], c['t0'] + 0.4) * SR)])
            checks.append({'id': c['id'], 'check': 'T4 קול חזק בולט', 'status': 'PASS' if lvl > -24 else 'WARN', 'mix_dbfs': round(lvl, 1)})
    # T5: אין כלי שיר לפני הניסוך (תמיד ז,ג) – אף צליל צלצל/שיר לפני t0 של רמז החצוצרות בנסכים
    nes = [c['t0'] for c in cues if c.get('station') == 'nesachim']
    if nes:
        early = [c['id'] for c in cues if (c.get('instrument') in ('צלצל', 'שיר')) and c['t0'] < min(nes)]
        checks.append({'id': 'order', 'check': 'T5 צלצל ושיר רק מן הניסוך (תמיד ז,ג)', 'status': 'FAIL' if early else 'PASS', 'early': early})

    muxed = None
    if a.video and a.mux_out:
        ff(['-i', a.video, '-i', m4a, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k',
            '-shortest', '-movflags', '+faststart', a.mux_out])
        muxed = {'path': a.mux_out, 'bytes': os.path.getsize(a.mux_out)}
        checks.append({'id': 'mux', 'check': 'T6 קובץ הווידאו עד 10MB', 'status': 'PASS' if muxed['bytes'] < 10e6 else 'FAIL', 'bytes': muxed['bytes']})

    # T7: רמז שנמשך אחרי סוף הווידאו – ייחתך (למשל התקיעה השלישית של השיר)
    cut = [c['id'] for c in cues if c['t1'] > total + 0.05 and c['kind'] != SILENCE_KIND]
    checks.append({'id': 'end', 'check': 'T7 כל הרמזים בתוך אורך הווידאו', 'status': 'WARN' if cut else 'PASS', 'cut': cut, 'duration': round(total, 2)})
    # T8 (T-369): שכבות השיר – 12 קולות, 9 כינורות, 2 נבלים, צלצל אחד בכל הפסקול, בלי חליל, קולות מעל הכלים ב-6dB
    shir_cues = [c for c in cues if c.get('instrument') == 'שיר']
    if shir_cues:
        if a.shir != 'full':
            checks.append({'id': 'shir', 'check': 'T8 שכבות השיר', 'status': 'WARN', 'note': 'מצב chord – אקורד אחד (v1)'})
        for m in shir_meta:
            cnt = {k: sum(1 for L in m['layers'] if L['layer'] == k) for k in ('קול', 'כינור', 'נבל', 'צלצל', 'חליל')}
            tz_total = sum(1 for c in cues if c.get('instrument') == 'צלצל') + sum(1 for L in m['layers'] if L['layer'] == 'צלצל' and not L.get('external_cue'))
            chalil = [c['id'] for c in cues if c.get('instrument') == 'חליל'] + [L for L in m['layers'] if L['layer'] == 'חליל']
            pitches = {L['pitch_hz'] for L in m['layers'] if L['layer'] == 'קול'}
            entries = {L['entry_s'] for L in m['layers'] if L['layer'] == 'קול'}
            conds = {'12 קולות': cnt['קול'] == 12, '9 כינורות': cnt['כינור'] == 9, '2 נבלים': cnt['נבל'] == 2,
                     'צלצל אחד': tz_total == 1, 'בלי חליל': not chalil,
                     'קולות שונים בגובה': len(pitches) == 12, 'קולות שונים בכניסה': len(entries) == 12,
                     'הקולות מעל הכלים 6dB': m['voices_over_instruments_db'] >= SHIR_VOICE_OVER_DB - 0.5}
            checks.append({'id': m['id'], 'check': 'T8 שכבות השיר (ערכין ב,ג–ו; רמב"ם כלי המקדש ג,ג)',
                           'status': 'PASS' if all(conds.values()) else 'FAIL',
                           'failed': [k for k, v in conds.items() if not v], 'counts': cnt, 'tziltzal_total': tz_total,
                           'voices_over_instruments_db': m['voices_over_instruments_db'], 'prakim_rests_s': m['prakim_rests_s']})
    fails = [c for c in checks if c['status'] == 'FAIL']
    rep = {'tool': 'temp_track', 'task': 'T-363; T-369 (שכבת השיר)', 'cues_file': os.path.relpath(a.cues, ROOT), 'duration': round(total, 2),
           'synth': 'ffmpeg lavfi בלבד (aevalsrc/anoisesrc) – בלי דגימות חיצוניות',
           'level_map_dbfs': LEVEL_DB, 'narration': a.narration or None, 'duck_envelope': duck_env,
           'summary': {s: sum(1 for c in checks if c['status'] == s) for s in ('PASS', 'WARN', 'FAIL', 'INFO')},
           'shir_layers': shir_meta, 'checks': checks, 'outputs': {'wav': os.path.relpath(mix, ROOT), 'm4a': os.path.relpath(m4a, ROOT), 'video': muxed}}
    json.dump(rep, open(os.path.join(a.out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(rep['summary'], ensure_ascii=False))
    for c in checks:
        if c['status'] in ('FAIL', 'WARN'): print(c)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
