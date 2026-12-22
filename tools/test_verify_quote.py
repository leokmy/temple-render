#!/usr/bin/env python3
# בדיקות ל-tools/verify_quote.py (T-198, סוכן ג, לילה כא) – על טקסטים מזויפים קטנים, בלי data/texts.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_quote as v

TEXTS = {
    'Mishnah_Tamid': {'chapters': {'5': ['', '', '', '', '', 'הִגִּיעוּ בֵּין הָאוּלָם וְלַמִּזְבֵּחַ, נָטַל אֶחָד אֶת הַמַּגְרֵפָה'],
                                   '6': ['הֵחֵלּוּ עוֹלִים בְּמַעֲלוֹת הָאוּלָם']}, 'versions': [['X', 'CC0']]},
    'Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings': {'chapters': {'6': ['', '', 'וְאַחַר שֶׁזּוֹרְקִין אֶת הַדָּם מֵטִיב זֶה שֶׁבַּהֵיכָל חָמֵשׁ נֵרוֹת וְיוֹצְאִין',
                                                                                    'וּמֵטִיב שְׁתֵּי הַנֵּרוֹת']}, 'versions': [['TE', 'CC-BY-NC']]},
    'Yoma': {'dafs': {'33a': ['אַבַּיֵּי הֲוָה מְסַדֵּר סִדְרָא דְּמַעַרְכָה']}, 'versions': [['W', 'CC-BY-NC']]},
}


def st(q, ref):
    return v.verify(q, ref, TEXTS)['status']


def test_exact_and_niqqud():
    assert st('נטל אחד את המגרפה', 'תמיד ה,ו') == 'אומת'


def test_ktiv():
    assert st('החלו עולין במעלות האולם', 'תמיד ו,א') in ('אומת (כתיב)', 'דומה (שינויי נוסח)')
    assert st('החלו עולים במעלת האולם', 'תמיד ו,א') == 'אומת (כתיב)'


def test_variant_is_similar_not_verified():
    assert st('ואחר שזורקין את הדם, מטיב זה שבהיכל חמש הנרות, ויוצאין', 'רמב"ם תמידין ומוספין ו,ג') == 'דומה (שינויי נוסח)'


def test_wrong_place():
    r = v.verify('נטל אחד את המגרפה', 'תמיד ו,א', TEXTS)
    assert r['status'] == 'נמצא במקום אחר' and r['found_at'] == 'Mishnah_Tamid.5.6'


def test_ellipsis_and_dash_pieces():
    assert st('הגיעו בין האולם ... נטל אחד את המגרפה', 'תמיד ה,ו') == 'אומת'
    assert st('הגיעו בין האולם - נטל אחד את המגרפה', 'תמיד ה,ו') == 'אומת'


def test_continuation_refs_and_daf():
    assert st('החלו עולים במעלות האולם', 'תמיד ה,ו; ו,א') == 'אומת'
    assert st('אביי הוה מסדר סדרא דמערכה', 'יומא לג,א') == 'אומת'


def test_parshan_mapping():
    # T-523: פרשן ממופה לספריא ונבדק מול single_refs; ייחוס שגוי – "נמצא אצל פרשן אחר"
    T = dict(TEXTS, single_refs={'Rashi_on_Leviticus.1.7': {'he': ['ונתנו אש. אף על פי שהאש יורדת מן השמים מצוה להביא מן ההדיוט'], 'version': 'R'},
                                 'Bartenura_on_Mishnah_Tamid.5.6': {'he': ['מגרפה. כלי גדול'], 'version': 'B'},
                                 'Tosafot_Yom_Tov_on_Mishnah_Tamid.5.6': {'he': ['ורבותי פירשו מין כלי שיר'], 'version': 'T'}})
    r = v.verify('אף על פי שהאש יורדת מן השמים', 'רש"י ויקרא א,ז', T)
    assert r['status'] == 'אומת' and r['sefaria'] == 'Rashi_on_Leviticus.1.7'
    assert v.verify('כלי גדול', 'ברטנורא, תמיד ה,ו', T)['status'] == 'אומת'
    assert v.verify('מין כלי שיר', 'ברטנורא, תמיד ה,ו', T)['status'] == 'נמצא אצל פרשן אחר'
    r = v.verify('דבר אחר', 'רש"י במדבר ד,יג', T)
    assert r['status'] == 'פרשן – לא נבדק' and r['needed'] == ['Rashi_on_Numbers.4.13']
    assert v.verify('כל שהוא', 'זוהר ח"ג קנה.', T, 'https://xn--8dbacdxfna0hp.com/x')['status'] == 'זוהר – ממלכת הזוהר'


