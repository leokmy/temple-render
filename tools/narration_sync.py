#!/usr/bin/env python3
# narration_sync.py – סנכרון ובודק קריינות לסרט "תמיד של שחר – מקריאת הגבר לשיר" (הממציא, 8.12.2026, סבב לילה ז).
# מצליב את נוסח הקריינות (data/narration_tamid_v1.json) עם תסריט הצילום (data/tamid_film_plan.json – זמני המסך של כל שוט
# והכתוביות שבלי דימוי), עם סדר התחנות (data/avoda_path.json), עם הלשון שאומתה (data/lashon_verified.json), עם קטלוג
# המידות (data/measures.json) ועם הערכים (entries/). בלי מודל ובלי רינדור – שנייה אחת.
# בדיקות (FAIL מעכב, WARN להחלטה, INFO לידיעה):
#   N1  לכל משפט מקור אחד לפחות; "אומת" ⇒ המראה-מקום קיים ב-lashon_verified והקישור זהה לאחד מקישוריו.
#   N2  ציטוט בתוך הקריינות (אחרי נקודתיים) קרוב ללשון המאומתת: שיעור המילים שנמצאות בה (בלי ניקוד, כתיב מלא/חסר) ≥ 50%.
#   N3  ספירת המילים (words) נכונה; משפט עד 25 מילים.
#   N4  סדר: התחנות בסדר n של avoda_path (תמיד א–ז), ומספר התחנה תואם את המפתח; entry_id קיים ב-entries/.
#   N5  אין דם בקול: "דם/זורק/זריקה" – FAIL מחוץ לתחנת הזריקה (החלטת מיכאל; כלל הקריינות: "מי זורק" הושמט).
#   N6  כל מספר עם יחידה (אמה/טפח) – זהה למידה ב-data/measures.json; אם אינו בקטלוג אך מופיע בלשון המאומתת – WARN (להוסיף לקטלוג).
#   N7  אור ושעה: "בלילה/באבוקות" רק על שוט night; "האיר/ברקאי" על dawn ואילך – לפי scene_time של השוט שמתחת לקול.
#   N8  קצב: קריינות במהירות 2.3 מילים לשנייה (‎--wps), הפסקה 0.35 ש' בין משפטים. משפט שמתחיל אחרי שהתמונה של התחנה שלו
#       כבר עברה – FAIL; גלישה של יותר מ-1.5 ש' לתחנה הבאה – WARN. צפיפות התחנה (מילים לשנייה בחלון שלה) מעל 3.2 – FAIL.
#       pause_after (במשפט, שניות; T-358) – פער מכוון אחרי המשפט, לקול חזק שאסור שיישמע מתחת לקריינות (sound_map S6).
#   N9  כיסוי: תחנות שמוצגות בסרט בלי קריינות – INFO (רשימת עבודה לסוכן המקורות).
#   N10 נוסח אחד לסרט המלא (T-308, 9.12 לילה י): ב-data/narration_film_final.json סצנה שמסומנת station_narration (סצנה 11)
#       – משפט מעבר בלבד, עד BRIDGE_MAX מילים (FAIL מעבר לזה), ובלי משפט שחוזר על תחנה (FAIL); בסצנות אחרות משפט שחופף
#       תחנה ב-60% ממילותיו – WARN. דם בקול בכל הסרט המלא – FAIL. משפט עד 25 מילים; ספירת words נכונה.
#   N11 כתוביות קול (T-596, סוכן ג, לילה כט): "captions" בקובץ הקריינות – דברי דמות שנשמעים/נכתבים בשוט (למשל קריאת גביני
#       הכרוז ב-S02). לכל כתובית: מקור עם לשון מאומתת (הקישור זהה לאחד מקישורי lashon_verified) – אחרת FAIL; הנוסח קרוב
#       ללשון המאומתת (≥ 80% מן המילים) – אחרת FAIL; אין דם; הזמן (at: start/gap_before + offset, dur) בתוך חלון התחנה;
#       קריאה של עד CAP_WPS מילים לשנייה; mode "caption" – בראש המסך (line:8%) בלי לגעת בלוח הקריינות; mode "voice" –
#       דורש pause_after במשפט שלפניו (שלא יישמע מתחת לקריינות) – אחרת WARN.
#       T-1122 (סוכן ג, תחנה 3): "subtext" – שורת הערה שלנו מתחת ללשון המקור (בסוגריים ב-VTT): עד CAP_SUB_MAX מילים, חייבת
#       subtext_kind עם "הערת עריכה", בלי דם – אחרת FAIL; מילותיה נספרות במשך הכתובית. בדיקת הלשון של text אינה משתנה.
#   N12 קריינות לשוטים נוספים (T-638, סוכן ג, לילה ל): "inserts" בקובץ הקריינות – משפטים לשוטים שאינם בתסריט (למשל v57: הטבלא
#       של מפתחות העזרה; ניסוך היין בספל המזרחי). לכל insert: עד max_words (25) מילים בכל המשפטים יחד – אחרת FAIL; לכל משפט מקור,
#       ו"אומת" ⇒ ב-lashon_verified עם קישור זהה (FAIL); מילים קרובות ללשון המאומתת ≥ 50% (WARN); אין דם (FAIL); מספר+יחידה –
#       תואם מידה בקטלוג (FAIL אחרת); מילות לילה רק ב-scene_time night (WARN); entry_id קיים ו-key תואם תחנה ב-avoda_path (FAIL).
#       אינו משנה את לוח הזמנים של התחנות.
# תוצרים: <out>/report.json, <out>/report.html (RTL); ‎--publish כותב גם:
#   data/narration_schedule_tamid_v1.json – לוח זמנים לכל משפט (התחלה/סוף בסרט, השוט שמתחת), והצעת זמני מסך חדשים לכל תחנה
#     (מה שהקריינות דורשת; התוספת נלקחת מתחנות בלי קריינות, עד 3 ש' לתחנה מוצגת) – ל-build_animatic ‎--timeline של סוכן א.
#   player/narration_tamid_v1.he.vtt – רצועת כתוביות של הקריינות (WebVTT, בתחתית המסך).
# שימוש: python3 -I tools/narration_sync.py [--narration data/narration_tamid_v1.json] [--plan data/tamid_film_plan.json]
#                                         [--out work/narration_sync] [--wps 2.3] [--publish]
# קוד יציאה 1 על FAIL.
import os, sys, json, re, html, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WPS, GAP, LEAD, SPILL, DENSE_FAIL, MAX_WORDS, MIN_STATION = 2.3, 0.35, 0.3, 1.5, 3.2, 25, 3.0
BRIDGE_MAX, DUP_FRAC = 20, 0.6
CAP_WPS, CAP_MIN = 3.2, 1.6   # T-596: קצב קריאת כתובית; משך מזערי
CAP_SUB_MAX = 8               # T-1122: שורת הערה (subtext) בכתובית – עד 8 מילים
NIQ = re.compile('[֑-ׇ]')
BLOOD = {'דם', 'הדם', 'בדם', 'ודם', 'לדם', 'מדם', 'זורק', 'הזורק', 'זריקה', 'זריקת', 'זרק', 'וזרק'}
NIGHT_W = {'בלילה', 'לילה', 'באבוקות', 'אבוקות', 'אבוקה'}
DAWN_W = {'האיר', 'ברקאי', 'השחר', 'בורקי'}
TIME_ORDER = {'night': 0, 'dawn': 1, 'morning': 2, 'noon': 3, 'sunset': 4, 'interior': 2}
NUMW = {'אחת': 1, 'אחד': 1, 'שתי': 2, 'שתים': 2, 'שתיים': 2, 'שני': 2, 'שנים': 2, 'שניים': 2, 'שלש': 3, 'שלוש': 3, 'שלשה': 3, 'שלושה': 3,
        'ארבע': 4, 'ארבעה': 4, 'חמש': 5, 'חמשה': 5, 'חמישה': 5, 'שש': 6, 'ששה': 6, 'שישה': 6, 'שבע': 7, 'שבעה': 7, 'שמונה': 8,
        'תשע': 9, 'תשעה': 9, 'עשר': 10, 'עשרה': 10, 'עשרים': 20, 'שלשים': 30, 'שלושים': 30, 'ארבעים': 40, 'חמשים': 50, 'חמישים': 50,
        'ששים': 60, 'שישים': 60, 'שבעים': 70, 'שמונים': 80, 'תשעים': 90, 'מאה': 100, 'מאתים': 200, 'חצי': 0.5}
