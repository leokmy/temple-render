#!/usr/bin/env python3
# בדיקות יחידה ל-nisuch_shir_sync.py (T-1072, הממציא, תחנה 1). הרצה: python3 -I tools/test_nisuch_shir_sync.py
# רץ בלי scipy, בלי ffmpeg ובלי bpy. ציר זמן סינתטי תקין + בקרות שליליות (כל אחת מכשילה רק את הבדיקה שלה),
# ובסוף – הנתונים האמיתיים: סדר המשנה (N1–N8, N12) חייב לעבור; מאז T-1102 / T-1114 (תחנה 2) גם N9–N11 נאכפות:
# תקיעה אחת לכל פרק (תמיד ז,ג), צלצל אחד (רמב"ם כלי המקדש ג,ד), והשירה על הפרקים.
import os, sys, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nisuch_shir_sync as N

OK = FAIL = 0


def case(name, got, want):
    global OK, FAIL
    if got == want: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, 'got', got, 'want', want)


MODS = N._sfx_modules()
S = MODS[0]


def C(id, t0, t1, instrument=None, sfx=None, kind='כלי'):
    d = dict(id=id, t0=t0, t1=t1, kind=kind, instrument=instrument)
    if sfx: d['sfx'] = sfx
    return d


def good(with_sfx=False):
    """ציר תקין. with_sfx=False: הרמזים בלי sfx (temp_track). with_sfx=True: השיר כ-sfx אחד שכולל צלצל ותקיעות,
    והרמזים והפרקים נגזרים מן ה-timeline שלו – כך נראה ציר מסונכרן."""
    if not with_sfx:
        cues = [C('S25_chatzotzrot_trt', 10, 12.2, 'חצוצרה'), C('S25_sudarin', 13, 13.5, kind='שקט'), C('S25_tziltzal', 13.5, 14.4, 'צלצל'),
                C('S26_tekiot_prakim#1', 14.6, 15.5, 'חצוצרה'), C('S26_shir', 15.5, 23.5, 'שיר'),
                C('S26_tekiot_prakim#2', 17.7, 18.6, 'חצוצרה'), C('S26_tekiot_prakim#3', 20.8, 21.7, 'חצוצרה')]
        pr = [(15.5, 17.7), (18.6, 20.8), (21.7, 23.5)]
    else:
        at = 14.0; T = S.timeline(9.0); a = lambda k: (round(at + T[k][0], 3), round(at + T[k][1], 3))
        cues = [C('S25_chatzotzrot_trt', 10, 12.2, 'חצוצרה', 'chatzotzrot'), C('S25_sudarin', 13.4, 13.9, kind='שקט'),
                C('S25_tziltzal', 14.0, 14.2, None, None, kind='סימון'),            # הצלצל עצמו – בתוך shir_halviim
                C('S26_shir', at, at + 9.0, 'שיר', 'shir_halviim')]
        cues[2]['inside'] = 'S26_shir'
        for k in (1, 2, 3):
            t = a('tekia%d' % k); c = C('S26_tekiot_prakim#%d' % k, t[0], t[1], None, None, kind='סימון'); cues.append(c)
        pr = [(a('tekia%d' % k)[1], a('perek%d' % k)[1]) for k in (1, 2, 3)]
    film = dict(prakim=dict(list=[dict(perek=k + 1, t0=p[0], t1=p[1], tekia_before='S26_tekiot_prakim#%d' % (k + 1)) for k, p in enumerate(pr)]),
                subtitles=dict(cues=[dict(id='SUB%d' % (k + 1), perek=k + 1, t0=p[0] + 0.1, t1=p[1] - 0.07) for k, p in enumerate(pr)]))
    return cues, film


def st(res):
    return {r['id']: r['status'] for r in res}


def fails(cues, film):
    return sorted(r['id'] for r in N.compute(cues, film, MODS) if r['status'] == 'FAIL')


def mod(fn, with_sfx=False):
    cues, film = good(with_sfx); cues = copy.deepcopy(cues); film = copy.deepcopy(film)
    by = {c['id']: c for c in cues}; fn(by, cues, film); return fails(cues, film)


