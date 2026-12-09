#!/usr/bin/env python3
# בדיקות ל-tools/tour_census.py (שכבת "מפקד הדמויות" בסיור, T-344). הרצה: python3 -I tools/test_tour_census.py
# נתונים סינתטיים + (אם קיים) הדוח האמיתי work/figure_census/report.json.
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tour_census as tc
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OK = FAIL = 0


def case(name, cond):
    global OK, FAIL
    if cond: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name)


AP = dict(stations=[dict(n=8, key='payis2', title='הפייס השני', entry='payis'), dict(n=26, key='shir', title='השיר', entry='duchan'),
                    dict(n=15, key='zrika', title='הזריקה', text_only=True)])
REP = dict(model='vX', checks=[dict(id='F1', status='PASS', name='גובה', detail='', source='', figure=None)], figures=[
    dict(name='kohen_payis_01', col='kohen_omed', pos=[-93.0, 108.7, 16.0], rz=90, facing='מזרח', station='payis2', via='table'),
    dict(name='levi_shar_01', col='levi_shar', pos=[-46.0, 36.75, 16.0], rz=90, facing='מזרח', station='shir', via='table'),
    dict(name='kohen_12_azara_north', col='kohen_mizrak', pos=[-52.0, 47.5, 16.0], rz=0, facing='דרום', station=None, via='table'),
    dict(name='kohen_zorek', col='kohen_A', pos=[-60.0, 40.0, 16.0], rz=0, facing='דרום', station='zrika', via='table')])
TB = dict(figures={'kohen_payis_01': dict(station='payis2', why='עיגול הפייס (יומא כב,א; תמיד ג,א; v43, T-283)'),
                   'levi_shar_01': dict(station='shir', why='על הדוכן (תמיד ז,ג; ערכין ב,ג–ו)')})
d = tc.build(REP, TB, AP, entry_ids={'payis', 'duchan'})
ids = [f['id'] for f in d['figures']]
case('הזורק ובעל המזרק – לא מסומנים', ids == ['kohen_payis_01', 'levi_shar_01'] and len(d['hidden']) == 2)
case('לויים וכהנים – kind שונה', [f['kind'] for f in d['figures']] == ['kohen', 'levi'])
case('תחנה, מספר וערך', d['figures'][0]['sn'] == 8 and d['figures'][0]['entry'] == 'payis')
case('מקור מן הנימוק בלי מספרי משימה', d['figures'][0]['src'] == 'יומא כב,א; תמיד ג,א')
case('קבוצות בסדר העבודה', [g['station'] for g in d['groups']] == ['payis2', 'shir'])
case('ספירה', d['counts'] == dict(kohanim=1, leviim=1, hidden=2, total=4))
case('אין ערכים חסרים', d['missing_entries'] == [])
bad = json.loads(json.dumps(REP)); bad['figures'][0]['pos'][0] = -195.0
try: tc.build(bad, TB, AP); case('דמות בקודש הקדשים – נעצר', False)
except AssertionError: case('דמות בקודש הקדשים – נעצר', True)
rp = os.path.join(R, 'work', 'figure_census', 'report.json')
if os.path.exists(rp):
    real = tc.build(json.load(open(rp)), json.load(open(os.path.join(R, 'data', 'figure_stations.json'))), json.load(open(os.path.join(R, 'data', 'avoda_path.json'))))
    case('הדוח האמיתי – בלי FAIL ובלי סמן לזורק', real['fails'] == 0 and all('mizrak' not in f['proto'] for f in real['figures']))
    case('הדוח האמיתי – כל דמות עם כיוון פנים', all(f.get('facing') for f in real['figures']))
print('%d/%d' % (OK, OK + FAIL)); sys.exit(1 if FAIL else 0)
