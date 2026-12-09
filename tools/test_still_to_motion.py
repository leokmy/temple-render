#!/usr/bin/env python3
# test_still_to_motion.py – בדיקות למנוע "תמונה חיה" (T-459, הממציא, לילה כא; T-462 מנורה, T-464 אין דם, T-465 עדשה ואוויר – לילה כב). רץ על תמונות סינתטיות בלבד (בלי GPT ובלי מודל).
# שימוש: python3 -I tools/test_still_to_motion.py
import os, sys, tempfile, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))

W, H = 320, 180
# סצנה סינתטית: שמיים כחולים למעלה, רצפה, עמוד קרוב במרכז, ולהבה כתומה
img = np.zeros((H, W, 3), np.float32)
img[:70] = (0.45, 0.25, 0.10)                       # BGR – שמיים כחולים-כהים
img[70:] = (0.35, 0.40, 0.45)
img[:, 140:180] = (0.75, 0.75, 0.70)                # עמוד
cv2.circle(img, (60, 120), 8, (0.15, 0.55, 1.0), -1)   # להבה (BGR כתום)
disp = np.full((H, W), 0.2, np.float32); disp[:, 140:180] = 0.9; disp[:70, :140] = 0.0; disp[:70, 180:] = 0.0

# 1. בלי תנועה – ההרכבה מחזירה את התמונה (מלבד ה-overscan הקבוע של 1.08)
L = S.build_layers(img, disp, 4)
wp = S.Warper(W, H, base_zoom=1.0)
out = wp.composite(L, (0, 0, 0, 0))
check('הרכבת שכבות בלי תנועה = התמונה המקורית (שגיאה ממוצעת < 0.01)', np.abs(out - img).mean() < 0.01)

# 2. פרלקסה: בהסטה, העמוד הקרוב זז יותר מן הרקע הרחוק
mx_near, _ = wp.maps(np.full((H, W), 0.9, np.float32), (30, 0, 0, 0))
mx_far, _ = wp.maps(np.full((H, W), 0.1, np.float32), (30, 0, 0, 0))
dn = np.abs(mx_near - wp.X).mean(); df = np.abs(mx_far - wp.X).mean()
check('פרלקסה: הקרוב זז פי ~9 מן הרחוק (%.1f מול %.1f פיקסלים)' % (dn, df), dn > 8 * df and abs(dn - 27) < 0.5)

# 3. דחיפה: הקרוב גדל יותר
_, my_n = wp.maps(np.full((H, W), 1.0, np.float32), (0, 0, 0.1, 0))
_, my_f = wp.maps(np.full((H, W), 0.0, np.float32), (0, 0, 0.1, 0))
check('דחיפה: הקרוב מוגדל, הרחוק לא', abs(my_f[0, 0] - 0) < 1e-3 and my_n[0, 0] > 5)

# 4. inpainting: בשכבה הרחוקה, מקום העמוד מולא בצבע הרקע ולא בצבע העמוד
far_col = L[0][0]
check('inpaint: מאחורי העמוד – צבע הרקע (לא לבן העמוד)', far_col[120, 160].mean() < 0.55)

# 5. מסכת אש תופסת את הלהבה ולא את השמיים/העמוד
fm = S.fire_mask(img)
check('מסכת אש: הלהבה כן, העמוד והשמיים לא', fm[120, 60] > 0.5 and fm[120, 160] < 0.05 and fm[20, 20] < 0.05)

# 6. עומק היוריסטי: השמיים רחוקים, הקרקע התחתונה קרובה
dh = S.depth_heuristic(img)
check('עומק היוריסטי: למטה קרוב יותר מלמעלה', dh[170, 20] > dh[100, 20] > dh[10, 20])

# 7. עומק מ-.npy של blender_depth (Z) → disparity: קרוב = גבוה; NaN (שמיים) = רחוק
tmp = tempfile.mkdtemp(prefix='s2m_test_')
z = np.full((9, 16), 20.0, np.float32); z[:, 8:] = 5.0; z[0, 0] = np.nan
np.save(os.path.join(tmp, 'z.npy'), z)
d = S.depth_from_file(os.path.join(tmp, 'z.npy'), (90, 160))
check('Z→disparity: Z=5 קרוב יותר מ-Z=20, והחטאה הכי רחוקה', d[45, 150] > d[45, 10] >= d[0, 0])

# 8. קרני אור: מקור באמצע – הכי חזק סביב המקור
src = np.zeros((H, W), np.float32); src[85:95, 155:165] = 1
rr = S.radial_rays(src, 160, 90)
check('קרני אור: חזקות ליד המקור וחלשות בפינה', rr[90, 160] > 5 * rr[5, 5] and rr.max() <= 0.61)