# --- ציר תקין ---
cues, film = good()
r = st(N.compute(cues, film, MODS))
case('תקין: אין FAIL', [k for k, v in r.items() if v == 'FAIL'], [])
case('תקין: אין WARN', [k for k, v in r.items() if v == 'WARN'], [])
case('תקין: N11 מדולג כשאין sfx של שיר', r['N11'], 'SKIP')
case('תקין: 12 בדיקות לפחות', len(r) >= 12, True)

# --- בקרות שליליות – כל אחת מכשילה רק את שלה ---
def f_n1(by, cues, film): by['S25_chatzotzrot_trt'].update(t0=12.5, t1=13.2)
case('N1: תר"ת אחרי תחילת הסודרין', mod(f_n1), ['N1'])

def f_n2(by, cues, film): by['S25_sudarin'].update(t0=13.6, t1=14.1)
case('N2: הסודרין אחרי הצלצל', mod(f_n2), ['N2'])

def f_n3(by, cues, film):
    by['S25_tziltzal'].update(t0=15.6, t1=15.9)
case('N3+N4+N6 (+N9: התקיעה הראשונה נשארת לפני הצלצל): הצלצל אחרי תחילת השיר', mod(f_n3), ['N3', 'N4', 'N6', 'N9'])

def f_n4(by, cues, film): cues.append(C('X_kinor', 11.0, 12.0, 'כינור'))
case('N4: כינור לפני הצלצל', mod(f_n4), ['N4'])

def f_n5(by, cues, film):
    cues[:] = [c for c in cues if c['id'] != 'S26_tekiot_prakim#3']; film['prakim']['list'].pop(); film['subtitles']['cues'].pop()
    film['prakim']['list'][-1]['t1'] = 23.5
case('N5: שתי תקיעות בלבד', mod(f_n5), ['N5', 'N9'])

def f_n6(by, cues, film):
    by['S26_tekiot_prakim#1'].update(t0=15.6, t1=16.5); film['prakim']['list'][0]['t0'] = 16.5; film['subtitles']['cues'][0]['t0'] = 16.6
case('N6: התקיעה הראשונה בתוך השירה', mod(f_n6), ['N6'])

def f_n7(by, cues, film):
    by['S26_tekiot_prakim#3'].update(t0=23.6, t1=24.5); film['prakim']['list'][2].update(t0=24.5, t1=23.5)
    film['subtitles']['cues'].pop()
case('N7: תקיעה אחרי סוף השיר (שיטת הברטנורא – לא הכרעת הסרט)', 'N7' in mod(f_n7), True)

def f_n8a(by, cues, film): film['prakim']['list'][1]['t0'] = 19.4; film['subtitles']['cues'][1]['t0'] = 19.5
case('N8: פרק שאינו מתחיל בסוף התקיעה', mod(f_n8a), ['N8'])

def f_n8b(by, cues, film): film['subtitles']['cues'][1]['t0'] = 18.0
case('N8: כתובית בזמן תקיעה', mod(f_n8b), ['N8'])

def f_n10(by, cues, film): cues.append(C('X_tziltzal2', 16.0, 16.5, 'צלצל'))
case('N10: שני צלצלים', mod(f_n10), ['N10'])

def f_n12(by, cues, film): cues.append(C('S26_chalil', 16.0, 17.0, 'חליל'))
case('N12: חליל ביום חול', mod(f_n12), ['N12'])

res = N.compute(*((lambda c, f: (c, f))(*good())), mods=MODS, day='sukkot')
case('N12 לא נבדק ביום שאינו חול', 'N12' in st(res), False)

def f_w(by, cues, film): by['S25_sudarin'].update(t0=12.3, t1=12.8)
c2, f2 = good(); c2 = copy.deepcopy(c2); f_w({c['id']: c for c in c2}, c2, f2)
case('N2b: פער גדול בין הסודרין לצלצל – WARN בלבד', st(N.compute(c2, f2, MODS)).get('N2b'), 'WARN')

def f_w6(by, cues, film): by['S25_tziltzal'].update(t0=12.0, t1=12.9); by['S25_sudarin'].update(t0=11.5, t1=12.0); by['S25_chatzotzrot_trt'].update(t0=9, t1=11.2)
c3, f3 = good(); c3 = copy.deepcopy(c3); f_w6({c['id']: c for c in c3}, c3, f3)
r3 = st(N.compute(c3, f3, MODS))
case('N6b: תקיעה רחוקה מן הצלצל – WARN ולא FAIL', (r3.get('N6b'), r3['N6']), ('WARN', 'PASS'))

