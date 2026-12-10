#!/usr/bin/env python3
# test_lamb_flame_shadow.py – בדיקות ל-T-825 ול-T-827 (הממציא, לילה לט).
# T-825 "צל הטלה": ב-K38 הטלה עומד בין שתי האבוקות – דמות שאינה כהן (--shadow_boxes) מטילה צל חי מכל אבוקה, אבל אינה
#   נושמת, אינה מוקפאת, אינה "נושא" ואינה קנה המידה לגובה האבוקה; גופו אינו משתנה.
# T-827 "הצל נוטה עם הלהבה המצוירת": ההבהוב והנטייה של הצל נגזרים מן הלהבה שה-fire מצייר בפועל (FlameProbe), ולא ממחולל
#   נפרד; הבדיקה מקצה לקצה – מתאם ≥ FLAME_CORR_MIN בין תזוזת הלהבה שנמדדה בפלט לבין נטיית הצל.
# תמונות סינתטיות בלבד. שימוש: python3 -I tools/test_lamb_flame_shadow.py
# מקור: משנה תמיד ג,ד ("השקו את התמיד בכוס של זהב... מבקרין אותו לאור האבוקות"); רמב"ם תמידין ומוספין א,ט.
# הטלה חי ונקי – אין סכין ואין דם (נבדק: red_max_seen).
import os, sys, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fire_shadow as FS
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))


H, W = 432, 768
kboxes = [(150, 150, 260, 390), (450, 100, 550, 384)]
lamb = [(300, 318, 380, 382)]                         # הטלה: נמוך ורחב, בין הכהנים
SPECS = ['pole=0.12:0.26:0.90', 'pole=0.82:0.26:0.89']


def mask_of(boxes):
    m = np.zeros((H, W), np.float32)
    for (x0, y0, x1, y1) in boxes:
        cv2.ellipse(m, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 1.0, -1)
    return m


km, lm = mask_of(kboxes), mask_of(lamb)
img = np.full((H, W, 3), 0.20, np.float32); img[:120] = (0.18, 0.13, 0.10)
img[km > 0.5] = (0.85, 0.86, 0.87); img[lm > 0.5] = (0.80, 0.84, 0.88)
for s_ in SPECS:                                       # הלהבות המצוירות שעל המוטות (כתום חם ובהיר – fire_mask מזהה)
    p = S.parse_torch_spec(s_, 1.0); x_, y_ = int(p['path'][0][1] * W), int(p['path'][0][2] * H)
    cv2.line(img, (x_, y_ + 10), (x_, int(p['floor'] * H)), (0.10, 0.12, 0.16), 3)
    cv2.ellipse(img, (x_, y_), (9, 16), 0, 0, 360, (0.25, 0.70, 1.0), -1)
    cv2.ellipse(img, (x_, y_ + 3), (5, 9), 0, 0, 360, (0.80, 0.97, 1.0), -1)
img = np.clip(img + np.random.RandomState(3).rand(H, W, 3).astype(np.float32) * 0.02, 0, 1)
disp = np.clip(np.linspace(0.3, 0.8, H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32), 0, 1)
sp = [S.parse_torch_spec(s_, 4.0) for s_ in SPECS]
fn = lambda ts: [S.torch_at(p['path'], ts, W, H, None)[:2] for p in sp]
floors = [p['floor'] * H for p in sp]

print('— T-825: הכנה עם דמות שאינה כהן —')
st = FS.setup_torch(kboxes, km, (H, W), fn, 1.0, 0.0, floors=floors, extra=(lamb, lm))
kinds = [g['kind'] for g in st['figs']]
check('שלוש דמויות: שני כהנים ואחריהם הטלה (%s)' % kinds, kinds == ['kohen', 'kohen', 'other'] and FS.other_figs(st) == [2])
check('הטלה מואר (%s)' % st['lit_figs'], 2 in st['lit_figs'])
lts = FS.torch_lights(st, 0.0)
check('קנה המידה לגובה האבוקה – כהן ולא הטלה (href %.0f, %.0f)' % (lts[0]['href'], lts[1]['href']),
      all(lt['href'] >= 200 for lt in lts))
