#!/usr/bin/env python3
# verify_quote.py – T-198 (סוכן ג, לילה כא, 9.12.2026): אימות ציטוטי לשון מול data/texts (ספריא, דרך החווה).
#
# סורק:
#   entries/*.json (בלי bundle.json) – כל שדה quote / quote_short / quoteN, עם ה-ref של אותו אובייקט;
#   data/lashon_verified.json – refs[<ref>].quote / quote2 / quote3 ...;
#   data/sources_map.json – entries.*.quotes[] (ref + quote).
# לכל ציטוט: מנרמל (ניקוד, טעמים, פיסוק, אותיות סופיות, מירכאות) ובודק אם הלשון נמצאת
#   (1) במקום המצוין (פרק,משנה / פרק,הלכה / דף) – "אומת";
#   (2) שם, בהשמטת ו/י (כתיב מלא/חסר) – "אומת (כתיב)";
#   (3) שם, בהתאמת מילים ≥ 85% לפי הסדר – "דומה (שינויי נוסח)";
#   (4) במקום אחר באותו ספר – "נמצא במקום אחר: <ref>" (ייחוס לבדיקה);
#   אחרת – "לא נמצא"; ספר שאין לו טקסט ב-data/texts – "אין טקסט".
# ציטוט עם "…" או "..." – כל קטע נבדק בנפרד (כולם צריכים לעבור).
#
# פלט: data/quote_check.json (תוצאה לכל ציטוט + סיכום), work/verify_quote/report.md.
# --apply: (א) בערכים – quote_from שכתוב בו "לא אומת" ושהציטוט שלו "אומת"/"אומת (כתיב)" במקומו – מוחלף
#              ב"ספריא (<גרסה>) – אומת מול data/texts, 9.12.2026 (verify_quote)";
#          (ב) ב-sources_map – status "לא אומת..." של ציטוט שאומת – "אומת – ספריא (data/texts, verify_quote) 9.12.2026";
#          (ג) ב-lashon_verified – לכל ref שכל ציטוטיו אומתו: sefaria_check = {status, url, version}.
# שימוש: python3 -I tools/verify_quote.py [--root .] [--apply] [--texts data/texts]
import os, re, sys, json, glob, argparse, difflib, collections, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mishnah_map as _mm   # T-1352 (תחנה 9): מפת משנה ← דיבורים ליכין/בועז

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = '9.12.2026'

GEM = dict(zip('אבגדהוזחטיכלמנסעפצקרשת', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400]))
FINALS = str.maketrans('ךםןףץ', 'כמנפצ')


def gem(w):
    w = w.translate(FINALS).replace('"', '').replace("'", '').replace('״', '').replace('׳', '')
    if not w or any(c not in GEM for c in w):
        return None
    return sum(GEM[c] for c in w)


# שם עברי ← (קובץ משנה/ספר, קובץ גמרא)
# T-1249 (סוכן ג, תחנה 6): "קינים" בכתיב מלא – אותו קובץ כמו "קנים" (Mishnah_Kinnim)
MISHNAH = {'בבא קמא': 'Mishnah_Bava_Kamma',   # T-797 (לילה לח): בבא קמא ז,ז – אין מגדלין תרנגולים בירושלים
           'מידות': 'Mishnah_Middot', 'תמיד': 'Mishnah_Tamid', 'יומא': 'Mishnah_Yoma', 'זבחים': 'Mishnah_Zevachim',
           'מנחות': 'Mishnah_Menachot', 'ערכין': 'Mishnah_Arakhin', 'סוכה': 'Mishnah_Sukkah', 'שקלים': 'Mishnah_Shekalim',
           'אבות': 'Pirkei_Avot', 'כלים': 'Mishnah_Kelim', 'מגילה': 'Mishnah_Megillah', 'ברכות': 'Mishnah_Berakhot',
           'פסחים': 'Mishnah_Pesachim', 'סוטה': 'Mishnah_Sotah', 'עדויות': 'Mishnah_Eduyot', 'ראש השנה': 'Mishnah_Rosh_Hashanah',
           'חגיגה': 'Mishnah_Chagigah', 'תענית': 'Mishnah_Taanit', 'מעילה': 'Mishnah_Meilah', 'פרה': 'Mishnah_Parah',
           'חולין': 'Mishnah_Chullin', 'שבת': 'Mishnah_Shabbat', 'בכורות': 'Mishnah_Bekhorot', 'קנים': 'Mishnah_Kinnim', 'קינים': 'Mishnah_Kinnim', 'עבודה זרה': 'Mishnah_Avodah_Zarah',
           # T-1429 / T-1433 (סוכן ג, תחנה 11): משנה נדרים (ג,ח) ומשנה סנהדרין (י,א) – "נדרים ג,ח" משנה, "נדרים ל,ב" דף (ל > 11 פרקים)
           'נדרים': 'Mishnah_Nedarim', 'סנהדרין': 'Mishnah_Sanhedrin'}
TALMUD = {'יומא': 'Yoma', 'תמיד': 'Tamid', 'זבחים': 'Zevachim', 'מנחות': 'Menachot', 'ערכין': 'Arakhin', 'סוכה': 'Sukkah',
          'מגילה': 'Megillah', 'ברכות': 'Berakhot', 'ראש השנה': 'Rosh_Hashanah', 'פסחים': 'Pesachim', 'סוטה': 'Sotah',
          'תענית': 'Taanit', 'חגיגה': 'Chagigah', 'שבת': 'Shabbat', 'חולין': 'Chullin', 'מעילה': 'Meilah', 'עבודה זרה': 'Avodah_Zarah',
          'סנהדרין': 'Sanhedrin',   # T-623 (לילה ל)
          'כריתות': 'Keritot',      # T-795
          'יבמות': 'Yevamot',
          'קידושין': 'Kiddushin',   # סוכן ג, תחנה 9 (decision_kisui_rosh): קידושין לא,א
          'נדרים': 'Nedarim',       # T-1393 (סוכן ג, תחנה 10): נדרים ל,ב – כיסוי הראש (אנשים/נשים/קטנים)
          # T-1492 / T-1471 (סוכן ג, תחנה 12): כתובות קו,א (שלוש עשרה פרוכות), הוריות יג,א (סדר הקדימה) – אין להן קובץ משנה, תמיד דף
          'כתובות': 'Ketubot', 'הוריות': 'Horayot',
          'ביצה': 'Beitzah'}        # T-916 (סוכן ג, לילה מג): ביצה מ,א – השקאת הבהמה סמוך לשחיטה       # T-797 (לילה לח): תוספות יבמות ז,ב – שער נקנור (סוכן ג, לילה לח): ברייתא פיטום הקטורת – כריתות ו,א–ב
# T-795: מסכתות שאין להן קובץ משנה ב-data/texts – "ו,א"/"ו,ב" שלהן הוא תמיד דף ועמוד בבבלי
# T-1429 (תחנה 11): "נדרים" יצא מכאן – יש לו עכשיו קובץ משנה (Mishnah_Nedarim), והוא נקרא כשאר המסכתות (פרק ≤ 11 – משנה; מעליו – דף)
DAF_ONLY = {'כריתות', 'יבמות', 'ביצה', 'קידושין', 'כתובות', 'הוריות'}
BIBLE = {'בראשית': 'Genesis', 'שמות': 'Exodus', 'ויקרא': 'Leviticus', 'במדבר': 'Numbers', 'דברים': 'Deuteronomy',
         'תהלים': 'Psalms', 'תהילים': 'Psalms', 'דברי הימים ב': 'II_Chronicles', 'דברי הימים א': 'I_Chronicles',
         'מלכים א': 'I_Kings', 'מלכים ב': 'II_Kings', 'יחזקאל': 'Ezekiel', 'ישעיהו': 'Isaiah', 'ישעיה': 'Isaiah',
         'ירמיהו': 'Jeremiah', 'שמואל א': 'I_Samuel', 'שמואל ב': 'II_Samuel', 'מלאכי': 'Malachi', 'עזרא': 'Ezra',
         'נחמיה': 'Nehemiah', 'יואל': 'Joel', 'משלי': 'Proverbs', 'איוב': 'Job', 'איכה': 'Lamentations'}
