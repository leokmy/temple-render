#!/usr/bin/env python3
# בדיקות ל-sfx_library.py (T-993): המוכני (תמיד א,ד; ג,ח; יומא לז,א), המגריפה (תמיד ה,ו; פיה"מ לרמב"ם תמיד ג,ח; ערכין יא,א),
# וחסימת שופר וחליל ביום חול (ערכין ב,ג; תמיד ז,ג; ראש השנה ג,ג–ד). הרצה: python3 -I tools/test_sfx_library.py
# T-1170 (הממציא, תחנה 4): תהליך בן עם פלט עברי – '-X utf8' ו-encoding='utf-8', כדי שהבדיקה תרוץ גם ב-Windows; תוכן הבדיקות לא שונה.
import os, sys, json, shutil, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import sfx_library as L
import gate_sound as G

OK = FAIL = 0
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def case(name, cond, info=''):
    global OK, FAIL
    if cond: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, info)


SR = L.SR
TMP = tempfile.mkdtemp(prefix='t_sfx_')


def music(sec=20, amp=0.25, seed=1):
    t = np.arange(int(sec * SR)) / SR; rng = np.random.default_rng(seed)
    x = amp * (np.sin(2 * np.pi * 220 * t) + 0.5 * np.sin(2 * np.pi * 330 * t)) / 1.5 + 0.02 * rng.standard_normal(len(t))
    return np.stack([x, x * 0.9], 1).astype(np.float32)


def seg_db(x, a, b): return L._rms_db(x[int(a * SR):int(b * SR), 0])


# 1. צירי זמן – הסדר בכל משך
for span in (2.4, 2.8, 3.2):
    T = L.mochni_timeline(span)
    seq = [T['galgal'][0], T['sharsheret'][0], T['mayim'][0], T['atzira']]
    case('mochni timeline סדר %.1f' % span, all(a < b for a, b in zip(seq, seq[1:])) and abs(T['atzira'] - span) < 1e-9 and T['galgal'][1] < T['atzira'])
for kol in (1.6, 3.4):
    T = L.magrefa_timeline(0.5, kol)
    case('magrefa timeline סדר %.1f' % kol, T['zrika'][0] < T['zrika'][1] <= T['nechita'] < T['kol'][0] and abs(T['kol'][1] - T['kol'][0] - kol) < 1e-9)

# 2. סינתזה – דטרמיניסטית, סופית, מנורמלת
for name, f in (('mochni', lambda s: L.synth_mochni(3.0, seed=s)), ('magrefa', lambda s: L.synth_magrefa(0.5, 3.0, seed=s))):
    a, _ = f(3); b, _ = f(3); c, _ = f(4)
    case(name + ' דטרמיניסטי', np.array_equal(a, b))
    case(name + ' זרע אחר – שונה', not np.array_equal(a, c))
    case(name + ' סופי, מנורמל, סטריאו', np.isfinite(a).all() and abs(np.max(np.abs(a)) - 1) < 1e-3 and a.shape[1] == 2)

# 3. אופי המוכני – קול העץ
x, T = L.synth_mochni(3.2)
w = lambda a, b: x[int(a * SR):int(b * SR), 0]
case('mochni: קול העץ – רוב האנרגיה 80–1500 הרץ בחלון הגלגל', L._band_frac(w(0.1, T['mayim'][0]), 80, 1500) > 0.6)
case('mochni: הסיבוב נשמע (≥4 dB)', L.rotation_contrast(w(0, T['mayim'][0]), T['rotation']) >= 4)
case('mochni: רעש בלי סיבוב – נכשל בבדיקת הסיבוב', abs(L.rotation_contrast(np.random.default_rng(0).standard_normal(int(1.5 * SR)), T['rotation'])) < 2)
case('mochni: העצירה החזקה מכולם', seg_db(x, T['atzira'], T['atzira'] + 0.3) > seg_db(x, 0.3, T['mayim'][0]))
case('mochni: העצירה נמוכה (<300 הרץ ≥ 50%)', L._band_frac(w(T['atzira'], T['atzira'] + 0.8), 20, 300) > 0.5)

# 4. אופי המגריפה – עשרה נקבים, קול גדול
y, T2 = L.synth_magrefa(0.5, 3.0)
kolw = y[int((T2['kol'][0] + 0.1) * SR):int(T2['kol'][1] * SR), 0]
case('magrefa: עשרה נקבים – 10 שיאים', L.count_holes(kolw) == 10, L.count_holes(kolw))
case('magrefa: קול טוני (שטוח פחות ממשב הזריקה)', L._flatness(kolw) < 0.5 * L._flatness(y[int(0.05 * SR):int(T2['zrika'][1] * SR), 0]))
one = np.sin(2 * np.pi * 330 * np.arange(2 * SR) / SR)
case('magrefa: צינור אחד – לא עשרה נקבים', L.count_holes(one) < 10)
case('magrefa: הקול חזק מן הנחיתה', seg_db(y, T2['kol'][0] + 0.2, T2['kol'][0] + 1.0) > seg_db(y, T2['nechita'], T2['nechita'] + 0.05) - 3)