check('h_med מן הכהנים בלבד (%.0f)' % st['h_med'], st['h_med'] >= 200)
stc = FS.setup_torch(kboxes, km, (H, W), lambda ts: [(330.0, 300.0)], 1.0, 0.0, extra=(lamb, lm))   # אבוקה ביד מעל הטלה
check('הטלה אינו "נושא" אבוקה גם כשהיא מעליו (%s)' % stc['carrier'], stc['carrier'].get(0) != 2)
nd, nl, cs = FS.double_shadows(st, 0.0)
check('צל כפול לכל דמות, גם לטלה (%s)' % cs, nl == 3 and cs == [2, 2, 2])
g2 = st['figs'][2]
d0, d1 = FS.torch_geom(st, g2, lts[0]), FS.torch_geom(st, g2, lts[1])
check('הטלה: מן השמאלית הצל ימינה (%.2f), מן הימנית שמאלה (%.2f)' % (d0[0], d1[0]), d0[0] > 0.3 and d1[0] < -0.3)
# גובה האבוקה בגבהי הטלה: אורך הצל (בגבהי הטלה) גיאומטרי – לא מוגזם כאילו האבוקה בגובה הטלה
raw_l = FS._torch_raw(st, g2, lts[0])[2]
D_ = math.hypot(g2['feet'][0] - lts[0]['x'], (g2['feet'][1] - lts[0]['floor_y']) / FS.FLOOR_SQUASH)
Hl_ = lts[0]['hl'] * lts[0]['href']
check('אורך צל הטלה גיאומטרי D/(Hl−h) (%.2f ≈ %.2f)' % (raw_l, D_ / (Hl_ - g2['h'])), abs(raw_l - D_ / (Hl_ - g2['h'])) < 1e-3)
worst, n = 1.0, 0
for k in range(8):
    c, n_ = FS.away_cos(st, k * 0.5); worst = min(worst, c); n += n_
check('כל צל (גם של הטלה) הרחק מן האבוקה שלו (%.3f, %d)' % (worst, n), worst >= FS.AWAY_MIN and n >= 8 * 6)
on_l, on_k = 0.0, 0.0
for k in range(48):
    _, dd = FS.delta(st, k * 4.0 / 48, 4.0)
    on_l = max(on_l, float(np.abs(dd[lm > 0.5]).max())); on_k = max(on_k, float(np.abs(dd[km > 0.5]).max()))
check('גוף הטלה אינו משתנה (%.6f) וגם הכהנים (%.6f)' % (on_l, on_k), on_l <= 1e-6 and on_k <= 1e-6)
stF = FS.setup(kboxes, km, (S.fire_mask(img) > 0.5).astype(np.float32), (H, W), extra=(lamb, lm))
check('גם במצב fire (אש קבועה) הטלה מקבל כיוון צל (%d כיוונים)' % len(FS.shadow_dir(stF)), len(FS.shadow_dir(stF)) == 3)
st0 = FS.setup_torch(kboxes, km, (H, W), fn, 1.0, 0.0, floors=floors)
check('בלי extra – בדיוק כמו לפני (2 דמויות, %s)' % st0['lit_figs'], len(st0['figs']) == 2 and st0['lit_figs'] == [0, 1])

print('\n— T-827: הלהבה המצוירת —')
fm = S.fire_mask(img)
pr = S.FlameProbe(img, fm, disp, [p_[:2] for p_ in fn(0.0)], W, H, 12, 4.0, 'dolly_in', 0.5, 0.0, 1, 1)
check('נמצאו שתי הלהבות המצוירות', pr.any() and all(f_ is not None for f_ in pr.fl))
ser = [pr.fn(k / 12.0) for k in range(48)]
dxs = np.array([[s_[i][0] for s_ in ser] for i in range(2)])
check('הלהבה המצוירת זזה (סטיית תקן dx %.3f, %.3f פיקסלים)' % tuple(dxs.std(axis=1)), (dxs.std(axis=1) > 0.01).all())
srcs = FS.attach_flame(st, pr.fn, 4.0)
check('מקור ההבהוב – הלהבה המצוירת (%s)' % srcs, srcs == ['drawn', 'drawn'])
sw = np.array([[FS.torch_lights(st, k / 12.0)[i]['sway'] for k in range(48)] for i in range(2)])
check('הנטייה מנורמלת סביב 0 בתחום [-1,1] (ממוצע %.2f, %.2f)' % tuple(sw.mean(axis=1)),
      (np.abs(sw.mean(axis=1)) < 0.25).all() and (np.abs(sw) <= 1).all() and (sw.std(axis=1) > 0.2).all())
