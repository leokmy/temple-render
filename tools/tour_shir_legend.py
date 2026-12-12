# "מה מנגן עכשיו" – מקרא השיר לתחנת השיר בסיור (סוכן ב, לילה יז, 9.12.2026, T-383).
# שימוש:  python3 -I tools/tour_shir_legend.py [--out <json>] [--html <index.html של הסיור>] [--clip <mp3 פלט>]
# קורא את assets/audio/temp_track_v2_report.json (shir_layers – כניסות 12 הקולות, קצב 9 הכינורות, פריטות 2 הנבלים)
# ואת data/sound_map_cues.json (S25_tziltzal – הצלצל של בן ארזא; S26_shir; S26_tekiot_prakim), ומשחזר את לוח הזמנים
# של tools/temp_track.py (shir_ensemble: 12 מדרגות לחן, שער פרקים 0.35 ש׳ לפני התקיעה ועד 0.9 אחריה, נבל בתחילת כל פרק).
# פלט: גוש shirLegend – ארבע שורות, ולכל חבר בשורה רשימת חלונות [a,b] בשניות מתחילת הקטע (clip_t0).
# --clip חותך את הקטע מ-assets/audio/temp_track_v2.m4a ל-mp3 (ffmpeg -nostdin) – לצירוף לארטיפקט בלבד, לא למאגר.
# מספרי ההרכב – ערכין ב,ג; ב,ה; ב,ו (אומתו, data/lashon_verified.json); הצלצל – תמיד ז,ג. הפסקול זמני – "עיצוב קול".
import json, os, sys, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(os.path.join(R, p)))
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None

CLIP_T0, CLIP_T1 = 171.0, 184.5          # מן הסודרין והצלצל (173.17; 173.67 – T-1203) ועד אחרי התקיעה השלישית (183.07–183.97)
MELODY_STEPS = 12                          # len(SHIR_MELODY) ב-temp_track.py
KINOR_RING, NEVEL_RING = 0.6, 1.0          # כמה זמן נחשב כלי "מנגן" אחרי פריטה (תצוגה בלבד)

rep = J('assets/audio/temp_track_v2_report.json')
cues = {c['id']: c for c in J('data/sound_map_cues.json')['cues']}
LV = J('data/lashon_verified.json')['refs']
sh = rep['shir_layers'][0]
shir = cues[sh['id']]; tz = cues['S25_tziltzal']
s0, d = shir['t0'], shir['t1'] - shir['t0']
step = d / MELODY_STEPS
prakim = sorted(c['t0'] - s0 for c in cues.values() if 'prakim' in c['id'] and s0 <= c['t0'] < shir['t1'])
rel = lambda t: round(t - CLIP_T0, 2)
L = sh['layers']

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
    'title': 'מה מנגן עכשיו', 'task': 'T-383', 'audio': 'shir_v2.mp3', 'audio_src': 'assets/audio/temp_track_v2.m4a',
    'clip_t0': CLIP_T0, 'clip_t1': CLIP_T1, 'film_shir': [s0, shir['t1']],
    'note': 'פסקול זמני מסונתז (tools/temp_track.py, v2) – לא מוזיקה סופית ולא לחן היסטורי; ההרכב לפי המשנה, הלחן והזמנים – עיצוב קול. יום חול – בלי חליל.',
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
if out: json.dump(block, open(out, 'w'), ensure_ascii=False, indent=1)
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
                    os.path.join(R, 'assets/audio/temp_track_v2.m4a'), '-af', 'afade=t=in:d=0.3,afade=t=out:st=13.0:d=0.5',
                    '-c:a', 'libmp3lame', '-b:a', '128k', clip], check=True)
print('shirLegend:', ', '.join(f"{r['label']} {len(r['members'])}" for r in block['rows']), '| פרקים', prakim)
