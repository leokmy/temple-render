#!/usr/bin/env python3
# test_firelight.py – בדיקות ל-T-534 (הממציא, לילה כה): fx firelight של still_to_motion – אור אש חי על הסביבה לפי עומק,
# צל רך, הבהוב לכל מקור, אור רך בלבד על האזור המוגן (כהנים/מנורה), החשיפה נשמרת, אין דם, FAIL אוטומטי. תמונות סינתטיות בלבד.
# שימוש: python3 -I tools/test_firelight.py
# T-1170 (הממציא, תחנה 4): תהליך בן עם פלט עברי – '-X utf8' ו-encoding='utf-8', כדי שהבדיקה תרוץ גם ב-Windows; תוכן הבדיקות לא שונה.
import os, sys, tempfile, subprocess, json, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))

W, H = 480, 270
# סצנה: קיר אחורי (רחוק), רצפה, אש מערכה (גדולה, מרכז-שמאל), אבוקה קטנה (ימין), "עמוד" קרוב בין האש לקיר הימני, "כהן" בהיר
img = np.zeros((H, W, 3), np.float32)
img[:150] = (0.30, 0.34, 0.38); img[150:] = (0.28, 0.32, 0.36)
fe = np.zeros((H, W), np.uint8); cv2.ellipse(fe, (150, 170), (22, 14), 0, 0, 360, 1, -1)
tex = np.random.RandomState(3).rand(H, W).astype(np.float32)                       # להבה = מרקם (לא משטח מואר חלק)
for c, (lo, hi) in enumerate(((0.0, 0.40), (0.30, 0.85), (0.76, 1.0))):
    img[..., c] = np.where(fe > 0, lo + (hi - lo) * tex, img[..., c])              # המערכה (BGR כתום-צהוב, מרקם)
cv2.circle(img, (400, 90), 4, (0.20, 0.65, 1.0), -1)                               # אבוקה
img[60:230, 205:225] = (0.40, 0.42, 0.44)                                          # עמוד קרוב
img[60:140, 40:54] = (0.80, 0.84, 0.86)                                          # "כהן" בבגדי פשתן
disp = np.full((H, W), 0.25, np.float32)                                           # קיר רחוק
disp[150:] = np.linspace(0.3, 0.6, H - 150, dtype=np.float32)[:, None]             # רצפה מתקרבת
disp[150:185, 125:175] = 0.45                                                      # המערכה
disp[60:230, 205:225] = 0.85                                                       # העמוד הקרוב
disp[60:140, 40:54] = 0.45                                                         # הכהן – באותו עומק כמו האש
fm = S.fire_mask(img)

# 1. מקורות: המערכה ראשונה (החזקה), האבוקה שנייה, עוצמה יחסית
src = S.firelight_sources(fm, img, disp)
check('מקורות: %d; הראשון – המערכה (x=%.0f), השני – האבוקה (x=%.0f, rel %.2f)' % (
      len(src), src[0]['x'], src[1]['x'] if len(src) > 1 else -1, src[1]['rel'] if len(src) > 1 else -1),
      len(src) == 2 and abs(src[0]['x'] - 150) < 5 and abs(src[1]['x'] - 400) < 5 and src[0]['rel'] == 1.0 and 0 < src[1]['rel'] < 0.6)

# 2. נפילה לפי עומק: שתי נקודות באותו מרחק במסך מן האש – זו שבעומק האש מוארת יותר מזו שרחוקה מאחור
s0 = dict(src[0])
d2 = np.full((H, W), 0.45, np.float32); d2[:, 240:] = 0.05                         # חצי ימני רחוק מאוד
Lz = S.firelight_map(d2, dict(s0, x=240.0, y=135.0, d=0.45, rel=1.0), shadow=False)
check('נפילה תלת-ממדית: באותו מרחק במסך – הקרוב לעומק האש %.3f > הרחוק מאחור %.3f (פי 3 לפחות)' % (Lz[135, 200], Lz[135, 280]),
      Lz[135, 200] > 3 * Lz[135, 280])

# 3. נפילה במרחק: קרוב לאש > רחוק ממנה (באותו עומק)
L0 = S.firelight_map(disp, s0, fm)
check('נפילה: ליד האש (%.3f) > בקצה הקיר (%.3f)' % (L0[155, 115], L0[20, 470]), L0[155, 115] > 2 * L0[20, 470])

# 4. צל: העמוד הקרוב בין האש לקיר הימני – הקיר שמאחוריו (במסך: מימין לעמוד, בגובה האש) מקבל פחות אור מנקודה סימטרית
#    שאין לפניה עמוד (משמאל לאש באותו מרחק)
cx0 = int(round(s0['x'])); lit_open = L0[150, cx0 - 85]; lit_shadow = L0[150, cx0 + 85]
check('צל רך: מאחורי העמוד %.3f < בלי חוסם %.3f (פחות מ-60%%)' % (lit_shadow, lit_open), lit_shadow < 0.6 * lit_open)
Lns = S.firelight_map(disp, s0, fm, shadow=False)
check('בלי צל – אותה נקודה מוארת כמו הסימטרית (%.3f ≈ %.3f)' % (Lns[150, cx0 + 85], Lns[150, cx0 - 85]), abs(Lns[150, cx0 + 85] - Lns[150, cx0 - 85]) < 0.1 * Lns[150, cx0 - 85] and lit_open > 0.2)

