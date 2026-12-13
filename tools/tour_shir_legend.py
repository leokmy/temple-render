# "מה מנגן עכשיו" – מקרא השיר לתחנת השיר בסיור (סוכן ב, לילה יז, 9.12.2026, T-383).
# שימוש:  python3 -I tools/tour_shir_legend.py [--out <json>] [--html <index.html של הסיור>] [--clip <mp3 פלט>]
# קורא את assets/audio/temp_track_v4_report.json (T-1330: v4 – כמו v3, וההשתחוויה שאחרי כל תקיעת פרק בסטראו; T-1259: מאז v3 הצלצל ב-173.67, לפי data/decision_t1103.md; shir_layers – כניסות 12 הקולות, קצב 9 הכינורות, פריטות 2 הנבלים)
# ואת data/sound_map_cues.json (S25_tziltzal – הצלצל של בן ארזא; S26_shir; S26_tekiot_prakim), ומשחזר את לוח הזמנים
# של tools/temp_track.py (shir_ensemble: 12 מדרגות לחן, שער פרקים 0.35 ש׳ לפני התקיעה ועד 0.9 אחריה, נבל בתחילת כל פרק).
# פלט: גוש shirLegend – ארבע שורות, ולכל חבר בשורה רשימת חלונות [a,b] בשניות מתחילת הקטע (clip_t0).
# --clip חותך את הקטע מ-assets/audio/temp_track_v4.m4a ל-mp3 (ffmpeg -nostdin) – לצירוף לארטיפקט בלבד, לא למאגר.
# מספרי ההרכב – ערכין ב,ג; ב,ה; ב,ו (אומתו, data/lashon_verified.json); הצלצל – תמיד ז,ג. הפסקול זמני – "עיצוב קול".
import json, os, sys, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(os.path.join(R, p), encoding='utf-8'))
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None

TRACK = 'v4'                               # T-1330 (הממציא, תחנה 8): v4 – ההשתחוויה בסטראו (T-1299), nisuch_shir_sync N13/N13b = PASS.
#   קודם: v3 (T-1259, תחנה 6 – פס הקול שנבנה מחדש ב-T-1203 אחרי הכרעת T-1103).
HISHT_CORR = (-0.3, 0.6)                   # כמו temp_track.HISHT_CORR_MIN/MAX ו-nisuch_shir_sync N13b
CLIP_T0, CLIP_T1 = 171.0, 184.5          # מלפני הסודרין (173.17) והצלצל (173.67) ועד אחרי סוף השיר (183.47); התקיעה השלישית 180.77–181.67
MELODY_STEPS = 12                          # len(SHIR_MELODY) ב-temp_track.py
KINOR_RING, NEVEL_RING = 0.6, 1.0          # כמה זמן נחשב כלי "מנגן" אחרי פריטה (תצוגה בלבד)

rep = J('assets/audio/temp_track_%s_report.json' % TRACK)
cues = {c['id']: c for c in J('data/sound_map_cues.json')['cues']}
LV = J('data/lashon_verified.json')['refs']
sh = rep['shir_layers'][0]
shir = cues[sh['id']]; tz = cues['S25_tziltzal']
s0, d = shir['t0'], shir['t1'] - shir['t0']
step = d / MELODY_STEPS
prakim = sorted(c['t0'] - s0 for c in cues.values() if 'prakim' in c['id'] and s0 <= c['t0'] < shir['t1'])
rel = lambda t: round(t - CLIP_T0, 2)
L = sh['layers']
# T-1259: המקרא נבנה מן הרמזים, והקול – מפס הקול. אם השניים אינם באותו זמן (כמו ב-v2, שבו הצלצל נשמע ב-171.56 והרמז ב-173.67)
# המקרא מדליק את הצלצל כשאינו נשמע. לכן: תחילת הצליל שנמדדה בפס הקול (בדיקת T1 שבדוח) חייבת להיות בזמן הרמז, עד 0.1 ש'.
for cid in ('S25_tziltzal', 'S26_shir'):
    rows = [c for c in rep.get('checks', []) if c.get('id') == cid and 'onset' in c]
    assert rows, 'בדוח פס הקול %s אין מדידת תחילת צליל ל-%s' % (TRACK, cid)
    assert all(abs(c['onset'] - cues[cid]['t0']) <= 0.1 and c.get('status') == 'PASS' for c in rows), \
        'פס הקול %s אינו מסונכרן לרמזים: %s נשמע ב-%s והרמז ב-%s' % (TRACK, cid, rows[0]['onset'], cues[cid]['t0'])
