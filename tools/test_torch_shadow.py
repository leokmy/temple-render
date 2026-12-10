#!/usr/bin/env python3
# test_torch_shadow.py – בדיקות ל-T-787 (הממציא, לילה לז): צל האבוקה הנעה (tools/fire_shadow.py setup_torch;
# still_to_motion --fx fire_shadow עם --torch_path). תמונות סינתטיות בלבד (בלי GPT). שימוש: python3 -I tools/test_torch_shadow.py
# מקור: משנה תמיד א,ג "ושתי אבוקות של אור בידם ונחלקו לשתי כתות"; שמות ג,ה; זבחים כד,א (יחפים – הצל יוצא מכפות הרגליים).
import os, sys, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fire_shadow as FS
import still_to_motion as S
import cloth_breath as CB

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))


H, W = 540, 960
# כת אחת משמאל: נושא האבוקה (תיבה 0) ושני הולכים אחריו מימינו; כת שנייה רחוקה בקצה הימני (תיבה 3)
boxes = [(150, 200, 220, 470), (260, 215, 320, 460), (340, 225, 395, 452), (880, 220, 935, 455)]
kmask = np.zeros((H, W), np.float32)                  # דמות "אנושית": ראש, גוף, ושתי כפות רגליים ברוחב הגוף (לא קצה אליפסה)
for (x0, y0, x1, y1) in boxes:
    bw = x1 - x0; cx = (x0 + x1) // 2
    cv2.circle(kmask, (cx, y0 + bw // 3), bw // 3, 1.0, -1)
    cv2.rectangle(kmask, (x0 + bw // 8, y0 + 2 * bw // 3), (x1 - bw // 8, y1 - 1), 1.0, -1)
TX, TY = 0.16, 0.30                                   # האבוקה מורמת מעל ראש הנושא, מעט משמאלו
def path_fn(spec, dur=4.0):
    sp = S.parse_torch_spec(spec, dur)
    return sp, (lambda ts: [S.torch_at(sp['path'], ts, W, H, None)[:2]])

print('— הכנה: נושא, דמויות מוארות —')
sp, fn = path_fn('walk=%.2f:%.2f:0:0:1.7:0.008' % (TX, TY))
st = FS.setup_torch(boxes, kmask, (H, W), fn, 1.0, sp['gait_hz'])
check('נמצאו 4 דמויות והאבוקה', st is not None and len(st['figs']) == 4)
check('הנושא זוהה – התיבה השמאלית (%s)' % st['carrier'], st['carrier'].get(0) == 0)
check('הכת הרחוקה (תיבה 3) אינה מוארת מאבוקה זו – כל כת לאור האבוקה שלה (lit %s)' % st['lit_figs'],
      3 not in st['lit_figs'] and 1 in st['lit_figs'] and 2 in st['lit_figs'])
lt0 = FS.torch_lights(st, 0.0)[0]
check('נקודת הרצפה שמתחת לאבוקה – כפות רגלי הנושא (y=%.0f)' % lt0['floor_y'], abs(lt0['floor_y'] - 468) < 3)
check('גובה האבוקה מעל הראש (%.2f > 1 גובה אדם)' % lt0['hl'], lt0['hl'] > 1.0)

print('\n— הכיוון: הרחק מן האבוקה בכל פריים —')
worst = 1.0; n_all = 0
for k in range(12):
    c, n = FS.away_cos(st, k * 0.33); worst = min(worst, c); n_all += n
check('קוסינוס מזערי %.3f ≥ %.2f (%d בדיקות)' % (worst, FS.AWAY_MIN, n_all), worst >= FS.AWAY_MIN and n_all >= 12)
m = FS.map_at(st, 0.5)
check('צל ההולכים מימינם (הרחק מן האבוקה שמשמאל): ימין %.0f ≫ שמאל %.0f' % (float(m[:, 330:520].sum()), float(m[:, 200:290].sum())),
      float(m[:, 330:520].sum()) > 3 * float(m[:, 200:290].sum()))
# אבוקה מימין לכת – הצל מתהפך
spR, fnR = path_fn('walk=0.40:%.2f:0:0:1.7' % TY)
stR = FS.setup_torch(boxes[:3], kmask, (H, W), fnR, 1.0, 1.7)
gR = stR['figs'][1]; ltR = FS.torch_lights(stR, 0.0)[0]
dR = FS.torch_geom(stR, gR, ltR); dL = FS.torch_geom(st, st['figs'][1], lt0)
check('האבוקה עוברת לצד השני – גם הצל (dx %.2f → %.2f)' % (dL[0], dR[0]), dL[0] > 0.5 and dR[0] < -0.5)
cR, nR = FS.away_cos(stR, 0.7)
check('וגם אז הרחק מן האבוקה (%.3f)' % cR, cR >= FS.AWAY_MIN and nR > 0)

print('\n— האורך: אבוקה גבוהה → צל קצר; בקצב הצעד —')
g1 = st['figs'][1]
hi = dict(lt0, y=lt0['y'] - 15, hl=lt0['hl'] + 15 / g1['h'] * 0 + 15 / st['figs'][0]['h'])
lo = dict(lt0, y=lt0['y'] + 15, hl=lt0['hl'] - 15 / st['figs'][0]['h'])
Lhi = FS.torch_geom(st, g1, hi)[2]; Llo = FS.torch_geom(st, g1, lo)[2]
check('האבוקה עולה – הצל מתקצר (%.3f < %.3f)' % (Lhi, Llo), Lhi < Llo)
ser = []
for k in range(100):
    FS.map_at(st, k / 25.0); ser.append(FS.gait_len(st))
pk = CB.peak_hz(ser, 25)
check('אורך הצל מתנדנד בקצב הצעד: %.3f הרץ מול 1.70 (±%.2f)' % (pk, FS.GAIT_TOL), abs(pk - 1.7) <= FS.GAIT_TOL)
amp_rel = (np.max(np.array(ser)[:, 0]) - np.min(np.array(ser)[:, 0])) / np.mean(np.array(ser)[:, 0])
check('התנודה נראית – ±%.1f%% מאורך הצל (> 3%%)' % (50 * amp_rel), 50 * amp_rel > 3)
check('רוויה: אורך ≤ %.1f גבהים' % FS.TORCH_LMAX, max(max(r) for r in ser) <= FS.TORCH_LMAX * 1.4 + 1e-6)

print('\n— הנושא, עיגון, mod —')
spC, fnC = path_fn('walk=0.193:0.30:0:0:1.7')            # בדיוק מעל רגלי הנושא
stC = FS.setup_torch(boxes[:2], kmask, (H, W), fnC, 1.0, 1.7)
check('אבוקה מעל רגלי הנושא – אין לו צל (אין כיוון מוגדר)', FS.torch_geom(stC, stC['figs'][0], FS.torch_lights(stC, 0.0)[0]) is None)
# נושא על הגבול: האבוקה במרחק ≈ TORCH_CARRIER_MIN מגובהו, והיד מיטלטלת לצדדים – צלו לא "נדלק ונכבה" ולא מתהפך
xb = (185 + FS.TORCH_CARRIER_MIN * 270 * 1.02) / W
spB, fnB = path_fn('walk=%.4f:0.30:0:0:1.7:0.006' % xb)
stB = FS.setup_torch(boxes[:2], kmask, (H, W), fnB, 1.0, 1.7)
pres = set(); dxs = []; apB = 0.0
for k in range(40):
    geo = FS.torch_geom(stB, stB['figs'][0], FS.torch_lights(stB, k * 0.05)[0])
    pres.add(geo is not None); dxs.append(geo[0] if geo else 0.0); apB = max(apB, FS.anchor_px(stB, k * 0.05))
check('נושא על הגבול: צלו קבוע לאורך השוט (%s), בלי היפוך (dx %.2f..%.2f), עיגון %.2f' % (pres, min(dxs), max(dxs), apB),
      len(pres) == 1 and (min(dxs) >= 0 or max(dxs) <= 0) and apB <= FS.ANCHOR_MAX)
ap = max(FS.anchor_px(st, t_) for t_ in (0.0, 0.4, 1.1, 2.3))
check('שורש הצל בכפות הרגליים (%.2f פ\' ≤ %.1f)' % (ap, FS.ANCHOR_MAX), ap <= FS.ANCHOR_MAX)
dur = 4.0; acc = None; on_fig = 0.0; mx = 0.0; series = []
for k in range(96):
    mul, dd = FS.delta(st, k * dur / 96, dur)
    acc = dd.astype(np.float64) if acc is None else acc + dd
    on_fig = max(on_fig, float(np.abs(dd[st['figm'] > 0.5]).max())); mx = max(mx, float(np.abs(dd).max())); series.append(dd[::8, ::8])
mean = np.abs(acc / 96)
check('mod: ממוצע השינוי ≈ 0 – אין צל כפול (%.4f ≤ 0.01)' % float(mean.max()), float(mean.max()) <= 0.01)
check('הכהנים עצמם אינם מוחשכים (%.5f)' % on_fig, on_fig <= 1e-6)
check('השינוי מוגבל (%.3f ≤ %.2f)' % (mx, FS.CLAMP), mx <= FS.CLAMP + 1e-6)
kms = cv2.GaussianBlur(kmask, (0, 0), 6)                    # מסכה רכה (כמו kohanim_mask ב-K05) – מחצי ומעלה: אפס שינוי
stS = FS.setup_torch(boxes, kms, (H, W), fn, 1.0, 1.7)
onS = max(float(np.abs(FS.delta(stS, t_, dur)[1][stS['figm'] > 0.5]).max()) for t_ in (0.3, 1.7, 2.9))
check('מסכה רכה: הכהנים אינם מוחשכים (%.5f)' % onS, onS <= 1e-6)
live = float(np.std(np.array(series), axis=0).max())
check('הצל חי – סטיית תקן בזמן %.4f > 0.01' % live, live > 0.01)
check('אין אדום: הכפל ≤ 1 במצב cast', float(FS.delta(st, 1.0, dur, mode='cast')[0].max()) <= 1.0 + 1e-6)

print('\n— render_shot מקצה לקצה —')
img = np.full((H, W, 3), 0.25, np.float32); img[:200] = (0.22, 0.16, 0.12)
for (x0, y0, x1, y1) in boxes:
    cv2.ellipse(img, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, (0.85, 0.86, 0.88), -1)
img = np.clip(img + np.random.RandomState(4).rand(H, W, 3).astype(np.float32) * 0.03, 0, 1)
disp = np.clip(np.linspace(0.3, 0.8, H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32), 0, 1)
tq = [dict(S.parse_torch_spec('walk=%.2f:%.2f:0:0:1.7:0.008' % (TX, TY), 3.0), follow=False)]
rep = {}
fr = list(S.render_shot(img, disp, None, 'dolly_in', ['fire_shadow'], dur=3.0, fps=12, amp=0.5, layers_n=2, subframes=1,
                        report=rep, breath_boxes=boxes, breath_kmask=kmask, torches=tq))
print('   דוח: src %s, מוארות %s, נושאים %s, עיגון %s, הרחק %s (%s), צעד %s/%s, חיות %s, על הדמות %s' % (
    rep.get('shadow_src'), rep.get('shadow_lit_figs'), rep.get('shadow_carriers'), rep.get('shadow_anchor_px'), rep.get('shadow_away_min'),
    rep.get('shadow_away_n'), rep.get('shadow_gait_hz'), rep.get('shadow_gait_need'), rep.get('shadow_live'), rep.get('shadow_on_figure')))
check('הצל יוצא מן האבוקה (shadow_src=torch) גם בלי fire', rep.get('shadow_src') == 'torch' and not rep.get('shadow_skipped'))
check('הרחק מן האבוקה לאורך השוט (%s ≥ %.2f)' % (rep.get('shadow_away_min'), FS.AWAY_MIN),
      rep.get('shadow_away_n', 0) > 0 and rep.get('shadow_away_min', 0) >= FS.AWAY_MIN)
check('קצב הצעד בדוח (%s ≈ 1.7)' % rep.get('shadow_gait_hz'), rep.get('shadow_gait_hz') and abs(rep['shadow_gait_hz'][0] - 1.7) <= FS.GAIT_TOL)
check('gait_ok: צעד (1.7) או חציו (0.85) תקינים, 1.2 לא', FS.gait_ok(1.68, 1.7) and FS.gait_ok(0.84, 1.7) and not FS.gait_ok(1.2, 1.7))
check('עיגון ≤ %.1f, על הדמות 0, חי' % FS.ANCHOR_MAX, rep.get('shadow_anchor_px', 9) <= FS.ANCHOR_MAX and rep.get('shadow_on_figure', 1) <= 1e-3
      and rep.get('shadow_live', 0) > 0.002)
check('אין דם (אדום רווי חדש %.5f)' % rep.get('red_max_seen', 1), rep.get('red_max_seen', 1) < 0.002)
rep0 = {}
fr0 = list(S.render_shot(img, disp, None, 'dolly_in', [], dur=3.0, fps=12, amp=0.5, layers_n=2, subframes=1,
                         report=rep0, breath_boxes=boxes, torches=tq))
dif = max(float(np.abs(a.astype(np.float32) - b.astype(np.float32)).max()) for a, b in zip(fr, fr0))
check('הצל משנה את הפריים (הפרש %.1f > 2)' % dif, dif > 2)
rep3 = {}
list(S.render_shot(img, disp, None, 'dolly_in', ['fire_shadow'], dur=0.5, fps=8, amp=0.5, layers_n=2, subframes=1,
                   report=rep3, breath_boxes=boxes, torches=tq, shadow_src='fire'))
check('shadow_src=fire – חוזר להתנהגות T-784 (בלי fire – מדולג)', rep3.get('shadow_src') != 'torch' and bool(rep3.get('shadow_skipped')))

print('\n%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
