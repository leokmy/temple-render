#!/usr/bin/env python3
# lashon_autofix.py – T-399 / T-435 (סוכן ג, לילה כה, 9.12.2026): מוריד סימוני "לא אומת" שכבר אפשר לאמת מול data/texts.
#
# לכל מופע "לא אומת" ש-lashon_audit מוצא בקובצי data/*.json ו-entries/*.json (לא בהערות הכלים):
#   1. המחרוזת המלאה כוללת מראה מקום אחד בדיוק (lashon_audit.find_refs) וסימון אחד בדיוק, מסוג "לשון"
#      (לא "מספר הלכה", לא "ייחוס", לא "לאמת מחדש");
#   2. יש בה לפחות קטע מצוטט אחד במירכאות ("..." / ״...״ / “...”) של 3 מילים ומעלה;
#   3. כל הקטעים המצוטטים נמצאים במקום המצוין ב-data/texts (verify_quote.verify → "אומת" / "אומת (כתיב)");
#   4. אין במחרוזת מילים שמעידות שהסימון חל על דבר אחר (ייחוס, כיוון, מניין, פסק, פירוש, סיכום, תוכן, מספר, רק, רישא,
#      שאר, חלק ...), ואין בה "אומת" נוסף (חלק אומת וחלק לא).
# אז: הסימון (וגם "עד שתירשם ב-data/lashon_verified.json" שאחריו) מוחלף ב"אומתה מול ספריא (data/texts, 9.12.2026)",
#     ומראה המקום נרשם ב-data/lashon_verified.json (אם אינו שם) עם הציטוט, הקישור והגרסה.
# שאר המופעים – לא נוגעים (דורשים קריאה אנושית). הכלי כותב JSON בעיצוב indent=1 ושומר על סדר המפתחות.
# שימוש: python3 -I tools/lashon_autofix.py [--apply] [--root .]   (בלי --apply – רק מדפיס מה היה משתנה)
import os, re, sys, json, argparse, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import lashon_audit as la  # noqa: E402
import verify_quote as vq  # noqa: E402

TODAY = '9.12.2026'
QUOTED = re.compile(r'["״“”]([^"״“”]{4,200})["״“”]')
OTHER = re.compile(r'ייחוס|כיוון|הכיוון|מניין|המניין|פסק|פירוש|סיכום|תוכן|מספר|בלשוננו|במילים שלנו|במילותינו|הנחת|מחלוקת|דעה|גמרא|ארמי|פרשנ|(?<![א-ת])רק(?![א-ת])|רישא|סיפא|המשך|שאר|חלק|לא נקרא')
OK = {'אומת', 'אומת (כתיב)'}
REPL = 'אומתה מול ספריא (data/texts, %s)' % TODAY
TAIL = re.compile(r'\s*עד שתירשם ב-?data/lashon_verified(?:\.json)?')


def get_at(d, path):
    o = d
    for p in path:
        o = o[int(p)] if isinstance(o, list) else o[p]
    return o


def set_at(d, path, val):
    o = get_at(d, path[:-1])
    k = path[-1]
    o[int(k) if isinstance(o, list) else k] = val


def candidates(root, texts):
    rep = la.scan(root)
    items = rep[0] if isinstance(rep, tuple) else rep
    out = []
    seen = set()
    for it in items:
        f = it['file']
        if not (f.startswith('entries/') or f.startswith('data/')) or it['kind'] != 'לשון' or not it.get('path'):
            continue
        key = (f, it['path'])
        if key in seen:
            continue
        seen.add(key)
        d = json.load(open(os.path.join(root, f), encoding='utf-8'))
        path = it['path'].split('/')
        try:
            s = get_at(d, path)
        except Exception:
            continue
        if not isinstance(s, str) or len(list(la.occurrences(s))) != 1:
            continue
        refs = {r[2] for r in la.find_refs(s)}
        if len(refs) != 1:
            continue
        ref = refs.pop()
        m = next(la.occurrences(s))
        if la.classify(s, m) != 'לשון' or OTHER.search(s) or len(re.findall(r'אומת', s)) != 1:
            continue
        qs = [q.strip() for q in QUOTED.findall(s) if len(vq.norm(q).split()) >= 3]
        if not qs:
            continue
        res = [vq.verify(q, ref, texts) for q in qs]
        if not all(r and r.get('status') in OK for r in res):
            continue
        new = s[:m.start()] + REPL + TAIL.sub('', s[m.end():], count=1)
        # "לשון אומתה" – בלי כפילות "לשון"
        new = new.replace('לשון ' + REPL, 'לשון ' + REPL)
        out.append({'file': f, 'path': path, 'ref': ref, 'old': s, 'new': new, 'quote': qs[0], 'res': res[0]})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args(argv)
    texts = vq.load_texts(os.path.join(a.root, 'data', 'texts'))
    cands = candidates(a.root, texts)
    byf = collections.defaultdict(list)
    for c in cands:
        byf[c['file']].append(c)
        print(f"{c['file']} | {'/'.join(c['path'])} | {c['ref']} | {c['quote'][:50]} → {c['res']['status']}")
    print(f'lashon_autofix: {len(cands)} מופעים ב-{len(byf)} קבצים' + ('' if a.apply else ' (בדיקה בלבד; --apply לכתיבה)'))
    if not a.apply:
        return 0
    lvp = os.path.join(a.root, 'data', 'lashon_verified.json')
    lv = json.load(open(lvp, encoding='utf-8'))
    added = 0
    for f, cs in byf.items():
        p = os.path.join(a.root, f)
        d = json.load(open(p, encoding='utf-8'))
        for c in cs:
            set_at(d, c['path'], c['new'])
            if c['ref'] not in lv['refs']:
                lv['refs'][c['ref']] = {'quote': c['quote'], 'url': c['res'].get('url'), 'site': f"ספריא ({c['res'].get('version')}) – data/texts",
                                        'task': 'T-399', 'verified_on': f'{TODAY} (לילה כה, סוכן ג – lashon_autofix/verify_quote)'}
                added += 1
        with open(p, 'w', encoding='utf-8') as fh:
            json.dump(d, fh, ensure_ascii=False, indent=1)
            fh.write('\n')
    with open(lvp, 'w', encoding='utf-8') as fh:
        json.dump(lv, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    print(f'apply: {len(cands)} סימונים הוחלפו; {added} מראי מקום נוספו ל-lashon_verified')
    return 0


if __name__ == '__main__':
    sys.exit(main())
