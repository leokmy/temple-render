#!/usr/bin/env python3
# test_fire_src.py – בדיקות ל-T-1298 (= T-1220; הממציא, תחנה 7): still_to_motion --fire_src x,y[;x,y] – מקורות אש ידניים;
# האוויר החם (cloth_breath.fire_push_src) והצל (fire_shadow.setup_src) מן האש הקרובה לכל דמות.
# תמונות סינתטיות בלבד (שתי אשים, ארבע דמויות). שימוש: python3 -I tools/test_fire_src.py
# מקור לשתי האשים: תמיד ב,ד–ה – המערכה הגדולה והמערכה השנייה של קטורת; "הציתו שתי המערכות באש" (תמיד ב,ה – אומת מול data/texts/Mishnah_Tamid.json).
import os, sys, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloth_breath as CB
import fire_shadow as FS
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))


H, W = 540, 960
SRC = [(160.0, 440.0), (800.0, 440.0)]                                   # שתי אשים על הרצפה
#        משמאל לאש 0        מימין לאש 0          משמאל לאש 1          מימין לאש 1
boxes = [(20, 150, 80, 470), (250, 150, 320, 470), (640, 150, 710, 470), (880, 150, 940, 470)]
fm = np.zeros((H, W), np.float32)
for (x, y) in SRC: cv2.ellipse(fm, (int(x), int(y) - 20), (45, 35), 0, 0, 360, 1.0, -1)

print('— האש הקרובה לכל דמות —')
near = [CB.nearest_src(b, SRC, W)[0] for b in boxes]
check('הקרובה לכל דמות %s = [0, 0, 1, 1]' % near, near == [0, 0, 1, 1])
push, near2 = CB.fire_push_src(boxes, SRC, (H, W))
check('fire_push_src מחזיר אותה בחירה (%s)' % near2, near2 == near)
check('דחיפה הרחק מן הקרובה: %s – שמאלה, ימינה, שמאלה, ימינה' % [round(p, 2) for p in push],
      push[0] < -0.2 and push[1] > 0.2 and push[2] < -0.2 and push[3] > 0.2)
check('סימטריה: שתי הדמויות שבין האשים נדחפות זו אל זו בעוצמה דומה (%.3f, %.3f)' % (push[1], push[2]),
      abs(abs(push[1]) - abs(push[2])) < 0.08)
p_old, c_old = CB.fire_push(boxes, fm)
check('הבדיקה מבחינה: מרכז המסכה הישן (%.0f) בין שתי האשים – לא על אף אחת מהן' % c_old[0], 300 < c_old[0] < 660)
far = [(20, 150, 80, 470), (120 + 600, 150, 190 + 600, 470)]
pf, _ = CB.fire_push_src(far, [(160.0, 440.0)], (H, W))
check('דעיכה עם המרחק (%.3f קרובה > %.3f רחוקה)' % (abs(pf[0]), abs(pf[1])), abs(pf[0]) > 2 * abs(pf[1]) > 0)
p1, n1 = CB.fire_push_src(boxes, SRC[:1], (H, W))
check('מקור יחיד – כולן ממנו (%s), וכל מי שמימינו נדחף ימינה' % n1, n1 == [0, 0, 0, 0] and p1[0] < 0 and min(p1[1:]) > 0)
p0, n0 = CB.fire_push_src(boxes, [], (H, W))
check('בלי מקורות – אין דחיפה', p0 == [0.0] * 4 and n0 == [None] * 4)

print('\n— עומק: הקרובה בתלת-ממד —')
mid = [(445, 150, 515, 470)]                                             # דמות באמצע, מעט קרובה יותר לאש 0 בתמונה
srcs_d = [(300.0, 440.0), (680.0, 440.0)]
dsp = np.full((H, W), 0.5, np.float32); dsp[:, :400] = 0.05              # האש השמאלית רחוקה מאוד בעומק
n2d = CB.nearest_src(mid[0], srcs_d, W)[0]; n3d = CB.nearest_src(mid[0], srcs_d, W, dsp)[0]
check('דו-ממדי: הקרובה %d (השמאלית); עם עומק: %d (הימנית – השמאלית רחוקה בעומק)' % (n2d, n3d), n2d == 0 and n3d == 1)
inf = {}
pd, nd = CB.fire_push_src(mid, srcs_d, (H, W), disp=dsp, info=inf)
check('הדחיפה עם עומק – הרחק מן הימנית (שמאלה, %.3f < 0); דו-ממדי %s' % (pd[0], inf.get('push_2d')), pd[0] < 0 and nd == [1])
check('info: fig_disp %s, src_disp %s, dist %s' % (inf.get('fig_disp'), inf.get('src_disp'), inf.get('dist')),
      inf.get('src_disp') == [0.05, 0.5] and len(inf.get('dist') or []) == 1)

