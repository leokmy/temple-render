#!/usr/bin/env python3
# בדיקות יחידה ל-sound_map.py ("מפת הקול", הממציא, לילה יד). הרצה: python3 -I tools/test_sound_map.py
# לוח סינתטי של שש תחנות; ונוסף לכך – ריצה על הנתונים האמיתיים (אין FAIL).
import os, sys, copy, json, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sound_map as sm

OK = FAIL = 0


def case(name, got, want):
    global OK, FAIL
    if got == want: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, 'got', got, 'want', want)


def R(n, key, start, end, w0, w1, st='morning', text='משפט'):
    return dict(station=n, key=key, start=start, end=end, window=[w0, w1], scene_time=st, text=text)


ROWS = [R(1, 'payis1', 1, 4, 0, 5, 'night'), R(2, 'shaar_heichal', 6, 9, 5, 12), R(3, 'shechita', 12.5, 14, 12, 15),
        R(4, 'magrefa', 15.5, 18, 15, 21), R(5, 'nesachim', 21.5, 24, 21, 26), R(6, 'shir', 26.5, 30, 26, 32)]
VER = {'תמיד ג,ז': {}, 'תמיד ז,ג': {}, 'ערכין ב,ו': {}}


def E(id, station, kind='קול עבודה', at='under', dur=0, level=1, **k):
    d = dict(id=id, station=station, kind=kind, label=k.pop('label', id), at=at, dur=dur, level=level, source=k.pop('source', 'מקור'), wording=k.pop('wording', 'לא אומת'))
    d.update(k); return d


def base():
    ev = [E('a_payis', 'payis1', 'קריאה', 'gap_before', 0.8, 3),
          E('S11_shaar_gadol', 'shaar_heichal', at='after_narration', dur=1.5, level=5, source='תמיד ג,ז', lashon_ref='תמיד ג,ז', wording='אומת', jericho=True, jericho_item='שער הגדול'),
          E('s_sil', 'shechita', 'שקט', design=True),
          E('S19_magrefa', 'magrefa', at='after_narration', dur=1.5, level=5, jericho=True, jericho_item='מגריפה'),
          E('S25_tziltzal', 'nesachim', 'כלי', 'after_narration', 0.9, 4, instrument='צלצל'),
          E('S26_shir', 'shir', 'כלי', 'window_start', 5, 4, instrument='שיר', lashon_ref='ערכין ב,ו', wording='אומת')]
    order = [dict(before='S11_shaar_gadol', after_station='shechita', source='תמיד ג,ז', why='w'),
             dict(before='S19_magrefa', after='S26_shir', source='תמיד ה,ו', why='w'),
             dict(before='S25_tziltzal', after='S26_shir', source='תמיד ז,ג', why='w')]
    return dict(day={'kind': 'חול'}, jericho_list={'items': ['שער הגדול', 'מגריפה', 'צלצל', 'שיר']}, order=order, events=ev)


def run(d, rows=ROWS): return sm.compute(d, rows, VER)
def st(res, cid): return [r['status'] for r in res if r['id'] == cid]


