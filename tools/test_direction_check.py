#!/usr/bin/env python3
# בדיקות יחידה ל-direction_check.py ("מצפן הכיוונים"). הרצה: python3 -I tools/test_direction_check.py
import os, sys, json, copy, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import direction_check as dc

REG = dc.load_registry()
OK = FAIL = 0


def st(text, path='/summary', entry_id=None, ref=None, fact=None, where='test'):
    r = dc.scan_text(text, REG, where, entry_id=entry_id, path=path, ref=ref)
    if fact: r = [x for x in r if x['fact'] == fact]
    return [x['status'] for x in r]


def case(name, got, want):
    global OK, FAIL
    if got == want: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, 'got', got, 'want', want)


# 1–4: הכרעה, דעה אחרת בלי ייחוס, עם ייחוס, טבלת מחלוקות
case('גזית בצפון – כהכרעה', st('לשכת הגזית בצפון העזרה.', fact='D01'), ['OK'])
case('גזית בדרום בלי ייחוס – FAIL', st('לשכת הגזית בדרום העזרה.', fact='D01'), ['FAIL'])
case('גזית בדרום לפי דפוס המשנה – INFO', st('לפי דפוס המשנה לשכת הגזית בדרום העזרה.', fact='D01'), ['INFO'])
case('טבלת מחלוקות – INFO', st('העץ, הגולה, הגזית – בדרום', path='/disputes/0/views/0/view', fact='D01', where='entries/lishchot_haazara.json'), ['INFO'])
# 5: פריט שרשרת שה-ref שלו הוא מקור הדעה האחרת
case('ref מידות ה,ד – INFO', st('שבדרום – העץ, הגולה, הגזית', path='/chain/2/point', ref='מידות ה,ד', fact='D01', where='entries/lishchot_haazara.json'), ['INFO'])
# 6: רשימה – כיוון אחד לכל השמות, כולל כינוי קצר בהקשר לשכות
r = dc.scan_text('שש הלשכות: בצפון הגזית, הגולה והעץ; בדרום המלח, הפרוה והמדיחין.', REG, 't', path='/text')
case('רשימת לשכות כרמב"ם – הכל OK, שש טענות', sorted((x['fact'], x['status']) for x in r),
     [('D01', 'OK'), ('D02', 'OK'), ('D03', 'OK'), ('D04', 'OK'), ('D05', 'OK'), ('D06', 'OK')])
