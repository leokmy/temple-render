#!/usr/bin/env python3
# lashon_audit.py – T-386 (הממציא, סבב לילה יז, 9.12.2026): מבקר "לא אומת".
#
# סורק את כל המקומות שבהם הפרויקט מסמן ציטוט או מספר הלכה כ"לא אומת" (גם "לא אומתה", "לא אומתו"):
#   data/sound_events.json, data/sound_map_cues.json, data/narration_*.json, שאר data/*.json (תכנית הסרט, מסלול העבודה...),
#   entries/*.json (בלי bundle.json – הוא איחוד), וההערות בכלים (tools/*.py, tools/model_builds/*.py).
# לכל מופע מזהה את המקור הקרוב (מסכת/ספר + פרק,משנה/דף; רמב"ם + הלכות + פרק,הלכה) ומקבץ לרשימה אחת,
#   ממוינת לפי מספר המופעים ואחר כך לפי המקור.
# מצליב עם data/lashon_verified.json: מקור שכבר אומת (refs) ועדיין מסומן "לא אומת" – אזהרה "לסנכרן"
#   (ייתכן שאומת רק חלק מן המשנה – על סוכן המקורות להכריע ולתקן את הסימון או להשאירו בצירוף "חלק").
# מופע "לא אומת(ה) מחדש" – הלשון נבדקה בסבב קודם ולא נקראה שוב: נרשם בנפרד ("לאמת מחדש"), אינו מעכב.
# FAIL: ערך בסטטוס "נבדק" שבשדה לשון המקור שלו (quote / quote_short / quote_from בשרשרת, במחלוקות ובהלכות)
#   כתוב "לא אומת" (לא "מחדש") – כלומר ערך שנבדק מציג לשון שלא אומתה. (חוזה הסבב: ציטוט ממקור פתוח עם קישור.)
#
# פלט: work/lashon_audit/report.json, work/lashon_audit/report.md; ורק עם --write גם data/lashon_queue.json (תור עבודה לסוכן ג).
# שימוש: python3 -I tools/lashon_audit.py [--root .] [--out work/lashon_audit] [--write [--queue data/lashon_queue.json]]
# T-1124 (סוכן ג, תחנה 3): ברירת המחדל היא מצב בדיקה – הכלי אינו כותב לתוך המאגר (data/lashon_queue.json), כדי שהרצה
#   כבדיקה לא תשאיר שינוי לא מוטמע שחוסם git pull --rebase. הבדיקה עצמה, הדוח וקוד היציאה זהים בשני המצבים;
#   במצב בדיקה נדפסת שורת מידע אם התור שבמאגר אינו מעודכן. --no-queue נשאר לתאימות (אין לו השפעה: כך ממילא ברירת המחדל).
# קוד יציאה 1 אם יש FAIL.
import os, re, sys, json, glob, argparse, collections, datetime, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MARK = re.compile(r'לא\s+אומת(?:ה|ו)?(?![א-ת])')
AGAIN = re.compile(r'^\s*(?:מחדש|שוב)')

TRACTATES = ['ראש השנה', 'בבא קמא', 'בבא מציעא', 'בבא בתרא', 'מועד קטן', 'עבודה זרה',
             'ברכות', 'שבת', 'עירובין', 'פסחים', 'שקלים', 'יומא', 'סוכה', 'ביצה', 'תענית', 'מגילה', 'חגיגה',
             'יבמות', 'כתובות', 'נדרים', 'נזיר', 'סוטה', 'גיטין', 'קידושין', 'סנהדרין', 'מכות', 'שבועות', 'עדויות',
             'אבות', 'הוריות', 'זבחים', 'מנחות', 'חולין', 'בכורות', 'ערכין', 'תמורה', 'כריתות', 'מעילה', 'תמיד',
             'מידות', 'קנים', 'כלים', 'אהלות', 'נגעים', 'פרה', 'טהרות', 'מקואות', 'נדה', 'ידים']
BIBLE = ['דברי הימים א', 'דברי הימים ב', 'מלכים א', 'מלכים ב', 'שמואל א', 'שמואל ב',
         'בראשית', 'שמות', 'ויקרא', 'במדבר', 'דברים', 'תהלים', 'תהילים', 'ישעיהו', 'ישעיה', 'ירמיהו', 'יחזקאל',
         'עזרא', 'נחמיה', 'יואל', 'מלאכי', 'משלי']
