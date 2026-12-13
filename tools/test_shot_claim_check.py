#!/usr/bin/env python3
# test_shot_claim_check.py – בדיקות ל-shot_claim_check.py (T-1515, הממציא, תחנה 12) על תמונות סינתטיות בלבד.
# בלי bpy ובלי פריימים מן התחנה. שימוש: python3 -I tools/test_shot_claim_check.py   (קוד 1 אם בדיקה נכשלה)
import os, sys, json, subprocess, tempfile
import numpy as np
import cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import shot_claim_check as S

TMP = tempfile.mkdtemp(prefix='claim_test_')
TOOL = os.path.join(ROOT, 'tools', 'shot_claim_check.py')
W, H = S.W, S.H
FLOOR = (60, 90, 140)        # BGR – רצפה חומה (K65f)
GOLD = (40, 120, 170)
WHITE = (225, 228, 230)
fails = []


def ok(name, cond, info=''):
    print('%s  %s%s' % ('PASS' if cond else 'FAIL', name, ('  ' + str(info)) if info and not cond else ''))
    if not cond: fails.append(name)


def base(col=FLOOR):
    a = np.empty((H, W, 3), np.uint8); a[:] = col
    return a


def figure(a, cx, top, h=40):
    """כהן מלמעלה-מרחוק: ראש קטן ומתחתיו כתונת שמתרחבת כלפי מטה."""
    w = int(h * 0.5)
    cv2.circle(a, (cx, top + h // 8), max(2, h // 8), WHITE, -1)
    pts = np.array([[cx - w // 4, top + h // 4], [cx + w // 4, top + h // 4], [cx + w // 2, top + h], [cx - w // 2, top + h]], np.int32)
    cv2.fillPoly(a, [pts], WHITE)
    return a


def tablet(a, x, y, w=80, h=110):
    """העצם של K65e: מסגרת בהירה סביב לוח כהה, חתוך בשפת הפריים."""
    cv2.rectangle(a, (x, y), (x + w, y + h), (200, 205, 210), 4)
    cv2.rectangle(a, (x + 8, y + 8), (x + w - 8, y + h - 8), (30, 30, 30), -1)
    cv2.line(a, (x + 20, y + 30), (x + w - 20, y + 60), (120, 120, 120), 2)
    return a


def wr(name, a):
    p = os.path.join(TMP, name); cv2.imencode('.jpg', a, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tofile(p); return p


# --- הצהרות (בלי תמונה)
c = S.claim_of({'name': 'a', 'note': 'חתך והסתרה לרינדור בלבד; אין דמות (M077). מקור: מידות ד,א'})
ok('הצהרה: "אין דמות (M077)" ← ריק', c[0] == 'empty', c)
ok('הצהרה: "בלי דמות: shot_audit" ← ריק', S.claim_of({'note': 'שני הזוגות נראים. בלי דמות: shot_audit סעיף 9'})[0] == 'empty')
ok('הצהרה: "אין דמות באולם" ← ריק חלקי', S.claim_of({'note': 'גבוה, נוטה מטה; אין דמות באולם – M077'})[0] == 'partial')
ok('הצהרה: "אין דמות" + figures ← סותרת', S.claim_of({'note': 'אין דמות (M077)', 'figures': [{'coll': 'kohen_omed'}]})[0] == 'conflict')
ok('הצהרה: "אין דמות באולם" + figures ← ריק חלקי (לא סותרת)', S.claim_of({'note': 'אין דמות באולם', 'figures': [{}]})[0] == 'partial')
ok('הצהרה: figures בלי הערה ← דמויות', S.claim_of({'note': 'ברכת כהנים', 'figures': [{}]})[0] == 'figures')
ok('הצהרה: בלי כלום ← אין הצהרה', S.claim_of({'note': 'חזית האולם'})[0] == 'none')
ok('הצהרה: expect_figures 0 גובר', S.claim_of({'note': 'חמישה כהנים', 'expect_figures': 0})[0] == 'empty')
ok('הצהרה: expect_figures 3', S.claim_of({'note': 'אין דמות', 'expect_figures': 3})[0] == 'figures')
ok('הצהרה: "אין דמותו" אינה התאמה', S.claim_of({'note': 'אין דמותו נראית'})[0] == 'none')

# --- C1: דמויות
a = base(); [figure(a, x, 50) for x in (380, 450, 550)]
r = S.check_image(a, 'empty', 'בדיקה')
ok('C1: שלוש דמויות בלבן בשוט ריק ← WARN, 3 מועמדים', r['status'] == 'WARN' and len(r['figures']) == 3, r['checks'])
r = S.check_image(a, 'none', '')
ok('C1: אותן דמויות בשוט שלא הוצהר ריק ← INFO, לא WARN', r['status'] == 'PASS' and len(r['figures']) == 3, r['checks'])
a = base(); figure(a, 300, 200, h=160)
ok('C1: דמות גדולה (30% מן הגובה) נמצאת', len(S.check_image(a, 'empty')['figures']) == 1)
r = S.check_image(base(), 'empty', 'בדיקה')
ok('C1: פריים ריק ← PASS', r['status'] == 'PASS' and not r['figures'], r['checks'])
a = base(); cv2.rectangle(a, (400, 100), (425, 160), WHITE, -1)
ok('C1: מלבן לבן זקוף (לוח, כתם אור) אינו דמות', not S.check_image(a, 'empty')['figures'])
a = base(); cv2.rectangle(a, (0, 300), (W, 330), WHITE, -1); cv2.rectangle(a, (470, 0), (480, H), WHITE, -1)
ok('C1: רצועת שיש אופקית ופס אור אנכי אינם דמות', not S.check_image(a, 'empty')['figures'])
a = base(); pts = np.array([[400, 100], [440, 100], [430, 160], [410, 160]], np.int32); cv2.fillPoly(a, [pts], WHITE)
ok('C1: טרפז הפוך (רחב למעלה) אינו דמות', not S.check_image(a, 'empty')['figures'])
a = base(GOLD); figure(a, 500, 300)
ok('C1: דמות לבנה לפני קיר זהב נמצאת', len(S.find_figures(a)) == 1)
a2 = base((215, 220, 222)); figure(a2, 500, 300)
ok('C1: דמות לבנה לפני קיר לבן אינה נמצאת (גבול מתועד)', not S.check_image(a2, 'empty')['figures'])
a = base(); cv2.circle(a, (500, 105), 5, (40, 160, 200), -1); pts = np.array([[495, 110], [505, 110], [510, 150], [490, 150]], np.int32)
cv2.fillPoly(a, [pts], (40, 160, 200))
ok('C1: דמות בצבע זהב אינה נמצאת (רק לבן)', not S.check_image(a, 'empty')['figures'])

# --- C2: עצם בשוליים
a = base((20, 60, 90)); tablet(a, 50, H - 110 + 30)
r = S.check_image(a, 'empty', '', [0.22, 0.0, 0.8, 0.98])
ok('C2: לוח חתוך בפינה, מחוץ לתיבת הנושא ← WARN', any(c['id'] == 'C2' and c['status'] == 'WARN' for c in r['checks']), r['checks'])
r = S.check_image(a, 'empty', '', [0.0, 0.5, 0.3, 1.0])
ok('C2: אותו לוח בתוך תיבת הנושא ← אינו מסומן', not r['objects'], r['objects'])
a = base((20, 60, 90)); tablet(a, 440, 200)
ok('C2: לוח במרכז הפריים ← אינו מסומן', not S.check_image(a, 'none')['objects'])
a = base((20, 60, 90)); tablet(a, 30, 200)
r = S.check_image(a, 'none')
ok('C2: לוח שלם ברצועת השוליים ← C2b INFO, לא WARN', r['status'] == 'PASS' and any(c['id'] == 'C2b' for c in r['checks']), r['checks'])
a = base((20, 60, 90)); cv2.line(a, (0, 500), (W, 430), (200, 200, 200), 3); cv2.line(a, (100, 0), (100, H), (200, 200, 200), 3)
ok('C2: קווי אדריכלות ארוכים ← אינם עצם', not S.check_image(a, 'none')['objects'])
rng = np.random.RandomState(12); a = base((20, 60, 90))
for _ in range(9000):
    x, y = rng.randint(0, W - 12), rng.randint(0, H - 12); cv2.rectangle(a, (x, y), (x + 10, y + 10), tuple(int(v) for v in rng.randint(0, 255, 3)), 1)
tablet(a, 50, H - 80)
ok('C2: לוח בתוך מרקם עמוס ← אינו מסומן (אינו בודד; גבול מתועד)', not any(o['touches'] for o in S.check_image(a, 'none')['objects']))

# --- שורת הפקודה
d = os.path.join(TMP, 'frames'); os.makedirs(d)
a = base(); [figure(a, x, 50) for x in (380, 450, 550)]; wr('frames/K1_empty_with_figs.jpg', a)
wr('frames/K2_empty_clean.jpg', base()); wr('frames/K3_figs_a.jpg', a)
open(os.path.join(d, 'bad.jpg'), 'wb').write(b'xx')
shots = os.path.join(TMP, 'shots.json')
json.dump([{'name': 'K1_empty_with_figs', 'note': 'אין דמות (M077)', 'subject_box': [0.2, 0.3, 0.8, 0.9]},
           {'name': 'K2_empty_clean', 'note': 'בלי דמות'}, {'name': 'K3_figs', 'note': 'כהנים', 'figures': [{}]}], open(shots, 'w', encoding='utf-8'), ensure_ascii=False)
rep = os.path.join(TMP, 'rep.json'); sheet = os.path.join(TMP, 'sheet.jpg')
def run(*args):
    return subprocess.run([sys.executable, '-X', 'utf8', '-I', TOOL] + list(args), capture_output=True, text=True, encoding='utf-8')
p = run(d, '--shots', shots, '--extra', 'none', '--json', rep, '--sheet', sheet)
ok('CLI: קוד 0 גם כשיש אזהרות', p.returncode == 0, p.stdout + p.stderr)
R = json.load(open(rep, encoding='utf-8')); by = {r['file']: r for r in R['frames']}
ok('CLI: K1 הוצהר ריק ויש דמויות ← WARN C1', by['K1_empty_with_figs.jpg']['status'] == 'WARN' and len(by['K1_empty_with_figs.jpg']['figures']) == 3)
ok('CLI: K2 ריק ונקי ← PASS', by['K2_empty_clean.jpg']['status'] == 'PASS')
ok('CLI: K3_figs_a מותאם לשוט K3_figs, דמויות מוצהרות ← PASS', by['K3_figs_a.jpg']['shot'] == 'K3_figs' and by['K3_figs_a.jpg']['status'] == 'PASS')
ok('CLI: תמונה לא קריאה ← WARN (לא דילוג)', by['bad.jpg']['status'] == 'WARN')
ok('CLI: סיכום', R['summary']['declared_empty'] == 2 and R['summary']['c1_warn'] == 1, R['summary'])
ok('CLI: גיליון נכתב', os.path.isfile(sheet) and os.path.getsize(sheet) > 1000)
ok('CLI: --strict ← קוד 1', run(d, '--shots', shots, '--extra', 'none', '--strict').returncode == 1)
p = run(os.path.join(d, 'K3_figs_a.jpg'), '--assume-empty')
ok('CLI: --assume-empty בלי קובץ שוטים ← WARN C1', 'C1  WARN' in p.stdout, p.stdout)
p = run('--help')
ok('CLI: --help', p.returncode == 0 and 'shot_claim_check' in p.stdout and 'C2' in p.stdout)
ok('CLI: בלי פריימים ← קוד 2', run().returncode == 2)
ok('CLI: קובץ שוטים חסר ← קוד 2', run(d, '--shots', os.path.join(TMP, 'none.json')).returncode == 2)

print('\n%d בדיקות נכשלו' % len(fails) if fails else '\nכל הבדיקות עברו')
sys.exit(1 if fails else 0)
