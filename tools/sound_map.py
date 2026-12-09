#!/usr/bin/env python3
# sound_map.py – "מפת הקול": מה נשמע בכל תחנה של תמיד של שחר, בזמני הסרט (הממציא, סבב לילה יד, 9.12.2026).
#
# קורא את data/sound_events.json (אירועי קול, כל אחד עם מקור או סימון "עיצוב") ואת לוח הקריינות
# data/narration_schedule_tamid_v1.json (suggested_timing.schedule_after_retime), ומחשב לכל אירוע זמן מוחלט בסרט.
# פלט: report.json (בדיקות), cues.json (רשימת רמזים למיקס: זמן, משך, עוצמה, תווית, מקור), sound_map.svg/png (ציר זמן 1920×1080).
#
# בדיקות (FAIL רק על טעות הלכתית או ייחוס שגוי; עיצוב – WARN/INFO):
#   S1  לכל אירוע מקור, או design=true (עיצוב בלי טענה).
#   S2  wording "אומת" רק כש-lashon_ref רשום ב-data/lashon_verified.json; אחרת חייב "לא אומת" – FAIL.
#   S3  סדר המשנה (order ברשימה): שער הגדול לפני השחיטה (תמיד ג,ז – אומת); המגריפה לפני השיר וברכת כהנים (תמיד ה,ו);
#       חצוצרות ← סודרין ← צלצל ← שיר ← תקיעה לכל פרק (תמיד ז,ג) – FAIL אם הסדר הפוך.
#   S4  אין שיר וכלי שיר לפני הניסוך: הצלצל והשיר רק בתחנת הנסכים ואחריה (תמיד ז,ג; "אין אומרים שירה אלא על היין" – ברכות לה,א, לא אומת) – FAIL.
#       החצוצרות ("שלש לפתיחת שערים" – סוכה ה,ה) מותרות קודם.
#   S5  יום חול – בלי חליל (ערכין ב,ג – אומת, ברטנורא: שנים עשר יום בשנה) ובלי שופר (אין מקור לשופר בתמיד של חול) – FAIL / WARN.
#   S6  קול חזק (level 5 – "אין אדם שומע קול חברו") לא מתחת למשפט קריינות – WARN עם הצעה (הפער הקרוב).
#   S7  אירוע שמסומן jericho חייב להיות ברשימת תמיד ג,ח – FAIL.
#   S8  אין דם: בתחנות shechita/zrika – רק שקט/אווירה; אין "דם" בתוויות אלא בשלילה; אין אדום בשרטוט – FAIL.
#   S9  לכל תחנה בלוח הקריינות שכבת קול אחת לפחות – WARN.
#   S10 כל station של אירוע קיים בלוח – FAIL; אירוע בתוך חלון התחנה (±0.5 ש') – WARN.
#
# שימוש: python3 -I tools/sound_map.py [--events data/sound_events.json] [--schedule data/narration_schedule_tamid_v1.json] [--out work/sound_map] [--no-png]
# קוד יציאה 1 אם יש FAIL.
import os, sys, re, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

EVENTS = os.path.join(ROOT, 'data', 'sound_events.json')
SCHEDULE = os.path.join(ROOT, 'data', 'narration_schedule_tamid_v1.json')
LASHON = os.path.join(ROOT, 'data', 'lashon_verified.json')
VILNA = "'BAW Vilna', 'BA Vilna', 'FreeSerif', serif"
NO_SOUND_STATIONS = ('shechita', 'zrika')
SHIR_INSTR = ('שיר', 'צלצל', 'כינור', 'נבל')
LANES = [('קריינות', None), ('קריאות ודיבור', ('קריאה', 'דיבור')), ('כלי המקדש והשיר', ('כלי',)), ('קולות העבודה', ('קול עבודה',)),
         ('אווירה ושקט', ('אווירה', 'שקט'))]


def load(path): return json.load(open(path, encoding='utf-8'))


def schedule_rows(sched):
    st = sched.get('suggested_timing') or {}
    rows = st.get('schedule_after_retime') or sched.get('schedule') or []
    return rows


def stations_from(rows):
    """{key: dict(n, key, w0, w1, sents=[(start,end,text)], scene_time)} לפי סדר הופעה."""
    out = {}
    for r in rows:
        s = out.setdefault(r['key'], dict(n=r['station'], key=r['key'], w0=r['window'][0], w1=r['window'][1], sents=[], scene_time=r.get('scene_time')))
        s['w0'] = min(s['w0'], r['window'][0]); s['w1'] = max(s['w1'], r['window'][1])
        s['sents'].append((r['start'], r['end'], r['text']))
    for s in out.values(): s['sents'].sort()
    return out


