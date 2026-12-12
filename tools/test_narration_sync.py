#!/usr/bin/env python3
# test_narration_sync.py – בדיקות ל-tools/narration_sync.py (בלי מודל, פחות משנייה).
# שימוש: python3 -I tools/test_narration_sync.py → "OK n/n" וקוד יציאה 0; כל כשל מודפס וקוד יציאה 1.
# כל מקרה שלילי מקלקל את הקריינות/התסריט האמיתיים בדרך אחת ובודק שהסעיף המתאים מתריע.
import os, sys, json, copy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import narration_sync as NS

L = lambda *p: NS.load(os.path.join(ROOT, *p))
N0, P0, PATH, LV, M = L('data', 'narration_tamid_v1.json'), L('data', 'tamid_film_plan.json'), L('data', 'avoda_path.json'), \
    L('data', 'lashon_verified.json'), L('data', 'measures.json')
E = {f[:-5] for f in os.listdir(os.path.join(ROOT, 'entries')) if f.endswith('.json')}
ok = fail = 0


def statuses(N=None, P=None):
    c, sched, sug, miss = NS.run(N or N0, P or P0, PATH, LV, M, E)
    return c, sched, sug


def has(c, cid, st, where=None):
    return any(i['id'] == cid and i['status'] == st and (where is None or (i.get('where') or '').startswith(where)) for i in c.items)


def case(name, cond):
    global ok, fail
    if cond: ok += 1
    else: fail += 1; print('FAIL', name)


def st(N, key, k=0):   # המשפט ה-k של התחנה key
    return [s for s in N['stations'] if s['key'] == key][k]


# 1. הנתונים האמיתיים: בלי FAIL מלבד תזמון (N8); אחרי זמני המסך המוצעים – אין FAIL ואין WARN של תזמון
c, sched, sug = statuses()
case('real: only N8 fails', all(i['id'] == 'N8' for i in c.items if i['status'] == 'FAIL'))
P2 = NS.retime(P0, NS.station_windows(P0), NS.sentences(N0), sug, NS.WPS)
c2, _, _ = statuses(P=P2)
case('retime: no FAIL', not c2.summary().get('FAIL'))
case('retime: no N8 WARN', not any(i['id'] == 'N8' and i['status'] == 'WARN' for i in c2.items))
# הקריינות שלמה (26 תחנות, 9.12 לילה ח) – אין עוד תחנות תורמות, והסרט מתארך באורך החסר (over) בדיוק
case('retime length = now + over', abs(P2['film_seconds'] - (P0['film_seconds'] + sug['over'])) < 0.05)
case('retime keeps shot order', [r['shot'] for r in P2['rows']] == [r['shot'] for r in P0['rows']])
# T-235 (v41): "שלושה טפחים" נוסף לקטלוג כ-M142 – אין עוד WARN על תחנה 6
case('3 tefachim (Tamid 1,4) found in catalog (M142)', not has(c, 'N6', 'WARN', 'תחנה 6'))
case('every sentence scheduled', len(sched) == len(NS.sentences(N0)))
# 2. קישור "אומת" שגוי
N = copy.deepcopy(N0); st(N, 'payis2')['sources'][0]['url'] = 'https://example.org/x'
case('N1 wrong verified url', has(statuses(N)[0], 'N1', 'FAIL', 'תחנה 8'))
# 3. מראה מקום "אומת" שאינו ב-lashon_verified
N = copy.deepcopy(N0); st(N, 'payis2')['sources'][0]['ref'] = 'תמיד ז,ד'
case('N1 verified ref missing', has(statuses(N)[0], 'N1', 'FAIL', 'תחנה 8'))
# 4. דם בקול
N = copy.deepcopy(N0); st(N, 'payis2')['text'] = st(N, 'payis2')['text'].replace('מי שוחט,', 'מי שוחט, מי זורק,')
case('N5 blood word', has(statuses(N)[0], 'N5', 'FAIL', 'תחנה 8'))
# 5. סדר הפוך
N = copy.deepcopy(N0); N['stations'][0]['station'] = 5
case('N4 key/number mismatch', has(statuses(N)[0], 'N4', 'FAIL'))
# 6. ערך שאינו קיים
N = copy.deepcopy(N0); st(N, 'moked')['entry_id'] = 'no_such_entry'
case('N4 missing entry', has(statuses(N)[0], 'N4', 'FAIL', 'תחנה 1'))
# 7. דיבור ישיר רחוק מן הלשון המאומתת
N = copy.deepcopy(N0); s = st(N, 'payis2'); s['text'] = s['text'].split(':')[0] + ': לכו ושחקו בחצר עד הערב.'
case('N2 drift', has(statuses(N)[0], 'N2', 'WARN', 'תחנה 8'))
# 8. מספר שאינו בקטלוג ואינו בלשון
val = 17 / 6
assert not any(isinstance(m.get('value_amot'), (int, float)) and abs(m['value_amot'] - val) < 1e-3 for m in M)
N = copy.deepcopy(N0); st(N, 'moked')['text'] += ' והחדר שבעה עשר טפחים.'
case('N6 number not in catalog', has(statuses(N)[0], 'N6', 'FAIL', 'תחנה 1'))
case('parse "חצי אמה"', abs(NS.parse_numbers('חצי אמה')[0][0] - 0.5) < 1e-9)
case('parse "שלושים ושתים אמה"', abs(NS.parse_numbers('שלושים ושתים אמה')[0][0] - 32) < 1e-9)
# 9. "בלילה" מעל שוט בוקר
P = copy.deepcopy(P0)
for r in P['rows']:
    if r['station_n'] == 1: r['scene_time'] = 'morning'
