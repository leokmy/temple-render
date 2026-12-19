#!/usr/bin/env python3
# scripts/protect_check.py – נעילת המידות (19.12.2026, החלטת מיכאל: "לא משנים מידה בלי מקור" נאכף במכונה).
# משווה את הגרסה הנוכחית לגרסה הקודמת (ברירת מחדל HEAD~1, או הארגומנט הראשון):
#   data/measures.json   – מותר להוסיף מידות. אסור למחוק מידה, ואסור לשנות value_amot / axis_or_kind / source של מידה קיימת.
#   tools/measure_guard.py – מותר להוסיף בדיקות. אסור למחוק או לשנות שורת בדיקה קיימת (שורה שיש בה chk().
# שינוי מוצדק (מקור חדש, תיקון טעות) – מיכאל או Claude באתר מעדכנים אחרי אישור בלוח; בקומיט כותבים "[אישור מיכאל]".
import json, subprocess, sys
base = sys.argv[1] if len(sys.argv) > 1 else 'HEAD~1'
def old(path):
    try: return subprocess.check_output(['git', 'show', f'{base}:{path}'], stderr=subprocess.DEVNULL).decode('utf8')
    except subprocess.CalledProcessError: return None
msg = subprocess.check_output(['git', 'log', '-1', '--format=%B']).decode('utf8')
approved = '[אישור מיכאל]' in msg
bad = []
o = old('data/measures.json')
if o:
    A = {m['id']: m for m in json.loads(o)}
    B = {m['id']: m for m in json.load(open('data/measures.json', encoding='utf8'))}
    for k, m in A.items():
        if k not in B: bad.append(f'measures.json: המידה {k} ({m.get("component")}) נמחקה'); continue
        for f in ('value_amot', 'axis_or_kind', 'source'):
            if m.get(f) != B[k].get(f): bad.append(f'measures.json: {k} {f}: {m.get(f)!r} → {B[k].get(f)!r}')
o = old('tools/measure_guard.py')
if o:
    new = open('tools/measure_guard.py', encoding='utf8').read().splitlines()
    newset = set(new)
    for line in o.splitlines():
        if 'chk(' in line and line not in newset: bad.append('measure_guard.py: שורת בדיקה שונתה או נמחקה: ' + line.strip()[:160])
if bad and approved:
    print('שינויים במידות מוגנות – באישור מיכאל לפי הודעת הקומיט:'); print('\n'.join(bad)); sys.exit(0)
if bad:
    print('FAIL נעילת המידות:'); print('\n'.join(bad)); sys.exit(1)
print('נעילת המידות: תקין')
