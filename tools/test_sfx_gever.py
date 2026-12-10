#!/usr/bin/env python3
# בדיקות ל-sfx_gever.py (T-1020): "קריאת הגבר" – קול גביני הכרוז, בלי תרנגול (יומא כ,ב כרב; תמיד א,ב; ג,ח; פיה"מ לרמב"ם תמיד ג,ח).
# הרצה: python3 -I tools/test_sfx_gever.py
import os, sys, json, shutil, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import sfx_gever as V
import sfx_library as L
import gate_sound as G

OK = FAIL = 0
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = V.SR
TMP = tempfile.mkdtemp(prefix='t_gever_')


def case(name, cond, info=''):
    global OK, FAIL
    if cond: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, info)


def music(sec=20, amp=0.25, seed=1):
    t = np.arange(int(sec * SR)) / SR; rng = np.random.default_rng(seed)
    x = amp * (np.sin(2 * np.pi * 220 * t) + 0.5 * np.sin(2 * np.pi * 330 * t)) / 1.5 + 0.02 * rng.standard_normal(len(t))
    return np.stack([x, x * 0.9], 1).astype(np.float32)


# 1. ציר הזמן – נשימה ושלוש קריאות (כנגד "עמדו כהנים... ולוים... וישראל...", יומא כ,ב)
for span in (2.4, 3.3, 4.2):
    T = V.gever_timeline(span); k = T['kria']
    case('timeline %.1f: שלוש קריאות בסדר, בלי חפיפה' % span,
         len(k) == 3 and T['neshima'][1] <= k[0][0] and all(p[1] < q[0] for p, q in zip(k, k[1:])) and abs(k[-1][1] - span) < 1e-9)

# 2. סינתזה – דטרמיניסטית, סופית, סטריאו
a, T = V.synth(4.2, seed=3); b, _ = V.synth(4.2, seed=3); c, _ = V.synth(4.2, seed=4)
case('synth דטרמיניסטי', np.array_equal(a, b))
case('synth זרע אחר – שונה', not np.array_equal(a, c))
case('synth סופי, מנורמל, סטריאו', np.isfinite(a).all() and abs(np.max(np.abs(a)) - 1) < 1e-3 and a.shape[1] == 2)
w = lambda x, s, e: x[int(s * SR):int(e * SR), 0]

# 3. אופי: קול אדם אחד, לא תרנגול, בלי מילים
for i, (s, e) in enumerate(T['kria']):
    f, st = V.f0_autocorr(w(a, s + 0.25 * (e - s), e - 0.25 * (e - s)))
    case('קריאה %d: f0 של קול גבר (90–260) והרמוני' % (i + 1), 90 <= f <= 260 and st >= 0.5, (f, st))
allk = np.concatenate([w(a, s, e) for s, e in T['kria']])
case('לא תרנגול: מרכז ספקטרלי < 1200 הרץ', V.centroid(allk) < 1200, V.centroid(allk))
case('בלי עיצורים: מעל 3 קה"ץ < 3%', L._band_frac(allk, 3000, 12000) < 0.03)
case('בלי מילים מובחנות: אין אפנון הברתי (≤ −6 dB)', V.mod_ratio_db(w(a, T['kria'][0][0], T['kria'][-1][1])) <= -6)

# 3ב. בקרה שלילית: "תרנגול" סינתטי ו"דיבור" הברתי – נכשלים בבדיקות האופי
t = np.arange(int(1.2 * SR)) / SR
f0r = 550 * (1 + 0.5 * np.sin(np.pi * t / 1.2))                                   # קריאת תרנגול: גבוהה, עולה ויורדת
rooster = sum(np.sin(k * 2 * np.pi * np.cumsum(f0r) / SR) / k ** 0.7 for k in range(1, 10)) * np.hanning(len(t))
fr, _ = V.f0_autocorr(rooster[int(0.3 * SR):int(0.9 * SR)])
case('בקרה: תרנגול סינתטי נכשל (f0 > 260 או מרכז ≥ 1200)', fr > 260 or V.centroid(rooster) >= 1200, (fr, V.centroid(rooster)))
t2 = np.arange(int(3 * SR)) / SR
speech = np.sin(2 * np.pi * 150 * t2) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 4.5 * t2)))  # הברות ב-4.5 הרץ
case('בקרה: "דיבור" הברתי נכשל ב-K4', V.mod_ratio_db(speech) > -6, V.mod_ratio_db(speech))

