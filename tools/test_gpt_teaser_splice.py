# -*- coding: utf-8 -*-
"""T-1015 (סוכן ה, לילה מו): בדיקת השחיקה ב-gpt_teaser_splice.body_lengths.
python3 -I tools/test_gpt_teaser_splice.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gpt_teaser_splice as G

X = 1.0
bsh = [{'dur': 5.0} for _ in range(5)]
S = [0.0]
for s in bsh[:-1]: S.append(S[-1] + s['dur'] - X)


def P(kind, shots, i=None, j=None):
    return {'kind': kind, 'shots': shots, 'first_b': i, 'last_b': j}


# 1. שוט בסיס בודד בין שני שוטים חדשים – גוף של שנייה אחת (5 − 4X) → נכשל
pcs = [P('base', [0], 0, 0), P('new', [1]), P('base', [2], 2, 2), P('new', [3]), P('base', [4], 4, 4)]
r = dict(G.body_lengths(pcs, S, bsh, X, len(bsh)))
assert r.get(2) == 1.0, r
# 2. רצף של שלושה שוטי בסיס בלי שינוי – השוט האמצעי שלם (3 ש׳), הקצוות מאבדים X אחד
pcs = [P('new', [0]), P('base', [1, 2, 3], 1, 3), P('new', [4])]
r = dict(G.body_lengths(pcs, S, bsh, X, len(bsh)))
assert 2 not in r and r.get(1) == 2.0 and r.get(3) == 2.0, r
# 3. כל הבסיס ברצף אחד – אין שוט קצר
pcs = [P('base', [0, 1, 2, 3, 4], 0, 4)]
assert G.body_lengths(pcs, S, bsh, X, len(bsh)) == []
print('test_gpt_teaser_splice: 3/3 PASS')
