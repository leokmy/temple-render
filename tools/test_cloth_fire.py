#!/usr/bin/env python3
# test_cloth_fire.py – בדיקות ל-T-745 (הממציא, לילה לה): הבד מגיב לאוויר החם של המערכה ולעצירת המצלמה
# (tools/cloth_breath.py: fire_push, CamInertia, displacement(fire=, lag=); still_to_motion --cloth_fire/--cloth_inertia).
# תמונות סינתטיות בלבד (בלי GPT). שימוש: python3 -I tools/test_cloth_fire.py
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
cv2.ellipse(fm, (450, 400), (70, 45), 0, 0, 360, 1.0, -1)                  # אש בין שתי הדמויות

print('— fire_push —')
push, c = CB.fire_push(boxes, fm)
check('הדמות משמאל לאש נדחפת שמאלה (%.2f < -0.3)' % push[0], push[0] < -0.3)
check('הדמות מימין לאש נדחפת ימינה (%.2f > 0.3)' % push[1], push[1] > 0.3)
check('דמות רחוקה וקטנה נדחפת פחות (|%.2f| < |%.2f|)' % (push[2], push[0]), abs(push[2]) < abs(push[0]))
check('מרכז האש %s ≈ (450,400)' % (c,), abs(c[0] - 450) < 10 and abs(c[1] - 400) < 10)
p0, c0 = CB.fire_push(boxes, np.zeros_like(fm))
check('בלי אש – אין דחיפה', p0 == [0.0, 0.0, 0.0] and c0 is None)
small = np.zeros_like(fm); cv2.circle(small, (450, 400), 3, 1.0, -1)
ps, _ = CB.fire_push(boxes, small)
check('נר קטן (לא מערכה) – דחיפה חלשה (%.3f < 0.1)' % abs(ps[0]), abs(ps[0]) < 0.1)

print('\n— displacement: אוויר חם —')
fig, v, ph, fh = CB.source_maps((H, W), boxes)
fig5, v5, ph5, fh5, pu = CB.source_maps((H, W), boxes, push=push)
check('source_maps בלי push – 4 ערוצים, זהים לגרסה עם push', np.array_equal(fig, fig5) and np.array_equal(v, v5))
same = True
for t in (0.0, 0.7, 2.3):
    a = CB.displacement(fig, v, ph, fh, t)
    b = CB.displacement(fig, v, ph, fh, t, fire=pu, fire_amp=0.0, lag=0.0)
    same &= bool(np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]))
check('ברירת המחדל לא השתנתה (fire_amp=0, lag=0 – זהה ל-T-743)', same)
acc = None; px_all = hd_all = ft_all = 0.0
for k in range(150):
    t = k / 25.0
    dx, dy, _ = CB.displacement(fig5, v5, ph5, fh5, t, fire=pu, fire_amp=1.0)
    acc = CB.fire_corr_accum(acc, dx, fig5, v5, pu)
    px, hd, ft = CB.measure(dx, dy, fig5, v5, ph5)
    px_all, hd_all, ft_all = max(px_all, px), max(hd_all, hd), max(ft_all, ft)
cc = CB.fire_corr(acc)
check('שולי הבגד נוטים הרחק מן האש (מתאם %.2f ≥ %.2f)' % (cc, CB.FIRE_CORR_MIN), cc >= CB.FIRE_CORR_MIN)
check('תזוזה מרבית %.2f ≤ %.1f' % (px_all, CB.BREATH_PX_MAX), px_all <= CB.BREATH_PX_MAX)
check('הראש קשיח (%.4f ≤ 0.02)' % hd_all, hd_all <= 0.02)
check('הרגליים אינן זזות (%.3f ≤ 0.05)' % ft_all, ft_all <= 0.05)
acc0 = None
for k in range(150):
    dx, dy, _ = CB.displacement(fig5, v5, ph5, fh5, k / 25.0)
    acc0 = CB.fire_corr_accum(acc0, dx, fig5, v5, pu)
c0_ = CB.fire_corr(acc0)
check('בלי האוויר החם המתאם קרוב ל-0 (%.2f) – הבדיקה מבחינה' % c0_, abs(c0_) < 0.3)
big = [(100, 0, 500, 540)]
fb, vb, pb, hb, ub = CB.source_maps((H, W), big, push=[1.0])
mx = 0.0
for k in range(100):
    dx, dy, _ = CB.displacement(fb, vb, pb, hb, k / 25.0, amp=1.0, fire=ub, fire_amp=1.5, lag=1.0, lag_amp=1.0)
    mx = max(mx, float(np.abs(dx).max()))
check('דמות גדולה, אש מלאה ואינרציה – החיתוך הרך מחזיק (%.2f ≤ %.1f)' % (mx, CB.CLAMP_PX), mx <= CB.CLAMP_PX + 1e-4)

