#!/usr/bin/env python3
# test_shot_subjects.py – בדיקות ל-T-1258 (הממציא, תחנה 7): tools/shot_subjects.py ו-"--shots" של shot_occlusion_report.
# קבצים סינתטיים בלבד (תיקייה זמנית). בלי bpy. שימוש: python3 -I tools/test_shot_subjects.py
import os, sys, json, tempfile, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import shot_subjects as SS
import shot_occlusion_report as OC

cases = []
def check(name, ok, info=''):
    cases.append(bool(ok)); print('%s  %s%s' % ('PASS' if ok else 'FAIL', name, '' if ok else '  ← %s' % (info,)))


T = tempfile.mkdtemp()
def wj(name, obj):
    p = os.path.join(T, name); json.dump(obj, open(p, 'w', encoding='utf-8'), ensure_ascii=False); return p
def cli(tool, *a):
    r = subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(HERE, tool)] + list(a), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    return r.returncode, r.stdout, r.stderr
def raises(fn):
    try: fn(); return False
    except SS.SubjectError: return True


print('— parse_subject —')
check('רשימה של ארבעה מספרים', SS.parse_subject([0.1, 0.2, 0.5, 0.9]) == ([0.1, 0.2, 0.5, 0.9], None))
check('אובייקט עם box ו-what', SS.parse_subject({'box': [0, 0, 1, 1], 'what': 'המזבח'}) == ([0.0, 0.0, 1.0, 1.0], 'המזבח'))
check('מחרוזת "x0,y0,x1,y1"', SS.parse_subject('0.1,0.2,0.3,0.4')[0] == [0.1, 0.2, 0.3, 0.4])
check('שגיאה: שלושה מספרים / חמישה', raises(lambda: SS.parse_subject([0.1, 0.2, 0.3])) and raises(lambda: SS.parse_subject([0, 0, 1, 1, 1])))
check('שגיאה: מחוץ ל-0–1 (פיקסלים)', raises(lambda: SS.parse_subject([100, 50, 600, 400])))
check('שגיאה: סדר הפוך / תיבה ריקה', raises(lambda: SS.parse_subject([0.6, 0.2, 0.3, 0.9])) and raises(lambda: SS.parse_subject([0.2, 0.5, 0.6, 0.5])))
check('שגיאה: לא מספרים / בוליאני / None בתוך אובייקט',
      raises(lambda: SS.parse_subject(['a', 0, 1, 1])) and raises(lambda: SS.parse_subject([True, 0, 1, 1])) and raises(lambda: SS.parse_subject({'what': 'x'}))
      and raises(lambda: SS.parse_subject('a,b,c,d')))

print('\n— build —')
shots = [{'name': 'A_mizbeach', 'loc': [0, 0, 0], 'subject_box': [0.3, 0.3, 0.7, 0.8]},
         {'name': 'B_kior', 'subject_box': {'box': [0.1, 0.4, 0.3, 0.9], 'what': 'הכיור'}},
         {'name': 'C_bli'}, {'name': 'D_extra'}]
f1 = wj('shots1.json', shots); f2 = wj('shots2.json', {'shots': [{'name': 'E_dict', 'subject_box': [0, 0, 0.5, 0.5]}]})
subj, meta = SS.build([f1, f2], {'D_extra': [0.5, 0.5, 0.9, 0.9], 'A_mizbeach': [0, 0, 0.1, 0.1], 'Z_lo_kayam': [0, 0, 1, 1]})
check('ארבע תיבות, המפתחות – שם השוט + .jpg', sorted(subj) == ['A_mizbeach.jpg', 'B_kior.jpg', 'D_extra.jpg', 'E_dict.jpg'], sorted(subj))
check('השדה שבקובץ השוטים גובר על קובץ ההשלמה', subj['A_mizbeach.jpg'] == [0.3, 0.3, 0.7, 0.8] and meta['source']['A_mizbeach.jpg'] == 'shots')
check('שוט בלי השדה מקבל מקובץ ההשלמה', subj['D_extra.jpg'] == [0.5, 0.5, 0.9, 0.9] and meta['source']['D_extra.jpg'] == 'extra')
check('קובץ בצורת {"shots": [...]} נקרא', subj['E_dict.jpg'] == [0.0, 0.0, 0.5, 0.5])
check('missing: רק C_bli; extra_unused: Z_lo_kayam; 5 שוטים, 4 מוצהרים',
      meta['missing'] == ['C_bli'] and meta['extra_unused'] == ['Z_lo_kayam'] and meta['shots'] == 5 and meta['declared'] == 4, meta)
