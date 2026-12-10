#!/usr/bin/env python3
# בדיקות ל-sfx_shir.py (T-1039 שיר הלויים), sfx_chatzotzrot.py (T-1040 שתי חצוצרות של כסף) ו-ref_db ב-apply_sfx (T-1034).
# מקורות: תמיד ז,ג–ד; ערכין ב,ג; ב,ה; ב,ו; רמב"ם כלי המקדש ג,ג–ו; ז,ה; רמב"ם תמידין ומוספין ו,ו–ז; במדבר י,ב; ראש השנה ג,ג.
# הרצה: python3 -I tools/test_sfx_shir.py   (כ-3 דקות)
import os, sys, json, shutil, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import sfx_shir as S
import sfx_chatzotzrot as C
import sfx_library as L
import gate_sound as G
import jericho_check as J

OK = FAIL = 0
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = S.SR
TMP = tempfile.mkdtemp(prefix='t_shir_')


def case(name, cond, info=''):
    global OK, FAIL
    if cond: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, info)


def music(sec=20, amp=0.25, seed=1):
    t = np.arange(int(sec * SR)) / SR; rng = np.random.default_rng(seed)
    x = amp * (np.sin(2 * np.pi * 220 * t) + 0.5 * np.sin(2 * np.pi * 330 * t)) / 1.5 + 0.02 * rng.standard_normal(len(t))
    return np.stack([x, x * 0.9], 1).astype(np.float32)


M = music(18)

# ========== T-1040: שתי חצוצרות של כסף ==========
# 1. ציר זמן: תקיעה ← תרועה ← תקיעה; "על כל פרק, תקיעה" – תבנית T
T = C.timeline('TRT', 0.8)
case('TRT: שלושה חלקים בסדר, בלי חפיפה', T['tekia1'][1] < T['terua'][0] and T['terua'][1] < T['tekia2'][0])
case('T: תקיעה אחת', set(C.timeline('T', 0.6)) == {'tekia1', 'end'})
# 2. סינתזה דטרמיניסטית, סטריאו, שני ערוצים (שני כהנים)
a, T, st = C.synth('TRT', 0.8, seed=3); b, _, _ = C.synth('TRT', 0.8, seed=3)
case('חצוצרות: דטרמיניסטי, סופי, סטריאו', np.array_equal(a, b) and np.isfinite(a).all() and a.shape[1] == 2)
case('חצוצרות: שני כלים בדיוק (ערכין ב,ה; תמיד ז,ג)', len(st) == 2)
# 3. מיקס ובדיקות C1–C9
for se in (None, 7.0, 6.2):
    out, meta = C.mix(M, 3.0, shot_end=se); r = C.checks(M, out, meta, shot=(2.65, se or 18))
    case('חצוצרות TRT shot_end=%s: C1–C9 PASS' % se, not r['fails'], r['fails'])
case('C2: תשע פעימות בתרועה', r['C2_pulses']['terua'] == 9, r['C2_pulses'])
case('C3: שני מקורות 1–8 הרץ זה מזה', r['C3_two_trumpets']['count'] == 2, r['C3_two_trumpets'])
out, meta = C.mix(M, 3.0, pattern='T'); r = C.checks(M, out, meta)
case('חצוצרות T (תקיעה לפרק): PASS', not r['fails'], r['fails'])
# 4. בקרות שליליות
sh = C.synth_shofar()
case('בקרה: שופר סינתטי נכשל ב-C4 (לא כסף)', not C.silver_ok(sh[int(0.3 * SR):int(1.0 * SR)])[0], C.silver_ok(sh[int(0.3 * SR):int(1.0 * SR)])[1])
one, _ = C.synth_dry('T', 0.9, n_tr=1); n1, _ = C.count_sources(one[0][int(0.15 * SR):int(0.85 * SR)], C.F0)
three, _ = C.synth_dry('T', 0.9, n_tr=3); n3, _ = C.count_sources(sum(three)[int(0.15 * SR):int(0.85 * SR)], C.F0)
case('בקרה: חצוצרה אחת נספרת 1, שלוש – 3', n1 == 1 and n3 == 3, (n1, n3))
out, meta = C.mix(M, 3.0, shot_end=4.6); r = C.checks(M, out, meta, shot=(2.65, 4.6))
case('בקרה: שוט קצר מדי – C6 נכשל', any(f.startswith('C6') for f in r['fails']), r['fails'])

