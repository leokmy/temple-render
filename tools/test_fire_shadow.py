#!/usr/bin/env python3
# test_fire_shadow.py – בדיקות ל-T-784 (הממציא, לילה לו): צל הכהן זז עם להבות האש (tools/fire_shadow.py; still_to_motion --fx fire_shadow).
# תמונות סינתטיות בלבד (בלי GPT). שימוש: python3 -I tools/test_fire_shadow.py
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fire_shadow as FS
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))


H, W = 540, 960
boxes = [(200, 80, 300, 480), (640, 120, 710, 460)]
fm = np.zeros((H, W), np.float32)
cv2.ellipse(fm, (470, 430), (70, 40), 0, 0, 360, 1.0, -1)                # אש בין שתי הדמויות, על הרצפה

print('— setup וגאומטריה —')
st = FS.setup(boxes, None, fm, (H, W))
check('נמצאו אש ושתי דמויות', st is not None and len(st['figs']) == 2)
fb = FS.fire_base(fm)
check('בסיס האש %s – במרכז ובתחתית הלהבה' % (tuple(round(v) for v in fb),), abs(fb[0] - 470) < 3 and 430 <= fb[1] <= 470)
d0, d1 = st['figs'][0]['dir'], st['figs'][1]['dir']
check('הצל של השמאלית הולך שמאלה (%.2f < 0), של הימנית ימינה (%.2f > 0) – הרחק מן האש' % (d0[0], d1[0]), d0[0] < 0 < d1[0])
m = FS.shadow_map(st, 0.0, 0.0)
lx = float(m[:, :250].sum()); rx = float(m[:, 250:470].sum())
check('הצל השמאלי על הרצפה משמאל לרגליים (%.0f) ולא לכיוון האש (%.0f)' % (lx, rx), lx > 3 * rx)
check('שורש הצל בכפות הרגליים (%.2f פ\' ≤ %.1f)' % (FS.anchor_px(st, 0.4), FS.ANCHOR_MAX), FS.anchor_px(st, 0.4) <= FS.ANCHOR_MAX)
check('הצל על הרצפה – לא מעל קו הרגליים בהרבה (%.3f)' % float(m[:300, :250].max()), float(m[:300, :250].max()) < 0.2)
check('בלי אש – אין צל (setup → None)', FS.setup(boxes, None, np.zeros_like(fm), (H, W)) is None)

print('\n— הצל חי ומסונכרן עם הלהבה —')
a = FS.shadow_map(st, -0.8, 0.0); b = FS.shadow_map(st, 0.8, 0.0)
def _reach(mm):                                                          # קצה הצל השמאלי (x הקטן ביותר מעל 30% מן השיא)
    q = mm[:, :250]; ys_, xs_ = np.nonzero(q > 0.3 * q.max()); return int(xs_.min())
check('להבה גבוהה → צל קצר: הקצה ב-x=%d ולא %d' % (_reach(b), _reach(a)), _reach(b) > _reach(a))
ia, ib = float(a[a > 0.05].mean()), float(b[b > 0.05].mean())
check('להבה חזקה → צל כהה יותר (%.3f > %.3f)' % (ib, ia), ib > ia)
c = FS.shadow_map(st, 0.0, -1.0); d = FS.shadow_map(st, 0.0, 1.0)
check('נטיית הלהבה מסובבת את הצל (הפרש %.3f)' % float(np.abs(c - d).max()), float(np.abs(c - d).max()) > 0.2)
f1 = FS.flick_at(0.3); f2 = FS.flick_at(0.3)
f_, j_ = S.firelight_flicker(0.3, 0, 1)
check('אותו הבהוב כמו אור האש (firelight_flicker) – מסונכרן', f1 == f2 and abs(f1[0] - max(-1, min(1, f_))) < 1e-9)

print('\n— mod: ממוצע אפס, הדמות לא מוחשכת —')
dur = 4.0; acc = None; on_fig = 0.0; mx = 0.0; series = []
for k in range(100):
    mul, dd = FS.delta(st, k * dur / 100, dur)
    acc = dd.astype(np.float64) if acc is None else acc + dd
    on_fig = max(on_fig, float(np.abs(dd[st['figm'] > 0.5]).max()))
    mx = max(mx, float(np.abs(dd).max())); series.append(dd[::8, ::8])
