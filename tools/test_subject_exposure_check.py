#!/usr/bin/env python3
# test_subject_exposure_check.py – בדיקות ל-subject_exposure_check.py (T-1444, הממציא, תחנה 11) על תמונות סינתטיות בלבד.
# בלי bpy ובלי פריימים מן התחנה. שימוש: python3 -I tools/test_subject_exposure_check.py   (קוד 1 אם בדיקה נכשלה)
import os, sys, json, subprocess, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import subject_exposure_check as E
from PIL import Image

TMP = tempfile.mkdtemp(prefix='expo_test_')
rng = np.random.RandomState(11)
Hh, Ww = 360, 640
TOOL = os.path.join(ROOT, 'tools', 'subject_exposure_check.py')
BOX = [0.4, 0.1, 0.7, 0.9]                    # תיבת הנושא שבכל הבדיקות: "הדלת"
MARBLE_SUN = (230, 223, 214)                  # שיש בשמש, כפי שנמדד ב-K65c של ריצה 49097021405
MARBLE_SHADE = (139, 133, 131)
GOLD = (205, 160, 105)                        # דלת מוזהבת תקינה (ריצה 49097537385)
BURNT_GOLD = (255, 236, 214)                  # אותה דלת שרופה: האדום נחתך, נקראת שמנת
DARK_GOLD = (150, 105, 40)


def frame(door=GOLD, wall=MARBLE_SUN, noise=2.0):
    """קיר שיש ובו "דלת" בתיבת הנושא."""
    a = np.empty((Hh, Ww, 3), np.float32); a[:] = wall
    a[int(BOX[1] * Hh):int(BOX[3] * Hh), int(BOX[0] * Ww):int(BOX[2] * Ww)] = door
    return a + rng.normal(0, noise, a.shape)


def part_door(share, burnt=BURNT_GOLD, rest=GOLD):
    """דלת ש-share ממנה (רצועה אנכית) שרופה."""
    a = frame(rest); x0 = int(BOX[0] * Ww); x1 = int(BOX[2] * Ww)
    a[int(BOX[1] * Hh):int(BOX[3] * Hh), x0:x0 + int(round((x1 - x0) * share))] = burnt
    return a


def save(a, name):
    p = os.path.join(TMP, name); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(p, quality=95); return p


def st(r, cid): return next(c['status'] for c in r['checks'] if c['id'] == cid)


def run(args):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', TOOL] + args, capture_output=True, text=True, encoding='utf-8')
    return r.returncode, r.stdout + r.stderr


cases = []
def check(name, ok, extra=''):
    cases.append(bool(ok)); print('%s %s %s' % ('PASS' if ok else 'FAIL', name, extra))


# --- hsv ---
h, s, v = E.hsv(np.array([[255., 0, 0], [0, 255., 0], [0, 0, 255.], [200., 200, 200], [0., 0, 0], [205., 160, 105]]))
check('hsv: אדום/ירוק/כחול = 0°/120°/240°', np.allclose(h[:3], [0, 120, 240]), h[:3])
check('hsv: אפור ושחור – רוויה 0 בלי חלוקה באפס', s[3] == 0 and s[4] == 0 and np.isfinite(h).all())
check('hsv: זהב הדלת – גוון 18°–55° ורוויה ≥ 0.28', 18 <= h[5] <= 55 and s[5] >= 0.28, (h[5], s[5]))

# --- analyze: הדלת התקינה ---
r = E.analyze(frame(GOLD), BOX, 'gold')
check('דלת זהב תקינה: E1–E4 עוברים', all(st(r, c) == 'PASS' for c in ('E1', 'E2', 'E3', 'E4')), [(c['id'], c['status']) for c in r['checks']])
check('דלת זהב תקינה: כמעט כל התיבה נקראת זהב', r['measures']['gold'] > 0.95 and r['measures']['cream'] == 0, r['measures'])