# ========== T-1039: שיר הלויים ==========
T = S.timeline(9.0)
case('timeline: צלצל ← תקיעה ← שיר, שלושה פרקים', T['tziltzal'] < T['tekia1'][0] < T['shir1'][0] and all(
    T['tekia%d' % k][1] < T['shir%d' % k][0] for k in (1, 2, 3)) and T['shir1'][1] <= T['tekia2'][0] and T['prakim'] == 3)
# 5. כל ערוץ מסווג מן הקול שלו – בכמה זרעים ואורכים
bad = []
for sd, sp in ((101, 5.4), (102, 7.2), (103, 9.0), (104, 11.4)):
    st, T = S.synth_stems(sp, seed=sd)
    c = [S.classify(s)[0] for l in st.values() for s in l]; d = {k: c.count(k) for k in set(c)}
    nv = S.count_voices(sum(st['kol']), T)[0]
    if not (d.get('kol') == 12 and d.get('kinor') == 9 and d.get('nevel') == 2 and d.get('tziltzal') == 1 and d.get('chatzotzra') == 2 and nv == 12):
        bad.append((sd, sp, d, nv))
case('סיווג: 12 קולות, 9 כנורות, 2 נבלים, צלצל, 2 חצוצרות; 12 גרונות בצליל הסיום (4 זרעים)', not bad, bad)
for nv in (6, 11, 13, 16):
    st, T = S.synth_stems(9.0, n_voices=nv, n_kinor=0, n_nevel=0, n_tziltzal=0, tekiot=False)
    case('ספירת גרונות: %d קולות נספרים %d' % (nv, nv), S.count_voices(sum(st['kol']), T)[0] == nv, S.count_voices(sum(st['kol']), T))
st, T = S.synth_stems(6.0, seed=5, chalil=True)
case('סיווג: חליל (אבוב של קנה) מזוהה כחליל', S.classify(st['chalil'][0])[0] == 'chalil', S.classify(st['chalil'][0]))
# 6. מיקס ובדיקות H1–H13
out, meta = S.mix(M, 3.0, shot_end=12.5); r = S.checks(M, out, meta, shot=(2.65, 12.5))
case('שיר shot_end=12.5: H1–H13 PASS', not r['fails'], r['fails'])
case('H8: עיקר השירה בפה – הקולות 3–15 dB מעל הכלים (הכלים נשמעים)', 3 <= r['H8_voice_over_instruments_db'] <= 15, r['H8_voice_over_instruments_db'])
case('H9: בלי מילים מובחנות', r['H9_no_words']['mod_3_8_vs_0_2_db'] <= -6, r['H9_no_words'])
out, meta = S.mix(M, 3.0, shot_end=9.0); r = S.checks(M, out, meta, shot=(2.65, 9.0))
case('שיר shot_end=9 (קצר): PASS', not r['fails'], r['fails'])
# 7. בקרות שליליות – כל אחת מכשילה את הבדיקה שלה
NEG = [(dict(n_voices=11), 'H2'), (dict(n_kinor=8), 'H3'), (dict(n_nevel=1), 'H4'), (dict(n_nevel=7), 'H4'), (dict(n_tziltzal=2), 'H5'),
       (dict(chalil=True), 'H6'), (dict(n_trumpets=0), 'H7'), (dict(voice_gain=0.25), 'H8')]
for kw, h in NEG:
    out, meta = S.mix(M, 3.0, shot_end=12.5, **kw); r = S.checks(M, out, meta, shot=(2.65, 12.5))
    case('בקרה %s → %s נכשל (ורק הוא)' % (kw, h), [f[:2] if f[2] == ' ' else f[:3] for f in r['fails']] == [h], r['fails'])
out, meta = S.mix(M, 3.0, shot_end=12.5, chalil=True); r = S.checks(M, out, meta, shot=(2.65, 12.5), day='sukkot')
case('חליל בחג הסוכות ("ובשמונת ימי החג", ערכין ב,ג) – מותר', not any(f.startswith('H6') for f in r['fails']), r['fails'])

