#!/usr/bin/env python3
# test_shot_occlusion_report.py – בדיקות ל-shot_occlusion_report.py (T-1256, הממציא, תחנה 5) על תמונות סינתטיות בלבד.
# בלי bpy ובלי קבצים מן המאגר. שימוש: python3 -I tools/test_shot_occlusion_report.py   (קוד 1 אם בדיקה נכשלה)
import os, sys, json, subprocess, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import shot_occlusion_report as S
from PIL import Image

TMP = tempfile.mkdtemp(prefix='occ_test_')
rng = np.random.RandomState(7)
Hh, Ww = 360, 640

def scene():
    """סצנה מפורטת: רעש חלק בצבעי אבן, בלי שמיים."""
    base = rng.randint(60, 200, (Hh // 8, Ww // 8, 3)).astype(np.uint8)
    a = np.asarray(Image.fromarray(base).resize((Ww, Hh), Image.BILINEAR), dtype=np.float32)
    a[:, :, 2] = np.minimum(a[:, :, 2], a[:, :, 0])      # לא כחול – שלא ייחשב שמיים
    return a + rng.normal(0, 6, a.shape)

def save(a, name):
    p = os.path.join(TMP, name); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(p, quality=95); return p

def st(r, cid): return next(c['status'] for c in r['checks'] if c['id'] == cid)

cases = []
def check(name, ok, extra=''):
    cases.append(bool(ok)); print('%s %s %s' % ('PASS' if ok else 'FAIL', name, extra))

clean = scene(); p_clean = save(clean, 'clean.jpg')
r = S.report_frame(p_clean)
check('סצנה מפורטת – O1 עובר והפריים PASS', st(r, 'O1') == 'PASS' and r['status'] == 'PASS', r['status'])
check('בלי נושא מוצהר – O2/O3 הם INFO ולא PASS', st(r, 'O2') == 'INFO' and st(r, 'O3') == 'INFO')
check('בלי שורת QA – O5 INFO', st(r, 'O5') == 'INFO')

roof = clean.copy(); roof[Hh // 2:, :] = (150, 120, 80); p_roof = save(roof, 'roof.jpg')   # גג אחיד על החצי התחתון
r = S.report_frame(p_roof, qa={'roof.jpg': dict(file='roof.jpg', ok=True, brightness=110)})
check('חצי תחתון מכוסה בגוש אחיד – O1 FAIL', st(r, 'O1') == 'FAIL' and r['blob']['edge'] == 'b', json.dumps(r['blob'], ensure_ascii=False))
check('עבר visual_qa וחסום – מסומן passed_qa_but_blocked', r['passed_qa_but_blocked'] is True)

dark = clean.copy(); dark[:, :Ww * 45 // 100] = (14, 12, 10); r = S.report_frame(save(dark, 'dark.jpg'))
check('גוש כהה בצד שמאל (45%) – O1 FAIL ומסומן כהה', st(r, 'O1') == 'FAIL' and r['blob']['dark'] and r['blob']['edge'] in ('l', 't', 'b'))

corner = clean.copy(); corner[Hh * 55 // 100:, :Ww * 30 // 100] = (160, 130, 90); r = S.report_frame(save(corner, 'corner.jpg'))
check('גוש בפינה (כ-13%) – WARN ולא FAIL', st(r, 'O1') == 'WARN' and r['status'] == 'WARN', json.dumps(r['blob'], ensure_ascii=False))

sky = clean.copy(); sky[:Hh // 2, :] = (120, 170, 235); r = S.report_frame(save(sky, 'sky.jpg'))
check('שמיים אחידים על חצי פריים – אינם גוש חוסם', st(r, 'O1') == 'PASS')

inner = clean.copy(); inner[Hh // 4:Hh * 3 // 4, Ww // 4:Ww * 3 // 4] = (190, 150, 60); r = S.report_frame(save(inner, 'inner.jpg'))
check('משטח אחיד בלב הפריים (דלת) שאינו נוגע בשוליים – O1 עובר', st(r, 'O1') == 'PASS')

r = S.report_frame(p_roof, subject=[0.3, 0.6, 0.7, 0.95])
check('נושא מוצהר בתוך הגוש – O2 FAIL ו-O3 FAIL', st(r, 'O2') == 'FAIL' and st(r, 'O3') == 'FAIL')
r = S.report_frame(p_roof, subject=[0.3, 0.05, 0.7, 0.4])
check('נושא מוצהר מעל הגוש – O2 ו-O3 עוברים, O1 עדיין FAIL', st(r, 'O2') == 'PASS' and st(r, 'O3') == 'PASS' and st(r, 'O1') == 'FAIL')
r = S.report_frame(p_clean, subject=[0.3, 0.3, 0.7, 0.7])
check('נושא מוצהר בסצנה נקייה – הכול PASS', r['status'] == 'PASS' and st(r, 'O2') == 'PASS' and st(r, 'O3') == 'PASS')

black = clean.copy(); black[Hh // 3:Hh * 2 // 3, Ww // 3:Ww * 2 // 3] = rng.normal(4, 1.0, (Hh // 3, Ww * 2 // 3 - Ww // 3, 3))
r = S.report_frame(save(black, 'black.png'), subject=[0.36, 0.36, 0.64, 0.64])
check('נושא מוצהר חשוך – O3 FAIL', st(r, 'O3') == 'FAIL')

wall = np.full((Hh, Ww, 3), (200, 180, 150), np.float32) + rng.normal(0, 9, (Hh, Ww, 3)); r = S.report_frame(save(wall, 'wall.jpg'))
check('קיר בלבד בגוון אחד – O4 WARN', st(r, 'O4') == 'WARN', r['status'])
check('סצנה מגוונת – O4 עובר', st(S.report_frame(p_clean), 'O4') == 'PASS')

# מפת עומק: גוש רחוק יורד ל-WARN, גוש קרוב נשאר FAIL
d = np.full((90, 160), 10.0, np.float32); d[45:, :] = 30.0; np.save(os.path.join(TMP, 'roof_depth.npy'), d)
r = S.report_frame(p_roof); check('מפת עומק: הגוש רחוק – יורד מ-FAIL ל-WARN', st(r, 'O1') == 'WARN' and r['depth_map'], str(r['blob'].get('depth_rel')))
d[45:, :] = 1.5; np.save(os.path.join(TMP, 'roof_depth.npy'), d)
r = S.report_frame(p_roof); check('מפת עומק: הגוש קרוב – נשאר FAIL', st(r, 'O1') == 'FAIL' and r['blob']['depth_rel'] < 1)
os.remove(os.path.join(TMP, 'roof_depth.npy'))

r = S.report_frame(os.path.join(TMP, 'missing.jpg'))
check('קובץ חסר – FAIL (לא דילוג)', r['status'] == 'FAIL')

# רכיבים קשירים: המימוש בלי scipy נותן אותו מספר רכיבים
m = np.zeros((20, 30), bool); m[2:6, 2:9] = True; m[10:15, 12:20] = True; m[18, 29] = True
sys.modules_backup = sys.modules.get('scipy'); sys.modules['scipy'] = None
try: n_plain = S.components(m)[1]
finally:
    if sys.modules_backup is not None: sys.modules['scipy'] = sys.modules_backup
    else: sys.modules.pop('scipy', None)
check('תיוג רכיבים בלי scipy – 3 רכיבים', n_plain == 3, str(n_plain))

# CLI: קוד יציאה, דוח, שורת QA מן התיקייה, תיבות נושא מקובץ
D = os.path.join(TMP, 'cli'); os.makedirs(D)
save(clean, 'cli/a_clean.jpg'); save(roof, 'cli/b_roof.jpg')
json.dump([dict(file='b_roof.jpg', ok=True, brightness=110, fail=[])], open(os.path.join(D, 'qa_0.json'), 'w', encoding='utf-8'))
def cli(*a):
    return subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(ROOT, 'tools', 'shot_occlusion_report.py')] + list(a),
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
rep = os.path.join(TMP, 'rep.json'); c = cli(D, '--out', rep)
j = json.load(open(rep, encoding='utf-8')) if os.path.isfile(rep) else {}
check('CLI: תיקייה עם פריים חסום – קוד 1', c.returncode == 1, c.stdout[-200:])
check('CLI: הדוח מונה FAIL 1 ו-passed_qa_but_blocked', j.get('summary', {}).get('FAIL') == 1 and j['summary']['passed_qa_but_blocked'] == ['b_roof.jpg'])
check('CLI: הפלט מזכיר שהבדיקה אינה תחליף ל-visual_qa', 'אינה תחליף ל-visual_qa' in c.stdout)
c = cli(os.path.join(D, 'a_clean.jpg')); check('CLI: פריים נקי – קוד 0', c.returncode == 0, c.stdout[-200:])
sj = os.path.join(TMP, 'subj.json'); json.dump({'a_clean.jpg': [0.3, 0.3, 0.7, 0.7]}, open(sj, 'w', encoding='utf-8'))
c = cli(os.path.join(D, 'a_clean.jpg'), '--subjects', sj, '--out', rep); j = json.load(open(rep, encoding='utf-8'))
check('CLI --subjects: O2 נבדק (PASS) ולא INFO', c.returncode == 0 and j['summary']['no_subject_declared'] == 0)
c = cli(os.path.join(TMP, 'empty_dir_x')); check('CLI: קלט שאינו קיים – קוד 1', c.returncode == 1)

# T-1272: --help אינו קורס; אפשרות לא מוכרת אינה נקראת כשם קובץ; תמונה שאינה נקראת – FAIL מסודר ולא KeyError
c = cli('--help'); check('CLI --help: קוד 0, מציג שימוש, בלי Traceback', c.returncode == 0 and 'שימוש' in c.stdout and 'Traceback' not in c.stderr, c.stderr[-200:])
c = cli('-h'); check('CLI -h: קוד 0', c.returncode == 0 and 'O1' in c.stdout)
c = cli(); check('CLI בלי קלט: שימוש וקוד 1', c.returncode == 1 and 'שימוש' in c.stdout)
c = cli(D, '--bogus'); check('CLI: אפשרות לא מוכרת – קוד 2 ולא ניתוח', c.returncode == 2 and 'Traceback' not in c.stderr, c.stdout[-200:])
c = cli(D, '--out'); check('CLI: אפשרות בלי ערך – קוד 2', c.returncode == 2 and 'Traceback' not in c.stderr)
open(os.path.join(TMP, 'broken.jpg'), 'wb').write(b'not an image')
c = cli(os.path.join(TMP, 'broken.jpg'), os.path.join(TMP, 'missing2.png'), '--out', rep); j = json.load(open(rep, encoding='utf-8'))
check('CLI: תמונה שבורה וקובץ חסר – FAIL 2, קוד 1, בלי Traceback',
      c.returncode == 1 and 'Traceback' not in c.stderr and j['summary']['FAIL'] == 2 and j['summary']['passed_qa_but_blocked'] == [], c.stderr[-200:])
r = S.report_frame(os.path.join(TMP, 'broken.jpg'))
check('שורת "לא נקראה" נושאת passed_qa_but_blocked=False', r['passed_qa_but_blocked'] is False and r['status'] == 'FAIL')

print('%d/%d' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
