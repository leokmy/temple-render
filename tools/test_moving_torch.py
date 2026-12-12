#!/usr/bin/env python3
# test_moving_torch.py – בדיקות ל-T-537 (הממציא, לילה כו): אבוקה נעה ב-still_to_motion – מקור אור עם מסלול (t,x,y,d),
# מפות צל בחלל הפלט ברזולוציה 1/8 כל 3 פריימים עם מעבר רך, האור עוקב אחרי האבוקה (≤ 5% מן הרוחב), הלהבה מוסתרת מאחורי
# עמוד, על הכהן הנושא – אור רך בלבד (≤ FIRELIGHT_PROTECT_K), אין דם, החשיפה נשמרת, FAIL אוטומטי. תמונות סינתטיות בלבד.
# מקור: משנה תמיד א,ג "ושתי אבוקות של אור בידם"; רמב"ם בית הבחירה ח,יא.
# שימוש: python3 -I tools/test_moving_torch.py
# T-1170 (הממציא, תחנה 4): תהליך בן עם פלט עברי – '-X utf8' ו-encoding='utf-8', כדי שהבדיקה תרוץ גם ב-Windows; תוכן הבדיקות לא שונה.
import os, sys, tempfile, subprocess, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))

W, H = 480, 270
# סצנת לילה: קיר אחורי כהה, רצפה, שורת עמודים קרובים (אכסדרה), "כהן" בבגדי פשתן; האבוקה עוברת מאחורי העמודים משמאל לימין
img = np.zeros((H, W, 3), np.float32); img[:160] = (0.12, 0.13, 0.15); img[160:] = (0.10, 0.11, 0.12)
tex = np.random.RandomState(5).rand(H, W).astype(np.float32) * 0.04; img += tex[..., None]
disp = np.full((H, W), 0.22, np.float32); disp[160:] = np.linspace(0.3, 0.65, H - 160, dtype=np.float32)[:, None]
cols = [(60 + 90 * k, 60 + 90 * k + 18) for k in range(5)]
for x0, x1 in cols:
    img[40:240, x0:x1] = (0.20, 0.21, 0.22); disp[40:240, x0:x1] = 0.85
img[90:200, 420:440] = (0.42, 0.44, 0.45); disp[90:200, 420:440] = 0.5           # "כהן" בצל הלילה (לא רווי – כדי למדוד את האור)
path_s = '0:0.08:0.55:0.4;4.0:0.92:0.55:0.4'   # כ-1.3 מ' לשנייה בקנה המידה של האכסדרה

# 1. פענוח מסלול ואינטרפולציה רכה
p = S.parse_torch_path(path_s)
x0, y0, _ = S.torch_at(p, 0, W, H); x1, _, _ = S.torch_at(p, 4.0, W, H); xm, _, dm = S.torch_at(p, 2.0, W, H)
xa, _, _ = S.torch_at(p, 0.1, W, H); xb, _, _ = S.torch_at(p, 2.0 + 0.1, W, H)
check('מסלול: התחלה %.0f, סוף %.0f, אמצע %.0f (d %.2f); smoothstep – איטי בקצה (%.1f) ומהיר באמצע (%.1f)' % (x0, x1, xm, dm, xa - x0, xb - xm),
      abs(x0 - 0.08 * W) < 1e-6 and abs(x1 - 0.92 * W) < 1e-6 and abs(xm - 0.5 * W) < 1e-6 and abs(dm - 0.4) < 1e-9 and (xa - x0) < 0.5 * (xb - xm))