check('what נשמר לדוח', meta['what'] == {'B_kior.jpg': 'הכיור'})
check('--ext .png', sorted(SS.build([f2], {}, '.png')[0]) == ['E_dict.png'])
fb = wj('bad.json', [{'name': 'X', 'subject_box': [0.5, 0, 0.2, 1]}])
check('תיבה לא תקינה בקובץ שוטים – SubjectError', raises(lambda: SS.build([fb])))
check('שוט בלי name – SubjectError', raises(lambda: SS.build([wj('noname.json', [{'loc': [0, 0, 0]}])])))
f3 = wj('dup.json', [{'name': 'A_mizbeach', 'subject_box': [0.1, 0.1, 0.2, 0.2]}])
check('אותו שם שוט בשני קבצים עם תיבות שונות – SubjectError', raises(lambda: SS.build([f1, f3])))
f4 = wj('same.json', [{'name': 'A_mizbeach', 'subject_box': [0.3, 0.3, 0.7, 0.8]}])
check('אותו שם עם אותה תיבה – בסדר', SS.build([f1, f4])[0]['A_mizbeach.jpg'] == [0.3, 0.3, 0.7, 0.8])
check('קובץ חסר / לא JSON / לא רשימה – SubjectError', raises(lambda: SS.build([os.path.join(T, 'ein.json')]))
      and raises(lambda: SS.build([wj('str.json', 'abc')])) and raises(lambda: SS.load_extra(wj('exbad.json', [1, 2]))))
check('תיבה לא תקינה בקובץ ההשלמה – SubjectError', raises(lambda: SS.build([f1], {'C_bli': [0, 0, 2, 2]})))

print('\n— CLI —')
out = os.path.join(T, 'o', 'subjects.json')
rc, so, se = cli('shot_subjects.py', f1, f2, '--extra', 'none', '--out', out)
d = json.load(open(out, encoding='utf-8')) if os.path.isfile(out) else {}
check('קוד 0, נכתב קובץ עם שלוש תיבות ו-_meta', rc == 0 and sorted(k for k in d if not k.startswith('_')) == ['A_mizbeach.jpg', 'B_kior.jpg', 'E_dict.jpg']
      and d['_meta']['missing'] == ['C_bli', 'D_extra'], (rc, se))
check('האזהרה על שוט בלי תיבה מודפסת', 'C_bli' in se and 'WARN' in se)
rc, so, se = cli('shot_subjects.py', f1, '--extra', 'none')
check('בלי --out: JSON תקין ב-stdout', rc == 0 and 'A_mizbeach.jpg' in json.loads(so), (rc, so[:100]))
rc, so, se = cli('shot_subjects.py', f1, '--extra', 'none', '--require', '--out', os.path.join(T, 'req.json'))
check('--require עם שוט בלי תיבה: קוד 1 ולא נכתב פלט', rc == 1 and not os.path.exists(os.path.join(T, 'req.json')), (rc, so))
rc, so, se = cli('shot_subjects.py', f2, '--extra', 'none', '--require')
check('--require כשהכול מוצהר: קוד 0', rc == 0)
rc, so, se = cli('shot_subjects.py', fb, '--out', os.path.join(T, 'badout.json'))
check('תיבה לא תקינה: קוד 1, FAIL, ולא נכתב פלט', rc == 1 and 'FAIL' in so and not os.path.exists(os.path.join(T, 'badout.json')), (rc, so))
check('--help: קוד 0 ומסביר את השדה', (lambda r: r[0] == 0 and 'subject_box' in r[1])(cli('shot_subjects.py', '--help')))
check('אפשרות לא מוכרת / בלי קבצים / אפשרות בלי ערך: קוד 2',
      cli('shot_subjects.py', f1, '--nope')[0] == 2 and cli('shot_subjects.py')[0] == 2 and cli('shot_subjects.py', f1, '--out')[0] == 2)

print('\n— הפלט נקרא ב-shot_occlusion_report (--subjects ו---shots) —')
from PIL import Image
rng = np.random.RandomState(3)
def frame(name, roof=False):
    a = (rng.rand(180, 320, 3) * 120 + 60).astype(np.uint8)              # פריים מלא פרטים
    if roof: a[90:] = 30                                                 # חציו התחתון – גוש אחיד כהה ("גג קרוב")
    Image.fromarray(a).save(os.path.join(fd, name), quality=95)
