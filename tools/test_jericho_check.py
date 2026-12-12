#!/usr/bin/env python3
# בדיקות ל-jericho_check.py (T-1022, "שקט ליריחו" – תמיד ג,ח; ערכין ב,ג; תמיד ז,ג; ראש השנה ג,ג–ד).
# הרצה: python3 -I tools/test_jericho_check.py
# T-1170 (הממציא, תחנה 4): תהליך בן עם פלט עברי – '-X utf8' ו-encoding='utf-8', כדי שהבדיקה תרוץ גם ב-Windows; תוכן הבדיקות לא שונה.
import os, sys, json, copy, shutil, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import jericho_check as J
import sfx_library as L
import gate_sound as G

OK = FAIL = 0
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix='t_jer_')
SR = G.SR


def case(name, cond, info=''):
    global OK, FAIL
    if cond: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, info)


D = json.load(open(os.path.join(ROOT, 'data', 'sound_map_cues.json'), encoding='utf-8')); cues = D['cues']

# 1. הרמזים של הסרט – תקינים, שישה קולות יום החול
r = J.check_cues(cues, D.get('day', 'chol'))
case('הסרט: אין J1 ואין J3', not r['J1'] and not r['J3'], (r['J1'], r['J3']))
case('הסרט: ששת קולות יום החול שבתמיד ג,ח מופיעים', set(r['present']) == {'shaar_gadol', 'magrefa', 'mochni', 'gevini', 'tziltzal', 'shir'}, r['present'])
case('רשימת תמיד ג,ח – 9 קולות בסדר המשנה, 3 אינם ביום חול',
     [i['key'] for i in J.JERICHO][:4] == ['shaar_gadol', 'magrefa', 'mochni', 'gevini'] and sum(1 for i in J.JERICHO if not i['chol']) == 3)
case('קולות אסורים – עם מקור', all(i.get('why') for i in J.JERICHO if not i['chol']))

# 2. J1 – קול מיריחו ברמה נמוכה
c2 = copy.deepcopy(cues)
for c in c2:
    if c['id'] == 'S04_mochni': c['level'] = 3
r = J.check_cues(c2)
case('J1: מוכני ברמה 3 – נכשל', any('S04_mochni' in f for f in r['J1']) and not r['J3'])
c2 = copy.deepcopy(cues)
for c in c2:
    if c['id'] == 'S25_tziltzal': c['jericho'] = False
case('J1: צלצל בלי jericho – נכשל', any('S25_tziltzal' in f for f in J.check_cues(c2)['J1']))

# 3. J3 – שופר, חליל והזכרת השם ביום חול
for extra, nm in [(dict(id='X_shofar', kind='כלי', instrument='שופר', level=4, label='תקיעת שופר', jericho=True), 'שופר בכלי'),
                  (dict(id='X_chalil', kind='קול עבודה', instrument=None, level=3, label='קול החליל מן הדוכן', jericho=True), 'חליל בתיאור'),
                  (dict(id='X_sfx', kind='כלי', instrument=None, level=4, label='x', sfx='shofar', jericho=True), 'sfx shofar'),
                  (dict(id='X_shem', kind='דיבור', instrument=None, level=3, label='כהן גדול מזכיר את השם', jericho=True), 'הזכרת השם')]:
    r = J.check_cues(cues + [extra])
    case('J3: ' + nm + ' – נכשל', any(extra['id'] in f for f in r['J3']), r['J3'])
r = J.check_cues(cues + [dict(id='X_ok', kind='אווירה', instrument=None, level=1, label='בוקר – בלי שופר ובלי חליל', jericho=False)])
case('J3: "בלי שופר ובלי חליל" – מותר', not r['J3'], r['J3'])
r = J.check_cues(cues + [dict(id='X_rh', kind='כלי', instrument='שופר', level=4, label='שופר', jericho=True)], day='rosh_hashana')
case('J3: שופר בראש השנה – מותר', not any('X_rh' in f for f in r['J3']), r['J3'])
case('רמז שקט שמזכיר צלצל אינו נחשב לקול', 'S25_sudarin' not in J.check_cues(cues)['present'].get('tziltzal', []))

