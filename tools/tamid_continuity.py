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
#   O2 סדר המערכה של אביי (יומא לג,א – אומת): תגי abaye של התחנות המוצגות אינם יורדים
#   O3 סדר המשנה: מראה המקום הראשון במסכת תמיד של כל תחנה (פרק,משנה) אינו יורד
#   T1 רצף זמן: אין חור או חפיפה בין שורות (סבולת 0.05 ש')
#   T2 סוף הסרט ≥ סוף רמז הקול האחרון + 1 ש' (T-403)
#   T3 film_seconds של התכנית = סוף השורה האחרונה
#   T4 רמז קול של תחנה נופל בחלון התחנה (סבולת 0.5 ש') – לפי שעון הרמזים: data/animatic_t377_timeline.json
#      (suggested_timing אחרי retime, כמו sound_map_cues) אם קיים; אחרת – לפי חלונות התכנית
#   T5 שני השעונים: חלון התחנה בתכנית מול האנימטיק (סטייה מעל 1 ש' בתחילת תחנה – התכנית לא תוזמנה מחדש)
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

ABAYE = ['maaracha_gdola', 'maaracha_ketoret', 'gizrei_etzim', 'dishun_pnimi', 'hatava5', 'dam_tamid', 'hatava2',
         'ketoret', 'evarim', 'mincha', 'chavitin', 'nesachim']
TEXT_ONLY_OK = {'zrika'}          # החלטת מיכאל: טקסט בלבד
TOL_T, TOL_CUE = 0.05, 0.5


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


def build(root, timeline_rel='data/animatic_t377_timeline.json'):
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
        table.append({'n': n, 'key': key, 'title': st.get('title'), 'show': bool(st.get('show')), 'shown': shown,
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
        if cm:
            if last and cm < last[0]:
                flag('FAIL', 'O3', 'סדר המשנה הופר: %s (%s) אחרי %s (%s)' % (k, ref, last[1], last[2]))
            mo.append('%s:%s' % (k, ref))
            last = (cm, k, ref)
    # זמן
    for a, b in zip(rows, rows[1:]):
        d = (b.get('start') or 0) - (a.get('end') or 0)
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
    stray = sorted({c.get('station') for c in cues + events if c.get('station') and c.get('station') not in by_key})
    if stray:
        flag('WARN', 'A3', 'רמזי קול לתחנה שאינה ב-avoda_path: %s' % ', '.join(stray))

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
               'mishnah': mo}
    return {'tool': 'tamid_continuity (T-408)', 'generated': datetime.date.today().isoformat(),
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
         '| # | תחנה | מוצגת | תכנית | קול | קריינות | ערך | מקור | לא אומת | פערים |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for t in rep['stations']:
        snd = ('%d' % t['cues'] if t['cues'] else ('אירוע' if t['events'] else '—')) + (' (שקט)' if t['silence'] else '')
        L.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            t['n'], t['key'], 'כן' if t['shown'] else 'לא', t['plan_rows'] or '—', snd, t['narration'] or '—',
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
    ap.add_argument('--timeline', default='data/animatic_t377_timeline.json',
                    help="שעון הרמזים (זמני תחנות); '' – לפי חלונות התכנית")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    out = a.out or os.path.join(root, 'work', 'out')
    os.makedirs(out, exist_ok=True)
    rep = build(root, a.timeline)
    json.dump(rep, open(os.path.join(out, 'tamid_continuity.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    write_md(rep, os.path.join(out, 'tamid_continuity.md'))
    s = rep['summary']
    print('tamid_continuity: %s – %d/%d תחנות מוצגות שלמות, FAIL %d, WARN %d, לא אומת %d' % (
        s['status'], s['complete'], s['shown'], s['fail'], s['warn'], s['unverified_refs']))
    for i in rep['issues']:
        if i['severity'] != 'INFO':
            print('%-4s %-3s %s %s' % (i['severity'], i['code'], i['station'] or '', i['msg']))
    print('דוח:', os.path.join(out, 'tamid_continuity.md'))
    return 1 if s['fail'] else 0


if __name__ == '__main__':
    sys.exit(main())
