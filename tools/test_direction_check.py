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

print('%d/%d' % (OK, OK + FAIL))
sys.exit(1 if FAIL else 0)
