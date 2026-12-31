#!/usr/bin/env python3
# test_poi_quote_check.py – בדיקות ל-poi_quote_check (ענן, 31.12.2026 22:35)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import poi_quote_check as P


def test_quotes_skip_abbr_and_ui():
    t = 'הרמב"ם כותב "גבהו עשר אמות", ו"עולה מן החיל" – ראו "מחלוקות ודעות"; ט"ו אמה.'
    assert P.quotes(t) == ['גבהו עשר אמות', 'עולה מן החיל']


def test_split_src_inherits_book():
    assert P.split_src('מידות ב,ו; ב,ג; רמב"ם בית הבחירה ה,ד–ה; ו,א') == [
        'מידות ב,ו', 'מידות ב,ג', 'רמב"ם בית הבחירה ה,ד–ה', 'רמב"ם בית הבחירה ו,א']


def test_real_quote_verified_and_fake_not():
    texts = P.vq.load_texts(os.path.join(P.ROOT, 'data/texts'))
    ok = P.check_quote('ירד וטבל, עלה ונסתפג ונתחמם כנגד המדורה', ['תמיד א,א'], texts)
    assert ok['status'] in P.OK
    bad = P.check_quote('המזבח היה עשוי זכוכית ירוקה', ['תמיד א,א'], texts)
    assert bad['status'] not in P.OK


if __name__ == '__main__':
    for k, f in list(globals().items()):
        if k.startswith('test_'):
            f(); print('ok', k)
