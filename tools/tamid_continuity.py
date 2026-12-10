#!/usr/bin/env python3
# tamid_continuity.py – T-408 (הממציא, סבב לילה יח, 9.12.2026): בודק רצף אחד ל"תמיד של שחר".
#
# לכל תחנה ב-data/avoda_path.json מצליב את חמשת החוטים של הסרט, ומדווח טבלת פערים אחת:
#   תכנית  – שורה ב-data/tamid_film_plan.json (rows[].station_key)
#   קול    – רמז ב-data/sound_map_cues.json (עם זמן) או אירוע ב-data/sound_events.json; kind "שקט" = שקט מוצהר
#   קריינות – משפט ב-data/narration_tamid_v1.json (כל אובייקט עם key/station_key ו-text; גם "barkai") או
#             ב-data/narration_film_final.json (משפט שמסומן station_key)
#   ערך    – entries/<entry>.json קיים; entry של avoda_path זהה ל-card.entry בתכנית
#   מקור   – src ב-avoda_path ו-card.refs בתכנית אינם ריקים; lashon_refs (T-406) – כמה מראי מקום טרם אומתו
# "תחנה מוצגת" = show=true ב-avoda_path, או שיש לה שורה בתכנית הסרט.
#
# בדיקות סדר (על שורות התכנית, לפי סדר הזמן):
#   O1 מספרי התחנות עולים (סדר avoda_path = תמיד א–ז)
#   O2 סדר המערכה של אביי (יומא לג,א – אומת): תגי abaye של התחנות המוצגות אינם יורדים – T-440: בהטבת חמש נרות כרמב"ם ו,ג
#      (דם התמיד ← חמש נרות), ו-O3 אינו בודק את hatava5 מול סדר המשניות (O3_RAMBAM; INFO)
#   O3 סדר המשנה: מראה המקום הראשון במסכת תמיד של כל תחנה (פרק,משנה) אינו יורד
#   T1 רצף זמן: אין חור או חפיפה בין שורות (סבולת 0.05 ש')
#   T2 סוף הסרט ≥ סוף רמז הקול האחרון + 1 ש' (T-403)
#   T3 film_seconds של התכנית = סוף השורה האחרונה
#   T4 רמז קול של תחנה נופל בחלון התחנה (סבולת 0.5 ש') – לפי שעון הרמזים: data/animatic_t377_timeline.json
#      (suggested_timing אחרי retime, כמו sound_map_cues) אם קיים; אחרת – לפי חלונות התכנית
#   O4 (T-1008, לילה מו) סדר קולות מן המקור: S11_shaar_gadol ← (≥1 ש') S11_tekiot_ptichat_shearim (יכין תמיד א,א; ג,ז; T-979) – FAIL אם הפוך
#   T5 שני השעונים: חלון התחנה בתכנית מול האנימטיק (סטייה מעל 1 ש' בתחילת תחנה – התכנית לא תוזמנה מחדש)
# T-426 (הממציא, לילה יט):
#   N2 זמני משפטי הקריינות (data/narration_schedule_tamid_v1.json, schedule[].start/end) נופלים בחלון התחנה
#      בשעון האנימטיק (סבולת 0.5 ש'); משפט שחורג – WARN לתחנה; הזריקה – טקסט בלבד, אין לה חלון (INFO)
#   V1 כתוביות הנגן (player/*.vtt): לכל תחנה מוצגת שיש לה קריינות – לפחות כתובית אחת (מזהה nNN-k, או טקסט
#      זהה למשפט הקריינות); V2 – זמן הכתובית מחוץ לחלון התחנה בשעון האנימטיק (הכתוביות לא תוזמנו מחדש)
#   V3 (T-439, הממציא, לילה כ) – תוכן ולא רק זמן: (א) טקסט כל כתובית nNN-k ב-player/narration_tamid_v1.he.vtt
#      זהה (אחרי נרמול רווחים ותגיות) למשפט k של תחנה NN ב-data/narration_tamid_v1.json; כתובית שאין לה משפט – WARN;
#      (ב) כל מקור שמסומן "lashon": "אומת" במשפט קריינות נשען על מראה מקום שב-data/lashon_verified.json
#      (lashon_audit.verified_key, כולל טווח ששני קצותיו אומתו) – אחרת הכתובית מציגה לשון שלא אומתה כאילו אומתה.
#   L1 lashon_refs --check: השדה lashon_refs בשלושת הקבצים מעודכן מול data/lashon_verified.json (WARN אם לא)
# שעון ברירת המחדל: data/animatic_t407_timeline.json (אנימטיק v2 מ-v51), ואם אינו קיים – animatic_t377.
#
# חומרה: FAIL – תחנה מוצגת בלי מקור, או סדר שגוי (O1–O3: טעות הלכתית בסדר העבודה). WARN – כל פער אחר.
#   תחנה שאינה מוצגת (show=false) – INFO בלבד; "זריקה" – טקסט בלבד (החלטת מיכאל: אין דם), אין לה שוט ואין קול.
# פלט: work/out/tamid_continuity.md, work/out/tamid_continuity.json. קוד יציאה 1 אם יש FAIL.
# שימוש: python3 -I tools/tamid_continuity.py [--root .] [--out work/out]
import os, re, sys, json, argparse, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import lashon_audit as la  # noqa: E402
import lashon_refs as lr   # noqa: E402

