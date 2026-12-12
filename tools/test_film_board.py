#!/usr/bin/env python3
# test_film_board.py – בדיקות ל-film_board.py (T-108): ריצה נקייה עוברת וקלקולים מכוונים נתפסים (הממציא, לילה ט 9.12.2026).
# הרמטית: אינדקס פריימים מלאכותי (בלי git ובלי תמונות), במצב --check. שימוש: python3 -I tools/test_film_board.py
# T-1170 (הממציא, תחנה 4): תהליך בן עם פלט עברי – '-X utf8' ו-encoding='utf-8', כדי שהבדיקה תרוץ גם ב-Windows; תוכן הבדיקות לא שונה.
import os, sys, json, copy, math, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, 'tools', 'film_board.py')
NARR0 = json.load(open(os.path.join(ROOT, 'data', 'narration_film_final.json'), encoding='utf-8'))
SCN0 = json.load(open(os.path.join(ROOT, 'data', 'film_scenes_t108.json'), encoding='utf-8'))
TMP = tempfile.mkdtemp(prefix='fb_test_')
# שם פריים לדוגמה לכל סצנה – תואם לתבנית הראשונה שלה
SAMPLE = {'1': 'S01_x', '2': 'SOREG_x', '3': 'ezrat_nashim_x', '4': 'S04_x', '5': 'S05_azara_x', '6': 'S06_x', '6א': 'K_kevesh_x',
          '7': 'kiyor_x', '7א': 'gazit_x', '8': 'S08_x', '9': 'HV01_x', '10': 'S10_x', '11': 'T221_01_x', '11א': 'HEICHAL_morning_menorah_x', '12': 'FIRE_x'}
def fr(name, v=41, ok=True, run='1'):
    return dict(run=run, file=name + '.jpg', path='', version=v, version_from='test', when='', shots='', qa_ok=ok, qa_fail=[] if ok else ['חשוך מדי'], brightness=120)
IDX0 = [fr('%s%d' % (n, k)) for n in SAMPLE.values() for k in range(7)]