res, cues, S = run(base())
case('בסיס – אין FAIL', [r['id'] for r in res if r['status'] == 'FAIL'], [])
case('בסיס – אין WARN', [r['id'] for r in res if r['status'] == 'WARN'], [])
# מיקום
c = {x['id']: x for x in cues}
case('after_narration – אחרי המשפט האחרון', (c['S11_shaar_gadol']['t0'], c['S11_shaar_gadol']['t1']), (9.0, 10.5))
case('gap_before – בתחילת החלון', c['a_payis']['t0'], 0.0)
case('under – כל החלון', (c['s_sil']['t0'], c['s_sil']['t1']), (12, 15))
d = base(); d['events'].append(E('x_after', 'magrefa', at='after:S19_magrefa', dur=1))
case('after:<id> – מיד אחרי האירוע', [x['t0'] for x in run(d)[1] if x['id'] == 'x_after'], [19.5])
d = base(); d['events'].append(E('x_rep', 'shir', 'כלי', 'sentence:1', 0.5, 4, instrument='חצוצרה', repeat=3, repeat_gap=1.0))
case('repeat – שלושה רמזים', [x['t0'] for x in run(d)[1] if x['id'].startswith('x_rep')], [26.5, 28.0, 29.5])
# S3 סדר המשנה
d = base(); d['events'][1]['station'] = 'nesachim'
case('S3 – שער הגדול אחרי השחיטה – FAIL', [r['status'] for r in run(d)[0] if r['id'] == 'S3' and r['event'] == 'S11_shaar_gadol'], ['FAIL'])
d = base(); d['events'][3]['station'] = 'shir'; d['events'][3]['at'] = 'after_narration'
case('S3 – מגריפה אחרי השיר – FAIL', 'FAIL' in st(run(d)[0], 'S3'), True)
# S4 אין שיר לפני הניסוך
d = base(); d['events'].append(E('x_kinor', 'magrefa', 'כלי', instrument='כינור'))
case('S4 – כינור לפני הנסכים – FAIL', st(run(d)[0], 'S4'), ['FAIL'])
d = base(); d['events'].append(E('x_tr', 'shaar_heichal', 'כלי', 'window_start', 1, 4, instrument='חצוצרה'))
case('S4 – חצוצרה לפתיחת שערים לפני הנסכים – מותר', st(run(d)[0], 'S4'), ['PASS'])
# S5 יום חול
d = base(); d['events'].append(E('x_chalil', 'shir', 'כלי', instrument='חליל'))
case('S5 – חליל ביום חול – FAIL', st(run(d)[0], 'S5'), ['FAIL', 'PASS'])
d['day']['kind'] = 'מועד'
case('S5 – ביום מועד – אין בדיקה', st(run(d)[0], 'S5'), [])
d = base(); d['events'].append(E('x_shofar', 'shir', 'כלי', instrument='שופר'))
case('S5 – שופר ביום חול – WARN', st(run(d)[0], 'S5'), ['PASS', 'WARN'])
# S6 קול חזק מתחת לקריינות
d = base(); d['events'][3]['at'] = 'sentence:1'
r6 = [r for r in run(d)[0] if r['id'] == 'S6' and r['event'] == 'S19_magrefa']
case('S6 – מגריפה מתחת למשפט – WARN', [r['status'] for r in r6], ['WARN'])
case('S6 – הצעת הרחבה בשניות', r6[0].get('extend_s', 0) > 0, True)
# S2 אימות
d = base(); d['events'][3]['wording'] = 'אומת'; d['events'][3]['lashon_ref'] = 'תמיד ה,ו'
case('S2 – "אומת" בלי רישום ב-lashon_verified – FAIL', st(run(d)[0], 'S2'), ['FAIL'])
d = base(); d['events'][0].pop('wording')
case('S2 – בלי wording – FAIL', st(run(d)[0], 'S2'), ['FAIL'])
# S1 מקור
d = base(); d['events'][0]['source'] = ''
case('S1 – בלי מקור ובלי עיצוב – FAIL', st(run(d)[0], 'S1'), ['FAIL'])
d['events'][0]['design'] = True
case('S1 – עיצוב בלי מקור – PASS', st(run(d)[0], 'S1'), ['PASS'])
# S7 יריחו
d = base(); d['events'][0].update(jericho=True, jericho_item='תרנגול')
case('S7 – "נשמע עד יריחו" שאינו ברשימה – FAIL', st(run(d)[0], 'S7'), ['FAIL'])
# S8 אין דם
d = base(); d['events'].append(E('x_cut', 'shechita', 'קול עבודה', label='קול סכין'))
case('S8 – קול עבודה בשחיטה – FAIL', st(run(d)[0], 'S8'), ['FAIL'])
d = base(); d['events'][0]['label'] = 'קול הדם'
case('S8 – "דם" בתווית – FAIL', st(run(d)[0], 'S8'), ['FAIL'])
d = base(); d['events'][2]['label'] = 'שקט – בלי קול דם'
case('S8 – "דם" בשלילה – PASS', st(run(d)[0], 'S8'), ['PASS'])
# S9/S10
d = base(); d['events'] = [e for e in d['events'] if e['station'] != 'shechita']
case('S9 – תחנה בלי קול – WARN', st(run(d)[0], 'S9'), ['WARN'])
d = base(); d['events'].append(E('x_bad', 'no_such'))
case('S10 – תחנה שאינה בלוח – FAIL', st(run(d)[0], 'S10'), ['FAIL'])
# הנתונים האמיתיים
res, cues, S = sm.run()
case('נתונים אמיתיים – אין FAIL', [r['id'] + ' ' + r['detail'][:60] for r in res if r['status'] == 'FAIL'], [])
case('נתונים אמיתיים – כל תחנה עם קול (S9)', st(res, 'S9'), ['PASS'])
case('נתונים אמיתיים – אין חליל ושופר', sorted({c['instrument'] for c in cues if c['instrument']} & {'חליל', 'שופר'}), [])
ev = json.load(open(sm.EVENTS, encoding='utf-8'))['events']
case('נתונים אמיתיים – מזהים ייחודיים', len({e['id'] for e in ev}), len(ev))
case('נתונים אמיתיים – ציטוטים עד 25 מילים בתוויות', [e['id'] for e in ev if len(e['label'].split()) > 25], [])
with tempfile.TemporaryDirectory() as t:
    svg = sm.draw(cues, S, res, os.path.join(t, 's.svg'))
    import payis_roles as pr
    case('ציור – אין אדום', pr.red_colors(svg), [])
    case('ציור – כותרת בריווח 0.2', 'letter-spacing="0.2em"' in svg, True)
print('%d/%d' % (OK, OK + FAIL))
sys.exit(1 if FAIL else 0)