# 5. מיקס – כל הבדיקות עוברות (רמות מוזיקה ומשכי שוט שונים, זרעים שונים)
allm = allr = True
for amp in (0.25, 0.8):
    m = music(20, amp)
    for se in (10.9, 12.0, 14.0):
        for sd in (1, 5, 11):
            o, meta = L.mix_mochni(m, 8.0, shot_end=se, seed=sd); r = L.checks_mochni(m, o, meta, shot=(7.6, se))
            if r['fails']: allm = False; print('  mochni', amp, se, sd, r['fails'], r['M2_character'])
            o, meta = L.mix_magrefa(m, 8.0, shot_end=se, seed=sd); r = L.checks_magrefa(m, o, meta, shot=(7.6, se))
            if r['fails']: allr = False; print('  magrefa', amp, se, sd, r['fails'], r['R2_character'])
case('mix_mochni: M1–M7 עוברות (18 מקרים)', allm)
case('mix_magrefa: R1–R7 עוברות (18 מקרים)', allr)
m = music(20)
o, meta = L.mix_mochni(m, 8.0, shot_end=12.0); r = L.checks_mochni(m, o, meta, shot=(7.6, 12.0))
case('mochni: M4 בליעה ≤ −10', r['M4_duck_db'] <= -10); case('mochni: M6 מחוץ לאירוע זהה', r['M6_outside_diff'] <= 1e-4)
o1, meta1 = L.mix_mochni(m, 8.0, shot_end=11.5)
case('mochni: span לפי סוף השוט', abs(meta1['span'] - (11.5 - 0.5 - 8.0)) < 1e-6, meta1['span'])
case('mochni: span מוגבל ל-3.2 בשוט ארוך', abs(meta['span'] - 3.2) < 1e-9)
o2, meta2 = L.mix_mochni(m, 8.0, shot_end=9.0); r2 = L.checks_mochni(m, o2, meta2, shot=(7.6, 9.0))
case('mochni: M3 נכשל בשוט קצר', any('M3' in f for f in r2['fails']))
o, meta = L.mix_magrefa(m, 8.0, shot_end=12.5); r = L.checks_magrefa(m, o, meta, shot=(7.6, 12.5))
case('magrefa: R3 הקול מכסה ≥12 dB', r['R3_over_music_db'] >= 12, r['R3_over_music_db'])
case('magrefa: R4 בליעה ≤ −18', r['R4_duck_db'] <= -18)
case('magrefa: מוזיקה נשמעת שוב אחרי הקול', abs(meta['gain'][int((meta['duck']['back_by'] + 0.1) * SR)] - 1) < 1e-9)
o3, meta3 = L.mix_magrefa(m, 8.0, shot_end=9.5); r3 = L.checks_magrefa(m, o3, meta3, shot=(7.6, 9.5))
case('magrefa: R5 נכשל בשוט קצר', any('R5' in f for f in r3['fails']))
loud = music(20, 0.95)
o4, m4 = L.mix_magrefa(loud, 8.0, shot_end=12.5); r4 = L.checks_magrefa(loud, o4, m4)
case('magrefa: R7 בלי קטימה במוזיקה חזקה, ו-R6', r4['R7_peak_dbfs'] <= -0.9 and r4['R6_outside_diff'] <= 1e-4)

# 6. חסימה: שופר וחליל ביום חול
case('allowed: חליל ביום חול – נחסם', not L.allowed('chalil')[0] and 'ערכין ב,ג' in L.allowed('chalil')[1])
case('allowed: "חליל" בעברית – נחסם', not L.allowed('חליל')[0])
case('allowed: שופר ביום חול – נחסם', not L.allowed('shofar')[0] and 'תמיד ז,ג' in L.allowed('shofar')[1])
case('allowed: חליל בחג – מותר', L.allowed('chalil', 'sukkot')[0])
case('allowed: שופר בראש השנה – מותר', L.allowed('shofar', 'rosh_hashana')[0])
case('allowed: חצוצרה וצלצל ושיר בחול – מותרים', all(L.allowed(k)[0] for k in ('חצוצרה', 'צלצל', 'שיר', 'mochni', 'magrefa', 'gate_gadol')))
cues = json.load(open(os.path.join(ROOT, 'data', 'sound_map_cues.json'), encoding='utf-8'))['cues']
case('check_cues: הרמזים האמיתיים – אין כלי אסור', L.check_cues(cues) == [], L.check_cues(cues))
bad = cues + [dict(id='X_shofar', instrument='שופר'), dict(id='X_chalil', sfx='chalil'), dict(id='X_unknown', sfx='kinor_x')]
f = L.check_cues(bad)
case('check_cues: שופר, חליל ו-sfx לא מוכר – נכשלים', len(f) == 3 and any('X_shofar' in s for s in f) and any('X_unknown' in s for s in f), f)
case('check_cues: אותו שופר בראש השנה – רק ה-sfx הלא מוכר', len(L.check_cues([dict(id='a', instrument='שופר'), dict(id='b', sfx='zz')], 'rosh_hashana')) == 1)