UNIT = {'אמה': 1.0, 'אמות': 1.0, 'באמה': 1.0, 'טפח': 1 / 6, 'טפחים': 1 / 6, 'אצבע': 1 / 24, 'אצבעות': 1 / 24}


def load(p): return json.load(open(p, encoding='utf-8'))
def _n(x): return re.sub(r'[^\u05D0-\u05EA0-9]', '', NIQ.sub('', x)).translate(str.maketrans('ךםןףץ', 'כמנפצ'))
BLOOD, NIGHT_W, DAWN_W = ({_n(w) for w in S} for S in (BLOOD, NIGHT_W, DAWN_W))
NUMW = {_n(k): v for k, v in NUMW.items()}; UNIT = {_n(k): v for k, v in UNIT.items()}


def words(t): return [w for w in re.split(r'\s+', t.strip()) if re.search(r'[א-ת0-9]', w)]
def norm(w): return re.sub(r'[^א-ת0-9]', '', NIQ.sub('', w)).translate(str.maketrans('ךםןףץ', 'כמנפצ'))
def skel(w):   # שלד: בלי ו/י באמצע המילה (כתיב מלא/חסר) ובלי ה"א הידיעה/ו החיבור בראשה
    w = norm(w)
    if len(w) > 3 and w[0] in 'וה': w = w[1:]
    return w[:1] + w[1:].replace('ו', '').replace('י', '') if w else w


class C:
    def __init__(self): self.items = []
    def add(self, cid, st, name, detail='', src=None, where=None):
        self.items.append(dict(id=cid, status=st, name=name, detail=detail, source=src, where=where))
    def summary(self):
        s = {}
        for i in self.items: s[i['status']] = s.get(i['status'], 0) + 1
        return s


def sentences(N):
    out = [dict(s) for s in N.get('stations', [])]
    for k, v in N.items():          # משפטים שמורים מחוץ לרשימה (barkai)
        if isinstance(v, dict) and 'text' in v and 'station' in v: out.append(dict(v))
    return sorted(out, key=lambda s: (s['station'], s.get('sentence', 1)))


def station_windows(plan):
    """חלון התמונה לכל תחנה: איחוד השוטים שלה; לתחנה בלי דימוי – הכתובית (at, dur) מעל השוט שלה."""
    W, shot_of = {}, {}
    for r in plan['rows']:
        w = W.setdefault(r['station_n'], dict(key=r['station_key'], t0=r['start'], t1=r['end'], kind='shots', shots=[]))
        w['t0'], w['t1'] = min(w['t0'], r['start']), max(w['t1'], r['end']); w['shots'].append(r['shot'])
    for o in plan.get('overlays', []):
        W.setdefault(o['station_n'], dict(key=o['station_key'], t0=o['at'], t1=o['at'] + o['dur'], kind='overlay', shots=[o['over_shot']]))
    return W