def test_commentator_and_missing():
    assert st('כל שהוא', 'רש"י ויקרא א,ז') == 'פרשן – לא נבדק'
    assert st('כל שהוא', 'מידות ב,ה') == 'אין טקסט'
    assert v.verify('כל שהוא', 'זוהר ח"ג קנה.', TEXTS)['status'] == 'זוהר – לא נבדק'


def test_rambam_without_prefix():
    assert st('ומטיב שתי הנרות', 'תמידין ומוספין ו,ד') == 'אומת'


def test_sifrei_bamidbar():
    # T-653 (לילה לב): "ספרי ... פיסקא ס" ← Sifrei_Bamidbar.60, לא פסוק בספר במדבר
    T = dict(TEXTS, Sifrei_Bamidbar={'chapters': {'60': ['העלה נרותיה עשה לה מעלה. מכאן אמרו אבן היתה לפני המנורה']}})
    assert v.verify('אבן היתה לפני המנורה', 'ספרי, בהעלותך – פיסקא ס', T)['status'] == 'אומת'
    assert v.parse_ref('ספרי במדבר פיסקאות נט–ס', T)[0][2] == [('59', None), ('60', None)]
    assert v.parse_ref('ספרי דברים פיסקא א', T) == []


def test_keritot_daf_only():
    # T-795 (לילה לח): כריתות – אין קובץ משנה; "ו,א" הוא דף ו עמוד א בבבלי, לא משנה ו,א
    assert v.parse_ref('כריתות ו,א', {}) [0][:3] == ('Keritot', 'dafs', [('6a', None)])
    assert v.parse_ref('כריתות ו,ב', {}) [0][2] == [('6b', None)]
    T = dict(TEXTS, Keritot={'dafs': {'6b': ['אחד עשר סממנין נאמרו לו למשה בסיני']}})
    assert v.verify('אחד עשר סממנין נאמרו לו למשה בסיני', 'כריתות ו,ב', T)['status'] == 'אומת'


def test_yerushalmi_and_midrash():
    # T-797 (לילה לח): "ירושלמי סוכה ה,א" – פרק ה הלכה א בירושלמי, לא משנה סוכה ה,א; "בראשית רבה ע,ח" – פרשה ע סימן ח
    assert v.parse_ref('ירושלמי סוכה ה,א', {})[0][:3] == ('Jerusalem_Talmud_Sukkah', 'chapters', [('5', 1)])
    r = v.parse_ref('ירושלמי סוכה ה,א; בראשית רבה ע,ח', {})
    assert [x[0] for x in r] == ['Jerusalem_Talmud_Sukkah', 'Bereshit_Rabbah'] and r[1][2] == [('70', 8)]
    assert v.parse_ref('סוכה ה,א', {})[0][0] == 'Mishnah_Sukkah'


