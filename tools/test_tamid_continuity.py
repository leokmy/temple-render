#!/usr/bin/env python3
# בדיקות ל-tamid_continuity.py (T-408) ול-lashon_refs.py (T-406) – הממציא, לילה יח – על מאגר זעיר מסונתז.
import os, sys, json, copy, tempfile, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import tamid_continuity as tc
import lashon_refs as lr
ok = 0


def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, '' if cond else info); ok += bool(cond)
    if not cond:
        sys.exit(1)


def mk(path=None, plan=None, cues=None, events=None, narr=None, timeline=None, verified=None, entries=('beit_hamoked', 'menorah', 'ketoret')):
    T = tempfile.mkdtemp()
    for d in ('data', 'entries'):
        os.makedirs(os.path.join(T, d))
    def w(p, o, indent=1, nl=False):
        open(os.path.join(T, p), 'w', encoding='utf-8').write(json.dumps(o, ensure_ascii=False, indent=indent) + ('\n' if nl else ''))
    w('data/avoda_path.json', path or PATH)
    w('data/tamid_film_plan.json', plan or PLAN, nl=True)
    w('data/avoda_timeline.json', {'stations': copy.deepcopy((path or PATH)['stations'])})
    w('data/sound_map_cues.json', {'cues': CUES if cues is None else cues})
    w('data/sound_events.json', {'events': EVENTS if events is None else events})
    w('data/narration_tamid_v1.json', NARR if narr is None else narr)
    if timeline is not False:
        w('data/animatic_t377_timeline.json', timeline or TL)
    w('data/lashon_verified.json', verified or {'refs': {'תמיד א,א': {'quote': 'x', 'url': 'u'}, 'תמיד ג,ט': {'quote': 'y', 'url': 'u'},
                                                       'תמיד ו,ב': {'quote': 'z', 'url': 'u'}}})
    for e in entries:
        w('entries/%s.json' % e, {'id': e})
    return T


PATH = {'stations': [
    {'n': 1, 'key': 'moked', 'show': True, 'src': ['תמיד א,א', 'מידות א,ח (בית המוקד)'], 'entry': 'beit_hamoked'},
    {'n': 2, 'key': 'barkai', 'show': False, 'src': ['תמיד ג,ב'], 'entry': None},
    {'n': 3, 'key': 'hatava5', 'show': True, 'src': ['תמיד ג,ט', 'יומא יד,ב–טו,א', 'רמב"ם תמידין ומוספין ג (מספר ההלכה – לא אומת)'],
     'entry': 'menorah', 'abaye': ['hatava5']},
    {'n': 4, 'key': 'zrika', 'show': False, 'text_only': True, 'src': ['תמיד ד,א'], 'entry': None, 'abaye': ['dam_tamid']},
    {'n': 5, 'key': 'ketoret', 'show': True, 'src': ['תמיד ו,ב–ג'], 'entry': 'ketoret', 'abaye': ['ketoret']}]}


def row(k, n, a, b, entry, refs):
    return {'shot': 'TF_%s' % k, 'station_key': k, 'station_n': n, 'start': a, 'end': b, 'card': {'entry': entry, 'refs': refs}}


PLAN = {'film_seconds': 30.0, 'rows': [row('moked', 1, 0, 10, 'beit_hamoked', ['תמיד א,א']),
                                       row('hatava5', 3, 10, 20, 'menorah', ['תמיד ג,ט']),
                                       row('ketoret', 5, 20, 30, 'ketoret', ['תמיד ו,ב–ג'])]}
CUES = [{'id': 'C1', 'station': 'moked', 't0': 1, 't1': 5}, {'id': 'C3', 'station': 'hatava5', 't0': 11, 't1': 12},
        {'id': 'C5', 'station': 'ketoret', 't0': 21, 't1': 28, 'kind': 'שקט'}]
EVENTS = [{'id': 'E4', 'station': 'zrika', 'kind': 'שקט'}]
NARR = {'stations': [{'station': 1, 'key': 'moked', 'text': 'א'}, {'station': 3, 'key': 'hatava5', 'text': 'ב'},
                     {'station': 5, 'key': 'ketoret', 'text': 'ג'}], 'barkai': {'key': 'barkai', 'text': 'ברקאי'}}
TL = {'film_seconds': 30.0, 'stations': [{'key': 'moked', 'film_start': 0, 'film_end': 10}, {'key': 'hatava5', 'film_start': 10, 'film_end': 20},
                                         {'key': 'ketoret', 'film_start': 20, 'film_end': 30}]}

# 1. רצף שלם
r = tc.build(mk())
s = r['summary']
check('רצף שלם – PASS', s['status'] == 'PASS' and s['complete'] == 3 and s['shown'] == 3, [i for i in r['issues'] if i['severity'] != 'INFO'])
check('תחנה לא מוצגת – INFO בלבד', any(i['code'] == 'P0' and i['station'] == 'barkai' and i['severity'] == 'INFO' for i in r['issues']))
check('קריינות ברקאי נמצאת (אובייקט barkai)', next(t for t in r['stations'] if t['key'] == 'barkai')['narration'] == 1)
check('שקט מוצהר נחשב קול', next(t for t in r['stations'] if t['key'] == 'ketoret')['silence'])
check('לא אומת: טווח בין דפים, רמב"ם בלי הלכה; ו,ב–ג רק חצי מאומת',
      next(t for t in r['stations'] if t['key'] == 'hatava5')['unverified'] == ['יומא יד,ב–טו,א', 'רמב"ם תמידין ומוספין ג']
      and next(t for t in r['stations'] if t['key'] == 'ketoret')['unverified'] == ['תמיד ו,ב–ג'])