def place(ev, st, placed):
    """(t0, t1) של האירוע בזמן הסרט, או None אם אין תחנה."""
    if not st: return None
    off = float(ev.get('offset', 0)); dur = float(ev.get('dur', 0)); at = ev.get('at', 'under')
    if at == 'under': return (st['w0'], st['w1'])
    if at == 'window_start': t = st['w0'] + off
    elif at == 'gap_before': t = st['w0'] + off
    elif at == 'after_narration': t = (st['sents'][-1][1] if st['sents'] else st['w0']) + off
    elif at.startswith('sentence:'):
        i = int(at.split(':')[1]) - 1
        t = (st['sents'][i][0] if 0 <= i < len(st['sents']) else st['w0']) + off
    elif at.startswith('after:'):
        p = placed.get(at.split(':', 1)[1])
        t = (p[1] if p else st['w0']) + off
    else: t = st['w0'] + off
    return (round(t, 2), round(t + dur, 2))


def norm_ref(r): return re.sub(r'\s+', ' ', (r or '').replace('״', '"').strip())


def blood_words(texts):
    out = []
    for t in texts:
        for m in re.finditer(r'(?<![א-ת])ו?ה?דם(?![א-ת])', t):
            if not re.search(r'(?:בלי|אין|ללא|לא)\s+(?:קול\s+)?$', t[max(0, m.start() - 10):m.start()]): out.append(t)
    return out