# 4. רחוק – הד אחרי הקריאה; "מיריחו" – הד רחוק מוסיף אנרגיה
e3 = T['kria'][-1][1]
case('רחוק: 0.4 ש\' אחרי הקריאה האחרונה – הד בתוך 24 dB', G._rms_db(w(a, e3 + 0.4, e3 + 0.6)) - G._rms_db(w(a, e3 - 0.6, e3 - 0.2)) >= -24)
an, _ = V.synth(4.2, seed=3, jericho=False)
case('jericho: הד רחוק מוסיף אנרגיה אחרי הקריאה',
     G._rms_db(w(a, e3 + 0.7, e3 + 1.3)) - G._rms_db(w(a, 0.3, e3)) > G._rms_db(w(an, e3 + 0.7, e3 + 1.3)) - G._rms_db(w(an, 0.3, e3)))

# 5. מיקס ובדיקות K1–K9
m = music(20)
for se in (None, 12.6, 11.3, 10.9):
    out, meta = V.mix(m, 8.0, shot_end=se)
    res = V.checks(m, out, meta, shot=(7.6, se or 20))
    case('mix shot_end=%s: אין FAIL' % se, not res['fails'], res['fails'])
case('span מוגבל מלמטה 2.4', abs(V.mix(m, 8.0, shot_end=9.0)[1]['span'] - 2.4) < 1e-9)
o3, m3 = V.mix(m, 8.0, shot_end=9.0)
case('K6 נכשל כשהשוט קצר מן הקול', any('K6' in f for f in V.checks(m, o3, m3, shot=(7.6, 9.0))['fails']))
loud = music(20, amp=0.95); o4, m4 = V.mix(loud, 8.0, shot_end=12.6); r4 = V.checks(loud, o4, m4)
case('K9 בלי קטימה במוזיקה חזקה', r4['K9_peak_dbfs'] <= -0.9, r4['K9_peak_dbfs'])
case('K8 מחוץ לאירוע – זהה', r4['K8_outside_diff'] <= 1e-4)

# 6. רישום בספרייה ושילוב ברמז S02
case('sfx_library: kriat_hagever רשום', 'kriat_hagever' in L.SFX and 'kriat_hagever' in L.MIX and 'יומא כ,ב' in L.SOURCES['kriat_hagever'])
case('sfx_library: הערת הדעה האחרת (ר\' שילא – תרנגול)', 'שילא' in L.NOTES['kriat_hagever'])
cues = json.load(open(os.path.join(ROOT, 'data', 'sound_map_cues.json'), encoding='utf-8'))['cues']
s02 = [c for c in cues if c['id'] == 'S02_kriat_hagever']
case('רמז S02_kriat_hagever: sfx kriat_hagever', s02 and s02[0].get('sfx') == 'kriat_hagever', s02)
case('check_cues עובר עם הרמז החדש', not L.check_cues(cues))

# 7. סרטון – apply_sfx מקצה לקצה (כמו בבונה הטיזר)
w_, h_ = 320, 180; sec = 12
m.tofile(f'{TMP}/m.f32')
subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f'color=c=0x203050:s={w_}x{h_}:r=25:d={sec}',
                '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{TMP}/m.f32', '-c:v', 'libx264', '-preset', 'veryfast',
                '-c:a', 'aac', '-b:a', '192k', '-t', str(sec), f'{TMP}/v.mp4'], check=True)
a_in = G.read_audio(f'{TMP}/v.mp4')
reps = L.apply_sfx(f'{TMP}/v.mp4', [{'img': 'A'}, {'img': 'K02_payis', 'sfx': 'kriat_hagever'}], [(0.0, 3.5), (2.5, 6.0)], 1.0, report_dir=TMP)
case('apply_sfx: PASS ודוח', len(reps) == 1 and not reps[0]['checks']['fails'] and os.path.exists(f'{TMP}/sfx_K02_payis.json'), reps)
a_out = G.read_audio(f'{TMP}/v.mp4')
case('apply_sfx: הקול נשמע בחלון השוט', G._rms_db(a_out[4 * SR:7 * SR, 0] - a_in[4 * SR:7 * SR, 0]) > -40)
rep = json.load(open(f'{TMP}/sfx_K02_payis.json', encoding='utf-8'))
case('דוח: מקור והכרעה', 'יומא כ,ב' in rep['source'] and 'בלי תרנגול' in rep['design'])

shutil.rmtree(TMP, ignore_errors=True)
print(f'{OK}/{OK + FAIL}')
sys.exit(1 if FAIL else 0)