# T-440 (לילה כ): סדר הרמב"ם (תמידין ומוספין ו,ג – "ואחר שזורקין… מטיב… חמש הנרות"; כרבנן ביומא יד,ב–טו,א): דם התמיד ← חמש נרות.
# דעה אחרת – אבא שאול/אביי (יומא לג,א): חמש נרות ← דם התמיד. השם ABAYE נשמר לתאימות; data/decision_lamps_order.md
# T-465/T-478 (לילה כג): רמב"ם ו,ד – הקטורת ואחר כך הטבת שתי הנרות (אבא שאול/אביי ומשנה תמיד ו,א – דעה אחרת)
ABAYE = ['maaracha_gdola', 'maaracha_ketoret', 'gizrei_etzim', 'dishun_pnimi', 'dam_tamid', 'hatava5', 'ketoret',
         'hatava2', 'evarim', 'mincha', 'chavitin', 'nesachim']
O3_RAMBAM = {'hatava5': 'לפי רמב"ם תמידין ומוספין ו,ג – אחרי הזריקה (כרבנן ביומא יד,ב–טו,א); המשנה (תמיד ג,ט) כסדר אבא שאול/אביי (יומא לג,א)',
             'hatava2': 'לפי רמב"ם תמידין ומוספין ו,ד – אחרי הקטורת (כחכמים ביומא יד,ב); המשנה (תמיד ו,א) ואביי (יומא לג,א) – קודם לקטורת',
             'ketoret': 'לפי רמב"ם תמידין ומוספין ו,ד – קודם להטבת שתי הנרות; המשנה (תמיד ו,א–ג) ואביי (יומא לג,א) – אחריה',
             'birkat_kohanim': 'לפי רמב"ם תמידין ומוספין ו,ה – אחרי העלאת האברים (T-478); המשנה (תמיד ז,ב–ג) – הברכה קודם להקטרת האברים'}
TEXT_ONLY_OK = {'zrika'}          # החלטת מיכאל: טקסט בלבד
TOL_T, TOL_CUE = 0.05, 0.5
TOL_NARR = 0.5
TIMELINES = ['data/animatic_t407_timeline.json', 'data/animatic_t377_timeline.json']
SCHEDULE = 'data/narration_schedule_tamid_v1.json'
# O4 (T-1008): זוגות רמזים שסדרם מן המקור – (קודם, אחריו, פער מינימלי בשניות, מקור)
CUE_ORDER = [('S11_shaar_gadol', 'S11_tekiot_ptichat_shearim', 1.0, 'יכין תמיד א,א; ג,ז; data/decision_t979.md')]


def default_timeline(root):
    for rel in TIMELINES:
        if os.path.exists(os.path.join(root, rel)):
            return rel
    return TIMELINES[0]


def _ts(t):
    h, m, sec = t.split(':') if t.count(':') == 2 else ('0',) + tuple(t.split(':'))
    return int(h) * 3600 + int(m) * 60 + float(sec)


def parse_vtt(text):
    """[{id, t0, t1, text}] מתוך קובץ WebVTT (מזהה רשות; טקסט רב-שורתי מחובר ברווח)."""
    out = []
    for block in re.split(r'\n\s*\n', text.replace('\r', '')):
        lines = [l for l in block.strip().split('\n') if l.strip()]
        i = next((k for k, l in enumerate(lines) if '-->' in l), None)
        if i is None:
            continue
        m = re.match(r'\s*([\d:.]+)\s*-->\s*([\d:.]+)', lines[i])
        if not m:
            continue
        out.append({'id': lines[i - 1].strip() if i else None, 't0': _ts(m.group(1)), 't1': _ts(m.group(2)),
                    'text': ' '.join(lines[i + 1:]).strip()})
    return out


