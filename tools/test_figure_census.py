#!/usr/bin/env python3
# בדיקות יחידה ל-figure_census.py ("מפקד הדמויות", T-334). הרצה: python3 -I tools/test_figure_census.py
# נתונים סינתטיים (בלי bpy): דוכן, בן ארזא, שתי חצוצרות, לויים, כתות, כבש, טלה ושוחט.
import os, sys, copy, json, tempfile, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figure_census as fc
import direction_check as dc

OK = FAIL = 0


def case(name, got, want):
    global OK, FAIL
    if got == want: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, 'got', got, 'want', want)


PROTO = {k: dict(z0=0.0, z1=3.5, items=[], eyes=2) for k in ('kohen_A', 'kohen_B', 'kohen_chatzotzra', 'kohen_omed', 'kohen_avuka', 'kohen_mizrak',
                                                            'levi_shar', 'levi_kinor', 'levi_nevel', 'levi_tziltzal')}
PROTO['kohen_B']['items'] = [dict(name='log0_kohen_B', x=0, y=-0.6)]


def F(name, col, x, y, rz, z=16.0, **props):
    return dict(name=name, col=col, loc=[x, y, z], rz=rz, sz=1.0, props={k: str(v) for k, v in props.items()})


def base():
    figs = [F('levi_tziltzal_ben_arza', 'levi_tziltzal', -45.13, 45.0, 90),
            F('kohen_chatzotzra_1', 'kohen_chatzotzra', -45.13, 43.8, 90, note='עומד לימינו (דרום)'),
            F('kohen_chatzotzra_2', 'kohen_chatzotzra', -45.13, 46.2, 90, note='עומד לשמאלו (צפון)')]
    figs += [F('levi_shar_%02d' % i, 'levi_shar', -46.0, 36 + i, 90) for i in range(1, 13)]
    figs += [F('levi_kinor_%d' % i, 'levi_kinor', -45.13, 30 + i * 0.5, 90) for i in range(1, 10)]
    figs += [F('levi_nevel_%d' % i, 'levi_nevel', -45.13, 50 + i, 90) for i in range(1, 3)]
    figs += [F('kohen_kita_E_1', 'kohen_avuka', -160, 100, 90), F('kohen_kita_W_1', 'kohen_avuka', -180, 100, -90)]
    figs += [F('kohen_06_kevesh_up_east', 'kohen_A', -67, 0, 180), F('kohen_08_kevesh_down_west', 'kohen_A', -75, 4, 0)]
    figs += [F('kohen_shochet_tamid', 'kohen_omed', -81.3, 69.2, -90)]
    bounds = {'duchan': [-46.0, -44.0, -16.0, 107.0, 15.0, 16.0], 'mizbeach': [-86.17, -55.83, 20.83, 51.17, 16, 24.8],
              'kevesh': [-79.0, -63.0, -10.0, 21.64, 16, 24.8], 'heichal': [-192.0, -131.0, 35.0, 55.0, 16, 120], 'dvir': [-192.1, -192.0, 35.0, 55.0, 16, 120],
              'tale_tamid': [-83.78, -82.44, 68.64, 71.29, 16.04, 16.72], 'ezratKohanim': [-225, -46, -27.5, 117.5, 15.9, 16.0]}
    return dict(bounds=bounds, figures=figs, protos=copy.deepcopy(PROTO))


TABLE = {'figures': {}}
# D30 אושרה (לילה יג–טז); הבסיס הסינתטי פונה למזרח, ולכן הבדיקות רצות מול עותק של הרשם שבו D30 "ממתינה" – כמו כשנכתבו (T-357).
REGP = copy.deepcopy(dc.load_registry())
for _f in REGP['facts']:
    if _f['id'] == 'D30': _f['status'] = 'pending'; _f['pending_task'] = 'T-349'


def run(d, table=TABLE):
    res, sta = fc.run(d, table, REGP)
    return res, sta


def st(res, cid): return [r['status'] for r in res if r['id'] == cid]


# 1–3: כיוון פנים וימין
case('rz=90 – פנים מזרחה', fc.dirname(fc.facing(90)), 'מזרח')
case('rz=90 – ימין בדרום', fc.dirname(fc.right_of(90)), 'דרום')
case('rz=180 – פנים צפונה (העולה בכבש)', fc.dirname(fc.facing(180)), 'צפון')
case('rz=0 – ימין במערב (פנים לדרום)', fc.dirname(fc.right_of(0)), 'מערב')

