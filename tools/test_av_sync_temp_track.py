#!/usr/bin/env python3
# בדיקות ל-temp_track.py (T-363; T-369 – שכבת השיר, T8) ול-av_sync_board.py (הממציא, לילה טו) על נתונים זעירים מסונתזים.
# T-1170 (הממציא, תחנה 4): תהליך בן עם פלט עברי – '-X utf8' ו-encoding='utf-8', כדי שהבדיקה תרוץ גם ב-Windows; תוכן הבדיקות לא שונה.
import os, sys, json, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = tempfile.mkdtemp()
ok = 0
def run(*a):
    return subprocess.run([sys.executable, '-X', 'utf8', '-I'] + list(a), capture_output=True, text=True, encoding='utf-8', errors='replace')
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, '' if cond else info); ok += bool(cond)
    if not cond: sys.exit(1)

cues = {'cues': [
    {'id': 'A_amb', 't0': 0.0, 't1': 6.0, 'station': 's1', 'kind': 'אווירה', 'instrument': None, 'level': 1, 'label': 'רחש', 'duck_narration_db': 0},
    {'id': 'B_magrefa', 't0': 1.5, 't1': 2.5, 'station': 's1', 'kind': 'קול עבודה', 'instrument': None, 'level': 5, 'label': 'מגריפה', 'duck_narration_db': -6},
    {'id': 'C_silence', 't0': 3.0, 't1': 4.5, 'station': 'shechita', 'kind': 'שקט', 'instrument': None, 'level': 0, 'label': 'שקט', 'duck_narration_db': 0},
    {'id': 'D_tziltzal', 't0': 4.6, 't1': 5.2, 'station': 's2', 'kind': 'כלי', 'instrument': 'צלצל', 'level': 4, 'label': 'צלצל', 'duck_narration_db': -6},
    {'id': 'F_shir', 't0': 4.7, 't1': 5.9, 'station': 's2', 'kind': 'כלי', 'instrument': 'שיר', 'level': 4, 'label': 'שיר', 'duck_narration_db': -9},
    {'id': 'E_late', 't0': 5.5, 't1': 7.0, 'station': 's2', 'kind': 'כלי', 'instrument': 'חצוצרה', 'level': 4, 'label': 'תקיעה', 'duck_narration_db': -6}]}
cf = os.path.join(T, 'cues.json'); json.dump(cues, open(cf, 'w'), ensure_ascii=False)
sched = {'suggested_timing': {'schedule_after_retime': [
    {'key': 's1', 'shot': 'X1', 'window': [0, 3.0]}, {'key': 'shechita', 'shot': 'X2', 'window': [3.0, 4.5]}, {'key': 's2', 'shot': 'X3', 'window': [4.5, 6.0]}]}}
sf = os.path.join(T, 'sched.json'); json.dump(sched, open(sf, 'w'), ensure_ascii=False)
# וידאו 6 ש׳: אפור, ואדום בחלון השקט (3–4.5) – צריך FAIL ב-V1
vid = os.path.join(T, 'v.mp4')
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=gray:s=320x180:d=6:r=10',
                '-vf', "drawbox=x=0:y=0:w=320:h=180:color=red:t=fill:enable='between(t,3.2,4.0)'", '-pix_fmt', 'yuv420p', vid], check=True)
out = os.path.join(T, 'tt')
r = run(os.path.join(ROOT, 'tools', 'temp_track.py'), '--cues', cf, '--out', out, '--video', vid, '--mux-out', os.path.join(T, 'm.mp4'))
check('temp_track רץ בלי FAIL', r.returncode == 0, r.stdout + r.stderr)
rep = json.load(open(os.path.join(out, 'report.json'), encoding='utf-8'))
by = {(c['id'], c['check'][:2]): c for c in rep['checks']}
check('T1 המגריפה בזמנה', by[('B_magrefa', 'T1')]['status'] == 'PASS')
check('T1 הצלצל אחרי השקט בזמנו', by[('D_tziltzal', 'T1')]['status'] == 'PASS', by[('D_tziltzal', 'T1')])
check('T2 שקט מלא בחלון השחיטה', by[('C_silence', 'T2')]['status'] == 'PASS', by[('C_silence', 'T2')])
check('T7 תקיעה שנחתכת בסוף – WARN', by[('end', 'T7')]['status'] == 'WARN' and 'E_late' in by[('end', 'T7')]['cut'])
t8 = by[('F_shir', 'T8')]
check('T8 שכבות השיר: 12 קולות, 9 כינורות, 2 נבלים, צלצל אחד, בלי חליל', t8['status'] == 'PASS' and t8['counts']['קול'] == 12
      and t8['counts']['כינור'] == 9 and t8['counts']['נבל'] == 2 and t8['tziltzal_total'] == 1 and t8['counts']['חליל'] == 0, t8)