def load_vtts(root):
    d = os.path.join(root, 'player')
    out = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.endswith('.vtt'):
                try:
                    for c in parse_vtt(open(os.path.join(d, f), encoding='utf-8').read()):
                        c['file'] = 'player/' + f
                        out.append(c)
                except Exception:
                    pass
    return out


def _norm_txt(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t or '')).strip()


def load(root, rel):
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        return None
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return None


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def narration_by_key(*docs):
    out = {}
    for name, d in docs:
        if not d:
            continue
        for o in walk(d):
            k = o.get('station_key') or (o.get('key') if isinstance(o.get('key'), str) else None)
            if k and isinstance(o.get('text'), str) and o['text'].strip():
                out.setdefault(k, []).append({'file': name, 'text': o['text'], 'sentence': o.get('sentence')})
    return out


def first_tamid(refs):
    """(פרק, משנה) של מראה המקום הראשון במסכת תמיד ברשימת מקורות."""
    for r in lr.refs_of(refs):
        m = re.match(r'^תמיד ([א-ת]{1,2}),([א-ת]{1,2})', r)
        if m:
            return (la.gem(m.group(1)), la.gem(m.group(2))), r
    return None, None


NARR_VTT = 'player/narration_tamid_v1.he.vtt'
NARR_JSON = 'data/narration_tamid_v1.json'


def narration_sentences(doc):
    """{(תחנה, משפט): {text, key, sources}} מכל אובייקט ב-narration_tamid_v1.json שיש בו station, sentence, text."""
    out = {}
    for o in walk(doc or {}):
        if isinstance(o.get('station'), int) and isinstance(o.get('sentence'), int) and isinstance(o.get('text'), str):
            out.setdefault((o['station'], o['sentence']), {'text': o['text'], 'key': o.get('key'), 'sources': o.get('sources') or []})
    return out


def v3_check(root, vtts, ver):
    """T-439: כתובית = משפט הקריינות; "אומת" = מראה מקום ב-lashon_verified."""
    sent = narration_sentences(load(root, NARR_JSON))
    res = {'issues': [], 'mismatch': 0, 'orphan': 0, 'claimed': 0, 'checked': 0}
    for c in vtts:
        if c.get('file') != NARR_VTT:
            continue
        m = re.match(r'^n0*(\d+)-(\d+)$', c.get('id') or '')
        if not m:
            continue
        res['checked'] += 1
        k = (int(m.group(1)), int(m.group(2)))
        x = sent.get(k)
        if not x:
            res['orphan'] += 1
            res['issues'].append({'n': k[0], 'msg': 'כתובית %s בלי משפט קריינות מתאים ב-%s' % (c['id'], NARR_JSON)})
        elif _norm_txt(c['text']) != _norm_txt(x['text']):
            res['mismatch'] += 1
            a, b = _norm_txt(c['text']), _norm_txt(x['text'])
            i = next((j for j in range(min(len(a), len(b))) if a[j] != b[j]), min(len(a), len(b)))
            res['issues'].append({'n': k[0], 'key': x['key'], 'msg': 'כתובית %s שונה ממשפט הקריינות (מתו %d): "…%s…" ≠ "…%s…"' % (
                c['id'], i, a[max(0, i - 12):i + 18], b[max(0, i - 12):i + 18])})
    for (n, k), x in sorted(sent.items()):
        for src in x['sources']:
            if not isinstance(src, dict) or src.get('lashon') != 'אומת':
                continue
            refs = lr.refs_of([src.get('ref') or '']) or [src.get('ref')]
            bad = [r for r in refs if not la.verified_key(r, ver)]
            if bad:
                res['claimed'] += 1
                res['issues'].append({'n': n, 'key': x['key'], 'msg': 'משפט %d-%d מסמן "אומת" על %s – אין לו מראה מקום ב-lashon_verified.json' % (
                    n, k, ', '.join(str(b) for b in bad))})
    return res