def shot_at(plan, t):
    for r in plan['rows']:
        if r['start'] - 1e-6 <= t < r['end']: return r
    return plan['rows'][-1]


def parse_numbers(text):
    """(מספר באמות, הטקסט) לכל צירוף מספר+יחידה: 'שלושה טפחים', 'חצי אמה', '10 אמות', 'אמה' לבדה."""
    ws = [norm(w) for w in words(text)]; res = []
    for i, w in enumerate(ws):
        if w not in UNIT: continue
        k, val = i - 1, 0.0
        while k >= 0 and (ws[k] in NUMW or re.fullmatch(r'\d+(\.\d+)?', ws[k]) or (ws[k].startswith('ו') and ws[k][1:] in NUMW)):
            t = ws[k]; val += float(t) if t[0].isdigit() else NUMW.get(t, NUMW.get(t[1:], 0)); k -= 1
        if val == 0: val = 1.0      # "אמה" לבדה
        res.append((val * UNIT[w], re.sub(r'[^\u05D0-\u05EA0-9 ]', '', ' '.join(words(text)[k + 1:i + 1]))))
    return res


def run(N, plan, path, LV, measures, entry_ids, wps=WPS):
    c = C(); S = sentences(N); W = station_windows(plan)
    st_by_key = {s['key']: s for s in path['stations']}
    refs = LV.get('refs', {})
    mvals = [(m['id'], float(m['value_amot'])) for m in measures if isinstance(m.get('value_amot'), (int, float))]
    last_n, cursor, sched = 0, 0.0, []
    for s in S:
        where = 'תחנה %s.%s (%s)' % (s['station'], s.get('sentence', 1), s['key'])
        ws = words(s['text'])
        # N1 מקורות
        srcs = s.get('sources') or []
        c.add('N1', 'PASS' if srcs or s.get('source') else 'FAIL', 'יש מקור למשפט', s.get('source') or '—', where=where)
        quotes = []
        for so in srcs:
            if so.get('lashon') == 'אומת':
                r = refs.get(so['ref'])
                if not r: c.add('N1', 'FAIL', 'מסומן "אומת" אך אינו ב-lashon_verified: ' + so['ref'], '', so['ref'], where); continue
                urls = {v for k, v in r.items() if k.startswith('url') and v}
                c.add('N1', 'PASS' if so.get('url') in urls else 'FAIL', 'קישור הלשון המאומתת: ' + so['ref'],
                      so.get('url') or 'חסר', so['ref'], where)
                quotes += [v for k, v in r.items() if k.startswith('quote')]
            else:
                c.add('N1', 'INFO', 'לשון לא אומתה: ' + so['ref'], 'לאמת מול מקור פתוח', so['ref'], where)
        # N2 ציטוט קרוב ללשון המאומתת
        if ':' in s['text'] and quotes:
            q = s['text'].split(':', 1)[1]
            qs = [skel(w) for w in words(q)]; pool = {skel(w) for t in quotes for w in words(t)}
            hit = sum(1 for w in qs if w in pool) / max(1, len(qs))
            c.add('N2', 'PASS' if hit >= 0.5 else 'WARN', 'הדיבור הישיר קרוב ללשון המאומתת', '%.0f%% מן המילים בלשון המקור' % (100 * hit),
                  '; '.join(so['ref'] for so in srcs if so.get('lashon') == 'אומת'), where)
        # N3 מילים
        if 'words' in s:
            raw = len(s['text'].split())   # ספירה גסה (גם "–" נספר) – מקובלת כמו הספירה בלי סימני פיסוק
            c.add('N3', 'PASS' if s['words'] in (len(ws), raw) else 'WARN', 'ספירת מילים', 'רשום %s, נספר %d (%d עם סימנים)' % (s['words'], len(ws), raw), where=where)
        c.add('N3', 'PASS' if len(ws) <= MAX_WORDS else 'WARN', 'משפט עד %d מילים' % MAX_WORDS, str(len(ws)), where=where)
        # N4 סדר ותחנה וערך
        ps = st_by_key.get(s['key'])
        c.add('N4', 'PASS' if ps and ps['n'] == s['station'] else 'FAIL', 'מפתח התחנה תואם את מספרה ב-avoda_path',
              '%s ↔ %s' % (s['key'], ps and ps['n']), 'תמיד א–ז; data/avoda_path.json', where)
        c.add('N4', 'PASS' if s['station'] >= last_n else 'FAIL', 'סדר הקריינות לפי סדר העבודה', '%s אחרי %s' % (s['station'], last_n),
              'תמיד א–ז; יומא לג,א', where)
        last_n = max(last_n, s['station'])
        if s.get('entry_id'):
            c.add('N4', 'PASS' if s['entry_id'] in entry_ids else 'FAIL', 'הערך קיים ב-entries/', s['entry_id'], where=where)
        # N5 אין דם
        blood = [w for w in ws if norm(w) in BLOOD]
        if blood:
            c.add('N5', 'WARN' if s['key'] == 'zrika' else 'FAIL', 'אזכור דם בקריינות', ' '.join(blood), 'החלטת מיכאל: אין דם', where)
        else:
            c.add('N5', 'PASS', 'אין אזכור דם בקריינות', '', where=where)
        # N6 מספרים
        for val, txt in parse_numbers(s['text']):
            ids = [i for i, v in mvals if abs(v - val) < 1e-3]
            inq = all(norm(x) in {norm(w) for t in quotes for w in words(t)} for x in txt.split())
            if ids: c.add('N6', 'PASS', 'מספר בקריינות תואם מידה בקטלוג: ' + txt, '%.3f אמה = %s' % (val, ','.join(ids[:4])), where=where)
            elif inq: c.add('N6', 'WARN', 'מספר מן הלשון המאומתת שאינו בקטלוג: ' + txt,
                            '%.3f אמה – להוסיף ל-data/measures.json ולבדוק במודל' % val, s.get('source'), where)
            else: c.add('N6', 'FAIL', 'מספר בלי מידה בקטלוג ובלי לשון מאומתת: ' + txt, '%.3f אמה' % val, s.get('source'), where)
        # N8 תזמון
        w = W.get(s['station'])
        if not w:
            c.add('N8', 'FAIL', 'לתחנה אין זמן מסך בסרט (לא שוט ולא כתובית)', s['key'], where=where); continue
        dur = len(ws) / wps
        pa = float(s.get('pause_after', 0) or 0)   # T-358: פער מכוון אחרי המשפט לקול חזק (level 5) – בלי קריינות מעליו
        t0 = max(cursor + (GAP if cursor else 0), w['t0'] - LEAD); t1 = t0 + dur; cursor = t1 + pa
        r = shot_at(plan, (t0 + t1) / 2)
        sched.append(dict(station=s['station'], key=s['key'], sentence=s.get('sentence', 1), text=s['text'], words=len(ws),
                          start=round(t0, 2), end=round(t1, 2), window=[round(w['t0'], 2), round(w['t1'], 2)], shot=r['shot'],
                          scene_time=r.get('scene_time'), source=s.get('source'), entry_id=s.get('entry_id'), lag=round(max(0, t1 - w['t1']), 2),
                          **({'pause_after': pa} if pa else {})))
        if t0 >= w['t1']:
            c.add('N8', 'FAIL', 'הקריינות מאחרת: התמונה של התחנה כבר עברה', 'מתחיל %.1f, התחנה עד %.1f' % (t0, w['t1']), where=where)
        elif t1 - w['t1'] > SPILL:
            c.add('N8', 'WARN', 'הקריינות גולשת לתחנה הבאה', '%.1f ש\' אחרי סוף התחנה (%.1f)' % (t1 - w['t1'], w['t1']), where=where)
        else:
            c.add('N8', 'PASS', 'הקריינות בתוך התמונה של התחנה', '%.1f–%.1f בחלון %.1f–%.1f' % (t0, t1, w['t0'], w['t1']), where=where)
        # N7 אור ושעה – לפי השוט שמתחת לאמצע המשפט (בכתובית – השוט שמתחתיה)
        stime = r.get('scene_time')
        if w['kind'] == 'overlay':
            rr = next((x for x in plan['rows'] if x['shot'] == w['shots'][0]), r); stime = rr.get('scene_time')
        nk = {norm(x) for x in ws}
        if nk & NIGHT_W:
            c.add('N7', 'PASS' if stime == 'night' else 'WARN', 'קריינות על לילה/אבוקות מעל שוט לילה', 'scene_time=%s' % stime, 'תמיד א,ג', where)
        if nk & DAWN_W:
            c.add('N7', 'PASS' if TIME_ORDER.get(stime, 0) >= 1 else 'WARN', 'קריינות על עלות השחר מעל שוט שחר ואילך',
                  'scene_time=%s' % stime, 'תמיד ג,ב; יומא כח,א', where)
    # N8 צפיפות לכל תחנה, והצעת זמני מסך
    need, have = {}, {}
    for n, w in W.items(): have[n] = w['t1'] - w['t0']
    for x in sched: need[x['station']] = need.get(x['station'], 0) + x['words'] / wps + GAP + x.get('pause_after', 0)
    for n in sorted(need):
        d = (need[n] - GAP) * wps / max(have[n], 1e-6)
        c.add('N8', 'FAIL' if d > DENSE_FAIL else ('WARN' if d > wps * 1.15 else 'PASS'), 'צפיפות הקריינות בתחנה %d (%s)' % (n, W[n]['key']),
              '%.1f מילים לשנייה בחלון של %.1f ש\'' % (d, have[n]), where='תחנה %d' % n)
    # N9 כיסוי
    shown = [n for n, w in sorted(W.items()) if w['kind'] == 'shots']
    missing = [n for n in shown if n not in need]
    c.add('N9', 'INFO', 'תחנות מוצגות בלי קריינות', ', '.join('%d %s' % (n, W[n]['key']) for n in missing) or '—')
    return c, sched, suggest(plan, W, S, wps), missing


