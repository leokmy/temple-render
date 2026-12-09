#!/usr/bin/env python3
# בדיקות ל-payis_roles.py ("מי עומד איפה"). הרצה: python3 -I tools/test_payis_roles.py
import os, sys, json, copy, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import payis_roles as pr
import direction_check as dc

OK = FAIL = 0
def case(name, got, want):
    global OK, FAIL
    if got == want: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, 'got', got, 'want', want)

REG = dc.load_registry()
META = pr.load('data/payis_roles.json')
ST = {s['key']: s['pos'] for s in pr.load('data/avoda_path.json')['stations'] if s.get('pos')}
B = dict(pr.FALLBACK)
roles = pr.place(META['roles'], ST, B)
def ck(rs, svg='', texts=()):
    return {c['id']: c['status'] for c in pr.checks(rs, B, REG, set(), svg, list(texts))}

c = ck(roles)
case('נתוני המאגר – K1–K7 עוברים, K8 "לא אומת" כשהרשם ריק', ([c[k] for k in ('K1', 'K2', 'K3', 'K4', 'K5', 'K6', 'K7')], c['K8']), (['PASS'] * 7, 'INFO'))
# K1: תפקיד חסר
case('K1 – 12 תפקידים FAIL', ck(roles[:-1])['K1'], 'FAIL')
# K2: השוחט מזרחית למזבח
r2 = copy.deepcopy(roles); r2[0]['pos'] = [-60.0, 66.0]
case('K2 – שוחט בקרן מזרחית צפונית FAIL', ck(r2)['K2'], 'FAIL')
# K3: הזורק קיבל מקום / סומן בשרטוט
r3 = copy.deepcopy(roles); r3[1]['pos'] = [-55.0, 52.0]
case('K3 – לזורק יש מקום FAIL', ck(r3)['K3'], 'FAIL')
case('K3 – הזורק מסומן ב-SVG FAIL', ck(roles, svg='<g data-role="zorek"></g>')['K3'], 'FAIL')
# K4: מעלה במזרח הכבש / בחצי העליון
r4 = copy.deepcopy(roles); r4[4]['pos'] = [-65.0, 0.0]
case('K4 – מעלה במזרח הכבש FAIL', ck(r4)['K4'], 'FAIL')
r4b = copy.deepcopy(roles); r4b[5]['pos'] = [-77.0, 15.0]
case('K4 – מעלה בחצי העליון של הכבש FAIL', ck(r4b)['K4'], 'FAIL')
slots = pr.kevesh_slots(B['kevesh'])
kb = B['kevesh']
case('kevesh_slots – 9 מקומות, כולם במערב ובחצי התחתון', (len(slots), all(x < (kb[0] + kb[1]) / 2 and kb[2] <= y <= (kb[2] + kb[3]) / 2 for x, y in slots)), (9, True))
# K5: מנורה בצפון ההיכל
r5 = copy.deepcopy(roles); r5[3]['pos'] = [-158.0, 52.0]
case('K5 – מדשן המנורה בצפון FAIL', ck(r5)['K5'], 'FAIL')
# K6: אין דם
case('K6 – צבע אדום ב-SVG FAIL', ck(roles, svg='<rect fill="#b02a1e"/>')['K6'], 'FAIL')
case('K6 – זהב/חום אינם אדום', pr.red_colors('<rect fill="#c4962a"/><rect fill="#34281c"/><rect fill="#9c7a3c"/>'), [])
case('K6 – "דם התמיד" FAIL; "בלי דם", "אין דם" תקין', (ck(roles, texts=['זריקת דם התמיד'])['K6'], ck(roles, texts=['בלי דם', 'אין דם בסרט'])['K6']), ('FAIL', 'PASS'))
case('K6 – "אדם", "קודם" אינם "דם"', pr.blood_words(['לא נכנס בו אדם', 'קודם לשחיטה']), [])
# K7: תווית עם כיוון הפוך
case('K7 – "המנורה בצפון ההיכל" FAIL', ck(roles, texts=['המנורה בצפון ההיכל.'])['K7'], 'FAIL')
# K8: רשם מלא
case('K8 – כל ה-lashon_ref רשומים → PASS', {c['id']: c['status'] for c in pr.checks(roles, B, REG, {dc.norm_ref(r['lashon_ref']) for r in roles}, '', [])}['K8'], 'PASS')
# ריצה מלאה: PNG, JSON לסיור, דוח
out = tempfile.mkdtemp()
rc = pr.main(['--out', out])
tour = json.load(open(os.path.join(out, 'roles_tour.json'), encoding='utf-8'))
case('ריצה מלאה – קוד 0, roles_tour עם 13 תפקידים, הזורק בלי pos, SVG בלי data-role="zorek"',
     (rc, len(tour['roles']), [r['pos'] for r in tour['roles'] if r['id'] == 'zorek'], 'data-role="zorek"' in open(os.path.join(out, 'payis_roles.svg'), encoding='utf-8').read()),
     (0, 13, [None], False))

print('%d/%d' % (OK, OK + FAIL))
sys.exit(1 if FAIL else 0)
