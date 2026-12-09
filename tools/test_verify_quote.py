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


def test_commentator_and_missing():
    assert st('כל שהוא', 'רש"י ויקרא א,ז') == 'פרשן – לא נבדק'
    assert st('כל שהוא', 'מידות ב,ה') == 'אין טקסט'
    assert v.verify('כל שהוא', 'זוהר ח"ג קנה.', TEXTS)['status'] == 'פרשן – לא נבדק'


def test_rambam_without_prefix():
    assert st('ומטיב שתי הנרות', 'תמידין ומוספין ו,ד') == 'אומת'


if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'):
            f(); n += 1
    print('test_verify_quote: %d PASS' % n)