def test_kinnim_full_spelling():
    # T-1249 (תחנה 6): "קינים" בכתיב מלא מזוהה כמו "קנים" – אותו קובץ, אותה בדיקה (לא הקלה: ציטוט שגוי עדיין נכשל)
    T = dict(TEXTS, Mishnah_Kinnim={'chapters': {'1': ['חַטַּאת הָעוֹף נַעֲשֵׂית לְמַטָּה, וְחַטַּאת בְּהֵמָה לְמָעְלָה']}})
    assert v.parse_ref('קינים א,א', T)[0][:3] == v.parse_ref('קנים א,א', T)[0][:3] == ('Mishnah_Kinnim', 'chapters', [('1', 1)])
    assert v.verify('חטאת העוף נעשית למטה', 'משנה קינים א,א', T)['status'] == 'אומת'
    assert v.verify('חטאת העוף נעשית למטה', 'קנים א,א', T)['status'] == 'אומת'
    assert v.verify('עולת העוף נעשית למטה בקרן', 'קינים א,א', T)['status'] not in ('אומת', 'אומת (כתיב)')


def test_yachin_mishnah_map():
    # T-1352 / T-1287 (תחנה 9): יכין ממוספר לפי דיבור בפרק. עם mishnah_map – הציטוט נבדק רק בדיבורי המשנה שלו;
    # לשון של משנה אחרת באותו פרק – "נמצא במקום אחר" (הידוק). בלי מפה לפרק – כמו קודם, מול כל הפרק.
    import mishnah_map as M
    T0 = 'Yachin on Mishnah Tamid'
    assert M.segs_from_ref(T0 + ' 3:13:1', T0) == (3, [13]) and M.segs_from_ref(T0 + ' 3:13-15', T0) == (3, [13, 14, 15])
    assert M.segs_from_ref(T0 + ' 3:13:1-2', T0) == (3, [13]) and M.segs_from_ref('Boaz on Mishnah Tamid 3:1', T0) is None
    links = {1: [{'index_title': T0, 'ref': T0 + ' 3:1:1'}, {'index_title': 'Bartenura on Mishnah Tamid', 'ref': 'Bartenura on Mishnah Tamid 3:1:1'}],
             2: [{'index_title': T0, 'ref': T0 + ' 3:2:1'}, {'index_title': T0, 'ref': T0 + ' 3:3:1'}]}
    mm = M.mishnah_map_from_links(links, T0, '3')
    assert mm == {'1': [1], '2': [2, 3]}
    Y = {'chapters': {'3': [['הוא הממונה על הפייסות'], ['מקום גבוה היה שם'], ['האיר פני כל המזרח']], '4': [['לא היו כופתין']]},
         'versions': [['V', 'PD']], 'mishnah_map': {'3': mm}}
    T = dict(TEXTS, Yachin_on_Mishnah_Tamid=Y)
    assert v.verify('הוא הממונה על הפייסות', 'תפארת ישראל, תמיד ג,א', T)['status'] == 'אומת'
    assert v.verify('האיר פני כל המזרח', 'תפארת ישראל, תמיד ג,ב', T)['status'] == 'אומת'
    r = v.verify('האיר פני כל המזרח', 'תפארת ישראל, תמיד ג,א', T)
    assert r['status'] == 'נמצא במקום אחר' and '3.2' in r['found_at']
    assert v.verify('לשון שאינה שם כלל', 'תפארת ישראל, תמיד ג,א', T)['status'] not in ('אומת', 'אומת (כתיב)', 'נמצא במקום אחר')
    # דיבור שאין לו קישור בספריא – מצורף למשנה של הדיבור המקושר שלפניו
    Y2 = {'chapters': {'3': [['א'], ['ב'], ['ג'], ['ד']]}, 'mishnah_map': {'3': {'1': [1], '2': [3]}}}
    assert M.segments_of(Y2, 3, 1) == [['א'], ['ב']] and M.segments_of(Y2, 3, 2) == [['ג'], ['ד']] and M.segments_of(Y2, 4, 1) is None
    # פרק ד – בלי מפה: מול כל הפרק, כמו קודם
    assert v.verify('לא היו כופתין', 'תפארת ישראל, תמיד ד,ג', T)['status'] == 'אומת'