# 5. האש עצמה אינה "מוארת" (ההבהוב שלה – fx fire)
check('האש עצמה מקבלת 0 (%.3f)' % L0[170, 150], L0[170, 150] < 1e-3)

# 6. הבהוב: ממוצע ~0, בטווח [-1,1], מקורות בלתי תלויים, תמהיל הצד בין 0 ל-1
T = np.arange(0, 12, 0.04)
f0 = np.array([S.firelight_flicker(t, 0)[0] for t in T]); f1 = np.array([S.firelight_flicker(t, 1)[0] for t in T])
j0 = np.array([S.firelight_flicker(t, 0)[1] for t in T])
cc = float(np.corrcoef(f0, f1)[0, 1])
check('הבהוב: ממוצע %.3f, טווח [%.2f, %.2f], מתאם בין מקורות %.2f, צד %.2f–%.2f' % (f0.mean(), f0.min(), f0.max(), cc, j0.min(), j0.max()),
      abs(f0.mean()) < 0.08 and f0.min() >= -1 and f0.max() <= 1 and f0.std() > 0.25 and abs(cc) < 0.5 and 0 <= j0.min() < 0.3 and 0.7 < j0.max() <= 1)

# 7. שתי ההטיות (שמאל/ימין) שונות – הצללים זזים
mp = S.firelight_maps(disp, src[:1], fm)
check('שתי הטיות הלהבה – מפות שונות (הפרש מרבי %.3f)' % np.abs(mp[0] - mp[1]).max(), len(mp) == 2 and np.abs(mp[0] - mp[1]).max() > 0.02)


# 8. שוט מלא: הקיר ליד האש "חי", הרחוק כמעט לא; האזור המוגן מואר ברכות בלבד; אין דם; החשיפה נשמרת
def _run(fxs, stat=None, amp=S.FIRELIGHT_AMP):
    r = {}
    fr = list(S.render_shot(img, disp, None, 'dolly_in', fxs, dur=2.0, fps=12, amp=0.0, layers_n=2, subframes=1,
                            static=stat, report=r, firelight_amp=amp))
    return np.array(fr).astype(np.float32), r
st = np.zeros((H, W), np.float32); st[60:140, 40:54] = 1
# בפריים הפלט (overscan 1.08 סביב המרכז) הכהן בשורות ~54–140, עמודות ~24–39; הבדיקות – בתוכו: 66:128, 28:37
F0, r0 = _run([], st)
F1, r1 = _run(['firelight'], st)
near = (F1 - F0)[:, 150:165, 100:125].mean(axis=(1, 2, 3)); far = (F1 - F0)[:, 146:156, 232:244].mean(axis=(1, 2, 3))   # אותו גרעין – ההפרש הוא האור
check('שוט: הרצפה ליד האש מהבהבת (σ %.2f רמות) הרבה יותר מן האזור שבצל העמוד (σ %.2f)' % (near.std(), far.std()),
      near.std() > 1.0 and near.std() > 3 * far.std())
check('דוח: %d מקורות, שינוי מרבי %.3f, חשיפה ±%.3f (סף %.2f)' % (len(r1['firelight_sources']), r1['firelight_px_max'],
      r1['firelight_expo_max'], S.FIRELIGHT_EXPO_MAX),
      len(r1['firelight_sources']) == 2 and r1['firelight_px_max'] > 0.03 and r1['firelight_expo_max'] <= S.FIRELIGHT_EXPO_MAX)
ratio = (F1[:, 66:128, 28:37] + 1) / (F0[:, 66:128, 28:37] + 1)
lap = max(float(np.abs(cv2.Laplacian(rt.mean(axis=2), cv2.CV_32F)).mean()) for rt in ratio)
check('האזור המוגן (הכהן): מואר (שינוי %.3f) אבל רך – בלי קצוות חדשים (|∇²| של היחס %.4f, דוח %.5f ≤ %.4f), לא חודד (%.3f)' % (
      float(np.abs(ratio - 1).max()), lap, r1['firelight_protect_hf'], S.FIRELIGHT_PROTECT_HF, r1['sharpen_max_seen']),
      float(np.abs(ratio - 1).max()) > 0.01 and r1['firelight_protect_hf'] <= S.FIRELIGHT_PROTECT_HF and not r1['sharpen_bad'])