# --- המקרה של K65c: זהב שרוף שנקרא שמנת ---
r = E.analyze(frame(BURNT_GOLD), BOX, 'gold')
check('דלת שרופה: E1 FAIL (ערוץ אחד נחתך)', st(r, 'E1') == 'FAIL', r['measures'])
check('דלת שרופה: E2 PASS – לפי ההגדרה של visual_qa (שלושת הערוצים) אין כאן שרוף', st(r, 'E2') == 'PASS' and r['measures']['white_clipped'] < 0.01)
check('דלת שרופה: E4 FAIL "זהב שנקרא לבן"', st(r, 'E4') == 'FAIL' and 'זהב שנקרא לבן' in next(c['detail'] for c in r['checks'] if c['id'] == 'E4'))
check('דלת שרופה: E3 מסביר (INFO) ואינו מוסיף חומרה כש-E1 כבר FAIL', st(r, 'E3') == 'INFO')
r = E.analyze(frame(BURNT_GOLD), BOX, None)
check('דלת שרופה בלי הצהרת צבע: E1 FAIL, E4 INFO (לא PASS)', st(r, 'E1') == 'FAIL' and st(r, 'E4') == 'INFO')

# --- שיש לבן אינו "שרוף" ואינו "שמנת" ---
r = E.analyze(frame(MARBLE_SUN), BOX, None)
check('שיש בשמש (230) בתיבה: E1–E3 עוברים', all(st(r, c) == 'PASS' for c in ('E1', 'E2', 'E3')), r['measures'])
r = E.analyze(frame(MARBLE_SUN), BOX, 'gold')
check('שיש בשמש שהוצהר זהב: אינו נספר שמנת (בהירות < 235), אבל WARN "כמעט אין זהב"', r['measures']['cream'] < 0.01 and st(r, 'E4') == 'WARN', r['measures'])
r = E.analyze(frame(MARBLE_SHADE), BOX, None)
check('שיש בצל: עובר', all(st(r, c) == 'PASS' for c in ('E1', 'E2', 'E3')))
r = E.analyze(frame(DARK_GOLD), BOX, 'gold')
check('זהב כהה (בצל): E4 PASS', st(r, 'E4') == 'PASS', r['measures'])

# --- לבן שרוף ממש ---
r = E.analyze(frame((255, 255, 255), noise=0), BOX, None)
check('תיבה לבנה שרופה: E1 FAIL וגם E2 FAIL', st(r, 'E1') == 'FAIL' and st(r, 'E2') == 'FAIL')
a = frame(GOLD); a[int(0.1 * Hh):int(0.9 * Hh), int(0.4 * Ww):int(0.4 * Ww) + 10] = 255      # ~5% מן התיבה לבן שרוף
r = E.analyze(a, BOX, None)
check('5% לבן שרוף בתיבה: E2 WARN', st(r, 'E2') == 'WARN', r['measures'])

# --- ספים של E1 ---
r = E.analyze(part_door(0.03), BOX, None); check('3% שרוף: E1 PASS', st(r, 'E1') == 'PASS', r['measures']['channel_clipped'])
r = E.analyze(part_door(0.10), BOX, None); check('10% שרוף: E1 WARN, E3 WARN', st(r, 'E1') == 'WARN' and st(r, 'E3') == 'WARN', r['measures']['channel_clipped'])
r = E.analyze(part_door(0.18), BOX, None); check('18% שרוף (כמו K65c של 49097021405): E1 FAIL', st(r, 'E1') == 'FAIL', r['measures']['channel_clipped'])
r = E.analyze(part_door(0.10), BOX, 'gold'); check('10% שמנת מול 90% זהב: E4 WARN, לא FAIL', st(r, 'E4') == 'WARN', r['measures'])
r = E.analyze(part_door(0.60), BOX, 'gold'); check('60% שמנת מול 40% זהב: E4 FAIL', st(r, 'E4') == 'FAIL', r['measures'])
r = E.analyze(part_door(0.30, burnt=(255, 190, 60)), BOX, 'gold')
check('זהב שרוף אבל רווי (255,190,60): E1 FAIL, E3 PASS (הצבע לא אבד), E4 אינו FAIL', st(r, 'E1') == 'FAIL' and st(r, 'E3') == 'PASS' and st(r, 'E4') != 'FAIL', r['measures'])

# --- שמיים אינם "ערוץ שרוף" ---
r = E.analyze(frame((150, 200, 255), noise=0), BOX, None)
check('שמיים בתיבה (כחול 255): אינם נספרים ב-E1', st(r, 'E1') == 'PASS' and r['measures']['sky'] > 0.95, r['measures'])

# --- השריפה מחוץ לתיבת הנושא ---
r = E.analyze(frame(GOLD, wall=BURNT_GOLD), BOX, 'gold')
check('קיר שרוף מחוץ לתיבה, דלת תקינה: עובר', all(st(r, c) == 'PASS' for c in ('E1', 'E2', 'E3', 'E4')), r['measures'])
r = E.analyze(frame(BURNT_GOLD, wall=BURNT_GOLD), None, None)
check('בלי תיבת נושא: נמדד כל הפריים והחומרה עד WARN', st(r, 'E1') == 'WARN' and 'לא הוצהר נושא' in r['checks'][0]['detail'])