MISHNAH_ONLY = {'תמיד', 'מידות', 'כלים', 'אבות', 'עדויות', 'פרה', 'נגעים', 'קנים', 'אהלות', 'טהרות', 'מקואות', 'ידים'}
STOP = {'של', 'את', 'על', 'לא', 'זה', 'הם', 'כל', 'אל', 'מן', 'גם', 'שם', 'עם', 'או', 'אך', 'כי', 'הן', 'בו', 'בה'}

_books = '|'.join(sorted((re.escape(b) for b in TRACTATES + BIBLE), key=len, reverse=True))
NUM = r'[א-ת]{1,3}["\'׳״]?'
REF = re.compile(
    r'(?P<rambam>רמב"ם\s+(?:הלכות\s+)?(?P<hil>[א-ת]+(?:\s+[א-ת]+){0,2}?))\s+(?P<rc>[א-ת]{1,3})(?![א-ת])'
    r'(?:\s*[,:]\s*(?P<rh>[א-ת]{1,3}(?:\s*[–-]\s*[א-ת]{1,3})?)(?![א-ת]))?'
    r'|(?<![א-ת])(?P<book>' + _books + r')\s+(?P<c>[א-ת]{1,3})\s*[,:]\s*(?P<h>[א-ת]{1,3}(?:\s*[–-]\s*[א-ת]{1,3})?)(?![א-ת])')

GEM = dict(zip('אבגדהוזחטיכלמנסעפצקרשת', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400]))


def gem(w):
    """ערך מספר עברי (טו, טז, קעו); None אם אינו בצורת מספר (אותיות שאינן בסדר יורד)."""
    w = w.replace('ך', 'כ').replace('ם', 'מ').replace('ן', 'נ').replace('ף', 'פ').replace('ץ', 'צ')
    if not w or any(c not in GEM for c in w):
        return None
    v = [GEM[c] for c in w]
    if any(a < b for a, b in zip(v, v[1:])) and w not in ('טו', 'טז'):
        return None
    return sum(v)


def clean_range(h):
    """'א–משמ' ← 'א'; 'ד–ו' נשאר; טווח שאינו עולה – נחתך."""
    h = re.sub(r'\s+', '', h)
    if '–' in h or '-' in h:
        a, b = re.split('[–-]', h, maxsplit=1)
        ga, gb = gem(a), gem(b)
        if ga is None or gb is None or gb <= ga or b in STOP:
            return a
    return h


def norm(s):
    return s.replace('״', '"').replace('׳', "'").replace('־', '-')


def find_refs(text):
    """רשימת (start, end, ref, group) לכל מראה מקום בטקסט."""
    out = []
    t = norm(text)
    for m in REF.finditer(t):
        if m.group('rambam'):
            ch = m.group('rc')
            if ch in STOP or gem(ch) is None:
                continue
            hil = m.group('hil')
            grp = f'רמב"ם {hil} {ch}'
            ref = grp + (',' + clean_range(m.group('rh')) if m.group('rh') else '')
        else:
            if m.group('c') in STOP or gem(m.group('c')) is None or gem(clean_range(m.group('h')).split('–')[0]) is None:
                continue
            grp = f"{m.group('book')} {m.group('c')}"
            ref = f"{grp},{clean_range(m.group('h'))}"
        out.append((m.start(), m.end(), ref, grp))
    return out


def ref_variants(key):
    """מפתח של lashon_verified ('יומא ג,א (כח,א)', 'רמב"ם תמידין ומוספין א,י–יא') ← צורות מנורמלות."""
    k = norm(key)
    vs = set()
    for part in [re.sub(r'\s*\(.*?\)\s*', ' ', k).strip()] + re.findall(r'\((.*?)\)', k):
        part = part.strip()
        if not part:
            continue
        if not re.match(r'^(?:רמב"ם|' + _books + ')', part):   # '(כח,א)' – דף של אותה מסכת
            book = re.match(r'^(.*?)\s+[א-ת]{1,3},', k)
            if not book:
                continue
            part = book.group(1) + ' ' + part
        vs.add(part)
        m = re.match(r'^(.*,)([א-ת]{1,4})\s*[–-]\s*([א-ת]{1,4})$', part)
        if m:
            vs.add(m.group(1) + m.group(2))
            vs.add(m.group(1) + m.group(3))
    return vs


def load_verified(path):
    try:
        d = json.load(open(path, encoding='utf-8'))
    except Exception:
        return {}, {}
    ver = {}
    for k, v in (d.get('refs') or {}).items():
        for x in ref_variants(k):
            ver[x] = {'key': k, 'url': (v or {}).get('url'), 'quote': (v or {}).get('quote')}
    notv = {}
    for k, v in (d.get('not_verified') or {}).items():
        for x in ref_variants(k) | {norm(k)}:
            notv[x] = v
    return ver, notv