RAMBAM = {'בית הבחירה': 'Mishneh_Torah,_The_Chosen_Temple',
          'כלי המקדש': 'Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein',
          'תמידין ומוספין': 'Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings',
          'עבודת יום הכפורים': 'Mishneh_Torah,_Service_on_the_Day_of_Atonement',
          'עבודת יום הכיפורים': 'Mishneh_Torah,_Service_on_the_Day_of_Atonement',
          'ביאת מקדש': 'Mishneh_Torah,_Entering_the_Sanctuary',
          'ביאת המקדש': 'Mishneh_Torah,_Entering_the_Sanctuary',
          'מעשה הקרבנות': 'Mishneh_Torah,_Sacrificial_Procedure',
          'מעשה הקורבנות': 'Mishneh_Torah,_Sacrificial_Procedure',
          'פסולי המוקדשין': 'Mishneh_Torah,_Disqualified_Offerings',
          'תפילה ונשיאת כפיים': 'Mishneh_Torah,_Prayer_and_the_Priestly_Blessing',
          'תפלה ונשיאת כפים': 'Mishneh_Torah,_Prayer_and_the_Priestly_Blessing',
          'תפילה ונשיאת כפים': 'Mishneh_Torah,_Prayer_and_the_Priestly_Blessing',
          # T-641 (סוכן ג, לילה לא): הלכות סנהדרין (יד,יב–יג – דיני נפשות בלשכת הגזית)
          # רק בצירוף "רמב"ם"/"הלכות" – "סנהדרין כו,א" לבדו הוא הבבלי
          'רמב"ם סנהדרין': 'Mishneh_Torah,_The_Sanhedrin_and_the_Penalties_within_their_Jurisdiction',
          'הלכות סנהדרין': 'Mishneh_Torah,_The_Sanhedrin_and_the_Penalties_within_their_Jurisdiction',
          # T-779 (סוכן ד, לילה לז): הלכות שופר וסוכה ולולב (ח,יב–טו – שמחת בית השואבה)
          'שופר וסוכה ולולב': 'Mishneh_Torah,_Shofar,_Sukkah_and_Lulav', 'שופר סוכה ולולב': 'Mishneh_Torah,_Shofar,_Sukkah_and_Lulav',
          'הלכות לולב': 'Mishneh_Torah,_Shofar,_Sukkah_and_Lulav', 'רמב"ם לולב': 'Mishneh_Torah,_Shofar,_Sukkah_and_Lulav',
          # T-945/T-977 (סוכן ג, לילה מד): הלכות איסורי מזבח (פרק ב – המומים)
          'איסורי מזבח': 'Mishneh_Torah,_Things_Forbidden_on_the_Altar', 'איסורי המזבח': 'Mishneh_Torah,_Things_Forbidden_on_the_Altar',
          # T-1029 (סוכן ג, לילה מז): הלכות פרה אדומה (ה,ד–ה – טומאת שורפי הפרים ונושאיהם) ושאר אבות הטומאות
          'פרה אדומה': 'Mishneh_Torah,_Red_Heifer', 'שאר אבות הטומאות': 'Mishneh_Torah,_Other_Sources_of_Impurity',
          # T-1315 (סוכן ג, תחנה 8): הלכות סוטה (ג,י – לוח השיש בהיכל). רק בצירוף "רמב"ם"/"הלכות" – "סוטה לח,א" לבדו הוא הבבלי
          'רמב"ם סוטה': 'Mishneh_Torah,_Sotah', 'הלכות סוטה': 'Mishneh_Torah,_Sotah',
          # סוכן ג, תחנה 9 (decision_kisui_rosh): הלכות דעות (ה,ו). רק בצירוף "רמב"ם"/"הלכות"
          'רמב"ם דעות': 'Mishneh_Torah,_Human_Dispositions', 'הלכות דעות': 'Mishneh_Torah,_Human_Dispositions'}
NCH = {'סנהדרין': 11, 'יומא': 8, 'תמיד': 7, 'זבחים': 14, 'מנחות': 13, 'ערכין': 9, 'סוכה': 5, 'מגילה': 4, 'ברכות': 9, 'פסחים': 10, 'סוטה': 9,
       'ביצה': 5, 'ראש השנה': 4, 'תענית': 4, 'חגיגה': 3, 'שבת': 24, 'חולין': 12, 'מעילה': 6, 'עבודה זרה': 5, 'כריתות': 6, 'נדרים': 11}
SEFARIA_URL = 'https://www.sefaria.org/{}?lang=he'

NUM = r'[א-ת]{1,4}["\'׳״]?'


def _alts(names):
    return '|'.join(sorted((re.escape(n) for n in names), key=len, reverse=True))


RX_RAMBAM = re.compile(r'(?:רמב"ם\s*,?\s*)?(?:הלכות\s+|הל\'\s*)?(?P<h>' + _alts(RAMBAM) + r')\s+(?P<c>' + NUM + r')\s*[,:]\s*(?P<a>' + NUM + r')(?:\s*[–-]\s*(?P<b>' + NUM + r'))?')
RX_BOOK = re.compile(r'(?<![א-ת])(?P<pre>משנה\s+|בבלי\s+|מסכת\s+)?(?P<book>' + _alts(set(MISHNAH) | set(TALMUD) | set(BIBLE)) + r')\s+(?P<c>' + NUM + r')\s*(?:(?P<amud>[.:])|[,]\s*(?P<a>' + NUM + r')(?:\s*[–-]\s*(?P<b>' + NUM + r'))?)')


def norm_ref_text(s):
    return s.replace('״', '"').replace('׳', "'").replace('־', ' ')


# סבב הענן 22.12.2026 13:35 (ממצא חוזר של הבודק, דוחות v196 ו-v197): "יכין מידות ד,א" / "בועז תמיד ג,ח" – תפארת ישראל.
# רק כשאחרי השם בא שם מסכת משנה, כדי ש"העמודים יכין ובועז" לא ייקרא כפרשן.
_TIF_BOOK = r'(?=\s+(?:על\s+)?(?:מסכת\s+)?(?:משנה\s+)?(?:' + '|'.join(sorted(map(re.escape, MISHNAH), key=len, reverse=True)) + r')(?![א-ת]))'
RX_TIF_SHORT = r'(?<![א-ת])(?:יכין|בועז)' + _TIF_BOOK
COMMENT = re.compile(RX_TIF_SHORT + r'|רש"י|רלב"ג|ברטנורא|מברטנורא|מלאכת שלמה|תוספות יום טוב|תוי"ט|תפארת ישראל|כסף משנה|ראב"ד|מאירי|רדב"ז|משנה למלך|'
                     r'מהר"ל|זוהר|תוספות|פירוש המשניות|לחם משנה|מרכבת המשנה|ר\' עובדיה|אבן עזרא|רמב"ן|מצודות|מלבי"ם|תרגום|'
                     r'מצודת דוד|מצודת ציון|רד"ק|המפרש|פירוש הרא"ש|רא"ם|מזרחי|מהר"י קורקוס|ריטב"א|(?<![א-ת])ר"ן(?![א-ת])')   # T-1212 (תחנה 5): ריטב"א   # T-1010 (לילה מה): הרא"ם   # T-913 (לילה מג): "המפרש" על תמיד   # T-817 (סוכן ג, לילה מב): מפרשי נביאים


# T-653 (סוכן ג, לילה לב): ספרי במדבר – "ספרי במדבר/בהעלותך פיסקא ס", "ספרי (פיסקא נט–ס)" ← Sifrei_Bamidbar.<פיסקא> (data/texts).
# בלי זה "ספרי במדבר ס" נקרא כפסוק בספר במדבר. "ספרי" בלי פיסקא – מוסר מן ה-ref (אין יעד), כדי שלא ייקרא כמקרא.
SIFREI_PARSHA = ['במדבר', 'בהעלותך', 'נשא', 'שלח', 'קרח', 'חקת', 'בלק', 'פנחס', 'מטות', 'מסעי', 'בהעלתך']
RX_SIFREI = re.compile(r'ספרי(?!\s*(?:דברים|זוטא))\s*,?\s*(?:(?:' + '|'.join(SIFREI_PARSHA) + r')\s*)?(?:[,–-]\s*)?\(?\s*'
                       r'(?:(?:פיסקאות|פסקאות|פיסקא|פיסקה|פסקא|פסקה|פ\'|סי\')(?![א-ת])\s*(?P<a>' + NUM + r')(?:\s*[–-]\s*(?P<b>' + NUM + r'))?)?')


def sifrei_targets(r):
    """(יעדים, ref בלי אזכורי הספרי)."""
    out = []
    def sub(m):
        a = gem(m.group('a')) if m.group('a') else None
        b = gem(m.group('b')) if m.group('b') else None
        if a:
            out.append(('Sifrei_Bamidbar', 'chapters', [(str(i), None) for i in range(a, (b or a) + 1)] if (b and b >= a) else [(str(a), None)], m.group(0).strip()))
        return ' '
    return out, RX_SIFREI.sub(sub, r)


