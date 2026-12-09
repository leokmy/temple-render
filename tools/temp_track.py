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

    checks, stems = [], []
    for i, c in enumerate(cues):
        if c['kind'] == SILENCE_KIND:
            continue
        if c.get('in_narration'):
            checks.append({'id': c['id'], 'check': 'בקריינות', 'status': 'INFO', 'note': 'הדיבור נמצא בנוסח הקריינות – אין שכבת סינתזה'})
            continue
        src, chain, desc = recipe(c)
        gain_db = LEVEL_DB.get(int(c.get('level', 1)), -30)
        stem = os.path.join(stems_dir, f'{i:02d}_{c["id"].replace("#", "_")}.wav')
        delay_ms = int(round(c['t0'] * 1000))
        raw = stem[:-4] + '_raw.wav'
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
    fails = [c for c in checks if c['status'] == 'FAIL']
    rep = {'tool': 'temp_track', 'task': 'T-363', 'cues_file': os.path.relpath(a.cues, ROOT), 'duration': round(total, 2),
           'synth': 'ffmpeg lavfi בלבד (aevalsrc/anoisesrc) – בלי דגימות חיצוניות',
           'level_map_dbfs': LEVEL_DB, 'narration': a.narration or None, 'duck_envelope': duck_env,
           'summary': {s: sum(1 for c in checks if c['status'] == s) for s in ('PASS', 'WARN', 'FAIL', 'INFO')},
           'checks': checks, 'outputs': {'wav': os.path.relpath(mix, ROOT), 'm4a': os.path.relpath(m4a, ROOT), 'video': muxed}}
    json.dump(rep, open(os.path.join(a.out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(rep['summary'], ensure_ascii=False))
    for c in checks:
        if c['status'] in ('FAIL', 'WARN'): print(c)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