def verified_key(ref, ver):
    """מפתח ב-lashon_verified אם המקור אומת; בטווח (ג,ו–ז) – רק אם שני הקצוות אומתו."""
    if not ref:
        return None
    if ref in ver:
        return ver[ref]['key']
    m = re.match(r'^(.*,)([א-ת]{1,3})–([א-ת]{1,3})$', ref)
    if m and m.group(1) + m.group(2) in ver and m.group(1) + m.group(3) in ver:
        return ver[m.group(1) + m.group(2)]['key'] + ' + ' + ver[m.group(1) + m.group(3)]['key']
    return None


def wikisource_url(ref):
    m = re.match(r'^(' + _books + r') ([א-ת]{1,3}),([א-ת]{1,3})$', ref)
    if not m or m.group(1) in BIBLE:
        return None
    book, c, h = m.groups()
    if book not in MISHNAH_ONLY and h in ('א', 'ב'):
        return None    # אולי דף ועמוד – לא מנחשים
    return 'https://he.wikisource.org/wiki/' + urllib.parse.quote(f'משנה_{book.replace(" ", "_")}_{c}_{h}')


LASHON_KEYS = {'quote', 'quote_short', 'quote_from', 'lashon'}


def walk(o, path, parent=None):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, path + [k], o)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, path + [i], parent)
    elif isinstance(o, str):
        yield path, o, parent


LABEL_Q = '"\'״”“׳'


def occurrences(text):
    for m in MARK.finditer(text):
        # לילה לז (סוכן ג, T-775): "לא אומת" כשם תווית בתוך מרכאות בדיוק ("לא אומת" / 'לא אומת') – אזכור של התווית
        #   (בכלים: ערך סטטוס; בהערות: 'מסומן "לא אומת"'), ולא סימון של לשון מקור. אינו נספר.
        if m.start() > 0 and m.end() < len(text) and text[m.start() - 1] in LABEL_Q and text[m.end()] in LABEL_Q:
            continue
        yield m


def classify(text, m):
    after = text[m.end():m.end() + 12]
    if AGAIN.match(after):
        return 'לאמת מחדש'
    before = text[max(0, m.start() - 60):m.start()]
    if 'מספר' in before or 'מספרי ההלכות' in before:
        return 'מספר הלכה'
    if 'ייחוס' in before:
        return 'ייחוס'
    return 'לשון'


def locate(text, m, fallback='', ver=None):
    """המקור הקרוב: האחרון שלפני הסימון (עד 260 תווים), אחרת הראשון שאחריו (עד 80), אחרת בטקסט כולו, אחרת ב-fallback."""
    refs = find_refs(text)
    # "לא אומת: יומא כה,א, רמב"ם ..." (רשימה אחרי נקודתיים, כמו "אומת: X | לא אומת: Y") – הסימון חל על מה שאחריו,
    #   עד הקו המפריד הבא; לוקחים את הראשון שלא אומת ברשימה (T-399, סוכן ג, לילה יח).
    if re.match(r'\s*:', text[m.end():m.end() + 3]):
        stop = text.find('|', m.end())
        stop = len(text) if stop < 0 else stop
        lst = [r for r in refs if m.end() <= r[0] < stop]
        if lst:
            unv = [r for r in lst if not verified_key(r[2], ver or {})]
            return (unv or lst)[0]
    before = [r for r in refs if r[1] <= m.start() and m.start() - r[1] <= 260]
    if before:
        return before[-1]
    after = [r for r in refs if r[0] >= m.end() and r[0] - m.end() <= 80]
    if after:
        return after[0]
    if refs:
        return refs[0]
    fr = find_refs(fallback or '')
    if not fr:
        return None
    unv = [r for r in fr if not verified_key(r[2], ver or {})]
    return (unv or fr)[0]


def snippet(text, m, w=110):
    s = text[max(0, m.start() - w):m.end() + 30].replace('\n', ' ')
    return ('…' if m.start() > w else '') + s.strip() + ('…' if m.end() + 30 < len(text) else '')


FALLBACK_KEYS = ('ref', 'refs', 'src', 'source', 'sources', 'lashon_ref', 'lashon_refs', 'lashon_src', 'who', 'title')


