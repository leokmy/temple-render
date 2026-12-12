#!/usr/bin/env python3
# shir_cue_mix.py – מיקס מונע-רמזים של קטע הניסוך והשיר (T-1102 / T-1114, הממציא, תחנה 2, 10.12.2026).
#
# מניח כל רמז של data/sound_map_cues.json שיש לו "sfx" בזמנו (לא לפי שוט), בחלון זמן נתון, ומפיק wav + דוח.
# זה הגרעין של T-1109 (מיקס מונע-רמזים לסרט המלא) – כאן רק לקטע S25–S26, כדי לשמוע ולבדוק ש:
#   – תקיעה **אחת** לכל פרק ("על כל פרק, תקיעה" – תמיד ז,ג; רמב"ם תמידין ומוספין ו,ז),
#   – צלצל **אחד** ("והקיש בן ארזא בצלצל" – תמיד ז,ג; "והצלצל אחד בלבד" – רמב"ם כלי המקדש ג,ד; ערכין ב,ה),
#   – והשירה על הפרקים של data/shir_shel_yom_film.json (הכתוביות).
# כל קול מיוצר ונבדק בכלי שלו (sfx_library.MIX: בדיקות C / H / Z); ההנמכה של כל קול מחושבת על המצע בלבד, והקולות מסוכמים –
# כך שתקיעת פרק אינה מנמיכה את השירה שאחריה. רמת הייחוס (ref_db) נמדדת פעם אחת במצע (כמו T-1034).
# לפני המיקס רץ nisuch_shir_sync; אם יש בו FAIL – אין מיקס (קוד יציאה 1).
#
# שימוש: python3 tools/shir_cue_mix.py --wav C:/.../shir_cues.wav [--t0 167.5 --t1 187] [--json report.json] [--bed bed.wav]
# דורש scipy (לא bpy). הקובץ המופק אינו נכנס למאגר.
import os, sys, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import nisuch_shir_sync as N

SOURCE = 'תמיד ז,ג; רמב"ם תמידין ומוספין ו,ה–ז; רמב"ם כלי המקדש ג,ד; ערכין ב,ה'


def default_bed(sec, sr, seed=2, db=-24.0):
    """מצע שקט (רחש עזרה מדומה) – רק כדי שתהיה רמת ייחוס; בסרט – הפסקול האמיתי."""
    from scipy import signal
    rng = np.random.default_rng(seed); n = int(sec * sr)
    x = np.stack([signal.lfilter(*signal.butter(2, 900 / (sr / 2)), rng.standard_normal(n)) for _ in range(2)], 1)
    x *= 10 ** (db / 20) / (np.sqrt(np.mean(x ** 2)) + 1e-12)
    return x.astype(np.float32)


def build(cues, film, t0, t1, bed=None, day='chol'):
    """מחזיר (mix, report). הזמנים בדוח – זמני הסרט."""
    import sfx_library as L
    import gate_sound as G
    sr = L.SR
    sync = N.compute(cues, film, day=day)
    rep = dict(tool='shir_cue_mix', task='T-1102', source=SOURCE, window=[t0, t1], sync=sync, events=[])
    if any(r['status'] == 'FAIL' for r in sync):
        rep['error'] = 'nisuch_shir_sync נכשל – אין מיקס'; return None, rep
    if bed is None: bed = default_bed(t1 - t0, sr)
    n = len(bed); gain = np.ones(n); add = np.zeros((n, 2))
    pre = bed[:int(min(3.0, 0.3 * (t1 - t0)) * sr)]; ref_db = float(G._rms_db(pre))
    for c in sorted(cues, key=lambda c: c['t0']):
        kind = c.get('sfx')
        if not kind or not (t0 <= c['t0'] and c['t0'] < t1): continue
        ok, why = L.allowed(kind, day)
        if not ok or kind not in L.MIX:
            rep['events'].append(dict(cue=c['id'], kind=kind, error=why or 'אין מיקס לקול הזה')); continue
        at = float(c['t0']) - t0; mixf, chkf = L.MIX[kind]
        kw = N.shir_kwargs(c, cues, film) if kind == 'shir_halviim' else {}
        out, meta = mixf(bed, at, ref_db=ref_db, **kw)
        res = chkf(bed, out, meta)
        g = meta['gain']; gain = np.minimum(gain, g[:n]); s = meta['sfx']; i = int(at * sr); j = min(n, i + len(s)); add[i:j] += s[:j - i]
        T = {k: ([round(x + t0, 3) for x in v] if isinstance(v, tuple) else (round(v + t0, 3) if k != 'prakim' else v)) for k, v in meta['timeline'].items()}
        rep['events'].append(dict(cue=c['id'], kind=kind, at=round(float(c['t0']), 3), args={k: v for k, v in kw.items()}, timeline=T,
                                  fails=res['fails'], classified=res.get('classified'), level_db=meta['level_db']))
    mix = bed * gain[:, None] + add
    pk = float(np.max(np.abs(mix))); lim = 10 ** (-1.0 / 20)
    if pk > lim: mix *= lim / pk
    ev = N.heard(cues, None, film)
    in_win = lambda e: t0 <= e['t'] < t1
    rep['heard'] = dict(tziltzal=[round(e['t'], 2) for e in ev if e['kind'] == 'tziltzal' and in_win(e)],
                        tekiot_prakim=[round(e['t'], 2) for e in ev if e['kind'] == 'tekia' and in_win(e) and e['cue'].startswith(N.TEK)],
                        shir=[[round(e['t'], 2), round(e['t1'], 2)] for e in ev if e['kind'] == 'shir' and 'perek' in e])
    rep['ref_db'] = round(ref_db, 1); rep['peak_dbfs'] = round(20 * np.log10(np.max(np.abs(mix)) + 1e-12), 2)
    rep['ok'] = all(not e.get('fails') and not e.get('error') for e in rep['events']) and len(rep['heard']['tziltzal']) == 1 and len(rep['heard']['tekiot_prakim']) == 3
    return mix.astype(np.float32), rep


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--wav', required=True); ap.add_argument('--json')
    ap.add_argument('--cues', default=N.CUES); ap.add_argument('--film', default=N.FILM)
    ap.add_argument('--t0', type=float, default=167.5); ap.add_argument('--t1', type=float, default=187.0); ap.add_argument('--bed')
    A = ap.parse_args()
    from scipy.io import wavfile
    d = json.load(open(A.cues, encoding='utf-8')); film = json.load(open(A.film, encoding='utf-8'))
    bed = None
    if A.bed:
        sr_, b = wavfile.read(A.bed); b = b.astype(np.float32) / (32768.0 if b.dtype.kind == 'i' else 1.0)
        bed = (b if b.ndim == 2 else np.stack([b, b], 1))[:int((A.t1 - A.t0) * sr_)]
    mix, rep = build(d['cues'], film, A.t0, A.t1, bed, day=d.get('day', 'chol'))
    if mix is not None: wavfile.write(A.wav, __import__('sfx_library').SR, mix)
    if A.json: json.dump(rep, open(A.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    for e in rep['events']: print(e['cue'], e['kind'], 'FAIL ' + ', '.join(e['fails']) if e.get('fails') else e.get('error') or 'PASS')
    print('נשמע:', json.dumps(rep.get('heard'), ensure_ascii=False))
    print('shir_cue_mix:', 'PASS' if rep.get('ok') else 'FAIL', A.wav if mix is not None else rep.get('error'))
    sys.exit(0 if rep.get('ok') else 1)
