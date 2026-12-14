#!/usr/bin/env python3
# test_shot_claim_extras.py – בדיקות לתוספות T-1520 / T-1521 של shot_claim_check.py (הממציא, תחנה 14): --figures, --known, --baseline.
# תמונות סינתטיות וקובצי דמויות סינתטיים בלבד – בלי bpy ובלי פריימים מן התחנה. הבדיקות של תחנה 12 (test_shot_claim_check.py) לא שונו.
# שימוש: python3 -I tools/test_shot_claim_extras.py   (קוד 1 אם בדיקה נכשלה)
import os, sys, json, subprocess, tempfile
import numpy as np
import cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import shot_claim_check as S

TMP = tempfile.mkdtemp(prefix='claim_extras_')
TOOL = os.path.join(ROOT, 'tools', 'shot_claim_check.py')
W, H = S.W, S.H
WHITE = (225, 228, 230)
fails = []


def ok(name, cond, info=''):
    print('%s  %s%s' % ('PASS' if cond else 'FAIL', name, ('  ' + str(info)) if info and not cond else ''))
    if not cond: fails.append(name)


def base(col=(20, 60, 90)):
    a = np.empty((H, W, 3), np.uint8); a[:] = col
    return a


def tablet(a, x, y, w=80, h=110):
    cv2.rectangle(a, (x, y), (x + w, y + h), (200, 205, 210), 4)
    cv2.rectangle(a, (x + 8, y + 8), (x + w - 8, y + h - 8), (30, 30, 30), -1)
    cv2.line(a, (x + 20, y + 30), (x + w - 20, y + 60), (120, 120, 120), 2)
    return a