print('\n— הצל מן האש הקרובה —')
st = FS.setup_src(boxes, None, SRC, (H, W))
check('setup_src: ארבע דמויות, שתי אשים', st is not None and len(st['figs']) == 4 and len(st['fires']) == 2)
check('אותה בחירה כמו באוויר החם (%s)' % [g['src'] for g in st['figs']], [g['src'] for g in st['figs']] == near)
dirs = [g['dir'][0] for g in st['figs']]
check('כיוון הצל (x) %s – שמאלה, ימינה, שמאלה, ימינה' % [round(d, 2) for d in dirs],
      dirs[0] < -0.5 and dirs[1] > 0.5 and dirs[2] < -0.5 and dirs[3] > 0.5)
aw = [S.fire_src_away(g['dir'], g['feet'], st['fires'][g['src']]) for g in st['figs']]
check('כל צל פונה בדיוק הרחק מן האש שלו (קוסינוס מזערי %.4f)' % min(aw), min(aw) >= 0.999)
st_old = FS.setup(boxes, None, fm, (H, W))
check('הבדיקה מבחינה: במרכז המסכה הישן הצל של דמות 1 הולך שמאלה (%.2f) – אל האש שלה' % st_old['figs'][1]['dir'][0],
      st_old['figs'][1]['dir'][0] < 0 < dirs[1])
m = FS.shadow_map(st, 0.0, 0.0)
right1 = float(m[:, 320:480].sum()); left1 = float(m[:, 170:250].sum())
check('הצל של דמות 1 על הרצפה מימינה (%.0f) ולא בינה לבין האש (%.0f)' % (right1, left1), right1 > 3 * left1)
check('שורש הצל בכפות הרגליים (%.2f ≤ %.1f)' % (FS.anchor_px(st, 0.4), FS.ANCHOR_MAX), FS.anchor_px(st, 0.4) <= FS.ANCHOR_MAX)
one = FS.setup_src(boxes[:2], None, [FS.fire_base(fm.copy()[:, :480])], (H, W))
fm_l = fm.copy(); fm_l[:, 480:] = 0
ref = FS.setup(boxes[:2], None, fm_l, (H, W))
check('מקור יחיד בבסיס האש – זהה ל-setup הרגיל', np.allclose(FS.map_at(one, 0.7), FS.map_at(ref, 0.7), atol=1e-6))
check('בלי מקורות / בלי דמויות – None', FS.setup_src(boxes, None, [], (H, W)) is None and FS.setup_src([], None, SRC, (H, W)) is None)

print('\n— הבהוב נפרד לכל אש —')
ser = [[], []]
for k in range(60):
    full, parts = FS.map_at(st, k * 0.07, 1, per_fig=True)
    ser[0].append(float(parts[1][2].sum())); ser[1].append(float(parts[2][2].sum()))    # דמות 1 (אש 0), דמות 2 (אש 1)
cc = float(np.corrcoef(ser[0], ser[1])[0, 1])
check('שני הצלים חיים (סטיית תקן %.1f, %.1f > 0)' % (np.std(ser[0]), np.std(ser[1])), np.std(ser[0]) > 1 and np.std(ser[1]) > 1)
check('ואינם רוקדים יחד: מתאם %.2f < 0.9 (הבהוב נפרד לכל אש)' % cc, cc < 0.9)
ser_same = [[], []]
st_1 = FS.setup_src(boxes[:2], None, SRC[:1], (H, W))
for k in range(60):
    full, parts = FS.map_at(st_1, k * 0.07, 1, per_fig=True)
    ser_same[0].append(float(parts[0][2].max())); ser_same[1].append(float(parts[1][2].max()))
c1 = float(np.corrcoef(ser_same[0], ser_same[1])[0, 1])
check('שתי דמויות מאותה אש – הצלים מסונכרנים (מתאם העוצמה %.2f > 0.9)' % c1, c1 > 0.9)
dur = 4.0; acc = None; on_fig = 0.0
for k in range(80):
    mul, dd = FS.delta(st, k * dur / 80, dur)
    acc = dd.astype(np.float64) if acc is None else acc + dd
    on_fig = max(on_fig, float(np.abs(dd[st['figm'] > 0.5]).max()))
check('mod: ממוצע השינוי ≈ 0 (%.4f ≤ 0.01), הדמות אינה מוחשכת (%.5f)' % (float(np.abs(acc / 80).max()), on_fig),
      float(np.abs(acc / 80).max()) <= 0.01 and on_fig <= 1e-6)

print('\n— parse_fire_src —')
check('שברים → פיקסלים', S.parse_fire_src('0.25,0.5;0.75,0.5', 960, 540) == [(240.0, 270.0), (720.0, 270.0)])
check('פיקסלים נשארים', S.parse_fire_src('160,440', 960, 540) == [(160.0, 440.0)])
def _bad(spec):
    try: S.parse_fire_src(spec, 960, 540); return False
    except ValueError: return True