case('N0: חסר רמז', fails([c for c in good()[0] if c['id'] != 'S25_sudarin'], None), ['N0'])

# --- sfx: שיר שכולל צלצל ותקיעות ---
cs, fs = good(True)
rs = st(N.compute(cs, fs, MODS))
case('sfx מסונכרן: אין FAIL', [k for k, v in rs.items() if v == 'FAIL'], [])
case('sfx מסונכרן: N11 נבדק ועובר', rs['N11'], 'PASS')
ev = N.heard(cs, MODS)
case('heard: shir_halviim משמיע צלצל אחד ושלוש תקיעות', (sum(e['kind'] == 'tziltzal' for e in ev), sum(e['kind'] == 'tekia' and e['cue'] == 'S26_shir' for e in ev)), (1, 3))
case('heard: chatzotzrot = שתי תקיעות ותרועה', (sum(e['kind'] == 'tekia' and e['cue'] == 'S25_chatzotzrot_trt' for e in ev), sum(e['kind'] == 'terua' for e in ev)), (2, 1))

def f_double(by, cues, film):
    for k in (1, 2, 3):
        c = by['S26_tekiot_prakim#%d' % k]; c['sfx'] = 'tekia'; c['t0'] -= 0.9; c['t1'] -= 0.9     # תקיעה נוספת מחוץ לשיר – כפולה
case('N9: תקיעות כפולות (sfx tekia + התקיעות שבתוך השיר)', 'N9' in mod(f_double, True), True)

def f_tz(by, cues, film): by['S25_tziltzal'].update(instrument='צלצל', t0=13.0, t1=13.4); by['S25_sudarin'].update(t0=12.4, t1=12.9)
case('N10: צלצל ברמז וגם בתוך השיר', mod(f_tz, True), ['N10'])

def f_n11(by, cues, film):
    for p in film['prakim']['list'][1:]: p['t0'] += 0.0
    film['prakim']['list'][0]['t1'] -= 0.8; film['subtitles']['cues'][0]['t1'] -= 0.8
case('N11: פרק בקובץ הסרט שאינו על השירה', mod(f_n11, True), ['N11'])

# --- T-1102: מיקס מונע-רמזים – הצלצל והתקיעות מן הרמזים, השיר בלי צלצל ובלי תקיעות, וחלונות השירה מקובץ הסרט ---
def good_ext():
    cues, film = good(); cues = copy.deepcopy(cues); film = copy.deepcopy(film); by = {c['id']: c for c in cues}
    by['S25_tziltzal']['sfx'] = 'tziltzal'; by['S25_chatzotzrot_trt']['sfx'] = 'chatzotzrot'
    for k in (1, 2, 3): by['S26_tekiot_prakim#%d' % k]['sfx'] = 'tekia'
    by['S26_shir'].update(sfx='shir_halviim', sfx_args=dict(plan='film', tekiot=False, tziltzal=False))
    return cues, film

def mod_ext(fn):
    cues, film = good_ext(); by = {c['id']: c for c in cues}; fn(by, cues, film); return fails(cues, film)

ce, fe = good_ext(); re_ = st(N.compute(ce, fe, MODS))
case('מונע-רמזים: אין FAIL ואין WARN', [k for k, v in re_.items() if v in ('FAIL', 'WARN')], [])
case('מונע-רמזים: N9, N10, N11 נבדקות ועוברות', (re_['N9'], re_['N10'], re_['N11']), ('PASS', 'PASS', 'PASS'))
ev = N.heard(ce, MODS, fe)
case('heard מונע-רמזים: השיר אינו משמיע צלצל ותקיעה; צלצל אחד ושלוש תקיעות פרקים מן הרמזים',
     (sum(e['kind'] in ('tziltzal', 'tekia') and e['cue'] == 'S26_shir' for e in ev), sum(e['kind'] == 'tziltzal' for e in ev),
      sum(e['kind'] == 'tekia' and e['cue'].startswith('S26_tekiot') for e in ev)), (0, 1, 3))