def film_final_check(F, N, c):
    """N10 – הכפילות בין הקריינות של הסרט המלא לקריינות התחנות (T-308)."""
    st = [(s['station'], s['key'], {skel(w) for w in words(s['text'])}) for s in sentences(N)]
    for sc in F.get('scenes', []):
        sents = sc.get('sentences', []); tot = sum(len(words(x['text'])) for x in sents)
        bridge = bool(sc.get('station_narration'))
        if bridge:
            c.add('N10', 'PASS' if tot <= BRIDGE_MAX else 'FAIL', 'סצנה עם קריינות תחנות – משפט מעבר בלבד',
                  '%d מילים (עד %d); הקריינות המלאה – %s' % (tot, BRIDGE_MAX, sc['station_narration']), 'T-308', 'סרט מלא – סצנה %s' % sc['scene'])
        for x in sents:
            where = 'סרט מלא – סצנה %s.%s' % (sc['scene'], x.get('sentence'))
            ws = words(x['text']); sk = [skel(w) for w in ws if len(norm(w)) > 1]
            blood = [w for w in ws if norm(w) in BLOOD]
            c.add('N10', 'FAIL' if blood else 'PASS', 'אין דם בקול בסרט המלא', ' '.join(blood), 'החלטת מיכאל: אין דם', where)
            c.add('N10', 'PASS' if len(ws) <= MAX_WORDS else 'WARN', 'משפט עד %d מילים' % MAX_WORDS, str(len(ws)), where=where)
            if 'words' in x: c.add('N10', 'PASS' if x['words'] == len(ws) else 'WARN', 'ספירת מילים', 'רשום %s, נספר %d' % (x['words'], len(ws)), where=where)
            if not sk: continue
            best = max(((sum(1 for w in sk if w in S) / len(sk), n, k) for n, k, S in st), default=(0, 0, ''))
            if best[0] >= DUP_FRAC:
                c.add('N10', 'FAIL' if bridge else 'WARN', 'משפט שחוזר על קריינות תחנה', '%.0f%% ממילותיו בתחנה %d (%s)' % (100 * best[0], best[1], best[2]),
                      x.get('source'), where)
    return c


