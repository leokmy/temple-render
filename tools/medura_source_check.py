#!/usr/bin/env python3
# medura_source_check.py – ענן 20.12.2026 (ממצא חוזר, data/checker_2026-12-20_medura_v161.md, ע-1):
# תווית מקור של מדורת בית המוקד לא תייחס אותה למידות א,ז (שם רק שני שערי בית המוקד).
# המקור למקום המדורה: תמיד א,א; מידות א,ו ופירוש המשניות לרמב"ם (מידות א,ו; תמיד ג,ג).
# שימוש: python3 tools/medura_source_check.py  (יוצא ב-1 אם נמצאה תווית שגויה)
import os, re, sys, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAD = re.compile(r'(Middot 1,7|מידות א,ז)')
FIRE = re.compile(r'(medura|מדורה|המדורה)', re.I)
# סקריפטי בנייה ישנים (עד v152) נשארים כהיסטוריה; התווית שבמודל עצמו תוקנה ב-v162. נסרקים: measure_guard וסקריפטים מ-v153 והלאה.
def _ver(f):
    m = re.match(r'v(\d+)_', os.path.basename(f)); return int(m.group(1)) if m else 0
files = [os.path.join(ROOT, 'tools', 'measure_guard.py')] + [f for f in sorted(glob.glob(os.path.join(ROOT, 'tools', 'model_builds', 'v*.py'))) if _ver(f) >= 153]
OK_NOTE = re.compile(r'(אין בה מדורה|בלי מדורה|תיקון|->)')
bad = []
for f in files:
    for i, line in enumerate(open(f, encoding='utf8'), 1):
        if FIRE.search(line) and BAD.search(line) and not OK_NOTE.search(line):
            bad.append(f'{os.path.relpath(f, ROOT)}:{i}: {line.strip()[:140]}')
if bad:
    print('FAIL medura_source_check: המדורה מיוחסת למידות א,ז (שם שני השערים בלבד):')
    print('\n'.join(bad)); sys.exit(1)
print(f'PASS medura_source_check: {len(files)} קבצים, אין ייחוס של המדורה למידות א,ז')
