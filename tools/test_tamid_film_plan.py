#!/usr/bin/env python3
# test_tamid_film_plan.py – בדיקות לבודק הסדר ולתסריט הצילום של tools/tamid_film_plan.py (בלי מודל, כשנייה).
# שימוש: python3 -I tools/test_tamid_film_plan.py   → "OK n/n" וקוד יציאה 0; כל כשל מודפס וקוד יציאה 1.
# כל מקרה שלילי "מקלקל" את התכנית האמיתית בדרך אחת ובודק שהבדיקה המתאימה – ורק היא – נכשלת.
import os, sys, json, copy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import tamid_film_plan as T
from drawlib import Checks

TL = T.load(os.path.join(ROOT, 'data', 'avoda_timeline.json'))
PATH = T.load(os.path.join(ROOT, 'data', 'avoda_path.json'))
ST = [dict(s, abaye=p.get('abaye')) for s, p in zip(TL['stations'], PATH['stations'])]
BASE = T.load(os.path.join(ROOT, 'shots', 'avoda_path.json'))
REUSE = T.load(os.path.join(ROOT, 'shots', 't266_tamid_animatic_v38.json'))


class NoGeo:   # בלי מודל – שוטי b גיאומטריים
    M = None
    b_camera = T.Geo.b_camera


def make(predawn='night'):
    return T.build(TL, PATH, BASE, REUSE, NoGeo(), predawn)


def run(shots, plan):
    C = Checks('t'); T.check_order(shots, ST, C, plan=plan); T.check_plan(plan, shots, T.apply_hold(plan, TL['film_seconds'] + plan.get('extra_seconds', 0.0)), C)
    return {c['id']: c['status'] for c in C.items}


fails, n = [], 0
def case(name, fn, expect_fail):
    global n; n += 1
    shots, plan = make(); shots, plan = copy.deepcopy(shots), copy.deepcopy(plan)
    fn(shots, plan)
    st = run(shots, plan)
    bad = sorted(k for k, v in st.items() if v == 'FAIL')
    if bad != sorted(expect_fail): fails.append('%s: ציפיתי FAIL ב-%s, התקבל %s' % (name, expect_fail, bad))


def swap(lst, a, b):
    i = next(k for k, s in enumerate(lst) if s['name'].startswith(a)); j = next(k for k, s in enumerate(lst) if s['name'].startswith(b)); lst[i], lst[j] = lst[j], lst[i]


case('התכנית האמיתית עוברת', lambda s, p: None, [])
# T-389: N-dam – אין "דם" בנאמר ובמוצג
case('"דם התמיד" בקריינות', lambda s, p: p['rows'][20].update(narration_draft='קודם לזריקת דם התמיד'), ['N-dam'])
case('"הדם" בכתובית', lambda s, p: p['overlays'][0].update(text='זריקת הדם'), ['N-dam'])
case('"קודם", "אדם", "דמות" – לא דם', lambda s, p: p['rows'][3]['card'].update(line='קודם לכן אדם בדמות'), [])
case('שוט מאוחר לפני מוקדם (סדר תמיד)', lambda s, p: swap(s, 'TF_04_', 'TF_02_'), ['O1'])
case('קטורת לפני הטבת חמש נרות', lambda s, p: swap(s, 'TF_21_ketoret_a', 'TF_15_hatava5_a'), ['O1', 'O2', 'O3'])
# T-465/T-478 (לילה כג): סדר אבא שאול/המשנה – הטבת שתי נרות לפני הקטורת, וברכת כהנים לפני האברים – נגד הרמב"ם ו,ד–ה
case('הטבת שתי נרות לפני הקטורת (אבא שאול, לא כרמב"ם ו,ד)', lambda s, p: swap(s, 'TF_22_hatava2_a', 'TF_21_ketoret_a'), ['O1', 'O2', 'O3'])
case('ברכת כהנים לפני העלאת האברים (משנה ז,ב, לא כרמב"ם ו,ה)', lambda s, p: swap(s, 'TF_24_birkat_kohanim_a', 'TF_23_evarim_mizbeach_a'), ['O1', 'O3b'])   # שוטי ההיכל בלי scene_time – O6 לא נוגע בהם
case('שחיטה לפני פתיחת השער', lambda s, p: swap(s, 'TF_13_shechita_a', 'TF_11_shaar_heichal_a'), ['O1', 'O4'])
def add_zrika(s, p):
    i = next(k for k, x in enumerate(s) if x['name'] == 'TF_13_shechita_b'); s.insert(i + 1, dict(s[i], name='TF_14_zrika_a'))