# 7: יחס אל המקום ("במזרח הכבש") אינו טענה על הכבש; תנועה ("הופך פניו לצפון") אינה מקום
case('במזרח הכבש / פניו לצפון – אין טענה על הכבש', st('יורד לרצפה, הופך פניו לצפון, הולך במזרח הכבש כעשר אמות.', fact='D09'), [])
# 8: טווח ("מצפון לדרום", "צפון-דרום") ו"מערב עד בוקר" – לא כיוון
case('טווח מצפון לדרום – אין טענה', st('חלוקת העזרה מצפון לדרום: הננסין, הטבעות והמזבח.', fact='D08'), [])
case('מנורה – נרות צפון-דרום – אין טענה', st('מנורה — נרות בכיוון צפון-דרום', fact='D12'), [])
case('מערב עד בוקר – אין טענה', st('המנורה דולקת מערב עד בוקר.', fact='D12'), [])
# 9: שני מקומות ושני כיוונים – שיוך לפי מקטע
case('בצפון – השולחן, ובדרום – המנורה', sorted(st('בצפון – השולחן, ובדרום – המנורה, משוכים מן הכותל.')), ['OK', 'OK'])
case('המנורה בדרום והשולחן בצפון', sorted(st('המנורה בדרום והשולחן בצפון.')), ['OK', 'OK'])
case('המנורה בצפון – FAIL', st('המנורה בצפון ההיכל.', fact='D12'), ['FAIL'])
# 10: ראש סוגריים; תואר של שם אחר
case('שלושה בצפון (… בית המוקד)', st('שלושה בצפון (g-50, g-80, בית המוקד), שלושה בדרום (g-65).', fact='D07'), ['OK'])
case('לפשפש הצפוני – אינו טענה על המנורה', st('הכהן שזכה בדישון המנורה הולך לפשפש הצפוני.', fact='D12'), [])
case('פינה דרומית-מזרחית של בית המוקד – אין טענה', st('פינה דרומית-מזרחית של בית המוקד · בקודש', fact='D07'), [])
# 11: היפוך – "הפנימית סגורה בדרום" = פרופה בצפון
case('פרוכת פנימית סגורה בדרום – OK', st('הפרוכת הפנימית סגורה בדרום.', fact='D13'), ['OK'])
case('החיצונה פרופה מן הדרום והפנימית מן הצפון', sorted(st('שתי הפרוכות: החיצונה פרופה מן הדרום והפנימית מן הצפון.')), ['OK', 'OK'])
# 12: שם הערך המובלע
case('ערך הגזית: "בדרום העזרה" בלי שם – FAIL', st('אחת משש הלשכות שבעזרה – בדרום העזרה.', entry_id='lishkat_hagazit', fact='D01'), ['FAIL'])
case('לשכת דיר העצים אינה לשכת העץ', st('לשכת דיר העצים בדרום.', fact='D03'), [])
# 13: כללי לשון – הכבש
case('עולים בימין ויורדים בשמאל – תקין', st('הכבש – עולים בימין ויורדים בשמאל.', fact='R01'), [])
case('עולה בשמאל הכבש – FAIL', st('הכהן עולה בשמאל הכבש למזבח.', fact='R01'), ['FAIL'])
case('עולים במערב הכבש – FAIL', st('עולים במערב הכבש ויורדים במזרחו.', fact='R01'), ['FAIL'])
# 14: שחיטת התמיד
case('של שחר בקרן צפונית מערבית – תקין', st('תמיד של שחר נשחט על קרן צפונית-מערבית, ושל בין הערבים על קרן מזרחית-צפונית.', fact='R02'), [])
case('של שחר בקרן מזרחית צפונית – FAIL', st('תמיד של שחר נשחט על קרן מזרחית צפונית בטבעת השנייה.', fact='R02'), ['FAIL'])
# 15: פשפש
case('נכנס בפשפש הדרומי – FAIL', st('הכהן נכנס בפשפש הדרומי אל התא.', fact='R03'), ['FAIL'])
case('שבדרום לא נכנס בו אדם – תקין', st('שני פשפשין, אחד בצפון ואחד בדרום; שבדרום לא נכנס בו אדם מעולם.', fact='R03'), [])
# 16: שכבת המודל – גבולות מלאכותיים
B = {'azara': [-225, -27, -28, 118], 'heichal': [-192, -131, 35, 55], 'mizbeach': [-86, -56, 21, 51], 'har': [-244, 244, -244, 244],
     'gazit': [-111, -90, 105, 124], 'kevesh': [-79, -63, 55, 80], 'melach': [-123, -106, 105, 124]}
m = {x['fact']: x['status'] for x in dc.check_model(REG, B)}
case('מודל: הגזית בצפון OK, כבש בצפון FAIL, המלח בצפון PENDING (T-315)', (m['D01'], m['D09'], m['D04']), ('OK', 'FAIL', 'PENDING'))
# 17: שכבת הנתונים – תחנת פייס בדרום כשהמודל כבר בצפון; רגל כבש בצד הלא נכון; עקבים – יוצא מן הכלל
tmp = tempfile.mkdtemp()
os.makedirs(os.path.join(tmp, 'data'))
json.dump({'stations': [{'key': 'payis1', 'pos': [-39, -14]}, {'key': 'payis2', 'pos': [-95, 106]},
                        {'key': 'x', 'legs': [{'kind': 'kevesh_up', 'pts': [[-75, -11], [-73, 30]]}, {'kind': 'kevesh_down', 'pts': [[-73, 30], [-75, -11]]},
                                              {'kind': 'kevesh_up_heels', 'pts': [[-75, -11], [-83, 23]]}]}]},
          open(os.path.join(tmp, 'data', 'route_track_tamid.json'), 'w'))
