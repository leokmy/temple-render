#!/usr/bin/env python3
# t440_reorder_hatava5.py – T-440 (סוכן א, לילה כ, 9.12.2026): סדר הטבת חמש הנרות לפי הרמב"ם.
#
# הכרעה (data/decision_lamps_order.md, הבודק ההלכתי, לילה יט): רמב"ם תמידין ומוספין ו,ג – "ואחר שזורקין את הדם, מטיב זה
# שבהיכל חמש הנרות, ויוצאין" (אומת, chabad.org). כרבנן ביומא יד,ב–טו,א, נגד אבא שאול וסדר אביי ביומא לג,א (חמש נרות קודם
# לדם התמיד) – הדעה האחרת נשארת כהערה. במחלוקת – הרמב"ם.
#
# מה הכלי עושה (פעם אחת; מיגרציה של קבצי הנתונים – בלי מודל):
#   תחנות 12–16 החדשות: 12 דישון מזבח הזהב ← 13 שחיטה ← 14 זריקה (טקסט בלבד) ← 15 הטבת חמש נרות ← 16 הפשט ונתוח.
#   (לפני: 13 hatava5, 14 shechita, 15 zrika.) המפתחות (key) אינם משתנים; המספרים (n) – כן, כדי ש-n יישאר סדר הזמן
#   שעליו נשענים כל הבודקים (O1 ב-tamid_continuity, ב-tamid_film_plan וב-narration_sync N4).
#   שמות השוטים: TF_13_hatava5_* → TF_15_hatava5_*, TF_14_shechita_* → TF_13_shechita_* (גם AP… ב-shots/avoda_path.json).
#   שעון t407: דישון 96.18–101.56 (ללא שינוי) ← שחיטה 101.56–107.66 (כולל כתובית הזריקה בסופה, 104.66–107.66, מעל
#   TF_13_shechita_b – הזריקה טקסט בלבד, אין דם בתמונה ובקול) ← הטבת חמש 107.66–112.40 ← הפשט ונתוח מ-112.40 (ללא שינוי).
#   הקבצים: data/avoda_path.json, data/avoda_timeline.json, data/animatic_t407_timeline.json, data/tamid_film_plan.json,
#   data/sound_map_cues.json, data/narration_tamid_v1.json, shots/tamid_film_v1.json, shots/avoda_path.json.
# שימוש: python3 -I tools/model_builds/t440_reorder_hatava5.py   (אידמפוטנטי – מזהה שכבר רץ)
import os, json, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NMAP = {13: 15, 14: 13, 15: 14}                       # מספר ישן → חדש
KMAP = {'hatava5': 15, 'shechita': 13, 'zrika': 14}
SHOT_RE = [(re.compile(r'\b(TF_|AP|T221_|T266_)13_hatava5'), r'\g<1>15_hatava5'),
           (re.compile(r'\b(TF_|AP|T221_|T266_)14_shechita'), r'\g<1>13_shechita')]
WIN = {'shechita': (101.56, 107.66), 'hatava5': (107.66, 112.40)}
ZRIKA_OV = dict(at=104.66, dur=3.0, over_shot='TF_13_shechita_b')
RAMBAM = 'רמב"ם תמידין ומוספין ו,ג'
ORDER = ['maaracha_gdola', 'maaracha_ketoret', 'gizrei_etzim', 'dishun_pnimi', 'dam_tamid', 'hatava5', 'hatava2', 'ketoret',
         'evarim', 'mincha', 'chavitin', 'nesachim']
NOTE = ('T-440 (לילה כ): סדר הרמב"ם (תמידין ומוספין ו,ג – "ואחר שזורקין… מטיב… חמש הנרות"; כרבנן ביומא יד,ב–טו,א). '
        'דעה אחרת: אבא שאול וסדר אביי (יומא לג,א) – חמש נרות קודם לדם התמיד; וכן הטור או"ח מח. data/decision_lamps_order.md')
MIN = {'shechita': (17.0, 20.0), 'zrika': (20.0, 22.0), 'hatava5': (22.0, 28.0)}


def load(rel): return json.load(open(os.path.join(ROOT, rel), encoding='utf-8'))
def dump(rel, d, indent=1):
    json.dump(d, open(os.path.join(ROOT, rel), 'w', encoding='utf-8'), ensure_ascii=False, indent=indent)
    print('->', rel)
def rn(s):
    for r, t in SHOT_RE: s = r.sub(t, s)
    return s
def indent_of(rel):
    t = open(os.path.join(ROOT, rel), encoding='utf-8').read(200)
    m = re.search(r'\n( +)"', t); return len(m.group(1)) if m else 1
def reorder(stations):
    k = {s['key']: s for s in stations}
    if 'zrika' in k and (stations.index(k['shechita']) < stations.index(k['hatava5'])): return False
    i = stations.index(k['hatava5'])
    a, b, c = k['hatava5'], k['shechita'], k['zrika']
    stations[i:i + 3] = [b, c, a]
    for s in (a, b, c): s['n'] = KMAP[s['key']]
    return True