def host_of(plan, W, n):
    """התחנה המוצגת שהקול של תחנה n נשמע מעליה (לכתובית בלי דימוי – התחנה של השוט שמתחתיה)."""
    if W[n]['kind'] == 'shots': return n
    # T-453 (סוכן ג, לילה כא): כרטיס טקסט בלי שוט מתחתיו (over_shot=null, T-447) – התחנה של השוט שבזמן הכרטיס
    r = next((r for r in plan['rows'] if r['shot'] == W[n]['shots'][0]), None)
    if r is None:
        # T-554 (לילה כז): כרטיס ברווח בין שוטים (הזריקה, 106.04–108.04) – הרווח עצמו מארח את הקול; לא נזקף לשום תחנה
        # (קודם shot_at נפל לשוט האחרון בסרט, ותחנה 26 "גדלה" בגלל משפט הזריקה)
        if not any(x['start'] - 1e-6 <= W[n]['t0'] < x['end'] for x in plan['rows']): return None
        r = shot_at(plan, W[n]['t0'])
    return r['station_n']


TAIL = 0.6


def suggest(plan, W, S, wps):
    """זמני מסך חדשים לתחנות המוצגות: כל תחנה – לפחות אורך הקריינות שנשמעת מעליה (כולל כתובית בלי דימוי שמעליה),
    הפסקות של GAP ונשימה של TAIL בסוף. התוספת נלקחת יחסית מתחנות בלי קריינות, עד MIN_STATION לתחנה; האורך הכולל נשמר."""
    rows = [(n, W[n]['key'], W[n]['t1'] - W[n]['t0']) for n in sorted(W) if W[n]['kind'] == 'shots']
    total = plan.get('film_seconds', sum(h for _, _, h in rows))
    need = {}
    for s in S:
        if s['station'] not in W: continue
        h = host_of(plan, W, s['station'])
        if h is None: continue   # T-554: קול שנשמע ברווח משלו (כרטיס) – אורך הרווח קבוע
        need.setdefault(h, -GAP)
        need[h] += len(words(s['text'])) / wps + GAP + float(s.get('pause_after', 0) or 0)
    new = {n: max(h, need[n] + TAIL) if n in need else h for n, k, h in rows}
    fixed = max(0.0, total - sum(h for _, _, h in rows))   # T-554: רווחים בתסריט (חלון כרטיס הזריקה) – נשמרים כמות שהם
    extra = sum(new.values()) + fixed - total
    donors = [n for n, k, h in rows if n not in need]
    room = sum(max(0, new[n] - MIN_STATION) for n in donors)
    take = min(extra, room) if extra > 0 else 0
    for n in donors:
        if room > 0: new[n] -= take * max(0, new[n] - MIN_STATION) / room
    out = [dict(station=n, key=k, film_seconds_now=round(h, 2), film_seconds_suggested=round(new[n], 2), narrated=n in need,
                narration_seconds=round(need[n] + TAIL, 2) if n in need else 0) for n, k, h in rows]
    return dict(total_now=round(total, 2), total_suggested=round(sum(new.values()) + fixed, 2), over=round(max(0, extra - room), 2), stations=out)


def retime(plan, W, S, sug, wps):
    """עותק של התסריט בזמני המסך המוצעים: כל שוט נמתח/מתכווץ באותו יחס של התחנה שלו; כתובית בלי דימוי זזה עם השוט שמתחתיה,
    ואורכה לפחות כאורך הקריינות שלה (ולא יותר מסוף התחנה)."""
    f = {s['station']: s['film_seconds_suggested'] / max(s['film_seconds_now'], 1e-6) for s in sug['stations']}
    P = json.loads(json.dumps(plan)); t, old, prev_end = 0.0, {}, None
    gaps = []   # T-554 (לילה כז): רווח בתסריט בין שוטים (חלון הכרטיס של הזריקה, 106.04–108.04) נשמר באורכו ולא נבלע
    for r in P['rows']:
        if prev_end is not None and r['start'] - prev_end > 1e-3:
            gaps.append((prev_end, r['start'], t)); t += r['start'] - prev_end
        prev_end = r['end']
        old[r['shot']] = r['start']; d = r['dur'] * f[r['station_n']]
        r['start'], r['end'], r['dur'] = round(t, 3), round(t + d, 3), round(d, 3); t += d
    ends = {}
    for r in P['rows']: ends[r['station_n']] = max(ends.get(r['station_n'], 0), r['end'])
    for o in P.get('overlays', []):
        r = next((x for x in P['rows'] if x['shot'] == o['over_shot']), None)
        g = next((g for g in gaps if g[0] - 1e-3 <= o['at'] < g[1]), None) if r is None else None
        if g is not None:   # T-554: כרטיס בתוך רווח – נשאר ברווח (ההיסט מתחילת הרווח, בלי מתיחה), ולא נצמד לשוט אחר
            o['at'] = round(g[2] + (o['at'] - g[0]), 3)
            o['dur'] = round(min(o['dur'], g[1] - g[0] - (o['at'] - g[2])), 3)
            continue
        if r is None:   # T-453: כרטיס בלי שוט מתחתיו (over_shot=null) – לפי השוט שבזמן הכרטיס בתסריט הישן
            r0 = shot_at(plan, o['at']); r = next(x for x in P['rows'] if x['shot'] == r0['shot']); base = old[r0['shot']]
        else:
            base = old[o['over_shot']]
        h = r['station_n']
        talk = sum(len(words(s['text'])) / wps + GAP + float(s.get('pause_after', 0) or 0) for s in S if s['station'] == o['station_n'])
        o['at'] = round(r['start'] + (o['at'] - base) * f[h], 3)
        o['dur'] = round(min(max(o['dur'] * f[h], talk + LEAD), ends[h] - o['at']), 3)
    P['film_seconds'] = round(t, 3); P['retimed_by'] = 'narration_sync'
    return P