# ========== הספרייה, יריחו ורמזים ==========
case('sfx_library: shir_halviim, chatzotzrot, tekia רשומים עם מקור', all(k in L.SFX and k in L.MIX and 'תמיד ז,ג' in L.SOURCES[k] for k in ('shir_halviim', 'chatzotzrot', 'tekia')))
case('allowed: חצוצרות ושיר מותרים בחול; שופר וחליל לא', L.allowed('chatzotzrot')[0] and L.allowed('shir_halviim')[0] and not L.allowed('shofar')[0] and not L.allowed('chalil')[0])
cues = json.load(open(os.path.join(ROOT, 'data', 'sound_map_cues.json'), encoding='utf-8'))['cues']
case('check_cues: אין רמז אסור ואין sfx לא מוכר', not L.check_cues(cues), L.check_cues(cues))
jr = J.check_cues([dict(id='X', sfx='shir_halviim', level=4, jericho=True, label='שיר')])
case('jericho: sfx shir_halviim נחשב "קול השיר"', 'shir' in jr['present'] and not jr['J1'] and not jr['J3'], jr)
case('jericho MAIN_T: השיר והחצוצרות נבדקים ב-J4', all(k in J.MAIN_T for k in ('shir_halviim', 'chatzotzrot', 'tekia')))


# ========== T-1034: רמת ייחוס אחת לכל קולות האירוע ==========
def make_video(path, sec=18):
    from PIL import Image
    for n, col in enumerate([(30, 60, 120), (200, 150, 40), (40, 120, 60)]): Image.new('RGB', (320, 180), col).save(f'{TMP}/i{n}.png')
    with open(f'{TMP}/l.txt', 'w') as f:
        for n, d in enumerate((7, 5, 6)): f.write(f"file '{TMP}/i{n}.png'\nduration {d}\n")
        f.write(f"file '{TMP}/i2.png'\n")
    music(sec).tofile(f'{TMP}/m.f32')
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/l.txt',
                    '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{TMP}/m.f32', '-vf', 'fps=25,format=yuv420p',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '192k', '-t', str(sec), path], check=True)


# (א) ברמת הפונקציה: אחרי שקט של קול קודם – בלי ref_db הקול נחלש; עם ref_db מן המקור – לא
at2 = 8.0; hushed = M.copy(); hushed[int((at2 - 3) * SR):int(at2 * SR)] *= 10 ** (-14 / 20)   # שקט (hush) של קול קודם שכבר נגמר
base_ref = G._rms_db(M[int((at2 - 3) * SR):int(at2 * SR)])
_, mA = L.mix_mochni(hushed, at2); _, mB = L.mix_mochni(hushed, at2, ref_db=base_ref)
gA = G._rms_db(mA['sfx']); gB = G._rms_db(mB['sfx'])
case('T-1034: בלי ref_db – מוכני אחרי מגריפה נחלש ≥4 dB', mA['music_ref_db'] <= base_ref - 4, (mA['music_ref_db'], round(base_ref, 1)))
case('T-1034: עם ref_db – רמת הייחוס היא של המקור, והקול חזק יותר', abs(mB['music_ref_db'] - base_ref) < 0.1 and gB > gA + 3, (gA, gB))
_, gm = G.mix(hushed, at2, ref_db=base_ref)
case('T-1034: gate_sound.mix מקבל ref_db', abs(gm['music_ref_db'] - base_ref) < 0.1, gm['music_ref_db'])
# (ב) מקצה לקצה: apply_sfx – חצוצרות, ומיד אחריהן שיר הלויים; ref_db נרשם ושניהם PASS
vid = f'{TMP}/v.mp4'; make_video(vid); a_in = G.read_audio(vid)
shots = [{'img': 'K25_chatzotzrot', 'sfx': 'chatzotzrot'}, {'img': 'K26a', 'sfx': 'mochni'}, {'img': 'K26_shir', 'sfx': 'shir_halviim'}]
spans = [(0.0, 7.5), (6.5, 5.5), (11.0, 7.0)]
reps = L.apply_sfx(vid, shots, spans, 1.0, report_dir=TMP)
case('apply_sfx: חצוצרות, מוכני ושיר – PASS', len(reps) == 3 and all(not r['checks']['fails'] for r in reps), [r.get('checks', {}).get('fails') for r in reps])
case('apply_sfx: ref_db נרשם לכל קול, מן הפסקול שלפני הקולות', all(r.get('ref_db') is not None for r in reps) and
     all(abs(r['ref_db'] - r['music_ref_db']) < 0.2 for r in reps), [(r.get('ref_db'), r.get('music_ref_db')) for r in reps])
sj = os.path.splitext(vid)[0] + '.sfx.json'
case('apply_sfx: קובץ צמוד נכתב', os.path.exists(sj))
j4 = J.check_video(vid, sj)
case('J4: החצוצרות, המוכני והשיר נשמעים בסרט הסופי', len(j4) == 3 and all(x['ok'] for x in j4), j4)
shutil.rmtree(TMP, ignore_errors=True)
print('%d/%d' % (OK, OK + FAIL)); sys.exit(1 if FAIL else 0)
