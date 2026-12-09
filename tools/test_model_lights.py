#!/usr/bin/env python3
# test_model_lights.py – T-539 (סוכן א, לילה כו): מקורות האש מן המודל (<frame>_lights.json) ל-firelight.
# בודק: מיפוי u/v לחיתוך של prep_image (בלי crop, עם crop), סינון מוסתרים/מחוץ לתמונה, נרמול rel,
# ו-render_shot עם firelight_src – rep['firelight_from']=='model' והמקורות במקומם.
import os, sys, json, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live_shot as LS, still_to_motion as S
ok = 0; n = 0
def check(msg, cond):
    global ok, n
    n += 1; ok += bool(cond); print(('✓  ' if cond else '✗  ') + msg)
d = tempfile.mkdtemp()
L = dict(w=1280, h=720, lights=[dict(name='a', kind='maaracha_gedola', rel=1.0, u=0.5, v=0.25, z=20, wu=0.05, visible=True),
                                dict(name='b', kind='maaracha_ketoret', rel=0.6, u=0.25, v=0.5, z=12, wu=0.02, visible=True),
                                dict(name='c', kind='maaracha_kiyum', rel=0.5, u=0.7, v=0.5, z=30, wu=0.02, visible=False),
                                dict(name='e', kind='avuka', rel=0.45, u=1.2, v=0.5, z=9, wu=0.01, visible=True)])
json.dump(L, open(os.path.join(d, 'X_lights.json'), 'w'))
disp = np.full((720, 1280), 0.5, np.float32)
m = LS.model_lights({'frame': 'X'}, d, d, disp, 1280, 720)
check('בלי crop: 2 מקורות גלויים בתוך התמונה (מוסתר ומחוץ לתמונה – לא)', m and len(m) == 2)
check('מיקום: (640,180) ו-(320,360)', m and abs(m[0]['x'] - 640) < 1 and abs(m[0]['y'] - 180) < 1 and abs(m[1]['x'] - 320) < 1)
check('rel מנורמל (1.0, 0.6) ו-d מן העומק', m and m[0]['rel'] == 1.0 and abs(m[1]['rel'] - 0.6) < 1e-6 and m[0]['d'] == 0.5)
mc = LS.model_lights({'frame': 'X', 'crop': [0.25, 0.0, 0.75, 1.0]}, d, d, disp, 1280, 720)
# crop ברוחב 640×720 → 16:9 חותך גובה ל-360 (oy=180): u=0.5→x=640; v=0.25 (y=180) → 0 ; b (u=0.25) בקצה x=0
check('עם crop: המיפוי עוקב אחרי prep_image', mc and abs(mc[0]['x'] - 640) < 1 and abs(mc[0]['y'] - 0) < 1)
check('firelight_model: false – בלי מקורות המודל', LS.model_lights({'frame': 'X', 'firelight_model': False}, d, d, disp, 1280, 720) is None)
img = np.full((180, 320, 3), 0.3, np.float32); dd = np.full((180, 320), 0.5, np.float32)
src = [dict(x=160.0, y=45.0, d=0.5, w=8.0, rel=1.0)]
rep = {}
fr = list(S.render_shot(img, dd, None, 'dolly_in', ['firelight'], 0.4, 10, report=rep, firelight_src=src))
check('render_shot: firelight_from=model, מקור אחד במקומו', rep.get('firelight_from') == 'model' and len(rep.get('firelight_sources', [])) == 1
      and abs(rep['firelight_sources'][0]['x'] - 160) < 1 and len(fr) == 4)
rep2 = {}
list(S.render_shot(img, dd, None, 'dolly_in', ['firelight'], 0.4, 10, report=rep2))
check('בלי firelight_src – האיתור לפי צבע (firelight_from=color)', rep2.get('firelight_from') == 'color')
print('%d/%d עברו' % (ok, n)); sys.exit(0 if ok == n else 1)