def captions(N, plan, W, LV, c, sched):
    """N11 (T-596): כתוביות קול – דברי דמות בשוט (בראש המסך), עם מקור מאומת וזמן בתוך חלון התחנה."""
    refs, out = LV.get('refs', {}), []
    for k, cp in enumerate(N.get('captions', []) or []):
        where = 'כתובית %s (%s)' % (cp.get('id', k), cp.get('key'))
        ws = words(cp.get('text', ''))
        srcs = [so for so in cp.get('sources') or [] if so.get('lashon') == 'אומת']
        quotes = []
        for so in srcs:
            r = refs.get(so['ref'])
            urls = {v for kk, v in (r or {}).items() if kk.startswith('url') and v}
            ok = bool(r) and so.get('url') in urls
            c.add('N11', 'PASS' if ok else 'FAIL', 'מקור מאומת לכתובית: ' + so['ref'], so.get('url') or 'חסר', so['ref'], where)
            if r: quotes += [v for kk, v in r.items() if kk.startswith('quote')]
        if not srcs: c.add('N11', 'FAIL', 'כתובית בלי מקור מאומת', cp.get('source') or '—', where=where)
        pool = {skel(w) for t in quotes for w in words(t)}
        hit = sum(1 for w in ws if skel(w) in pool) / max(1, len(ws))
        c.add('N11', 'PASS' if hit >= 0.8 else 'FAIL', 'נוסח הכתובית בלשון המקור המאומתת', '%.0f%% מן המילים' % (100 * hit), cp.get('source'), where)
        bad = [w for w in ws if _n(w) in BLOOD]
        c.add('N11', 'FAIL' if bad else 'PASS', 'אין דם בכתובית', ' '.join(bad) or '—', where=where)
        sub = cp.get('subtext')   # T-1122: שורת הערה שלנו מתחת ללשון המקור – אינה נבדקת כלשון, אך מוגבלת, מסומנת ונספרת בקצב
        if sub:
            sw = words(sub); sbad = [w for w in sw if _n(w) in BLOOD]
            c.add('N11', 'PASS' if len(sw) <= CAP_SUB_MAX and 'הערת עריכה' in (cp.get('subtext_kind') or '') and not sbad else 'FAIL',
                  'שורת הערה בכתובית: עד %d מילים, מסומנת "הערת עריכה", בלי דם' % CAP_SUB_MAX,
                  '%d מילים; %s%s' % (len(sw), cp.get('subtext_kind') or 'לא מסומנת', ('; ' + ' '.join(sbad)) if sbad else ''), where=where)
            ws = ws + sw
        w = W.get(cp.get('station'))
        if not w: c.add('N11', 'FAIL', 'לכתובית אין תחנה בסרט', str(cp.get('station')), where=where); continue
        t0 = w['t0'] + float(cp.get('offset', 0) or 0)
        dur = max(float(cp.get('dur', 0) or 0), len(ws) / CAP_WPS, CAP_MIN); t1 = t0 + dur
        c.add('N11', 'PASS' if w['t0'] - 1e-6 <= t0 and t1 <= w['t1'] + 1e-6 else 'FAIL', 'הכתובית בתוך חלון התחנה',
              '%.2f–%.2f בחלון %.2f–%.2f' % (t0, t1, w['t0'], w['t1']), where=where)
        r = shot_at(plan, (t0 + t1) / 2)
        if cp.get('scene_time'):
            c.add('N11', 'PASS' if r.get('scene_time') == cp['scene_time'] else 'WARN', 'שעת השוט שמתחת לכתובית',
                  '%s (צפוי %s)' % (r.get('scene_time'), cp['scene_time']), where=where)
        mode = cp.get('mode', 'caption')
        if mode == 'voice':
            prev = [x for x in sched if x['end'] <= t0 + 1e-6]
            over = [x for x in sched if x['start'] < t1 and x['end'] > t0]
            c.add('N11', 'WARN' if over else 'PASS', 'קול הדמות בלי קריינות מעליו', ', '.join('%s.%s' % (x['station'], x['sentence']) for x in over) or '—', where=where)
        out.append(dict(id=cp.get('id'), station=cp.get('station'), key=cp.get('key'), speaker=cp.get('speaker'), text=cp['text'], mode=mode,
                        **({'subtext': sub} if sub else {}),
                        start=round(t0, 2), end=round(t1, 2), shot=r['shot'], scene_time=r.get('scene_time'), source=cp.get('source'),
                        sound_event=cp.get('sound_event')))
    return out


