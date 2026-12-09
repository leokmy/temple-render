#!/usr/bin/env python3
# "שעון העבודה" ו"מה שומעים כאן" בסיור (סוכן ב, לילה טו, 9.12.2026 – T-354, T-362; גרסה 34 של הסיור).
# בונה שני גושי נתונים לסיור:
#   avodaClock – לכל תחנה של תמיד של שחר: תג שעה (לילה, לאור המערכה / ברקאי / בוקר), הדקות מ"האיר פני כל המזרח"
#                (data/avoda_timeline.json – "משוער – לא הלכה"), ומקדם חושך לתאורת הסצנה (dark: 1 בלילה, 0 בבוקר).
#                לפני ברקאי – לילה: "אין אדם נכנס עמו, ולא נר בידו, אלא מהלך לאור המערכה" (תמיד א,ד – אומת ב-lashon_verified);
#                ברקאי – תמיד ג,ב (אומת); הלבנה שנדמתה לשחר – יומא כח,א ("פעם אחת עלה מאור הלבנה" – אומת, לילה כח).
#   soundMap   – לכל תחנה: הקולות מ-data/sound_events.json (תווית, סוג, מקור, "אומת"/"לא אומת"/"עיצוב קול", "נשמע עד יריחו"),
#                עם זמני הסרט מ-data/sound_map_cues.json. בשחיטה ובזריקה – "שקט" בלבד (החלטת מיכאל: אין דם).
# שימוש כספרייה: build_clock(timeline, avoda_path, lashon) ו-build_sound(events, cues, avoda_path, lashon). נקרא מ-tools/build_tour_data.py.
# בדיקה: python3 -I tools/test_tour_clock_sound.py
import re

NIGHT_SRC = ['תמיד א,ד', 'תמיד א,ב', 'יומא א,ח']
BARKAI_SRC = ['תמיד ג,ב', 'יומא כח,א']
DAY_SRC = ['תמיד ג,ב', 'תמיד ג,ז']
PHASES = {
    'laila': dict(label='לילה – לאור המערכה', icon='☾', src=NIGHT_SRC,
                  why='לפני ברקאי עובדים בלילה: התורם נכנס "ולא נר בידו, אלא מהלך לאור המערכה", והכתות הולכות באבוקות.'),
    'barkai': dict(label='ברקאי – האיר פני כל המזרח', icon='◐', src=BARKAI_SRC,
                   why='הצופה עולה לגג ואומר "ברקאי"; עד אז אין שוחטים את התמיד. פעם אחת דימו את אור הלבנה לשחר (יומא כח,א).'),
    'boker': dict(label='בוקר', icon='☀', src=DAY_SRC,
                  why='מברקאי ואילך – אור היום: מוציאים את הטלה, פותחים את השער הגדול, ושוחטים אחרי קול השער.'),
}
SILENT_KEYS = ('shechita', 'zrika')       # אין דם: שקט בלבד
JERICHO_MUST = ('shaar_heichal', 'magrefa', 'shir')  # תמיד ג,ח – לכל הפחות אלה
BLOOD = re.compile(r'(?<![א-ת])(דם|דמו|הדם|מזרק|מזרקים)(?![א-ת])')  # מילה שלמה – לא "אדם"


def phase_of(st):
    """לפי הדקות מעלות השחר: תחנה שמסתיימת לפני 0 – לילה; ברקאי (רגע 0) – ברקאי; השאר – בוקר."""
    if st['key'] == 'barkai': return 'barkai'
    return 'laila' if st['end_min'] < 0 or (st['start_min'] < 0 and st['end_min'] <= 0) else 'boker'


def when(a, b):
    f = lambda m: str(abs(int(round(m))))
    if a == 0 and b == 0: return 'עם עלות השחר'
    if b <= 0: return '≈ ' + f(a) + ('–' + f(b) if b != a else '') + ' דק׳ לפני עלות השחר'
    if a >= 0: return '≈ ' + f(a) + '–' + f(b) + ' דק׳ אחרי עלות השחר'
    return '≈ ' + f(a) + ' דק׳ לפני עד ' + f(b) + ' דק׳ אחרי עלות השחר'


def lash(lv, ref, key='quote'):
    q = lv.get(ref) or {}
    return dict(ref=ref, quote=q.get(key), url=q.get('url')) if q.get(key) else None


