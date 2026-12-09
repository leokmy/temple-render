#!/usr/bin/env python3
"""T-176: מאחד את entries/*.json לקובץ אחד entries/bundle.json, לשימוש הסיור בדפדפן והנגן.

לכל ערך מצורפות המידות שהוא מפנה אליהן (מתוך data/measures.json), ומפתח model_index
ממפה שם אובייקט במודל → id של ערך (ללחיצה ימנית).
שימוש: python3 tools/build_entries_bundle.py [--out entries/bundle.json]
"""
import json, pathlib, sys, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
ED = ROOT / 'entries'
out = pathlib.Path(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else ED / 'bundle.json'
measures = {m['id']: m for m in json.load(open(ROOT / 'data' / 'measures.json', encoding='utf-8'))}
entries, index = {}, {}
for p in sorted(ED.glob('*.json')):
    if p.name in ('schema.json', 'bundle.json'): continue
    d = json.load(open(p, encoding='utf-8'))
    d['measures_data'] = [{k: measures[m][k] for k in ('id', 'component', 'value_amot', 'axis_or_kind', 'source', 'rambam')}
                          for m in d.get('measures', []) if m in measures]
    entries[d['id']] = d
# ערך ראשי קודם לתת-ערך במיפוי אובייקט → ערך (לחיצה ימנית פותחת את הערך הראשי)
for d in sorted(entries.values(), key=lambda e: bool(e.get('parent'))):
    for o in d.get('model_objects', []):
        index.setdefault(o, d['id'])
# T-575: אבל כשאותו אובייקט רשום גם בערך הראשי וגם בתת-ערך שלו – תת-הערך (הספציפי) קודם:
# yesod__ שייך ל-mizbeach ול-yesod_hamizbeach (parent: mizbeach) → נפתח "יסוד המזבח". בין ערכים שאינם אב/צאצא – כקודם.
def ancestors(i):
    seen = []
    while i in entries and entries[i].get('parent') and entries[i]['parent'] not in seen:
        i = entries[i]['parent']; seen.append(i)
    return seen
for d in entries.values():
    if not d.get('parent'): continue
    anc = ancestors(d['id'])
    for o in d.get('model_objects', []):
        if index.get(o) in anc: index[o] = d['id']
# כל הערכים שמפנים לאותו אובייקט – לכפתורי "גם בערך" בכרטיס הלחיצה הימנית
model_all = {}
for d in sorted(entries.values(), key=lambda e: e['id']):
    for o in d.get('model_objects', []):
        model_all.setdefault(o, []).append(d['id'])
model_all = {o: v for o, v in model_all.items() if len(v) > 1}
children = {}
for e in entries.values():
    if e.get('parent'): children.setdefault(e['parent'], []).append(e['id'])
for k, v in children.items():
    if k in entries: entries[k]['children'] = v
bundle = {'generated': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
          'count': len(entries), 'model_index': index, 'model_all': model_all, 'entries': entries}
out.write_text(json.dumps(bundle, ensure_ascii=False, indent=1), encoding='utf-8')
print(f'{out}: {len(entries)} ערכים, {len(index)} אובייקטים ממופים')