def scan(root, ver=None):
    items, fails = [], []
    data_files = sorted(glob.glob(os.path.join(root, 'data', '*.json')))
    # לילה כה (סוכן ג, T-399): גם דוחות נגזרים – הם מעתיקים את הקשר "לא אומת" מקבצים אחרים, ונספרו פעמיים
    skip = {'lashon_verified.json', 'lashon_queue.json', 'lashon_unattributed.json', 'quote_check.json'}
    entry_files = sorted(f for f in glob.glob(os.path.join(root, 'entries', '*.json'))
                         if os.path.basename(f) not in ('bundle.json', 'schema.json'))
    for f in data_files + entry_files:
        if os.path.basename(f) in skip:
            continue
        rel = os.path.relpath(f, root).replace(os.sep, '/')
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception as e:
            items.append({'file': rel, 'path': '', 'kind': 'שגיאת קריאה', 'ref': None, 'group': 'ללא מקור מזוהה',
                          'context': str(e)})
            continue
        is_entry = rel.startswith('entries')
        status = d.get('status') if isinstance(d, dict) else None
        for path, s, parent in walk(d, []):
            for m in occurrences(s):
                fb = ''
                if isinstance(parent, dict):
                    fb = ' ; '.join(json.dumps(parent.get(k, ''), ensure_ascii=False) for k in FALLBACK_KEYS)
                loc = locate(s, m, fb, ver)
                kind = classify(s, m)
                key = path[-1] if path and isinstance(path[-1], str) else (path[-2] if len(path) > 1 else '')
                it = {'file': rel, 'path': '/'.join(map(str, path)), 'kind': kind,
                      'ref': loc[2] if loc else None, 'group': loc[3] if loc else 'ללא מקור מזוהה',
                      'context': snippet(s, m)}
                if is_entry:
                    it['entry_status'] = status
                    if status == 'נבדק' and key in LASHON_KEYS and kind != 'לאמת מחדש':
                        it['fail'] = True
                        fails.append({'file': rel, 'path': it['path'], 'ref': it['ref'],
                                      'quote': (parent or {}).get('quote_short') or (parent or {}).get('quote'),
                                      'why': 'ערך בסטטוס "נבדק" מציג לשון מקור שסומנה "לא אומת"', 'context': it['context']})
                items.append(it)
    me = {'lashon_audit.py', 'test_lashon_audit.py', 'lashon_refs.py', 'verify_quote.py', 'test_verify_quote.py', 'fetch_texts.py', 'tamid_continuity.py', 'test_tamid_continuity.py', 'continuity_strip.py'}  # כלי הבקרה עצמם
    for f in sorted(glob.glob(os.path.join(root, 'tools', '*.py')) + glob.glob(os.path.join(root, 'tools', 'model_builds', '*.py'))):
        if os.path.basename(f) in me:
            continue
        rel = os.path.relpath(f, root).replace(os.sep, '/')
        lines = open(f, encoding='utf-8', errors='replace').read().split('\n')
        for i, line in enumerate(lines):
            for m in occurrences(line):
                ctx = line if find_refs(line[:m.start()]) else (lines[i - 1] + '\n' + line if i else line)
                mm = MARK.search(ctx, len(ctx) - len(line) + m.start()) if ctx != line else m
                loc = locate(ctx, mm)
                items.append({'file': rel, 'path': f'line {i + 1}', 'line': i + 1, 'kind': classify(ctx, mm),
                              'ref': loc[2] if loc else None, 'group': loc[3] if loc else 'ללא מקור מזוהה',
                              'context': snippet(ctx, mm)})
    return items, fails


# T-817(ג) (סוכן ג, לילה לט): המונה הראשי סופר רק עבודה פתוחה. שני סוגים נספרים בנפרד:
#   "הערת גישה" – sources_checked/<n>/access בערכים: תיעוד היסטורי שהאתר היה חסום בסבב מסוים (לא סימון ציטוט);
#   "מחרוזת קוד" – tools/*.py ושדות תווית שהכלים כותבים (lashon/rules ברמה העליונה של data/*.json): תוויות סטטוס, לא סימון.
STATUS_KEYS = {'lashon', 'rules'}


def category(it):
    if it['file'].startswith('tools/'):
        return 'מחרוזת קוד'
    parts = it.get('path', '').split('/')
    if it['file'].startswith('data/') and parts and parts[0] in STATUS_KEYS and len(parts) == 1:
        return 'מחרוזת קוד'
    if len(parts) >= 3 and parts[0] == 'sources_checked' and parts[-1] == 'access':
        return 'הערת גישה'
    return 'פתוח'