json.dump({'stations': [{'key': 'shechita', 'pos': [-60, 66, 16]}]}, open(os.path.join(tmp, 'data', 'avoda_path.json'), 'w'))
B2 = dict(B, kevesh=[-79, -63, -10, 21])
d = dc.check_data(REG, B2, tmp)
def by(f): return [x['status'] for x in d if x['fact'] == f]
case('נתונים: פייס בדרום FAIL, פייס ליד הלשכה OK', by('D01'), ['FAIL', 'OK'])
case('נתונים: עלייה במערב FAIL, ירידה במערב OK, עקבים INFO', by('R01'), ['FAIL', 'OK', 'INFO'])
case('נתונים: שחיטה מזרחית למזבח – FAIL; בית המטבחיים בצפון OK', (by('R02'), by('D08')), (['FAIL'], ['OK']))
# 18: ריצה על המאגר בלי מודל – מבנה תקין
rep = dc.run(REG, None)
case('ריצה על המאגר – יש טקסטים ושכבת נתונים', (rep['texts_scanned'] > 1000, 'נתונים' in rep['summary']), (True, True))

# ---------------- לילה יא: T-321 (פינות עזרת נשים, שערים, "סמוכין למערב", רשם הלשון) ----------------
r = dc.scan_text('ארבע לשכות בפינות: דרומית מזרחית – לשכת הנזירים; מזרחית צפונית – לשכת דיר העצים; צפונית מערבית – לשכת המצורעים; מערבית דרומית – לשכת בית שמניה.', REG, 't', path='/text')
case('T-321 ארבע הלשכות בפינות – OK', sorted((x['fact'], x['status']) for x in r), [('D20', 'OK'), ('D21', 'OK'), ('D22', 'OK'), ('D23', 'OK')])
case('T-321 כותרת "(דרום-מזרח)" – OK', st('לשכת הנזירים (דרום-מזרח)', fact='D20'), ['OK'])
case('T-321 הנזירים בצפון-מזרח – FAIL', st('לשכת הנזירים בפינה הצפונית מזרחית של עזרת נשים.', fact='D20'), ['FAIL'])
case('T-321 "של עזרת נשים" אינו טענה על עזרת נשים', st('לשכת הנזירים בפינה הדרומית מזרחית של עזרת נשים.', fact='D16'), [])
case('T-321 לשכת דיר העצים אינה לשכת העץ (גם במצב פינה)', st('לשכת דיר העצים בצפון-מזרח.', fact='D03'), [])
case('T-321 שער המים בדרום – OK; שער הקרבן בדרום – FAIL', (st('שער המים בדרום העזרה.', fact='D26'), st('שער הקרבן בדרום העזרה.', fact='D28')), (['OK'], ['FAIL']))
case('T-321 תווית בסוגריים בלי ראש – אין טענה', st('מכניסים עצים למערכה (שער הדלק), וקדשי קדשים לשחיטה בצפון (שער הקרבן).', fact='D24'), [])
case('T-321 סמוכין למזרח – FAIL (R04)', st('שלושת שערי הדרום סמוכין למזרח.', fact='R04'), ['FAIL'])
case('T-321 סמוכין למערב – תקין', st('שלושה בצפון סמוכין למערב ושלושה בדרום סמוכין למערב.', fact='R04'), [])
BE = dict(B, en=[-28, 107, -22.5, 112.5], nezirim=[67, 107, -22.5, 17.5], etzim=[67, 107, 72.5, 112.5], metzoraim=[67, 107, 72.5, 112.5],
          shmanya=[-28, 12, -22.5, 17.5], **{'g-165': [-175, -155, -37, -22], 'g-65': [-75, -55, -37, -22], 'g-80': [-90, -70, -37, -22]},
          __titles__={'nezirim': 'לשכת הנזירים (צפון-מזרח)', 'shmanya': 'לשכת בית שמניה (דרום-מערב)'})
