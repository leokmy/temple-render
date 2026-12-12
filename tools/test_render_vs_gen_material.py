#!/usr/bin/env python3
# בדיקות ל-render_vs_gen_material.py (T-1253, הממציא, תחנה 6). הרצה: python3 -I tools/test_render_vs_gen_material.py
# תמונות סינתטיות בלבד (PIL + numpy): "רינדור" עם חזית זהב, כיור נחושת, רצפת אבן וכהן בבגד לבן, ו"תמונות מחולל" שבהן חומר הוחלף.
# הצבעים של הרינדור הסינתטי נלקחו מן המדידות האמיתיות שבתחנה (זהב ≈ 34° / 0.50, נחושת ≈ 30° / 0.62). בלי bpy, בלי קבצים חיצוניים.
import os, sys, json, colorsys, subprocess, tempfile
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_vs_gen_material as M

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix='rvgm_')
OK = BAD = 0


def case(name, got, want=True, note=''):
    global OK, BAD
    if got == want: OK += 1; print('PASS', name)
    else: BAD += 1; print('FAIL', name, '| got', got, 'want', want, note)


def col(h, s, v): return tuple(int(round(c * 255)) for c in colorsys.hsv_to_rgb(h / 360.0, s, v))

W, H = 960, 540
BOX = dict(gold=(0.05, 0.05, 0.40, 0.55), copper=(0.50, 0.60, 0.62, 0.80), stone=(0.05, 0.70, 0.40, 0.95), linen=(0.75, 0.55, 0.85, 0.90))
REGS = ';'.join('%s:%s' % (k, ','.join(map(str, v))) for k, v in BOX.items())
BASE = dict(gold=(34, 0.50, 0.75), copper=(30, 0.62, 0.62), stone=(32, 0.14, 0.70), linen=(35, 0.08, 0.88))


def scene(seed=0, noise=6, **over):
    """תמונה 960×540: שמים, ובכל תיבה החומר שלה. over – החלפת צבע (h,s,v) לחומר. noise – רעש/מרקם."""
    rng = np.random.RandomState(seed); a = np.zeros((H, W, 3), np.float64); a[:] = (120, 150, 200)
    for k, (x0, y0, x1, y1) in BOX.items():
        a[int(y0 * H) - 6:int(y1 * H) + 6, int(x0 * W) - 6:int(x1 * W) + 6] = col(*over.get(k, BASE[k]))
    a += rng.normal(0, noise, a.shape)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def verdicts(r): return {o['label']: o['status'] for o in r['regions']}
def issues(r, label): return ' | '.join(next(o for o in r['regions'] if o['label'] == label)['issues'])

regions = M.parse_regions(REGS)
R = scene()

# 1. זהות ושימור
r = M.compare(R, scene(seed=1), regions); case('אותה תמונה (רעש אחר) – PASS בכל האזורים', (r['verdict'], set(verdicts(r).values())), ('PASS', {'PASS'}))
r = M.compare(R, scene(seed=2, gold=(38, 0.70, 0.80), copper=(22, 0.78, 0.55), stone=(33, 0.22, 0.65), linen=(35, 0.18, 0.85)), regions)
case('מחולל "חי": זהב רווי יותר, נחושת אדומה יותר, אבן ובד חמים מעט – PASS', r['verdict'], 'PASS', str(verdicts(r)))

# 2. זהב נעשה אפור-אבן
r = M.compare(R, scene(seed=3, gold=(35, 0.12, 0.80)), regions)
case('זהב → אבן אפורה: FAIL', verdicts(r)['gold'], 'FAIL'); case('  ההודעה אומרת "זהב נעשה אפור-אבן"', 'זהב נעשה אפור-אבן' in issues(r, 'gold'))
case('  שאר האזורים לא נפגעו', [verdicts(r)[k] for k in ('copper', 'stone', 'linen')], ['PASS'] * 3)
r = M.compare(R, scene(seed=4, gold=(35, 0.26, 0.85)), regions); case('זהב → אבן בז\' (רוויה 0.26, כמו R03b האמיתית): FAIL', verdicts(r)['gold'], 'FAIL')
r = M.compare(R, scene(seed=5, gold=(38, 0.35, 0.89)), regions)
case('זהב → אבן חמה (0.35 מול 0.50 ברינדור, כמו V75_b האמיתית): FAIL על הירידה', verdicts(r)['gold'], 'FAIL', issues(r, 'gold'))
Rpale = scene(gold=(32, 0.22, 0.90))
r = M.compare(Rpale, scene(seed=6, gold=(36, 0.34, 0.85)), regions); case('רינדור חיוור, מחולל 0.34 – WARN (זהב חיוור), לא PASS', verdicts(r)['gold'], 'WARN')
r = M.compare(Rpale, scene(seed=7, gold=(38, 0.48, 0.80)), regions)
case('רינדור חיוור (בז\'), מחולל זהב אמיתי – PASS עם הערת INFO על הרינדור', (verdicts(r)['gold'], 'ברינדור עצמו' in issues(r, 'gold')), ('PASS', True))
r = M.compare(R, scene(seed=8, gold=(12, 0.70, 0.60)), regions); case('זהב → נחושת אדומה (12°): FAIL', verdicts(r)['gold'], 'FAIL')
r = M.compare(R, scene(seed=9, gold=(110, 0.60, 0.60)), regions); case('זהב → ירוק: FAIL', verdicts(r)['gold'], 'FAIL')
r = M.compare(R, scene(seed=10, gold=(25, 0.60, 0.70)), regions); case('זהב נוטה לנחושת (25°): WARN', verdicts(r)['gold'], 'WARN')