check('שגיאה: זוג חסר / לא מספר / מחוץ לתמונה / שלילי / ריק',
      _bad('0.3') and _bad('a,b') and _bad('2000,100') and _bad('-0.1,0.5') and _bad(';') and _bad('0.1,0.2,0.3'))

print('\n— render_shot מקצה לקצה (שתי אשים) —')
img = np.full((H, W, 3), 0.35, np.float32); img[:300] = (0.30, 0.22, 0.18)
for (x0, y0, x1, y1) in boxes:
    cv2.ellipse(img, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, (0.85, 0.86, 0.88), -1)
for (x, y) in SRC: cv2.ellipse(img, (int(x), int(y) - 20), (45, 35), 0, 0, 360, (0.15, 0.55, 1.0), -1)
img = np.clip(img + np.random.RandomState(4).rand(H, W, 3).astype(np.float32) * 0.03, 0, 1)
disp = np.full((H, W), 0.5, np.float32)
rep = {}
fr = list(S.render_shot(img, disp, None, 'dolly_in', ['fire', 'breath', 'fire_shadow'], dur=2.0, fps=12, amp=0.5, layers_n=2,
                        subframes=1, report=rep, breath_boxes=boxes, cloth_fire=1.0, fire_src=SRC))
check('הדוח: fire_src %s' % rep.get('fire_src'), rep.get('fire_src') == [[160.0, 440.0], [800.0, 440.0]])
check('הדוח: האש הקרובה – אוויר חם %s, צל %s' % (rep.get('cloth_fire_nearest'), rep.get('shadow_fire_nearest')),
      rep.get('cloth_fire_nearest') == [0, 0, 1, 1] and rep.get('shadow_fire_nearest') == [0, 0, 1, 1])
pp = rep.get('cloth_fire_push') or [0] * 4
check('הדוח: דחיפה %s – הרחק מן הקרובה' % pp, pp[0] < 0 < pp[1] and pp[2] < 0 < pp[3])
need = CB.fire_corr_need(pp)
check('הדוח: שולי הבגד נוטים הרחק מן האש (מתאם %s ≥ %.2f)' % (rep.get('cloth_fire_corr'), need), (rep.get('cloth_fire_corr') or 0) >= need)
check('הדוח: צל הרחק מן הקרובה (קוסינוס %s ≥ 0.99), שורש %.2f, על הדמות %.4f, חיות %.4f' % (
      rep.get('shadow_away_src_min'), rep.get('shadow_anchor_px', -1), rep.get('shadow_on_figure', -1), rep.get('shadow_live', 0)),
      (rep.get('shadow_away_src_min') or 0) >= 0.99 and rep.get('shadow_anchor_px', 9) <= FS.ANCHOR_MAX
      and rep.get('shadow_on_figure', 1) <= 1e-3 and rep.get('shadow_live', 0) > 0.002)
check('אין דם (אדום רווי חדש %.5f)' % rep.get('red_max_seen', 1), rep.get('red_max_seen', 1) < 0.002)
check('fire_src_check: אין כשלים %s' % S.fire_src_check(rep, boxes), S.fire_src_check(rep, boxes) == [])
bad = dict(rep); bad['cloth_fire_push'] = [-pp[0]] + list(pp[1:])
check('fire_src_check תופס דמות שנדחפת אל האש', any('נדחפת אל האש' in f for f in S.fire_src_check(bad, boxes)))
bad = dict(rep); bad['shadow_away_src_min'] = 0.4
check('fire_src_check תופס צל שאינו הרחק מן האש', any('צל שאינו' in f for f in S.fire_src_check(bad, boxes)))
bad = dict(rep); bad['shadow_fire_nearest'] = [0, 1, 1, 1]
check('fire_src_check תופס אוויר חם וצל ממקורות שונים', any('והצל מן המקור' in f for f in S.fire_src_check(bad, boxes)))
check('בלי fire_src בדוח – fire_src_check שותק', S.fire_src_check({}, boxes) == [])

rep_n = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire', 'breath', 'fire_shadow'], dur=1.0, fps=8, amp=0.5, layers_n=2,
                   subframes=1, report=rep_n, breath_boxes=boxes, cloth_fire=1.0))
check('בלי fire_src – ההתנהגות הישנה: אין fire_src בדוח, יש cloth_fire_center ו-shadow_fire כזוג',
      'fire_src' not in rep_n and rep_n.get('cloth_fire_center') is not None and len(rep_n.get('shadow_fire') or []) == 2)
rep_h = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire_soft', 'breath', 'fire_shadow'], dur=1.0, fps=8, amp=0.3, layers_n=2,
                   subframes=1, report=rep_h, breath_boxes=boxes, cloth_fire=1.0, fire_src=SRC))
check('בהיכל (fire_soft בלי fire) – גם עם fire_src אין אוויר חם ואין צל אש',
      bool(rep_h.get('cloth_fire_skipped')) and bool(rep_h.get('shadow_skipped')) and 'fire_src' not in rep_h)

print('\n%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