def figure(a, cx, top, h=40):
    w = int(h * 0.5)
    cv2.circle(a, (cx, top + h // 8), max(2, h // 8), WHITE, -1)
    pts = np.array([[cx - w // 4, top + h // 4], [cx + w // 4, top + h // 4], [cx + w // 2, top + h], [cx - w // 2, top + h]], np.int32)
    cv2.fillPoly(a, [pts], WHITE)
    return a


def objmap(fill, patches=()):
    """רשת 96×54: fill בכל מקום, ו-patches = [(שם, תיבה בשברים)]."""
    names = [fill] + [p[0] for p in patches]; gw, gh = 96, 54; rows = []
    for j in range(gh):
        row = []
        for i in range(gw):
            u, v = (i + 0.5) / gw, (j + 0.5) / gh; k = 0
            for n, (nm, b) in enumerate(patches):
                if b[0] <= u <= b[2] and b[1] <= v <= b[3]: k = n + 1
            row.append(k)
        rows.append(' '.join(str(k) for k in row))
    return dict(w=gw, h=gh, names=names, idx=rows)


def mfig(name, box, seen=True, cut=False):
    return dict(name=name, kind='kohen', box=box, h_frac=box[3] - box[1], seen=seen, cut=cut)


def c2(r): return next(c for c in r['checks'] if c['id'] == 'C2')


SUBJ = [0.22, 0.0, 0.8, 0.98]
img = tablet(base(), 50, H - 80)                      # לוח חתוך בפינה השמאלית התחתונה
r0 = S.check_image(img, 'none', '', SUBJ)
TB = r0['objects'][0]['box']
ok('בסיס: בלי תוספות – WARN כבתחנה 12', c2(r0)['status'] == 'WARN' and r0['objects'][0]['cls'] == 'new', r0['checks'])

# --- התאמת תיבות
ok('box_match: אותה תיבה', S.box_match([0.1, 0.1, 0.2, 0.2], [0.1, 0.1, 0.2, 0.2]))
ok('box_match: הזזה קלה', S.box_match([0.1, 0.1, 0.2, 0.2], [0.12, 0.11, 0.22, 0.21]))
ok('box_match: מרכז בתוך תיבה גדולה', S.box_match([0.68, 0.0, 0.70, 0.04], [0.64, 0.0, 0.74, 0.07]))
ok('box_match: רחוקות ← לא', not S.box_match([0.1, 0.1, 0.2, 0.2], [0.6, 0.6, 0.7, 0.7]))

# --- רשימת הידועים
kn = [dict(shot='x', box=[0.03, 0.8, 0.16, 1.0], what='מסגרת הפתח', verdict='ok')]
r = S.check_image(img, 'none', '', SUBJ, known=kn)
ok('known ok ← C2 PASS, C2k INFO', c2(r)['status'] == 'PASS' and r['status'] == 'PASS' and any(c['id'] == 'C2k' for c in r['checks']), r['checks'])
r = S.check_image(img, 'none', '', SUBJ, known=[dict(kn[0], verdict='defect')])
ok('known defect ← נשאר WARN "תקלה ידועה"', c2(r)['status'] == 'WARN' and 'תקלה ידועה' in c2(r)['detail'], r['checks'])
r = S.check_image(img, 'none', '', SUBJ, known=[dict(kn[0], box=[0.6, 0.0, 0.7, 0.1])])
ok('known במקום אחר ← WARN', c2(r)['status'] == 'WARN')
r = S.check_image(img, 'none', '', SUBJ, known=[dict(kn[0], verdict='defect')], baseline=[TB])
ok('תקלה ידועה גוברת על "חוזר"', c2(r)['status'] == 'WARN')

# --- ריצה קודמת
r = S.check_image(img, 'none', '', SUBJ, baseline=[TB])
ok('baseline: אותו עצם באותו מקום ← "חוזר", לא WARN', c2(r)['status'] == 'PASS' and r['objects'][0]['cls'] == 'recurring', r['checks'])
r = S.check_image(img, 'none', '', SUBJ, baseline=[])
ok('baseline: ריצה קודמת נקייה, עצם חדש ← WARN', c2(r)['status'] == 'WARN' and r['objects'][0]['cls'] == 'new')
r = S.check_image(img, 'none', '', SUBJ, baseline=[[0.7, 0.9, 0.8, 1.0]])
ok('baseline: עצם קודם במקום אחר ← WARN', c2(r)['status'] == 'WARN')

# --- קובץ הדמויות (המודל)
M_empty = dict(figures=[], objmap=objmap('bayit__kotel', [('heichal_ta_petach_v66', [0.03, 0.8, 0.16, 1.0])]))
r = S.check_image(img, 'none', '', SUBJ, model=M_empty, note='מסגרת הפתח heichal_ta_petach_v66 נראית בפינה')
ok('מודל: העצם נזכר בשמו בהערת השוט ← "מוצהר", לא WARN', c2(r)['status'] == 'PASS' and r['objects'][0]['cls'] == 'declared', r['checks'])
r = S.check_image(img, 'none', '', SUBJ, model=M_empty, note='שוט אחר')
ok('מודל: העצם אינו נזכר ← WARN, ושמו בפירוט', c2(r)['status'] == 'WARN' and 'heichal_ta_petach_v66' in c2(r)['detail'], r['checks'])
r = S.check_image(img, 'none', '', SUBJ, model=M_empty, expect=('heichal_ta_',))
ok('מודל: expect_objects לפי קידומת ← "מוצהר"', r['objects'][0]['cls'] == 'declared')
r = S.check_image(img, 'none', '', SUBJ, model=dict(M_empty, objmap=objmap('bayit__kotel')), note='הכותל bayit__kotel')
ok('מודל: שם עצם-הרקע (כותל שממלא את הפריים) בהערה אינו מסביר ← WARN', r['objects'][0]['cls'] == 'new' and c2(r)['status'] == 'WARN')
M_fig = dict(figures=[mfig('levi_shar_01', [0.03, 0.78, 0.17, 1.0], cut=True)], objmap=objmap('azara'))
r = S.check_image(img, 'figures', '', SUBJ, model=M_fig)
ok('מודל: העצם החתוך הוא דמות מן המודל ← "דמות", לא WARN', c2(r)['status'] == 'PASS' and r['objects'][0]['cls'] == 'figure', r['checks'])
r = S.check_image(img, 'figures', '', SUBJ, model=dict(M_fig, figures=[mfig('levi', [0.03, 0.78, 0.17, 1.0], seen=False)]))
ok('מודל: דמות שאינה נראית (מוסתרת) אינה מסבירה ← WARN', c2(r)['status'] == 'WARN')

# --- C1 מול המודל
a = base((60, 90, 140)); [figure(a, x, 50) for x in (380, 450, 550)]
boxes = [[(x - 14) / W, 46 / H, (x + 14) / W, 94 / H] for x in (380, 450, 550)]
M3 = dict(figures=[mfig('kohen_%d' % i, b) for i, b in enumerate(boxes)])
r = S.check_image(a, 'empty', 'בדיקה', model=M3)
ok('C1m: שוט ריק ובמודל 3 דמויות נראות ← WARN C1m', any(c['id'] == 'C1m' and c['status'] == 'WARN' for c in r['checks']), r['checks'])
ok('כיסוי: 3 מ-3 נמצאו, 0 מועמדי שווא', r['c1_cover']['in_range'] == 3 and r['c1_cover']['matched'] == 3 and r['c1_cover']['cand_false'] == 0, r['c1_cover'])
r = S.check_image(base((60, 90, 140)), 'empty', 'בדיקה', model=M3)
ok('C1m: דמויות במודל שהצבע אינו מוצא (צל) ← עדיין WARN מן המודל; כיסוי 0 מ-3',
   r['status'] == 'WARN' and r['c1_cover']['matched'] == 0 and len(r['c1_cover']['missed']) == 3, r['checks'])
r = S.check_image(a, 'empty', 'בדיקה', model=dict(figures=[]))
ok('C1: מועמדי צבע ובמודל אין דמות נראית ← INFO, לא WARN', r['status'] == 'PASS' and any(c['id'] == 'C1' and c['status'] == 'INFO' for c in r['checks']), r['checks'])
ok('כיסוי: 3 מועמדים, כולם אינם דמות', r['c1_cover']['cand'] == 3 and r['c1_cover']['cand_false'] == 3)
r = S.check_image(a, 'empty', 'בדיקה')
ok('C1: בלי מודל – WARN כבתחנה 12', r['status'] == 'WARN' and 'c1_cover' not in r)
r = S.check_image(a, 'figures', '', model=dict(figures=[mfig('k', boxes[0]), mfig('cut', [0.9, 0.5, 1.0, 1.0], cut=True), mfig('tiny', [0.5, 0.5, 0.51, 0.52])]))
ok('כיסוי: דמות חתוכה ודמות זעירה אינן בטווח הכלי', r['c1_cover']['model_seen'] == 3 and r['c1_cover']['in_range'] == 1 and r['c1_cover']['matched'] == 1, r['c1_cover'])

# --- חתימת מצלמה וקובץ דמויות ישן
sh = dict(name='K1', loc=[1, 2, 3], target=[4, 5, 6], lens=20)
ok('cam_sig', S.cam_sig(sh) == [1, 2, 3, 4, 5, 6, 20] and S.cam_sig({'marker': 'x'}) is None)
fd = os.path.join(TMP, 'figs'); os.makedirs(fd)
json.dump(dict(shot='K1', cam=dict(loc=[1, 2, 3]), target=[4, 5, 6], lens=20, figures=[]), open(os.path.join(fd, 'K1_figures.json'), 'w'))
ok('model_for: מצלמה תואמת ← נטען', S.model_for(fd, sh)[0] is not None)
m, nt = S.model_for(fd, dict(sh, loc=[1, 2, 9]))
ok('model_for: מצלמה אחרת ← אינו בשימוש', m is None and 'מצלמה אחרת' in nt)
ok('model_for: אין קובץ', S.model_for(fd, dict(sh, name='K9'))[0] is None)

# --- רשימת ידועים לא תקינה
bad = os.path.join(TMP, 'bad_known.json'); json.dump(dict(known=[dict(shot='a', box=[0.5, 0, 0.1, 1])]), open(bad, 'w'))
try: S.load_known(bad); ok('load_known: תיבה הפוכה ← שגיאה', False)
except ValueError: ok('load_known: תיבה הפוכה ← שגיאה', True)
ok('load_known: קובץ המאגר תקין', isinstance(S.load_known(S.KNOWN), dict) if os.path.isfile(S.KNOWN) else True)

# --- שורת הפקודה: שתי ריצות, "חוזר" מול "חדש"; ומדידת השיפור על קבוצה סינתטית
def wr(d, name, im):
    os.makedirs(d, exist_ok=True); cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tofile(os.path.join(d, name))
def run(*args):
    return subprocess.run([sys.executable, '-X', 'utf8', '-I', TOOL] + list(args), capture_output=True, text=True, encoding='utf-8')
shots = os.path.join(TMP, 'shots.json')
json.dump([dict(name='A_gefen', loc=[0, 0, 0], target=[1, 0, 0], lens=20, note='x', subject_box=SUBJ),
           dict(name='B_new', loc=[0, 0, 0], target=[1, 0, 0], lens=20, note='x', subject_box=SUBJ),
           dict(name='C_moved', loc=[0, 0, 0], target=[1, 0, 0], lens=20, note='x', subject_box=SUBJ),
           dict(name='D_clean', loc=[0, 0, 0], target=[1, 0, 0], lens=20, note='x', subject_box=SUBJ)], open(shots, 'w', encoding='utf-8'), ensure_ascii=False)
d1, d2 = os.path.join(TMP, 'run1'), os.path.join(TMP, 'run2')
wr(d1, 'A_gefen.jpg', img); wr(d2, 'A_gefen.jpg', img)                      # אותו עצם בשתי הריצות
wr(d1, 'B_new.jpg', base()); wr(d2, 'B_new.jpg', img)                        # הופיע בריצה השנייה
wr(d1, 'C_moved.jpg', img); wr(d2, 'C_moved.jpg', img)                       # אותו עצם, אבל המצלמה תשתנה
wr(d1, 'D_clean.jpg', base()); wr(d2, 'D_clean.jpg', base())
rep1, rep2, rep3 = (os.path.join(TMP, n) for n in ('r1.json', 'r2.json', 'r3.json'))
p = run(d1, '--shots', shots, '--extra', 'none', '--known', 'none', '--json', rep1)
R1 = json.load(open(rep1, encoding='utf-8'))
ok('CLI: ריצה ראשונה – 2 אזהרות C2 מ-4 (בלי השוואה)', p.returncode == 0 and R1['summary']['c2_warn'] == 2, p.stdout + p.stderr)
ok('CLI: הדוח נושא את חתימת המצלמה', R1['frames'][0].get('cam') == [0, 0, 0, 1, 0, 0, 20])
shots2 = os.path.join(TMP, 'shots2.json'); L = json.load(open(shots, encoding='utf-8')); L[2]['loc'] = [5, 0, 0]
json.dump(L, open(shots2, 'w', encoding='utf-8'), ensure_ascii=False)
p = run(d2, '--shots', shots2, '--extra', 'none', '--known', 'none', '--json', rep2)
ok('CLI: ריצה שנייה בלי --baseline – 3 אזהרות C2 מ-4', json.load(open(rep2, encoding='utf-8'))['summary']['c2_warn'] == 3, p.stdout)
p = run(d2, '--shots', shots2, '--extra', 'none', '--known', 'none', '--baseline', rep1, '--json', rep3)
R3 = json.load(open(rep3, encoding='utf-8')); by = {r['file']: r for r in R3['frames']}
ok('CLI: עם --baseline (דוח) – 2 אזהרות: החדש, וזה שמצלמתו השתנתה', R3['summary']['c2_warn'] == 2 and by['A_gefen.jpg']['status'] == 'PASS'
   and by['B_new.jpg']['status'] == 'WARN' and by['C_moved.jpg']['status'] == 'WARN', p.stdout)
ok('CLI: "המצלמה השתנתה" נרשם', any(c['id'] == 'BASE' for c in by['C_moved.jpg']['checks']))
ok('CLI: סיכום ההכרעות', R3['summary']['c2_objects'].get('recurring') == 1 and R3['summary']['c2_explained_frames'] == 1, R3['summary'])
p = run(d2, '--shots', shots, '--extra', 'none', '--known', 'none', '--baseline', d1, '--json', rep3)
R3 = json.load(open(rep3, encoding='utf-8'))
ok('CLI: --baseline כתיקיית פריימים – רק החדש מוזהר', R3['summary']['c2_warn'] == 1 and {r['file']: r for r in R3['frames']}['B_new.jpg']['status'] == 'WARN', p.stdout)
kf = os.path.join(TMP, 'known.json'); json.dump(dict(known=[dict(shot='B_new', box=TB, what='נבדק', verdict='ok')]), open(kf, 'w'))
p = run(d2, '--shots', shots, '--extra', 'none', '--known', kf, '--baseline', d1, '--json', rep3)
ok('CLI: --known + --baseline – אפס אזהרות', json.load(open(rep3, encoding='utf-8'))['summary']['c2_warn'] == 0, p.stdout)
ok('CLI: --known חסר ← קוד 2', run(d2, '--known', os.path.join(TMP, 'nope.json')).returncode == 2)
ok('CLI: --figures חסר ← קוד 2', run(d2, '--figures', os.path.join(TMP, 'nope')).returncode == 2)
ok('CLI: --baseline חסר ← קוד 2', run(d2, '--baseline', os.path.join(TMP, 'nope.json')).returncode == 2)
json.dump(dict(shot='A_gefen', cam=dict(loc=[0, 0, 0]), target=[1, 0, 0], lens=20, figures=[mfig('levi_x', [TB[0] - 0.01, TB[1] - 0.01, TB[2] + 0.01, 1.0], cut=True)]),
          open(os.path.join(fd, 'A_gefen_figures.json'), 'w'))
p = run(os.path.join(d2, 'A_gefen.jpg'), '--shots', shots, '--extra', 'none', '--known', 'none', '--figures', fd, '--json', rep3)
ok('CLI: --figures – העצם הוא דמות מן המודל ← PASS', json.load(open(rep3, encoding='utf-8'))['frames'][0]['status'] == 'PASS' and 'C1 מול המודל' in p.stdout, p.stdout)

print('\n%d בדיקות נכשלו' % len(fails) if fails else '\nכל הבדיקות עברו')
sys.exit(1 if fails else 0)