cc = [FS.flame_corr(dxs[i], sw[i]) for i in range(2)]
check('נטיית הצל עוקבת אחרי הלהבה (מתאם %.2f, %.2f)' % tuple(cc), min(cc) >= 0.95)
xs_ = [FS.torch_lights(st, k / 12.0)[0]['x'] for k in range(48)]
check('האבוקה עצמה זזה עם מרכז הלהבה (גאומטריה; טווח %.2f פ\')' % (max(xs_) - min(xs_)), max(xs_) - min(xs_) > 0.05)
const = FS.attach_flame(FS.setup_torch(kboxes, km, (H, W), fn, 1.0, 0.0, floors=floors), lambda ts: [(0.0, 1.0), None], 4.0)
check('להבה קבועה / חסרה – נשאר המחולל (%s)' % const, const == ['gen', 'gen'])

print('\n— render_shot מקצה לקצה (fire + fire_shadow + breath) —')
tq = [dict(S.parse_torch_spec(s_, 3.0), follow=False) for s_ in SPECS]
rep = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire', 'fire_shadow', 'breath'], dur=3.0, fps=12, amp=0.5, layers_n=2,
                   subframes=1, report=rep, breath_boxes=kboxes, breath_kmask=km, torches=tq, shadow_boxes=lamb, shadow_kmask=lm))
print('   דוח: אחרים %s/%s צלים %s, כפול %s, להבה %s מתאם %s (מחולל %s), על הדמות %s, נשימה %s, אדום %s' % (
    rep.get('shadow_other_figs'), rep.get('shadow_other_lit'), rep.get('shadow_other_double'), rep.get('shadow_double_counts'),
    rep.get('shadow_flame_src'), rep.get('shadow_flame_corr_all'), rep.get('shadow_flame_corr_gen'), rep.get('shadow_on_figure'),
    rep.get('breath_figures'), rep.get('red_max_seen')))
check('הטלה בדוח: דמות אחת, מוארת, שני צלים', rep.get('shadow_other_figs') == 1 and rep.get('shadow_other_lit') == 1
      and rep.get('shadow_other_double') == [2])
check('צל כפול לכל הדמויות (%s/%s)' % (rep.get('shadow_double_figs'), rep.get('shadow_double_need')),
      rep.get('shadow_double_figs') == rep.get('shadow_double_need') == 3)
check('נשימה – לכהנים בלבד (%s), לא לטלה' % rep.get('breath_figures'), rep.get('breath_figures') == 2)
check('מתאם בפלט בין הלהבה המצוירת לנטיית הצל ≥ %.2f (%s)' % (FS.FLAME_CORR_MIN, rep.get('shadow_flame_corr_all')),
      rep.get('shadow_flame_src') == ['drawn', 'drawn'] and (rep.get('shadow_flame_corr') or 0) >= FS.FLAME_CORR_MIN)
check('במחולל הישן אין מתאם (%s) – זה הבאג שתוקן' % rep.get('shadow_flame_corr_gen'),
      all(c_ is not None and abs(c_) < 0.5 for c_ in rep.get('shadow_flame_corr_gen') or [None]))
check('עיגון, על הדמות 0, הרחק, חי', rep.get('shadow_anchor_px', 9) <= FS.ANCHOR_MAX and rep.get('shadow_on_figure', 1) <= 1e-3
      and rep.get('shadow_away_min', 0) >= FS.AWAY_MIN and rep.get('shadow_live', 0) > 0.002)
check('אין דם (%.5f)' % rep.get('red_max_seen', 1), rep.get('red_max_seen', 1) < 0.002)
rep2 = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire', 'fire_shadow'], dur=1.0, fps=8, amp=0.5, layers_n=2, subframes=1,
                   report=rep2, breath_boxes=kboxes, breath_kmask=km, torches=tq, shadow_flame=False))
check('shadow_flame=False – בלי מדידה (כמו לפני; %s)' % rep2.get('shadow_flame_src'), rep2.get('shadow_flame_src') is None
      and rep2.get('shadow_other_figs') is None)
rep3 = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire_shadow'], dur=1.0, fps=8, amp=0.5, layers_n=2, subframes=1,
                   report=rep3, breath_boxes=kboxes, breath_kmask=km, torches=tq))
check('בלי fire – אין להבה מצוירת להבהב, ההבהוב מן המחולל', rep3.get('shadow_flame_src') is None)

print('\n%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