m = dc.check_model(REG, BE)
def mst(f, sub=None): return [x['status'] for x in m if x['fact'] == f and (sub is None or sub in x['subject'])]
case('T-321 מודל: המצורעים בצפון-מזרח FAIL, שמניה OK', (mst('D22'), mst('D23')), (['FAIL'], ['OK']))
case('T-321 מודל: title_he "(צפון-מזרח)" ללשכת הנזירים – FAIL על הכותרת', mst('D20', 'כותרת'), ['FAIL'])
case('T-321 מודל: שער הקרבן בדרום – FAIL', mst('D28'), ['FAIL'])
BO = dict(BE, **{'g-90': [-100, -80, -37, -22], 'g-50': [-60, -40, 107, 117], 'moked': [-180, -160, 95, 110]})
mo = dc.check_model(REG, BO)
case('T-326 מודל: המנייה מן המערב – הדרום (הדלק, הבכורות, המים) OK, הצפון (הניצוץ, הקרבן, המוקד) PENDING (T-345)',
     ([x['status'] for x in mo if x['fact'] == 'D29' and x['subject'].endswith('דרום')], [x['status'] for x in mo if x['fact'] == 'D29' and x['subject'].endswith('צפון')]), (['OK'], ['PENDING']))
BR = dict(BO, **{'g-65': [-180, -170, -37, -22]})
case('T-326 מודל: שער המים ממערב לשער הדלק – FAIL', [x['status'] for x in dc.check_model(REG, BR) if x['fact'] == 'D29' and x['subject'].endswith('דרום')], ['FAIL'])
tmp2 = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp2, 'data'))
json.dump({'refs': {'מידות ב,ה': {'quote': 'ארבע לשכות היו בארבע מקצעותיה', 'url': 'https://he.wikisource.org/x'}}}, open(os.path.join(tmp2, 'data', 'lashon_verified.json'), 'w'))
L = dc.check_lashon(REG, tmp2)
case('T-321 רשם: מידות ב,ה אומת → OK; רמב"ם ה,ד לא רשום → "לא אומת"', ({x['claim'] for x in L if x['binding'] == 'מידות ב,ה'}, {x['claim'] for x in L if x['binding'] == 'רמב"ם בית הבחירה ה,ד'}), ({'אומת'}, {'לא אומת'}))
# ---------------- לילה יא: T-322 (שכבת השוטים) ----------------
tmp3 = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp3, 'shots'))
shots = [{'name': 'X_02_payis1_a', 'loc': [-39, 1, 18], 'target': [-39, -14.4, 14]},            # הפייס בדרום – FAIL
         {'name': 'X_02_payis1_b', 'loc': [-95, 88, 21], 'target': [-95, 104, 17]},              # בצפון ליד הגזית – OK
         {'name': 'X_14_shechita_a', 'loc': [-60, 70, 20], 'target': [-60, 66, 17]},             # מזרחית למזבח – FAIL
         {'name': 'X_14_shechita_bein_haarbayim', 'loc': [-60, 70, 20], 'target': [-60, 66, 17]},  # בין הערביים – מזרחית צפונית OK
         {'name': 'X_kevesh_up', 'loc': [-90, -20, 10], 'target': [-75, 0, 10]},                 # עלייה במערב – FAIL
         {'name': 'X_kevesh_down', 'loc': [-90, -20, 10], 'target': [-75, 0, 10]},               # ירידה במערב – OK
         {'name': 'X_from_nikanor', 'loc': [-180, 45, 10], 'target': [-30, 45, 5]},              # from_: המצלמה במערב – FAIL
         {'name': 'X_kiyor_kevesh_altar', 'loc': [-90, 60, 30], 'target': [-100, 60, 10]},       # כמה מקומות – WARN
         {'name': 'X_gazit_old', 'loc': [-40, 0, 20], 'target': [-40, -20, 10], 'direction_exempt': 'ארכיון v42'},
         {'name': 'X_station', 'station': 'nezirim', 'loc': [0, 0, 20], 'target': [30, 100, 5]},  # station → הנזירים; בצפון-מערב – FAIL
         {'name': 'X_fig', 'station': 'menorah', 'loc': [-150, 45, 20], 'target': [-161, 37.5, 20], 'figures': [{'role': 'כהן', 'pos': [-161, 53, 0]}]},
         {'name': 'S04_nikanor_0.3', 'marker': 'S04_nikanor', 'at': 0.3}]