# T-797 (סוכן ג, לילה לח): ירושלמי (פרק,הלכה) ומדרש רבה (פרשה,סימן) – לפני ניתוח המשנה, אחרת "ירושלמי סוכה ה,א" נקרא כמשנה סוכה ה,א
YERUSHALMI = {'סוכה': 'Jerusalem_Talmud_Sukkah', 'יומא': 'Jerusalem_Talmud_Yoma', 'חגיגה': 'Jerusalem_Talmud_Chagigah',
              'שקלים': 'Jerusalem_Talmud_Shekalim'}   # T-1126 (תחנה 2): ירושלמי שקלים ה,א – הממונים   # T-916 (לילה מג): ירושלמי חגיגה ג,ח – 93 האזכרות   # T-838 (לילה לט): ירושלמי יומא ג,א (barkai)
MIDRASH = {'בראשית רבה': 'Bereshit_Rabbah'}
RX_YER = re.compile(r'(?:ירושלמי|תלמוד ירושלמי)\s+(?P<book>' + _alts(YERUSHALMI) + r')\s+(?P<c>' + NUM + r')\s*[,:]\s*(?P<a>' + NUM + r')')
RX_MID = re.compile(r'(?P<book>' + _alts(MIDRASH) + r')\s+(?:פרשה\s+)?(?P<c>' + NUM + r')\s*[,:]\s*(?P<a>' + NUM + r')')


def yer_midrash_targets(r):
    out = []
    def sub(m, table):
        c, a = gem(m.group('c')), gem(m.group('a'))
        if c and a:
            out.append((table[m.group('book')], 'chapters', [(str(c), a)], m.group(0).strip()))
        return ' '
    r = RX_YER.sub(lambda m: sub(m, YERUSHALMI), r)
    r = RX_MID.sub(lambda m: sub(m, MIDRASH), r)
    return out, r


def parse_ref(ref, texts, allow_comment=False):
    """רשימת יעדים [(file, kind, locs, label)] – kind: chapters/dafs; locs: רשימת (chapter_key, index|None)."""
    if not ref:
        return []
    r = norm_ref_text(ref)
    if 'ספרי' in r:
        sif, r = sifrei_targets(r)
        if sif:
            rest = parse_ref(r, texts, allow_comment) if r.strip(' ;,') else []
            return sif + (rest if isinstance(rest, list) else [])
    if 'ירושלמי' in r or any(k in r for k in MIDRASH):
        ym, r = yer_midrash_targets(r)
        if ym:
            rest = parse_ref(r, texts, allow_comment) if r.strip(' ;,()') else []
            return ym + (rest if isinstance(rest, list) else [])
    if COMMENT.search(r) and not allow_comment:
        return 'פרשן'
    if allow_comment:
        r = PARSHAN_STRIP.sub(' ', r)
    # "תמיד ג,ז; ה,ו; א,ד" – המשך באותו ספר
    r = re.sub(r'(?P<book>' + _alts(set(MISHNAH) | set(TALMUD) | set(BIBLE) | set(RAMBAM)) + r')\s+(?P<rest>' + NUM + r'\s*,\s*' + NUM + r'(?:\s*[;]\s*' + NUM + r'\s*,\s*' + NUM + r')+)',
               lambda m: '; '.join(m.group('book') + ' ' + x.strip() for x in m.group('rest').split(';')), r)
    out = []
    for m in RX_RAMBAM.finditer(r):
        c, a, b = gem(m.group('c')), gem(m.group('a')), gem(m.group('b') or '') if m.group('b') else None
        if not c or not a:
            continue
        locs = [(str(c), i) for i in range(a, (b or a) + 1)] if (not b or b >= a) else [(str(c), a)]
        out.append((RAMBAM[m.group('h')], 'chapters', locs, m.group(0)))
    if out:
        return out
    for m in RX_BOOK.finditer(r):
        book, c = m.group('book'), gem(m.group('c'))
        if not c:
            continue
        if m.group('amud'):
            if book in TALMUD:
                out.append((TALMUD[book], 'dafs', [(f"{c}{'a' if m.group('amud') == '.' else 'b'}", None)], m.group(0)))
            continue
        a = gem(m.group('a'))
        b = gem(m.group('b')) if m.group('b') else None
        if not a:
            continue
        if book in BIBLE:
            out.append((BIBLE[book], 'chapters', [(str(c), i) for i in range(a, (b or a) + 1)] if (not b or b >= a) else [(str(c), a)], m.group(0)))
            continue
        mfile = MISHNAH.get(book)
        nch = max(len(texts.get(mfile, {}).get('chapters', {})) if mfile in texts else 0, NCH.get(book, 0)) or 99
        is_daf = book in TALMUD and (book in DAF_ONLY or c > nch or (m.group('pre') or '').startswith('בבלי'))  # לילה כז (T-556): "בבלי" מפורש – דף
        if is_daf and m.group('a') in ('א', 'ב'):
            locs = [(f"{c}{'a' if m.group('a') == 'א' else 'b'}", None)]
            if b == 2 and m.group('a') == 'א':
                locs.append((f'{c}b', None))
            out.append((TALMUD[book], 'dafs', locs, m.group(0)))
        elif mfile:
            out.append((mfile, 'chapters', [(str(c), i) for i in range(a, (b or a) + 1)] if (not b or b >= a) else [(str(c), a)], m.group(0)))
    # לילה כב: פרק שלם במקרא בלי פסוק ("תהלים כד") – כל הפרק
    if not out:
        m = re.search(r'(?<![א-ת])(?P<book>' + _alts(set(BIBLE)) + r')\s+(?P<c>' + NUM + r')\s*$', r.strip())
        if m and gem(m.group('c')):
            out.append((BIBLE[m.group('book')], 'chapters', [(str(gem(m.group('c'))), None)], m.group(0)))
    return out


NIQQUD = re.compile(r'[֑-ֽֿ-ׇ]')


def norm(s, ktiv=False):
    s = re.sub(r'<[^>]+>', ' ', s or '')
    # לילה כב: סוגריים עגולים – כתיב במקרא "(מחצצרים) [מחצרים]" ומראי מקום "(איכה ב ח)" ברמב"ם – אינם חלק מן הלשון
    s = re.sub(r'\*?\([^()]{0,80}\)', ' ', s)
    # לילה כב: שם ה' בכתובית ("ה'", "לה'", "בה'") = יהוה בנוסח ספריא
    s = re.sub(r"(?<![א-ת])([ולבמכש]?)ה['׳](?![א-ת])", r'\1יהוה', s)
    s = s.replace('־', ' ').replace('־', ' ')
    s = NIQQUD.sub('', s)
    s = s.translate(FINALS)
    s = re.sub(r'[^א-ת\s]', ' ', s)
    if ktiv:
        s = re.sub(r'ימ(?![א-ת])', 'ינ', s)   # עולים/עולין – לשון חכמים
        s = re.sub(r'[וי]', '', s)
    return ' '.join(s.split())


def load_texts(tdir):
    texts = {}
    for f in glob.glob(os.path.join(tdir, '*.json')):
        try:
            texts[os.path.basename(f)[:-5]] = json.load(open(f, encoding='utf-8'))
        except Exception:
            pass
    return texts


def flat(x):
    if isinstance(x, list):
        return ' '.join(flat(y) for y in x)
    return x if isinstance(x, str) else ''


def segments(t, file, kind, locs):
    """טקסט היעד (מנורמל בהמשך) לכל loc."""
    d = t.get(kind, {})
    res = []
    for ch, i in locs:
        v = d.get(ch)
        if v is None:
            continue
        if i is None:
            res.append(flat(v))
        elif isinstance(v, list) and 0 < i <= len(v):
            res.append(flat(v[i - 1]))
    return ' '.join(res)


# T-481: שם הקובץ במאגר ← שם הספר בספריא, כשהם שונים (הקובץ נשמר בשם הישן, ה-ref שבתוכו הוא השם בספריא)
SEFARIA_NAME = {'Mishneh_Torah,_Entering_the_Sanctuary': 'Mishneh_Torah,_Admission_into_the_Sanctuary',
                'Mishneh_Torah,_Disqualified_Offerings': 'Mishneh_Torah,_Sacrifices_Rendered_Unfit',
                'Mishneh_Torah,_Other_Sources_of_Impurity': 'Mishneh_Torah,_Other_Sources_of_Defilement',
                'Mishneh_Torah,_Sotah': 'Mishneh_Torah,_Woman_Suspected_of_Infidelity'}   # T-1029 (לילה מז)