def build(root, verified_path):
    ver, notv = load_verified(verified_path)
    items, fails = scan(root, ver)
    for it in items:
        it['category'] = category(it)
    sync = []
    for it in items:
        r = it['ref']
        vk = verified_key(r, ver)
        if vk and it['kind'] != 'לאמת מחדש':
            it['verified_as'] = vk
            sync.append(it)
    groups = collections.OrderedDict()
    for it in items:
        g = groups.setdefault(it['group'], {'group': it['group'], 'count': 0, 'refs': collections.Counter(),
                                            'files': collections.Counter(), 'kinds': collections.Counter()})
        g['count'] += 1
        g['refs'][it['ref'] or '—'] += 1
        g['files'][it['file']] += 1
        g['kinds'][it['kind']] += 1
    glist = sorted(groups.values(), key=lambda g: (-g['count'], g['group']))
    for g in glist:
        g['refs'] = dict(g['refs'].most_common())
        g['files'] = dict(g['files'].most_common())
        g['kinds'] = dict(g['kinds'])
    # תור לסוכן המקורות: מראה מקום מלא ← כמה מופעים, איפה, האם כבר אומת, קישור מוצע
    q = collections.OrderedDict()
    for it in items:
        if not it['ref']:
            continue
        e = q.setdefault(it['ref'], {'ref': it['ref'], 'group': it['group'], 'count': 0, 'kinds': collections.Counter(),
                                      'files': collections.Counter(), 'already_verified': bool(verified_key(it['ref'], ver)),
                                      'action': None, 'url': None, 'blocking': False, 'note': notv.get(it['ref'])})
        e['count'] += 1
        e['kinds'][it['kind']] += 1
        e['files'][it['file']] += 1
        e['blocking'] = e['blocking'] or bool(it.get('fail'))
    queue = []
    for e in q.values():
        if e['already_verified']:
            e['action'] = 'לסנכרן – אומת ב-lashon_verified; לתקן את הסימון במקומות הרשומים (או לציין איזה חלק לא אומת)'
            e['url'] = (ver.get(e['ref']) or ver.get(re.sub(r'–.*$', '', e['ref'])) or {}).get('url')
        elif set(e['kinds']) == {'לאמת מחדש'}:
            e['action'] = 'לאמת מחדש ולרשום ב-lashon_verified'
            e['url'] = wikisource_url(e['ref'])
        else:
            e['action'] = 'לאמת מול מקור פתוח (ויקיטקסט / mishnah.org), עד 25 מילים, ולרשום ב-lashon_verified'
            e['url'] = wikisource_url(e['ref'])
        e['kinds'] = dict(e['kinds'])
        e['files'] = dict(e['files'].most_common())
        queue.append(e)
    queue.sort(key=lambda e: (not e['blocking'], e['already_verified'], -e['count'], e['ref']))
    for i, e in enumerate(queue, 1):
        e['priority'] = i
    summary = {'occurrences': len(items), 'sources': len(q), 'groups': len(glist),
               'no_source': sum(1 for it in items if not it['ref']),
               'reverify': sum(1 for it in items if it['kind'] == 'לאמת מחדש'),
               'sync_warnings': len(sync), 'sync_refs': len({it['ref'] for it in sync}),
               'open': sum(1 for it in items if it['category'] == 'פתוח'),
               'access_notes': sum(1 for it in items if it['category'] == 'הערת גישה'),
               'code_strings': sum(1 for it in items if it['category'] == 'מחרוזת קוד'),
               'fail': len(fails), 'status': 'FAIL' if fails else ('WARN' if sync else 'PASS'),
               'by_kind': dict(collections.Counter(it['kind'] for it in items)),
               'by_file': dict(collections.Counter(it['file'] for it in items).most_common())}
    return {'summary': summary, 'groups': glist, 'fails': fails, 'sync': sync, 'items': items, 'queue': queue}