R, S = run(base())
# 4: הבסיס תקין
case('בסיס – אין FAIL', [r['id'] for r in R if r['status'] == 'FAIL'], [])
case('F5 – אחד מימינו ואחד משמאלו', st(R, 'F5'), ['PASS'])
# 5: שתי החצוצרות באותו צד – FAIL
d = base(); d['figures'][2]['loc'][1] = 43.0
case('F5 – שתיהן בדרום – FAIL', st(run(d)[0], 'F5'), ['FAIL'])
# 6: בן ארזא פונה למערב – הערת "לימינו (דרום)" כבר לא נכונה – FAIL
d = base(); d['figures'][0]['rz'] = -90
case('F5 – הפוך פניו – ההערה סותרת – FAIL', st(run(d)[0], 'F5'), ['FAIL'])
# 7: חצוצרה לפניו (לא בצד) – FAIL
d = base(); d['figures'][1]['loc'] = [-43.6, 45.0, 16.0]; d['figures'][1]['props'] = {}
case('F5 – חצוצרה לפניו – FAIL', st(run(d)[0], 'F5'), ['FAIL'])
# 8: חסרה חצוצרה
d = base(); del d['figures'][2]
case('F5 – חצוצרה אחת – FAIL', st(run(d)[0], 'F5'), ['FAIL'])
# 9: ערכין – 8 כינורות, 7 נבלים, 11 לויים
d = base(); d['figures'] = [f for f in d['figures'] if f['name'] != 'levi_kinor_9']
case('F6 – 8 כינורות – FAIL', st(run(d)[0], 'F6'), ['FAIL'])
d = base(); d['figures'] += [F('levi_nevel_x%d' % i, 'levi_nevel', -45.13, 60 + i, 90) for i in range(5)]
case('F6 – 7 נבלים – FAIL', st(run(d)[0], 'F6'), ['FAIL'])
d = base(); d['figures'] = [f for f in d['figures'] if f['name'] != 'levi_shar_12']
case('F6 – 11 לויים – FAIL', st(run(d)[0], 'F6'), ['FAIL'])
# 10: לוי מחוץ לדוכן
d = base(); d['figures'][3]['loc'][0] = -60
case('F7 – לוי מחוץ לדוכן – FAIL', st(run(d)[0], 'F7'), ['FAIL'])
# 11: כתות הפוכות
d = base(); d['figures'][-5]['rz'] = -90
case('F8 – הכת המזרחית פונה למערב – FAIL', st(run(d)[0], 'F8'), ['FAIL'])
# 12: העולה בכבש פונה לדרום
d = base(); d['figures'][-3]['rz'] = 0
case('F9 – העולה פניו לדרום – FAIL', st(run(d)[0], 'F9'), ['FAIL'])
# 13: גובה
d = base(); d['figures'][0]['sz'] = 1.2
case('F1 – 4.2 אמות – FAIL', st(run(d)[0], 'F1'), ['FAIL'])
# 14: קודש הקדשים
d = base(); d['figures'].append(F('kohen_x', 'kohen_A', -200, 45, 0))
case('F11 – דמות בקודש הקדשים – FAIL', st(run(d)[0], 'F11'), ['FAIL'])
# 15: מזרק בקרן מזרחית צפונית – WARN, בצפונית מערבית – PASS
d = base(); d['figures'].append(F('kohen_12_azara_north', 'kohen_mizrak', -52, 47.5, -31))
case('F10 – מזרק בצפון-מזרח – WARN', st(run(d)[0], 'F10'), ['WARN'])
d = base(); d['figures'].append(F('kohen_m', 'kohen_mizrak', -84, 60, 0))
case('F10 – מזרק בצפון-מערב – PASS', st(run(d)[0], 'F10'), ['PASS'])
# 16: השוחט – במזרח הטלה ופניו למערב (תמיד ד,א)
case('F15 – השוחט תקין', st(R, 'F15'), ['PASS'])
d = base(); d['figures'][-1]['rz'] = 90
case('F15 – השוחט פניו למזרח – FAIL', st(run(d)[0], 'F15'), ['FAIL'])
d = base(); d['figures'][-1]['loc'][0] = -85
case('F15 – השוחט ממערב לטלה – FAIL', st(run(d)[0], 'F15'), ['FAIL'])
# 17: תחנות – טבלה גוברת על הקרוב; שדה station במודל גובר על הטבלה; הצעה לפי קרבה
d = base(); d['figures'].append(F('kohen_q', 'kohen_A', -95.0, 11.0, 0))
r, s = run(d)
case('F3 – הצעה לפי התחנה הקרובה (kiyor1)', s['kohen_q'][:2], ('kiyor1', 'nearest'))
r, s = run(d, {'figures': {'kohen_q': {'station': 'maalot', 'why': 'בדיקה'}}})
case('F3 – הטבלה גוברת', s['kohen_q'][:2], ('maalot', 'table'))
d['figures'][-1]['props']['station'] = 'shir'
r, s = run(d, {'figures': {'kohen_q': {'station': 'maalot'}}})
case('F3 – station במודל גובר', s['kohen_q'][:2], ('shir', 'model'))
# 18: F4 – שוחט עם תחנת shechita בקרן מזרחית צפונית – FAIL דרך R02
d = base(); d['figures'].append(F('kohen_z', 'kohen_omed', -50, 60, -90))
r, s = run(d, {'figures': {'kohen_z': {'station': 'shechita'}}})
case('F4 – תחנת shechita בצפון-מזרח – FAIL', [x['status'] for x in r if x['id'] == 'F4' and x.get('figure') == 'kohen_z'], ['FAIL'])
# 19: עצים ביד מחוץ למערכה
d = base(); d['figures'].append(F('kohen_w', 'kohen_B', -95.0, 11.0, 0))
case('F13 – עצים ליד הכיור – WARN', st(run(d)[0], 'F13'), ['WARN'])
# 20: direction_check קורא את הטבלה (T-334)
reg = dc.load_registry()
b = {k: v[:4] for k, v in base()['bounds'].items()}
b['__figures__'] = {'kohen_z': [-50, 60, 16, '']}
case('direction_check – בלי טבלה אין בדיקה', dc.check_figures(reg, b, table={}), [])
case('direction_check – עם הטבלה R02 FAIL', [x['status'] for x in dc.check_figures(reg, b, table={'kohen_z': 'shechita'})], ['FAIL'])
# 21: הטבלה במאגר מכסה כל דמות שבנתוני המודל האחרונים (אם נשמרו)
tab = fc.load_table()
case('data/figure_stations.json – לכל ערך station או נימוק', [k for k, v in tab['figures'].items() if not v.get('station') and not v.get('why')], [])
case('data/figure_stations.json – תחנות קיימות ב-avoda_path', sorted({v['station'] for v in tab['figures'].values() if v.get('station')} -
     {s['key'] for s in json.load(open(os.path.join(fc.ROOT, 'data', 'avoda_path.json'), encoding='utf-8'))['stations']}), [])