def run(idx=None, narr=None, scn=None):
    pi, pn, ps = (os.path.join(TMP, f) for f in ('idx.json', 'narr.json', 'scn.json'))
    json.dump(IDX0 if idx is None else idx, open(pi, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(narr or NARR0, open(pn, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(scn or SCN0, open(ps, 'w', encoding='utf-8'), ensure_ascii=False)
    r = subprocess.run([sys.executable, '-X', 'utf8', '-I', TOOL, '--check', '--index', pi, '--narration', pn, '--scenes', ps, '--out', os.path.join(TMP, 'out')],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    rep = json.load(open(os.path.join(TMP, 'out', 'report.json'), encoding='utf-8'))
    return r.returncode, {c['id']: c['status'] for c in rep['checks']}, {s['scene']: s for s in rep['scenes']}

def budget(narr, cfg):
    """(צורך הקריינות בסצנות הגמישות, הזמן הפנוי להן, החריגה) – אותו חשבון כמו ב-film_board.py (B3)."""
    byn = {x['scene']: x for x in narr['scenes']}; need = fixed = 0.0
    for c in cfg['scenes']:
        n = byn.get(c['scene'])
        if not n: continue
        if c.get('fixed_seconds'): fixed += c['fixed_seconds']; continue
        w = sum(len(x['text'].split()) for x in n['sentences'])
        need += round(w / cfg['words_per_second'] + cfg['gap_between_sentences'] * max(0, len(n['sentences']) - 1) + cfg['lead_tail_seconds'], 10)
    room = cfg['target_seconds'] - cfg['open_card_seconds'] - cfg['close_card_seconds'] - fixed
    return need, room, need - room

cases = []
def case(name, want_id, want_status, code=None, cov=None, **kw):
    rc, res, sc = run(**kw); ok = res.get(want_id) == want_status and (code is None or rc == code)
    if cov: ok = ok and sc[cov[0]]['coverage'] == cov[1]
    cases.append(ok); print('%s  %s → %s=%s (קוד %d)%s' % ('✓' if ok else '✗', name, want_id, res.get(want_id), rc,
                                                        ' כיסוי %s=%s' % (cov[0], sc[cov[0]]['coverage']) if cov else ''))

case('ריצה נקייה (נתוני אמת) – בלי FAIL, כיסוי מלא', 'B10', 'PASS', code=0)
case('ריצה נקייה (נתוני אמת) – %d שניות' % SCN0['target_seconds'], 'B3', 'PASS', code=0)
# T-1221 (הממציא, תחנה 5): שתי הבדיקות שלמעלה רצות על נתוני האמת ונשארות כמות שהן (לא הוקלו). אם הן נופלות – זו אינה תקלת
# סביבה אלא נתון אמיתי: הקריינות (data/narration_film_final.json) ארוכה מן היעד שב-data/film_scenes_t108.json. מדווח במפורש:
REAL_OK = all(cases)
_need, _room, _over = budget(NARR0, SCN0)
if not REAL_OK:
    print('   ↳ נתוני אמת: צורך הקריינות %.1f ש\' מול %.1f ש\' פנויות – חריגה של %.1f ש\' (כ-%d מילים). '
          'לא תקלת Windows; דורש הכרעה: לקצר את הקריינות או להאריך את היעד.' % (_need, _room, _over, round(_over * SCN0['words_per_second'])))
# בדיקות הקלקול המכוון צריכות בסיס נקי, אחרת קוד 1 מגיע מן החריגה ולא מן הקלקול. לכן, רק אם נתוני האמת חורגים, הן רצות על
# עותק זמני שבו היעד הוארך בדיוק כדי להכיל את הקריינות (בתוך הבדיקה בלבד; הקובץ שבמאגר אינו משתנה), ותחילה מוודאים שהבסיס הזה נקי.
if _over > 0:
    SCN0 = copy.deepcopy(SCN0); SCN0['target_seconds'] = int(math.ceil((SCN0['target_seconds'] + _over) / 10.0) * 10)
    case('בסיס לבדיקות הקלקול (יעד זמני %d ש\' בתוך הבדיקה בלבד) – נקי' % SCN0['target_seconds'], 'B3', 'PASS', code=0, scn=SCN0)
n = copy.deepcopy(NARR0); del n['scenes'][3]
case('סצנה חסרה בקריינות – הסדר שונה', 'B1', 'FAIL', code=1, narr=n)
n = copy.deepcopy(NARR0); n['scenes'][5]['sentences'][0]['text'] += ' ושם זורקים את הדם.'
case('"דם" בקול', 'B5', 'FAIL', code=1, narr=n)
case('פריים של זריקה בסצנת תמיד', 'B5', 'FAIL', code=1, idx=IDX0 + [fr('T221_15b_zrika_a', v=50)])
case('כהן בפריים של ההיכל', 'B7', 'FAIL', code=1, idx=[f for f in IDX0 if not f['file'].startswith('HV01')] + [fr('HV01_kohen01')])
s = copy.deepcopy(SCN0); s['target_seconds'] = SCN0['target_seconds'] // 2
case('היעד קצר מן הקריינות', 'B3', 'FAIL', code=1, scn=s)
s = copy.deepcopy(SCN0); s['words_per_second'] = 0.8
case('קצב איטי – סצנות קצרות מן הקריינות', 'B4', 'FAIL', code=1, scn=s)
case('סצנה בפריימים ממודל ישן בלבד', 'B10', 'WARN', code=0, cov=('7א', 'ישן בלבד'),
     idx=[f for f in IDX0 if not f['file'].startswith('gazit')] + [fr('gazit_old', v=30)])
case('פריים שנכשל ב-visual_qa אינו נבחר', 'B6', 'PASS', code=0, cov=('2', 'חסר'),
     idx=[f for f in IDX0 if not f['file'].startswith('SOREG')] + [fr('SOREG_dark', ok=False)])
n = copy.deepcopy(NARR0); n['scenes'][0]['sentences'][0]['entry_id'] = 'no_such_entry'
case('entry_id שאינו קיים', 'B9', 'WARN', code=0, narr=n)
s = copy.deepcopy(SCN0); s['scenes'][2]['why'] = ''
case('סצנה בלי why', 'B2', 'FAIL', code=1, scn=s)
print('%d/%d' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