def write_md(rep, p):
    s = rep['summary']
    L = ['# מבקר "לא אומת" – T-386', '',
         f"תאריך: {datetime.date.today().isoformat()} · סטטוס: **{s['status']}** · מופעים: {s['occurrences']} · "
         f"מקורות: {s['sources']} · בלי מקור מזוהה: {s['no_source']} · לאמת מחדש: {s['reverify']} · "
         f"לסנכרן: {s['sync_warnings']} מופעים ב-{s['sync_refs']} מקורות · FAIL: {s['fail']}", '',
         f"**פתוחים: {s['open']}** · הערות גישה היסטוריות: {s['access_notes']} · מחרוזות קוד: {s['code_strings']} (T-817)", '']
    if rep['fails']:
        L += ['## FAIL – ערך "נבדק" עם לשון מקור שלא אומתה', '', '| קובץ | שדה | מקור | לשון |', '|---|---|---|---|']
        for f in rep['fails']:
            L.append(f"| {f['file']} | {f['path']} | {f['ref'] or '—'} | {(f['quote'] or '').replace('|', '/')} |")
        L.append('')
    L += ['## לפי מקור (מסכת/פרק), לפי מספר המופעים', '', '| מקור | מופעים | מראי מקום | סוגים |', '|---|---|---|---|']
    for g in rep['groups']:
        refs = ', '.join(f'{k} ({v})' for k, v in list(g['refs'].items())[:6])
        L.append(f"| {g['group']} | {g['count']} | {refs} | {', '.join(f'{k} {v}' for k, v in g['kinds'].items())} |")
    L += ['', '## לסנכרן – אומת ב-lashon_verified ועדיין מסומן "לא אומת"', '', '| מקור | קובץ | מקום | הקשר |', '|---|---|---|---|']
    for it in rep['sync']:
        L.append(f"| {it['ref']} | {it['file']} | {it['path']} | {it['context'][:140].replace('|', '/')} |")
    L += ['', '## תור לסוכן המקורות (data/lashon_queue.json) – 25 הראשונים', '', '| # | מקור | מופעים | פעולה |', '|---|---|---|---|']
    for e in rep['queue'][:25]:
        L.append(f"| {e['priority']} | {e['ref']} | {e['count']} | {e['action']} |")
    open(p, 'w', encoding='utf-8').write('\n'.join(L) + '\n')


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--out', default=None)
    ap.add_argument('--queue', default=None)
    ap.add_argument('--no-queue', action='store_true', help='תאימות לאחור – אינו כותב את התור (כך גם ברירת המחדל)')
    ap.add_argument('--write', action='store_true', help='T-1124: לכתוב את תור העבודה (data/lashon_queue.json או --queue)')
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    out = a.out or os.path.join(root, 'work', 'lashon_audit')
    os.makedirs(out, exist_ok=True)
    rep = build(root, os.path.join(root, 'data', 'lashon_verified.json'))
    rep['tool'] = 'lashon_audit (T-386)'
    rep['generated'] = datetime.date.today().isoformat()
    json.dump(rep, open(os.path.join(out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    write_md(rep, os.path.join(out, 'report.md'))
    qp = a.queue or os.path.join(root, 'data', 'lashon_queue.json')
    qdoc = {'tool': 'lashon_audit (T-386)', 'generated': rep['generated'], 'for': 'סוכן ג – מקורות וקריינות',
            'note': 'תור עבודה: כל מראה מקום שמסומן "לא אומת" במאגר, לפי עדיפות (FAIL ← לא אומת ← לסנכרן). '
                    'אחרי אימות – לרשום ב-data/lashon_verified.json ולהריץ שוב את tools/lashon_audit.py --write.',
            'summary': rep['summary'], 'queue': rep['queue']}
    stale = None
    if a.write and not a.no_queue:   # T-1124: כתיבה לתוך המאגר רק בבקשה מפורשת
        json.dump(qdoc, open(qp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    else:                            # מצב בדיקה: לא כותבים; רק מודיעים אם התור שבמאגר התיישן
        try:
            cur = json.load(open(qp, encoding='utf-8'))
            stale = cur.get('queue') != qdoc['queue'] or cur.get('summary') != qdoc['summary']
        except (OSError, ValueError):
            stale = True
    s = rep['summary']
    print(f"lashon_audit: {s['status']} – {s['occurrences']} מופעים, {s['sources']} מקורות, לסנכרן {s['sync_warnings']} "
          f"({s['sync_refs']} מקורות), לאמת מחדש {s['reverify']}, FAIL {s['fail']}")
    print(f"  T-817: פתוחים {s['open']} · הערות גישה היסטוריות {s['access_notes']} · מחרוזות קוד {s['code_strings']}")
    if stale:
        print('  T-1124: מצב בדיקה – התור (' + os.path.basename(qp) + ') לא נכתב ואינו מעודכן; לעדכון: --write')
    for f in rep['fails']:
        print('FAIL', f['file'], f['path'], f['ref'])
    return 1 if rep['fails'] else 0


if __name__ == '__main__':
    sys.exit(main())
