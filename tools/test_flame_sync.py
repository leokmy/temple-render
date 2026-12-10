#!/usr/bin/env python3
# test_flame_sync.py – בדיקות ל-T-852 ול-T-853 (הממציא, לילה מ): להבה, אור והשתקפות מהבהבים כאחד.
# T-852: אור האש על הקירות (firelight) מהבהב ונוטה מן הלהבה המצוירת (FlameProbe), לא ממחולל נפרד.
# T-853: פס ההשתקפות של הלהבה ברצפה הרטובה מהבהב עם הלהבה שמעליו וזז איתה; אין שינוי מחוץ לפס.
# תמונות סינתטיות בלבד. שימוש: python3 -I tools/test_flame_sync.py
# טכני, בלי שאלה הלכתית. מקור ההקשר: משנה תמיד ג,ד ("מבקרין אותו לאור האבוקות"). אין דם (red_max_seen).
import os, sys, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flame_sync as FY
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))


print('— נרמול ו-FlameSync —')
stt = dict(dx_m=0.0, dx_s=1.0, I_m=1.0, I_s=0.1)
f, j, d = FY.normalize((0.0, 1.0), stt)
check('ממוצע → f=0, j=½ (%.2f, %.2f)' % (f, j), abs(f) < 1e-9 and abs(j - 0.5) < 1e-9)
f, j, d = FY.normalize((5.0, 3.0), stt)
check('קיצון → f=1, j=1 (רוויה)', f == 1.0 and j == 1.0 and abs(d - 5.0) < 1e-9)
f, j, _ = FY.normalize((-5.0, -1.0), stt)
check('קיצון הפוך → f=−1, j=0', f == -1.0 and j == 0.0)
fn = lambda ts: [(math.sin(7 * ts), 1 + 0.1 * math.sin(11 * ts)), None, (0.0, 1.0)]
fsy = FY.FlameSync(fn, 4.0, 3)
check('מקורות: מצוירת / חסרה / קבועה → %s' % fsy.src(), fsy.src() == ['drawn', 'gen', 'gen'])
ts_ = np.linspace(0, 4, 100)
fs_ = [fsy.flicker(t, 0)[0] for t in ts_]; Is_ = [fn(t)[0][1] for t in ts_]
check('f עוקב אחרי I (מתאם %.3f)' % np.corrcoef(fs_, Is_)[0, 1], np.corrcoef(fs_, Is_)[0, 1] > 0.99)
check('להבה חסרה → None (המחולל הישן)', fsy.flicker(1.0, 1) is None and fsy.flicker(1.0, 2) is None)

print('\n— firelight_delta עם flick —')
a = np.full((10, 10), 0.5, np.float32); b = a.copy()
d1 = S.firelight_delta([a, b], 0.3, 1, 1.0, flick=lambda ts, i: (1.0, 0.5))
d0 = S.firelight_delta([a, b], 0.3, 1, 1.0, flick=lambda ts, i: (-1.0, 0.5))
check('f=+1 מאיר, f=−1 מחשיך (%.2f, %.2f)' % (d1.mean(), d0.mean()), d1.mean() > 0.4 and d0.mean() < -0.4)
dg = S.firelight_delta([a, b], 0.3, 1, 1.0, flick=lambda ts, i: None)
check('None → המחולל (כמו בלי flick)', np.allclose(dg, S.firelight_delta([a, b], 0.3, 1, 1.0)))

print('\n— hp / corr —')
t = np.arange(60, dtype=np.float64)
x = np.sin(t * 1.3); y = np.sin(t * 1.3) + 0.05 * t           # אותו הבהוב + סחיפה איטית (dolly)
check('הסחיפה האיטית אינה מקלקלת את המתאם (%.3f)' % FY.corr(x, y), FY.corr(x, y) > 0.9)
check('סדרה קבועה → None', FY.corr(x, np.ones(60)) is None)

