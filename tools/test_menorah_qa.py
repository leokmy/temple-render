#!/usr/bin/env python3
"""T-900 (הממציא, לילה מב): menorah_qa – שבעה נרות, וכל אחד במצבו לפי lamps_state.
פריים סינתטי: שבעה גביעים מוזהבים (בהירים, חמים – כמו ברינדור) וליבות להבה לבנות-צהובות; החלונות – כמו menorah_probe.
מקור: שמות כה,לז; רמב"ם בית הבחירה ג,ז ("שבעת נרותיה מעכבין זה את זה"); יומא לג,א (חמש ושתיים); תמיד ג,ט; ו,א."""
import os, sys, json, copy, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import menorah_qa as M
import visual_qa as V

cases = []
def check(name, ok):
    cases.append(bool(ok)); print(('✓ ' if ok else '✗ ') + name)

W, H = 1280, 720
FW, FH = 8, 22                               # להבה מלאה (פיקסלים)
XS = [420 + 70 * i for i in range(7)]; YB = 300  # בסיס הלהבה (הפתילה)

def frame(dim=(), off=(), dim_scale=0.55):
    im = Image.new('RGB', (W, H), (70, 38, 18)); d = ImageDraw.Draw(im)
    for i, x in enumerate(XS, 1):
        d.ellipse([x - 20, YB + 2, x + 20, YB + 26], fill=(236, 196, 150))        # הגביע – זהב בהיר (לא לבן)
        d.rectangle([x - 4, YB + 26, x + 4, YB + 120], fill=(200, 150, 90))
        if i in off: continue
        k = dim_scale if i in dim else 1.0
        w, h = FW * k, FH * k
        d.ellipse([x - w / 2, YB - h, x + w / 2, YB], fill=(255, 250, 225))       # ליבה לבנה-צהובה
    return im

def probe(dim=(), state=None, n=7, dim_scale=0.55, hide=()):
    fl = []
    for i, x in enumerate(XS[:n], 1):
        k = dim_scale if i in dim else 1.0
        fl.append(dict(ner=i, bbox=[x - FW * k / 2, YB - FH * k, x + FW * k / 2, YB], bbox_full=[x - FW / 2, YB - FH, x + FW / 2, YB],
                       dim=i in dim, in_frame=True, visible=i not in hide, hidden=False, scale=k))
    return dict(shot='t', w=W, h=H, lamps_state=state, n_model=n, dim=list(dim), flames=fl)

tmp = tempfile.mkdtemp()
def run(im, pr, name='T900_menorah_x'):
    p = os.path.join(tmp, name + '.jpg'); im.save(p, quality=95)
    json.dump(pr, open(os.path.join(tmp, name + '_menorah.json'), 'w'), ensure_ascii=False)
    return M.check(p), p

r, _ = run(frame(), probe(state='7of7'))
check('7of7 – שבעה מלאים עוברים (%s)' % r['summary'], not r['fail'] and r['lit'] == 7 and r['full'] == 7)
r, _ = run(frame(dim=(3, 4)), probe(dim=(3, 4), state='hatava5'))
check('hatava5 – חמישה מלאים, 3–4 עמומים, עובר (%s)' % r['summary'], not r['fail'] and r['full'] == 5 and r['dim'] == 2)
r, _ = run(frame(dim=range(1, 8)), probe(dim=range(1, 8), state='before'))
check('before – כל השבע עמומים, עובר', not r['fail'] and r['dim'] == 7)
r, _ = run(frame(dim=(3, 4)), probe(state='7of7'))
check('7of7 אבל 3–4 עמומים ברינדור → FAIL על 3 ו-4 (%d)' % len(r['fail']), len(r['fail']) == 2 and 'נר 3' in r['fail'][0])
r, _ = run(frame(), probe(dim=(3, 4), state='hatava5'))
check('hatava5 אבל כולם מלאים (lamps_state לא הופעל) → FAIL', len(r['fail']) == 2 and 'עמום' in r['fail'][0])
r, _ = run(frame(dim=(4, 5)), probe(dim=(3, 4), state='hatava5'))
check('העמומים בקנים הלא נכונים (4,5 במקום 3,4) → FAIL על 3 ועל 5', sorted(x.split()[1] for x in r['fail']) == ['3', '5'])
r, _ = run(frame(off=(6,)), probe(state='7of7'))
check('נר 6 חסר ברינדור → FAIL "אינו דולק"', any('נר 6 אינו דולק' in x for x in r['fail']))
im = frame(off=(6,)); ImageDraw.Draw(im).rectangle([XS[5] - 3, YB - 3, XS[5] + 3, YB], fill=(255, 252, 235))   # ברק לבן על הפיה, בלי להבה
r, _ = run(im, probe(state='before', dim=range(1, 8)))
check('נר 6 חסר וברק לבן על הפיה בתחתית החלון – עדיין "אינו דולק" (גם במצב before)', any('נר 6 אינו דולק' in x for x in r['fail']))
r, _ = run(frame(off=(6,)), probe(state='7of7', hide=(6,)))
check('נר 6 מוסתר (עמוד/כהן) – לא נספר ואינו כשל; 6/7 גלויים', not r['fail'] and r['visible'] == 6 and 'מוסתרים: 6' in r['summary'])
r, _ = run(frame(), probe(state='7of7', n=6))
check('במודל 6 להבות → FAIL', any('לא 7' in x for x in r['fail']))
# רחוק: חלון בגובה פחות מ-MIN_H – נבדק רק שדולק
pr = probe(state='hatava5', dim=(3, 4))
for f in pr['flames']: f['bbox_full'] = [f['bbox_full'][0], YB - 3, f['bbox_full'][2], YB]
r, _ = run(frame(dim=(3, 4)), pr)
check('להבות רחוקות (<%g פיקסלים) – רק "דולק", בלי הכרעה מלא/עמום' % M.MIN_H, not r['fail'] and r['full'] == 0 and r['lit'] == 7)
pr = probe(state=None)
for f in pr['flames']: f['in_frame'] = False; f['visible'] = False
r, _ = run(frame(off=range(1, 8)), pr, 'T900_heichal_el_ta')
check('שוט היכל שהמנורה מחוץ לפריים – בלי כשל ובלי אזהרה (%s)' % r['summary'], not r['fail'] and not r['warn'] and 'אינה בפריים' in r['summary'])
# שילוב ב-visual_qa
r, p = run(frame(off=(2,)), probe(state='7of7'), 'T900_menorah_vq')
q = V.check(p)
check('visual_qa – נר כבוי מכשיל את הפריים', not q['ok'] and any('נר 2' in x for x in q['fail']))
p2 = os.path.join(tmp, 'X_heichal_old.jpg'); frame().save(p2)
q = V.check(p2)
check('visual_qa – שוט היכל בלי _menorah.json: אזהרה בלבד', q['ok'] and any('לא נבדקה' in x for x in q['warn']))
p3 = os.path.join(tmp, 'X_azara.jpg'); frame().save(p3)
check('visual_qa – שוט שאינו של מנורה: בלי בדיקה ובלי אזהרה', 'menorah' not in V.check(p3))

print('%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