# 9. שוט מלא קצר: מספר פריימים, גודל, בלי NaN, ויש תנועה בין פריים ראשון לאחרון
fr = list(S.render_shot(img, disp, None, 'truck_left', ['fire', 'embers', 'rays', 'smoke', 'dust', 'shake'], dur=0.8, fps=10, layers_n=3))
check('שוט: 8 פריימים בגודל %dx%d' % (W, H), len(fr) == 8 and fr[0].shape == (H, W, 3) and fr[0].dtype == np.uint8)
check('שוט: יש תנועה (הפרש ממוצע > 1)', np.abs(fr[0].astype(float) - fr[-1].astype(float)).mean() > 1)

# 10. הבהוב אש מקומי: אזור הלהבה משתנה בין פריימים יותר מן השמיים
r = np.array([f[110:130, 50:70].astype(float).mean() for f in fr]); s_ = np.array([f[5:25, 250:300].astype(float).mean() for f in fr])
check('הבהוב מקומי: האש משתנה יותר מן השמיים (%.2f מול %.2f)' % (r.std(), s_.std()), r.std() > s_.std())

# 11. כתיבת וידאו דרך ffmpeg (-nostdin) – קובץ תקין
outp = os.path.join(tmp, 't.mp4')
n = S.write_video(iter(fr), outp, W, H, 10)
check('כתיבת mp4: %d פריימים, קובץ קיים' % n, n == 8 and os.path.getsize(outp) > 1000)

# ---------------- T-462: מנורה – 7 נרות, אזור קפוא
def menorah_img(n_lit=7, dim=None, W2=480, H2=270):
    m = np.full((H2, W2, 3), (0.06, 0.14, 0.22), np.float32)          # קיר חום-כהה (BGR)
    xs = [180 + 20 * i for i in range(7)]                                # 3+1+3, הקנה האמצעי ב-x=240
    cv2.line(m, (240, 95), (240, 200), (0.25, 0.55, 0.75), 3)
    for i, x in enumerate(xs):
        if x != 240: cv2.ellipse(m, (240, 95), (abs(x - 240), 70), 0, 0, 180, (0.25, 0.55, 0.75), 3)
        cv2.rectangle(m, (x - 4, 82), (x + 4, 96), (0.30, 0.62, 0.80), -1)          # הבזך/הנר (זהב)
        if i < n_lit:
            v = 1.0 if dim != i else 0.55
            cv2.ellipse(m, (x, 74), (3, 6), 0, 0, 360, (0.80 * v, 0.97 * v, 1.0 * v), -1)   # להבה לבנה-חמה
    return m, (165, 55, 315, 210)

mi, box = menorah_img()
check('T-462 ספירה: 7 נרות בשורה = 7', S.count_lamps(mi, box) == 7)
check('T-462 ספירה: נר אחד עמום (הבהוב "כיבה" אותו) = 6', S.count_lamps(menorah_img(dim=3)[0], box) == 6)
check('T-462 ספירה: 6 נרות דולקים = 6', S.count_lamps(menorah_img(6)[0], box) == 6)
db = S.detect_menorah(mi)
check('T-462 איתור אוטומטי: התיבה מכילה את שבעת הנרות %s' % (db,), db is not None and db[0] <= 178 and db[2] >= 302 and db[1] <= 70)
check('T-462 איתור: אין מנורה בסצנה הרגילה', S.detect_menorah(img) is None)
# קריאת מסכה באותו חיתוך 16:9 כמו התמונה
mk = np.zeros((300, 400), np.uint8); mk[100:200, 150:250] = 255; mp = os.path.join(tmp, 'm.png'); cv2.imwrite(mp, mk)
sm = S.load_static_mask(mp, 160, 90)
check('T-462 --mask_static: חיתוך 16:9 ושינוי גודל (מרכז לבן, פינה שחורה)', sm.shape == (90, 160) and sm[45, 80] > 0.9 and sm[2, 2] < 0.05)
# rigidify: עומק אחיד בתוך האזור
dd = np.tile(np.linspace(0, 1, 160, dtype=np.float32), (90, 1)); st = np.zeros((90, 160), np.float32); st[30:60, 40:120] = 1
rd = S.rigidify(dd, st)
check('T-462 rigidify: המנורה זזה כגוף אחד (טווח עומק בפנים < 0.01)', np.ptp(rd[35:55, 50:110]) < 0.01 and abs(rd[45, 5] - dd[45, 5]) < 1e-6)
# שוט מלא עם הבהוב חזק, גצים וקרניים: המנורה מוגנת – 7 נרות בכל פריים
disp_m = np.full(mi.shape[:2], 0.3, np.float32); disp_m[50:210, 160:320] = 0.7
statm = S.menorah_mask(mi, disp_m, S.detect_menorah(mi))
rp = {}
fr_p = list(S.render_shot(mi, disp_m, None, 'truck_left', ['fire', 'embers', 'rays', 'dust'], dur=0.8, fps=10, layers_n=3,
                          static=statm, flames=7, report=rp))
