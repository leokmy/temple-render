#!/usr/bin/env python3
# test_flame_follow.py – בדיקות ל-T-542 (הממציא, לילה כז): "הלהבה הולכת עם האור" – ב-still_to_motion, torch dict עם follow:
# הלהבה המצוירת נגזרת מן התמונה (רכיב fire_mask הקרוב לנקודת ההתחלה), מקומה ממולא (inpaint), והיא מודבקת במיקום הנוכחי
# עם הבהוב. נבדק: מספר הלהבות בסביבת המסלול קבוע (אין להבה כפולה), אין "חור" במקום המקורי (≤ 5%), פריים 0 זהה למקור,
# גלאי הכפילות והחור תופסים תקלה מכוונת, הסתרה מאחורי עמוד, מסלול walk ו-torch_steps (T-546), CLI ו-FAIL. תמונות סינתטיות.
# מקור: משנה תמיד א,ג "ושתי אבוקות של אור בידם".
# שימוש: python3 -I tools/test_flame_follow.py
# T-1170 (הממציא, תחנה 4): תהליך בן עם פלט עברי – '-X utf8' ו-encoding='utf-8', כדי שהבדיקה תרוץ גם ב-Windows; תוכן הבדיקות לא שונה.
import os, sys, tempfile, subprocess, json, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))

W, H = 480, 270
rs = np.random.RandomState(3)
img = np.zeros((H, W, 3), np.float32); img[:170] = (0.13, 0.15, 0.18); img[170:] = (0.10, 0.11, 0.13)
img += cv2.GaussianBlur(rs.rand(H, W).astype(np.float32), (0, 0), 1.2)[..., None] * 0.05      # מרקם אבן
disp = np.full((H, W), 0.25, np.float32); disp[170:] = np.linspace(0.3, 0.6, H - 170, dtype=np.float32)[:, None]
yy, xx = np.mgrid[:H, :W].astype(np.float32)


def add_flame(im, cx, cy, r=7.0):
    """להבה: ליבה לבנה-צהובה, כתום סביב, זוהר חם על הקיר; מוט כהה מתחת."""
    im[int(cy + r):int(cy + r * 5), int(cx - 1.5):int(cx + 2)] = (0.05, 0.07, 0.09)
    d2 = ((xx - cx) / (r * 0.7)) ** 2 + ((yy - cy) / (r * 1.2)) ** 2
    core = np.exp(-d2 * 1.6)[..., None]; halo = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * (r * 3.5) ** 2))[..., None]
    im[:] = im * (1 - core) + core * np.array([0.35, 0.75, 1.0], np.float32) + halo * np.array([0.02, 0.07, 0.14], np.float32)


add_flame(img, 0.20 * W, 0.45 * H)       # האבוקה הנעה
add_flame(img, 0.62 * W, 0.42 * H)       # אבוקה קבועה שהמסלול עובר לידה
img = np.clip(img, 0, 1)
fm = S.fire_mask(img)
comps, _ = S._fire_components(fm)
check('בסצנה %d להבות (fire_mask)' % len(comps), len(comps) == 2)

# 1. גזירה ומילוי
out, sp = S.extract_flame(img, fm, 0.20 * W, 0.45 * H)
check('הלהבה נמצאה ליד נקודת ההתחלה: מרכז (%.0f,%.0f), גודל %.0f, שטח %d' % (sp['cx'], sp['cy'], sp['size'], sp['area']),
      abs(sp['cx'] - 0.2 * W) < 3 and abs(sp['cy'] - 0.45 * H) < 4)
fm2 = S.fire_mask(out)
check('אחרי המילוי: אין להבה במקום המקורי (%.3f), הלהבה השנייה נשארה (%d רכיבים)' % (float(fm2[sp['R'] > 0].max()), len(S._fire_components(fm2)[0])),
      float(fm2[sp['R'] > 0].max()) < 0.5 and len(S._fire_components(fm2)[0]) == 1)
hr0 = S.hole_ratio(out, sp['R'].astype(np.float32), 3)
check('המילוי בלי "חור": הפרש מן הטבעת %.3f (סף %.2f; לפני המילוי – %.2f)' % (hr0, S.FOLLOW_HOLE_MAX, S.hole_ratio(img, sp['R'].astype(np.float32), 3)),
      hr0 <= S.FOLLOW_HOLE_MAX)
rec = out * (1 - sp['a'][..., None]) + sp['F'] + sp['excess']
check('הרכבה במקום המקורי משחזרת את המקור: הפרש מרבי %.4f' % float(np.abs(rec - img).max()), float(np.abs(rec - img).max()) < 0.02)
_, none_ = S.extract_flame(img, fm, 0.40 * W, 0.85 * H)
check('נקודה רחוקה מכל להבה – לא נגזר דבר', none_ is None)

path = S.parse_torch_path('0:0.20:0.45;3.0:0.85:0.45')