# 4. CLI – קוד יציאה 2 על J3
bad = dict(D); bad['cues'] = cues + [dict(id='X_shofar', kind='כלי', instrument='שופר', level=4, label='שופר', jericho=True)]
json.dump(bad, open(f'{TMP}/bad.json', 'w', encoding='utf-8'), ensure_ascii=False)
p = subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(ROOT, 'tools', 'jericho_check.py'), '--cues', f'{TMP}/bad.json'], capture_output=True, text=True, encoding='utf-8', errors='replace')
case('CLI: J3 – קוד יציאה 2', p.returncode == 2 and 'J3' in p.stdout, p.stdout)
p = subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(ROOT, 'tools', 'jericho_check.py'), '--out', TMP], capture_output=True, text=True, encoding='utf-8', errors='replace')
case('CLI: הסרט – PASS, קוד 0, דוח', p.returncode == 0 and os.path.exists(f'{TMP}/jericho_check.json'), p.stdout)

# 5. J4 – סרטון: apply_sfx כותב קובץ צמוד, וכל קול נשמע בסרט הסופי
t = np.arange(36 * SR) / SR; rng = np.random.default_rng(1)
x = 0.25 * (np.sin(2 * np.pi * 220 * t) + 0.5 * np.sin(2 * np.pi * 330 * t)) / 1.5 + 0.02 * rng.standard_normal(len(t))
np.stack([x, x * 0.9], 1).astype(np.float32).tofile(f'{TMP}/m.f32')
vid = f'{TMP}/v.mp4'
subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'color=c=0x203050:s=320x180:r=25:d=36',
                '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{TMP}/m.f32', '-c:v', 'libx264', '-preset', 'veryfast',
                '-c:a', 'aac', '-b:a', '192k', '-t', '36', vid], check=True)
# שוטים מרווחים כמו בטיזר (קול צמוד לשקט של קול אחר – ראה T-1029)
shots = [{'img': 'A'}, {'img': 'K02', 'sfx': 'kriat_hagever'}, {'img': 'B'}, {'img': 'K60', 'sfx': 'gate_gadol'}, {'img': 'C'}, {'img': 'K04', 'sfx': 'mochni'}]
reps = L.apply_sfx(vid, shots, [(0.0, 3.0), (2.0, 6.0), (7.0, 4.0), (10.0, 7.0), (16.0, 10.0), (25.0, 6.0)], 1.0)
sj = f'{TMP}/v.sfx.json'
case('apply_sfx: קובץ צמוד נכתב', os.path.exists(sj) and len(json.load(open(sj, encoding='utf-8'))['reports']) == 3)
j4 = J.check_video(vid, sj)
case('J4: שלושה קולות – כולם PASS ונשמעים', len(j4) == 3 and all(r['ok'] for r in j4), j4)
p = subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(ROOT, 'tools', 'jericho_check.py'), '--video', vid], capture_output=True, text=True, encoding='utf-8', errors='replace')
case('CLI --video: J4 3/3', p.returncode == 0 and 'J4 3/3' in p.stdout, p.stdout)
silent = f'{TMP}/silent.mp4'
subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', vid, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{TMP}/m.f32',
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-t', '36', silent], check=True)
j4s = J.check_video(silent, sj)
case('J4: סרט שהקולות הוסרו ממנו (מוזיקה בלבד) – לפחות קול אחד "לא נשמע"', any(not r['ok'] for r in j4s), j4s)

# 6. החיבור לבונה (post_build_check.sh)
src = open(os.path.join(ROOT, 'tools', 'post_build_check.sh'), encoding='utf-8').read()
case('post_build_check.sh מריץ את jericho_check ומעכב על J3', 'jericho_check.py' in src and 'jrc -eq 2' in src)

shutil.rmtree(TMP, ignore_errors=True)
print(f'{OK}/{OK + FAIL}')
sys.exit(1 if FAIL else 0)
