#!/usr/bin/env python3
# בדיקות ל-tools/tour_clock_sound.py ("שעון העבודה" ו"מה שומעים כאן" בסיור, T-354, T-362). הרצה: python3 -I tools/test_tour_clock_sound.py
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tour_clock_sound as t
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(os.path.join(R, p), encoding='utf-8'))
OK = FAIL = 0


def case(name, cond):
    global OK, FAIL
    if cond: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name)


def raises(f):
    try: f(); return False
    except AssertionError: return True


AP, LV = J('data/avoda_path.json'), J('data/lashon_verified.json')['refs']
TL, SE, CU = J('data/avoda_timeline.json'), J('data/sound_events.json'), J('data/sound_map_cues.json')
c = t.build_clock(TL, AP, LV)
P = {s['key']: s for s in c['stations']}
case('שעון: 26 תחנות', len(c['stations']) == 26)
case('שעון: לפני ברקאי – לילה וחושך מלא', all(P[k]['phase'] == 'laila' and P[k]['dark'] == 1 for k in
                                             ('moked', 'payis1', 'kitot', 'kiyor1', 'trumat_hadeshen', 'maarachot', 'payis2')))
case('שעון: ברקאי – תג ברקאי', P['barkai']['phase'] == 'barkai' and P['barkai']['when'] == 'עם עלות השחר')
case('שעון: מן הטלאים ואילך – בוקר, בלי חושך', all(s['phase'] == 'boker' and s['dark'] == 0 for s in c['stations'][9:]))
case('שעון: "משוער – לא הלכה"', c['estimate'] == 'משוער – לא הלכה')
case('שעון: לשון "לאור המערכה" מן המאומתים', any('לאור המערכה' in (q['quote'] or '') for q in c['quotes']))
case('שעון: מקורות התגים', t.PHASES['laila']['src'][0] == 'תמיד א,ד' and 'יומא כח,א' in t.PHASES['barkai']['src'])
bad = json.loads(json.dumps(TL)); bad['stations'][12]['end_min'] = -1; bad['stations'][12]['start_min'] = -3
case('שעון: תחנת לילה אחרי ברקאי – נעצר', raises(lambda: t.build_clock(bad, AP, LV)))

s = t.build_sound(SE, CU, AP, LV)
S = {x['key']: x for x in s['stations']}
case('קול: לכל תחנה קול', all(x['events'] for x in s['stations']) and len(s['stations']) == 26)
case('קול: שחיטה וזריקה – שקט בלבד', S['shechita']['silent'] and S['zrika']['silent'])
case('קול: יריחו – שער הגדול, מגריפה, שיר', all(any(e.get('jericho') for e in S[k]['events']) for k in ('shaar_heichal', 'magrefa', 'shir')))
case('קול: אין "דם" בתוויות', not any(t.BLOOD.search(e['label']) for x in s['stations'] for e in x['events']))
case('קול: "אדם" אינו דם', not t.BLOOD.search('אין אדם שומע קול חברו'))
case('קול: "אומת" רק מה שרשום ב-lashon_verified', t.wording(dict(wording='אומת', lashon_ref='בדוי א,א'), LV) == 'לא אומת'
     and t.wording(dict(wording='אומת', lashon_ref='תמיד ג,ז'), LV) == 'אומת')
case('קול: שער הגדול – לשון מאומתת', any(e.get('quote') and 'שער' in re.sub(r'[\u0591-\u05C7]', '', e['quote']['quote']) for e in S['shaar_heichal']['events']))
case('קול: זמני הסרט מן הרמזים', all('t0' in e for x in s['stations'] for e in x['events']))
case('קול: בלי מספרי משימות בהערות', not any('T-' in (e.get('note') or '') for x in s['stations'] for e in x['events']))
bad = json.loads(json.dumps(SE)); bad['events'].append(dict(id='X', station='shechita', kind='קול עבודה', label='סכין', level=2))
case('קול: קול בשחיטה – נעצר', raises(lambda: t.build_sound(bad, CU, AP, LV)))
bad = json.loads(json.dumps(SE)); [e.update(jericho=False) for e in bad['events'] if e['station'] == 'magrefa']
case('קול: מגריפה בלי יריחו – נעצר', raises(lambda: t.build_sound(bad, CU, AP, LV)))
case('קול: עיצוב קול אינו "אומת"', all(e.get('w') == 'עיצוב קול' for x in s['stations'] for e in x['events'] if e.get('design') and not e.get('silent')))
case('קול: בלי שמות קבצים ומשימות ברשימת יריחו', 'lashon_verified' not in s['jericho']['wording'] and 'T-' not in s['jericho']['wording'])
case('קול: רשימת יריחו מתמיד ג,ח', s['jericho']['src'] == 'תמיד ג,ח' and 'מגריפה' in s['jericho']['items'])
print(f'{OK} PASS, {FAIL} FAIL')
sys.exit(1 if FAIL else 0)
