#!/usr/bin/env python3
# test_pole_shadow.py – בדיקות ל-T-807 (הממציא, לילה לח): אבוקות נעוצות במוטות – צל כפול.
# K38 "מבקרין אותו לאור האבוקות": שתי האבוקות נעוצות במוטות ואינן ביד אדם. לכן כל כהן מטיל שני צלים רכים – אחד הרחק
# מכל אבוקה, עם הבהוב נפרד לכל אחת – ולא צל אחד ממרכז שתי הלהבות (כפי שעשה מצב fire).
# תמונות סינתטיות בלבד. שימוש: python3 -I tools/test_pole_shadow.py
# מקור: משנה תמיד ג,ד ("מבקרין אותו לאור האבוקות"); רמב"ם תמידין ומוספין א,ט; שמות ג,ה; זבחים כד,א (יחפים – הצל מכפות הרגליים).
import os, sys, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fire_shadow as FS
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))


H, W = 540, 960
# שני כהנים בין שני מוטות. המוט השמאלי סמוך לכהן השמאלי (כמו ב-K38) – אסור שייחשב "נושא".
boxes = [(200, 190, 300, 480), (560, 120, 660, 476)]
kmask = np.zeros((H, W), np.float32)
for (x0, y0, x1, y1) in boxes:
    bw = x1 - x0; cx = (x0 + x1) // 2
    cv2.circle(kmask, (cx, y0 + bw // 3), bw // 3, 1.0, -1)
    cv2.rectangle(kmask, (x0 + bw // 8, y0 + 2 * bw // 3), (x1 - bw // 8, y1 - 1), 1.0, -1)
SPECS = ['pole=0.186:0.243:0.862', 'pole=0.716:0.272:0.845']     # מקומות האבוקות והמוטות ב-K38 (שברים)

print('— פענוח pole= —')
sp = [S.parse_torch_spec(s_, 5.0) for s_ in SPECS]
check('pole= → מסלול נייח, floor ו-pole', all(len(p['path']) == 1 and p.get('pole') and p['floor'] > p['path'][0][2] for p in sp))
bad = 0
for s_ in ('pole=0.2:0.3', 'pole=0.2:0.8:0.5'):
    try: S.parse_torch_spec(s_, 5.0)
    except ValueError: bad += 1
check('pole= שגוי (בלי בסיס / בסיס מעל האבוקה) – נדחה (%d/2)' % bad, bad == 2)
check('walk= ו-t:x:y לא השתנו (בלי floor)', S.parse_torch_spec('walk=0.2:0.3', 5.0).get('floor') is None
      and S.parse_torch_spec('0:0.2:0.3', 5.0).get('floor') is None)

def fn(ts):
    return [S.torch_at(p['path'], ts, W, H, None)[:2] for p in sp]
floors = [p['floor'] * H for p in sp]

print('\n— הכנה: אין נושא, כל כהן מואר משתי האבוקות —')
st = FS.setup_torch(boxes, kmask, (H, W), fn, 1.0, 0.0, floors=floors)
check('אין נושא לאבוקות שעל המוטות (%s)' % st['carrier'], all(v is None for v in st['carrier'].values()))
stH = FS.setup_torch(boxes, kmask, (H, W), fn, 1.0, 0.0)          # אותן אבוקות בלי floor – כאילו ביד
check('בלי floor (המצב הקודם) המוט הסמוך היה נחשב "נושא" – זה הבאג שתוקן (%s)' % stH['carrier'],
      any(v is not None for v in stH['carrier'].values()))
check('שני הכהנים מוארים (%s)' % st['lit_figs'], st['lit_figs'] == [0, 1])
lts = FS.torch_lights(st, 0.0)
check('נקודת הרצפה – בסיס המוט (%.0f, %.0f)' % (lts[0]['floor_y'], lts[1]['floor_y']),
      abs(lts[0]['floor_y'] - floors[0]) < 1e-3 and abs(lts[1]['floor_y'] - floors[1]) < 1e-3)
check('טווח מוט (POLE_REACH %.2f) ולא טווח אבוקה ביד' % FS.POLE_REACH, all(lt['reach'] == FS.POLE_REACH and lt['pole'] for lt in lts))
check('mod_gain של אבוקות נייחות (%.2f)' % st['mod_gain'], st['mod_gain'] == FS.POLE_MOD_GAIN)

print('\n— צל כפול: כל צל הרחק מן האבוקה שלו —')
nd, nl, cs = FS.double_shadows(st, 0.0)
check('לכל כהן שני צלים נפרדים (%d/%d, %s)' % (nd, nl, cs), nd == nl == 2 and cs == [2, 2])
g0, g1 = st['figs']
d00 = FS.torch_geom(st, g0, lts[0]); d01 = FS.torch_geom(st, g0, lts[1])
check('הכהן השמאלי: מן האבוקה השמאלית הצל ימינה (%.2f), מן הימנית – שמאלה (%.2f)' % (d00[0], d01[0]), d00[0] > 0.3 and d01[0] < -0.3)
d10 = FS.torch_geom(st, g1, lts[0]); d11 = FS.torch_geom(st, g1, lts[1])
check('הכהן הימני: ימינה מן השמאלית (%.2f), שמאלה מן הימנית (%.2f)' % (d10[0], d11[0]), d10[0] > 0.3 and d11[0] < -0.3)
worst, n = 1.0, 0
for k in range(12):
    c, n_ = FS.away_cos(st, k * 0.4); worst = min(worst, c); n += n_
check('כל צל הרחק מן האבוקה שלו בכל פריים: קוסינוס מזערי %.3f ≥ %.2f (%d בדיקות)' % (worst, FS.AWAY_MIN, n), worst >= FS.AWAY_MIN and n >= 48)
m = FS.map_at(st, 1.0)
fx0, fy0 = g0['feet']
L_ = float(m[int(fy0) - 30:int(fy0) + 40, int(fx0) - 160:int(fx0) - 25].sum()); R_ = float(m[int(fy0) - 30:int(fy0) + 40, int(fx0) + 25:int(fx0) + 160].sum())
check('צל משני צדי הכהן השמאלי (שמאל %.0f, ימין %.0f – שניהם נראים)' % (L_, R_), L_ > 30 and R_ > 30)
# המצב הישן (fire): צל אחד ממרכז שתי הלהבות – כיוון אחד לכל כהן
fm = np.zeros((H, W), np.float32)
for p in sp:
    x_, y_ = int(p['path'][0][1] * W), int(p['path'][0][2] * H); cv2.circle(fm, (x_, y_), 8, 1.0, -1)
stF = FS.setup(boxes, kmask, fm, (H, W))
check('מצב fire נותן כיוון אחד בלבד לכל כהן (כך היה קודם – שגוי ב-K38)', len(FS.shadow_dir(stF)) == 2 and stF['fire'][0] > 300)

print('\n— הבהוב נפרד לכל אבוקה —')
f0, f1 = [], []
for k in range(120):
    a, b = FS.torch_lights(st, k / 24.0)
    f0.append(a['flick']); f1.append(b['flick'])
cc = float(np.corrcoef(f0, f1)[0, 1])
check('ההבהוב של שתי האבוקות אינו זהה – פאזות נפרדות לכל אבוקה (מתאם %.2f < 0.9)' % cc, abs(cc) < 0.9 and np.std(f0) > 0.05 and np.std(f1) > 0.05)

print('\n— עיגון, mod, הדמות —')
ap = max(FS.anchor_px(st, t_) for t_ in (0.0, 0.7, 1.9, 3.1))
check('שורש הצל בכפות הרגליים (%.2f ≤ %.1f)' % (ap, FS.ANCHOR_MAX), ap <= FS.ANCHOR_MAX)
dur = 5.0; acc = None; on_fig = 0.0; mx = 0.0; series = []
for k in range(96):
    mul, dd = FS.delta(st, k * dur / 96, dur)
    acc = dd.astype(np.float64) if acc is None else acc + dd
    on_fig = max(on_fig, float(np.abs(dd[st['figm'] > 0.5]).max())); mx = max(mx, float(np.abs(dd).max())); series.append(dd[::8, ::8])
check('mod: ממוצע ≈ 0 – אין צל נוסף (%.4f ≤ 0.01)' % float(np.abs(acc / 96).max()), float(np.abs(acc / 96).max()) <= 0.01)
check('הכהנים עצמם אינם מוחשכים (%.5f)' % on_fig, on_fig <= 1e-6)
check('השינוי מוגבל (%.3f ≤ %.2f)' % (mx, FS.CLAMP), mx <= FS.CLAMP + 1e-6)
live = float(np.std(np.array(series), axis=0).max())
check('הצל חי מן ההבהוב בלבד (סטיית תקן %.4f > 0.004)' % live, live > 0.004)

print('\n— render_shot מקצה לקצה —')
img = np.full((H, W, 3), 0.22, np.float32); img[:180] = (0.20, 0.15, 0.11)
for (x0, y0, x1, y1) in boxes:
    cv2.ellipse(img, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, (0.86, 0.86, 0.87), -1)
img = np.clip(img + np.random.RandomState(7).rand(H, W, 3).astype(np.float32) * 0.03, 0, 1)
disp = np.clip(np.linspace(0.3, 0.8, H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32), 0, 1)
tq = [dict(S.parse_torch_spec(s_, 3.0), follow=False) for s_ in SPECS]
rep = {}
fr = list(S.render_shot(img, disp, None, 'dolly_in', ['fire_shadow'], dur=3.0, fps=12, amp=0.5, layers_n=2, subframes=1,
                        report=rep, breath_boxes=boxes, breath_kmask=kmask, torches=tq))
print('   דוח: src %s, מוטות %s, כפול %s/%s %s, הרחק %s (%s), עיגון %s, חיות %s, על הדמות %s, צעד %s' % (
    rep.get('shadow_src'), rep.get('shadow_poles'), rep.get('shadow_double_figs'), rep.get('shadow_double_need'),
    rep.get('shadow_double_counts'), rep.get('shadow_away_min'), rep.get('shadow_away_n'), rep.get('shadow_anchor_px'),
    rep.get('shadow_live'), rep.get('shadow_on_figure'), rep.get('shadow_gait_need')))
check('צל מן האבוקות (torch), 2 מוטות, בלי נושאים', rep.get('shadow_src') == 'torch' and rep.get('shadow_poles') == 2
      and all(v is None for v in rep.get('shadow_carriers', {0: 1}).values()))
check('צל כפול לכל כהן בדוח (%s/%s)' % (rep.get('shadow_double_figs'), rep.get('shadow_double_need')),
      rep.get('shadow_double_need') == 2 and rep.get('shadow_double_figs') == 2)
check('הרחק מכל אבוקה לאורך השוט (%s)' % rep.get('shadow_away_min'), rep.get('shadow_away_n', 0) > 0 and rep['shadow_away_min'] >= FS.AWAY_MIN)
check('אין דרישת צעד לאבוקות נייחות (%s)' % rep.get('shadow_gait_need'), rep.get('shadow_gait_need') is None)
check('עיגון, על הדמות 0, חי', rep.get('shadow_anchor_px', 9) <= FS.ANCHOR_MAX and rep.get('shadow_on_figure', 1) <= 1e-3
      and rep.get('shadow_live', 0) > 0.002)
check('אין דם (אדום רווי חדש %.5f)' % rep.get('red_max_seen', 1), rep.get('red_max_seen', 1) < 0.002)
rep1 = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire_shadow'], dur=0.5, fps=8, amp=0.5, layers_n=2, subframes=1,
                   report=rep1, breath_boxes=boxes, breath_kmask=kmask, torches=tq[:1]))
check('אבוקות על מוטות בלבד – בלי אור כפול מן המסלול (הלהבות כבר בתמונה; %s)' % rep.get('torch_light'),
      rep.get('torch_light') == 'pole_shadow_only' and 'torch_protect_ratio' not in rep)
check('מוט אחד – בלי דרישת צל כפול', rep1.get('shadow_poles') == 1 and rep1.get('shadow_double_need') is None)

print('\n%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