def hatava5_fields(s):
    s['phase'] = 'אחר הזריקה'
    s['what'] = 'הזוכה במנורה מטיב חמש נרות, ויוצא מן ההיכל – אחר זריקת התמיד, כרמב"ם (תמידין ומוספין ו,ג).'
    src = [x for x in s.get('src', []) if not x.startswith('יומא לג,א')]
    src = [RAMBAM] + [x for x in src if not x.startswith(RAMBAM)] + ['יומא לג,א (אביי – דעה אחרת: קודם לדם התמיד)']
    s['src'] = src
    s['note'] = NOTE
    if 'abaye' in s: s['abaye'] = ['hatava5']


def fix_shechita(s):
    s['phase'] = 'בשעת פתיחת השער'
def fix_zrika(s):
    s['src'] = ['תמיד ד,א', RAMBAM + ' (אחריה – הטבת חמש נרות)']


def main():
    # 1. avoda_path
    rel = 'data/avoda_path.json'; P = load(rel)
    if reorder(P['stations']):
        for s in P['stations']:
            if s['key'] == 'hatava5': hatava5_fields(s)
            if s['key'] == 'shechita': fix_shechita(s)
            if s['key'] == 'zrika': fix_zrika(s)
            if s.get('shot'): s['shot'] = rn(s['shot'])
        n = len(P['stations'])
        for s in P['stations']: s['t_rel'] = round((s['n'] - 1) / (n - 1), 3)
        P['abaye'] = ORDER
        P['order_source'] = 'תמיד א–ז; רמב"ם תמידין ומוספין ו (סדר העבודה – הכרעה); יומא לג,א (אביי – דעה אחרת בהטבת חמש נרות)'
        P['order_note'] = NOTE
        dump(rel, P, indent_of(rel))
    # 2. avoda_timeline
    rel = 'data/avoda_timeline.json'; T = load(rel)
    if reorder(T['stations']):
        by = {s['key']: s for s in T['stations']}
        P = load('data/avoda_path.json'); pk = {s['key']: s for s in P['stations']}
        for k, (m0, m1) in MIN.items():
            by[k]['start_min'], by[k]['end_min'] = m0, m1
            by[k]['src'] = pk[k]['src']; by[k]['phase'] = pk[k]['phase']
            if by[k].get('shot'): by[k]['shot'] = rn(by[k]['shot'])
        # זמני מסך (שעון ישן של avoda_timeline) – התחנה הראשונה מן השלוש מתחילה איפה שהתחילה hatava5
        f0 = min(by[k]['film_start'] for k in KMAP); d5 = by['hatava5']['film_end'] - by['hatava5']['film_start']
        dsh = by['shechita']['film_end'] - by['shechita']['film_start']
        by['shechita']['film_start'], by['shechita']['film_end'] = f0, round(f0 + dsh, 2)
        by['zrika']['film_start'] = by['zrika']['film_end'] = round(f0 + dsh, 2)
        by['hatava5']['film_start'], by['hatava5']['film_end'] = round(f0 + dsh, 2), round(f0 + dsh + d5, 2)
        by['hatava5']['note'] = NOTE
        dump(rel, T, indent_of(rel))
    # 3. שעון t407
    rel = 'data/animatic_t407_timeline.json'; A = load(rel)
    ks = {s['key']: s for s in A['stations']}
    if ks['hatava5']['film_start'] != WIN['hatava5'][0]:
        for k, (a, b) in WIN.items():
            ks[k]['film_start'], ks[k]['film_end'] = a, b; ks[k]['n'] = KMAP[k]
        ks['hatava5']['note'] = 'T-440: אחרי השחיטה והזריקה (רמב"ם תמידין ומוספין ו,ג)'
        ks['shechita']['note'] = 'T-440: מיד אחרי הדישון; בסופו (104.66–107.66) כתובית הזריקה – טקסט בלבד'
        A['stations'].sort(key=lambda s: s['film_start'])
        A['note'] += ' | לילה כ (T-440): סדר הרמב"ם – שחיטה 101.56–107.66 (כתובית הזריקה בסופה), הטבת חמש נרות 107.66–112.40'
        dump(rel, A, indent_of(rel))
    # 4. תכנית הסרט
    rel = 'data/tamid_film_plan.json'; F = load(rel)
    if any(r['shot'].startswith('TF_13_hatava5') for r in F['rows']):
        P = load('data/avoda_path.json'); pk = {s['key']: s for s in P['stations']}
        for r in F['rows']:
            r['shot'] = rn(r['shot'])
            if r['station_key'] in KMAP:
                k = r['station_key']; r['station_n'] = KMAP[k]; r['phase'] = pk[k]['phase']
                r['minute'] = list(MIN[k])
                c = r.get('card') or {}
                if 'title' in c: c['title'] = re.sub(r'^\d+\.', '%d.' % KMAP[k], c['title'])
                if k == 'hatava5':
                    c['refs'] = list(pk[k]['src'])
                    c['line'] = 'הזוכה במנורה מטיב חמש נרות ויוצא – אחר זריקת התמיד (רמב"ם); לאביי ולאבא שאול – קודם לה.'
                    r['order_note'] = NOTE
            if r.get('origin'): r['origin'] = rn(r['origin'])
        order = {s['key']: i for i, s in enumerate(P['stations'])}
        F['rows'].sort(key=lambda r: (order.get(r['station_key'], 99), r['shot']))
        for o in F['overlays']:
            if o['station_key'] == 'zrika':
                o.update(ZRIKA_OV); o['station_n'] = 14
                o['refs'] = ['תמיד ד,א', RAMBAM]
                o['order_note'] = 'T-440: הזריקה מיד אחרי השחיטה, ואחריה הטבת חמש נרות (רמב"ם ו,ג) – טקסט בלבד, אין דם בתמונה'
        F['order_source'] = 'תמיד א–ז; רמב"ם תמידין ומוספין ו (הכרעה); יומא לג,א (אביי – דעה אחרת בהטבת חמש נרות)'
        dump(rel, F, indent_of(rel))
    # 5. רמזי קול
    rel = 'data/sound_map_cues.json'; S = load(rel)
    for c in S['cues']:
        k = c.get('station')
        if k in KMAP and c.get('n') != KMAP[k]:
            c['n'] = KMAP[k]
            if k == 'hatava5': c['t0'], c['t1'] = WIN['hatava5']
            if k == 'shechita': c['t0'], c['t1'] = WIN['shechita']
            if k == 'zrika': c['t0'], c['t1'] = ZRIKA_OV['at'], round(ZRIKA_OV['at'] + ZRIKA_OV['dur'], 2)
            c['timing_note'] = 'T-440 (לילה כ): סדר הרמב"ם – שחיטה, זריקה (שקט), ואחר כך הטבת חמש נרות'
    S['cues'].sort(key=lambda c: (c['t0'], c.get('n') or 0))
    dump(rel, S, indent_of(rel))
    # 6. קריינות
    rel = 'data/narration_tamid_v1.json'; N = load(rel)
    st = N['stations']
    if any(s.get('key') == 'hatava5' and s.get('station') == 13 for s in st):
        for s in st:
            k = s.get('key')
            if k in KMAP: s['station'] = KMAP[k]
            if k == 'hatava5':
                s['text'] = 'ואחר כך, מי שזכה במנורה עומד על האבן שלפניה, ומטיב חמישה נרות.'
                s['words'] = len(s['text'].replace('–', ' ').split())
                s['source'] = RAMBAM + '; תמיד ג,ט'
                s['sources'] = [{'ref': RAMBAM, 'lashon': 'אומת', 'url': 'https://www.chabad.org/dailystudy/rambam.asp?tdate=6%2F16%2F2027',
                                 'note': 'הסדר: "ואחר שזורקין… מטיב זה שבהיכל חמש הנרות" (T-440)'}] + \
                               [x for x in s['sources'] if x['ref'] == 'תמיד ג,ט']
                s['other_view'] = 'אביי (יומא לג,א) ואבא שאול (יומא יד,ב): חמש נרות קודם לדם התמיד – דעה אחרת, לא בסדר הסרט'
            if k == 'zrika':
                s['source'] = 'תמיד ד,א; ' + RAMBAM
                s['sources'] = [x for x in s['sources'] if x['ref'] == 'תמיד ד,א'] + [
                    {'ref': RAMBAM, 'lashon': 'אומת', 'url': 'https://www.chabad.org/dailystudy/rambam.asp?tdate=6%2F16%2F2027'}]
        order = {13: 0, 14: 1, 15: 2}
        st.sort(key=lambda s: (s.get('station', 0), s.get('sentence', 0)))
        N['date_night20'] = 'T-440: הטבת חמש נרות אחרי הזריקה (רמב"ם תמידין ומוספין ו,ג); מספרי התחנות 13–15 הוחלפו'
        dump(rel, N, indent_of(rel))
    # 7. שוטים – החלפה בטקסט הגולמי (שומר את עיצוב הקבצים), ו-tamid_film_v1 (שוט אחד בשורה) – גם בסדר התכנית
    for rel in ('shots/tamid_film_v1.json', 'shots/avoda_path.json'):
        p = os.path.join(ROOT, rel); raw = open(p, encoding='utf-8').read(); new = rn(raw)
        if rel.endswith('tamid_film_v1.json'):
            F = load('data/tamid_film_plan.json'); order = {r['shot']: i for i, r in enumerate(F['rows'])}
            lines = new.rstrip('\n').split('\n')
            body = [l.rstrip(',') for l in lines[1:-1]]
            body.sort(key=lambda l: order.get(json.loads(l)['name'], 999))
            new = '[\n' + ',\n'.join(body) + '\n]\n'
        if new != raw:
            json.loads(new); open(p, 'w', encoding='utf-8').write(new); print('->', rel)

if __name__ == '__main__':
    main()