# T-1330 (תחנה 8): "הגיעו לפרק, תקעו, והשתחוו העם" (תמיד ז,ג; רמב"ם תמידין ומוספין ו,ז) – בקטע שהסיור משמיע, אחרי כל תקיעת פרק
# נשמעת השתחוויה של המון (סטראו; T-1299). פס קול שבו ההשתחוויה חסרה, במונו, או בלי מדידת מתאם (v3 ומטה) – הכלי עוצר.
_tek = sorted((c for c in cues.values() if 'prakim' in c['id'] and c.get('instrument') == 'חצוצרה'), key=lambda c: c['t0'])
_hs = {h.get('after'): h for h in rep.get('hishtachavayot', [])}
for c in _tek:
    h = _hs.get(c['id'])
    assert h and h.get('onset') is not None and 0 <= h['onset'] - c['t1'] <= 0.3 and not h.get('in_silence'), \
        'פס הקול %s: אין השתחוויה בזמנה אחרי %s' % (TRACK, c['id'])
    cc = h.get('channel_corr')
    assert cc is not None and HISHT_CORR[0] <= cc <= HISHT_CORR[1], \
        'פס הקול %s: ההשתחוויה שאחרי %s אינה בסטראו של המון (מתאם %s)' % (TRACK, c['id'], cc)
assert CLIP_T0 <= cues['S25_sudarin']['t0'] and cues['S25_sudarin']['t1'] <= tz['t0'] < tz['t1'] <= s0 <= shir['t1'] <= CLIP_T1, 'סדר: סודרין ← צלצל ← שיר, בתוך הקטע'

def minus(a, b, gaps):
    out, cur = [], a
    for g0, g1 in sorted(gaps):
        if g1 <= cur or g0 >= b: continue
        if g0 > cur: out.append([cur, g0])
        cur = max(cur, g1)
    if cur < b: out.append([cur, b])
    return out

gaps = [(s0 + p - 0.35, s0 + p + 0.9) for p in prakim]
voices = [[[rel(a), rel(b)] for a, b in minus(s0 + v['entry_s'], s0 + d - 0.45, gaps)] for v in L if v['layer'] == 'קול']
kin = []
for v in (x for x in L if x['layer'] == 'כינור'):
    kin.append([[rel(s0 + i * step), rel(s0 + i * step + KINOR_RING)] for i in range(0, MELODY_STEPS, v['every_steps']) if i * step < d - 0.1])
nev_starts = [0.0] + [p + 0.9 for p in prakim if p + 0.9 < d - 0.3]
nev = [[[rel(s0 + s + 0.05 * k), rel(s0 + s + 0.05 * k + NEVEL_RING)] for s in nev_starts] for k in range(sum(1 for x in L if x['layer'] == 'נבל'))]
tzl = [[[rel(tz['t0']), rel(tz['t1'])]]]
assert (len(voices), len(kin), len(nev), len(tzl)) == (12, 9, 2, 1), 'ההרכב אינו 12/9/2/1'
assert sh['counts'].get('חליל', 0) == 0, 'חליל ביום חול'

import re
nq = lambda x: re.sub('[\u0591-\u05C7]', '', x)
def q(k, short):
    assert short in nq(LV[k]['quote']), (k, short)          # הקטע המוצג – מתוך הלשון שאומתה בלבד
    return {'ref': k, 'quote': short, 'url': LV[k]['url']}