def build(root, timeline_rel=None, lashon_check=True):
    if timeline_rel is None:
        timeline_rel = default_timeline(root)
    path = load(root, 'data/avoda_path.json') or {}
    plan = load(root, 'data/tamid_film_plan.json') or {}
    cues_d = load(root, 'data/sound_map_cues.json') or {}
    ev_d = load(root, 'data/sound_events.json') or {}
    narr = narration_by_key(('data/narration_tamid_v1.json', load(root, 'data/narration_tamid_v1.json')),
                            ('data/narration_film_final.json', load(root, 'data/narration_film_final.json')))
    ver, _ = la.load_verified(os.path.join(root, 'data', 'lashon_verified.json'))
    stations = path.get('stations') or []
    rows = sorted(plan.get('rows') or [], key=lambda r: (r.get('start') or 0))
    tl = load(root, timeline_rel) if timeline_rel else None
    clock = {s.get('key'): (s.get('film_start'), s.get('film_end')) for s in ((tl or {}).get('stations') or [])
             if isinstance(s.get('film_start'), (int, float))}
    cues = cues_d.get('cues') or []
    events = ev_d.get('events') or []
    sched = [x for x in ((load(root, SCHEDULE) or {}).get('schedule') or []) if isinstance(x, dict)]
    vtts = load_vtts(root)
    narr_text_station = {_norm_txt(x.get('text')): x.get('key') for x in sched if x.get('text')}

    issues = []

    def flag(sev, code, msg, key=None, n=None):
        issues.append({'severity': sev, 'code': code, 'station': key, 'n': n, 'msg': msg})

    table = []
    drift = []
    for st in stations:
        key, n = st.get('key'), st.get('n')
        srows = [r for r in rows if r.get('station_key') == key]
        shown = bool(st.get('show')) or bool(srows)
        scues = [c for c in cues if c.get('station') == key]
        sev_ = [e for e in events if e.get('station') == key]
        silence = any((x.get('kind') == 'שקט') for x in scues + sev_)
        nar = narr.get(key, [])
        entry = st.get('entry')
        entry_ok = bool(entry) and os.path.exists(os.path.join(root, 'entries', '%s.json' % entry))
        plan_entries = sorted({(r.get('card') or {}).get('entry') or '' for r in srows})
        src = st.get('src') or []
        plan_refs = [x for r in srows for x in ((r.get('card') or {}).get('refs') or [])]
        unv = lr.unverified(src + plan_refs, ver)
        win = (min(r['start'] for r in srows), max(r['end'] for r in srows)) if srows else None
        gaps = []
        sevmode = 'WARN' if shown else 'INFO'
        if shown and key in TEXT_ONLY_OK:
            flag('FAIL', 'S0', 'תחנה שהוחלט שתהיה טקסט בלבד (אין דם) מופיעה בתכנית הסרט', key, n)
            gaps.append('טקסט בלבד – מופיעה בסרט')
        if not src:
            flag('FAIL' if shown else 'INFO', 'S1', 'אין מקור (src) בתחנה', key, n); gaps.append('אין מקור')
        if srows and not plan_refs:
            flag('FAIL', 'S1', 'שורות התכנית בלי card.refs', key, n); gaps.append('תכנית בלי מקור')
        if key not in TEXT_ONLY_OK:
            if st.get('show') and not srows:
                flag('WARN', 'P1', 'תחנה מוצגת בלי שורה בתכנית הסרט', key, n); gaps.append('אין שורה בתכנית')
            if not st.get('show') and not srows:
                flag('INFO', 'P0', 'אינה מוצגת (show=false) ואין לה שורה בתכנית', key, n); gaps.append('לא מוצגת')
            if not st.get('show') and srows:
                flag('WARN', 'P2', 'יש שורה בתכנית אבל show=false ב-avoda_path', key, n); gaps.append('show=false מול התכנית')
            if not scues and not sev_:
                flag(sevmode, 'A1', 'אין רמז קול ואין שקט מוצהר', key, n); gaps.append('אין קול')
            elif sev_ and not scues and shown:
                flag('WARN', 'A2', 'אירוע קול בלי זמן ב-sound_map_cues', key, n); gaps.append('קול בלי זמן')
            if not nar:
                flag(sevmode, 'N1', 'אין שורת קריינות', key, n); gaps.append('אין קריינות')
            if not entry:
                flag(sevmode, 'E1', 'אין ערך (entry ריק)', key, n); gaps.append('אין ערך')
            elif not entry_ok:
                flag(sevmode, 'E2', 'הערך entries/%s.json אינו קיים' % entry, key, n); gaps.append('ערך חסר בקובץ')
            if srows and plan_entries != [entry or '']:
                flag('WARN', 'E3', 'entry בתכנית (%s) ≠ avoda_path (%s)' % (','.join(plan_entries) or '—', entry or '—'), key, n)
                gaps.append('entry שונה בתכנית')
            cwin = clock.get(key) or win
            if win and clock.get(key) and max(abs(win[0] - clock[key][0]), abs(win[1] - clock[key][1])) > 1.0:
                drift.append((key, win, clock[key]))
                gaps.append('תכנית %.1f–%.1f ≠ קול %.1f–%.1f' % (win + clock[key]))
            if shown and clock and srows and key not in clock:
                flag('WARN', 'T5', 'אין לתחנה זמן בשעון האנימטיק (%s)' % timeline_rel, key, n); gaps.append('אין בשעון האנימטיק')
            if cwin:
                win = cwin
                for c in scues:
                    t0, t1 = c.get('t0'), c.get('t1')
                    if isinstance(t0, (int, float)) and (t0 < win[0] - TOL_CUE or t0 > win[1] + TOL_CUE):
                        flag('WARN', 'T4', 'רמז %s (%.2f) מחוץ לחלון התחנה %.2f–%.2f' % (c.get('id'), t0, win[0], win[1]), key, n)
                        gaps.append('רמז מחוץ לחלון')
        # N2 / V1 / V2 (T-426)
        ssched = [x for x in sched if x.get('key') == key]
        n2 = []
        if ssched and key in TEXT_ONLY_OK:
            flag('INFO', 'N2', 'קריינות בלי חלון בסרט – טקסט בלבד (אין דם)', key, n)
        elif ssched and key in clock and shown:
            c0, c1 = clock[key]
            for x in ssched:
                a0, a1 = x.get('start'), x.get('end')
                if isinstance(a0, (int, float)) and isinstance(a1, (int, float)) and (
                        a0 < c0 - TOL_NARR or a1 > c1 + TOL_NARR):
                    n2.append('%s %.2f–%.2f' % (x.get('sentence'), a0, a1))
            if n2:
                flag('WARN', 'N2', 'משפטי קריינות מחוץ לחלון התחנה %.2f–%.2f בשעון האנימטיק: %s' % (c0, c1, '; '.join(n2)), key, n)
                gaps.append('קריינות מחוץ לחלון (%d)' % len(n2))
        elif sched and shown and nar and not ssched and key not in TEXT_ONLY_OK:
            flag('WARN', 'N2', 'יש קריינות אבל אין לה זמן ב-%s' % SCHEDULE, key, n); gaps.append('קריינות בלי זמן')
        svtt = [c for c in vtts if (c.get('id') and isinstance(n, int) and re.match(r'^n0*%d-\d+$' % n, c['id']))
                or (not (c.get('id') and re.match(r'^n\d+-\d+$', c['id'])) and narr_text_station.get(_norm_txt(c['text'])) == key)]
        v2 = []
        if vtts and shown and key not in TEXT_ONLY_OK and (nar or ssched):
            if not svtt:
                flag('WARN', 'V1', 'אין כתובית בנגן (player/*.vtt) לתחנה שיש לה קריינות', key, n); gaps.append('אין כתובית')
            elif key in clock:
                c0, c1 = clock[key]
                v2 = ['%s %.2f' % (c['id'] or '?', c['t0']) for c in svtt if c['t0'] < c0 - TOL_NARR or c['t1'] > c1 + TOL_NARR]
                if v2:
                    flag('WARN', 'V2', 'כתוביות מחוץ לחלון התחנה %.2f–%.2f (לא תוזמנו לשעון האנימטיק): %s' % (c0, c1, ', '.join(v2)), key, n)
                    gaps.append('כתובית מחוץ לחלון (%d)' % len(v2))
        table.append({'n': n, 'key': key, 'sched': len(ssched), 'narr_out': len(n2), 'vtt': len(svtt), 'vtt_out': len(v2), 'title': st.get('title'), 'show': bool(st.get('show')), 'shown': shown,
                      'plan_rows': len(srows), 'window': win, 'cues': len(scues), 'events': len(sev_), 'silence': silence,
                      'narration': len(nar), 'entry': entry, 'entry_ok': entry_ok, 'src': len(src),
                      'unverified': unv, 'gaps': gaps})

    if drift:
        mx = max(drift, key=lambda d: abs(d[1][1] - d[2][1]))
        flag('WARN', 'T5', '%d תחנות: חלונות tamid_film_plan אינם על שעון האנימטיק והקול (%s) – הסטייה הגדולה %.2f ש\' '
             'ב-%s; התכנית לא תוזמנה מחדש אחרי retime' % (len(drift), timeline_rel, abs(mx[1][1] - mx[2][1]), mx[0]))
    # סדר
    by_key = {s.get('key'): s for s in stations}
    seq = []
    for r in rows:
        k = r.get('station_key')
        if not seq or seq[-1] != k:
            seq.append(k)
    ns = [by_key.get(k, {}).get('n') for k in seq]
    bad = [(a, b) for a, b in zip(seq, seq[1:]) if (by_key.get(a, {}).get('n') or 0) > (by_key.get(b, {}).get('n') or 0)]
    if bad or len(seq) != len(set(seq)):
        flag('FAIL', 'O1', 'סדר התחנות בתכנית אינו עולה: %s' % ('; '.join('%s→%s' % x for x in bad) or 'תחנה חוזרת'))
    unknown = [k for k in seq if k not in by_key]
    if unknown:
        flag('WARN', 'O1', 'שורות בתכנית לתחנה שאינה ב-avoda_path: %s' % ', '.join(unknown))
    tags = [t for k in seq for t in (by_key.get(k, {}).get('abaye') or []) if t in ABAYE]
    idx = [ABAYE.index(t) for t in tags]
    abaye_ok = all(a <= b for a, b in zip(idx, idx[1:]))
    if not abaye_ok:
        flag('FAIL', 'O2', 'סדר אביי (יומא לג,א) הופר: %s' % ' ← '.join(tags))
    mo, last = [], None
    for k in seq:
        st = by_key.get(k, {})
        cm, ref = first_tamid((st.get('src') or []))
        if k in O3_RAMBAM:   # T-440: הרמב"ם מכריע נגד סדר המשנה (אבא שאול) – לא נבדק מול סדר המשניות, INFO
            flag('INFO', 'O3', 'סדר המשנה: %s (%s) – %s' % (k, ref, O3_RAMBAM[k]), k, st.get('n'))
            continue
        if cm:
            if last and cm < last[0]:
                flag('FAIL', 'O3', 'סדר המשנה הופר: %s (%s) אחרי %s (%s)' % (k, ref, last[1], last[2]))
            mo.append('%s:%s' % (k, ref))
            last = (cm, k, ref)
    # זמן
    for a, b in zip(rows, rows[1:]):
        d = (b.get('start') or 0) - (a.get('end') or 0)
        card = next((o for o in plan.get('overlays') or [] if o.get('card') and abs((o.get('at') or 0) - (a.get('end') or 0)) <= TOL_T
                     and abs((o.get('at') or 0) + (o.get('dur') or 0) - (b.get('start') or 0)) <= TOL_T), None)
        if d > TOL_T and card:   # T-447 (לילה כא): חלון של כרטיס טקסט (הזריקה) – לא חור
            flag('INFO', 'T1', 'כרטיס טקסט %.2f ש\' בין %s ל-%s: %s' % (d, a.get('shot'), b.get('shot'), card.get('card_text') or card.get('text')),
                 card.get('station_key'), card.get('station_n'))
            continue
        if abs(d) > TOL_T:
            flag('WARN', 'T1', '%s %.2f ש\' בין %s ל-%s' % ('חור' if d > 0 else 'חפיפה', abs(d), a.get('shot'), b.get('shot')),
                 b.get('station_key'), b.get('station_n'))
    film_end = rows[-1]['end'] if rows else 0
    if clock and isinstance((tl or {}).get('film_seconds'), (int, float)):
        film_end_clock = tl['film_seconds']
    else:
        film_end_clock = None
    tcues = [c for c in cues if isinstance(c.get('t1'), (int, float))]
    last_cue = max(tcues, key=lambda c: c['t1']) if tcues else None
    if last_cue and film_end < last_cue['t1'] + 1.0:
        flag('WARN', 'T2', 'תכנית הסרט נגמרת ב-%.2f, רמז הקול האחרון (%s) נגמר ב-%.2f – צריך ≥ %.2f' % (
            film_end, last_cue.get('id'), last_cue['t1'], last_cue['t1'] + 1.0), last_cue.get('station'))
    if last_cue and film_end_clock is not None and film_end_clock < last_cue['t1'] + 1.0:
        flag('WARN', 'T2', 'האנימטיק נגמר ב-%.2f, לפני סוף רמז הקול האחרון + 1 (%.2f)' % (film_end_clock, last_cue['t1'] + 1.0),
             last_cue.get('station'))
    fs = plan.get('film_seconds')
    if isinstance(fs, (int, float)) and rows and abs(fs - film_end) > 0.1:
        flag('WARN', 'T3', 'film_seconds %.2f ≠ סוף השורה האחרונה %.2f' % (fs, film_end))
    # O4 (T-1008, סוכן ג, לילה מו): סדר קולות שיש לו מקור – קול השער הגדול של ההיכל קודם לתקיעות לפתיחת שערי העזרה,
    # ובפער ≥ 1 ש' (יכין תמיד א,א: "שלא היו פותחין שום שער, עד בששומעין שנפתח שער הגדול"; ג,ז; data/decision_t979.md).
    by_id = {c.get('id'): c for c in tcues}
    for a_id, b_id, gap, src in CUE_ORDER:
        a, b = by_id.get(a_id), by_id.get(b_id)
        if not a or not b or not isinstance(a.get('t0'), (int, float)) or not isinstance(b.get('t0'), (int, float)):
            continue
        if b['t0'] < a['t1'] + gap - 0.005:
            flag('FAIL', 'O4', 'סדר קולות: %s (%.2f) חייב לבוא ≥ %.1f ש\' אחרי סוף %s (%.2f) – %s' % (
                b_id, b['t0'], gap, a_id, a['t1'], src), b.get('station'))
    stray = sorted({c.get('station') for c in cues + events if c.get('station') and c.get('station') not in by_key})
    if stray:
        flag('WARN', 'A3', 'רמזי קול לתחנה שאינה ב-avoda_path: %s' % ', '.join(stray))

    # L1 (T-426): lashon_refs --check
    lashon = None
    if lashon_check:
        try:
            lrep, stale = lr.apply(root, check=True)
            lashon = {'stale': stale, 'files': [{k: r.get(k) for k in ('file', 'items', 'unverified_refs', 'changed', 'missing')
                                                 if r.get(k) is not None} for r in lrep]}
            if stale:
                flag('WARN', 'L1', 'lashon_refs אינו מעודכן (%d שינויים ממתינים) – להריץ python3 -I tools/lashon_refs.py' % stale)
        except Exception as e:  # הבודק אינו נופל על קובץ פגום
            lashon = {'error': str(e)}
            flag('WARN', 'L1', 'lashon_refs --check נכשל: %s' % e)
    # V3 (T-439)
    v3 = v3_check(root, vtts, ver)
    for x in v3['issues']:
        flag('WARN', 'V3', x['msg'], x.get('key'), x.get('n'))
    n2_total = sum(t['narr_out'] for t in table)
    v2_total = sum(t['vtt_out'] for t in table)

    nf = sum(i['severity'] == 'FAIL' for i in issues)
    nw = sum(i['severity'] == 'WARN' for i in issues)
    shown = [t for t in table if t['shown']]
    summary = {'stations': len(table), 'shown': len(shown), 'plan_rows': len(rows), 'film_end': film_end,
               'clock': timeline_rel if clock else 'tamid_film_plan', 'film_end_clock': film_end_clock,
               'complete': sum(1 for t in shown if t['plan_rows'] and (t['cues'] or t['events']) and t['narration']
                               and t['entry_ok'] and t['src']),
               'unverified_refs': sum(len(t['unverified']) for t in shown), 'fail': nf, 'warn': nw,
               'status': 'FAIL' if nf else ('WARN' if nw else 'PASS'),
               'order': ' ← '.join('%s' % n for n in ns), 'abaye': ' ← '.join(tags), 'abaye_ok': abaye_ok,
               'mishnah': mo, 'narration_out_of_window': n2_total, 'narration_scheduled': len(sched),
               'vtt_cues': len(vtts), 'vtt_out_of_window': v2_total, 'lashon_refs': lashon,
               'vtt_text_mismatch': v3['mismatch'], 'vtt_orphan': v3['orphan'], 'narration_claimed_unverified': v3['claimed'],
               'vtt_checked': v3['checked']}
    return {'tool': 'tamid_continuity (T-408, T-426)', 'generated': datetime.date.today().isoformat(),
            'summary': summary, 'stations': table, 'issues': issues}