# 22: ציור – אין אדום מלבד FAIL, אין "דם" אלא בשלילה; כותרת בריווח 0.2
with tempfile.TemporaryDirectory() as t:
    p = os.path.join(t, 'c.svg'); svg = fc.draw(base(), R, S, 'v-test', p)
    import payis_roles as pr
    case('ציור – אין אדום בבסיס תקין', pr.red_colors(svg), [])
    case('ציור – "דם" רק בשלילה', pr.blood_words([svg]), [])
    case('ציור – כותרת בריווח 0.2', 'letter-spacing="0.2em"' in svg, True)

# 23: F16 – לויים על הדוכן פניהם למערב (T-357; הכרעת T-343, D30 ממתינה)
def f16(d, reg=None):
    return [(r['status']) for r in fc.run(d, TABLE, reg or REGP)[0] if r['id'] == 'F16']
REG = dc.load_registry()
d30 = next(f for f in REG['facts'] if f['id'] == 'D30')
case('D30 ברשם – מערב, מאושרת (לא ממתינה), axis facing', (d30['binding'], d30.get('status') != 'pending', d30['axis']), ('מערב', True, 'facing'))
case('F16 – בסיס (כולם למזרח), D30 ממתינה – WARN ולא FAIL', f16(base()), ['WARN'])
def west(d):
    for f in d['figures']:
        if fc.kind(f) in fc.F16_KINDS: f['rz'] = -90
    for f in d['figures']:   # בן ארזא פונה למערב – ימינו בצפון: מחליפים את ההערות
        if f['name'] == 'kohen_chatzotzra_1': f['props']['note'] = 'עומד לשמאלו (דרום)'
        if f['name'] == 'kohen_chatzotzra_2': f['props']['note'] = 'עומד לימינו (צפון)'
    return d
case('F16 – כולם למערב – PASS', f16(west(base())), ['PASS'])
case('F16 – כולם למערב: F5 עם הערות מוחלפות – PASS', st(run(west(base()))[0], 'F5'), ['PASS'])
case('F16 – כולם למערב: אין FAIL', [r['id'] for r in run(west(base()))[0] if r['status'] == 'FAIL'], [])
reg2 = copy.deepcopy(REG)
for f in reg2['facts']:
    if f['id'] == 'D30': f.pop('status', None); f.pop('pending_task', None)
