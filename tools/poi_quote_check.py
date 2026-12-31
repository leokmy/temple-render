#!/usr/bin/env python3
# poi_quote_check.py – ענן (סבב 31.12.2026 22:35): בדיקה קבועה של הציטוטים בתוויות הפנורמה (pois) מול data/texts.
# עד עכשיו כל סבב בדק את ציטוטי התוויות בסקריפט זמני (לוח התיאום, 31.12 21:55, סעיף 6). זה הכלי הקבוע.
#
# לכל תווית ב-player/tour/pano_stations.json (stations[].pois[]):
#   - הציטוטים: כל קטע בין מירכאות "..." / „...” / “...” ב-text (באורך 2 מילים ומעלה);
#   - מראי המקום: src, מפוצל ב-";".
#   כל ציטוט נבדק מול כל מראה מקום ב-src בעזרת verify_quote.verify (אותה נורמליזציה ואותם מסלולים).
#   התוצאה הטובה ביותר נקבעת לפי סדר הדרגות של verify_quote (RANK).
# עובר: "אומת", "אומת (כתיב)", "אומת בפרק (מספור הלכה שונה)", "דומה (שינויי נוסח)".
# לבדיקה: "נמצא במקום אחר" (ייחוס), "לא נמצא", "אין טקסט", "אין מראה מקום מזוהה".
#
# שימוש: python3 -I tools/poi_quote_check.py [--station TP23] [--json out.json] [--strict]
#   --strict: יציאה 1 אם יש ציטוט "לא נמצא" או "נמצא במקום אחר" (לשימוש לפני דחיפת תוויות חדשות).
# הכלי קורא בלבד; אינו משנה קבצים (מלבד --json).
import os, re, sys, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_quote as vq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OK = ('אומת', 'אומת (כתיב)', 'אומת בפרק (מספור הלכה שונה)', 'דומה (שינויי נוסח)')
BAD = ('לא נמצא', 'נמצא במקום אחר')
RX_Q = re.compile(r'["“„]([^"“”„]{3,400})["”]')
# קיצורים עם גרשיים ("רמב"ם", "ט"ו") אינם מירכאות: מסירים אותם לפני חיפוש הציטוטים
# אות שימוש לבדה לפני מירכאות פותחות (ו"עולה", ה"מקום") אינה קיצור
RX_ABBR = re.compile(r'(?<![\s(\-–][ובהלמשכ])(?<=[א-ת])"(?=[א-ת](?![א-ת]*"[א-ת]))')
# שמות פרקים בדף עצמו, שכתובים במירכאות ואינם ציטוט
UI_TERMS = {'מחלוקות ודעות', 'מקורות', 'מעבדת המידות'}
# מראה מקום מקוצר ("ב,ג", "ה,ד–ה") יורש את שם הספר מן המראה מקום שלפניו
RX_SHORT = re.compile(r'^[א-ת]{1,3},[א-ת]{1,3}(?:[–-][א-ת]{1,3})?$')
RX_TAIL = re.compile(r'\s+[א-ת]{1,3},[א-ת]{1,3}(?:[–-][א-ת]{1,3})?$')


def quotes(text):
    t = RX_ABBR.sub('״', text or '')
    out = []
    for m in RX_Q.finditer(t):
        q = m.group(1).replace('״', '"').strip()
        if len(vq.norm(q).split()) >= 2 and q not in UI_TERMS:
            out.append(q)
    return out


def split_src(src):
    out, book = [], ''
    for x in (src or '').split(';'):
        x = x.strip()
        if not x:
            continue
        if RX_SHORT.match(x) and book:
            x = book + ' ' + x
        else:
            m = RX_TAIL.search(x)
            book = x[:m.start()] if m else ''
        out.append(x)
    return out


def rank(st):
    return vq.RANK.index(st) if st in vq.RANK else len(vq.RANK)


def check_quote(q, srcs, texts):
    best = None
    for s in srcs:
        try:
            r = vq.verify(q, s, texts) or {'status': 'אין מראה מקום מזוהה'}
        except Exception as e:  # מראה מקום שהמפענח אינו מכיר – לא מפיל את הכלי
            r = {'status': 'אין מראה מקום מזוהה', 'error': str(e)[:120]}
        r = dict(r, src=s)
        if best is None or rank(r['status']) < rank(best['status']):
            best = r
        if r['status'] in OK[:2]:
            break
    return best or {'status': 'אין מראה מקום מזוהה', 'src': ''}


def run(stations, texts, only=None):
    rows = []
    for s in stations:
        if only and s.get('id') not in only:
            continue
        for p in s.get('pois') or []:
            srcs = split_src(p.get('src'))
            for q in quotes(p.get('text')):
                r = check_quote(q, srcs, texts)
                rows.append({'station': s.get('id'), 'label': p.get('label'), 'quote': q,
                             'status': r['status'], 'src': r.get('src', ''), 'found_at': r.get('found_at', '')})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--station', action='append')
    ap.add_argument('--json')
    ap.add_argument('--strict', action='store_true')
    a = ap.parse_args(argv)
    d = json.load(open(os.path.join(a.root, 'player/tour/pano_stations.json'), encoding='utf-8'))
    stations = d['stations'] if isinstance(d, dict) else d
    texts = vq.load_texts(os.path.join(a.root, 'data/texts'))
    rows = run(stations, texts, set(a.station) if a.station else None)
    summ = {}
    for r in rows:
        summ[r['status']] = summ.get(r['status'], 0) + 1
        if r['status'] not in OK:
            print(f"{r['station']}\t{r['label']}\t{r['status']}\t{r['src']}\t{r['found_at']}\t\"{r['quote'][:80]}\"")
    print('RESULT', len(rows), 'quotes;', json.dumps(summ, ensure_ascii=False))
    if a.json:
        json.dump({'summary': summ, 'rows': rows}, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if a.strict and any(r['status'] in BAD for r in rows):
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
