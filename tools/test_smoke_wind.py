#!/usr/bin/env python3
# test_smoke_wind.py – בדיקות ל-T-765 (הממציא, לילה לח): אין "רוח" בבד הכהנים שסותרת את עמוד העשן שעולה ישר
# (tools/cloth_breath.py smoke_wind; still_to_motion: smoke_column + breath + cloth_fire → rep['smoke_wind'] ו-FAIL).
# תמונות סינתטיות בלבד. שימוש: python3 -I tools/test_smoke_wind.py
# מקור: אבות ה,ה ("ולא נצחה הרוח את עמוד העשן"); יומא כא,ב.
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloth_breath as CB
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))


H, W = 540, 960
boxes = [(200, 80, 300, 480), (600, 100, 690, 470), (40, 300, 70, 400)]
fm = np.zeros((H, W), np.float32)
cv2.ellipse(fm, (450, 400), (70, 45), 0, 0, 360, 1.0, -1)                  # המערכה בין שתי הדמויות

print('— smoke_wind על דחיפת האוויר החם האמיתית —')
push, c = CB.fire_push(boxes, fm)
r = CB.smoke_wind(push, boxes, 450.0)
check('fire_push %s: כל דמות הרחק מן העמוד, דעיכה, בלי רוח (%s)' % ([round(p, 2) for p in push], r), r['ok'] and not r['side_bad'])
check('זוג משני הצדדים במרחק דומה נמצא ונבדק (%d זוגות, רוח %.3f)' % (r['pairs'], r['wind']), r['pairs'] >= 1 and r['wind'] <= CB.WIND_COMMON_MAX)
check('הדמות הרחוקה (משמאל) נדחפת פחות מן הקרובה – דעיכה (%s)' % r['decay_bad'], not r['decay_bad'] and abs(push[2]) < abs(push[0]))

print('\n— רוח מוזרקת: הבדיקה תופסת —')
wind = [p + 0.45 for p in push]                                          # רוח כללית ימינה
rw = CB.smoke_wind(wind, boxes, 450.0)
check('רוח ימינה (+0.45): נכשל – %s' % rw, not rw['ok'])
rs = CB.smoke_wind([-p for p in push], boxes, 450.0)
check('דחיפה אל העמוד (סימנים הפוכים): side_bad %s' % rs['side_bad'], not rs['ok'] and set(rs['side_bad']) >= {0, 1})
rd = CB.smoke_wind([push[0], push[1], push[0] * 1.6], boxes, 450.0)
check('דמות רחוקה נדחפת יותר מן הקרובה: decay_bad %s' % rd['decay_bad'], not rd['ok'] and (0, 2) in rd['decay_bad'])
ra = CB.smoke_wind([-0.6, 0.15], boxes[:2], 450.0, fig_dist=[100.0, 300.0])
check('מרחקים שונים מאוד – הפרש גדלים אינו "רוח" (אין זוג; %s)' % ra, ra['ok'] and ra['pairs'] == 0)
rz = CB.smoke_wind([0.01, -0.02, 0.0], boxes, 450.0)
check('דחיפות זניחות – אינן נבדקות', rz['ok'] and rz['pairs'] == 0)

print('\n— render_shot מקצה לקצה —')
img = np.full((H, W, 3), 0.18, np.float32); img[:, :, 0] = 0.25
for (x0, y0, x1, y1) in boxes[:2]:
    cv2.ellipse(img, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, (0.85, 0.86, 0.88), -1)
cv2.ellipse(img, (450, 400), (70, 45), 0, 0, 360, (0.15, 0.55, 1.0), -1)
img = np.clip(img + np.random.RandomState(2).rand(H, W, 3).astype(np.float32) * 0.03, 0, 1)
disp = np.full((H, W), 0.5, np.float32)
rep = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire', 'breath', 'smoke_column'], dur=1.5, fps=8, amp=0.4, layers_n=2, subframes=1,
                   report=rep, breath_boxes=boxes[:2], cloth_fire=1.0))
print('   דוח: עמוד %s, דחיפה %s, smoke_wind %s' % (rep.get('smoke_column'), rep.get('cloth_fire_push'), rep.get('smoke_wind')))
check('הדוח כולל smoke_wind ועובר', isinstance(rep.get('smoke_wind'), dict) and rep['smoke_wind']['ok'])
rep2 = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire', 'breath'], dur=0.5, fps=8, amp=0.4, layers_n=2, subframes=1,
                   report=rep2, breath_boxes=boxes[:2], cloth_fire=1.0))
check('בלי smoke_column – אין בדיקה (כמו קודם)', 'smoke_wind' not in rep2)

print('\n%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