case('F16 – D30 מאושרת ולוי אחד למזרח – FAIL', f16((lambda d: (d['figures'][5].__setitem__('rz', 90), d)[1])(west(base())), reg2), ['FAIL'])
reg3 = copy.deepcopy(REG); reg3['facts'] = [f for f in reg3['facts'] if f['id'] != 'D30']
case('F16 – בלי D30 ברשם – INFO', f16(base(), reg3), ['INFO'])
d = base(); d['figures'] = [f for f in d['figures'] if fc.kind(f) not in fc.F16_KINDS]
case('F16 – אין דמויות שיר – אין בדיקה', f16(d), [])
d = west(base()); d['figures'].append(F('kohen_azara_x', 'kohen_A', -60, 45, 90))
case('F16 – כהן בעזרה (לא על הדוכן) פניו למזרח – לא נספר', f16(d), ['PASS'])
case('direction_check – D30 אינו מייצר ממצאים בשכבת המודל', [x for x in dc.check_model(REG, {k: v[:4] for k, v in base()['bounds'].items()}) if x.get('fact') == 'D30'], [])

# F17 – מנין הלויים והכלים על הדוכן (T-380) ותיאום לפסקול
def f17(d, snd=None):
    old = fc.audio_layers
    if snd is not None: fc.audio_layers = lambda path=None: snd
    try: return [r['status'] for r in fc.run(d, TABLE, REGP)[0] if r['id'] == 'F17']
    finally: fc.audio_layers = old
SND = {'קול': 12, 'כינור': 9, 'נבל': 2, 'צלצל': 1}
case('F17 – בסיס 12/9/2/1 תואם לפסקול – PASS', f17(base(), SND), ['PASS'])
d = base(); d['figures'] = [f for f in d['figures'] if f['name'] != 'levi_shar_12']
case('F17 – 11 שרים – FAIL', f17(d, SND), ['FAIL'])
d = base(); d['figures'].append(F('levi_kinor_10', 'levi_kinor', -45.13, 40.0, 90))
case('F17 – 10 כינורות (כשר) ובפסקול 9 – WARN', f17(d, SND), ['WARN'])
d = base(); d['figures'].append(F('levi_tziltzal_2', 'levi_tziltzal', -45.13, 41.0, 90))
case('F17 – שני צלצלים – FAIL', f17(d, SND), ['FAIL'])
d = base(); d['figures'] += [F('levi_shar_%02d' % i, 'levi_shar', -46.0, 60 + i, 90) for i in range(13, 26)]
case('F17 – 25 שרים (מעל המינימום) – PASS', f17(d, SND), ['PASS'])
d = base()
for f in d['figures']:
    if f['name'] == 'levi_kinor_9': f['loc'][0] = -10.0
case('F17 – כינור מחוץ לדוכן אינו נספר (8 על הדוכן) – FAIL', f17(d, SND), ['FAIL'])

# F18 (v51, T-405): העם רק בעזרת ישראל / נשים, לא בעזרת כהנים (כלים א,ח)
def am_data(xs):
    d = base(); d['bounds']['ezratIsr'] = [-44.0, -33.0, -22.5, 112.5, 13.5, 13.5]; d['bounds']['en'] = [-28.0, 112.0, -27.5, 117.5, 6.0, 31.0]
    d['am'] = [dict(name='yisrael_am_%02d' % i, col='yisrael_A', loc=[x, 30.0 + i, 13.5], rz=-90.0, hidden=False,
                    bbox=[x - 0.8, x + 0.33, 29.3 + i, 30.7 + i]) for i, x in enumerate(xs)]
    return d
case('F18 – העם בעזרת ישראל, פניהם למערב – PASS', st(run(am_data([-40.0, -36.0]))[0], 'F18'), ['PASS'])
case('F18 – אחד מן העם בעזרת כהנים – FAIL', st(run(am_data([-40.0, -50.0]))[0], 'F18'), ['FAIL'])
case('F18 – גבו חוצה את קו שער ניקנור (‎-33) – FAIL', st(run(am_data([-33.2]))[0], 'F18'), ['FAIL'])
d = am_data([-40.0]); d['am'][0]['col'] = 'kohen_omed'
case('F18 – ישראל בפרוטוטיפ של כהן (בגדי כהונה) – FAIL', st(run(d)[0], 'F18'), ['FAIL'])
d = am_data([-40.0]); d['am'][0]['rz'] = 90.0
case('F18 – העם פונים למזרח – WARN', st(run(d)[0], 'F18'), ['WARN'])
case('F18 – אין קהל – INFO', st(run(base())[0], 'F18'), ['INFO'])

print('%d/%d' % (OK, OK + FAIL))
sys.exit(1 if FAIL else 0)
