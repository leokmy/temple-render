#!/usr/bin/env python3
# בדיקות ל-gate_sound.py (T-952, קול שער הגדול – תמיד ג,ז–ח; T-1009 – שני זוגות דלתות, מידות ד,א–ב; רמב"ם בית הבחירה ד,ו–ז). הרצה: python3 -I tools/test_gate_sound.py
# T-1170 (הממציא, תחנה 4): תהליך בן עם פלט עברי – '-X utf8' ו-encoding='utf-8', כדי שהבדיקה תרוץ גם ב-Windows; תוכן הבדיקות לא שונה.
import os, sys, json, shutil, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gate_sound as G

OK = FAIL = 0


def case(name, cond, info=''):
    global OK, FAIL
    if cond: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, info)


SR = G.SR
TMP = tempfile.mkdtemp(prefix='t_gate_')


def music(sec=20, amp=0.25, seed=1):
    t = np.arange(int(sec * SR)) / SR; rng = np.random.default_rng(seed)
    x = amp * (np.sin(2 * np.pi * 220 * t) + 0.5 * np.sin(2 * np.pi * 330 * t)) / 1.5 + 0.02 * rng.standard_normal(len(t))
    return np.stack([x, x * 0.9], 1).astype(np.float32)


def make_video(path, sec=14, seg=(4, 10)):
    """סרטון 3 שוטים (צבעים/מרקמים שונים) עם קול; השוט האמצעי – תמונת 'השער' (פסים אנכיים)."""
    from PIL import Image
    w, h = 320, 180
    a = Image.new('RGB', (w, h), (30, 60, 120))
    b = Image.new('RGB', (w, h)); px = b.load()
    for x in range(w):
        for y in range(h): px[x, y] = (200, 150, 40) if (x // 20) % 2 else (40, 30, 10)
    c = Image.new('RGB', (w, h)); px = c.load()
    for x in range(w):
        for y in range(h): px[x, y] = (int(255 * y / h), 80, int(255 * x / w))
    for n, im in enumerate((a, b, c)): im.save(f'{TMP}/i{n}.png')
    d = [seg[0], seg[1] - seg[0], sec - seg[1]]
    lst = f'{TMP}/l.txt'
    with open(lst, 'w') as f:
        for n in range(3): f.write(f"file '{TMP}/i{n}.png'\nduration {d[n]}\n")
        f.write(f"file '{TMP}/i2.png'\n")
    m = music(sec); m.tofile(f'{TMP}/m.f32')
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                    '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{TMP}/m.f32', '-vf', 'fps=25,format=yuv420p',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '192k', '-t', str(sec), path], check=True)
    return f'{TMP}/i1.png'


# 1. ציר הזמן – סדר המשנה בכל משך
for span in (3.2, 4.0, 4.6):
    T = G.timeline(span)
    seq = [T['nagar'][0], T['nagar'][1], T['nagar_clunk'], T['potchot'][0], T['potchot'][1], T['delatot'][0], T['boom']]
    case('timeline סדר %.1f' % span, all(a <= b for a, b in zip(seq, seq[1:])) and seq[0] == 0 and abs(T['boom'] - span) < 1e-9)

# 2. סינתזה: דטרמיניסטית, סופית, מנורמלת
x1, T = G.synth(3.6, seed=3); x2, _ = G.synth(3.6, seed=3); x3, _ = G.synth(3.6, seed=4)
case('synth דטרמיניסטי', np.array_equal(x1, x2))
case('synth זרע אחר – שונה', not np.array_equal(x1, x3))
case('synth סופי ומנורמל', np.isfinite(x1).all() and abs(np.max(np.abs(x1)) - 1) < 1e-3 and x1.shape[1] == 2)
case('synth הד – הזנב גווע', G._rms_db(x1[int((3.6 + 3.5) * SR):int((3.6 + 4.5) * SR), 0]) < G._rms_db(x1[int(3.6 * SR):int(4.0 * SR), 0]) - 25)


def seg_db(x, a, b): return G._rms_db(x[int(a * SR):int(b * SR), 0])