check('סף יחסי: דחיפה 0.9 → %.2f, דחיפה 0.2 → %.2f' % (CB.fire_corr_need([0.9]), CB.fire_corr_need([-0.2])),
      CB.fire_corr_need([0.9]) == CB.FIRE_CORR_MIN and abs(CB.fire_corr_need([-0.2]) - CB.FIRE_CORR_MIN * 0.2 / CB.FIRE_CORR_SAT) < 1e-6)

print('\n— CamInertia —')
ci = CB.CamInertia(25, 1280); lags = []
N = 150
for f in range(N):
    tx = S.cam_at('truck_right', min(f / 99.0, 1.0), 1.0, 0.0, 1, 1280)[0]   # התנועה נגמרת בפריים 99, ואז עמידה
    lags.append(ci.step(tx))
lags = np.array(lags)
check('בתנועה ובעצירה – יש פיגור (max %.2f ≥ 0.2)' % np.abs(lags).max(), np.abs(lags).max() >= 0.2)
check('אחרי העצירה הבד שב למנוחה (|lag| בסוף %.3f < 0.05)' % abs(lags[-1]), abs(lags[-1]) < 0.05)
check('הבד ממשיך מעבר לעצירה (overshoot – שינוי סימן אחרי פריים 99)', np.any(np.sign(lags[100:]) != np.sign(lags[95])))
ci2 = CB.CamInertia(25, 1280)
check('מצלמה עומדת – אין אינרציה', max(abs(ci2.step(0.0)) for _ in range(50)) == 0.0)

print('\n— render_shot מקצה לקצה —')
img = np.full((H, W, 3), 0.18, np.float32)
img[:, :, 0] = 0.25                                                         # רקע כחלחל
for (x0, y0, x1, y1) in boxes[:2]:
    cv2.ellipse(img, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, (0.85, 0.86, 0.88), -1)
    img[y0 + 200:y0 + 220, x0 + 5:x1 - 5] = (0.6, 0.2, 0.2)                  # אבנט (תכלת/ארגמן כהה – לא אדום)
cv2.ellipse(img, (450, 400), (70, 45), 0, 0, 360, (0.15, 0.55, 1.0), -1)   # אש
img = np.clip(img + np.random.RandomState(2).rand(H, W, 3).astype(np.float32) * 0.03, 0, 1)
disp = np.full((H, W), 0.5, np.float32)
rep = {}
list(S.render_shot(img, disp, None, 'truck_right', ['fire', 'breath'], dur=3.0, fps=12, amp=0.5, layers_n=2, subframes=1,
                   report=rep, breath_boxes=boxes[:2], cloth_fire=1.0, cloth_inertia=1.0))
check('הדוח: דחיפה %s – סימנים מנוגדים' % rep.get('cloth_fire_push'),
      rep.get('cloth_fire_push') and rep['cloth_fire_push'][0] < 0 < rep['cloth_fire_push'][1])
check('הדוח: מתאם "הרחק מן האש" %s ≥ %.2f' % (rep.get('cloth_fire_corr'), CB.FIRE_CORR_MIN),
      (rep.get('cloth_fire_corr') or 0) >= CB.FIRE_CORR_MIN)
check('הדוח: אינרציה פעלה (lag %.2f > 0)' % rep.get('cloth_lag_max', 0), rep.get('cloth_lag_max', 0) > 0)
check('הדוח: ראש %.3f ≤ 0.15, רגליים %.2f ≤ 0.3' % (rep['breath_head_deform'], rep['breath_feet_px']),
      rep['breath_head_deform'] <= 0.15 and rep['breath_feet_px'] <= 0.3)
rep2 = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire_soft', 'breath'], dur=1.0, fps=8, amp=0.3, layers_n=2, subframes=1,
                   report=rep2, breath_boxes=boxes[:2], cloth_fire=1.0))
check('בהיכל (fire_soft בלי fire) – האוויר החם מדולג', bool(rep2.get('cloth_fire_skipped')) and 'cloth_fire_corr' not in rep2)

print('\n— T-764: האוויר החם לפי עומק —')
dsp = np.full((H, W), 0.5, np.float32)
same_d = CB.fire_push(boxes, fm, disp=dsp)[0]
check('עומק אחיד – כמו הדו-ממדי (%s ≈ %s)' % ([round(a, 3) for a in same_d], [round(a, 3) for a in push]),
      max(abs(a - b) for a, b in zip(same_d, push)) < 2e-3)
