#!/usr/bin/env python3
# בדיקות ל-director_board.check (T-438, הממציא, לילה כ). הרצה: python3 -I tools/test_director_board.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import director_board as db  # noqa: E402


def shot(name, run=1, stale=False, ok=True, origin=True):
    return {'shot': name, 'run': run, 'run_date': '2026-12-09T07:00:00Z' if run else None, 'stale': stale,
            'qa_ok': ok, 'qa': 'עבר' if ok else 'נכשל: dark', 'origin': ['shots/x.json'] if origin else []}


def st(key, shots, show=True, text_only=False):
    return {'n': 1, 'key': key, 'title': key, 'show': show, 'text_only': text_only, 'shots': shots}


def main():
    b = {'model': {'version': 'v51', 'date': '2026-12-09T08:11:49+00:00'}, 'stations': [
        st('a', [shot('A1'), shot('A2', stale=True)]),
        st('b', [shot('B1', run=None)]),
        st('c', []),                       # D4
        st('zrika', [], text_only=True),   # טקסט בלבד – לא D4
        st('d', [], show=False),           # לא מוצגת – לא D4
        st('e', [shot('E1', ok=False, origin=False)])]}
    r = db.check(b)
    assert r['counts'] == {'D1': 1, 'D2': 1, 'D4': 1, 'D3': 1, 'D5': 1}, r['counts']
    assert r['stale_shots'] == ['A2']
    assert db.check({'model': {}, 'stations': [st('a', [shot('A1')])]})['status'] == 'PASS'
    assert db.iso('2026-12-09T07:05:49Z') < db.iso('2026-12-09T08:11:49+00:00')
    print('test_director_board: PASS')


if __name__ == '__main__':
    main()