F2, _ = _run(['firelight'])                                                          # אותו שוט בלי הגנה
inside = float((F1 - F0)[:, 66:128, 28:37].mean(axis=(1, 2, 3)).std()); unprot = float((F2 - F0)[:, 66:128, 28:37].mean(axis=(1, 2, 3)).std())
check('על הכהן המוגן – חצי עוצמה ממה שהיה מקבל בלי הגנה (σ %.2f מול %.2f רמות)' % (inside, unprot), 0 < inside < 0.8 * unprot)
check('אין דם: אדום רווי חדש %.5f (סף %.3f)' % (r1['red_max_seen'], S.RED_MAX), not r1['red_bad'] and r1['red_max_seen'] <= S.RED_MAX)
# 9. הגוון: האור חם (R > G > B בשינוי), ואינו אדום רווי
dd = (F1 - F0)[:, 150:165, 100:125].reshape(-1, 3); pos = dd[dd.sum(axis=1) > 3]
check('הגוון חם: שינוי R %.2f > G %.2f > B %.2f' % tuple(np.abs(pos).mean(axis=0)[::-1]) if len(pos) else 'הגוון חם',
      len(pos) > 0 and np.abs(pos[:, 2]).mean() > np.abs(pos[:, 1]).mean() > np.abs(pos[:, 0]).mean())
# 10. עם מנורה של 7 נרות קפואה – לא נגרע ולא נוסף נר
men = img.copy(); men[150:, :] = (0.10, 0.10, 0.11); fbox = (300, 100, 380, 130)
for k in range(7):
    cv2.circle(men, (305 + k * 11, 115), 2, (0.6, 0.9, 1.0), -1)
stm = np.zeros((H, W), np.float32); stm[100:130, 300:380] = 1
r7 = {}
list(S.render_shot(men, disp, None, 'dolly_in', ['firelight'], dur=1.0, fps=8, amp=0.0, layers_n=2, subframes=1, static=stm,
                   flames=7, flame_box=fbox, report=r7))
check('מנורה: 7 נרות בכל פריים גם עם אור האש (חריגים %s, במקור %s)' % (r7['flames_bad'][:3], r7.get('flames_source')),
      r7.get('flames_source') == 7 and not r7['flames_bad'])

# 11. CLI: עובר עם דוח; עוצמה מוגזמת (--firelight_amp 3) → FAIL אוטומטי (.FAIL.mp4, rc≠0)
tmp = tempfile.mkdtemp(prefix='firelight_test_')
ip = os.path.join(tmp, 'scene.png'); cv2.imwrite(ip, (img * 255).astype(np.uint8))
dp = os.path.join(tmp, 'd.png'); cv2.imwrite(dp, (disp * 255).astype(np.uint8))
tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'still_to_motion.py')
def cli(extra, out):
    return subprocess.run([sys.executable, '-X', 'utf8', '-I', tool, '--img', ip, '--depth', dp, '--fx', 'fire,firelight,embers', '--dur', '0.8',
                           '--fps', '10', '--w', '480', '--h', '270', '--out', out, '--report', out[:-4] + '.json'] + extra,
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
okp = os.path.join(tmp, 'ok.mp4'); rc = cli([], okp)
rj = json.load(open(okp[:-4] + '.json', encoding='utf-8')) if os.path.exists(okp[:-4] + '.json') else {}
check('CLI --fx fire,firelight,embers: עובר (rc=%d), דוח עם מקורות ובלי fails' % rc.returncode,
      rc.returncode == 0 and os.path.exists(okp) and 'אור אש' in rc.stdout and rj.get('firelight_sources') and not rj.get('fails'))
bp = os.path.join(tmp, 'bad.mp4'); rcb = cli(['--firelight_expo_max', '0.001'], bp)
check('CLI --firelight_expo_max 0.001: FAIL אוטומטי (rc=%d, %s)' % (rcb.returncode, 'FAIL.mp4' if os.path.exists(bp[:-4] + '.FAIL.mp4') else '-'),
      rcb.returncode != 0 and os.path.exists(bp[:-4] + '.FAIL.mp4') and not os.path.exists(bp) and 'אור האש' in rcb.stderr)

# 12. השתקפות האש ברצפה אינה מקור נוסף; חדר שכולו מואר – העוצמה מוקטנת אוטומטית מתחת לסף
refl = img.copy(); refl[200:210, 140:162] = refl[160:170, 140:162]                  # "השתקפות" מתחת למערכה
sr = S.firelight_sources(S.fire_mask(refl), refl, disp)
check('השתקפות מתחת לאש – לא מקור (%d מקורות, x=%s)' % (len(sr), [round(s_['x']) for s_ in sr]), len(sr) == 2)
flat = np.full((H, W), 0.45, np.float32); mf = S.firelight_maps(flat, src[:1], fm)
a2, p2 = S.firelight_autolimit(img, mf, 0.5)
a3, p3 = S.firelight_autolimit(img, mf, 0.5 * a2)
check('הגבלה אוטומטית: חדר מואר כולו – עוצמה 0.5 → %.3f (צפי %.3f > %.3f); עוצמה נמוכה נשארת' % (a2, p2, 0.7 * S.FIRELIGHT_EXPO_MAX),
      a2 < 0.5 and p2 > 0.7 * S.FIRELIGHT_EXPO_MAX and abs(a3 - 0.5 * a2) < 1e-12)

print('%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