kw = N.shir_kwargs({c['id']: c for c in ce}['S26_shir'], ce, fe)
case('plan מקובץ הסרט: (תחילת תקיעה, סוף תקיעה, סוף פרק) יחסית לתחילת רמז השיר', kw['plan'], [(-0.9, 0.0, 2.2), (2.2, 3.1, 5.3), (5.3, 6.2, 8.0)])

def f_e9(by, cues, film): del by['S26_shir']['sfx_args']['tekiot']
case('N9: תקיעות גם בתוך השיר וגם ברמזים – נדחה (התקיעה שבקול הייתה מתחילה לפני הרמז)', mod_ext(f_e9), ['N9'])

def f_e10(by, cues, film): del by['S26_shir']['sfx_args']['tziltzal']
case('צלצל גם בתוך השיר וגם ברמז – נדחה (FAIL)', mod_ext(f_e10), ['N9'])

def f_e11(by, cues, film): del by['S26_shir']['sfx_args']['plan']
case('N11: בלי plan – השירה אינה על הפרקים', mod_ext(f_e11), ['N11'])

def f_e9b(by, cues, film):
    for k in (1, 2, 3): by['S26_tekiot_prakim#%d' % k].update(instrument=None, kind='סימון'); del by['S26_tekiot_prakim#%d' % k]['sfx']
case('N9: התקיעות הוצאו מן השיר ואין להן רמז שמשמיע – אפס תקיעות', mod_ext(f_e9b), ['N9'])

def f_e10b(by, cues, film): by['S25_tziltzal'].update(instrument=None, kind='סימון'); del by['S25_tziltzal']['sfx']
case('N10: הצלצל הוצא מן השיר ואין לו רמז שמשמיע – אפס הקשות', mod_ext(f_e10b), ['N10'])

for bad_plan, why in (([(0.0, 0.9, 0.5)], 'סוף פרק לפני סוף התקיעה'), ([(0.0, 0.9, 3.0), (2.5, 3.4, 6.0)], 'תקיעה לפני סוף הפרק הקודם'), ([(0.0, 0.9, 1.5)], 'פרק קצר מדי')):
    try: S.timeline(plan=bad_plan); got = 'אין שגיאה'
    except ValueError: got = 'ValueError'
    case('plan שגוי (%s) נדחה' % why, got, 'ValueError')
case('הציר הישן לא השתנה (span=9, בלי plan)', (S.timeline(9.0)['tziltzal'], S.timeline(9.0)['tekia1'], S.timeline(9.0)['shir1'], S.timeline(9.0)['end']),
     (0.0, (0.25, 0.8333), (0.9533, 3.0667), 9.0))

case('_clusters', [len(c) for c in N._clusters([1.0, 1.1, 2.0, 5.0, 5.25])], [2, 1, 2])
case('ייבוא בלי scipy לא משאיר מודול מדומה', all(type(sys.modules.get(m)).__name__ != 'MagicMock' for m in ('scipy', 'scipy.signal')), True)

# --- T-1299: N13 – "ועל כל תקיעה השתחויה" (תמיד ז,ג), מול דוח פס הקול ---
cues, film = good()
TEKS = sorted([c for c in cues if c['id'].startswith('S26_tekiot_prakim')], key=lambda c: c['t0'])
def track(corr=0.2, delay=0.007):
    return dict(hishtachavayot=[dict(after=c['id'], t0=c['t1'], t1=c['t1'] + 1.2, onset=round(c['t1'] + delay, 3), cut=False,
                                     in_silence=False, channel_corr=corr) for c in TEKS])
def n13(tr, cu=None):
    return {r['id']: r['status'] for r in N.compute(cu or cues, film, MODS, track=tr) if r['id'].startswith('N13')}
case('N13: בלי דוח פס קול – SKIP (ואין N13b)', n13(None), {'N13': 'SKIP'})
case('N13: שלוש השתחוויות בזמנן, המון – PASS', n13(track()), {'N13': 'PASS', 'N13b': 'PASS'})
case('N13: התקין עם דוח פס קול – אין FAIL ואין WARN בכל הבדיקות',
     [r['id'] for r in N.compute(cues, film, MODS, track=track()) if r['status'] in ('FAIL', 'WARN')], [])