def inserts_check(N, path, LV, measures, entry_ids, c):
    refs = LV.get('refs', {}); st_by_key = {s['key']: s for s in path['stations']}
    mvals = [(m['id'], float(m['value_amot'])) for m in measures if isinstance(m.get('value_amot'), (int, float))]
    for ins in N.get('inserts') or []:
        where = 'insert %s' % ins.get('id')
        tot = sum(len(words(x['text'])) for x in ins.get('sentences', []))
        mx = ins.get('max_words', MAX_WORDS)
        c.add('N12', 'PASS' if tot <= mx else 'FAIL', 'מילים בשוט/רצף עד %d' % mx, str(tot), where=where)
        ps = st_by_key.get(ins.get('key'))
        c.add('N12', 'PASS' if ps and ps['n'] == ins.get('station') else 'FAIL', 'תחנה תואמת את avoda_path', '%s ↔ %s' % (ins.get('key'), ps and ps['n']), where=where)
        if ins.get('entry_id'):
            c.add('N12', 'PASS' if ins['entry_id'] in entry_ids else 'FAIL', 'הערך קיים ב-entries/', ins['entry_id'], where=where)
        for k, x in enumerate(ins.get('sentences', []), 1):
            w2 = '%s.%d' % (where, k); ws = words(x['text']); srcs = x.get('sources') or []
            c.add('N12', 'PASS' if srcs else 'FAIL', 'יש מקור למשפט', x.get('source') or '—', where=w2)
            quotes = []
            for so in srcs:
                r = refs.get(so['ref'])
                if so.get('lashon') == 'אומת':
                    urls = {v for kk, v in (r or {}).items() if kk.startswith('url') and v}
                    if isinstance((r or {}).get('sefaria_check'), dict) and r['sefaria_check'].get('url'): urls.add(r['sefaria_check']['url'])
                    c.add('N12', 'PASS' if r and so.get('url') in urls else 'FAIL', 'לשון מאומתת וקישור: ' + so['ref'], so.get('url') or 'חסר', so['ref'], w2)
                    quotes += [v for kk, v in (r or {}).items() if kk.startswith('quote')]
                else:
                    c.add('N12', 'INFO', 'לשון לא אומתה: ' + so['ref'], '', so['ref'], w2)
            if quotes:
                pool = {skel(w) for t in quotes for w in words(t)}
                hit = sum(1 for w in ws if skel(w) in pool) / max(1, len(ws))
                c.add('N12', 'PASS' if hit >= 0.5 else 'WARN', 'קרוב ללשון המאומתת', '%.0f%%' % (100 * hit), where=w2)
            blood = [w for w in ws if norm(w) in BLOOD]
            c.add('N12', 'FAIL' if blood else 'PASS', 'אין אזכור דם', ' '.join(blood), where=w2)
            if ins.get('scene_time') != 'night' and any(_n(w) in NIGHT_W for w in ws):
                c.add('N12', 'WARN', 'מילת לילה בשוט שאינו לילה', ins.get('scene_time'), where=w2)
            for val, txt in parse_numbers(x['text']):
                ids = [i for i, v in mvals if abs(v - val) < 1e-3]
                c.add('N12', 'PASS' if ids else 'FAIL', 'מספר תואם מידה בקטלוג: ' + txt, '%.3f אמה = %s' % (val, ','.join(ids[:4]) or '—'), where=w2)