case('שוט לזריקה (אין דם)', add_zrika, ['O5'])
# T-440 (לילה כ): סדר אביי (חמש נרות לפני השחיטה) – נגד הרמב"ם ו,ג – O1 ו-O2
case('הטבת חמש נרות לפני השחיטה (סדר אביי, לא כרמב"ם)', lambda s, p: swap(s, 'TF_15_hatava5_a', 'TF_13_shechita_a'), ['O1'])   # O2 – רק בתכנית מלאה עם כתובית הזריקה
case('לילה אחרי ברקאי', lambda s, p: s[-1].update(scene_time='night'), ['O6', 'O7'])
case('שם כפול', lambda s, p: s[5].update(name=s[4]['name']), ['P1'])
case('שדה לא מוכר ל-render_frames', lambda s, p: s[0].update(camera='x'), ['P2'])
def short(s, p):
    a, b = p['rows'][0], p['rows'][1]; b.update(start=1.0, dur=round(b['end'] - 1.0, 2)); a.update(end=1.0, dur=1.0)
case('שוט קצר מ-1.5 ש\'', short, ['P3'])
case('רווח בזמנים', lambda s, p: p['rows'][3].update(start=p['rows'][3]['start'] + 1, dur=p['rows'][3]['dur'] - 1), ['P4'])
case('כרטיס ארוך מ-25 מילים', lambda s, p: p['rows'][2]['card'].update(line=' '.join(['מילה'] * 30)), ['P5'])
case('שוט בלי מראה מקום', lambda s, p: p['rows'][2]['card'].update(refs=[]), ['P6'])
case('לזריקה ניתן דימוי', lambda s, p: next(o for o in p['overlays'] if o['station_key'] == 'zrika').update(image='x.jpg'), ['P7'])
# T-403: סוף הסרט ≥ הרמז האחרון במפת הקול + 1 ש'
# T-1129 (הממציא, תחנה 3): הקיצור הקבוע של 1.5 ש' היה קטן מן המרווח האמיתי – סוף הסרט 186.64, הסף 184.47 (סוף הרמז האחרון
# 183.47 + שנייה), מרווח 2.17 ש' – ולכן P10 עבר בצדק והמקרה נכשל. הכלל (P10) לא שונה; רק נתוני המקרה: הקיצור מחושב עכשיו מן
# המרווח האמיתי, ונבדק משני צדי הסף. הקיצור מתחלק בין שני השוטים האחרונים, כדי שאף שוט לא יתקצר מתחת ל-1.5 ש' (P3).
def tail_margin():
    _s, p = make(); p = copy.deepcopy(p); T.apply_hold(p, TL['film_seconds'] + p.get('extra_seconds', 0.0))
    return max(r['end'] for r in p['rows']) - (T.last_cue_end() + T.TAIL_PAD)
MARGIN = tail_margin()
def cut_tail(x):
    def f(s, p):
        a, b = p['rows'][-2], p['rows'][-1]; h = round(x / 2, 2); g = round(x - h, 2)
        a.update(end=round(a['end'] - h, 2), dur=round(a['dur'] - h, 2))
        b.update(start=round(b['start'] - h, 2), end=round(b['end'] - x, 2), dur=round(b['dur'] - g, 2))
    return f
if T.last_cue_end() is None or MARGIN < 0 or MARGIN + 0.5 > 2 * (3.6 - 1.5):
    fails.append('T-1129: אי אפשר לבנות את מקרה P10 (מרווח %r) – לבדוק את מפת הקול ואת SHIR_EXTRA' % MARGIN); n += 1
else:
    case('הסרט נגמר לפני ההשתחוויה האחרונה (חצי שנייה מתחת לסף)', cut_tail(MARGIN + 0.5), ['P4', 'P10'])
    case('הסרט נגמר 0.1 ש\' מתחת לסף – P10 נכשל', cut_tail(MARGIN + 0.1), ['P4', 'P10'])
    case('הסרט מתקצר אבל נשאר 0.1 ש\' מעל הסף – P10 עובר (רק P4)', cut_tail(MARGIN - 0.1), ['P4'])