check('בלי disp – זהה בדיוק ל-T-745', CB.fire_push(boxes, fm)[0] == push)
far = dsp.copy(); far[boxes[0][1]:boxes[0][3], boxes[0][0]:boxes[0][2]] = 0.9   # הדמות השמאלית קרובה למצלמה בהרבה מן האש
pf = CB.fire_push(boxes, fm, disp=far)[0]
check('פער עומק 0.4 – הדחיפה נחלשת לפחות פי 2 (%.3f ← %.3f)' % (pf[0], push[0]), abs(pf[0]) * 2 <= abs(push[0]) and pf[0] < 0)
check('הדמות השנייה (באותו עומק) לא השתנתה (%.3f)' % pf[1], abs(pf[1] - push[1]) < 2e-3)
fm2 = np.zeros((H, W), np.float32)
cv2.ellipse(fm2, (120, 400), (60, 40), 0, 0, 360, 1.0, -1)       # אש משמאל לדמות 0, קרובה אליה בעומק
cv2.ellipse(fm2, (380, 400), (60, 40), 0, 0, 360, 1.0, -1)       # אש מימינה – רחוקה בעומק (מאחור)
d2 = np.full((H, W), 0.5, np.float32); d2[330:470, 300:460] = 0.1
p2d = CB.fire_push(boxes[:1], fm2)[0][0]; p3d = CB.fire_push(boxes[:1], fm2, disp=d2)[0][0]
check('שתי אשות משני הצדדים – הקרובה בעומק קובעת (2D %.3f, 3D %.3f > 0.1: נדחף ימינה, הרחק מן הקרובה)' % (p2d, p3d), p3d > 0.1 and p3d > p2d)
inf = {}
CB.fire_push(boxes, fm, disp=far, info=inf)
check('info: fig_disp %s, fire_disp %s, push_2d' % (inf.get('fig_disp'), inf.get('fire_disp')),
      abs(inf['fig_disp'][0] - 0.9) < 1e-3 and abs(inf['fire_disp'] - 0.5) < 1e-3 and len(inf['push_2d']) == 3)

print('\n— T-766: בד בהליכה —')
fgg, vg, pg, hg = CB.source_maps((H, W), boxes[:2])
same = True
for t in (0.0, 0.9):
    a = CB.displacement(fgg, vg, pg, hg, t); b = CB.displacement(fgg, vg, pg, hg, t, gait=0.0)
    same &= bool(np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]))
check('gait=0 – זהה לעומד', same)
ser, ser0 = [], []; mxp = hdm = ftm = 0.0
for k in range(150):
    t = k / 25.0
    dx, dy, _ = CB.displacement(fgg, vg, pg, hg, t, gait=1.7)
    ser.append(CB.hem_dx_mean(dx, fgg, vg, pg)); ser0.append(CB.hem_dx_mean(CB.displacement(fgg, vg, pg, hg, t)[0], fgg, vg, pg))
    px, hd, ft = CB.measure(dx, dy, fgg, vg, pg); mxp, hdm, ftm = max(mxp, px), max(hdm, hd), max(ftm, ft)
pk, pk0 = CB.peak_hz(ser, 25), CB.peak_hz(ser0, 25)
check('בהליכה – התדירות השלטת בשוליים %.2f ≈ 1.7 הרץ' % pk, abs(pk - 1.7) <= CB.GAIT_PEAK_TOL)
check('עומד – התדירות השלטת %.2f < 1 הרץ (גל איטי)' % pk0, pk0 < 1.0)
check('הרגליים אינן מחליקות (%.3f ≤ 0.05), הראש קשיח (%.4f ≤ 0.02), תזוזה %.2f ≤ %.1f' % (ftm, hdm, mxp, CB.BREATH_PX_MAX),
      ftm <= 0.05 and hdm <= 0.02 and mxp <= CB.BREATH_PX_MAX)
rep3 = {}
list(S.render_shot(img, disp, None, 'truck_right', ['fire', 'breath'], dur=4.0, fps=12, amp=0.5, layers_n=2, subframes=1,
                   report=rep3, breath_boxes=boxes[:2], cloth_gait=1.7))
check('render_shot: cloth_gait_peak_hz %s ≈ 1.7; רגליים %.2f ≤ 0.3' % (rep3.get('cloth_gait_peak_hz'), rep3['breath_feet_px']),
      rep3.get('cloth_gait_peak_hz') is not None and abs(rep3['cloth_gait_peak_hz'] - 1.7) <= CB.GAIT_PEAK_TOL
      and rep3['breath_feet_px'] <= 0.3)
sp_ = S.parse_torch_spec('walk=0.3:0.5:0.01:0:1.6', 2.0)
check('walk= מעביר קצב צעדים (%.1f)' % sp_.get('gait_hz', 0), abs(sp_.get('gait_hz', 0) - 1.6) < 1e-9)

print('\n%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