# 3. נחושת נעשתה צהוב-זהב
r = M.compare(R, scene(seed=11, copper=(46, 0.75, 0.80)), regions)
case('נחושת → צהוב-זהב (46°): FAIL', verdicts(r)['copper'], 'FAIL'); case('  ההודעה אומרת "נחושת נעשתה צהוב-זהב"', 'נחושת נעשתה צהוב-זהב' in issues(r, 'copper'))
r = M.compare(R, scene(seed=12, gold=(36, 0.60, 0.80), copper=(36, 0.60, 0.80)), regions)
case('נחושת באותו צבע של הזהב שבתמונה (36° – מתחת לסף המוחלט): FAIL בבדיקה היחסית', verdicts(r)['copper'], 'FAIL', issues(r, 'copper'))
only_c = M.parse_regions('copper:%s' % ','.join(map(str, BOX['copper'])))
r = M.compare(R, scene(seed=12, gold=(36, 0.60, 0.80), copper=(36, 0.60, 0.80)), only_c)
case('אותו מקרה בלי אזור gold – רק WARN (מגבלה מוצהרת: הבדיקה היחסית לא רצה)', r['verdict'], 'WARN')
r = M.compare(R, scene(seed=13, copper=(30, 0.10, 0.55)), regions); case('נחושת → אפור: FAIL', verdicts(r)['copper'], 'FAIL')
r = M.compare(R, scene(seed=14, copper=(200, 0.50, 0.55)), regions); case('נחושת → כחול-ירוק (פטינה): FAIL', verdicts(r)['copper'], 'FAIL')
r = M.compare(R, scene(seed=15, copper=(18, 0.80, 0.50)), regions); case('נחושת אדומה ועמוקה יותר (18°): PASS', verdicts(r)['copper'], 'PASS')

# 4. אזורי הייחוס
r = M.compare(R, scene(seed=16, stone=(40, 0.60, 0.80)), regions); case('אבן → זהב: FAIL', verdicts(r)['stone'], 'FAIL')
r = M.compare(R, scene(seed=17, stone=(33, 0.33, 0.70)), regions); case('אבן חמה מאוד (0.33 מול 0.14): WARN', verdicts(r)['stone'], 'WARN')
r = M.compare(R, scene(seed=18, linen=(210, 0.50, 0.70)), regions); case('בד לבן → כחול: FAIL', verdicts(r)['linen'], 'FAIL')
r = M.compare(R, scene(seed=19, linen=(35, 0.29, 0.80)), regions); case('בד לבן → שמנת כהה (0.29): WARN', verdicts(r)['linen'], 'WARN')

# 5. חוסן: גודל ויחס צדדים אחרים, אזור חשוך, הבזקים
g = scene(seed=20, gold=(38, 0.70, 0.80)).resize((1600, 900), Image.LANCZOS)
case('תמונת מחולל 1600×900 – PASS', M.compare(R, g, regions)['verdict'], 'PASS')
wide = Image.new('RGB', (1200, 540), (0, 0, 0)); wide.paste(scene(seed=21), (120, 0))
case('תמונת מחולל רחבה יותר (שוליים) – נחתכת למרכז, PASS', M.compare(R, wide, regions)['verdict'], 'PASS')
r = M.compare(R, scene(seed=22, gold=(35, 0.50, 0.05), noise=1), regions)
case('אזור זהב חשוך לגמרי במחולל – WARN "לא נבדק", לא PASS', (verdicts(r)['gold'], 'לא נבדק' in issues(r, 'gold')), ('WARN', True))
a = np.asarray(scene(seed=23, gold=(38, 0.65, 0.80))).copy(); x0, y0, x1, y1 = BOX['gold']
a[int(y0 * H):int(y1 * H):1, int(x0 * W):int(x0 * W) + int(0.3 * (x1 - x0) * W)] = 255      # הבזק לבן על 30% מן הזהב
case('זהב עם הבזק לבן על 30% מן התיבה – PASS (הבזקים אינם נספרים)', verdicts(M.compare(R, Image.fromarray(a), regions))['gold'], 'PASS')