check('T-462 שוט מוגן: 7 נרות בכל 8 הפריימים (חריגים %s)' % rp['flames_bad'], rp['frames'] == 8 and not rp['flames_bad'] and rp['flames_source'] == 7)
check('T-462 בלי מקור תקין (6 נרות) – FAIL כבר במקור', (lambda r: (list(S.render_shot(menorah_img(6)[0], disp_m, None, 'dolly_in', [], dur=0.2, fps=10, layers_n=2, flames=7, flame_box=box, report=r)), r)[1])({})['flames_bad'][0] == (-1, 6))
# ---------------- T-464: אין דם
check('T-464 אדום רווי: אדום-דם כן, כתום-אש לא', S.red_mask(np.array([[[0.05, 0.03, 0.6]]], np.float32))[0, 0] and not S.red_mask(np.array([[[0.1, 0.55, 1.0]]], np.float32))[0, 0])
alt = img.copy(); cv2.circle(alt, (230, 140), 18, (0.1, 0.5, 1.0), -1)           # אש המזבח – כתום
rr0 = {}
list(S.render_shot(alt, disp, None, 'crane_up', ['fire', 'embers', 'rays', 'smoke'], dur=0.6, fps=10, layers_n=3, report=rr0))
check('T-464 אפקטי אש על המזבח לא מוסיפים אדום רווי (מרבי %.4f%%)' % (rr0['red_max_seen'] * 100), not rr0['red_bad'])
import film_lens
_orig = film_lens.apply
def _bloody(col, *a, **k):
    col = col.copy(); cv2.circle(col, (100, 120), 14, (0.04, 0.02, 0.55), -1); return col
film_lens.apply = _bloody
rr1 = {}
list(S.render_shot(alt, disp, None, 'dolly_in', ['fire'], dur=0.3, fps=10, layers_n=2, report=rr1, lens={'on': set()}))
film_lens.apply = _orig
check('T-464 אפקט שמוסיף כתם אדום – נתפס בכל פריים (%d/3)' % len(rr1['red_bad']), len(rr1['red_bad']) == 3)
rc = subprocess.run([sys.executable, '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'still_to_motion.py'), '--img', os.path.join(tmp, 'menorah.png'),
                     '--depth', 'heuristic', '--fx', 'fire,dust', '--dur', '0.4', '--fps', '10', '--w', '480', '--h', '270',
                     '--protect', 'menorah', '--lens', 'all', '--out', os.path.join(tmp, 'mn.mp4'), '--report', os.path.join(tmp, 'mn.json')]
                    if cv2.imwrite(os.path.join(tmp, 'menorah.png'), (mi * 255).astype(np.uint8)) else [], capture_output=True, text=True)
check('CLI --protect menorah --lens all: עובר, 7 נרות, דוח נכתב (rc=%d)' % rc.returncode, rc.returncode == 0 and os.path.exists(os.path.join(tmp, 'mn.json')) and 'נדרש 7, במקור 7, פריימים חריגים 0' in rc.stdout)
# ---------------- T-465: עדשה ואוויר
dl = np.tile(np.linspace(0, 1, W, dtype=np.float32), (H, 1))
tex = np.random.RandomState(3).rand(H, W, 3).astype(np.float32)
o = film_lens.parse('focus', '1.0,1.0')
fo = film_lens.apply(tex, dl, 0.0, 1.0, o)
sharp = lambda a: float(np.abs(np.diff(a, axis=1)).mean())
check('T-465 מיקוד: הקרוב (בפוקוס) חד, הרחוק מטושטש', sharp(fo[:, -40:]) > 3 * sharp(fo[:, :40]))
ho = film_lens.haze(np.zeros((H, W, 3), np.float32) + 0.2, dl, 0.0, 0.4, 1)
check('T-465 ערפל אווירי: הרחוק מקבל יותר אוויר מן הקרוב', abs(ho[:, :20].mean() - 0.2) > 3 * abs(ho[:, -20:].mean() - 0.2))
kp = np.zeros((H, W), np.float32); kp[:, :60] = 1
fk = film_lens.focus(tex, dl, 1.0, 0.0075, keep=kp)
check('T-465 האזור המוגן נשאר חד גם כשהמיקוד רחוק ממנו', sharp(fk[:, 10:50]) > 0.8 * sharp(tex[:, 10:50]))
bl = film_lens.bloom(np.dstack([np.zeros((H, W))] * 3).astype(np.float32) + np.pad(np.ones((10, 10, 3), np.float32), ((85, 85), (155, 155), (0, 0))), 0.3)
check('T-465 הילה חמה ולא אדומה (אין דם)', bl[90, 175, 2] > bl[90, 175, 0] > 0 and not S.red_mask(np.clip(bl, 0, 1)).any())

print('%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
