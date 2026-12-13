#!/usr/bin/env python3
# בדיקות ל-tour_shir_legend.py (T-1259, הממציא, תחנה 6, 12.12.2026). הרצה: python3 -I tools/test_tour_shir_legend.py
# בודק שמקרא "מה מנגן עכשיו" בנוי על פס הקול v4 (T-1330; עד תחנה 7 – v3) ועל הזמנים של data/decision_t1103.md: הסודרין 173.17, הצלצל 173.67 (מיד בסוף
# המשפט "הסגן מניף, ובן ארזא מקיש בצלצל"), ואחריו התקיעה והשיר – הסדר של רמב"ם תמידין ומוספין ו,ו–ז
# ("הקיש זה בצלצל ותקעו אלו בחצוצרות ודברו הלוים בשיר"); במשנה תמיד ז,ג אין תקיעה עם הצלצל – סודרין ← צלצל ← שיר, והתקיעה "הגיעו לפרק"
# (data/decision_t1103.md; תיקון ייחוס – הבודק ההלכתי, תחנה 6).
# ההרכב (12 קולות, 9 כינורות, 2 נבלים, צלצל אחד; בלי חליל ביום חול) – ערכין ב,ג; ב,ה; ב,ו. בלי bpy; ffmpeg רק לבדיקת --clip (אם מותקן).
import os, sys, json, shutil, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, 'tools', 'tour_shir_legend.py')
TMP = tempfile.mkdtemp(prefix='shirleg_')
OK = BAD = 0


def case(name, got, want=True, note=''):
    global OK, BAD
    if got == want: OK += 1; print('PASS', name)
    else: BAD += 1; print('FAIL', name, '| got', got, 'want', want, note)


def run(*a):
    return subprocess.run([sys.executable, '-X', 'utf8', '-I', TOOL] + list(a), capture_output=True, text=True, encoding='utf-8', errors='replace')

out = os.path.join(TMP, 'legend.json'); r = run('--out', out)
case('הכלי רץ בלי שגיאה (כולל בדיקות ההרכב והסנכרון שבתוכו)', r.returncode, 0, r.stderr[-400:])
B = json.load(open(out, encoding='utf-8')) if os.path.isfile(out) else {}
cues = {c['id']: c for c in json.load(open(os.path.join(ROOT, 'data', 'sound_map_cues.json'), encoding='utf-8'))['cues']}
rows = {x['key']: x for x in B.get('rows', [])}
T0 = B.get('clip_t0')

case('פס הקול: temp_track_v4 (לא v2 ולא v3)', (B.get('audio_src'), B.get('audio'), 'v4' in B.get('note', ''), 'v2' in json.dumps(B, ensure_ascii=False), 'v3' in json.dumps(B, ensure_ascii=False)),
     ('assets/audio/temp_track_v4.m4a', 'shir_v4.mp3', True, False, False))
case('קובץ פס הקול והדוח שלו קיימים במאגר', all(os.path.isfile(os.path.join(ROOT, 'assets', 'audio', f)) for f in ('temp_track_v4.m4a', 'temp_track_v4_report.json')))
case('CLIP_T0 נשאר 171.0', T0, 171.0)
case('הרמזים במאגר: הצלצל ב-173.67, הסודרין ב-173.17 (decision_t1103)', (cues['S25_tziltzal']['t0'], cues['S25_sudarin']['t0']), (173.67, 173.17))
tz = rows.get('tziltzal', {}).get('members', [[[None, None]]])[0][0]
case('הצלצל במקרא: 2.67 ש\' מתחילת הקטע (173.67)', tz[0], 2.67)
case('הצלצל במקרא נגמר עם התקיעה הראשונה (174.57)', (tz[1], B.get('tekiot', [[None]])[0][0]), (3.57, 3.57))
case('הסודרין במקרא: 2.17–2.67 – לפני הצלצל ולא חופף לו', B.get('sudarin'), [2.17, 2.67])
rep = json.load(open(os.path.join(ROOT, 'assets', 'audio', 'temp_track_v4_report.json'), encoding='utf-8'))
on = [c['onset'] for c in rep['checks'] if c.get('id') == 'S25_tziltzal' and 'onset' in c]
case('בפס הקול עצמו הצלצל נשמע ב-173.67 (מדידת T1 בדוח v4)', bool(on) and all(abs(o - 173.67) <= 0.1 for o in on), True, str(on))
hh = rep.get('hishtachavayot', [])
case('T-1330: בדוח v4 שלוש השתחוויות בסטראו של המון (מתאם בתחום [-0.3, 0.6]), כולן בתוך הקטע שהסיור משמיע',
     len(hh) == 3 and all(h.get('channel_corr') is not None and -0.3 <= h['channel_corr'] <= 0.6 and 171.0 <= h['t0'] and h['t1'] <= 184.5 for h in hh), True,
     str([(h.get('t0'), h.get('channel_corr')) for h in hh]))