# 7. החיבור לרמזים
by = {c['id']: c for c in cues}
case('רמזים: S04_mochni → mochni', by.get('S04_mochni', {}).get('sfx') == 'mochni')
case('רמזים: S19_magrefa → magrefa', by.get('S19_magrefa', {}).get('sfx') == 'magrefa')
case('רמזים: S11_shaar_gadol → gate_gadol', by.get('S11_shaar_gadol', {}).get('sfx') == 'gate_gadol')
for cid, kind in (('S04_mochni', 'mochni'), ('S19_magrefa', 'magrefa')):
    c = by[cid]; d = c['t1'] - c['t0']
    case('רמזים: %s – זמן הרמז נכנס לשוט של ≥3.5 ש\' סביבו' % cid, c['t0'] >= 0 and d > 0)
cj = json.load(open(os.path.join(ROOT, 'data', 'sound_map_cues.json'), encoding='utf-8'))
case('רמזים: note_t993 ומדיניות יום חול', 'note_t993' in cj and cj.get('day') == 'chol')

# 8. סרטון מקצה לקצה – apply_sfx דרך gate_sound (כמו בבוני הטיזר)
def make_video(path, sec=14):
    from PIL import Image
    for n, col in enumerate([(30, 60, 120), (200, 150, 40), (40, 120, 60)]): Image.new('RGB', (320, 180), col).save(f'{TMP}/i{n}.png')
    with open(f'{TMP}/l.txt', 'w') as f:
        for n, d in enumerate((4, 5, 5)): f.write(f"file '{TMP}/i{n}.png'\nduration {d}\n")
        f.write(f"file '{TMP}/i2.png'\n")
    music(sec).tofile(f'{TMP}/m.f32')
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/l.txt',
                    '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{TMP}/m.f32', '-vf', 'fps=25,format=yuv420p',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '192k', '-t', str(sec), path], check=True)


vid = f'{TMP}/v.mp4'; make_video(vid); a_in = G.read_audio(vid)
v2 = f'{TMP}/v2.mp4'; shutil.copy(vid, v2)
shots = [{'img': 'A'}, {'img': 'K04_kiyor', 'sfx': 'mochni'}, {'img': 'K50b', 'sfx': 'magrefa'}]
reps = G.apply_sfx(v2, shots, [(0.0, 4.5), (3.5, 5.5), (8.0, 6.0)], 1.0, report_dir=TMP)
case('apply_sfx: שני שוטים, PASS', len(reps) == 2 and all(not r['checks']['fails'] for r in reps), [r.get('checks', {}).get('fails') for r in reps])
a2 = G.read_audio(v2)
case('apply_sfx: הקול השתנה בשני החלונות', G._rms_db(a2[5 * SR:7 * SR, 0] - a_in[5 * SR:7 * SR, 0]) > -40 and G._rms_db(a2[9 * SR:11 * SR, 0] - a_in[9 * SR:11 * SR, 0]) > -40)
case('apply_sfx: דוחות עם מקור', 'תמיד א,ד' in json.load(open(f'{TMP}/sfx_K04_kiyor.json', encoding='utf-8'))['source']
     and 'רמב"ם' in json.load(open(f'{TMP}/sfx_K50b.json', encoding='utf-8'))['source'])
v3 = f'{TMP}/v3.mp4'; shutil.copy(vid, v3); before = open(v3, 'rb').read()
reps = G.apply_sfx(v3, [{'img': 'X', 'sfx': 'chalil'}, {'img': 'Y', 'sfx': 'shofar'}], [(0.0, 5.0), (5.0, 5.0)], 1.0)
case('apply_sfx: חליל ושופר בחול – נחסמים, הקובץ לא שונה', all('נחסם' in r.get('error', '') for r in reps) and open(v3, 'rb').read() == before)
case('apply_sfx: לא נשאר קובץ ביניים', not any('_sfx' in f for f in os.listdir(TMP)))
r = subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(ROOT, 'tools', 'sfx_library.py'), '--check_cues'], capture_output=True, text=True, encoding='utf-8', errors='replace')
case('CLI --check_cues: PASS', r.returncode == 0 and 'PASS' in r.stdout, r.stdout + r.stderr)
r = subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(ROOT, 'tools', 'sfx_library.py'), '--kind', 'chalil', '--video', vid, '--out', f'{TMP}/x.mp4', '--at', '5'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
case('CLI: חליל ביום חול – BLOCKED (יציאה 2)', r.returncode == 2 and 'BLOCKED' in r.stdout and not os.path.exists(f'{TMP}/x.mp4'))

shutil.rmtree(TMP, ignore_errors=True)
print(f'{OK}/{OK + FAIL}')
sys.exit(1 if FAIL else 0)