def test_kiddushin_and_deot():
    # תחנה 9 (decision_kisui_rosh): "קידושין לא,א" – דף; "רמב"ם דעות ה,ו" – הלכות דעות
    assert v.parse_ref('קידושין לא,א', {})[0][:3] == ('Kiddushin', 'dafs', [('31a', None)])
    assert v.parse_ref('רמב"ם דעות ה,ו', {})[0][:3] == ('Mishneh_Torah,_Human_Dispositions', 'chapters', [('5', 6)])


def test_nedarim_and_shulchan_arukh():
    # T-1393 (תחנה 10): "נדרים ל,ב" – דף; "שולחן ערוך אורח חיים ב,ו" – single_refs, סימן שלם, נבדק מול הסעיף לבדו
    assert v.parse_ref('נדרים ל,ב', {})[0][:3] == ('Nedarim', 'dafs', [('30b', None)])
    assert v.single_target('שולחן ערוך אורח חיים ב,ו', {}) == 'Shulchan_Arukh,_Orach_Chayim.2.6'
    assert v.single_target('שו"ע או"ח סימן צא', {}) == 'Shulchan_Arukh,_Orach_Chayim.91'
    assert v.single_target('טור אורח חיים ב', {}) == 'Tur,_Orach_Chayim.2'
    T = {'single_refs': {'Shulchan_Arukh,_Orach_Chayim.2': {'he': ['סעיף ראשון', 'ב', 'ג', 'ד', 'ה', 'אסור לילך בקומה זקופה'], 'version': 'X'}}}
    assert v.verify('אסור לילך בקומה זקופה', 'שולחן ערוך אורח חיים ב,ו', T)['status'] == 'אומת'
    assert v.verify('סעיף ראשון', 'שולחן ערוך אורח חיים ב,ו', T)['status'] not in ('אומת', 'אומת (כתיב)')
    assert v.verify('סעיף ראשון', 'שולחן ערוך אורח חיים ב', T)['status'] == 'אומת'
    assert v.verify('אסור לילך', 'שולחן ערוך אורח חיים צא,ג', T)['status'] == 'אין טקסט'


def test_nedarim_mishnah_and_daf():
    # T-1429 (תחנה 11): "נדרים" אינו עוד DAF_ONLY – "נדרים ג,ח" משנה, "נדרים ל,ב" דף, "בבלי נדרים ג,א" דף
    assert 'נדרים' not in v.DAF_ONLY
    assert v.parse_ref('נדרים ג,ח', {})[0][:3] == ('Mishnah_Nedarim', 'chapters', [('3', 8)])
    assert v.parse_ref('משנה נדרים ג,ח', {})[0][:3] == ('Mishnah_Nedarim', 'chapters', [('3', 8)])
    assert v.parse_ref('נדרים ל,ב', {})[0][:3] == ('Nedarim', 'dafs', [('30b', None)])
    assert v.parse_ref('בבלי נדרים ג,א', {})[0][:3] == ('Nedarim', 'dafs', [('3a', None)])
    # T-1433: משנה סנהדרין י,א – משנה; סנהדרין כו,א – דף; "רמב"ם סנהדרין יד,יב" – הלכות סנהדרין (כמו קודם)
    assert v.parse_ref('משנה סנהדרין י,א', {})[0][:3] == ('Mishnah_Sanhedrin', 'chapters', [('10', 1)])
    assert v.parse_ref('סנהדרין כו,א', {})[0][:3] == ('Sanhedrin', 'dafs', [('26a', None)])
    assert v.parse_ref('רמב"ם סנהדרין יד,יב', {})[0][0].startswith('Mishneh_Torah,_The_Sanhedrin')
    T = {'Mishnah_Nedarim': {'chapters': {'3': ['', '', '', '', '', '', '', 'הנודר משחורי הראש אסור בקרחין ובעלי שיבות']}, 'versions': [['X', 'CC0']]},
         'Nedarim': {'dafs': {'30b': ['אנשים זימנין דמיכסו רישייהו']}, 'versions': [['W', 'CC-BY-NC']]}}
    assert v.verify('הנודר משחורי הראש', 'נדרים ג,ח', T)['status'] == 'אומת'
    assert v.verify('אנשים זימנין דמיכסו רישייהו', 'נדרים ל,ב', T)['status'] == 'אומת'
    assert v.verify('אנשים זימנין דמיכסו רישייהו', 'נדרים ג,ח', T)['status'] != 'אומת'


