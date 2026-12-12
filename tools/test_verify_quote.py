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


if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'):
            f(); n += 1
    print('test_verify_quote: %d PASS' % n)