def build_clock(tl, ap, lv):
    keys = [s['key'] for s in ap['stations']]
    assert [s['key'] for s in tl['stations']] == keys, 'avoda_timeline and avoda_path differ'
    out = []
    for s in tl['stations']:
        ph = phase_of(s)
        out.append(dict(n=s['n'], key=s['key'], phase=ph, a=s['start_min'], b=s['end_min'], when=when(s['start_min'], s['end_min']),
                        dark=1 if ph == 'laila' else (0.55 if ph == 'barkai' else 0), basis=s.get('basis', '')))
    # בדיקות: הסדר – לילה לפני ברקאי, בוקר אחריו; ברקאי אחד; אין תחנת לילה אחרי ברקאי
    seq = [o['phase'] for o in out]
    bi = seq.index('barkai')
    assert seq.count('barkai') == 1 and all(p == 'laila' for p in seq[:bi]) and all(p == 'boker' for p in seq[bi + 1:]), seq
    quotes = [x for x in (lash(lv, 'תמיד א,ד', 'quote3'), lash(lv, 'תמיד ג,ב')) if x]
    return dict(title='שעון העבודה', estimate='משוער – לא הלכה', units=tl['units'], lashon=tl['lashon'],
                phases=PHASES, quotes=quotes, stations=out,
                note='הדקות – הערכת מודל לסרט ולסיור (data/avoda_timeline.json), לא הלכה. התאורה בסיור כהה בתחנות שלפני ברקאי.')


def wording(e, lv):
    if e.get('kind') == 'שקט' and e.get('design'): return None   # שקט מהחלטה (אין דם) – בלי תג
    if e.get('design'): return 'עיצוב קול'                      # עיצוב קול – גם כשהמקום מן המשנה (המקור – בשורת המקור)
    w = e.get('wording')
    if w == 'אומת' and e.get('lashon_ref') and e['lashon_ref'] not in lv and not e.get('design'): return 'לא אומת'
    return w or ('עיצוב קול' if e.get('design') else 'לא אומת')


def clean(t):
    """הערה לקורא: בלי מספרי משימות פנימיים (T-xxx) ובלי פרטי מיקס (dB, ש')."""
    if not t: return None
    t = re.sub(r"\s*[–(;,]?\s*(לבירור|צריך פער של [\d.]+ ש'?)?\s*\(?T-\d+\)?", '', t)
    t = re.sub(r'[;,]?\s*[^;.]*dB[^;.]*', '', t)
    return t.strip(' ;,–') or None


def build_sound(se, cues, ap, lv):
    C = {c['id']: c for c in cues.get('cues', [])}
    keys = {s['key']: s for s in ap['stations']}
    by = {}
    for e in se['events']:
        assert e['station'] in keys, ('sound event at unknown station', e['id'], e['station'])
        txt = e['label'] + ' ' + (e.get('source') or '') + ' ' + (e.get('note') or '')
        silent = e['station'] in SILENT_KEYS
        if silent:
            assert e.get('kind') == 'שקט' and not e.get('level'), ('no sound but silence at', e['station'], e['id'])
        assert not BLOOD.search(e['label']), ('blood in a sound label', e['id'])
        c = C.get(e['id']) or C.get(e['id'] + '#1') or {}
        ref = e.get('lashon_ref')
        q = lash(lv, ref) if ref and not e.get('design') else None
        by.setdefault(e['station'], []).append({k: v for k, v in dict(
            id=e['id'], kind=e.get('kind'), label=re.sub(r'\s*–\s*נשמע עד יריחו$', '', e['label']) if e.get('jericho') else e['label'], src=e.get('source'), w=wording(e, lv), design=bool(e.get('design')),
            jericho=bool(e.get('jericho')), jitem=e.get('jericho_item'), level=e.get('level', 0), instrument=e.get('instrument'),
            silent=(e.get('kind') == 'שקט'), t0=c.get('t0'), t1=c.get('t1'), pending=e.get('pending'),
            note=None if silent else clean(e.get('note') or e.get('timing_note')), quote=q).items() if v is not None and v is not False and v != ''})
    st = []
    for s in ap['stations']:
        ev = by.get(s['key'], [])
        assert ev, ('station without sound', s['key'])
        if s['key'] in SILENT_KEYS: assert all(x.get('silent') for x in ev), s['key']
        st.append(dict(n=s['n'], key=s['key'], silent=all(x.get('silent') for x in ev), events=ev))
    for k in JERICHO_MUST:
        assert any(x.get('jericho') for x in by.get(k, [])), ('jericho tag missing at', k)
    jl = se['jericho_list']
    return dict(title='מה שומעים כאן', day=se.get('day'), rules=se.get('rules_note'),
                jericho=dict(src=jl['source'], items=jl['items'], wording=clean(jl['wording'].replace(' ב-lashon_verified', '')), quote=lash(lv, 'תמיד ג,ח')),
                no_blood='בשחיטה ובזריקה – שקט בלבד, בלי קול ובלי תיאור (החלטת מיכאל).',
                stations=st, count=sum(len(x['events']) for x in st))