json.dump(shots, open(os.path.join(tmp3, 'shots', 'x.json'), 'w'))
json.dump([[1.0, 'X_02_payis1_b', 'X_02_payis1_b', 'לשכת הגזית – חציה קודש וחציה חול', 'יומא כה.'],
           [2.0, 'X_fig', 'X_fig', 'השולחן והמנורה', 'שמות כה']], open(os.path.join(tmp3, 'shots', 'x_titles.json'), 'w'))
res, skipped = dc.check_shots(REG, BE, [os.path.join(tmp3, 'shots', 'x.json'), os.path.join(tmp3, 'shots', 'x_titles.json')], tmp3)
def sh(name, f=None): return [x['status'] for x in res if x['path'] == '/' + name and (f is None or x['fact'] == f) and x['where'].endswith('x.json')]
case('T-322 פייס בדרום FAIL, ליד הגזית OK', (sh('X_02_payis1_a'), sh('X_02_payis1_b')), (['FAIL'], ['OK']))
case('T-322 שחיטה של שחר מזרחית FAIL; בין הערביים מזרחית צפונית OK', (sh('X_14_shechita_a'), sh('X_14_shechita_bein_haarbayim')), (['FAIL'], ['OK']))
case('T-322 kevesh_up במערב FAIL, kevesh_down במערב OK (ולא נבדק גם כ-D09)', (sh('X_kevesh_up'), sh('X_kevesh_down')), (['FAIL'], ['OK']))
case('T-322 from_nikanor – מקום המצלמה במערב FAIL', sh('X_from_nikanor'), ['FAIL'])
case('T-322 כמה מקומות בשם – WARN ולא FAIL', 'FAIL' in sh('X_kiyor_kevesh_altar'), False)
case('T-322 direction_exempt – INFO', sh('X_gazit_old'), ['INFO'])
case('T-322 station=nezirim בצפון-מזרח – FAIL', sh('X_station'), ['FAIL'])
case('T-322 דמות בצפון ההיכל בתחנת המנורה – FAIL; המטרה OK', sorted(sh('X_fig')), ['FAIL', 'OK'])
case('T-322 שוט סמן – לא נבדק (נספר)', (sh('S04_nikanor_0.3'), skipped), ([], 1))
tt = [x for x in res if x['where'].endswith('x_titles.json')]
case('T-322 כותרת עם מקום אחד – נבדקת; כותרת עם שני מקומות – לא', [(x['path'], x['status']) for x in tt], [('/X_02_payis1_b', 'OK')])
BF = dict(BE, __figures__={'kohen_06_kevesh_up_east': [-75, 0, 18, ''], 'kohen_payis_01': [-95, 108, 16, ''], 'kohen_x': [0, 0, 0, 'shechita']})
fg = {x['subject']: x['status'] for x in dc.check_figures(REG, BF)}
case('T-322 דמויות: עולה בכבש במערב FAIL, כהן בפייס בצפון OK, station=shechita במזרח FAIL', (fg['kohen_06_kevesh_up_east'], fg['kohen_payis_01'], fg['kohen_x']), ('FAIL', 'OK', 'FAIL'))
rep2 = dc.run(REG, None, shots=dc.shot_files('all'))
case('T-322 ריצה על כל shots/ – שכבת שוטים קיימת', ('שוטים' in rep2['summary'], len(rep2['shot_files']) > 20), (True, True))

# בודק הלכתי (לילה טו): "ראשו לדרום" – כיוון גוף הטלה (תמיד ד,א), לא מקום בית המטבחיים; "בדרום" עדיין נבדק
case('לילה טו – ראשו לדרום ליד מקום הטבעות אינו FAIL', [x['status'] for x in dc.scan_text('הטלה על הטבעת המערבית בשורה השנייה של מקום הטבעות, ראשו לדרום ופניו למערב', REG, 't', path='/chain/14/point') if x['fact'] == 'D08'], [])
case('לילה טו – מקום הטבעות בדרום עדיין FAIL', [x['status'] for x in dc.scan_text('מקום הטבעות בדרום המזבח', REG, 't', path='/chain/1/point') if x['fact'] == 'D08'], ['FAIL'])

print('%d/%d' % (OK, OK + FAIL))
sys.exit(1 if FAIL else 0)