shir0 = round(cues['S26_shir']['t0'] - T0, 2) if T0 is not None else None
allv = [w for m in rows.get('voices', {}).get('members', []) for w in m]
case('הסדר: סודרין ← צלצל ← שיר (אף קול אינו נכנס לפני סוף הצלצל)', bool(allv) and min(w[0] for w in allv) >= max(tz[1], shir0), True)
case('ההרכב: 12 קולות, 9 כינורות, 2 נבלים, צלצל אחד', [len(rows.get(k, {}).get('members', [])) for k in ('voices', 'kinorot', 'nevalim', 'tziltzal')], [12, 9, 2, 1])
case('n בכל שורה תואם למספר החברים', all(x['n'] == len(x['members']) for x in rows.values()) and len(rows) == 4)
L = (B.get('clip_t1') or 0) - (T0 or 0)
allw = [w for x in rows.values() for m in x['members'] for w in m] + B.get('tekiot', []) + [B.get('sudarin', [0, 0])]
case('כל החלונות בתוך הקטע (0–%.1f ש\') ובסדר a<b' % L, bool(allw) and all(0 <= w[0] < w[1] <= L for w in allw))
case('שלוש תקיעות פרקים', len(B.get('tekiot', [])), 3)
gaps = [(t[0] - 0.35, t[0] + 0.9) for t in B.get('tekiot', [])[1:]]          # התקיעות שבתוך השיר
case('הקולות נחים סביב כל תקיעה שבתוך השיר', all(w[1] <= g0 + 0.011 or w[0] >= g1 - 0.011 for w in allv for g0, g1 in gaps) and len(gaps) == 2)
case('לכל שורה מקור מאומת (ערכין) עם קישור', all(x['src']['quote'] and x['src']['url'].startswith('http') and x['ref'].startswith('ערכין') for x in rows.values()))
case('בלי חליל ביום חול – אין שורת חליל', any('חליל' in x['label'] for x in rows.values()), False)

# --html: הגוש נשתל פעם אחת, והרצה שנייה מחליפה ולא מכפילה
h = os.path.join(TMP, 'index.html'); open(h, 'w', encoding='utf-8').write('<html><head>\n<script type="importmap">{}</script></head></html>')
r1 = run('--html', h); r2 = run('--html', h); s = open(h, encoding='utf-8').read()
case('--html: גוש shirLegend אחד, לפני ה-importmap, ובו temp_track_v4', (r1.returncode, r2.returncode, s.count('id="shirLegend"'), 'temp_track_v4.m4a' in s,
     s.index('id="shirLegend"') < s.index('importmap')), (0, 0, 1, True, True))

# --clip: רק אם ffmpeg מותקן (אחרת מדווח SKIP ואינו נספר כ-PASS)
if shutil.which('ffmpeg'):
    mp3 = os.path.join(TMP, 'shir_v4.mp3'); r = run('--clip', mp3)
    dur = None
    if os.path.isfile(mp3) and shutil.which('ffprobe'):
        p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3], capture_output=True, text=True)
        try: dur = float(p.stdout.strip())
        except ValueError: dur = None
    case('--clip: נחתך קטע של כ-13.5 ש\' מ-temp_track_v4', r.returncode == 0 and os.path.isfile(mp3) and os.path.getsize(mp3) > 50000 and (dur is None or 13.0 <= dur <= 13.7), True,
         '%s %s' % (dur, r.stderr[-300:]))
else:
    print('SKIP --clip: ffmpeg אינו מותקן – לא נבדק')

# קלקול מכוון: פס קול שאינו מסונכרן לרמזים (כמו v2) – הכלי חייב לעצור
src = open(TOOL, encoding='utf-8').read()
bad = os.path.join(ROOT, 'tools', '_tmp_shir_legend_v2_probe.py')
try:
    assert "TRACK = 'v4'" in src
    open(bad, 'w', encoding='utf-8', newline='\n').write(src.replace("TRACK = 'v4'", "TRACK = 'v3'"))
    r = subprocess.run([sys.executable, '-X', 'utf8', '-I', bad], capture_output=True, text=True, encoding='utf-8', errors='replace')
    case('קלקול (T-1330): עם פס הקול v3 (ההשתחוויה במונו, בלי מדידת מתאם) הכלי עוצר', (r.returncode != 0, 'אינה בסטראו' in r.stderr), (True, True), r.stderr[-300:])
    open(bad, 'w', encoding='utf-8', newline='\n').write(src.replace("TRACK = 'v4'", "TRACK = 'v2'"))
    r = subprocess.run([sys.executable, '-X', 'utf8', '-I', bad], capture_output=True, text=True, encoding='utf-8', errors='replace')
    case('קלקול: עם פס הקול v2 (הצלצל ב-171.56) הכלי עוצר ב-AssertionError על הסנכרון', (r.returncode != 0, 'אינו מסונכרן' in r.stderr), (True, True), r.stderr[-300:])
finally:
    if os.path.isfile(bad): os.remove(bad)

print('%d/%d' % (OK, OK + BAD))
sys.exit(0 if BAD == 0 else 1)