block = {
    'title': 'מה מנגן עכשיו', 'task': 'T-383', 'audio': 'shir_%s.mp3' % TRACK, 'audio_src': 'assets/audio/temp_track_%s.m4a' % TRACK,
    'clip_t0': CLIP_T0, 'clip_t1': CLIP_T1, 'film_shir': [s0, shir['t1']],
    'note': 'פסקול זמני מסונתז (tools/temp_track.py, ' + TRACK + ') – לא מוזיקה סופית ולא לחן היסטורי; ההרכב לפי המשנה, הלחן והזמנים – עיצוב קול. יום חול – בלי חליל.',
    'entry': 'klei_hashir', 'entry_fallback': 'duchan',
    'rows': [
        {'key': 'voices', 'label': 'קולות לויים על הדוכן', 'n': 12, 'icon': '🗣', 'ref': 'ערכין ב,ו', 'src': q('ערכין ב,ו', 'אין פוחתין משנים עשר לוים עומדים על הדוכן'), 'members': voices,
         'hint': 'עיקר השירה בפה (רמב"ם כלי המקדש ג,ג); הקולות נחים רגע לפני כל תקיעה – "הגיעו לפרק, תקעו" (תמיד ז,ג)'},
        {'key': 'kinorot', 'label': 'כינורות', 'n': 9, 'icon': '🎻', 'ref': 'ערכין ב,ה', 'src': q('ערכין ב,ה', 'אין פוחתין מתשעה כנורות'), 'members': kin},
        {'key': 'nevalim', 'label': 'נבלים', 'n': 2, 'icon': '🪕', 'ref': 'ערכין ב,ג', 'src': q('ערכין ב,ג', 'אין פוחתין משני נבלין'), 'members': nev,
         'hint': 'בפסקול – מיתר נמוך בתחילת כל פרק'},
        {'key': 'tziltzal', 'label': 'צלצל אחד – בן ארזא', 'n': 1, 'icon': '🔔', 'ref': 'ערכין ב,ה; תמיד ז,ג', 'src': q('ערכין ב,ה', 'והצלצל לבד'), 'members': tzl,
         'hint': 'מקיש כשהסגן מניף בסודרין, ואז הלויים מדברים בשיר (תמיד ז,ג); "והצלצל לבד"'},
    ],
    'tekiot': [[rel(cues[k]['t0']), rel(cues[k]['t1'])] for k in sorted(cues) if k.startswith('S26_tekiot_prakim')],
    'tekiot_label': 'תקיעה – והעם משתחווים (תמיד ז,ג)',
    'sudarin': [rel(cues['S25_sudarin']['t0']), rel(cues['S25_sudarin']['t1'])],
}
out = arg('--out')
if out: json.dump(block, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
html = arg('--html')
if html:
    s = open(html, encoding='utf-8').read()
    tag = '<script type="application/json" id="shirLegend">'
    js = tag + json.dumps(block, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'
    if tag in s:
        i = s.index(tag); j = s.index('</script>', i) + len('</script>'); s = s[:i] + js + s[j:]
    else:
        k = s.index('<script type="importmap">'); s = s[:k] + js + '\n' + s[k:]
    open(html, 'w', encoding='utf-8').write(s)
clip = arg('--clip')
if clip:
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', str(CLIP_T0), '-to', str(CLIP_T1), '-i',
                    os.path.join(R, 'assets/audio/temp_track_%s.m4a' % TRACK), '-threads', '2', '-af', 'afade=t=in:d=0.3,afade=t=out:st=12.9:d=0.5',
                    '-c:a', 'libmp3lame', '-b:a', '128k', clip], check=True)
print('shirLegend:', ', '.join(f"{r['label']} {len(r['members'])}" for r in block['rows']), '| פרקים', prakim)