check('T8 הקולות מעל הכלים ב-6dB', abs(t8['voices_over_instruments_db'] - 6.0) < 0.5, t8)
# חליל ביום חול – FAIL (ערכין ב,ג); צלצל שני – FAIL ("והצלצל לבד")
bad = json.loads(json.dumps(cues)); bad['cues'].append({'id': 'G_chalil', 't0': 5.0, 't1': 5.6, 'station': 's2', 'kind': 'כלי',
    'instrument': 'חליל', 'level': 3, 'label': 'חליל', 'duck_narration_db': 0})
bad['cues'].append({'id': 'H_tziltzal2', 't0': 5.3, 't1': 5.6, 'station': 's2', 'kind': 'כלי', 'instrument': 'צלצל', 'level': 3, 'label': 'צלצל', 'duck_narration_db': 0})
bf = os.path.join(T, 'bad.json'); json.dump(bad, open(bf, 'w'), ensure_ascii=False)
r = run(os.path.join(ROOT, 'tools', 'temp_track.py'), '--cues', bf, '--out', os.path.join(T, 'tt_bad'), '--duration', '6')
t8b = [c for c in json.load(open(os.path.join(T, 'tt_bad', 'report.json'), encoding='utf-8'))['checks'] if c['check'].startswith('T8')][0]
check('T8 חליל וצלצל שני – FAIL וקוד 1', r.returncode == 1 and t8b['status'] == 'FAIL' and 'בלי חליל' in t8b['failed'] and 'צלצל אחד' in t8b['failed'], t8b)
check('הנמכה נרשמה', any(e['id'] == 'B_magrefa' and e['db'] == -6 for e in rep['duck_envelope']))
r = run(os.path.join(ROOT, 'tools', 'av_sync_board.py'), '--video', os.path.join(T, 'm.mp4'), '--cues', cf, '--schedule', sf,
        '--out', os.path.join(T, 'av'), '--no-png')
check('av_sync_board: אדום בחלון השחיטה – קוד 1', r.returncode == 1, r.stdout + r.stderr)
rep = json.load(open(os.path.join(T, 'av', 'report.json'), encoding='utf-8'))
v1 = [c for c in rep['checks'] if c['id'] == 'V1']
check('V1 FAIL', v1 and v1[0]['status'] == 'FAIL', v1)
v2 = {c['cue']: c['status'] for c in rep['checks'] if c['id'] == 'V2'}
check('V2 התמונה מאותה תחנה', v2.get('B_magrefa') == 'PASS' and v2.get('D_tziltzal') == 'PASS', v2)
check('V5 רמז אחרי סוף הווידאו – WARN', [c for c in rep['checks'] if c['id'] == 'V5'][0]['status'] == 'WARN')
# T9 (T-382): "והשתחוו העם" – השתחוויה אחרי כל תקיעת פרק
pc = {'cues': [
    {'id': 'P_shir', 't0': 0.5, 't1': 6.0, 'station': 's2', 'kind': 'כלי', 'instrument': 'שיר', 'level': 4, 'label': 'שיר', 'duck_narration_db': 0},
    {'id': 'P_tekiot_prakim#1', 't0': 1.5, 't1': 2.0, 'station': 's2', 'kind': 'כלי', 'instrument': 'חצוצרה', 'level': 4, 'label': 'תקיעה', 'duck_narration_db': 0},
    {'id': 'P_tekiot_prakim#2', 't0': 3.6, 't1': 4.1, 'station': 's2', 'kind': 'כלי', 'instrument': 'חצוצרה', 'level': 4, 'label': 'תקיעה', 'duck_narration_db': 0}]}
pf = os.path.join(T, 'prakim.json'); json.dump(pc, open(pf, 'w'), ensure_ascii=False)
r = run(os.path.join(ROOT, 'tools', 'temp_track.py'), '--cues', pf, '--out', os.path.join(T, 'tt_p'), '--duration', '7')
rp = json.load(open(os.path.join(T, 'tt_p', 'report.json'), encoding='utf-8'))
t9 = [c for c in rp['checks'] if c['check'].startswith('T9')][0]
check('T9 שתי השתחוויות לשתי תקיעות, בזמנן – PASS', r.returncode == 0 and t9['status'] == 'PASS' and t9['hishtachavayot'] == 2
      and t9['times'][0] == [2.0, 3.2], t9)