t = track(); t['hishtachavayot'].pop()
case('N13: רק שתי השתחוויות – FAIL', n13(t)['N13'], 'FAIL')
t = track(); t['hishtachavayot'].append(dict(t['hishtachavayot'][0]))
case('N13: השתחוויה כפולה לאותה תקיעה (ארבע) – FAIL', n13(t)['N13'], 'FAIL')
t = track(); t['hishtachavayot'][1]['after'] = 'S25_chatzotzrot_trt'
case('N13: השתחוויה אחרי תר"ת ולא אחרי תקיעת פרק – FAIL', n13(t)['N13'], 'FAIL')
case('N13: תחילה 0.30 ש\' אחרי התקיעה – עדיין PASS', n13(track(delay=0.30))['N13'], 'PASS')
case('N13: תחילה 0.35 ש\' אחרי התקיעה – FAIL', n13(track(delay=0.35))['N13'], 'FAIL')
case('N13: תחילה 0.2 ש\' לפני סוף התקיעה – FAIL', n13(track(delay=-0.2))['N13'], 'FAIL')
t = track(); t['hishtachavayot'][2]['onset'] = None
case('N13: השתחוויה שאינה נשמעת (אין onset) – FAIL', n13(t)['N13'], 'FAIL')
t = track(); t['hishtachavayot'][0]['in_silence'] = True
case('N13: השתחוויה בחלון שקט – FAIL', n13(t)['N13'], 'FAIL')
t = track(); t['hishtachavayot'][2]['cut'] = True
case('N13: השתחוויה שנחתכה מסוף הסרט אינה נספרת – FAIL (שתיים)', n13(t)['N13'], 'FAIL')
cu2 = copy.deepcopy(cues)
for c in cu2:
    if c['id'] == 'S26_tekiot_prakim#2': c['t0'] -= 1.0; c['t1'] -= 1.0
case('N13: הרמזים זזו אחרי שפס הקול נבנה (פס קול ישן) – FAIL', n13(track(), cu2)['N13'], 'FAIL')
case('N13b: מתאם 0.95 (קול אחד משוכפל) – FAIL', n13(track(corr=0.95)), {'N13': 'PASS', 'N13b': 'FAIL'})
case('N13b: מתאם -0.8 (הערוצים מבטלים זה את זה) – FAIL', n13(track(corr=-0.8))['N13b'], 'FAIL')
case('N13b: פס קול בלי מדידה (לפני T-1299) – WARN, לא FAIL', n13(track(corr=None)), {'N13': 'PASS', 'N13b': 'WARN'})
t = track(); t['hishtachavayot'][1]['channel_corr'] = None
case('N13b: מדידה חסרה רק באחת – FAIL', n13(t)['N13b'], 'FAIL')
case('N13: דוח בלי hishtachavayot כלל – FAIL', n13({})['N13'], 'FAIL')
case('latest_track: הדוח בעל הגרסה הגבוהה ביותר קיים', bool(N.latest_track()) and os.path.isfile(N.latest_track()), True)

# --- הנתונים האמיתיים ---
real = st(N.run())
case('אמיתי (T-1299): N13 – שלוש השתחוויות בזמנן בפס הקול האחרון שבמאגר', real.get('N13'), 'PASS')
print('INFO אמיתי: N13b=%s (WARN עד שייבנה פס קול חדש עם ההשתחוויה בסטראו – T-1330)' % real.get('N13b'))
case('אמיתי: סדר המשנה והרמב"ם (N1–N8, N12) – אין FAIL', [k for k in ('N0', 'N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'N7', 'N8', 'N12') if real.get(k) == 'FAIL'], [])
case('אמיתי (T-1102 / T-1114): תקיעה אחת לכל פרק, צלצל אחד, השירה על הפרקים – N9, N10, N11 עוברות',
     (real.get('N9'), real.get('N10'), real.get('N11')), ('PASS', 'PASS', 'PASS'))
print('INFO אמיתי: N6b=%s (WARN – מדווח, לא נאכף כאן – T-1103)' % real.get('N6b'))

print('%d/%d' % (OK, OK + FAIL))
sys.exit(1 if FAIL else 0)