# --- report_frame ---
pg = save(frame(GOLD), 'good.jpg'); pb = save(frame(BURNT_GOLD), 'burnt.jpg')
r = E.report_frame(pb, {'burnt.jpg': {'file': 'burnt.jpg', 'ok': True, 'clipped': 0.05}}, BOX, 'gold')
check('report_frame: עבר visual_qa והנושא שרוף – מסומן', r['status'] == 'FAIL' and r['passed_qa_but_burnt'] is True)
r = E.report_frame(pb, {'burnt.jpg': {'file': 'burnt.jpg', 'ok': False, 'fail': ['x']}}, BOX, 'gold')
check('report_frame: visual_qa כבר הכשיל – לא מסומן "עבר"', r['status'] == 'FAIL' and r['passed_qa_but_burnt'] is False)
r = E.report_frame(pg, None, BOX, 'gold')
check('report_frame: פריים תקין PASS, שורת QA חסרה – INFO', r['status'] == 'PASS' and st(r, 'E5') == 'INFO')
r = E.report_frame(os.path.join(TMP, 'missing.jpg'), None, BOX, None)
check('report_frame: תמונה חסרה – FAIL (לא דילוג) עם כל המפתחות', r['status'] == 'FAIL' and r['passed_qa_but_burnt'] is False and r['measures'] is None)
pp = save(frame(BURNT_GOLD), 'burnt_png.png'); r = E.report_frame(pp, None, BOX, 'gold')
check('report_frame: png נקרא כמו jpg', r['status'] == 'FAIL')

# --- parse_box / check_expect ---
bad = 0
for v in ('0.1,0.2,0.3', '0.5,0.1,0.2,0.9', '0,0,1.2,1', 'a,b,c,d'):
    try: E.parse_box(v)
    except ValueError: bad += 1
check('parse_box: ארבע תיבות לא תקינות נדחות', bad == 4, bad)
try: E.check_expect('silver', 'x'); ok = False
except ValueError: ok = True
check('check_expect: צבע לא מוכר נדחה, gold ו-None מתקבלים', ok and E.check_expect('gold', 'x') == 'gold' and E.check_expect(None, 'x') is None)