def compute(data, rows, verified):
    S = stations_from(rows)
    order_keys = list(S)
    res = []
    def add(cid, status, name, detail, src, ev=None):
        res.append(dict(id=cid, status=status, name=name, detail=detail, source=src, event=ev))
    evs = data['events']; placed = {}
    for ev in evs:
        p = place(ev, S.get(ev['station']), placed)
        if p: placed[ev['id']] = p
    # S10 תחנות
    bad = [e['id'] for e in evs if e['station'] not in S]
    add('S10', 'FAIL' if bad else 'PASS', 'כל אירוע בתחנה שבלוח הקריינות', ('לא בלוח: ' + ', '.join(bad)) if bad else '%d אירועים ב-%d תחנות' % (
        len(evs), len({e['station'] for e in evs})), 'data/narration_schedule_tamid_v1.json')
    for e in evs:
        p = placed.get(e['id']); s = S.get(e['station'])
        if p and s and (p[0] < s['w0'] - 0.5 or p[1] > s['w1'] + 0.5):
            add('S10', 'WARN', 'אירוע חורג מחלון התחנה', '%s: %.2f–%.2f, חלון %s %.2f–%.2f' % (e['id'], p[0], p[1], e['station'], s['w0'], s['w1']), 'לוח הקריינות', e['id'])
    # S1 מקור
    bad = [e['id'] for e in evs if not e.get('source') and not e.get('design')]
    add('S1', 'FAIL' if bad else 'PASS', 'לכל אירוע מקור או סימון עיצוב', ', '.join(bad) if bad else '%d עם מקור הלכתי, %d עיצוב קול' % (
        sum(not e.get('design') for e in evs), sum(bool(e.get('design')) for e in evs)), 'חוזה הסבב: כל טענה הלכתית עם מקור')
    # S2 אימות לשון
    ver = {norm_ref(k) for k in verified}
    bad = []; nv = []
    for e in evs:
        w = e.get('wording')
        if w == 'אומת' and norm_ref(e.get('lashon_ref')) not in ver: bad.append('%s (%s)' % (e['id'], e.get('lashon_ref') or 'בלי lashon_ref'))
        if not e.get('design') and w not in ('אומת', 'לא אומת'): bad.append('%s: wording חסר' % e['id'])
        if w == 'לא אומת': nv.append(e['id'])
    add('S2', 'FAIL' if bad else 'PASS', '"אומת" רק מול lashon_verified', ('; '.join(bad)) if bad else '%d אומתו, %d מסומנים "לא אומת"' % (
        sum(e.get('wording') == 'אומת' for e in evs), len(nv)), 'data/lashon_verified.json')
    # S3 סדר
    for o in data.get('order', []):
        a = placed.get(o['before'])
        if 'after_station' in o:
            s = S.get(o['after_station']); b = (s['w0'], s['w1']) if s else None; bname = 'תחנת ' + o['after_station']
        else:
            b = placed.get(o['after']); bname = o['after']
        if not a or not b:
            add('S3', 'WARN', 'סדר המשנה – חסר אירוע', '%s ← %s' % (o['before'], bname), o['source']); continue
        ok = a[0] < b[0]
        add('S3', 'PASS' if ok else 'FAIL', 'סדר: %s לפני %s' % (o['before'], bname), '%.2f ← %.2f ש\'; %s' % (a[0], b[0], o['why']), o['source'], o['before'])
    # S4 אין שיר לפני הניסוך
    nes = order_keys.index('nesachim') if 'nesachim' in order_keys else None
    bad = []
    for e in evs:
        if e.get('instrument') in SHIR_INSTR and e['station'] in order_keys and nes is not None and order_keys.index(e['station']) < nes: bad.append(e['id'])
    add('S4', 'FAIL' if bad else 'PASS', 'אין שיר וכלי שיר לפני הניסוך', ', '.join(bad) if bad else 'הצלצל והשיר רק מתחנת הנסכים',
        'תמיד ז,ג; ברכות לה,א "אין אומרים שירה אלא על היין" (לא אומת)')
    # S5 יום חול
    day = data.get('day', {}).get('kind', 'חול')
    chalil = [e['id'] for e in evs if e.get('instrument') == 'חליל']; shofar = [e['id'] for e in evs if e.get('instrument') == 'שופר']
    if day == 'חול':
        add('S5', 'FAIL' if chalil else 'PASS', 'יום חול – בלי חליל', ', '.join(chalil) if chalil else 'אין חליל',
            'ערכין ב,ג (אומת) וברטנורא: "שנים עשר יום בשנה שהחליל מכה בהן לפני המזבח"')
        add('S5', 'WARN' if shofar else 'PASS', 'יום חול – בלי שופר', ', '.join(shofar) if shofar else 'אין שופר', 'לא נמצא מקור לשופר בתמיד של חול')
    # S6 קול חזק מתחת לקריינות
    for e in evs:
        if e.get('level', 0) < 5 or e['id'] not in placed: continue
        a = placed[e['id']]; s = S[e['station']]
        hit = [x for x in s['sents'] if a[0] < x[1] - 0.05 and a[1] > x[0] + 0.05]
        allr = [x for r in S.values() for x in r['sents'] if a[0] < x[1] - 0.05 and a[1] > x[0] + 0.05]
        if allr:
            ss = sorted(x for r in S.values() for x in r['sents'])
            prev = max([x[1] for x in ss if x[1] <= a[0] + 0.05] or [0.0]); nxt = min([x[0] for x in ss if x[0] >= prev - 0.01 and x[1] > a[0] + 0.05] or [a[1]])
            gap = max(0.0, nxt - prev); need = round((a[1] - a[0]) - gap + 0.2, 2)
            add('S6', 'WARN', 'קול חזק מתחת לקריינות', '%s %.2f–%.2f חופף ל"%s…"; הפער בקריינות %.2f–%.2f (%.2f ש׳) – להרחיב ב-%.2f ש׳' % (
                e['id'], a[0], a[1], allr[0][2][:30], prev, nxt, gap, need), 'level 5 – הקריינות לא תישמע ("אין אדם שומע קול חברו" – תמיד ה,ו, לא אומת)', e['id'])
            res[-1]['extend_s'] = need
        else:
            add('S6', 'PASS', 'קול חזק בפער הקריינות', '%s %.2f–%.2f' % (e['id'], a[0], a[1]), e['source'], e['id'])
    # S7 יריחו
    jl = data.get('jericho_list', {}).get('items', [])
    bad = [e['id'] for e in evs if e.get('jericho') and e.get('jericho_item') not in jl]
    jn = [e['id'] for e in evs if e.get('jericho')]
    add('S7', 'FAIL' if bad else 'PASS', '"מיריחו היו שומעין" – רק מה שברשימה', ', '.join(bad) if bad else '%d אירועים מסומנים: %s' % (len(jn), ', '.join(jn)),
        'תמיד ג,ח – כל שמונת הפריטים אומתו (T-359, לילה טו)')
    # S8 אין דם
    bad = [e['id'] for e in evs if e['station'] in NO_SOUND_STATIONS and e['kind'] not in ('שקט', 'אווירה')]
    bw = blood_words([e['label'] for e in evs])
    add('S8', 'FAIL' if bad or bw else 'PASS', 'אין דם – שקט בשחיטה ובזריקה', ('; '.join(bad + bw)) if bad or bw else 'בתחנות %s – שקט בלבד' % '/'.join(NO_SOUND_STATIONS),
        'החלטת מיכאל (אין דם)')
    # S9 כיסוי
    have = {e['station'] for e in evs}
    miss = [k for k in order_keys if k not in have]
    add('S9', 'WARN' if miss else 'PASS', 'שכבת קול לכל תחנה', ('בלי קול: ' + ', '.join(miss)) if miss else 'כל %d התחנות' % len(order_keys), 'לוח הקריינות')
    cues = []
    for e in evs:
        p = placed.get(e['id'])
        if not p: continue
        reps = int(e.get('repeat', 1)); gap = float(e.get('repeat_gap', 0))
        for k in range(reps):
            sh = k * (float(e.get('dur', 0)) + gap)
            cues.append(dict(id=e['id'] + ('#%d' % (k + 1) if reps > 1 else ''), t0=round(p[0] + sh, 2), t1=round(p[1] + sh, 2), station=e['station'], n=S[e['station']]['n'],
                             kind=e['kind'], instrument=e.get('instrument'), level=e.get('level', 1), label=e['label'], source=e.get('source'), wording=e.get('wording'),
                             design=bool(e.get('design')), jericho=bool(e.get('jericho')), in_narration=bool(e.get('in_narration')),
                             duck_narration_db=(-9 if e['kind'] == 'כלי' and p[1] - p[0] > 3 else -6 if e.get('level', 1) >= 3 else 0)))
    cues.sort(key=lambda c: (c['t0'], c['id']))
    return res, cues, S