# 2. תחנה מוצגת בלי מקור – FAIL
p = copy.deepcopy(PATH); p['stations'][2]['src'] = []
pl = copy.deepcopy(PLAN); pl['rows'][1]['card']['refs'] = []
r = tc.build(mk(path=p, plan=pl))
check('תחנה מוצגת בלי מקור – FAIL', r['summary']['status'] == 'FAIL' and sum(i['code'] == 'S1' for i in r['issues']) == 2)

# 3. סדר אביי ומשנה: קטורת לפני הטבת חמש – FAIL
pl = copy.deepcopy(PLAN); pl['rows'][1]['start'], pl['rows'][1]['end'], pl['rows'][2]['start'], pl['rows'][2]['end'] = 20, 30, 10, 20
r = tc.build(mk(plan=pl))
codes = {i['code'] for i in r['issues'] if i['severity'] == 'FAIL'}
check('סדר שגוי – O1, O2 ו-O3', {'O1', 'O2', 'O3'} <= codes, codes)

# 4. פערים – WARN
pl = copy.deepcopy(PLAN); del pl['rows'][1]
r = tc.build(mk(plan=pl, narr={'stations': [{'key': 'moked', 'text': 'א'}]}, cues=[c for c in CUES if c['id'] != 'C1'],
                entries=('beit_hamoked', 'ketoret')))
codes = {(i['code'], i['station']) for i in r['issues'] if i['severity'] == 'WARN'}
check('אין שורה בתכנית, אין קריינות, אין קול, ערך חסר, חור בזמן', {('P1', 'hatava5'), ('N1', 'ketoret'), ('A1', 'moked'),
                                                                      ('E2', 'hatava5'), ('T1', 'ketoret')} <= codes, codes)
check('בלי FAIL – WARN', r['summary']['status'] == 'WARN')

# 5. זריקה בתכנית – FAIL (אין דם)
pl = copy.deepcopy(PLAN); pl['rows'].insert(2, row('zrika', 4, 20, 20, '', ['תמיד ד,א']))
check('זריקה בתכנית – FAIL', any(i['code'] == 'S0' for i in tc.build(mk(plan=pl))['issues']))

# 6. שעונים: רמז אחרון אחרי סוף הסרט; תכנית לא על שעון הקול
cues = CUES + [{'id': 'C9', 'station': 'ketoret', 't0': 29, 't1': 29.5}]
tl = copy.deepcopy(TL); tl['stations'][1]['film_start'] = 12; tl['stations'][1]['film_end'] = 21
r = tc.build(mk(cues=cues, timeline=tl))
codes = [i['code'] for i in r['issues']]
check('T2 סוף הסרט < רמז אחרון + 1', 'T2' in codes)
check('T5 התכנית מול שעון האנימטיק – אזהרה אחת', codes.count('T5') == 1)
r = tc.build(mk(cues=[{'id': 'X', 'station': 'hatava5', 't0': 25, 't1': 26}] + CUES[::2], timeline=False))
check('T4 רמז מחוץ לחלון (בלי אנימטיק – חלונות התכנית)', any(i['code'] == 'T4' for i in r['issues']))

# 7. lashon_refs: כותב רק את השדה, שומר עיצוב, --check
T = mk()
before = open(os.path.join(T, 'data/tamid_film_plan.json'), encoding='utf-8').read()
rep, stale = lr.apply(T)
check('lashon_refs כתב לשלושת הקבצים', stale > 0 and all(x.get('items') for x in rep))
d = json.load(open(os.path.join(T, 'data/avoda_path.json'), encoding='utf-8'))
check('lashon_refs בתחנה', d['stations'][2]['lashon_refs'] == ['יומא יד,ב–טו,א', 'רמב"ם תמידין ומוספין ג'] and d['stations'][0]['lashon_refs'] == ['מידות א,ח'])
after = open(os.path.join(T, 'data/tamid_film_plan.json'), encoding='utf-8').read()
check('עיצוב נשמר (indent 1, שורה אחרונה)', after.startswith('{\n "') and after.endswith('}\n') and before.endswith('}\n'))
pl = json.loads(after)
check('תכנית: lashon_refs משורה (card.refs)', pl['rows'][2]['lashon_refs'] == ['תמיד ו,ב–ג'])
check('ריצה שנייה – אין שינוי', lr.apply(T, check=True)[1] == 0)
rc = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'tamid_continuity.py'), '--root', T, '--out', os.path.join(T, 'out')],
                    capture_output=True, text=True)
check('CLI: md ו-json, קוד 0', rc.returncode == 0 and os.path.exists(os.path.join(T, 'out', 'tamid_continuity.md'))
      and os.path.exists(os.path.join(T, 'out', 'tamid_continuity.json')), rc.stdout + rc.stderr)
print('test_tamid_continuity: %d PASS' % ok)