def run(tq, dur=3.0, fps=10, amp=0.0, move='dolly_in', disp_=None):
    r = {}
    fr = list(S.render_shot(img, disp if disp_ is None else disp_, None, move, [], dur=dur, fps=fps, amp=amp, layers_n=2,
                            subframes=1, report=r, torches=tq))
    return np.array(fr), r


F0, r0 = run([dict(path=path, follow=False)])
F1, r1 = run([dict(path=path, follow=True)])
N = len(F1)
# 2. פריים 0 – הלהבה במקומה, כמעט זהה לאותו פריים בלי follow (שם הלהבה המקורית מן התמונה + הלהבה המצוירת של T-537 – נשווה רק לליבה)
x0, y0 = int(sp['cx']), int(sp['cy'])
box = (slice(y0 - 8, y0 + 8), slice(x0 - 6, x0 + 6))
Fn, _ = run(None)
d0 = float(np.abs(F1[0][box].astype(np.float32) - Fn[0][box].astype(np.float32)).mean())
check('פריים 0: הלהבה במקומה המקורי (הפרש ממוצע מן התמונה בלי אבוקה %.1f רמות מתוך 255)' % d0, d0 < 18)

# 3. מספר הלהבות קבוע + אין חור
check('מספר הלהבות בסביבת המסלול כצפוי בכל %d הפריימים (חריגים %s), כולל המעבר ליד הלהבה הקבועה' % (N, r1['torch_flames_bad'][:4]),
      not r1['torch_flames_bad'] and r1['torch_follow'] and r1['torch_follow_missing'] == 0)