case('ערך שאינו קיים', lambda s, p: p['rows'][2]['card'].update(entry='no_such_entry'), ['P8'])

# בדיקות מבנה
n += 1
shots, plan = make()
show = [s for s in ST if s['show']]
if len(shots) != 2 * len(show) + len(T.SHIR_EXTRA): fails.append('מספר השוטים %d, צפוי %d' % (len(shots), 2 * len(show) + len(T.SHIR_EXTRA)))
if not all(o.get('over_shot') for o in plan['overlays']): fails.append('כתובית בלי שוט')
if [o['station_key'] for o in plan['overlays']] != ['zrika']: fails.append('כתוביות: %s' % [o['station_key'] for o in plan['overlays']])
# לילה יח: הכתות (3) וברקאי (9) מוצגות בזמן שנגזר מן התחנה הבאה – הכיור ולשכת הטלאים מתחילים אחריהן, והסרט לא זז
R = {r['shot']: r for r in plan['rows']}
for a, b in (('TF_03_kitot_b', 'TF_04_kiyor1_a'), ('TF_09_barkai_b', 'TF_10_tlaim_a')):
    if a not in R or abs(R[a]['end'] - R[b]['start']) > 0.011: fails.append('%s לא נצמד ל-%s' % (a, b))
if 'האיר פני כל המזרח' not in R.get('TF_09_barkai_a', {}).get('card', {}).get('line', ''): fails.append('ברקאי בלי הכתובית "האיר פני כל המזרח"')
if R.get('TF_26_shir_d', {}).get('card', {}).get('line') != 'על כל פרק תקיעה, ועל כל תקיעה השתחויה': fails.append('שוט ההשתחוויה בלי הכתובית')
if not any(s['name'] == 'TF_26_shir_d' and s.get('show') == ['yisrael_hisht_'] for s in shots): fails.append('TF_26_shir_d אינו מציג את המשתחווים')
n += 1
shots_d, _ = make('dawn')
if any(s.get('scene_time') == 'night' for s in shots_d): fails.append('--predawn dawn עדיין נותן לילה')
n += 1
heich = [s for s in shots if s['name'].split('_')[1] in ('12', '15', '21', '22')]   # T-440: הטבת חמש – תחנה 15
if not heich or any(s.get('exposure') != -2.0 or 'scene_time' in s for s in heich): fails.append('שוטי ההיכל צריכים חשיפה ‎-2 בלי scene_time')
# --check על האנימטיק הקיים – עובר
n += 1
if T.main(['--check', os.path.join(ROOT, 'shots', 't266_tamid_animatic_v38.json')]) != 0: fails.append('--check על t266 נכשל')

# T-1463 (סוכן ג, תחנה 14): כרטיס ברכת הכהנים – מראי המקום אינם מקוצצים לשלושה (רמב"ם תפלה ונשיאת כפים יד,י ויומא לט,ב נשארים);
# שאר התחנות – עדיין עד שלושה
n += 1
_bk = next(s for s in PATH['stations'] if s['key'] == 'birkat_kohanim')['src']
_got = T.short_srcs(_bk, key='birkat_kohanim')
if len(_bk) < 5 or len(_got) != len(_bk) or not any('יד,י' in x for x in _got) or not any('יומא לט,ב' in x for x in _got):
    fails.append('T-1463: מראי המקום של ברכת הכהנים קוצצו (%d מתוך %d)' % (len(_got), len(_bk)))
if len(T.short_srcs(_bk)) != 3 or len(T.short_srcs(_bk, key='shir')) != 3: fails.append('T-1463: תחנה רגילה צריכה עד שלושה מראי מקום')
n += 1
_tl = next(s for s in TL['stations'] if s['key'] == 'birkat_kohanim')['src']
if _tl != _bk: fails.append('T-1463: avoda_timeline.json אינו מחזיק את מראי המקום של avoda_path לתחנת ברכת הכהנים')

for f in fails: print('FAIL', f)
print('OK %d/%d' % (n - len(fails), n) if not fails else '%d כשלים מתוך %d' % (len(fails), n))
sys.exit(1 if fails else 0)
