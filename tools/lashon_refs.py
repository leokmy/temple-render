#!/usr/bin/env python3
# lashon_refs.py – T-406 (הממציא, סבב לילה יח, 9.12.2026): שדה lashon_refs מחושב לכל תחנה.
#
# בתחנות של תמיד של שחר השדה lashon היה "לא אומת" כללי. הכלי מוסיף לכל תחנה שדה lashon_refs:
#   רשימת מראי המקום של התחנה שלשונם טרם אומתה = מראי המקום שבמקורות התחנה פחות מה שרשום ב-data/lashon_verified.json.
#   data/avoda_path.json       – stations[].src
#   data/avoda_timeline.json   – stations[].src
#   data/tamid_film_plan.json  – rows[].card.refs (שורה לכל שוט; station_key)
# זיהוי מראה המקום ונרמולו – מתוך tools/lashon_audit.py (find_refs, load_verified, verified_key), כך ששני הכלים
#   מסכימים תמיד. טווח (ג,ו–ז) נחשב מאומת רק אם שני קצותיו אומתו. מקור שאינו מזוהה כמראה מקום – נרשם כמות שהוא
#   (בלי הסוגריים) כדי שלא ייעלם בשקט.
# הכלי משנה רק את השדה lashon_refs (ואת lashon_refs_note בראש הקובץ), ושומר את עיצוב ה-JSON של כל קובץ
#   (indent 1, שורה אחרונה) – כדי לא להתנגש בסוכנים שעורכים את אותם קבצים במקביל.
# להריץ בכל סבב, ממש לפני הקומיט ואחרי git pull --rebase:
#   python3 -I tools/lashon_refs.py            # כותב
#   python3 -I tools/lashon_refs.py --check    # רק בודק; קוד יציאה 1 אם השדה אינו מעודכן
import os, re, sys, json, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import lashon_audit as la  # noqa: E402

NOTE = ('lashon_refs – מחושב ב-tools/lashon_refs.py (T-406): מראי המקום של התחנה שלשונם טרם אומתה '
        '(המקורות פחות data/lashon_verified.json). אין לערוך ידנית – להריץ את הכלי שוב.')

TARGETS = [
    ('data/avoda_path.json', 'stations', lambda s: s.get('src') or []),
    ('data/avoda_timeline.json', 'stations', lambda s: s.get('src') or []),
    ('data/tamid_film_plan.json', 'rows', lambda r: (r.get('card') or {}).get('refs') or r.get('src') or []),
]


def refs_of(items):
    """רשימת מראי מקום מנורמלים (בסדר, בלי כפילויות) מתוך רשימת מקורות של תחנה."""
    out = []
    for it in items:
        if not isinstance(it, str):
            continue
        found = la.find_refs(it)
        if found:
            # מקור כמו 'רמב"ם תמידין ומוספין ד (מספר ההלכה – לא אומת)' → 'רמב"ם תמידין ומוספין ד'
            t = la.norm(it)
            for _, end, ref, _ in found:
                # טווח בין דפים: 'יומא יד,ב–טו,א' – find_refs עוצר ב-'טו'; מצרפים את העמוד
                m = re.match(r'\s*,\s*([אב])(?![א-ת])', t[end:])
                if m and re.search(r'–[א-ת]{1,3}$', ref):
                    ref += ',' + m.group(1)
                if ref not in out:
                    out.append(ref)
        else:
            raw = re.sub(r'\s*\(.*?\)\s*', ' ', la.norm(it)).strip()
            if raw and raw not in out:
                out.append(raw)
    return out


def lashon_text(items, ver):
    """T-533 (סוכן א, לילה כו): השדה lashon ("אומת: … | לא אומת: …") מחושב מאותו זיהוי כמו lashon_refs –
    כדי שיתעדכן כש-lashon_verified גדל, בלי להריץ את avoda_path מחדש (שהיה דורס תיקונים ידניים ב-src)."""
    ok, no = [], []
    for it in items:
        if not isinstance(it, str):
            continue
        rs = refs_of([it])
        if rs and all(la.verified_key(r, ver) for r in rs):
            for r in rs:
                if r not in ok: ok.append(r)
        else:
            if it not in no: no.append(it)
    if not ok:
        return 'לא אומת'
    return 'אומת: ' + ', '.join(ok) + ((' | לא אומת: ' + ', '.join(no)) if no else '')


LASHON_TEXT = {'data/avoda_path.json', 'data/avoda_timeline.json'}


def unverified(items, ver):
    return [r for r in refs_of(items) if not la.verified_key(r, ver)]


def detect_format(text):
    return {'indent': 1 if text.startswith('{\n "') else (2 if text.startswith('{\n  "') and not text.startswith('{\n   ') else None),
            'nl': text.endswith('\n')}


def dump(obj, fmt):
    s = json.dumps(obj, ensure_ascii=False, indent=fmt['indent'])
    return s + ('\n' if fmt['nl'] else '')


def apply(root, check=False):
    ver, _ = la.load_verified(os.path.join(root, 'data', 'lashon_verified.json'))
    report = []
    stale = 0
    for rel, key, get in TARGETS:
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            report.append({'file': rel, 'missing': True})
            continue
        text = open(p, encoding='utf-8').read()
        fmt = detect_format(text)
        d = json.loads(text)
        n_items = n_refs = changed = 0
        for st in d.get(key) or []:
            new = unverified(get(st), ver)
            if st.get('lashon_refs') != new:
                changed += 1
                st['lashon_refs'] = new
            if rel in LASHON_TEXT and 'lashon' in st:
                lt = lashon_text(get(st), ver)
                if st.get('lashon') != lt:
                    changed += 1
                    st['lashon'] = lt
            n_items += 1
            n_refs += len(new)
        if d.get('lashon_refs_note') != NOTE:
            d['lashon_refs_note'] = NOTE
            changed += 1
        stale += changed
        if changed and not check:
            open(p, 'w', encoding='utf-8').write(dump(d, fmt))
        report.append({'file': rel, 'items': n_items, 'unverified_refs': n_refs, 'changed': changed})
    return report, stale


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--check', action='store_true', help='לא לכתוב; קוד יציאה 1 אם השדה אינו מעודכן')
    a = ap.parse_args(argv)
    rep, stale = apply(os.path.abspath(a.root), a.check)
    for r in rep:
        if r.get('missing'):
            print('WARN  חסר', r['file'])
        else:
            print('%-28s %3d תחנות/שורות, %3d מראי מקום לא מאומתים, %s' % (
                r['file'], r['items'], r['unverified_refs'],
                ('שונו %d' % r['changed']) if r['changed'] else 'מעודכן'))
    if a.check and stale:
        print('lashon_refs: לא מעודכן – להריץ python3 -I tools/lashon_refs.py')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