print('\n— פס ההשתקפות —')
H, W = 360, 640
SPECS = ['pole=0.20:0.25:0.80', 'pole=0.75:0.25:0.80']
img = np.full((H, W, 3), 0.12, np.float32); img[:int(0.55 * H)] = (0.20, 0.24, 0.30)   # קיר ורצפה כהה
img = np.clip(img + np.random.RandomState(5).rand(H, W, 3).astype(np.float32) * 0.03, 0, 1)
for s_ in SPECS:
    p = S.parse_torch_spec(s_, 1.0); x_, y_ = int(p['path'][0][1] * W), int(p['path'][0][2] * H); fy_ = int(p['floor'] * H)
    cv2.line(img, (x_, y_ + 10), (x_, fy_), (0.08, 0.10, 0.13), 3)
    cv2.ellipse(img, (x_, y_), (8, 15), 0, 0, 360, (0.25, 0.70, 1.0), -1)
    cv2.ellipse(img, (x_, y_ + 3), (4, 8), 0, 0, 360, (0.80, 0.97, 1.0), -1)
    for yy in range(fy_ + 4, H, 3):                    # פס ההשתקפות: חם, צר, מתחת לבסיס המוט, נחלש למטה
        k_ = 0.75 * (1 - 0.5 * (yy - fy_) / (H - fy_))
        cv2.line(img, (x_ - 5, yy), (x_ + 5, yy), (0.20 * k_, 0.60 * k_, 0.95 * k_), 2)
