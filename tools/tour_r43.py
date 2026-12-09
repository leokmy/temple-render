#!/usr/bin/env python3
# tour_r43.py – סיור גרסה 43 (סוכן ב, לילה לג, 10.12.2026): T-677, T-684, T-683.
# (1) מאמת את לשון המקורות החדשה של הסיור מול data/texts (כמו tools/tour_r42.py, בנרמול של tools/verify_quote.py);
# (2) מוסיף ל-info.json של הסיור את חלקי הגפן של מודל v59 (לחיצה ימנית ← gefen_zahav, סעיף "עלה, או גרגיר, או אשכול")
#     ואת מפתח הכהנים של שתי הכתות בזמן ההליכה;
# (3) כותב data/tour_r43_lashon.json – תיעוד לבודק ההלכתי.
# שימוש: python3 -I tools/tour_r43.py [<info.json של הסיור> [--out <info.json חדש>]]
import os, sys, json, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('vq', os.path.join(ROOT, 'tools', 'verify_quote.py'))
vq = importlib.util.module_from_spec(spec); spec.loader.exec_module(vq)

SEF = 'https://www.sefaria.org/'
Q = [
    ('middot38_c', 'כל מי שהוא מתנדב עלה, או גרגיר, או אשכול, מביא ותולה בה', 'מידות ג,ח', 'Mishnah_Middot', 3, 8, SEF + 'Mishnah_Middot.3.8?lang=he'),
    ('middot38_b', 'גפן של זהב היתה עומדת על פתחו של היכל, ומדלה על גבי כלונסות', 'מידות ג,ח', 'Mishnah_Middot', 3, 8, SEF + 'Mishnah_Middot.3.8?lang=he'),
    ('tamid13_c', 'ונחלקו לשתי כתות, אלו הולכים באכסדרא דרך המזרח, ואלו הולכים באכסדרא דרך המערב', 'תמיד א,ג', 'Mishnah_Tamid', 1, 3, SEF + 'Mishnah_Tamid.1.3?lang=he'),
    ('tamid13_e', 'הגיעו אלו ואלו, אמרו שלום, הכל שלום', 'תמיד א,ג', 'Mishnah_Tamid', 1, 3, SEF + 'Mishnah_Tamid.1.3?lang=he'),
]

INFO_NEW = {
    'gefen_alim': {'t': 'עלי הגפן – "עלה"',
                   'm': 'עלים של זהב · מספרם (96), צורתם וגודלם (0.22–0.30 אמה) – הנחת מודל',
                   'd': '"כל מי שהוא מתנדב עלה, או גרגיר, או אשכול, מביא ותולה בה".',
                   's': 'מידות ג,ח'},
    'gefen_eshkolot': {'t': 'אשכולות הגפן – "גרגיר, או אשכול"',
                       'm': 'מספר האשכולות (18) ומקומם בין מוטות הדלית – הנחת מודל',
                       'd': '"כל מי שהוא מתנדב עלה, או גרגיר, או אשכול, מביא ותולה בה".',
                       's': 'מידות ג,ח'},
    'gefen_sarigim': {'t': 'שריגי הגפן על הדלית',
                      'm': 'מספר השריגים (6) וצורתם – הנחת מודל',
                      'd': '"ומדלה על גבי כלונסות" – השריגים נחים על מוטות הדלית, וממנה תלויים העלים והאשכולות.',
                      's': 'מידות ג,ח; תוספות יום טוב שם'},
}


def check():
    out, bad = [], 0
    for k, q, ref, book, ch, m, url in Q:
        d = json.load(open(os.path.join(ROOT, 'data', 'texts', book + '.json'), encoding='utf-8'))
        src = d['chapters'][str(ch)][m - 1]
        ok = vq.norm(q) in vq.norm(src)
        ok_k = ok or vq.norm(q, True) in vq.norm(src, True)
        st = 'אומת' if ok else ('אומת (כתיב)' if ok_k else 'לא נמצא')
        n = len(q.split())
        if not ok_k or n > 25:
            bad += 1
        out.append({'key': k, 'quote': q, 'ref': ref, 'url': url, 'words': n, 'status': st,
                    'text': 'data/texts/%s.json %d,%d' % (book, ch, m)})
        print(f'{st:12} {ref:10} {n:2} מילים  {q}')
    return out, bad


if __name__ == '__main__':
    res, bad = check()
    json.dump({'title': 'סיור גרסה 43 – לשון המקורות', 'tasks': ['T-677', 'T-684', 'T-683'],
               'checked': '10.12.2026 (verify_quote.norm מול data/texts)', 'quotes': res,
               'model_assumptions': ['מספר העלים, האשכולות והשריגים וצורתם (v59, T-647)',
                                     'מסלול הכתות, מהירותן, סדר ההליכה (נושא האבוקה בראש, השלושה אחריו) והעמידה זו מול זו בסוף – הנחת מודל; מן המשנה: שתי כתות, דרך המזרח ודרך המערב, והמפגש בבית עושי חביתין',
                                     'התמונה החיה (GPT K05 ← K17, מעבר עומק T-627) – הדמיה אמנותית, לא מקור מידה']},
              open(os.path.join(ROOT, 'data', 'tour_r43_lashon.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if bad:
        sys.exit(f'{bad} ציטוטים לא אומתו או ארוכים מ-25 מילים')
    if len(sys.argv) > 1:
        src = sys.argv[1]
        dst = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else src
        info = json.load(open(src, encoding='utf-8'))
        info.update(INFO_NEW)
        json.dump(info, open(dst, 'w', encoding='utf-8'), ensure_ascii=False)
        print(dst, len(info), 'מפתחות')