pd = S.parse_torch_path('0:0.5:0.9')
check('d חסר – נלקח מן העומק בנקודה (%.3f)' % S.torch_at(pd, 0, W, H, disp)[2], abs(S.torch_at(pd, 0, W, H, disp)[2] - disp[int(0.9 * H), W // 2]) < 1e-6)


def run(paths, stat=None, amp=S.TORCH_AMP, draw=True, dur=4.0, fps=12, cam_amp=0.0):
    r = {}
    fr = list(S.render_shot(img, disp, None, 'dolly_in', [], dur=dur, fps=fps, amp=cam_amp, layers_n=2, subframes=1, static=stat,
                            report=r, torches=paths, torch_amp=amp, torch_draw=draw))
    return np.array(fr).astype(np.float32), r

F0, r0 = run(None)
F1, r1 = run([p])
N = len(F1)
# 2. האור עוקב: מרכז הכובד של שדה השינוי (הפריים פחות אותו פריים בלי אבוקה) קרוב לנקודת המסלול בכל פריים
FL, _ = run([p], draw=False)
D = ((FL + 8) / (F0 + 8)).mean(axis=3) - 1                         # שדה האור (יחס) – בלי משקל הבהירות של המשטח
cx = [S.torch_light_centroid(np.clip(d_, 0, None), 0.7) for d_ in D]
check('האור עוקב (סצנת עמודים, השדה החופשי בדוח): מרחק מרבי %.3f ב-%d פריימים גלויים (מוסתרת %d), סף %.2f; עם הצל – %.3f (מידע: ליד עמוד '
      'האור יוצא לצד הפתוח)' % (r1['torch_track_err_max'], r1['torch_track_n'], r1.get('torch_hidden_frames', 0), S.TORCH_TRACK_MAX,
                                r1.get('torch_track_shadow_max', -1)),
      r1['torch_track_err_max'] <= S.TORCH_TRACK_MAX and r1['torch_track_n'] >= N // 2 and r1.get('torch_hidden_frames', 0) > 0)
# בסצנה פתוחה (בלי עמודים) – גם שדה השינוי בפלט עצמו (כולל הצל והמעבר בין המפות) עוקב בתוך 5%
img_o, disp_o = img.copy(), disp.copy()
for a_, b_ in cols:
    img_o[40:160, a_:b_] = img[40:160, 0:1]; img_o[160:240, a_:b_] = img[160:240, 0:1]
    disp_o[40:160, a_:b_] = 0.22; disp_o[160:240, a_:b_] = disp[160:240, 0:1]
img_o[90:160, 420:440] = img[90:160, 400:420]; disp_o[90:160, 420:440] = 0.22         # בלי הכהן – סצנה פתוחה לגמרי
img_o[160:200, 420:440] = img[160:200, 400:420]; disp_o[160:200, 420:440] = disp[160:200, 400:420]
def run_o(paths, draw=False):
    r = {}
    fr = list(S.render_shot(img_o, disp_o, None, 'dolly_in', [], dur=4.0, fps=25, amp=0.0, layers_n=2, subframes=1, report=r,   # 25 לשנייה – כמו בסרט
                            torches=paths, torch_draw=draw))
    return np.array(fr).astype(np.float32), r
G0, _ = run_o(None); G1, ro = run_o([p])
Do = ((G1 + 8) / (G0 + 8)).mean(axis=3) - 1
pts = {f_: (x_, y_) for (f_, i_, x_, y_) in ro['torch_path_px']}
eo = [abs(S.torch_light_centroid(cv2.GaussianBlur(np.clip(d_, 0, None), (0, 0), 6), 0.85)[0] - pts[f_][0]) / W for f_, d_ in enumerate(Do) if 0.1 * W < pts[f_][0] < 0.9 * W]
check('סצנה פתוחה: מרכז שדה השינוי בפלט מן האבוקה ≤ %.3f (%d פריימים), בדוח %.3f / עם צל %.3f; סף %.2f' % (
      max(eo), len(eo), ro['torch_track_err_max'], ro.get('torch_track_shadow_max', -1), S.TORCH_TRACK_MAX),
      max(eo) <= S.TORCH_TRACK_MAX and ro['torch_track_err_max'] <= S.TORCH_TRACK_MAX and len(eo) > N)
check('האור נע: מרכז האור בפריים הראשון x=%.0f, באחרון x=%.0f' % (cx[0][0], cx[-1][0]), cx[0][0] < 0.25 * W and cx[-1][0] > 0.75 * W)

# 3. 1/8 כל 3 פריימים: מספר המפות ≈ N/3 + 1, ובלי קפיצות בגבולות הקטעים (מעבר רך)
check('מפות: %d מפתח ל-%d פריימים (כל %d) ועוד %d מדויקות במעבר מאחורי עמוד' % (r1['torch_n_maps'], N, S.TORCH_STEP, r1['torch_n_exact']),
      r1['torch_n_maps'] <= N // S.TORCH_STEP + 2 and r1['torch_n_exact'] < N // 2)
steps = [float(np.abs(D[f_] - D[f_ - 1]).mean()) for f_ in range(1, N)]
bnd = [steps[f_ - 1] for f_ in range(1, N) if f_ % S.TORCH_STEP == 0]; mid = [steps[f_ - 1] for f_ in range(1, N) if f_ % S.TORCH_STEP]
check('מעבר רך: שינוי ממוצע בין פריימים בגבול קטע %.4f לעומת בתוך קטע %.4f (פי 2.5 לכל היותר)' % (np.mean(bnd), np.mean(mid)),
      np.mean(bnd) < 2.5 * np.mean(mid) + 1e-3)

# 4. הצל: מאחורי עמוד (מן האבוקה) הרצפה מקבלת פחות אור מאשר בפתח שבין העמודים
tq = S.MovingTorch(S.parse_torch_path('0:0.5:0.45:0.4'), W, H, disp, 12)
L = S.firelight_map(disp, dict(x=204.0, y=0.45 * H, d=0.4, rel=1.0, w=4.0), None, sc=S.TORCH_SC, steps=12, reach=0.7, backface=0.85)
Lf = S.firelight_map(disp, dict(x=204.0, y=0.45 * H, d=0.4, rel=1.0, w=4.0), None, sc=S.TORCH_SC, steps=12, reach=0.7)
# האבוקה בפתח (x=204) בין העמודים 150–168 ו-240–258: הקיר שמאחורי העמוד השמאלי (x=120) מוצל לעומת הקיר בפתח (x=190)
check('צל העמוד ברזולוציה 1/8: הקיר שמאחורי העמוד %.3f < 30%% מן הקיר בפתח %.3f' % (L[120, 120], L[120, 190]),
      L[120, 120] < 0.3 * L[120, 190] and L[120, 190] > 0.005)
check('פני העמוד אל המצלמה (קרוב מן האבוקה) מוארים מעט: %.3f מול %.3f בלי backface' % (L[120, 160], Lf[120, 160]),
      L[120, 160] < 0.5 * Lf[120, 160] + 1e-6)

# 5. הלהבה: נראית בפתחים, מוסתרת מאחורי העמודים (העמודים קרובים מן האבוקה)
check('הלהבה נראית ב-%d מתוך %d פריימים (מוסתרת מאחורי עמודים)' % (r1['torch_frames_visible'], N), 0 < r1['torch_frames_visible'] < N)
_, rn = run([p], draw=False)
check('בלי ציור (אבוקה מחוץ לפריים) – הלהבה לא מצוירת (%d)' % rn['torch_frames_visible'], rn['torch_frames_visible'] == 0)

# 6. אין דם, החשיפה נשמרת
check('אין דם: אדום חדש %.5f; בהירות ממוצעת ±%.3f (סף %.2f); עוצמה %.3f (צפי %.3f)' % (
      r1['red_max_seen'], r1['firelight_expo_max'], S.FIRELIGHT_EXPO_MAX, r1['torch_amp'], r1['torch_pred']),
      not r1['red_bad'] and r1['firelight_expo_max'] <= S.FIRELIGHT_EXPO_MAX)
_, rb = run([p], amp=5.0)
check('הגבלה אוטומטית: עוצמה 5.0 → %.3f, החשיפה ±%.3f' % (rb['torch_amp'], rb['firelight_expo_max']),
      rb['torch_amp'] < 5.0 and rb['firelight_expo_max'] <= S.FIRELIGHT_EXPO_MAX)

# 7. הכהן הנושא: האבוקה עוברת ממש לידו – על האזור המוגן רק ×FIRELIGHT_PROTECT_K, רך
pk = S.parse_torch_path('0:0.80:0.45:0.5;4.0:0.95:0.45:0.5')
st = np.zeros((H, W), np.float32); st[90:200, 420:440] = 1
Fp, rp = run([pk], stat=st, draw=False)                           # האור בלבד (הלהבה ביד – מחוץ לאזור המוגן)
Fu, ru = run([pk], draw=False)
Fq, _ = run(None, stat=st)
zin = (Fp - Fq)[:, 95:195, 438:452].mean(); zun = (Fu - F0)[:, 95:195, 438:452].mean()
check('הכהן הנושא: יחס בדוח %.2f (סף %.2f), בפלט %.2f רמות מול %.2f בלי הגנה' % (rp['torch_protect_ratio'], S.FIRELIGHT_PROTECT_K + S.TORCH_PROTECT_EPS, zin, zun),
      0 < rp['torch_protect_ratio'] <= S.FIRELIGHT_PROTECT_K + S.TORCH_PROTECT_EPS and zin < S.FIRELIGHT_PROTECT_K * zun)
check('על הכהן – בלי קצוות חדשים (%.5f ≤ %.4f) ובלי חידוד (%.3f)' % (rp.get('firelight_protect_hf', 0), S.FIRELIGHT_PROTECT_HF, rp['sharpen_max_seen']),
      rp.get('firelight_protect_hf', 0) <= S.FIRELIGHT_PROTECT_HF and not rp['sharpen_bad'])

# 8. מצלמה נעה: האור עדיין עוקב (המפה בחלל הפלט, הנקודה דרך W.point)
_, rc = run([p], cam_amp=1.0)
check('מצלמה נעה (dolly_in): מרחק מרבי %.3f (%d פריימים)' % (rc['torch_track_err_max'], rc['torch_track_n']),
      rc['torch_track_err_max'] <= S.TORCH_TRACK_MAX and rc['torch_track_n'] > 0)

# 9. שתי אבוקות ("ושתי אבוקות של אור בידם") – שתיהן נספרות ועוקבות
_, r2 = run([p, S.parse_torch_path('0:0.9:0.6:0.45;4.0:0.3:0.6:0.45')])
check('שתי אבוקות: מרחק מרבי %.3f, %d מסלולי נקודות' % (r2['torch_track_err_max'], len(r2['torch_path_px'])),
      len(r2['torch_path_px']) == 2 * N and r2['firelight_expo_max'] <= S.FIRELIGHT_EXPO_MAX)

# 10. CLI: עובר; סף מעקב בלתי אפשרי → FAIL אוטומטי
tmp = tempfile.mkdtemp(prefix='torch_test_')
ip = os.path.join(tmp, 'scene.png'); cv2.imwrite(ip, (np.clip(img, 0, 1) * 255).astype(np.uint8))
dp = os.path.join(tmp, 'd.png'); cv2.imwrite(dp, (disp * 255).astype(np.uint8))
tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'still_to_motion.py')
def cli(extra, out):
    return subprocess.run([sys.executable, '-X', 'utf8', '-I', tool, '--img', ip, '--depth', dp, '--fx', 'dust', '--dur', '1.0', '--fps', '10',
                           '--w', '480', '--h', '270', '--out', out, '--report', out[:-4] + '.json', '--torch_path', path_s] + extra,
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
okp = os.path.join(tmp, 'ok.mp4'); rc_ = cli([], okp)
rj = json.load(open(okp[:-4] + '.json', encoding='utf-8')) if os.path.exists(okp[:-4] + '.json') else {}
check('CLI --torch_path: עובר (rc=%d), דוח בלי fails' % rc_.returncode,
      rc_.returncode == 0 and os.path.exists(okp) and 'אבוקה נעה' in rc_.stdout and not rj.get('fails') and rj.get('torch_track_n'))
bp = os.path.join(tmp, 'bad.mp4'); rcb = cli(['--torch_track_max', '0.00001'], bp)
check('CLI --torch_track_max 0.00001: FAIL אוטומטי (rc=%d)' % rcb.returncode,
      rcb.returncode != 0 and os.path.exists(bp[:-4] + '.FAIL.mp4') and 'אינו עוקב' in rcb.stderr)

print('%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