fd = os.path.join(T, 'frames'); os.makedirs(fd)
frame('A_mizbeach.jpg'); frame('B_kior.jpg', roof=True); frame('C_bli.jpg')
rep = os.path.join(T, 'rep.json')
rc = OC.main([fd, '--subjects', out, '--out', rep])
R = {r['file']: r for r in json.load(open(rep, encoding='utf-8'))['frames']}
st = lambda f, c: [k['status'] for k in R[f]['checks'] if k['id'] == c][0]
check('--subjects: _meta אינו נקרא כתיבה, והריצה מסתיימת (קוד 1 – יש שוט חסום)', rc == 1 and len(R) == 3, rc)
check('A – הנושא נראה: O2, O3 עוברות', st('A_mizbeach.jpg', 'O2') == 'PASS' and st('A_mizbeach.jpg', 'O3') == 'PASS')
check('B – הנושא (הכיור, בחצי התחתון) מכוסה בגוש: O2 = FAIL', st('B_kior.jpg', 'O2') == 'FAIL', R['B_kior.jpg']['checks'])
check('C – בלי תיבה: O2 = INFO "לא הוצהר נושא" (לא PASS)', st('C_bli.jpg', 'O2') == 'INFO')
rep2 = os.path.join(T, 'rep2.json')
rc2 = OC.main([fd, '--shots', f1 + ',' + f2, '--out', rep2])
R2 = {r['file']: r for r in json.load(open(rep2, encoding='utf-8'))['frames']}
same = all([(c['id'], c['status']) for c in R[f]['checks'] if c['id'] in ('O1', 'O2', 'O3', 'O4')] ==
           [(c['id'], c['status']) for c in R2[f]['checks'] if c['id'] in ('O1', 'O2', 'O3', 'O4')] for f in ('A_mizbeach.jpg', 'B_kior.jpg'))
check('--shots נותן אותן תוצאות כמו --subjects (בלי קובץ ביניים)', rc2 == 1 and same)
Image.open(os.path.join(fd, 'B_kior.jpg')).save(os.path.join(fd, 'B_kior.png'))
rc3 = OC.main([os.path.join(fd, 'B_kior.png'), '--shots', f1, '--out', os.path.join(T, 'rep3.json')])
r3 = json.load(open(os.path.join(T, 'rep3.json'), encoding='utf-8'))['frames'][0]
check('--shots מתאים גם פריים png לפי שם השוט', [c['status'] for c in r3['checks'] if c['id'] == 'O2'] == ['FAIL'])
ov = wj('override.json', {'B_kior.jpg': [0.1, 0.05, 0.9, 0.45]})
OC.main([fd, '--shots', f1, '--subjects', ov, '--out', os.path.join(T, 'rep4.json')])
R4 = {r['file']: r for r in json.load(open(os.path.join(T, 'rep4.json'), encoding='utf-8'))['frames']}
check('--subjects גובר על --shots לאותו פריים (תיבה בחצי העליון – O2 עוברת)',
      [c['status'] for c in R4['B_kior.jpg']['checks'] if c['id'] == 'O2'] == ['PASS'])
check('--shots עם תיבה לא תקינה: קוד 2, בלי ניתוח', OC.main([fd, '--shots', fb]) == 2)
check('--shots עם קובץ חסר: קוד 2', OC.main([fd, '--shots', os.path.join(T, 'ein.json')]) == 2)
check('--help של shot_occlusion_report מזכיר את --shots', '--shots' in OC.usage_text())

print('\n— הנתונים האמיתיים —')
ex = SS.load_extra(SS.EXTRA)
bad = [k for k, v in ex.items() if raises(lambda v=v: SS.parse_subject(v))]
check('data/subject_boxes.json: כל התיבות תקינות (%d)' % len(ex), len(ex) >= 11 and not bad, bad)
subj, meta = SS.build([os.path.join(ROOT, 'shots', 'v80_station6.json')], ex)
check('shots/v80_station6.json: לכל 11 השוטים יש תיבת נושא (מן השדה או מן ההשלמה)', meta['shots'] == 11 and not meta['missing'], meta['missing'])

print('\n%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
