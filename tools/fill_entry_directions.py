#!/usr/bin/env python3
"""T-324: ממלא את השדה direction בערכי entries/ מתוך הרשם data/directions.json (כל עובדה שיש לה entry).
שימוש: python3 -I tools/fill_entry_directions.py [HEAD|WORK]  – HEAD (ברירת מחדל): הרשם כפי שהוא בקומיט האחרון; WORK: הקובץ בתיקייה.
מחליף את direction כולו בכל ערך שהרשם מפנה אליו; שומר על סדר השדות (אחרי measures) ועל שורת הסיום של הקובץ.
bearing: 0 צפון, 90 מזרח, 180 דרום, 270 מערב; קרן – אמצע (225 = מערבית דרומית).
T-365 (לילה טו): axis "facing" – כיוון פנים של דמויות (D30: לויים על הדוכן, bearing 270): לפריט נוספים axis ו-phrase
("פניהם למערב"), כדי שהסיור והערך לא יציגו אותו כ"מקום במערב".
T-396 (לילה יז): entry ברשם – מזהה אחד או רשימה; עובדה אחת נכתבת לכל הערכים שברשימה (D30: duchan, chatzotzrot)."""
import json, collections, sys
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import subprocess
src = sys.argv[1] if len(sys.argv) > 1 else 'HEAD'
reg = json.loads(subprocess.check_output(['git','-C',ROOT,'show',f'{src}:data/directions.json'])) if src != 'WORK' else json.load(open(f'{ROOT}/data/directions.json', encoding='utf-8'))
BEAR = {'צפון': 0, 'מזרח': 90, 'דרום': 180, 'מערב': 270}
def bearing(b):
    if isinstance(b, str): return BEAR[b]
    s = sorted(BEAR[x] for x in b)
    if s == [0, 270]: return 315
    return int(sum(s) / len(s))
by_entry = collections.defaultdict(list)
for f in reg['facts']:
    if not f.get('entry'): continue
    item = {'id': f['id'], 'subject': f['subject'], 'binding': f['binding'],
            'relative_to': reg['frames'][f['frame']]['he'], 'bearing': bearing(f['binding']),
            'source': f['source'], 'other': [{'dir': o['dir'], 'by': o['by']} for o in (f.get('other') or [])]}
    if f.get('axis') == 'facing':
        b = f['binding'] if isinstance(f['binding'], str) else '–'.join(f['binding'])
        item = {**{k: item[k] for k in ('id', 'subject')}, 'axis': 'facing',
                'phrase': f.get('phrase') or f'פניהם ל{b}', **{k: v for k, v in item.items() if k not in ('id', 'subject')}}
    for e in ([f['entry']] if isinstance(f['entry'], str) else f['entry']):
        by_entry[e].append(item)
for eid, items in by_entry.items():
    p = f'{ROOT}/entries/{eid}.json'
    raw = open(p, encoding='utf-8').read(); nl = raw.endswith('\n')
    d = json.loads(raw)
    out = {}
    for k, v in d.items():
        if k == 'direction': continue
        out[k] = v
        if k == 'measures': out['direction'] = items
    if 'direction' not in out: out['direction'] = items
    open(p, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1) + ('\n' if nl else ''))
    print(eid, [i['id'] for i in items])