case('הנגר נשמע (≥ −32 dB מול ההלם)', seg_db(x1, 0.1, 0.6) > seg_db(x1, 3.6, 4.0) - 32)
case('ההלם החזק מכולם', seg_db(x1, 3.6, 4.0) >= max(seg_db(x1, 0.1, 0.6), seg_db(x1, 1.6, 3.4)))
case('jericho – הד רחוק מוסיף אנרגיה נמוכה אחרי ההלם',
     seg_db(x1, 3.6 + 0.85, 3.6 + 1.4) > seg_db(G.synth(3.6, seed=3, jericho=False)[0], 3.6 + 0.85, 3.6 + 1.4))

# 2ב. T-1009 – שני זוגות דלתות (pairs=2): ציר הזמן, שני הלמים, הפנימי עמום ובלי הד יריחו
for span in (4.6, 6.05, 7.2):
    T = G.timeline(span, pairs=2)
    seq = [T['nagar'][0], T['nagar_clunk'], T['potchot'][0], T['potchot'][1], T['delatot'][0], T['boom1'], T['delatot2'][0], T['boom']]
    case('T-1009 timeline סדר נגר<פותחות<גניחה<הלם1<גניחה2<הלם2 (%.2f)' % span, all(a < b for a, b in zip(seq, seq[1:])) and abs(T['boom'] - span) < 1e-9)
    case('T-1009 פער 2–3 ש\' (%.2f)' % span, 2.0 - 1e-9 <= T['boom'] - T['boom1'] <= 3.0 + 1e-9, T['boom'] - T['boom1'])
y2, T2 = G.synth(6.05, seed=7, pairs=2)
def thud(x, t):
    p = np.mean(np.square(x[int(t * SR):int((t + 0.4) * SR), 0])) - np.mean(np.square(x[int((t - 0.35) * SR):int((t - 0.05) * SR), 0]))
    return 10 * np.log10(max(p, 1e-24))
case('T-1009 שני הלמים קיימים (כל אחד ≥3 dB מעל מה שלפניו)',
     seg_db(y2, T2['boom1'], T2['boom1'] + 0.4) >= seg_db(y2, T2['boom1'] - 0.35, T2['boom1'] - 0.05) + 3
     and seg_db(y2, T2['boom'], T2['boom'] + 0.4) >= seg_db(y2, T2['boom'] - 0.35, T2['boom'] - 0.05) + 3)
case('T-1009 ההלם השני חזק מן הראשון ב-≥6 dB', thud(y2, T2['boom']) - thud(y2, T2['boom1']) >= 6,
     thud(y2, T2['boom']) - thud(y2, T2['boom1']))
case('T-1009 ההלם הראשון עמום (מעל 250 הרץ < 5%)',
     G._band_frac(y2[int(T2['boom1'] * SR):int((T2['boom1'] + 0.6) * SR), 0], 250, 5000) < 0.05)
y2n, _ = G.synth(6.05, seed=7, pairs=2, jericho=False)
k0, k1 = int((T2['boom1'] + 0.85) * SR), int((T2['boom1'] + 1.4) * SR)
case('T-1009 בלי הד יריחו להלם הראשון', np.allclose(y2[k0:k1] / np.abs(y2).max(), y2n[k0:k1] / np.abs(y2n).max(), atol=0.02)
     and G._rms_db(y2[k0:k1, 0] * np.abs(y2n).max() / np.abs(y2).max() - y2n[k0:k1, 0]) < seg_db(y2, T2['boom1'], T2['boom1'] + 0.4) - 30)
case('T-1009 הד יריחו להלם השני', seg_db(y2, T2['boom'] + 0.85, T2['boom'] + 1.4) > seg_db(y2n, T2['boom'] + 0.85, T2['boom'] + 1.4))
y1, _ = G.synth(3.6, seed=3, pairs=1)
case('T-1009 pairs=1 לא השתנה (synth ברירת מחדל = זוג אחד)', np.array_equal(y1, x1))