cv2.line(img, (W // 2 - 4, int(0.85 * H)), (W // 2 + 4, int(0.85 * H)), (0.2, 0.6, 0.95), 6)   # כתם חם אחר – לא בעמודה של להבה
fm = S.fire_mask(img)
disp = np.clip(np.linspace(0.3, 0.8, H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32), 0, 1)
srcs = S.firelight_sources(fm, img, disp, max_n=2)
pr = S.FlameProbe(img, fm, disp, [(s_['x'], s_['y']) for s_ in srcs], W, H, 12, 2.0, 'dolly_in', 0.5, 0.0, 1, 1)
floors = []
for s_ in srcs:
    floors.append(min((S.parse_torch_spec(q, 1.0)['floor'] * H for q in SPECS
                       if abs(S.parse_torch_spec(q, 1.0)['path'][0][1] * W - s_['x']) < 20), default=None))
check('שתי להבות נמצאו (%s)' % [round(s_['x']) for s_ in srcs], len(srcs) == 2 and all(F is not None for F in pr.fl))
Rs = FY.reflection_masks(img, fm, pr.fl, floors)
check('שני פסים (%s)' % [(i, int((R > 0.3).sum())) for i, R in Rs], len(Rs) == 2)
ok_col = ok_top = True
for i, R in Rs:
    ys, xs = np.nonzero(R > 0.3)
    ok_col &= abs(xs.mean() - srcs[i]['x']) < 8
    ok_top &= ys.min() >= floors[i] - 1
check('כל פס בעמודה של הלהבה שלו', ok_col)
check('אין פס מעל בסיס המוט (לא המוט ולא הלהבה עצמה)', ok_top)
Rtot = sum(R for _, R in Rs)
check('הכתם החם שבאמצע אינו פס השתקפות (%.3f)' % Rtot[int(0.85 * H), W // 2], Rtot[int(0.85 * H), W // 2] < 0.01)
dark = np.full((H, W, 3), 0.12, np.float32); fm0 = np.zeros((H, W), np.float32)
check('רצפה בלי פס → None', FY.reflection_mask(dark, fm0, (120, 70, 136, 100), 288) is None)

print('\n— apply_reflection —')
i0, R0 = Rs[0]
c1 = FY.apply_reflection(img, R0, 1.0, 0.0, amp=0.5)
out_ = R0 < FY.OUTSIDE_EPS
check('מחוץ לפס – בדיוק ללא שינוי', float(np.abs(c1 - img)[out_].max()) == 0.0)
sel = R0 > 0.9
check('בתוך הפס – ×1.5 (%.3f)' % float((c1[sel] / np.maximum(img[sel], 1e-6)).mean()),
      abs(float((c1[sel] / np.maximum(img[sel], 1e-6)).mean()) - 1.5) < 0.05)
c2 = FY.apply_reflection(img, R0, 0.0, 4.0, amp=0.5)
lum = lambda c: c.max(axis=2) * (R0 > 0.05)
xx = np.arange(W)[None, :]
cx0 = float((lum(img) * xx).sum() / lum(img).sum()); cx2 = float((lum(c2) * xx).sum() / lum(c2).sum())
check('הפס זז עם הלהבה (dx=4 → %.2f פ\')' % (cx2 - cx0), 0.8 < cx2 - cx0 < 4.5)

print('\n— render_shot מקצה לקצה (fire + firelight + אבוקות על מוטות) —')
tq = [dict(S.parse_torch_spec(s_, 3.0), follow=False) for s_ in SPECS]
rep = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire', 'firelight'], dur=3.0, fps=12, amp=0.5, layers_n=2, subframes=1,
                   report=rep, torches=tq, firelight_src_max=2))
print('   דוח: מקור %s, אור %s (מחולל %s), פסים %s, מתאם %s, מחוץ %s, אדום %s' % (
    rep.get('flame_sync_src'), rep.get('firelight_flame_corr_all'), rep.get('firelight_flame_corr_gen'), rep.get('reflect_strips'),
    rep.get('reflect_corr_all'), rep.get('reflect_outside_max'), rep.get('red_max_seen')))
check('שתי הלהבות מצוירות', rep.get('flame_sync_src') == ['drawn', 'drawn'])
check('T-852: מתאם האור על הקירות ללהבה ≥ %.2f (%s)' % (FY.CORR_MIN, rep.get('firelight_flame_corr')),
      (rep.get('firelight_flame_corr') or 0) >= FY.CORR_MIN and len(rep.get('firelight_flame_corr_all') or {}) == 2)
check('במחולל הישן – אין מתאם (%s) – זה הבאג שתוקן' % rep.get('firelight_flame_corr_gen'),
      all(abs(c_) < 0.5 for c_ in (rep.get('firelight_flame_corr_gen') or {9: 9}).values()))
check('T-853: שני פסים, מתאם ≥ %.2f (%s)' % (FY.CORR_MIN, rep.get('reflect_corr')),
      len(rep.get('reflect_strips') or []) == 2 and (rep.get('reflect_corr') or 0) >= FY.CORR_MIN)
check('מחוץ לפס – 0 (%s)' % rep.get('reflect_outside_max'), rep.get('reflect_outside_max', 1) <= 1e-4)
check('אין דם (%.5f)' % rep.get('red_max_seen', 1), rep.get('red_max_seen', 1) < 0.002)
check('החשיפה אינה "נושמת" (%.3f)' % rep.get('firelight_expo_max', 1), rep.get('firelight_expo_max', 1) <= S.FIRELIGHT_EXPO_MAX)
rep2 = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire', 'firelight'], dur=1.0, fps=8, amp=0.5, layers_n=2, subframes=1,
                   report=rep2, torches=tq, firelight_src_max=2, flame_sync=False))
check('flame_sync=False – כמו לפני (בלי מדידה ובלי פסים)', rep2.get('flame_sync_src') is None and rep2.get('reflect_strips') is None)
rep3 = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire', 'firelight'], dur=1.0, fps=8, amp=0.5, layers_n=2, subframes=1,
                   report=rep3, torches=tq, firelight_src_max=2, reflect_amp=0))
check('reflect_amp=0 – אור מסונכרן, בלי פסים', rep3.get('flame_sync_src') == ['drawn', 'drawn'] and rep3.get('reflect_strips') is None)
rep4 = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['firelight'], dur=1.0, fps=8, amp=0.5, layers_n=2, subframes=1, report=rep4))
check('בלי fire – אין להבה מצוירת, המחולל הישן', rep4.get('flame_sync_src') is None)

print('\n%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