def vtt(sched, caps=()):
    ts = lambda s: '%02d:%02d:%06.3f' % (s // 3600, (s % 3600) // 60, s % 60)
    out = ['WEBVTT', '', 'NOTE קריינות "תמיד של שחר" – נוצר ב-tools/narration_sync.py מתוך data/narration_tamid_v1.json ו-data/tamid_film_plan.json', '']
    cues = [(x['start'], 0, x) for x in sched] + [(x['start'], 1, x) for x in caps]
    for _, kind, x in sorted(cues, key=lambda q: (q[0], q[1])):
        if kind == 0:
            out += ['n%02d-%d' % (x['station'], x['sentence']), '%s --> %s line:88%% position:50%% align:center' % (ts(x['start']), ts(x['end'])),
                    x['text'], '']
        else:   # T-596: כתובית קול – בראש המסך, עם שם הדובר (תג v של WebVTT)
            out += ['cap-%s' % x['id'], '%s --> %s line:8%% position:50%% align:center' % (ts(x['start']), ts(x['end'])),
                    ('<v %s>' % x['speaker'] if x.get('speaker') else '') + x['text']] + (['(%s)' % x['subtext']] if x.get('subtext') else []) + ['']
    return '\n'.join(out)


def report_html(c, sched, sug, meta):
    e = html.escape; col = {'PASS': '#2a7a3c', 'FAIL': '#b02a1e', 'WARN': '#b0751a', 'INFO': '#5a5a5a'}
    rows = ''.join('<tr><td style="color:%s"><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        col[i['status']], i['status'], i['id'], e(i.get('where') or ''), e(i['name']), e(i.get('detail') or ''), e(i.get('source') or ''))
        for i in sorted(c.items, key=lambda i: ['FAIL', 'WARN', 'INFO', 'PASS'].index(i['status'])))
    sr = ''.join('<tr><td>%s.%s</td><td>%.1f–%.1f</td><td>%.1f–%.1f</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        x['station'], x['sentence'], x['start'], x['end'], x['window'][0], x['window'][1], e(x['shot']), e(x['text']), e(x['source'] or ''))
        for x in sched)
    gr = ''.join('<tr><td>%d %s</td><td>%.2f</td><td>%.2f</td><td>%s</td></tr>' % (s['station'], e(s['key']), s['film_seconds_now'],
                 s['film_seconds_suggested'], 'כן' if s['narrated'] else '') for s in sug['stations'])
    return ('<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8"><title>סנכרון קריינות</title><style>body{font-family:sans-serif;'
            'background:#f6f0e2;color:#34281c;margin:16px}table{border-collapse:collapse;width:100%%;margin:12px 0}td,th{border:1px solid #cbbf9f;'
            'padding:3px 6px;font-size:13px;vertical-align:top}</style><h1>סנכרון קריינות – תמיד של שחר</h1><p>%s</p>'
            '<h2>בדיקות</h2><table><tr><th>מצב</th><th>סעיף</th><th>היכן</th><th>בדיקה</th><th>פירוט</th><th>מקור</th></tr>%s</table>'
            '<h2>לוח הקריינות (%.1f מילים לשנייה)</h2><table><tr><th>משפט</th><th>בסרט</th><th>חלון התחנה</th><th>שוט</th><th>נוסח</th><th>מקור</th></tr>%s</table>'
            '<h2>הצעת זמני מסך (סך הכול %.1f → %.1f; חסר %.1f)</h2><table><tr><th>תחנה</th><th>עכשיו</th><th>מוצע</th><th>קריינות</th></tr>%s</table></html>') % (
        e(meta), rows, meta_wps[0], sr, sug['total_now'], sug['total_suggested'], sug['over'], gr)


meta_wps = [WPS]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--narration', default=os.path.join(ROOT, 'data', 'narration_tamid_v1.json'))
    ap.add_argument('--plan', default=os.path.join(ROOT, 'data', 'tamid_film_plan.json'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'work', 'narration_sync'))
    ap.add_argument('--wps', type=float, default=WPS)
    ap.add_argument('--film-final', default=os.path.join(ROOT, 'data', 'narration_film_final.json'))
    ap.add_argument('--publish', action='store_true')
    A = ap.parse_args(argv); meta_wps[0] = A.wps
    N, plan = load(A.narration), load(A.plan)
    path, LV = load(os.path.join(ROOT, 'data', 'avoda_path.json')), load(os.path.join(ROOT, 'data', 'lashon_verified.json'))
    measures = load(os.path.join(ROOT, 'data', 'measures.json'))
    entry_ids = {f[:-5] for f in os.listdir(os.path.join(ROOT, 'entries')) if f.endswith('.json') and f not in ('schema.json', 'bundle.json')}
    c, sched, sug, missing = run(N, plan, path, LV, measures, entry_ids, A.wps)
    if A.film_final and os.path.exists(A.film_final): film_final_check(load(A.film_final), N, c)
    caps = captions(N, plan, station_windows(plan), LV, c, sched)
    inserts_check(N, path, LV, measures, entry_ids, c)
    # בדיקה חוזרת על התסריט בזמני המסך המוצעים
    P2 = retime(plan, station_windows(plan), sentences(N), sug, A.wps)
    c2, sched2, _, _ = run(N, P2, path, LV, measures, entry_ids, A.wps)
    sug['recheck_summary'] = c2.summary(); sug['recheck_problems'] = [i for i in c2.items if i['status'] in ('FAIL', 'WARN') and i['id'] == 'N8']
    sug['schedule_after_retime'] = sched2
    os.makedirs(A.out, exist_ok=True)
    meta = 'קריינות: %s · תסריט: %s (מודל %s) · %s' % (os.path.relpath(A.narration, ROOT).replace(os.sep, '/'), os.path.relpath(A.plan, ROOT).replace(os.sep, '/'), plan.get('model'), c.summary())
    rep = dict(tool='narration_sync', narration=os.path.relpath(A.narration, ROOT).replace(os.sep, '/'), plan=os.path.relpath(A.plan, ROOT).replace(os.sep, '/'), model=plan.get('model'),
               wps=A.wps, summary=c.summary(), checks=c.items, schedule=sched, captions=caps, suggested_timing=sug, stations_without_narration=missing,
               lashon='לשון הקריינות – כפי שנכתבה בקובץ הקריינות; ההשוואה ללשון המקור רק מול data/lashon_verified.json')
    json.dump(rep, open(os.path.join(A.out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(A.out, 'report.html'), 'w', encoding='utf-8').write(report_html(c, sched, sug, meta))
    open(os.path.join(A.out, 'narration.he.vtt'), 'w', encoding='utf-8').write(vtt(sched, caps))
    if A.publish:
        sched_doc = {k: rep[k] for k in ('tool', 'narration', 'plan', 'model', 'wps', 'summary', 'schedule', 'captions', 'suggested_timing',
                                          'stations_without_narration', 'lashon')}
        json.dump(sched_doc, open(os.path.join(ROOT, 'data', 'narration_schedule_tamid_v1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open(os.path.join(ROOT, 'player', 'narration_tamid_v1.he.vtt'), 'w', encoding='utf-8').write(vtt(sched, caps))
    for i in c.items:
        if i['status'] != 'PASS': print('%-5s %s %s | %s | %s %s' % (i['status'], i['id'], i.get('where') or '', i['name'], i.get('detail') or '', i.get('source') or ''))
    print('summary', c.summary(), '| suggested total %.1f (now %.1f, over %.1f) | after retime: %s' % (
        sug['total_suggested'], sug['total_now'], sug['over'], sug['recheck_summary']))
    for i in sug['recheck_problems']: print('  after retime: %s %s | %s | %s' % (i['status'], i.get('where'), i['name'], i['detail']))
    return 1 if c.summary().get('FAIL') else 0


if __name__ == '__main__':
    sys.exit(main())