mean = np.abs(acc / 100)
check('ממוצע השינוי לאורך השוט ≈ 0 – אין צל כפול (%.4f ≤ 0.01)' % float(mean.max()), float(mean.max()) <= 0.01)
check('הדמות עצמה אינה מוחשכת (%.5f)' % on_fig, on_fig <= 1e-6)
check('השינוי מוגבל (%.3f ≤ %.2f)' % (mx, FS.CLAMP), mx <= FS.CLAMP + 1e-6)
live = float(np.std(np.array(series), axis=0).max())
check('הצל חי – סטיית תקן בזמן %.4f > 0.01' % live, live > 0.01)
# T-1335 (תחנה 8): מסכת כהנים רכה (kohanim_mask – שוליים מטושטשים) – גם אז הצל אינו מחשיך את הדמות; בשני גדלי פריים
for (Hs, Ws, sc) in ((540, 960, 1.0), (270, 480, 0.5)):
    im_ = np.full((Hs, Ws, 3), 60, np.uint8)
    bx_ = [tuple(int(v * sc) for v in b) for b in boxes]
    for b in bx_: cv2.rectangle(im_, (b[0] + 4, b[1] + 4), (b[2] - 4, b[3] - 4), (235, 235, 235), -1)
    fm_ = np.zeros((Hs, Ws), np.float32); cv2.ellipse(fm_, (int(470 * sc), int(430 * sc)), (int(70 * sc), int(40 * sc)), 0, 0, 360, 1.0, -1)
    km_ = S.kohanim_mask(im_, bx_)
    st_ = FS.setup(bx_, km_, fm_, (Hs, Ws))
    soft_ = int(((st_['figm'] > 0.5) & (st_['figm'] < 0.999)).sum())
    on_ = 0.0; fl_ = 0.0
    for mode_ in ('mod', 'cast'):
        for k in range(40):
            _, dd_ = FS.delta(st_, k * 0.1, dur, mode=mode_)
            on_ = max(on_, float(np.abs(dd_[st_['figm'] > 0.5]).max())); fl_ = max(fl_, float(np.abs(dd_[st_['figm'] < 0.01]).max()))
    check('T-1335 מסכה רכה %dx%d (%d פיקסלי שוליים רכים): הדמות אינה מוחשכת (%.5f ≤ 0.001), והצל על הרצפה נשאר (%.3f > 0.02)'
          % (Ws, Hs, soft_, on_, fl_), soft_ > 50 and on_ <= 1e-3 and fl_ > 0.02)
g_ = FS.figure_guard(np.array([0.0, 0.25, 0.5, 0.7, 1.0], np.float32))
check('T-1335 figure_guard: רצפה 1, חצי ומעלה 0, רציף בין לבין %s' % np.round(g_, 2).tolist(), np.allclose(g_, [1, 0.5, 0, 0, 0]))
mc, dc = FS.delta(st, 1.0, dur, mode='cast')
check('cast: יש צל ממוצע (הכהיה %.3f > 0.05) – גם בלי צל בתמונה' % float(dc.max()), float(dc.max()) > 0.05)
check('אין אדום: הכהיה בלבד (מקדם ≤ 1 במצב cast)', float(mc.max()) <= 1.0 + 1e-6)
st2 = FS.setup(boxes, None, fm, (H, W), amp=0.0)
check('amp=0 – אין שינוי', float(np.abs(FS.delta(st2, 1.0, dur)[1]).max()) == 0.0)

print('\n— render_shot מקצה לקצה —')
img = np.full((H, W, 3), 0.35, np.float32); img[:300] = (0.30, 0.22, 0.18)
for (x0, y0, x1, y1) in boxes:
    cv2.ellipse(img, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, (0.85, 0.86, 0.88), -1)
cv2.ellipse(img, (470, 430), (70, 40), 0, 0, 360, (0.15, 0.55, 1.0), -1)
img = np.clip(img + np.random.RandomState(4).rand(H, W, 3).astype(np.float32) * 0.03, 0, 1)
disp = np.clip(np.linspace(0.3, 0.8, H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32), 0, 1)
rep = {}
fr = list(S.render_shot(img, disp, None, 'dolly_in', ['fire', 'fire_shadow'], dur=2.0, fps=12, amp=0.5, layers_n=2, subframes=1,
                        report=rep, breath_boxes=boxes))
check('הדוח: כיוון %s, שורש %.2f, על הדמות %.4f, חיות %.4f' % (rep.get('shadow_dir'), rep.get('shadow_anchor_px', -1),
      rep.get('shadow_on_figure', -1), rep.get('shadow_live', 0)),
      rep.get('shadow_anchor_px', 9) <= FS.ANCHOR_MAX and rep.get('shadow_on_figure', 1) <= 1e-3 and rep.get('shadow_live', 0) > 0.002)
check('אין דם (אדום רווי חדש %.5f)' % rep.get('red_max_seen', 1), rep.get('red_max_seen', 1) < 0.002)
rep0 = {}
fr0 = list(S.render_shot(img, disp, None, 'dolly_in', ['fire'], dur=2.0, fps=12, amp=0.5, layers_n=2, subframes=1,
                         report=rep0, breath_boxes=boxes))
dif = max(float(np.abs(a.astype(np.float32) - b.astype(np.float32)).max()) for a, b in zip(fr, fr0))
check('fire_shadow משנה את הפריים (הפרש %.1f > 2) – ובלעדיו הפלט כמו קודם' % dif, dif > 2)
rep2 = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire_soft', 'fire_shadow'], dur=0.5, fps=8, amp=0.5, layers_n=2, subframes=1,
                   report=rep2, breath_boxes=boxes))
check('בהיכל (fire_soft בלי fire) – מדולג', bool(rep2.get('shadow_skipped')))

print('\n%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