x = __import__('wave').open(os.path.join(T, 'tt_p', 'stems', 'hisht_1.wav'))
import numpy as np
a = np.frombuffer(x.readframes(x.getnframes()), dtype='<i2').astype(float).reshape(-1, 2).mean(1) / 32768
seg = a[int(2.0 * 48000):int(3.2 * 48000)]; pre = a[:int(1.95 * 48000)]
check('T9 הרחש נשמע בחלונו ושקט לפניו', np.sqrt(np.mean(seg ** 2)) > 1e-3 and np.max(np.abs(pre)) < 1e-4)
pc['cues'].append({'id': 'P_silence', 't0': 4.0, 't1': 5.0, 'station': 'x', 'kind': 'שקט', 'instrument': None, 'level': 0, 'label': 'שקט', 'duck_narration_db': 0})
json.dump(pc, open(pf, 'w'), ensure_ascii=False)
r = run(os.path.join(ROOT, 'tools', 'temp_track.py'), '--cues', pf, '--out', os.path.join(T, 'tt_p2'), '--duration', '7')
t9 = [c for c in json.load(open(os.path.join(T, 'tt_p2', 'report.json'), encoding='utf-8'))['checks'] if c['check'].startswith('T9')][0]
check('T9 השתחוויה בתוך חלון שקט – FAIL וקוד 1', r.returncode == 1 and t9['status'] == 'FAIL' and t9['bad'], t9)
# T-1299 (תחנה 7): ההשתחוויה היא של המון – שני הערוצים כמעט בלתי תלויים (בתוך T9)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import temp_track as TT
t9 = [c for c in rp['checks'] if c['check'].startswith('T9')][0]
cc = t9.get('channel_corr') or []
check('T9 המתאם בין הערוצים נמדד בכל השתחוויה ובתחום ההמון [%.1f, %.1f]: %s' % (TT.HISHT_CORR_MIN, TT.HISHT_CORR_MAX, cc),
      len(cc) == 2 and all(v is not None and TT.HISHT_CORR_MIN <= v <= TT.HISHT_CORR_MAX for v in cc), t9)
xs = __import__('wave').open(os.path.join(T, 'tt_p', 'stems', 'hisht_1.wav'))
lr = np.frombuffer(xs.readframes(xs.getnframes()), dtype='<i2').astype(float).reshape(-1, 2) / 32768
c_file = TT.channel_corr(lr[int(2.0 * 48000):int(3.2 * 48000)])
check('T9 המתאם שנמדד כאן מן הקובץ (%.3f) זהה לדוח (%s) – הקובץ באמת סטראו' % (c_file, cc[0]),
      abs(c_file - cc[0]) < 0.01 and float(np.abs(lr[:, 0] - lr[:, 1]).max()) > 1e-3)
ym, mm = TT.hishtachavaya_layer(1); ys, ms = TT.hishtachavaya_layer(1, stereo=True)
check('hishtachavaya_layer: מונו (n,) כמו קודם; סטראו (n,2), מתאם %s ≤ %.1f' % (ms.get('channel_corr_synth'), TT.HISHT_CORR_MAX),
      ym.ndim == 1 and 'stereo' not in mm and ys.shape == (len(ym), 2) and ms['channel_corr_synth'] <= TT.HISHT_CORR_MAX)
en = float((ys.astype(float) ** 2).sum()) / float((ym.astype(float) ** 2).sum())
check('הסטראו שומר על עוצמת ההמון (יחס האנרגיה לשני הערוצים מול המונו %.2f, בין 0.5 ל-2)' % en, 0.5 <= en <= 2.0)
check('channel_corr: אות משוכפל → 1, הפוך → -1, ערוץ שקט → None',
      abs(TT.channel_corr(np.stack([ym, ym], 1)) - 1) < 1e-6 and abs(TT.channel_corr(np.stack([ym, -ym], 1)) + 1) < 1e-6
      and TT.channel_corr(np.stack([ym, np.zeros_like(ym)], 1)) is None)
# בקרה שלילית: ההשתחוויה במונו משוכפל – T9 חייב להיכשל
class _A: hishtachavaya = 'on'
tek_ = TT.prakim_tekiot(pc['cues'][:3])
mono_ = [dict(after=c['id'], t0=c['t1'], t1=c['t1'] + 1.2, stem='x', cut=False, onset=c['t1'], in_silence=False, channel_corr=1.0) for c in tek_]
r9 = TT.hishtachavaya_checks(_A, pc['cues'][:3], mono_, np.zeros(7 * 48000))[0]
check('T9 בקרה שלילית: השתחוויה במונו משוכפל (מתאם 1.0) – FAIL', r9['status'] == 'FAIL' and any('T-1299' in b['why'] for b in r9['bad']), r9)
for h_ in mono_: h_['channel_corr'] = 0.25
r9 = TT.hishtachavaya_checks(_A, pc['cues'][:3], mono_, np.zeros(7 * 48000))[0]
check('T9 בקרה: אותו דוח עם מתאם 0.25 – PASS', r9['status'] == 'PASS', r9)
print(f'{ok}/{ok}')