# 6. יחידות
case('hue_diff עובר את 0°/360°', (M.hue_diff(5, 355), M.hue_diff(355, 5)), (10.0, -10.0))
h, s, v = M.hsv(np.array([[212, 170, 60], [128, 128, 128], [0, 0, 0]], float) / 255)
case('hsv: זהב ≈ 43°, אפור רוויה 0, שחור בלי חלוקה באפס', (round(float(h[0])), float(s[1]), float(s[2]), float(v[2])), (43, 0.0, 0.0, 0.0))
for bad in ('gold:0.1,0.1,0.5', 'silver:0,0,1,1', 'gold:0.5,0.1,0.2,0.9', 'gold:0,0,1.2,1', 'gold', ''):
    try: M.parse_regions(bad); got = 'ok'
    except ValueError: got = 'ValueError'
    case('parse_regions דוחה "%s"' % bad, got, 'ValueError')
rr = M.parse_regions('gold:0,0,0.5,0.5:חזית האולם; copper:0.5,0.5,1,1')
case('parse_regions: שם אופציונלי וברירת מחדל', [x['name'] for x in rr], ['חזית האולם', 'נחושת'])

# 7. CLI
pr = os.path.join(TMP, 'r.jpg'); R.save(pr, quality=92)
pg_ok = os.path.join(TMP, 'g_ok.jpg'); scene(seed=30, gold=(38, 0.70, 0.80)).save(pg_ok, quality=92)
pg_bad = os.path.join(TMP, 'g_stone.jpg'); scene(seed=31, gold=(35, 0.12, 0.80), copper=(46, 0.75, 0.80)).save(pg_bad, quality=92)
def cli(*a):
    return subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(ROOT, 'tools', 'render_vs_gen_material.py')] + list(a),
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
c = cli('--render', pr, '--gen', pg_ok, '--regions', REGS); case('CLI: זוג תקין – קוד 0', c.returncode, 0, c.stdout[-300:] + c.stderr[-300:])
rep = os.path.join(TMP, 'out', 'rep.json'); c = cli('--render', pr, '--gen', pg_ok, '--gen', pg_bad, '--regions', REGS, '--json', rep)
j = json.load(open(rep, encoding='utf-8')) if os.path.isfile(rep) else {}
case('CLI: שתי תמונות, אחת עם החלפת חומר – קוד 1', c.returncode, 1)
case('CLI: הדוח – PASS לראשונה, FAIL לשנייה, עם המקורות', ([x['verdict'] for x in j.get('results', [])], j.get('sources', {}).get('gold'), j.get('sources', {}).get('copper')),
     (['PASS', 'FAIL'], 'מידות ד,א (M064)', 'שמות ל,יח'))
case('CLI: הפלט מזכיר שאת המבנה בודק render_vs_gen_check', 'render_vs_gen_check' in c.stdout)
rj = os.path.join(TMP, 'regs.json'); json.dump({'_note': 'x', 'r': [dict(label='gold', box=list(BOX['gold']), name='חזית')]}, open(rj, 'w', encoding='utf-8'), ensure_ascii=False)
c = cli('--render', pr, '--gen', pg_bad, '--regions', rj); case('CLI: --regions מקובץ JSON לפי שם הרינדור – FAIL על הזהב', (c.returncode, 'חזית' in c.stdout), (1, True))
json.dump({'other_render': []}, open(rj, 'w', encoding='utf-8'))
c = cli('--render', pr, '--gen', pg_ok, '--regions', rj); case('CLI: קובץ אזורים בלי רשומה לרינדור – קוד 2 (לא PASS ריק)', c.returncode, 2)
c = cli('--render', pr, '--gen', os.path.join(TMP, 'missing.jpg'), '--regions', REGS); case('CLI: תמונת מחולל חסרה – FAIL, קוד 1', (c.returncode, 'Traceback' in c.stderr), (1, False))
c = cli('--render', os.path.join(TMP, 'missing.jpg'), '--gen', pg_ok, '--regions', REGS); case('CLI: רינדור חסר – קוד 1', (c.returncode, 'Traceback' in c.stderr), (1, False))
c = cli('--render', pr, '--gen', pg_ok, '--regions', 'silver:0,0,1,1'); case('CLI: תווית לא מוכרת – קוד 2', c.returncode, 2)
c = cli('--help'); case('CLI --help – קוד 0', c.returncode, 0)
src = open(os.path.join(ROOT, 'tools', 'render_vs_gen_material.py'), encoding='utf-8').read()
case('הכלי אינו מייבא bpy / scipy / cv2', any(('import ' + m) in src for m in ('bpy', 'scipy', 'cv2')), False)

# 8. קובץ האזורים שבמאגר תקין (תיבות בלבד – בלי תמונות)
dj = os.path.join(ROOT, 'data', 'material_regions.json')
if os.path.isfile(dj):
    d = json.load(open(dj, encoding='utf-8')); n = 0; good = True
    for k, v in d.items():
        if k.startswith('_'): continue
        tmpf = os.path.join(TMP, 'one.json'); json.dump(v, open(tmpf, 'w', encoding='utf-8'), ensure_ascii=False)
        try: n += len(M.parse_regions(tmpf))
        except ValueError as e: good = False; print('   ', k, e)
    case('data/material_regions.json: כל התיבות תקינות (%d אזורים)' % n, good and n > 0)
else:
    case('data/material_regions.json קיים', False)

print('%d/%d' % (OK, OK + BAD))
sys.exit(0 if BAD == 0 else 1)
