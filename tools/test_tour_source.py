#!/usr/bin/env python3
# test_tour_source.py – T-1087: בדיקת tools/tour_source.py על דף מדומה (דף הסיור האמיתי אינו במאגר).
import os, sys, json, base64, importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, 'tools', name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
ts = _load('tour_source')
OK = FAIL = 0
def case(name, ok):
    global OK, FAIL
    print(('PASS ' if ok else 'FAIL ') + name); OK += bool(ok); FAIL += (not ok)

b64 = lambda n, seed: base64.b64encode(bytes((i * seed) % 251 for i in range(n))).decode()
BUN = {'count': 2, 'model_index': {'a__': 'x'}, 'model_all': {}, 'entries': {'x': {'title': 'ערך </script> בדיקה'}, 'y': {'title': 'ב'}}}
MEAS = {'m1': {'id': 'm1', 'value_amot': 10}}
def page(font=False):
    return '\n'.join([
        '<meta charset="utf-8">', '<style>', '#a{background:url(data:image/png;base64,' + b64(4000, 3) + ')}',
        ('@font-face{font-family:X;src:url(data:font/woff2;base64,' + b64(3000, 5) + ')}' if font else ''), '</style>',
        '<div id="view"></div>', '<p>(גרסה 47 · 10.12.2026 – חדש: ...)</p>',
        '<img src="data:image/jpeg;base64,' + b64(2500, 7) + '"><audio src="data:audio/mpeg;base64,' + b64(2600, 11) + '"></audio>',
        '<img src="data:image/svg+xml;utf8,<svg/>">',
        ts.HEAD % 'entriesFallback' + json.dumps(BUN, ensure_ascii=False).replace('</', '<\\/') + '</script>',
        ts.HEAD % 'measuresFallback' + json.dumps(MEAS) + '</script>',
        '<script type="module">', 'const K="תקעו והריעו ותקעו";', '</script>', ''])

p = page(); src, rep = ts.strip(p)
case('strip: שלושת קובצי המדיה סומנו, עם גודל וטביעה', len(rep['media']) == 3 and all(m['bytes'] > 1000 and len(m['sha1']) == 12 for m in rep['media']))
case('strip: ה-bundle והמידות רוקנו, והשורות במקומן', rep['embedded'].keys() == set(ts.EMBED) and all((ts.EMPTY % k) in src.split('\n') for k in ts.EMBED)
     and len(src.split('\n')) == len(p.split('\n')))
case('strip: הקוד והטקסט לא נגעו', 'const K="תקעו והריעו ותקעו";' in src and 'data:image/svg+xml;utf8,<svg/>' in src and rep['version'] == 47)
case('strip: המקור קטן בהרבה', rep['bytes_out'] < rep['bytes_in'] / 5)
case('check: הדף המלא נפסל', len(ts.check(p)) >= 2)
case('check: המקור המרוקן מותר', ts.check(src) == [])
case('strip: אינו משנה מקור שכבר רוקן', ts.strip(src)[0] == src)
out = ts.restore(src, BUN, MEAS)
line = [l for l in out.split('\n') if l.startswith(ts.HEAD % 'entriesFallback')][0]
back = json.loads(line[len(ts.HEAD % 'entriesFallback'):-len('</script>')].replace('<\\/', '</'))
case('restore: ה-bundle חוזר כמות שהוא, ו-"</" מוגן', back == BUN and '</script> בדיקה' not in line)
case('restore: המידות חוזרות, והמדיה נשארת מסומנת', (ts.HEAD % 'measuresFallback' + json.dumps(MEAS, separators=(',', ':')) + '</script>') in out and ';stripped,' in out)
src2, rep2 = ts.strip(page(font=True)); bad2 = ts.check(src2)
case('גופן מוטמע: נספר, הוסר מן המקור, ו-check מדווח "דורש את מיכאל"', rep2['fonts_embedded'] == 1 and 'font/woff2;base64' not in src2 and any('גופן' in b for b in bad2))
case('גופן מקומי: הפניה לקובץ woff2 נפסלת', any('גופן' in b for b in ts.check(src.replace('</style>', '@font-face{src:url("f/BAVilna.woff2")}</style>'))))
try:
    ts.restore(src.replace(ts.EMPTY % 'measuresFallback', ''), BUN, MEAS); miss = False
except AssertionError:
    miss = True
case('restore: נעצר אם שורת הטמעה חסרה', miss)
# הדף שבמאגר (נגן הטריילר) אינו דף הסיור – אין בו שורות הטמעה, ולכן check אינו מאשר אותו כמקור סיור
pl = open(os.path.join(ROOT, 'player', 'index.html'), encoding='utf-8').read()
case('player/index.html אינו מקור הסיור (אין בו entriesFallback) – check מדווח', any('entriesFallback' in b for b in ts.check(pl)))
print(f'\n{OK} PASS, {FAIL} FAIL'); sys.exit(1 if FAIL else 0)
