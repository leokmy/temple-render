#!/usr/bin/env python3
# tour_r42.py – סיור גרסה 42 (סוכן ב, לילה לב, 9.12.2026): T-648, T-651, T-668.
# (1) מאמת את כל לשונות המקורות החדשים של הסיור מול data/texts (מנרמל כמו tools/verify_quote.py) – נכשל אם ציטוט לא נמצא במקומו;
# (2) מוסיף ל-info.json של הסיור את המפתחות החדשים (לחיצה שמאלית): klonsaot, kuz, kitot_avuka;
# (3) כותב data/tour_r42_lashon.json – הציטוטים, המקור, הקישור ותוצאת האימות (תיעוד לבודק ההלכתי).
# שימוש: python3 -I tools/tour_r42.py <info.json של הסיור> [--out <info.json חדש>]
import os, sys, json, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('vq', os.path.join(ROOT, 'tools', 'verify_quote.py'))
vq = importlib.util.module_from_spec(spec); spec.loader.exec_module(vq)

SEF = 'https://www.sefaria.org/'
# (מפתח, ציטוט, מקור לתצוגה, ספר ב-data/texts, פרק, משנה, קישור)
Q = [
    ('tamid13_a', 'נטל את המפתח ופתח את הפשפש, ונכנס מבית המוקד לעזרה', 'תמיד א,ג', 'Mishnah_Tamid', 1, 3, SEF + 'Mishnah_Tamid.1.3?lang=he'),
    ('tamid13_b', 'ונכנסו אחריו ושתי אבוקות של אור בידם', 'תמיד א,ג', 'Mishnah_Tamid', 1, 3, SEF + 'Mishnah_Tamid.1.3?lang=he'),
    ('tamid13_c', 'ונחלקו לשתי כתות, אלו הולכים באכסדרא דרך המזרח, ואלו הולכים באכסדרא דרך המערב', 'תמיד א,ג', 'Mishnah_Tamid', 1, 3, SEF + 'Mishnah_Tamid.1.3?lang=he'),
    ('tamid13_d', 'היו בודקין והולכין עד שמגיעין למקום בית עושי חבתים', 'תמיד א,ג', 'Mishnah_Tamid', 1, 3, SEF + 'Mishnah_Tamid.1.3?lang=he'),
    ('tamid13_e', 'הגיעו אלו ואלו, אמרו שלום, הכל שלום', 'תמיד א,ג', 'Mishnah_Tamid', 1, 3, SEF + 'Mishnah_Tamid.1.3?lang=he'),
    ('middot19_a', 'הגביה את הטבלא בטבעת ונטל את המפתחות מן השלשלת', 'מידות א,ט', 'Mishnah_Middot', 1, 9, SEF + 'Mishnah_Middot.1.9?lang=he'),
    ('middot17_a', 'זה שהיה פתוח לעזרה, פשפש קטן היה לו, שבו נכנסין לבלש את העזרה', 'מידות א,ז', 'Mishnah_Middot', 1, 7, SEF + 'Mishnah_Middot.1.7?lang=he'),
    ('middot14_a', 'שער נקנור, ושתי לשכות היו לו, אחת מימינו ואחת משמאלו, אחת לשכת פנחס המלביש, ואחת לשכת עושי חבתין', 'מידות א,ד', 'Mishnah_Middot', 1, 4, SEF + 'Mishnah_Middot.1.4?lang=he'),
    ('middot38_a', 'וכלונסות של ארז היו קבועין מכתלו של היכל לכתלו של אולם, כדי שלא יבעט', 'מידות ג,ח', 'Mishnah_Middot', 3, 8, SEF + 'Mishnah_Middot.3.8?lang=he'),
    ('middot38_b', 'גפן של זהב היתה עומדת על פתחו של היכל, ומדלה על גבי כלונסות', 'מידות ג,ח', 'Mishnah_Middot', 3, 8, SEF + 'Mishnah_Middot.3.8?lang=he'),
    ('tamid39_a', 'והניח את הכוז על מעלה שניה ויצא', 'תמיד ג,ט', 'Mishnah_Tamid', 3, 9, SEF + 'Mishnah_Tamid.3.9?lang=he'),
]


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


INFO_NEW = {
    'klonsaot': {'t': 'כלונסות הארז והדלית שעליהן הגפן',
                 'm': '11 אמות – מכותל ההיכל לכותל האולם (עומק האולם); החתך, הגובה ומספר מוטות הדלית – הנחת מודל',
                 'd': '"וכלונסות של ארז היו קבועין מכתלו של היכל לכתלו של אולם, כדי שלא יבעט" – ועליהן הגפן: "ומדלה על גבי כלונסות". הדלית – כעין דלית של גפן (תוספות יום טוב שם).',
                 's': 'מידות ג,ח; תוספות יום טוב שם'},
    'kuz': {'t': 'הכוז – על המעלה השנייה',
            'm': 'על המעלה השנייה של האבן שלפני המנורה · גודל הכוז – הנחת מודל',
            'd': '"והניח את הכוז על מעלה שניה ויצא" – אחרי הטבת חמש נרות, ונוטלו בהטבת שתי נרות. בסיור הוא נראה רק בתחנות שבין שתי ההטבות.',
            's': 'תמיד ג,ט; ו,א; רמב"ם תמידין ומוספין ג,יז'},
    'kitot_avuka': {'t': 'אבוקה של אחת הכתות',
                    'd': '"ונכנסו אחריו ושתי אבוקות של אור בידם. ונחלקו לשתי כתות" – כת אחת דרך המזרח ואחת דרך המערב, עד בית עושי חביתין שבשער ניקנור. המסלול המדויק – הנחת מודל.',
                    's': 'תמיד א,ג; מידות א,ד'},
}

if __name__ == '__main__':
    res, bad = check()
    json.dump({'title': 'סיור גרסה 42 – לשון המקורות', 'tasks': ['T-648', 'T-651', 'T-668'], 'checked': '9.12.2026 (verify_quote.norm מול data/texts)',
               'quotes': res}, open(os.path.join(ROOT, 'data', 'tour_r42_lashon.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if bad:
        sys.exit(f'{bad} ציטוטים לא אומתו או ארוכים מ-25 מילים')
    if len(sys.argv) > 1:
        src = sys.argv[1]
        dst = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else src
        info = json.load(open(src, encoding='utf-8'))
        info.update(INFO_NEW)
        json.dump(info, open(dst, 'w', encoding='utf-8'), ensure_ascii=False)
        print(dst, len(info), 'מפתחות')