def sefaria_ref(file, kind, locs):
    ch, i = locs[0]
    return f'{SEFARIA_NAME.get(file, file)}.{ch}' + (f'.{i}' if i else '')


def heb_num(n):
    out = ''
    for v, ch in sorted(((v, c) for c, v in GEM.items()), reverse=True):
        while n >= v:
            if n in (15, 16):
                return out + ('טו' if n == 15 else 'טז')
            out += ch
            n -= v
    return out


def fuzzy(q, t):
    qt, tt = q.split(), t.split()
    if not qt or not tt:
        return 0.0
    sm = difflib.SequenceMatcher(None, qt, tt, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(qt)


def check_piece(piece, tgt_text, whole_book):
    q, t = norm(piece), norm(tgt_text)
    if not q:
        return 'ריק', None
    if q in t:
        return 'אומת', None
    if norm(piece, True) in norm(tgt_text, True):
        return 'אומת (כתיב)', None
    if len(q.split()) >= 3 and fuzzy(norm(piece, True), norm(tgt_text, True)) >= 0.85:
        return 'דומה (שינויי נוסח)', None
    for loc, txt in whole_book:
        if q in norm(txt) or norm(piece, True) in norm(txt, True):
            return 'נמצא במקום אחר', loc
    return 'לא נמצא', None


def book_units(t, kind):
    for ch, v in t.get(kind, {}).items():
        if kind == 'dafs':
            yield ch, flat(v)
        elif isinstance(v, list):
            for i, x in enumerate(v, 1):
                yield f'{ch}.{i}', flat(x)


RANK = ['אומת', 'אומת (כתיב)', 'אומת בפרק (מספור הלכה שונה)', 'דומה (שינויי נוסח)', 'נמצא במקום אחר', 'נמצא אצל פרשן אחר', 'לא נמצא', 'ריק']

# ---------------------------------------------------------------------------------------------------------
# T-523 (סוכן ג, לילה כה): מפרשים – מיפוי מראה המקום של הפרשן לספריא ובדיקה מול data/texts/single_refs.json
# ומול קובצי מפרשים מלאים (Bartenura_on_Mishnah_Middot.json וכו'). זוהר, תיקוני זוהר, מהר"ל, רמ"ז – אינם בספריא
# במהדורה שמצוטטת (התרגום העברי של ממלכת הזוהר) – סטטוס נפרד "זוהר – ממלכת הזוהר" (נבדק שם, לפי quote_from).
# פרשן שלא נמצא אצלו אבל נמצא אצל פרשן אחר על אותו מקום – "נמצא אצל פרשן אחר" (ייחוס לבדיקה).
PARSHANIM = [  # (תבנית בשם, מפתח)
    (r'ר\' עובדיה מברטנורא|מברטנורא|ברטנורא|הרע"ב', 'bartenura'),
    (r'מלאכת שלמה', 'melekhet'),
    (r'תוספות יום טוב|תוי"ט', 'tyt'),
    (r'תפארת ישראל', 'tiferet'),
    (RX_TIF_SHORT, 'tiferet'),   # סבב הענן 22.12.2026 13:35: "יכין"/"בועז" לפני שם מסכת משנה
    (r'כסף משנה', 'kesef'),
    (r'לחם משנה', 'lechem'),   # T-598 (סוכן ג, לילה כט)
    (r'משנה למלך', 'mlamelech'),
    (r'ראב"ד|השגות הראב"ד', 'raavad'),
    (r'רדב"ז', 'radbaz'),
    (r'מהר"י קורקוס', 'kurkus'),   # T-1207 (סוכן ד, תחנה 5): מהר"י קורקוס על הרמב"ם – בקובץ המשותף עם הרדב"ז (Commentary_of_Mahari_Kurkus_and_Radbaz_on_...)
    (r'פירוש המשניות', 'pihamish'),
    (r'רש"י', 'rashi'),
    (r'תוספות(?!\s*(?:יום טוב|יו"ט))', 'tosafot'),   # T-686 (סוכן ג, לילה לג): תוספות על הבבלי – Tosafot_on_<מסכת> (לפי דף)
    (r'מצודת דוד', 'metzudat'), (r'מצודת ציון', 'metzion'), (r'רד"ק', 'radak'), (r'מלבי"ם', 'malbim'),   # T-817 (סוכן ג, לילה מב)
    (r'רמב"ן', 'ramban'),
    (r'(?<![א-ת])ר"ן(?![א-ת])', 'ran'),   # T-1429 (סוכן ג, תחנה 11): הר"ן על הבבלי (נדרים) – Ran_on_<מסכת> (לפי דף), רק כשנזכר במפורש
    (r'ריטב"א', 'ritva'),   # T-1212(א) (סוכן ג, תחנה 5): חידושי הריטב"א על הבבלי – Ritva_on_<מסכת> (לפי דף), רק כשנזכר במפורש
    (r'רא"ם|מזרחי', 'mizrachi'),   # T-983/T-1010 (סוכן ג, לילה מה): הרא"ם על רש"י – single_refs "Mizrachi:Mizrachi,_Exodus.25.29"
    (r'רלב"ג', 'ralbag'),   # T-945/T-977 (סוכן ג, לילה מד): רלב"ג ביאור המילות על התורה – single_refs (Ralbag_Beur_HaMilot_on_Torah,_Exodus.25.30)   # T-657 (סוכן ג, לילה לב): Ramban_on_Exodus וכו' – data/texts
    # T-913 (סוכן ג, לילה מג): "המפרש" על בבלי תמיד (בספריא: Commentary of the Rosh on Tamid, דפוס וילנא); T-944 (לילה מד): הקובץ שונה ל-data/texts/Commentary_of_the_Rosh_on_Tamid.json
    (r'המפרש|פירוש הרא"ש', 'mefaresh'),
    (r'פירוש על|פירוש ב', 'anon'),
]
ZOHAR = re.compile(r'זוהר|זהר|תיקוני|מהר"ל|רמ"ז|אור יקר|שולחן ערוך')
PARSHAN_STRIP = re.compile(r'\(?(?:' + '|'.join(x for x, _ in PARSHANIM) + r'|ומלאכת שלמה|ו(?=תפארת)|ורש"י)\)?')
MISHNAH_FAM = ['bartenura', 'tyt', 'melekhet', 'tiferet', 'pihamish']
MT_FAM = ['kesef', 'raavad', 'radbaz', 'kurkus', 'lechem', 'mlamelech']
FAM_NAME = {'bartenura': ['Bartenura_on_{m}'], 'tyt': ['Tosafot_Yom_Tov_on_{m}'], 'melekhet': ['Melekhet_Shlomo_on_{m}'],
            'tiferet': ['Yachin_on_{m}', 'Boaz_on_{m}'], 'pihamish': ['Rambam_on_{m}'],
            'kesef': ['Kessef_Mishneh_on_{t}'], 'raavad': ['Raavad_on_{t}', 'Hasagot_HaRaavad_on_{t}'],
            'lechem': ['Lechem_Mishneh_on_{t}'], 'mlamelech': ['Mishneh_LaMelech_on_{t}'], 'radbaz': ['Radbaz_on_{t}', 'Commentary_of_Mahari_Kurkus_and_Radbaz_on_{t}'], 'kurkus': ['Commentary_of_Mahari_Kurkus_and_Radbaz_on_{t}'], 'rashi': ['Rashi_on_{b}'], 'ramban': ['Ramban_on_{b}'],
            'tosafot': ['Tosafot_on_{b}'], 'ritva': ['Ritva_on_{b}'], 'ran': ['Ran_on_{b}'], 'mefaresh': ['Commentary_of_the_Rosh_on_{b}', 'Rashi_on_{b}'],   # T-944 (לילה מד): שם הקובץ כשם הספר בספריא; הישן – גיבוי
            # T-817 (סוכן ג, לילה מב): מפרשי נביאים – single_refs (Metzudat_David_on_Ezekiel.40.42 וכו')
            'ralbag': ['Ralbag_Beur_HaMilot_on_Torah,_{b}'],
            'mizrachi': ['Mizrachi:Mizrachi,_{b}'],   # T-1010 (לילה מה)
            'metzudat': ['Metzudat_David_on_{b}'], 'metzion': ['Metzudat_Zion_on_{b}'], 'radak': ['Radak_on_{b}'], 'malbim': ['Malbim_on_{b}']}
HEB_PARSHAN = {'bartenura': 'ברטנורא', 'tyt': 'תוספות יום טוב', 'melekhet': 'מלאכת שלמה', 'tiferet': 'תפארת ישראל',
               'pihamish': 'פירוש המשניות לרמב"ם', 'kesef': 'כסף משנה', 'raavad': 'ראב"ד', 'radbaz': 'רדב"ז', 'kurkus': 'מהר"י קורקוס', 'rashi': 'רש"י',
               'lechem': 'לחם משנה', 'mlamelech': 'משנה למלך', 'ramban': 'רמב"ן', 'tosafot': 'תוספות', 'ritva': 'ריטב"א', 'ran': 'ר"ן', 'mefaresh': 'המפרש (פירוש הרא"ש) על תמיד',
               'ralbag': 'רלב"ג', 'mizrachi': 'רא"ם (מזרחי)', 'metzudat': 'מצודת דוד', 'metzion': 'מצודת ציון', 'radak': 'רד"ק', 'malbim': 'מלבי"ם'}
# שם הקובץ ב-data/texts כשהוא שונה משם הספר בספריא
FILE_ALIAS = {'Kessef_Mishneh_on_Mishneh_Torah,_The_Chosen_Temple': 'Kesef_Mishneh_on_Mishneh_Torah,_The_Chosen_Temple',
              # T-645 (לילה לב)
              'Kessef_Mishneh_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings': 'Kesef_Mishneh_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings',
              # T-735 (סוכן ג, לילה לה)
              'Kessef_Mishneh_on_Mishneh_Torah,_Service_on_the_Day_of_Atonement': 'Kesef_Mishneh_on_Mishneh_Torah,_Service_on_the_Day_of_Atonement',
              'Kessef_Mishneh_on_Mishneh_Torah,_Sacrificial_Procedure': 'Kesef_Mishneh_on_Mishneh_Torah,_Sacrificial_Procedure',
              'Kessef_Mishneh_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein': 'Kesef_Mishneh_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein',   # T-1134 (תחנה 3)
              'Kessef_Mishneh_on_Mishneh_Torah,_Red_Heifer': 'Kesef_Mishneh_on_Mishneh_Torah,_Red_Heifer',   # T-1029 (לילה מז)
              # T-1323 / T-1341 (סוכן ג, תחנה 8)
              'Kessef_Mishneh_on_Mishneh_Torah,_Things_Forbidden_on_the_Altar': 'Kesef_Mishneh_on_Mishneh_Torah,_Things_Forbidden_on_the_Altar',
              'Kessef_Mishneh_on_Mishneh_Torah,_Prayer_and_the_Priestly_Blessing': 'Kesef_Mishneh_on_Mishneh_Torah,_Prayer_and_the_Priestly_Blessing',
              'Bartenura_on_Pirkei_Avot': 'Bartenura_on_Mishnah_Avot'}


# T-1433 (סוכן ג, תחנה 11): תוספות, ריטב"א ור"ן הם מפרשי הבבלי בלבד – "תוספות יומא ו,א" הוא דף ו עמוד א, לא משנה יומא ו,א
# (עד עכשיו נקרא כמשנה כשמספר הדף ≤ מספר פרקי המסכת, ונדרש לכתוב "תוספות בבלי יומא ו,א"). גם בהמשך "; יב,ב" של אותו מפרש.
# תוספות יום טוב אינו בכלל (מפרש משנה).
# T-1467 (סוכן ג, תחנה 12): גם "רש"י <מסכת> <דף>,<עמוד>" – דף. רש"י נכתב גם על מקרא, אבל שמות המסכתות שב-TALMUD אינם שמות
# ספרי מקרא, ו"רש"י שמות כח,מ" אינו נתפס כאן כלל; פירוש רש"י למסכת מסודר לפי דף בלבד (Rashi_on_<מסכת>: dafs), ולכן
# "רש"י יומא ו,א" אינו יכול להיות משנה ו,א. עד עכשיו נקרא כמשנה, והציטוט נבדק מול מפרשי המשנה ולא מול רש"י.
# נשאר כמו שהיה: "רש"י על משנה יומא ג,א" (המילה "משנה" מפסיקה), "(ורש"י כט,יח)", ו"רש"י תמיד <פחות מכה>" – הבבלי של תמיד
# מתחיל בדף כה,ב, ומספר קטן שם אינו דף.
_AMUD = NUM + r'\s*,\s*[אב](?![א-ת"\'])(?:\s*[–-]\s*ב(?![א-ת"\']))?'
RX_BAVLI_ONLY = re.compile(r'(?P<p>תוספות(?!\s*(?:יום טוב|יו"ט))|ריטב"א|(?<![א-ת])ר"ן|רש"י)\s+(?:על\s+)?(?:מסכת\s+)?(?P<book>' + _alts(set(TALMUD)) + r')\s+'
                           r'(?P<rest>' + _AMUD + r'(?:\s*;\s*' + _AMUD + r')*)')
FIRST_DAF = {'תמיד': 25}


def bavli_only(r):
    """'תוספות יומא ו,א; יב,ב' ← 'תוספות בבלי יומא ו,א; בבלי יומא יב,ב' (כך parse_ref קורא דף ועמוד)."""
    def sub(m):
        parts = [x.strip() for x in m.group('rest').split(';')]
        if m.group('p') == 'רש"י' and any((gem(re.match(NUM, x).group(0)) or 0) < FIRST_DAF.get(m.group('book'), 2) for x in parts):
            return m.group(0)
        return m.group('p') + ' ' + '; '.join('בבלי %s %s' % (m.group('book'), x) for x in parts)
    return RX_BAVLI_ONLY.sub(sub, r)


def parshan_keys(ref, quote=''):
    r = norm_ref_text(ref or '') + ' ' + ' '.join(re.findall(r'\(([^)]*)\)', norm_ref_text(quote or '')))
    keys = [k for rx, k in PARSHANIM if re.search(rx, r)]
    return keys


def parshan_refs(ref, quote, texts):
    """[(key, sefaria_ref)] – מועמדים: הפרשן שנזכר תחילה, ואחריו שאר פרשני אותה משפחה (לבדיקת ייחוס)."""
    keys = parshan_keys(ref, quote)
    if not keys:
        return None, []
    # "במדבר כט,לא (ורש"י כט,יח)" – הפסוק שבסוגריים הוא של רש"י; מוסיפים אותו כיעד
    r = bavli_only(norm_ref_text(ref))   # T-1433 (תחנה 11)
    extra = re.findall(r'\(ו?רש"י\s+(' + NUM + r'\s*,\s*' + NUM + r')\)', r)
    base = parse_ref(r, texts, allow_comment=True)
    if extra and base and base[0][0] in BIBLE.values():
        bk = [k for k, v in BIBLE.items() if v == base[0][0]][0]
        base = base + parse_ref(bk + ' ' + extra[0], texts)
    # T-758 (סוכן ג, לילה לו): "פירוש המשניות לרמב"ם, מידות ה" – פרק שלם בלי מספר משנה ← כל הפרק אצל המפרש
    if not base:
        m = re.search(r'(?<![א-ת])(?P<book>' + _alts(set(MISHNAH)) + r')\s+(?P<c>' + NUM + r')(?![א-ת,])\s*(?:$|[;)\]])', r.strip())
        if m and gem(m.group('c')):
            base = [(MISHNAH[m.group('book')], 'chapters', [(str(gem(m.group('c'))), None)], m.group(0).strip())]
    out = []
    for file, kind, locs, label in base or []:
        if file in BIBLE.values() or kind == 'dafs':
            fam = ['rashi'] + (['ramban'] if 'ramban' in keys and kind != 'dafs' else []) + (['tosafot'] if kind == 'dafs' else []) + (['mefaresh'] if 'mefaresh' in keys and kind == 'dafs' else []) + (['ritva'] if 'ritva' in keys and kind == 'dafs' else []) + (['ran'] if 'ran' in keys and kind == 'dafs' else [])
            if file in BIBLE.values():   # T-817 (לילה מב): מפרשי נביאים – רק כשנזכרו במפורש
                fam += [k for k in ('metzudat', 'metzion', 'radak', 'malbim', 'ralbag', 'mizrachi') if k in keys]
        elif file.startswith('Mishnah_') or file == 'Pirkei_Avot':
            fam = MISHNAH_FAM
        elif file.startswith('Mishneh_Torah'):
            fam = MT_FAM
        else:
            fam = []
        stated = [k for k in keys if k in fam]
        if 'anon' in keys and not stated:
            stated = fam[:]
        order = stated + [k for k in fam if k not in stated]
        for k in order:
            for pat in FAM_NAME[k]:
                book = pat.format(m=file if file != 'Pirkei_Avot' else 'Pirkei_Avot', t=SEFARIA_NAME.get(file, file).replace('Mishneh_Torah,_The_Chosen_Temple', 'Mishneh_Torah,_The_Chosen_Temple'), b=file)
                if k == 'kesef' and 'Chosen_Temple' in file:
                    book = 'Kessef_Mishneh_on_Mishneh_Torah,_The_Chosen_Temple'
                for ch, i in locs:
                    sref = f'{book}.{ch}' + (f'.{i}' if i else '')
                    out.append((k, sref, k in stated))
    return keys, out


def parshan_text(sref, texts):
    sr = texts.get('single_refs', {})
    # T-654 (לילה לב): ליכין/בועז יש עכשיו קובץ מלא – הוא קודם ל-single_refs (שם נשמר דיבור אחד, לא תמיד של המשנה)
    if sref in sr and not (sref.startswith(('Yachin_on_', 'Boaz_on_')) and sref.rsplit('.', 2)[0] in texts):
        return flat(sr[sref].get('he')) if sr[sref].get('he') else None, sr[sref].get('version')
    book, _, loc = sref.rpartition('.')
    parts = sref.split('.')
    # ספר מלא: <book>.<ch>.<i>
    for nparts in (2, 1):
        bk = '.'.join(parts[:-nparts])
        f = FILE_ALIAS.get(bk, bk)
        # T-688 (סוכן ג, לילה לג): מפרשי הבבלי כספרים מלאים לפי דף (Rashi_on_Yoma.json וכו': {"dafs": {"37a": [[...]]}})
        if nparts == 1 and f in texts and texts[f].get('dafs'):
            v = texts[f]['dafs'].get(parts[-1])
            return (flat(v) if v else None), (texts[f].get('versions') or [[None]])[0][0]
        if f in texts and texts[f].get('chapters'):
            locs = parts[-nparts:]
            v = texts[f]['chapters'].get(locs[0])
            if v is None:
                return None, None
            # T-654 (לילה לב): יכין/בועז המלאים נשמרו לפי דיבור (לא לפי משנה) – בודקים מול כל הפרק;
            # T-1352 (תחנה 9): כשיש בקובץ mishnah_map לפרק – רק דיבורי אותה משנה (הידוק). בלי מפה לפרק – כמו קודם
            if len(locs) == 2 and f.startswith(('Yachin_on_', 'Boaz_on_')):
                seg = _mm.segments_of(texts[f], locs[0], locs[1])
                if seg is not None:
                    return flat(seg), (texts[f].get('versions') or [[None]])[0][0]
            if len(locs) == 2 and not f.startswith(('Yachin_on_', 'Boaz_on_')):
                i = int(locs[1])
                v = v[i - 1] if isinstance(v, list) and 0 < i <= len(v) else None
            return (flat(v) if v else None), (texts[f].get('versions') or [[None]])[0][0]
    return None, None


def parshan_other_units(sref, texts):
    """T-1352: [(פרק.משנה, טקסט)] של שאר משניות הפרק אצל יכין/בועז – רק כשיש mishnah_map לפרק; אחרת []."""
    parts = sref.split('.')
    if len(parts) < 3 or not sref.startswith(('Yachin_on_', 'Boaz_on_')):
        return []
    f = FILE_ALIAS.get('.'.join(parts[:-2]), '.'.join(parts[:-2]))
    if f not in texts or _mm.segments_of(texts[f], parts[-2], parts[-1]) is None:
        return []
    return [(loc, flat(seg)) for loc, seg in _mm.other_units(texts[f], parts[-2], parts[-1])]


def verify_parshan(quote, ref, texts, quote_from=''):
    keys, cands = parshan_refs(ref, quote, texts)
    if not keys or not cands:
        if ZOHAR.search(norm_ref_text(ref or '')):
            if 'ממלכת הזוהר' in (quote_from or '') or 'xn--8dbacdxfna0hp' in (quote_from or '') or 'זוהר רבא' in (ref or ''):
                return {'status': 'זוהר – ממלכת הזוהר', 'note': 'לא בספריא; מקושר לממלכת הזוהר (quote_from/url) – נבדק שם'}
            return {'status': 'זוהר – לא נבדק'}
        return {'status': 'פרשן – לא נבדק', 'note': 'אין מיפוי לספריא'}
    q = re.sub(r'\([^)]*\)|\[[^\]]*\]', ' ', quote)
    pieces = [p for p in re.split(r'\s*(?:…|\.\.\.)\s*|\s+[-–—]\s+', q) if norm(p)]
    best, needed = None, []
    sr = texts.get('single_refs', {})
    stated_seen = False
    for k, sref, stated in cands:
        if sref in sr and not sr[sref].get('he'):
            continue   # אין בספריא / נוסח מוגן – לא נדרש שוב
        stated_seen = stated_seen or stated
        txt, version = parshan_text(sref, texts)
        if txt is None:
            needed.append(sref)
            continue
        # T-1352 (תחנה 9): יכין/בועז עם מפת משניות – לשון שנמצאת רק בדיבורי משנה אחרת באותו פרק: "נמצא במקום אחר"
        units = parshan_other_units(sref, texts)
        res = [check_piece(p, txt, units) for p in pieces]
        st = max((r[0] for r in res), key=RANK.index) if res else 'ריק'
        found_at = next((r[1] for r in res if r[1]), None)
        if not stated and st in ('אומת', 'אומת (כתיב)', 'דומה (שינויי נוסח)'):
            st = 'נמצא אצל פרשן אחר'
        # T-913 (לילה מג): Rashi_on_Tamid במאגר = Commentary_of_the_Rosh_on_Tamid בספריא (קישור אמיתי)
        sref_url = sref.replace('Rashi_on_Tamid.', 'Commentary_of_the_Rosh_on_Tamid.').replace('Mizrachi:', '')
        cand = {'status': st, 'sefaria': sref_url, 'url': SEFARIA_URL.format(sref_url), 'version': version, 'parshan': HEB_PARSHAN.get(k, k)}
        if found_at and st == 'נמצא במקום אחר':
            cand['found_at'] = sref.rsplit('.', 2)[0] + ' (משנה ' + found_at + ')'
        if best is None or RANK.index(cand['status']) < RANK.index(best['status']):
            best = cand
    if best is None or (best['status'] in ('לא נמצא', 'ריק') and needed):
        r = {'status': 'פרשן – לא נבדק', 'note': 'חסר טקסט – להוסיף ל-fetch_texts (single)', 'needed': needed}
        return r
    if not stated_seen and best['status'] in ('לא נמצא', 'ריק') and not needed:
        # הפרשן שנזכר (למשל מלאכת שלמה, בועז) אינו בספריא, והלשון אינה אצל פרשני ספריא על אותו מקום
        return {'status': 'פרשן – לא בספריא', 'note': 'הפרשן שנזכר אינו בספריא; הלשון אינה אצל פרשני ספריא על המקום (לפי quote_from – נבדק במקור אחר)',
                'checked': [c[1] for c in cands]}
    if needed and best['status'] not in ('אומת', 'אומת (כתיב)'):
        best['needed'] = needed
    best['kind'] = 'פרשן'
    return best




# T-755 (סוכן ג, לילה לו): מראי מקום שאין להם ספר מלא ב-data/texts אבל יש להם דף/סימן ב-single_refs.json
# (טור אורח חיים מח ← Tur,_Orach_Chayim.48; עירובין מו,ב ← Eruvin.46b; בבא בתרא ג,ב ← Bava_Batra.3b)
SINGLE_BOOKS = {'עירובין': 'Eruvin', 'בבא בתרא': 'Bava_Batra', 'תמורה': 'Temurah'}   # T-1013 (סוכן ג, לילה מו): תמורה לד,א
# T-817 (סוכן ג, לילה מב): בית יוסף או"ח <סימן> ← Beit_Yosef,_Orach_Chayim.<n> (single_refs; הספר המלא נעצר בסימן לג)
RX_BY = re.compile(r'בית\s+יוסף\s+(?:או"ח|אורח\s+חיים)\s*,?\s*(?:סימן\s+|סי\'\s*)?(?P<s>' + NUM + r')')
# T-1393 (סוכן ג, תחנה 10): שולחן ערוך אורח חיים <סימן>[,<סעיף>] ← Shulchan_Arukh,_Orach_Chayim.<סימן>[.<סעיף>] (single_refs – סימן שלם;
# כשנכתב סעיף, הציטוט נבדק מול הסעיף לבדו). הספר כולו (697 סימנים) אינו ב-data/texts – רק הסימנים שהובאו.
RX_SA = re.compile(r'(?:שולחן\s+ערוך|שו"ע|שו״ע)\s+(?:או"ח|או״ח|אורח\s+חיים)\s*,?\s*(?:סימן\s+|סי\'\s*)?(?P<s>' + NUM + r')(?:\s*,\s*(?:סעיף\s+)?(?P<h>' + NUM + r'))?')
RX_TUR = re.compile(r'טור\s+(?:או"ח|אורח\s+חיים)\s*,?\s*(?:סימן\s+|סי\'\s*)?(?P<s>' + NUM + r')')
# T-1013 (סוכן ג, לילה מו): תוספתא יומא (בספריא Tosefta_Yoma – וילנא, Public Domain; וגם "כיפורים") <פרק>[,<הלכה>] ← Tosefta_Yoma.<פרק>
# T-1095 (סוכן ג, תחנה 2): גם תוספתא סוכה (Tosefta_Sukkah – וילנא, Public Domain) – אותו מנגנון, רק שם הספר נוסף
RX_TOSEFTA = re.compile(r'תוספתא\s+(?P<tb>יומא|כיפורים|כפורים|יום\s+הכיפורים|סוכה)\s+(?:פרק\s+)?(?P<c>' + NUM + r')(?:\s*,\s*(?P<h>' + NUM + r'))?')
RX_SDAF = re.compile(r'(?<![א-ת])(?P<book>' + '|'.join(SINGLE_BOOKS) + r')\s+(?P<d>' + NUM + r')\s*,\s*(?P<a>[אב])(?![א-ת])')


def single_target(ref, texts):
    r = norm_ref_text(ref or '')
    m = RX_BY.search(r)
    if m and gem(m.group('s')):
        return f"Beit_Yosef,_Orach_Chayim.{gem(m.group('s'))}"
    m = RX_SA.search(r)
    if m and gem(m.group('s')):
        return f"Shulchan_Arukh,_Orach_Chayim.{gem(m.group('s'))}" + (f".{gem(m.group('h'))}" if m.group('h') and gem(m.group('h')) else '')
    m = RX_TUR.search(r)
    if m and gem(m.group('s')):
        return f"Tur,_Orach_Chayim.{gem(m.group('s'))}"
    m = RX_TOSEFTA.search(r)
    if m and gem(m.group('c')):
        return f"Tosefta_{'Sukkah' if m.group('tb') == 'סוכה' else 'Yoma'}.{gem(m.group('c'))}"
    m = RX_SDAF.search(r)
    if m and gem(m.group('d')):
        return f"{SINGLE_BOOKS[m.group('book')]}.{gem(m.group('d'))}{'a' if m.group('a') == 'א' else 'b'}"
    return None


def verify_single(quote, sref, texts):
    e = texts.get('single_refs', {}).get(sref)
    # T-1393 (סוכן ג, תחנה 10): "Shulchan_Arukh,_Orach_Chayim.<סימן>.<סעיף>" – הסימן שלם ב-single_refs; בודקים מול הסעיף לבדו
    ms = re.match(r'^(Shulchan_Arukh,_Orach_Chayim\.\d+)\.(\d+)$', sref or '')
    if ms and not e:
        e0 = texts.get('single_refs', {}).get(ms.group(1))
        he = (e0 or {}).get('he')
        if isinstance(he, list) and 0 < int(ms.group(2)) <= len(he):
            e = {'he': [he[int(ms.group(2)) - 1]], 'version': e0.get('version')}
    if not e or not e.get('he'):
        # T-838 (סוכן ג, לילה לט): ספר מלא מן החווה (Tur,_Orach_Chayim.json לפי סימן; Eruvin.json לפי דף) – קודם ל"אין טקסט"
        book, _, loc = sref.rpartition('.')
        t = texts.get(book) or {}
        v = (t.get('chapters') or {}).get(loc) or (t.get('dafs') or {}).get(loc)
        if v:
            e = {'he': v, 'version': (t.get('versions') or [[None]])[0][0]}
    if not e or not e.get('he'):
        return {'status': 'אין טקסט', 'books': [sref]}
    q = re.sub(r'\([^)]*\)|\[[^\]]*\]', ' ', quote)
    pieces = [p for p in re.split(r'\s*(?:…|\.\.\.)\s*|\s+[-–—]\s+', q) if norm(p)]
    res = [check_piece(p, flat(e['he']), []) for p in pieces]
    st = max((x[0] for x in res), key=RANK.index) if res else 'ריק'
    return {'status': st, 'sefaria': sref, 'url': SEFARIA_URL.format(sref), 'version': e.get('version'), 'matched_ref': sref}


def verify(quote, ref, texts, quote_from=''):
    # T-817 (סוכן ג, לילה מב): "רמב"ם מעשה הקרבנות א,ז; כסף משנה שם; ..." – הציטוט הוא לשון המקור הראשון; בודקים אותו לבדו תחילה
    # (אחרת שם פרשן שנזכר אחרי ";" מעביר את הכול למסלול הפרשנים ו"חסר טקסט")
    if ref and ';' in ref:
        first = ref.split(';')[0].strip()
        if first and not COMMENT.search(norm_ref_text(first)) and isinstance(parse_ref(first, texts), list) and parse_ref(first, texts):
            r1 = verify(quote, first, texts, quote_from)
            if r1 and r1.get('status') in ('אומת', 'אומת (כתיב)'):
                r1['note'] = 'אומת מול מראה המקום הראשון ברשימה'
                return r1
    # T-1013 (סוכן ג, לילה מו): "תוספתא יומא ב,ה" – לא משנת יומא; ישר ל-single_refs (Tosefta_Yoma.2)
    if ref and RX_TOSEFTA.search(norm_ref_text(ref)):
        return verify_single(quote, single_target(ref, texts), texts)
    targets = parse_ref(ref, texts)
    if targets == 'פרשן':
        return verify_parshan(quote, ref, texts, quote_from)
    if not targets:
        sr = single_target(ref, texts)
        if sr:
            return sr if isinstance(sr, dict) else verify_single(quote, sr, texts)
        return {'status': 'אין מראה מקום מזוהה'}
    have = [tg for tg in targets if tg[0] in texts]
    if not have:
        return {'status': 'אין טקסט', 'books': sorted({tg[0] for tg in targets})}
    if any(COMMENT.search(x) for x in re.findall(r'\(([^)]*)\)', quote)):
        return verify_parshan(quote, ref, texts, quote_from)
    quote = re.sub(r'\([^)]*\)|\[[^\]]*\]', ' ', quote)
    # "…", "..." וגם " - " / " – " (מקף מוקף רווחים) – סימני השמטה בציטוטי הפרויקט: כל קטע נבדק לחוד
    pieces = [p for p in re.split(r'\s*(?:…|\.\.\.)\s*|\s+[-–—]\s+', quote) if norm(p)]
    best = None
    for file, kind, locs, label in have:
        t = texts[file]
        tgt = segments(t, file, kind, locs)
        # בגמרא – גם העמוד הסמוך (ציטוט שגולש מעמוד לעמוד)
        if kind == 'dafs':
            n = int(re.match(r'\d+', locs[0][0]).group())
            tgt += ' ' + ' '.join(flat(t['dafs'].get(k, '')) for k in (f'{n}a', f'{n}b', f'{n + 1}a'))
        units = list(book_units(t, kind))
        res = [check_piece(p, tgt, units) for p in pieces]
        st = max((r[0] for r in res), key=RANK.index) if res else 'ריק'
        other = [r[1] for r in res if r[1]]
        if st == 'נמצא במקום אחר' and kind == 'chapters' and file.startswith('Mishneh_Torah') and all(
                (o or '').split('.')[0] == locs[0][0] for o in other) and all(r[0] in ('אומת', 'אומת (כתיב)', 'נמצא במקום אחר') for r in res):
            st = 'אומת בפרק (מספור הלכה שונה)'
        cand = {'status': st, 'sefaria': sefaria_ref(file, kind, locs), 'url': SEFARIA_URL.format(sefaria_ref(file, kind, locs)),
                'version': (t.get('versions') or [[None]])[0][0], 'matched_ref': label}
        if other:
            cand['found_at'] = f'{file}.{other[0]}'
        if best is None or RANK.index(cand['status']) < RANK.index(best['status']):
            best = cand
    return best


def walk(o, path=''):
    if isinstance(o, dict):
        yield path, o
        for k, v in o.items():
            yield from walk(v, f'{path}/{k}' if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f'{path}/{i}' if path else str(i))


QKEY = re.compile(r'^quote(?:_short|\d*)$')


def collect(root):
    items = []
    for f in sorted(glob.glob(os.path.join(root, 'entries', '*.json'))):
        if f.endswith('bundle.json'):
            continue
        d = json.load(open(f, encoding='utf-8'))
        for path, o in walk(d):
            ref = o.get('ref') or o.get('source_ref') or o.get('source')
            for k, v in o.items():
                if QKEY.match(k) and isinstance(v, str) and v.strip():
                    items.append({'file': os.path.relpath(f, root).replace(os.sep, '/'), 'path': f'{path}/{k}', 'ref': ref, 'quote': v,
                                  'quote_from': ' '.join(str(o.get(x) or '') for x in ('quote_from', 'url'))})
    lv = json.load(open(os.path.join(root, 'data', 'lashon_verified.json'), encoding='utf-8'))
    for ref, o in lv.get('refs', {}).items():
        if isinstance(o, dict):
            for k, v in o.items():
                if QKEY.match(k) and isinstance(v, str) and v.strip():
                    items.append({'file': 'data/lashon_verified.json', 'path': f'refs/{ref}/{k}', 'ref': ref, 'quote': v})
    sp = os.path.join(root, 'data', 'sources_map.json')
    if os.path.exists(sp):
        sm = json.load(open(sp, encoding='utf-8'))
        for eid, e in sm.get('entries', {}).items():
            for i, q in enumerate(e.get('quotes', []) or []):
                if isinstance(q, dict) and isinstance(q.get('quote'), str):
                    items.append({'file': 'data/sources_map.json', 'path': f'entries/{eid}/quotes/{i}/quote', 'ref': q.get('ref'), 'quote': q['quote']})
    return items


def get_parent(d, path):
    parts = path.split('/')[:-1]
    o = d
    for p in parts:
        o = o[int(p)] if isinstance(o, list) else o[p]
    return o


def apply(root, items):
    ok = {'אומת', 'אומת (כתיב)'}
    changed = collections.Counter()
    byfile = collections.defaultdict(list)
    for it in items:
        byfile[it['file']].append(it)
    for f, its in byfile.items():
        p = os.path.join(root, f)
        d = json.load(open(p, encoding='utf-8'))
        n = 0
        if f.startswith('entries/'):
            for it in its:
                if it['result']['status'] not in ok:
                    continue
                o = get_parent(d, it['path'])
                qf = o.get('quote_from', '')
                if isinstance(qf, str) and re.search(r'לא\s+אומת', qf):
                    o['quote_from'] = f"ספריא ({it['result'].get('version') or 'נוסח ספריא'}) – אומת מול data/texts, {TODAY} (verify_quote)"
                    if not o.get('url'):   # לילה כה: url_sefaria אינו בסכמת הערכים (validate_entries) – רק url ריק מתמלא
                        o['url'] = it['result']['url']
                    n += 1
        elif f == 'data/sources_map.json':
            for it in its:
                if it['result']['status'] not in ok:
                    continue
                o = get_parent(d, it['path'])
                if re.search(r'לא\s+אומת', o.get('status', '')):
                    o['status'] = f"אומת – ספריא (data/texts, verify_quote) {TODAY}"
                    n += 1
        elif f == 'data/lashon_verified.json':
            per = collections.defaultdict(list)
            for it in its:
                per[it['ref']].append(it['result'])
            for ref, rs in per.items():
                o = d['refs'][ref]
                st = max((r['status'] for r in rs), key=lambda s: RANK.index(s) if s in RANK else 99)
                o['sefaria_check'] = {'status': st, 'url': rs[0].get('url'), 'version': rs[0].get('version'),
                                      'on': f'{TODAY} (verify_quote, לילה כא)'}
                if rs[0].get('found_at'):
                    o['sefaria_check']['found_at'] = rs[0]['found_at']
                n += 1
        if n:
            with open(p, 'w', encoding='utf-8') as fh:
                json.dump(d, fh, ensure_ascii=False, indent=1)
                fh.write('\n')
            changed[f] = n
    return changed


def zohar_key(s):
    s = re.sub(r'[֑-ׇ]', '', (s or '').replace('־', ' '))
    return re.sub(r'\s+', ' ', re.sub(r'[^א-ת ]', ' ', s)).strip()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--texts', default=None)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--out', default=None)
    ap.add_argument('--write_needed', action='store_true', help='T-523: כתיבת data/texts/single_needed.json')
    a = ap.parse_args(argv)
    texts = load_texts(a.texts or os.path.join(a.root, 'data', 'texts'))
    items = collect(a.root)
    for it in items:
        it['result'] = verify(it['quote'], it['ref'], texts, it.pop('quote_from', '') or '')
    # T-531 (סוכן ג, לילה כו): ציטוטי זוהר שאומתו במחבר ממלכת הזוהר (data/zohar_check.json, לפי לשון הציטוט בלי ניקוד)
    zp = os.path.join(a.root, 'data', 'zohar_check.json')
    zc = json.load(open(zp, encoding='utf-8')).get('items', {}) if os.path.exists(zp) else {}
    for it in items:
        if it['result']['status'].startswith('זוהר'):
            z = zc.get(zohar_key(it['quote']))
            if z:
                it['result'] = {'status': 'זוהר – אומת' if z['status'] == 'אומת' else 'זוהר – ' + z['status'],
                                'zohar_check': {k: z[k] for k in ('status', 'source_ref', 'url', 'id', 'note') if k in z}}
            else:
                it['result']['zohar_check'] = {'status': 'לא נבדק'}
    summ = collections.Counter(it['result']['status'] for it in items)
    # T-523: מראי מקום של פרשנים שחסר להם טקסט – לרשימה של fetch_texts (מצב single)
    need = sorted({n for it in items for n in it['result'].get('needed', [])})
    np_ = os.path.join(a.texts or os.path.join(a.root, 'data', 'texts'), 'single_needed.json')
    if a.write_needed:
        with open(np_, 'w', encoding='utf-8') as fh:
            json.dump(need, fh, ensure_ascii=False, indent=0)
            fh.write('\n')
    parsh = collections.Counter(it['result']['status'] for it in items if it['result'].get('kind') == 'פרשן' or
                                it['result']['status'].startswith(('פרשן', 'זוהר')))
    by_file = collections.defaultdict(collections.Counter)
    for it in items:
        by_file[it['file'].split('/')[0] if it['file'].startswith('entries') else it['file']][it['result']['status']] += 1
    rep = {'tool': 'verify_quote (T-198)', 'generated': datetime.date.today().isoformat(), 'texts': sorted(texts),
           'summary': dict(summ), 'parshanim': dict(parsh), 'single_needed': len(need), 'by_source': {k: dict(v) for k, v in by_file.items()}, 'items': items}
    with open(a.out or os.path.join(a.root, 'data', 'quote_check.json'), 'w', encoding='utf-8') as fh:
        json.dump(rep, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    wd = os.path.join(a.root, 'work', 'verify_quote')
    os.makedirs(wd, exist_ok=True)
    lines = ['# אימות ציטוטים מול data/texts (ספריא) – verify_quote', '', f'ספרים: {len(texts)} · ציטוטים: {len(items)}', '',
             '| סטטוס | מספר |', '|---|---|'] + [f'| {k} | {v} |' for k, v in summ.most_common()] + ['', '## לא אומת / לבדיקה', '',
             '| קובץ | נתיב | מראה מקום | ציטוט | סטטוס |', '|---|---|---|---|---|']
    for it in items:
        st = it['result']['status']
        if st not in ('אומת', 'אומת (כתיב)'):
            lines.append(f"| {it['file']} | {it['path']} | {it['ref'] or ''} | {it['quote'][:60]} | {st} {it['result'].get('found_at', '')} |")
    open(os.path.join(wd, 'report.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('verify_quote:', len(items), 'ציטוטים –', ', '.join(f'{k} {v}' for k, v in summ.most_common()))
    print('  פרשנים וזוהר (T-523):', ', '.join(f'{k} {v}' for k, v in parsh.most_common()), f'· חסרים ב-single: {len(need)}')
    if a.apply:
        ch = apply(a.root, items)
        print('apply:', dict(ch))
    return 0


if __name__ == '__main__':
    sys.exit(main())