# 3. מיקס על מוזיקה סינתטית – כל הבדיקות עוברות (ברירת המחדל: שני זוגות)
m = music(20)
out, meta = G.mix(m, 8.0, shot_end=14.6)
res = G.checks(m, out, meta, shot=(7.6, 14.6))
case('mix: אין FAIL', not res['fails'], res['fails'])
case('mix: pairs=2 ברירת מחדל ו-G8', meta['pairs'] == 2 and res['G8_two_pairs']['boom2_over_boom1'] >= 6 and 2 <= res['G8_two_pairs']['gap'] <= 3, res.get('G8_two_pairs'))
case('mix: span לפי סוף השוט', abs(meta['span'] - (14.6 - 0.55 - 8.0)) < 1e-6, meta['span'])
case('mix: ההלם השני לפני סוף השוט', meta['timeline']['boom'] <= 14.6 and meta['timeline']['boom1'] < meta['timeline']['boom'])
o1, me1 = G.mix(m, 8.0, shot_end=12.6, pairs=1); r1 = G.checks(m, o1, me1, shot=(7.6, 12.6))
case('mix pairs=1: אין FAIL ובלי G8', not r1['fails'] and 'G8_two_pairs' not in r1 and abs(me1['span'] - 4.05) < 1e-6, r1['fails'])
for seed in (1, 4, 7, 21):   # עמידות: G8 עובר בזרעים שונים ובאורכי שוט שונים
    for se in (13.1, 14.6, 15.8):
        oo, mm = G.mix(m, 8.0, shot_end=se, seed=seed); rr = G.checks(m, oo, mm)
        case('G8 seed %d shot_end %.1f' % (seed, se), not any('G8' in f for f in rr['fails']), rr.get('G8_two_pairs'))
case('G2 אופי מתכת/נמוך', res['G2_character']['metal_nagar'] > 2 * res['G2_character']['metal_boom'] and res['G2_character']['low_boom'] > 0.5)
case('G4 בליעה ≤ −12', res['G4_duck_db'] <= -12)
case('G5 שקט ≤ −20', res['G5_hush_db'] <= -20)
case('G6 מחוץ לאירוע – זהה', res['G6_outside_diff'] <= 1e-4)
h0, h1 = meta['duck']['hush']
case('בחלון השקט המוזיקה דוממת (רמת המיקס נמוכה מלפני הרמז)', seg_db(out, h0 + 1.0, h1) < seg_db(m, 5, 7.4) - 6)
out2, meta2 = G.mix(m, 8.0)
case('span ברירת מחדל 7.2 בלי סוף שוט (שני זוגות)', abs(meta2['span'] - 7.2) < 1e-9)
out3, meta3 = G.mix(m, 8.0, shot_end=11.0)
case('span מוגבל מלמטה 4.6', abs(meta3['span'] - 4.6) < 1e-9)
res3 = G.checks(m, out3, meta3, shot=(7.6, 11.0))
case('G3 נכשל כשהשוט קצר מן הקול', any('G3' in f for f in res3['fails']))

# 4. מגביל: מוזיקה חזקה מאוד – בלי קטימה, ומחוץ לאירוע זהה
loud = music(20, amp=0.95)
o4, m4 = G.mix(loud, 8.0, shot_end=12.6, gate_db=12)
r4 = G.checks(loud, o4, m4)
case('G7 בלי קטימה במוזיקה חזקה', r4['G7_peak_dbfs'] <= -0.9, r4['G7_peak_dbfs'])
case('G6 גם עם המגביל', r4['G6_outside_diff'] <= 1e-4)

# 5. מעטפת הבליעה
g, info = G.duck_env(20 * SR, 8.0, 11.0)
at = lambda t: g[int(t * SR)]
case('duck_env: 1 לפני', abs(at(7.0) - 1) < 1e-9)
case('duck_env: −15 dB בזמן השער', abs(20 * np.log10(at(9.5)) + 15) < 0.01)
case('duck_env: −26 dB בשקט', abs(20 * np.log10(at(11.5)) + 26) < 0.01)
case('duck_env: חזרה ל-1', abs(at(info['back_by'] + 0.1) - 1) < 1e-9)
case('duck_env: מונוטוני בחזרה', np.all(np.diff(g[int(12.6 * SR):int(info['back_by'] * SR)]) >= -1e-12))

