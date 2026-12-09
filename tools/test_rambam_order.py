#!/usr/bin/env python3
# בדיקות ל-rambam_order.py (הממציא, לילה כ) – על מאגר זעיר מסונתז. הרצה: python3 -I tools/test_rambam_order.py
import os, sys, json, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rambam_order as ro  # noqa: E402

RULES = {'proxies': {'zrika': {'station': 'shechita', 'edge': 'end'}}, 'constraints': [
    {'id': 'R1', 'before': 'shechita', 'after': 'zrika', 'ref': 'רמב"ם תמידין ומוספין ו,ג'},
    {'id': 'R2', 'before': 'zrika', 'after': 'hatava5', 'ref': 'רמב"ם תמידין ומוספין ו,ג', 'other_view': 'אביי'},
    {'id': 'R3', 'before': 'hatava5', 'after': 'kriat_shema', 'ref': 'רמב"ם תמידין ומוספין ו,ג–ד'}]}
VER = {'refs': {'רמב"ם תמידין ומוספין ו,ג': {'quote': 'x', 'url': 'u'}, 'רמב"ם תמידין ומוספין ו,ד': {'quote': 'y', 'url': 'u'}}}


def mk(order, plan_rows):
    T = tempfile.mkdtemp()
    os.makedirs(os.path.join(T, 'data'))
    w = lambda p, o: json.dump(o, open(os.path.join(T, p), 'w', encoding='utf-8'), ensure_ascii=False)
    w('data/rambam_order_tamid.json', RULES)
    w('data/lashon_verified.json', VER)
    w('data/avoda_path.json', {'stations': [{'n': i + 1, 'key': k, 'show': k != 'zrika'} for i, k in enumerate(order)]})
    w('data/tamid_film_plan.json', {'rows': [{'station_key': k, 'start': a, 'end': b} for k, a, b in plan_rows]})
    return T


abaye = ['dishun_pnimi', 'hatava5', 'shechita', 'zrika', 'kriat_shema']
r = ro.build(mk(abaye, [('dishun_pnimi', 0, 5), ('hatava5', 5, 10), ('shechita', 10, 15), ('kriat_shema', 15, 20)]))
assert r['status'] == 'FAIL' and r['summary']['by_src']['path'] == 1 and r['summary']['by_src']['plan'] == 1, r['summary']
assert r['target_order'] == ['dishun_pnimi', 'shechita', 'zrika', 'hatava5', 'kriat_shema'], r['target_order']
assert any('אביי' in i['msg'] for i in r['issues'])
rambam = ['dishun_pnimi', 'shechita', 'zrika', 'hatava5', 'kriat_shema']
r = ro.build(mk(rambam, [('dishun_pnimi', 0, 5), ('shechita', 5, 10), ('hatava5', 10, 15), ('kriat_shema', 15, 20)]))
assert r['status'] == 'PASS' and r['moved'] == [], (r['status'], r['issues'])
assert r['table'][1]['by_src']['plan']['proxy'], 'זריקה נמדדת בסוף השחיטה'
RULES['constraints'].append({'id': 'R9', 'before': 'hatava5', 'after': 'kriat_shema', 'ref': 'רמב"ם תמידין ומוספין ט,ט'})
r = ro.build(mk(rambam, []))
assert r['status'] == 'WARN' and r['summary']['unverified_refs'] == 1, r['summary']
assert ro.target_order(['a', 'b', 'c'], [{'before': 'c', 'after': 'a'}]) == ['b', 'c', 'a']
print('test_rambam_order: PASS')
