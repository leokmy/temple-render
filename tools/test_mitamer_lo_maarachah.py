#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""בדיקה קבועה (בודק 30.12.2026, ממצא חוזר – v333 ו-v334): הלשון "מתמר (ועולה) כמקל" היא בעשן הקטורת (יומא לח,א; נג,א)
ובתימור הלבנה (יומא כח,ב), ולא בעשן המערכה. אסור לייחס אותה ליומא כא,א–ב (עמוד העשן של המערכה).
בודק את הטקסטים שמוצגים לציבור: player/tour/model_changes.json ו-player/tour/pano_stations.json. יוצא 1 אם נמצא ייחוס כזה."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAD = re.compile(r'מתמר[^"”]{0,40}כמקל[^.]{0,120}יומא\s*כא')
def strings(x):
    if isinstance(x, str): yield x
    elif isinstance(x, dict):
        for v in x.values(): yield from strings(v)
    elif isinstance(x, list):
        for v in x: yield from strings(v)
fails = 0
for rel in ('player/tour/model_changes.json', 'player/tour/pano_stations.json'):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p): continue
    for s in strings(json.load(open(p, encoding='utf-8'))):
        if BAD.search(s):
            fails += 1; print('FAIL', rel, '"מתמר כמקל" מיוחס ליומא כא:', s[:120])
assert BAD.search('"עולה ומתמר כמקל" (יומא כא,ב)') and not BAD.search('"ואבדורי לא הוה מיבדר" (יומא כא,ב)')
print('OK' if not fails else 'FAIL', 'test_mitamer_lo_maarachah', fails)
sys.exit(1 if fails else 0)