def test_tosafot_ritva_ran_are_bavli():
    # T-1433 (תחנה 11): "תוספות <מסכת> <דף>,<עמוד>" – דף, גם כשמספר הדף קטן ממספר פרקי המסכת; וכן ריטב"א ור"ן
    assert v.bavli_only('תוספות יומא ו,א; יב,ב') == 'תוספות בבלי יומא ו,א; בבלי יומא יב,ב'
    assert v.bavli_only('תוספות יום טוב יומא ו,א') == 'תוספות יום טוב יומא ו,א'      # מפרש משנה – אינו משתנה
    assert v.bavli_only('רש"י שמות כח,מ; תוספות יומא ו,א') == 'רש"י שמות כח,מ; תוספות בבלי יומא ו,א'
    assert v.bavli_only('תוספות יומא ו,ג') == 'תוספות יומא ו,ג'                    # "ג" אינו עמוד – אינו משתנה
    T = {'Tosafot_on_Yoma': {'dafs': {'6a': [['אמר לך רבי יוחנן אבנט של כהן הדיוט']], '12b': [['אלא לאו שמע מינה']]}, 'versions': [['V', 'Public Domain']]},
         'Mishnah_Yoma': {'chapters': {str(i): ['x'] * 8 for i in range(1, 9)}, 'versions': [['X', 'CC0']]},
         'Bartenura_on_Mishnah_Yoma': {'chapters': {'6': [['אמר לך רבי יוחנן אבנט של כהן הדיוט']]}, 'versions': [['V', 'Public Domain']]},
         'Ran_on_Nedarim': {'dafs': {'30b': [['דקטנים לעולם מיגלו']]}, 'versions': [['V', 'Public Domain']]},
         'Nedarim': {'dafs': {'30b': ['x']}, 'versions': [['W', 'CC-BY-NC']]}}
    r = v.verify('אבנט של כהן הדיוט', 'תוספות יומא ו,א', T)
    assert r['status'] == 'אומת' and r['sefaria'] == 'Tosafot_on_Yoma.6a', r
    r = v.verify('אלא לאו שמע מינה', 'תוספות יומא ו,א; יב,ב', T)
    assert r['status'] == 'אומת' and r['sefaria'] == 'Tosafot_on_Yoma.12b', r
    assert v.verify('אבנט של כהן הדיוט', 'תוספות בבלי יומא ו,א', T)['status'] == 'אומת'   # הכתיב הישן ממשיך לעבוד
    r = v.verify('דקטנים לעולם מיגלו', 'ר"ן נדרים ל,ב', T)
    assert r['status'] == 'אומת' and r['sefaria'] == 'Ran_on_Nedarim.30b', r
    assert v.verify('דקטנים לעולם מיגלו', 'רש"י נדרים ל,ב', T)['status'] not in ('אומת', 'אומת (כתיב)')   # ר"ן רק כשנזכר במפורש