check('אין "חור" במקום המקורי: %.3f ב-%d פריימים (סף %.2f); בפלט כולל אור האבוקה %.3f (מידע)' % (
      r1['torch_hole_max'], r1['torch_hole_n'], S.FOLLOW_HOLE_MAX, r1.get('torch_hole_out_max', -1)),
      r1['torch_hole_max'] <= S.FOLLOW_HOLE_MAX and r1['torch_hole_n'] >= N // 2)


def count_at(fr, cx, cy, rad=12):
    return S.flame_count(fr, [(cx, cy)], rad, 0.3 * sp['area'])


# ספירה ישירה בפריים האחרון: במקום המקורי 0, בנקודת הסוף 1. בלי follow – הלהבה המקורית נשארת (1) – וזו "הכפילות" של T-537
ex, ey = 0.85 * W, 0.45 * H
pts = {f_: (x_, y_) for (f_, i_, x_, y_) in r1['torch_path_px']}
cxl, cyl = pts[N - 1]
check('פריים אחרון עם follow: במקום המקורי %d להבות, בנקודה הנוכחית %d' % (count_at(F1[-1], x0, y0), count_at(F1[-1], cxl, cyl)),
      count_at(F1[-1], x0, y0) == 0 and count_at(F1[-1], cxl, cyl) == 1)
check('בלי follow (T-537): הלהבה המצוירת נשארת במקום המקורי (%d) – הבעיה ש-T-542 פותר' % count_at(F0[-1], x0, y0), count_at(F0[-1], x0, y0) == 1)

# 4. הגלאים תופסים תקלה מכוונת: (א) בלי מילוי – להבה כפולה; (ב) מילוי שחור – חור
orig = S.extract_flame
def no_fill(im, fm_, x, y, search=S.FOLLOW_SEARCH):
    o, s_ = orig(im, fm_, x, y, search)
    return im, s_
def black_fill(im, fm_, x, y, search=S.FOLLOW_SEARCH):
    o, s_ = orig(im, fm_, x, y, search)
    if s_ is not None: o = (o * (1 - (s_['R'] > 0)[..., None] * 0.6)).astype(np.float32)
    return o, s_
S.extract_flame = no_fill; _, rbad = run([dict(path=path, follow=True)])
S.extract_flame = black_fill; _, rhole = run([dict(path=path, follow=True)])
S.extract_flame = orig
check('בקרה: בלי מילוי – נמצאה להבה כפולה ב-%d פריימים' % len(rbad['torch_flames_bad']), len(rbad['torch_flames_bad']) >= N // 3)
check('בקרה: מילוי כהה – "חור" %.3f > סף %.2f' % (rhole['torch_hole_max'], S.FOLLOW_HOLE_MAX), rhole['torch_hole_max'] > S.FOLLOW_HOLE_MAX)

# 5. מצלמה נעה (dolly_in): הלהבה עדיין ממוקמת על המסלול, בלי כפילות ובלי חור
Fc, rc = run([dict(path=path, follow=True)], amp=1.0)
check('מצלמה נעה: חריגי ספירה %d, חור %.3f, אדום חדש %.5f' % (len(rc['torch_flames_bad']), rc['torch_hole_max'], rc['red_max_seen']),
      not rc['torch_flames_bad'] and rc['torch_hole_max'] <= S.FOLLOW_HOLE_MAX and not rc['red_bad'])

# 6. הסתרה: עמוד קרוב בין 0.45 ל-0.52 – הלהבה נעלמת מאחוריו ולא נספרת כחסרה
img_c = img.copy(); dc = disp.copy(); img_c[20:250, int(0.45 * W):int(0.52 * W)] = (0.2, 0.21, 0.22); dc[20:250, int(0.45 * W):int(0.52 * W)] = 0.9
r = {}
fr_c = list(S.render_shot(img_c, dc, None, 'dolly_in', [], dur=3.0, fps=10, amp=0.0, layers_n=2, subframes=1, report=r,
                          torches=[dict(path=path, follow=True)]))
check('מאחורי עמוד: הלהבה נראית ב-%d מתוך %d פריימים, בלי חריגי ספירה (%d)' % (r['torch_frames_visible'], N, len(r['torch_flames_bad'])),
      0 < r['torch_frames_visible'] < N and not r['torch_flames_bad'])

# 7. walk – נדנוד ביד בקצב הצעדים; זמני השפל (y מרבי בתמונה) = torch_steps, ±40ms
p_w, steps = S.walk_path(0.2, 0.45, 3.0, vx=0.0, gait_hz=1.6, bob=0.004)
ts_ = np.array([q[0] for q in p_w]); ys_ = np.array([q[2] for q in p_w])
peaks = [ts_[k] for k in range(1, len(ys_) - 1) if ys_[k] >= ys_[k - 1] and ys_[k] >= ys_[k + 1]]
err = max(min(abs(p_ - s_) for p_ in peaks) for s_ in steps[1:-1])
check('walk: %d צעדים ב-3 ש\' (1.6 הרץ), הפרש מרבי בין צעד לשפל הנדנוד %.0fms (סף 40)' % (len(steps), err * 1000),
      len(steps) == 5 and err <= 0.040)
spec = S.parse_torch_spec('walk=0.2:0.45:0.01:0:1.6', 3.0)
check('parse_torch_spec walk=: מסלול צפוף (%d נקודות), נע ימינה %.3f, steps %s' % (len(spec['path']), spec['path'][-1][1] - spec['path'][0][1], spec['steps']),
      len(spec['path']) > 100 and abs(spec['path'][-1][1] - spec['path'][0][1] - 0.03) < 0.01 and spec['steps'] == steps)
check('parse_torch_spec רגיל – תואם ל-parse_torch_path (T-537)', S.parse_torch_spec('0:0.1:0.5;2:0.9:0.5', 2)['path'] == S.parse_torch_path('0:0.1:0.5;2:0.9:0.5'))
_, rw = run([dict(spec, follow=True)])
check('walk + follow: torch_steps בדוח (%d), בלי חריגים, חור %.3f' % (len(rw.get('torch_steps', [[]])[0]), rw['torch_hole_max']),
      rw.get('torch_steps') == [steps] and not rw['torch_flames_bad'])

# 8. CLI: עובר; הלהבה לא נמצאה → FAIL; סף חור 0 → FAIL
tmp = tempfile.mkdtemp(prefix='flame_follow_')
ip = os.path.join(tmp, 'scene.png'); cv2.imwrite(ip, (img * 255).astype(np.uint8))
dp = os.path.join(tmp, 'd.png'); cv2.imwrite(dp, (disp * 255).astype(np.uint8))
tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'still_to_motion.py')
def cli(extra, out, tp='0:0.20:0.45;1.0:0.5:0.45'):
    return subprocess.run([sys.executable, '-X', 'utf8', '-I', tool, '--img', ip, '--depth', dp, '--fx', 'dust', '--dur', '1.0', '--fps', '10',
                           '--w', str(W), '--h', str(H), '--out', out, '--report', out[:-4] + '.json', '--torch_path', tp, '--torch_follow'] + extra,
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
okp = os.path.join(tmp, 'ok.mp4'); rc_ = cli([], okp)
rj = json.load(open(okp[:-4] + '.json', encoding='utf-8')) if os.path.exists(okp[:-4] + '.json') else {}
check('CLI --torch_follow: עובר (rc=%d), דוח בלי fails, להבה אחת נגזרה' % rc_.returncode,
      rc_.returncode == 0 and 'הלהבה הולכת עם האור' in rc_.stdout and not rj.get('fails') and len(rj.get('torch_follow', [])) == 1)
mp = os.path.join(tmp, 'miss.mp4'); rcm = cli([], mp, tp='0:0.4:0.9;1:0.5:0.9')
check('CLI: אין להבה ליד נקודת ההתחלה → FAIL (rc=%d)' % rcm.returncode, rcm.returncode != 0 and 'לא נמצאה להבה' in rcm.stderr)
hp = os.path.join(tmp, 'hole.mp4'); rch = cli(['--torch_hole_max', '0'], hp)
check('CLI --torch_hole_max 0: FAIL אוטומטי (rc=%d)' % rch.returncode, rch.returncode != 0 and os.path.exists(hp[:-4] + '.FAIL.mp4'))

print('%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
