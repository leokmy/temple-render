#!/usr/bin/env python3
# tour_source.py – T-1087 (סוכן ב, סבב "תחנה 2", 10.12.2026): הכנת מקור דף הסיור לשמירה במאגר.
# **מצב:** דף הבסיס (index.html של גרסה 47) אינו במאגר ואין אליו גישה מהתחנה, ואי אפשר לשחזר אותו מן הקוד שבמאגר:
#          tools/tour_r42..r48 הם עריכות מעל דף קיים, והדף שמתחת לגרסה 42 לא נשמר. לכן המקור עצמו **לא נוסף** – לא ממציאים דף.
#          הכלי הזה מוכן לרגע שיהיה קובץ: מריצים אותו פעם אחת על index.html האמיתי, והפלט מותר במאגר.
# מה הכלי עושה:
#   strip   – מרוקן את ה-bundle ואת המידות המוטמעים (נבנים מחדש מ-entries/ ומ-data/measures.json), ומחליף כל data: URI של
#             תמונה / קול / וידאו / גופן בסימון קצר עם טביעת sha1 (הקבצים שייכים לדף המפורסם, לא למאגר).
#   check   – בודק שהמקור מותר במאגר: בלי גופן מוטמע, בלי base64 ארוך, בלי bundle מוטמע; יוצא 1 אם לא.
#   restore – מטמיע מחדש את ה-bundle ואת המידות (המדיה נשארת מסומנת – היא מגיעה מקובצי הדף).
# שימוש: python3 -I tools/tour_source.py strip <index.html> player/tour/index.src.html
#        python3 -I tools/tour_source.py check player/tour/index.src.html
#        python3 -I tools/tour_source.py restore player/tour/index.src.html <תיקיית פלט>   (צריך <פלט>/entries_bundle.json)
# אחרי restore אפשר להריץ עליו tools/tour_rNN.py כרגיל (השורות entriesFallback / measuresFallback נשמרות במקומן).
import os, re, sys, json, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMBED = ('entriesFallback', 'measuresFallback')
HEAD = '<script type="application/json" id="%s">'
EMPTY = HEAD + '{}</script>'
DATA_RE = re.compile(r'data:((?:image|audio|video|font)/[\w.+-]+|application/(?:x-font-[\w-]+|font-[\w-]+|vnd\.ms-fontobject|octet-stream))((?:;[\w=.-]+)*);base64,([A-Za-z0-9+/=]{24,})')
MARK_RE = re.compile(r'data:([\w./+-]+);stripped,(\d+)-([0-9a-f]{12})')
LONG_B64 = re.compile(r'[A-Za-z0-9+/=]{1500,}')
FONT_MIME = re.compile(r'^(font/|application/(x-font|font|vnd\.ms-fontobject))')
MAX_BYTES = 1_500_000


def strip(html):
    """-> (source, report). The embedded JSON lines become empty; every media data: URI becomes data:<mime>;stripped,<bytes>-<sha1>."""
    rep = {'bytes_in': len(html.encode('utf-8')), 'embedded': {}, 'media': [], 'fonts_embedded': 0}
    L = html.split('\n')
    for i, line in enumerate(L):
        for k in EMBED:
            if line.startswith(HEAD % k):
                rep['embedded'][k] = len(line.encode('utf-8')); L[i] = EMPTY % k
    def one(m):
        mime, b64 = m.group(1), m.group(3)
        if FONT_MIME.match(mime): rep['fonts_embedded'] += 1
        n = len(b64) * 3 // 4; h = hashlib.sha1(b64.encode('ascii')).hexdigest()[:12]
        rep['media'].append({'mime': mime, 'bytes': n, 'sha1': h})
        return 'data:%s;stripped,%d-%s' % (mime, n, h)
    src = DATA_RE.sub(one, '\n'.join(L))
    m = re.search(r'גרסה (\d+)', src)
    rep.update(version=int(m.group(1)) if m else None, bytes_out=len(src.encode('utf-8')), font_face=src.count('@font-face'))
    return src, rep


def check(src):
    """-> list of problems (empty = the source may be committed)."""
    bad = []
    if DATA_RE.search(src): bad.append('נשאר data: URI של מדיה או גופן – להריץ strip')
    if LONG_B64.search(src): bad.append('נשאר רצף base64 ארוך (1,500 תווים ומעלה)')
    for k in EMBED:
        n = sum(1 for line in src.split('\n') if line.startswith(HEAD % k))
        if n != 1: bad.append('שורת %s: נמצאו %d (צריך אחת, בתחילת שורה)' % (k, n))
        elif (EMPTY % k) not in src.split('\n'): bad.append('%s אינו ריק – ה-bundle נבנה מ-entries/, לא נשמר במקור' % k)
    if any(FONT_MIME.match(m.group(1)) for m in MARK_RE.finditer(src)) and '@font-face' in src:
        bad.append('הדף מטמיע גופן ב-@font-face (הוסר, אך הדף תלוי בו) – "דורש את מיכאל": גופנים אסורים במאגר')
    if re.search(r'url\([\'"]?[^)\'"]+\.(woff2?|ttf|otf|eot)\b', src): bad.append('הדף מפנה לקובץ גופן מקומי – אסור להוסיף אותו למאגר')
    if len(src.encode('utf-8')) > MAX_BYTES: bad.append('המקור גדול מ-%d בייט' % MAX_BYTES)
    return bad


def restore(src, bundle, measures):
    """embed the bundle and the measures again; the lines keep their place (tour_rNN.main finds them by their start)."""
    L = src.split('\n'); done = 0
    for i, line in enumerate(L):
        for k, d in (('entriesFallback', bundle), ('measuresFallback', measures)):
            if line.startswith(HEAD % k):
                L[i] = (HEAD % k) + json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'; done += 1
    assert done == 2, ('שורות ההטמעה', done)
    return '\n'.join(L)


if __name__ == '__main__':
    a = sys.argv[1:]
    rd = lambda p: open(p, encoding='utf-8').read()
    if len(a) == 3 and a[0] == 'strip':
        src, rep = strip(rd(a[1])); bad = check(src)
        os.makedirs(os.path.dirname(os.path.abspath(a[2])), exist_ok=True)
        open(a[2], 'w', encoding='utf-8', newline='\n').write(src)
        print(json.dumps(rep, ensure_ascii=False, indent=1)); print('\n'.join('FAIL ' + b for b in bad) or 'OK – מותר במאגר')
        sys.exit(1 if bad else 0)
    if len(a) == 2 and a[0] == 'check':
        bad = check(rd(a[1])); print('\n'.join('FAIL ' + b for b in bad) or 'OK – מותר במאגר'); sys.exit(1 if bad else 0)
    if len(a) == 3 and a[0] == 'restore':
        bun = json.load(open(os.path.join(a[2], 'entries_bundle.json'), encoding='utf-8'))
        meas = json.load(open(os.path.join(ROOT, 'data', 'measures.json'), encoding='utf-8'))
        open(os.path.join(a[2], 'index.html'), 'w', encoding='utf-8', newline='\n').write(restore(rd(a[1]), bun, meas))
        print('ok', len(bun['entries']), 'entries'); sys.exit(0)
    print(__doc__ or 'שימוש: tour_source.py strip|check|restore – ראו ראש הקובץ'); sys.exit(2)