# 6. סרטון: איתור השוט לפי התמונה, והחלה מקצה לקצה
vid = f'{TMP}/v.mp4'; ref = make_video(vid)
s0, s1, pk = G.locate(vid, ref)
case('locate: חלון השוט האמצעי', abs(s0 - 4) <= 0.25 and abs(s1 - 10) <= 0.25 and pk > 0.9, (s0, s1, pk))
outv = f'{TMP}/o.mp4'; rp = f'{TMP}/r.json'; pn = f'{TMP}/p.png'
rep = G.apply_to_video(vid, outv, s0 + 0.35, shot_end=s1, report=rp, panel_png=pn, shot=(s0, s1))
case('apply_to_video: PASS', not rep['checks']['fails'], rep['checks']['fails'])
probe = lambda p: json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', p],
                                             capture_output=True, text=True, encoding='utf-8', errors='replace').stdout)
pi, po = probe(vid), probe(outv)
case('apply_to_video: אותו משך', abs(float(pi['format']['duration']) - float(po['format']['duration'])) < 0.1)
vi = [s for s in pi['streams'] if s['codec_type'] == 'video'][0]; vo = [s for s in po['streams'] if s['codec_type'] == 'video'][0]
case('apply_to_video: התמונה הועתקה (אותו מספר פריימים וקידוד)', vi['nb_frames'] == vo['nb_frames'] and vi['codec_name'] == vo['codec_name'])
case('apply_to_video: דוח ולוח', os.path.exists(rp) and os.path.exists(pn) and 'תמיד ג,ז' in json.load(open(rp, encoding='utf-8'))['source'])
a_in, a_out = G.read_audio(vid), G.read_audio(outv)
k0, k1 = int((s0 + 1.35) * SR), int((s1 - 0.3) * SR)
case('apply_to_video: הקול השתנה בחלון השער', G._rms_db(a_out[k0:k1, 0] - a_in[k0:k1, 0]) > -40)
case('apply_to_video: לפני השער – אותה רמה (±0.5 dB)', abs(G._rms_db(a_out[SR:3 * SR]) - G._rms_db(a_in[SR:3 * SR])) < 0.5)

# 7. apply_sfx – כמו בבונה הטיזר
v2 = f'{TMP}/v2.mp4'; shutil.copy(vid, v2)
shots = [{'img': 'A'}, {'img': 'K60_gpt', 'sfx': 'gate_gadol'}, {'img': 'C'}]
reps = G.apply_sfx(v2, shots, [(0.0, 4.5), (3.5, 7.0), (9.5, 4.5)], 1.0, report_dir=TMP)   # 7 ש' – כמו K60 בטיזר
case('apply_sfx: שוט אחד, PASS', len(reps) == 1 and reps[0]['shot'] == 'K60_gpt' and not reps[0]['checks']['fails'], reps)
case('apply_sfx: הקובץ הוחלף', G._rms_db(G.read_audio(v2)[5 * SR:9 * SR, 0] - a_in[5 * SR:9 * SR, 0]) > -40)
case('apply_sfx: דוח לשוט', os.path.exists(f'{TMP}/sfx_K60_gpt.json'))
v3 = f'{TMP}/v3.mp4'; shutil.copy(vid, v3); before = open(v3, 'rb').read()
reps = G.apply_sfx(v3, [{'img': 'X', 'sfx': 'shofar'}], [(0.0, 5.0)], 1.0)
case('apply_sfx: sfx לא מוכר – שגיאה, בלי שינוי', 'error' in reps[0] and open(v3, 'rb').read() == before)
reps = G.apply_sfx(v3, [{'img': 'A'}, {'img': 'K60_gpt', 'sfx': 'gate_gadol'}], [(0.0, 4.5), (3.5, 2.0)], 1.0)
case('apply_sfx: שוט קצר מדי – FAIL והקובץ לא שונה', reps[0]['checks']['fails'] and open(v3, 'rb').read() == before)
case('apply_sfx: לא נשאר קובץ ביניים', not any('_sfx' in f for f in os.listdir(TMP)))

# 8. השילוב בבוני הטיזר
here = os.path.dirname(os.path.abspath(__file__))
for t in ('gpt_teaser_splice.py', 'gpt_teaser_live.py'):
    src = open(os.path.join(here, t), encoding='utf-8').read()
    case('שילוב ב-' + t, 'gate_sound.apply_sfx' in src and "sys.path.insert(0, HERE); import gate_sound" in src)

shutil.rmtree(TMP, ignore_errors=True)
print(f'{OK}/{OK + FAIL}')
sys.exit(1 if FAIL else 0)