# ---------------- ציור ----------------
def draw(cues, S, res, out_svg, total=None):
    from drawlib import SVG, COL, esc, legend_checks
    W, H = 1920, 1080
    sv = SVG(W, H); sv.ff = VILNA
    INK = COL['ink']
    total = total or max([s['w1'] for s in S.values()] + [c['t1'] for c in cues] + [1])
    X0, X1 = 300, W - 40
    def X(t): return X1 - (t / total) * (X1 - X0)            # עברית: הזמן זורם מימין לשמאל
    sv.add('<text x="%d" y="70" font-size="56" fill="%s" text-anchor="middle" direction="rtl" font-family="%s" letter-spacing="0.2em">%s</text>' % (
        W / 2, INK, esc(VILNA), esc('מפת הקול')))
    sv.text(W / 2, 110, 'מה נשמע בכל תחנה של תמיד של שחר – בזמני הסרט (%.0f ש\') · כל קול עם מקור, או מסומן "עיצוב" · בלי קול של דם' % total, 21, COL['grey'], 'middle')
    top = 150; lh = 92
    band = {'night': '#d9d2c2', 'dawn': '#e9dcc0', 'morning': '#f3ead3', 'interior': '#e6dcc6'}
    # רקע לפי שעת התחנה
    for s in S.values():
        sv.rect(X(s['w1']), top, X(s['w0']) - X(s['w1']), lh * len(LANES), fill=band.get(s['scene_time'], COL['paper']))
        sv.line(X(s['w0']), top, X(s['w0']), top + lh * len(LANES), COL['stone'], 0.8)
        sv.text(X((s['w0'] + s['w1']) / 2), top - 8, str(s['n']), 13, COL['grey'], 'middle', 'bold')
    for i, (name, kinds) in enumerate(LANES):
        y = top + i * lh
        sv.line(X0, y, X1, y, COL['stone'], 0.8)
        sv.text(X0 - 12, y + lh / 2 + 6, name, 18, INK, 'right', 'bold')
    sv.line(X0, top + lh * len(LANES), X1, top + lh * len(LANES), COL['stone'], 0.8)
    # קריינות
    for s in S.values():
        for a, b, t in s['sents']:
            sv.rect(X(b), top + 20, X(a) - X(b), lh - 40, fill='#b8aa8c', op=0.75)
    # אירועים
    kc = {'קריאה': COL['blue'], 'דיבור': '#5a6e9c', 'כלי': COL['gold'], 'קול עבודה': COL['bronze'], 'אווירה': COL['stone'], 'שקט': '#ffffff'}
    lane_of = {k: i for i, (_, ks) in enumerate(LANES) if ks for k in ks}
    placed_lab = []
    for c in cues:
        i = lane_of.get(c['kind'], 4); y = top + i * lh
        x1, x0 = X(c['t1'] if c['t1'] > c['t0'] else c['t0'] + 0.4), X(c['t0'])
        hh = 10 + c['level'] * 11
        sv.rect(x1, y + lh / 2 - hh / 2, max(3, x0 - x1), hh, fill=kc.get(c['kind'], COL['grey']), stroke=INK if c['kind'] == 'שקט' else None, sw=0.8,
                dash='3,2' if c['design'] else None, op=0.55 if c['t1'] - c['t0'] > 10 else 0.95)
        if c['jericho']:
            sv.add('<circle cx="%.1f" cy="%.1f" r="5" fill="%s" stroke="%s" stroke-width="1"/>' % (x0 - 1, y + 10, COL['gold2'], INK))
    # תוויות לאירועים הבולטים
    key = [c for c in cues if c['level'] >= 4 or c['jericho']]
    seen = set(); yb = top + lh * len(LANES) + 40
    sv.text(X1, yb, 'הקולות המרכזיים', 24, INK, 'right', 'bold'); yb += 34
    col_w = (X1 - X0) / 2; k = 0
    for c in key:
        base = c['id'].split('#')[0]
        if base in seen: continue
        seen.add(base)
        cx = X1 - (k % 2) * col_w; cy = yb + (k // 2) * 27
        mark = ' · נשמע עד יריחו' if c['jericho'] else ''
        sv.text(cx, cy, '%.1f ש\' (תחנה %d) – %s%s · %s%s' % (c['t0'], c['n'], c['label'][:58], mark, c['source'][:40], '' if c['wording'] == 'אומת' or c['design'] else ' (לא אומת)'),
                15, INK, 'right')
        k += 1
    yb += ((k + 1) // 2) * 27 + 18
    fails = sorted([r for r in res if r['status'] in ('FAIL', 'WARN')], key=lambda r: (r['status'] != 'FAIL', r['id'] != 'S6', r['id']))
    summ = [r for r in res if r['id'] in ('S1', 'S2', 'S4', 'S5', 'S7', 'S8', 'S9')][:7] + fails[:3]
    legend_checks(sv, summ, X1, yb, X1 - X0, size=14, cols=2)
    sv.text(W / 2, H - 22, 'מקווקו – עיצוב קול בלי טענה · אפור – משפטי הקריינות · נקודת זהב – "מיריחו היו שומעין" (תמיד ג,ח) · כלי: tools/sound_map.py · נתונים: data/sound_events.json',
            16, COL['grey'], 'middle')
    sv.save(out_svg, None)
    return open(out_svg, encoding='utf-8').read()


def run(events_path=EVENTS, schedule_path=SCHEDULE, lashon_path=LASHON, data=None, rows=None):
    data = data if data is not None else load(events_path)
    rows = rows if rows is not None else schedule_rows(load(schedule_path))
    verified = load(lashon_path).get('refs', {})
    return compute(data, rows, verified)


def main(a):
    def arg(k, d=None): return a[a.index(k) + 1] if k in a else d
    out = arg('--out', os.path.join(ROOT, 'work', 'sound_map')); os.makedirs(out, exist_ok=True)
    res, cues, S = run(arg('--events', EVENTS), arg('--schedule', SCHEDULE))
    json.dump(dict(tool='sound_map', checks=res, stations=len(S), cues=len(cues)), open(os.path.join(out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(dict(tool='sound_map', note='זמני הסרט בשניות; level 0–5; duck_narration_db – הנמכת הקריינות בזמן הקול', cues=cues),
              open(os.path.join(out, 'cues.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    svg_p = os.path.join(out, 'sound_map.svg'); draw(cues, S, res, svg_p)
    if '--no-png' not in a:
        from drawlib import to_png
        to_png(svg_p, os.path.join(out, 'sound_map.png'))
    for r in res:
        if r['status'] != 'PASS' or r['id'] in ('S1', 'S2', 'S7', 'S9'): print(r['status'], r['id'], r['name'], '|', r['detail'][:140], '|', r['source'])
    fails = sum(r['status'] == 'FAIL' for r in res)
    print('אירועים: %d, רמזים: %d, FAIL: %d → %s' % (len(set(c['id'].split('#')[0] for c in cues)), len(cues), fails, out))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