# --- expects_from ---
shots = os.path.join(TMP, 'shots.json'); extra = os.path.join(TMP, 'extra.json')
json.dump({'shots': [{'name': 'burnt', 'subject_box': {'box': BOX, 'what': 'דלת', 'expect': 'gold'}},
                     {'name': 'good', 'subject_box': BOX}, {'name': 'nobox'}]}, open(shots, 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({'boxes': {}, '_expect_note': 'הערה', 'expect': {'good': 'gold', '_x': 'הערה'}}, open(extra, 'w', encoding='utf-8'), ensure_ascii=False)
ex = E.expects_from([shots], extra)
check('expects_from: מקובץ השוטים ומקובץ ההשלמה; מפתח "_" מדולג', ex == {'burnt': 'gold', 'good': 'gold'}, ex)
check('expects_from: בלי קובץ השלמה', E.expects_from([shots], None) == {'burnt': 'gold'})
badx = os.path.join(TMP, 'bad_extra.json'); json.dump({'boxes': {}, 'expect': {'good': 'silver'}}, open(badx, 'w', encoding='utf-8'))
try: E.expects_from([], badx); ok = False
except ValueError: ok = True
check('expects_from: צבע לא מוכר בקובץ ההשלמה – שגיאה', ok)

# --- קובץ ההשלמה שבמאגר ---
d = json.load(open(os.path.join(ROOT, 'data', 'subject_boxes.json'), encoding='utf-8'))
check('data/subject_boxes.json: "expect" – מילון שכל ערכיו מוכרים, ו-K65c בתוכו',
      isinstance(d.get('expect'), dict) and all(v in E.EXPECT_OK for v in d['expect'].values()) and d['expect'].get('K65c_arba_delatot_niftachot') == 'gold')
check('data/subject_boxes.json: "boxes" לא נפגע (≥ 11 תיבות)', len(d.get('boxes', {})) >= 11)

# --- שורת הפקודה ---
code, out = run(['--help']); check('--help: קוד 0 ומסביר את E1–E5', code == 0 and all(k in out for k in ('E1', 'E2', 'E3', 'E4', 'E5', 'שימוש')), code)
code, out = run([]); check('בלי קלט: קוד 2', code == 2, code)
code, out = run([pg, '--bogus']); check('אפשרות לא מוכרת: קוד 2', code == 2 and 'לא מוכרת' in out, code)
code, out = run([pg, '--subject']); check('אפשרות בלי ערך: קוד 2', code == 2, code)
code, out = run([pg, '--subject', '0.4,0.1,0.7,0.9', '--expect', 'silver', '--extra', 'none']); check('--expect לא מוכר: קוד 2', code == 2, (code, out[:80]))
code, out = run([pg, '--subject', '0.4,0.1,0.7,0.9', '--expect', 'gold', '--extra', 'none']); check('פריים תקין: קוד 0', code == 0 and 'PASS 1' in out, (code, out[-200:]))
code, out = run([pb, '--subject', '0.4,0.1,0.7,0.9', '--expect', 'gold', '--extra', 'none']); check('פריים שרוף: קוד 1', code == 1 and 'FAIL 1' in out, code)
code, out = run([pb, '--extra', 'none']); check('פריים שרוף בלי נושא: קוד 0, WARN ו"לא הוצהר נושא"', code == 0 and 'WARN 1' in out and 'לא הוצהר נושא' in out, code)
code, out = run([os.path.join(TMP, 'nope.jpg'), '--extra', 'none']); check('קובץ חסר: קוד 1 (FAIL)', code == 1, code)
empty = os.path.join(TMP, 'empty'); os.makedirs(empty, exist_ok=True)
code, out = run([empty]); check('תיקייה ריקה: קוד 1', code == 1 and 'לא נמצאו' in out, code)
# --shots + קובץ השלמה + qa + --out, על תיקייה
fd = os.path.join(TMP, 'frames'); os.makedirs(fd, exist_ok=True)
save(frame(GOLD), os.path.join('frames', 'good.jpg')); save(frame(BURNT_GOLD), os.path.join('frames', 'burnt.jpg')); save(frame(BURNT_GOLD), os.path.join('frames', 'nobox.jpg'))
json.dump([{'file': 'burnt.jpg', 'ok': True, 'clipped': 0.05}, {'file': 'good.jpg', 'ok': True, 'clipped': 0.0}], open(os.path.join(fd, 'qa_0.json'), 'w'))
outp = os.path.join(TMP, 'rep', 'r.json')
code, out = run([fd, '--shots', shots, '--extra', extra, '--out', outp])
rep = json.load(open(outp, encoding='utf-8')) if os.path.isfile(outp) else {}
rows = {r['file']: r for r in rep.get('frames', [])}
check('--shots: קוד 1, שלושה פריימים', code == 1 and len(rows) == 3, (code, out[-300:]))
check('--shots: burnt FAIL ומסומן "עבר visual_qa – הנושא שרוף"', rows.get('burnt.jpg', {}).get('status') == 'FAIL' and rep['summary']['passed_qa_but_burnt'] == ['burnt.jpg'] and 'עבר visual_qa – הנושא שרוף' in out)
check('--shots: good PASS, והצבע שלו בא מקובץ ההשלמה', rows.get('good.jpg', {}).get('status') == 'PASS' and rows['good.jpg']['expect'] == 'gold')
check('--shots: nobox בלי תיבה – WARN ונספר ב-no_subject_declared', rows.get('nobox.jpg', {}).get('status') == 'WARN' and rep['summary']['no_subject_declared'] == 1)
check('--out: הספים רשומים בדוח', rep.get('thresholds', {}).get('e1') == [E.E1_WARN, E.E1_FAIL] and rep.get('task') == 'T-1444')
subj = os.path.join(TMP, 'subj.json'); json.dump({'good.jpg': [0.0, 0.0, 0.3, 0.9], '_meta': {}}, open(subj, 'w'))
code, out = run([os.path.join(fd, 'good.jpg'), '--shots', shots, '--subjects', subj, '--extra', 'none', '--out', outp])
rep = json.load(open(outp, encoding='utf-8'))
check('--subjects גובר על --shots לאותו פריים', rep['frames'][0]['subject'] == [0.0, 0.0, 0.3, 0.9], rep['frames'][0]['subject'])
src = open(TOOL, encoding='utf-8').read()
check('הכלי אינו מייבא bpy', 'import bpy' not in src)

print('%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