def test_rashi_on_tractate_is_bavli():
    # T-1467 (תחנה 12): "רש"י <מסכת> <דף קטן>,<עמוד>" – דף ברש"י, לא משנה; רש"י על מקרא ורש"י על משנה מפורשת – כמו קודם
    assert v.bavli_only('רש"י יומא ו,א') == 'רש"י בבלי יומא ו,א'
    assert v.bavli_only('רש"י מנחות יא,ב; יב,א') == 'רש"י בבלי מנחות יא,ב; בבלי מנחות יב,א'
    assert v.bavli_only('רש"י שמות כח,מ') == 'רש"י שמות כח,מ'                      # מקרא – אינו משתנה
    assert v.bavli_only('רש"י על משנה יומא ג,א') == 'רש"י על משנה יומא ג,א'          # "משנה" מפורש – אינו משתנה
    assert v.bavli_only('רש"י יומא ו,ג') == 'רש"י יומא ו,ג'                        # "ג" אינו עמוד
    assert v.bavli_only('רש"י תמיד ג,א') == 'רש"י תמיד ג,א'                        # בבלי תמיד מתחיל בדף כה,ב
    assert v.bavli_only('רש"י תמיד כח,ב') == 'רש"י בבלי תמיד כח,ב'
    assert v.bavli_only('במדבר כט,לא (ורש"י כט,יח)') == 'במדבר כט,לא (ורש"י כט,יח)'
    T = {'Rashi_on_Yoma': {'dafs': {'6a': [['מפרישין כהן גדול מביתו שבעת ימים קודם']], '54a': [['דבבי שכנגד הפתחים פתח אולם והיכל']]}, 'versions': [['V', 'Public Domain']]},
         'Yoma': {'dafs': {'6a': ['x'], '54a': ['x']}, 'versions': [['W', 'CC-BY-NC']]},
         'Mishnah_Yoma': {'chapters': {str(i): ['x'] * 8 for i in range(1, 9)}, 'versions': [['X', 'CC0']]},
         'Bartenura_on_Mishnah_Yoma': {'chapters': {'6': [['מפרישין כהן גדול מביתו שבעת ימים קודם']]}, 'versions': [['V', 'Public Domain']]}}
    r = v.verify('מפרישין כהן גדול מביתו', 'רש"י יומא ו,א', T)
    assert r['status'] == 'אומת' and r['sefaria'] == 'Rashi_on_Yoma.6a', r
    # לא הוקל: לשון שאינה ברש"י בדף הזה אינה מאומתת, גם אם היא בברטנורא למשנה ו,א
    T2 = dict(T, Rashi_on_Yoma={'dafs': {'6a': [['דבר אחר לגמרי שאינו הציטוט']]}, 'versions': [['V', 'Public Domain']]})
    assert v.verify('מפרישין כהן גדול מביתו', 'רש"י יומא ו,א', T2)['status'] != 'אומת'
    # דף גדול ממספר הפרקים – כמו קודם
    r = v.verify('שכנגד הפתחים פתח אולם והיכל', 'רש"י יומא נד,א', T)
    assert r['status'] == 'אומת' and r['sefaria'] == 'Rashi_on_Yoma.54a', r


def test_yachin_short_name():
    # סבב הענן 22.12.2026 13:35 (ממצא חוזר של הבודק, v196–v197): "יכין מידות ד,א" הוא תפארת ישראל, לא המשנה
    T = {'Mishnah_Middot': {'chapters': {str(i): ['x'] * 9 for i in range(1, 6)}, 'versions': [['X', 'CC0']]},
         'Yachin_on_Mishnah_Middot': {'chapters': {'4': [['וההיכל כולו מצופה זהב']]}, 'versions': [['V', 'Public Domain']]}}
    for ref in ('יכין מידות ד,א', 'יכין על מידות ד,א', 'יכין על מסכת מידות ד,א'):
        r = v.verify('וההיכל כולו מצופה זהב', ref, T)
        assert r['status'] == 'אומת' and r['sefaria'].startswith('Yachin_on_Mishnah_Middot'), (ref, r)
    # לא הוקל: לשון שאינה ביכין אינה מאומתת
    assert v.verify('דבר שאינו כתוב כלל', 'יכין מידות ד,א', T)['status'] != 'אומת'
    # שם העמוד אינו שם פרשן
    assert not v.COMMENT.search('העמודים יכין ובועז, מלכים א ז,כא')
    assert v.COMMENT.search('בועז תמיד ג,ח')


if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'):
            f(); n += 1
    print('test_verify_quote: %d PASS' % n)