def write_md(rep, p):
    s = rep['summary']
    L = ['# רצף "תמיד של שחר" – tamid_continuity (T-408)', '',
         '%s · %s: %d תחנות, %d מוצגות, %d שלמות (תכנית+קול+קריינות+ערך+מקור); %d שורות בתכנית, סוף %.2f ש\'; '
         'FAIL %d, WARN %d; מראי מקום לא מאומתים בתחנות המוצגות: %d' % (
             rep['generated'], s['status'], s['stations'], s['shown'], s['complete'], s['plan_rows'], s['film_end'],
             s['fail'], s['warn'], s['unverified_refs']), '',
         'סדר התחנות בסרט: %s' % s['order'], '',
         'שעון הקול: %s%s' % (s['clock'], (' (סוף %.2f ש\')' % s['film_end_clock']) if s.get('film_end_clock') else ''), '',
         'סדר אביי (יומא לג,א): %s – %s' % (s['abaye'], 'תקין' if s['abaye_ok'] else 'שגוי'), '',
         'קריינות (N2): %d משפטים מתוזמנים, %d מחוץ לחלון התחנה בשעון האנימטיק · כתוביות הנגן (V1/V2): %d כתוביות, %d מחוץ לחלון'
         % (s['narration_scheduled'], s['narration_out_of_window'], s['vtt_cues'], s['vtt_out_of_window']), '',
         'תוכן הכתוביות (V3): %d כתוביות נבדקו מול המשפט – %d שונות, %d בלי משפט; %d מקורות מסומנים "אומת" בלי מראה מקום ב-lashon_verified'
         % (s['vtt_checked'], s['vtt_text_mismatch'], s['vtt_orphan'], s['narration_claimed_unverified']), '',
         'lashon_refs (L1): %s' % (('מעודכן' if not s['lashon_refs'].get('stale') else '%d שינויים ממתינים' % s['lashon_refs']['stale'])
                                   + ' – ' + '; '.join('%s: %s לא מאומתים' % (f['file'], f.get('unverified_refs', '?'))
                                                       for f in s['lashon_refs'].get('files', []))
                                   if s.get('lashon_refs') and 'error' not in s['lashon_refs'] else 'לא נבדק'), '',
         '| # | תחנה | מוצגת | תכנית | קול | קריינות | כתוביות | ערך | מקור | לא אומת | פערים |',
         '|---|---|---|---|---|---|---|---|---|---|---|']
    for t in rep['stations']:
        snd = ('%d' % t['cues'] if t['cues'] else ('אירוע' if t['events'] else '—')) + (' (שקט)' if t['silence'] else '')
        L.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            t['n'], t['key'], 'כן' if t['shown'] else 'לא', t['plan_rows'] or '—', snd, t['narration'] or '—', t['vtt'] or '—',
            (t['entry'] or '—') + ('' if t['entry_ok'] or not t['entry'] else ' (חסר)'), t['src'] or '—',
            ', '.join(t['unverified']) or '—', '; '.join(t['gaps']) or '✓'))
    L += ['', '## פערים', '']
    for i in rep['issues']:
        if i['severity'] != 'INFO':
            L.append('- **%s %s** %s%s' % (i['severity'], i['code'],
                                            ('[%s %s] ' % (i['n'] or '', i['station'])) if i['station'] else '', i['msg']))
    L += ['', 'INFO: ' + '; '.join('%s %s' % (i['station'], i['msg']) for i in rep['issues'] if i['severity'] == 'INFO')]
    open(p, 'w', encoding='utf-8').write('\n'.join(L) + '\n')


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--out', default=None)
    ap.add_argument('--timeline', default=None,
                    help="שעון הרמזים (זמני תחנות); ברירת מחדל animatic_t407 (או t377); '' – לפי חלונות התכנית")
    ap.add_argument('--no-lashon', action='store_true', help='בלי L1 (lashon_refs --check)')
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    out = a.out or os.path.join(root, 'work', 'out')
    os.makedirs(out, exist_ok=True)
    rep = build(root, a.timeline, lashon_check=not a.no_lashon)
    json.dump(rep, open(os.path.join(out, 'tamid_continuity.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    write_md(rep, os.path.join(out, 'tamid_continuity.md'))
    s = rep['summary']
    print('tamid_continuity: %s – %d/%d תחנות מוצגות שלמות, FAIL %d, WARN %d, לא אומת %d; שעון %s; '
          'קריינות מחוץ לחלון %d, כתוביות מחוץ לחלון %d; V3 כתובית≠משפט %d, "אומת" בלי מקור %d' % (
        s['status'], s['complete'], s['shown'], s['fail'], s['warn'], s['unverified_refs'], s['clock'],
        s['narration_out_of_window'], s['vtt_out_of_window'], s['vtt_text_mismatch'] + s['vtt_orphan'],
        s['narration_claimed_unverified']))
    for i in rep['issues']:
        if i['severity'] != 'INFO':
            print('%-4s %-3s %s %s' % (i['severity'], i['code'], i['station'] or '', i['msg']))
    print('דוח:', os.path.join(out, 'tamid_continuity.md'))
    return 1 if s['fail'] else 0


if __name__ == '__main__':
    sys.exit(main())