N = copy.deepcopy(N0); s1 = st(N, 'moked')   # לילה כח: המשפט האמיתי כבר אינו פותח ב"בלילה" – מזריקים אותו לבדיקה
if 'בלילה' not in s1['text']: s1['text'] = 'בלילה ' + s1['text']
case('N7 night words over morning shot', has(statuses(N, P)[0], 'N7', 'WARN', 'תחנה 1'))
# 10. כיסוי
N = copy.deepcopy(N0); N['stations'] = [s for s in N['stations'] if s['key'] != 'shir']
case('N9 lists unnarrated stations', any(i['id'] == 'N9' and 'shir' in i['detail'] for i in statuses(N)[0].items))
# 11. N10 – כפילות סצנה 11 של הסרט המלא מול התחנות (T-308)
F0 = L('data', 'narration_film_final.json')
ff = lambda F: NS.film_final_check(F, N0, NS.C())
case('N10 real film_final passes', not any(i['id'] == 'N10' and i['status'] == 'FAIL' for i in ff(F0).items))
F = copy.deepcopy(F0); s11 = next(s for s in F['scenes'] if s.get('station_narration'))
s11['sentences'].append(dict(sentence=2, text=st(N0, 'barkai')['text'] if 'barkai' in [x['key'] for x in N0['stations']] else N0['stations'][0]['text']))
case('N10 duplicated station sentence in bridge scene', has(ff(F), 'N10', 'FAIL'))
F = copy.deepcopy(F0); F['scenes'][0]['sentences'][0]['text'] += ' ודם.'
case('N10 blood in full film', has(ff(F), 'N10', 'FAIL', 'סרט מלא – סצנה 1'))

# 12. N11 – כתוביות קול (T-596): גביני הכרוז ב-S02
def capc(N):
    c = NS.C(); _, sched, _ = statuses(N)
    caps = NS.captions(N, P0, NS.station_windows(P0), LV, c, sched)
    return c, caps
c, caps = capc(N0)
case('N11 real captions pass', not has(c, 'N11', 'FAIL') and any(x['id'] == 'S02_gvini' and x['scene_time'] == 'night' for x in caps))
case('N11 caption in vtt at top', 'line:8%' in NS.vtt(sched, caps) and '<v גביני הכרוז>' in NS.vtt(sched, caps))
N = copy.deepcopy(N0); N['captions'][0]['text'] = 'עמדו כהנים לעבודתכם, הנה בא הממונה עם הנר'
case('N11 caption wording not in verified lashon', has(capc(N)[0], 'N11', 'FAIL'))
N = copy.deepcopy(N0); N['captions'][0]['sources'][0]['url'] = 'https://example.org/x'
case('N11 caption url mismatch', has(capc(N)[0], 'N11', 'FAIL'))
N = copy.deepcopy(N0); N['captions'][0]['offset'] = 9.5
case('N11 caption outside station window', has(capc(N)[0], 'N11', 'FAIL'))
N = copy.deepcopy(N0); N['captions'][0]['text'] += ' ודם'
case('N11 blood in caption', has(capc(N)[0], 'N11', 'FAIL'))
# T-1122: שורת הערה (subtext) – מוגבלת ומסומנת; לשון ה-text נבדקת כרגיל
case('T-1122 kitzur caption passes, subtext in vtt', any(x['id'] == 'S26_tekiot_kitzur' and x.get('subtext') for x in caps)
     and '(בסרט – אות אחת לכל פרק)' in NS.vtt(sched, caps))
N = copy.deepcopy(N0); N['captions'][-1]['subtext'] = 'הערה ארוכה מדי שיש בה הרבה יותר משמונה מילים בסך הכול'
case('T-1122 subtext too long', has(capc(N)[0], 'N11', 'FAIL'))
N = copy.deepcopy(N0); del N['captions'][-1]['subtext_kind']
case('T-1122 subtext not marked', has(capc(N)[0], 'N11', 'FAIL'))
N = copy.deepcopy(N0); N['captions'][-1]['text'] = 'תקיעה אחת כאן היא קיצור שלנו ולא לשון של מקור כלשהו'
case('T-1122 subtext does not excuse non-source text', has(capc(N)[0], 'N11', 'FAIL'))
N = copy.deepcopy(N0); N['captions'][0]['mode'] = 'voice'
case('N11 voice over narration warns', has(capc(N)[0], 'N11', 'WARN'))

print('OK %d/%d' % (ok, ok + fail) if not fail else 'FAILED %d/%d' % (fail, ok + fail))
sys.exit(1 if fail else 0)
