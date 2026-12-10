#!/usr/bin/env python3
# בדיקות ל-foley_live.py (פולי חי – קול האש נגזר מהבהוב התמונה; הממציא, לילה מו). הרצה: python3 -I tools/test_foley_live.py
import os, sys, json, shutil, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import foley_live as F
import sfx_library as L
import gate_sound as G

OK = FAIL = 0
SR = F.SR
TMP = tempfile.mkdtemp(prefix='t_foley_')


def case(name, cond, info=''):
    global OK, FAIL
    if cond: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, info)


def make_video(path, sec=12, fps=25, fire=(4, 9), sky=None, seed=0):
    """סרטון כהה; בחלון fire – "להבה" כתומה קטנה שמהבהבת בהתפרצויות אקראיות; sky – שמיים כתומים רחבים (שמש)."""
    rng = np.random.default_rng(seed); w, h = 160, 90; n = sec * fps
    burst = np.zeros(n)
    for i in rng.choice(n, n // 6, replace=False): burst[i:i + 3] = rng.uniform(0.5, 1)
    frames = np.zeros((n, h, w, 3), np.uint8); frames[...] = (20, 18, 30)
    for i in range(n):
        t = i / fps
        if fire[0] <= t < fire[1]:
            v = 0.55 + 0.45 * burst[i]
            frames[i, 50:60, 70:84] = (int(255 * v), int(170 * v + 40), int(40 * v))
        if sky and sky[0] <= t < sky[1]:
            frames[i, :40, :] = (250, 175, 60)
    t = np.arange(sec * SR) / SR
    x = 0.2 * np.sin(2 * np.pi * 220 * t) + 0.01 * np.random.default_rng(1).standard_normal(len(t))
    np.stack([x, x], 1).astype(np.float32).tofile(f'{TMP}/m.f32')
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps),
                          '-i', '-', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{TMP}/m.f32', '-c:v', 'libx264', '-preset', 'veryfast',
                          '-crf', '12', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', str(sec), path], stdin=subprocess.PIPE)
    p.communicate(frames.tobytes()); assert p.returncode == 0


vid = f'{TMP}/v.mp4'; make_video(vid)
m = G.read_audio(vid)

# 1. ניתוח התמונה
t, br, fl, hot = F.picture_flicker(vid, 4.2, 8.8)
case('picture_flicker: אזור חם קטן אותר (0.1%–15%)', F.HOT_MIN <= hot <= F.HOT_MAX, hot)
case('picture_flicker: ההבהוב משתנה', fl.std() > 0.1, fl.std())
_, _, _, hot0 = F.picture_flicker(vid, 0.5, 3.5)
case('picture_flicker: בלי אש – אין אזור חם', hot0 < F.HOT_MIN, hot0)

# 2. סינתזה: דטרמיניסטית; קצב הפיצוצים עולה עם ההבהוב
x1, c1 = F.synth_fire(4.0, fl, br, seed=3); x2, c2 = F.synth_fire(4.0, fl, br, seed=3)
case('synth_fire דטרמיניסטי', np.array_equal(x1, x2))
_, lo = F.synth_fire(4.0, np.zeros(100), np.ones(100), seed=3); _, hi = F.synth_fire(4.0, np.ones(100), np.ones(100), seed=3)
case('יותר הבהוב – יותר פיצוצים', len(hi) > 4 * max(len(lo), 1), (len(lo), len(hi)))

# 3. מיקס ובדיקות F0–F6 על שוט האש
o, meta = F.mix(m, 4.2, 8.8, vid); r = F.checks(m, o, meta, shot=(4.2, 8.8))
case('שוט אש: אין FAIL', not r['fails'], r)
case('F1: הפיצוצים בסנכרון עם ההבהוב (≥0.4)', r['F1_sync_corr'] >= 0.4, r['F1_sync_corr'])
case('F4: מצע מתחת למוזיקה', -14 <= r['F4_bed_db'] <= -2, r['F4_bed_db'])
# שוט בלי אש – F0 נכשל
o0, m0 = F.mix(m, 0.5, 3.5, vid); r0 = F.checks(m, o0, m0, shot=(0.5, 3.5))
case('שוט בלי אש: F0 נכשל', any('F0' in f for f in r0['fails']))
# שמיים כתומים (שמש) – F0 נכשל (רחב מדי)
v2 = f'{TMP}/sky.mp4'; make_video(v2, fire=(0, 0), sky=(0, 12)); m2 = G.read_audio(v2)
o2, me2 = F.mix(m2, 4.2, 8.8, v2); r2 = F.checks(m2, o2, me2)
case('שמש/שמיים כתומים אינם אש: F0 נכשל', any('F0' in f for f in r2['fails']), me2['hot_frac'])

# 4. apply_sfx: "foley": "esh" רק כשה-fx כולל אש
v3 = f'{TMP}/v3.mp4'; shutil.copy(vid, v3)
reps = L.apply_sfx(v3, [{'img': 'A', 'fx': ['dust']}, {'img': 'K08', 'fx': ['fire', 'firelight'], 'foley': 'esh'}], [(0.0, 4.7), (3.7, 6.0)], 1.0)
case('apply_sfx foley: PASS', len(reps) == 1 and reps[0]['kind'] == 'esh' and not reps[0]['checks']['fails'], reps)
a3 = G.read_audio(v3)
case('apply_sfx foley: הקול השתנה בשוט ולא לפניו', G._rms_db(a3[5 * SR:8 * SR, 0] - m[5 * SR:8 * SR, 0]) > -40 and
     abs(G._rms_db(a3[SR:3 * SR]) - G._rms_db(m[SR:3 * SR])) < 0.5)
case('קובץ צמוד נכתב', os.path.exists(f'{TMP}/v3.sfx.json'))
v4 = f'{TMP}/v4.mp4'; shutil.copy(vid, v4); before = open(v4, 'rb').read()
reps = L.apply_sfx(v4, [{'img': 'A', 'fx': ['rays', 'dust'], 'foley': 'esh'}], [(0.0, 6.0)], 1.0)
case('apply_sfx foley: שוט בלי אש ב-fx – נחסם, הקובץ לא שונה', 'error' in reps[0] and open(v4, 'rb').read() == before, reps)

shutil.rmtree(TMP, ignore_errors=True)
print(f'{OK}/{OK + FAIL}')
sys.exit(1 if FAIL else 0)
