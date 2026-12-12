#!/usr/bin/env python3
# test_still_to_motion.py – בדיקות (+ T-489 heat, T-487 rain, T-485 pillar – לילה כד) למנוע "תמונה חיה" (T-459, הממציא, לילה כא; T-462 מנורה, T-464 אין דם, T-470 עדשה ואוויר – לילה כב). רץ על תמונות סינתטיות בלבד (בלי GPT ובלי מודל).
# שימוש: python3 -I tools/test_still_to_motion.py
# T-1170 (הממציא, תחנה 4): תהליך בן עם פלט עברי – '-X utf8' ו-encoding='utf-8', כדי שהבדיקה תרוץ גם ב-Windows; תוכן הבדיקות לא שונה.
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
rc = subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'still_to_motion.py'), '--img', os.path.join(tmp, 'menorah.png'),
                     '--depth', 'heuristic', '--fx', 'fire,dust', '--dur', '0.4', '--fps', '10', '--w', '480', '--h', '270',
                     '--protect', 'menorah', '--lens', 'all', '--out', os.path.join(tmp, 'mn.mp4'), '--report', os.path.join(tmp, 'mn.json')]
                    if cv2.imwrite(os.path.join(tmp, 'menorah.png'), (mi * 255).astype(np.uint8)) else [], capture_output=True, text=True, encoding='utf-8', errors='replace')
check('CLI --protect menorah --lens all: עובר, 7 נרות, דוח נכתב (rc=%d)' % rc.returncode, rc.returncode == 0 and os.path.exists(os.path.join(tmp, 'mn.json')) and 'נדרש 7, במקור 7, פריימים חריגים 0' in rc.stdout)
# ---------------- T-470: עדשה ואוויר
dl = np.tile(np.linspace(0, 1, W, dtype=np.float32), (H, 1))
tex = np.random.RandomState(3).rand(H, W, 3).astype(np.float32)
o = film_lens.parse('focus', '1.0,1.0')
fo = film_lens.apply(tex, dl, 0.0, 1.0, o)
sharp = lambda a: float(np.abs(np.diff(a, axis=1)).mean())
check('T-470 מיקוד: הקרוב (בפוקוס) חד, הרחוק מטושטש', sharp(fo[:, -40:]) > 3 * sharp(fo[:, :40]))
ho = film_lens.haze(np.zeros((H, W, 3), np.float32) + 0.2, dl, 0.0, 0.4, 1)
check('T-470 ערפל אווירי: הרחוק מקבל יותר אוויר מן הקרוב', abs(ho[:, :20].mean() - 0.2) > 3 * abs(ho[:, -20:].mean() - 0.2))
kp = np.zeros((H, W), np.float32); kp[:, :60] = 1
fk = film_lens.focus(tex, dl, 1.0, 0.0075, keep=kp)
check('T-470 האזור המוגן נשאר חד גם כשהמיקוד רחוק ממנו', sharp(fk[:, 10:50]) > 0.8 * sharp(tex[:, 10:50]))
bl = film_lens.bloom(np.dstack([np.zeros((H, W))] * 3).astype(np.float32) + np.pad(np.ones((10, 10, 3), np.float32), ((85, 85), (155, 155), (0, 0))), 0.3)
check('T-470 הילה חמה ולא אדומה (אין דם)', bl[90, 175, 2] > bl[90, 175, 0] > 0 and not S.red_mask(np.clip(bl, 0, 1)).any())

# ---------------- T-471 (לילה כג): כתם אור חם על קיר איננו אש
Wb, Hb = 640, 360
wall = np.full((Hb, Wb, 3), (0.10, 0.30, 0.55), np.float32)                     # קיר חום-חם
Yg, Xg = np.mgrid[0:Hb, 0:Wb].astype(np.float32)
spot = np.exp(-(((Xg - 200) / 110) ** 2 + ((Yg - 120) / 70) ** 2))[..., None]   # כתם אור רך וגדול (כמו TF_15)
wall = np.clip(wall + spot * np.array([0.30, 0.62, 0.55], np.float32), 0, 1)
cv2.ellipse(wall, (480, 250), (7, 14), 0, 0, 360, (0.25, 0.70, 1.0), -1)       # להבה קטנה
fmw = S.fire_mask(wall)
check('T-471 כתם אור חם וגדול על הקיר – לא אש (%.1f%% מן הכתם)' % (100 * (fmw[60:180, 120:280] > 0.5).mean()), (fmw[60:180, 120:280] > 0.5).mean() < 0.01)
check('T-471 הלהבה הקטנה עדיין אש', fmw[250, 480] > 0.5)
big_fire = np.full((Hb, Wb, 3), (0.12, 0.14, 0.18), np.float32)
rs_ = np.random.RandomState(5)
for _ in range(260):                                                              # אש גדולה עם מרקם (לשונות להבה)
    x_, y_ = 220 + rs_.randint(0, 200), 140 + rs_.randint(0, 90)
    cv2.ellipse(big_fire, (x_, y_), (3 + rs_.randint(0, 5), 8 + rs_.randint(0, 14)), 0, 0, 360, (0.2, 0.55 + 0.4 * rs_.rand(), 1.0), -1)
check('T-471 אש גדולה עם מרקם נשארת אש (%.0f%%)' % (100 * (S.fire_mask(big_fire)[150:220, 230:410] > 0.5).mean()), (S.fire_mask(big_fire)[150:220, 230:410] > 0.5).mean() > 0.4)

# ---------------- T-474: כהנים מוגנים
def kohanim_scene():
    sc = np.full((Hb, Wb, 3), (0.12, 0.28, 0.42), np.float32)                     # קיר/רצפה חמים
    sc[230:] = (0.18, 0.32, 0.42)
    cv2.rectangle(sc, (0, 300), (Wb, 306), (0.80, 0.82, 0.84), -1)              # מדרגה לבנה אופקית – לא כהן
    boxes = []
    for x in (200, 420):                                                           # שני כהנים בפשתן לבן, מגבם
        cv2.rectangle(sc, (x - 11, 150), (x + 11, 262), (0.80, 0.84, 0.86), -1)   # כתונת
        cv2.ellipse(sc, (x, 142), (8, 9), 0, 0, 360, (0.82, 0.86, 0.88), -1)      # מגבעת
        cv2.rectangle(sc, (x - 11, 195), (x + 11, 200), (0.55, 0.25, 0.35), -1)   # אבנט (הצבע לא משנה למסכה)
        boxes.append((x - 11, 133, x + 12, 263))
    tex_ = np.random.RandomState(9).rand(Hb, Wb, 1).astype(np.float32) * 0.04
    return np.clip(sc + tex_, 0, 1), boxes

ks, kb_true = kohanim_scene()
kb = S.detect_kohanim(ks)
hit = lambda tb: any(b[0] <= tb[0] + 6 and b[2] >= tb[2] - 6 and b[1] <= tb[1] + 15 and b[3] >= tb[3] - 10 for b in kb)
check('T-474 איתור: שני הכהנים נמצאו (%s)' % [b[:4] for b in kb], len(kb) >= 2 and all(hit(t) for t in kb_true))
check('T-474 איתור: המדרגה הלבנה האופקית אינה כהן', not any(b[1] >= 290 and b[3] <= 310 for b in kb))
km = S.kohanim_mask(ks, [b[:4] for b in kb])
check('T-474 מסכה: כוללת גוף, ראש ואבנט; לא את הרקע', km[220, 200] > 0.5 and km[142, 420] > 0.5 and km[197, 200] > 0.5 and km[60, 320] < 0.05)
hb = S.head_boxes([b[:4] for b in kb])
soft = S.soften_heads(ks, [b[:4] for b in kb])
hm = np.zeros((Hb, Wb), np.float32)
for x0, y0, x1, y1 in hb: hm[y0:y1, x0:x1] = 1
check('T-474 ריכוך הראש: חדות אזור הראש ירדה, הגוף התחתון כמעט לא השתנה',
      S.hf_energy(soft, hm) < 0.8 * S.hf_energy(ks, hm) and np.abs(soft[230:260] - ks[230:260]).max() < 0.02)
disp_k = np.full((Hb, Wb), 0.3, np.float32); disp_k[230:] = 0.6
disp_k = disp_k + np.tile(np.linspace(0, 0.3, Wb, dtype=np.float32), (Hb, 1))     # עומק משתנה לרוחב – פרלקסה "תקרע" דמות לא מוגנת
rk = {}
frk = list(S.render_shot(soft, disp_k, None, 'truck_left', ['dust', 'shake'], dur=0.6, fps=10, layers_n=3, static=km, report=rk,
                         lens=film_lens.parse('all', None, disp_k)))
check('T-474 שוט עם עדשה מלאה: האזור המוגן לא חודד (יחס מרבי %.3f ≤ %.2f)' % (rk['sharpen_max_seen'], S.SHARPEN_MAX),
      rk['frames'] == 6 and not rk['sharpen_bad'])
film_lens.apply = lambda col, *a, **k: np.clip(col + 1.5 * (col - cv2.GaussianBlur(col, (0, 0), 2)), 0, 1.2)   # "עדשה" שמחדדת
rk2 = {}
list(S.render_shot(soft, disp_k, None, 'dolly_in', [], dur=0.3, fps=10, layers_n=2, static=km, report=rk2, lens={'on': set()}))
film_lens.apply = _orig
check('T-474 אפקט שמחדד את הדמויות – נתפס בכל פריים (%d/3)' % len(rk2['sharpen_bad']), len(rk2['sharpen_bad']) == 3)
d_rig = S.rigidify(disp_k, km)
ys_, xs_ = np.nonzero(km > 0.9)
check('T-474 כל כהן זז כגוף אחד (עומק אחיד בתוך הדמות)', max(np.ptp(d_rig[ys_[xs_ < 320], xs_[xs_ < 320]]), np.ptp(d_rig[ys_[xs_ > 320], xs_[xs_ > 320]])) < 0.01)

# ---------------- T-477: עמוד העשן – ישר, לא נוטה ברוח (אבות ה,ה)
acc_, axs_ = None, []
for f in range(30):
    a_, ax_ = S.smoke_column_alpha(Wb, Hb, (320, 250), (320, -90), f / 25, 1, width=12)
    acc_ = a_ if acc_ is None else acc_ + a_; axs_.append(ax_)
check('T-477 העמוד ישר: נטייה %.2f° < %.1f°' % (S.smoke_tilt(acc_, tuple(np.mean(axs_, 0))), S.SMOKE_TILT_MAX),
      S.smoke_tilt(acc_, tuple(np.mean(axs_, 0))) < S.SMOKE_TILT_MAX)
check('T-477 אין עשן מתחת לראש האש', float(acc_[260:].max()) == 0.0)
sheared = cv2.warpAffine(acc_, np.float32([[1, -0.12, 30], [0, 1, 0]]), (Wb, Hb))
check('T-477 עשן שנטה ברוח – נתפס (%.1f°)' % S.smoke_tilt(sheared, (320, 250, 320, -90)), S.smoke_tilt(sheared, (320, 250, 320, -90)) > S.SMOKE_TILT_MAX)
a0, _ = S.smoke_column_alpha(Wb, Hb, (320, 250), (320, -90), 0.0, 1, width=12)
a1, _ = S.smoke_column_alpha(Wb, Hb, (320, 250), (320, -90), 0.4, 1, width=12)
col_c = lambda a: float((a * np.arange(Wb)[None, :]).sum() / max(a.sum(), 1e-6))
check('T-477 המרקם עולה ואינו נסחף לצד (הזזת מרכז-כובד %.2f פיקסלים)' % abs(col_c(a1) - col_c(a0)), abs(col_c(a1) - col_c(a0)) < 1.0 and np.abs(a1 - a0).mean() > 1e-4)
rsc = {}
list(S.render_shot(big_fire, np.full((Hb, Wb), 0.4, np.float32), None, 'crane_up', ['fire', 'smoke_column'], dur=0.6, fps=10, layers_n=2, report=rsc))
check('T-477 בשוט: העמוד נוצר מעל האש, ישר (%.2f°), בלי אדום רווי' % rsc.get('smoke_tilt_max', -1),
      isinstance(rsc.get('smoke_column'), dict) and rsc['smoke_tilt_max'] < S.SMOKE_TILT_MAX and not rsc['red_bad'])
kp_ = os.path.join(tmp, 'koh.png'); cv2.imwrite(kp_, (ks * 255).astype(np.uint8))
rc2 = subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'still_to_motion.py'), '--img', kp_,
                      '--depth', 'heuristic', '--fx', 'dust', '--dur', '0.4', '--fps', '10', '--w', '640', '--h', '360',
                      '--protect', 'kohanim', '--lens', 'all', '--kohanim_png', os.path.join(tmp, 'kc.png'),
                      '--out', os.path.join(tmp, 'kh.mp4'), '--report', os.path.join(tmp, 'kh.json')], capture_output=True, text=True, encoding='utf-8', errors='replace')
import json as _json
kr = _json.load(open(os.path.join(tmp, 'kh.json'), encoding='utf-8')) if os.path.exists(os.path.join(tmp, 'kh.json')) else {}
check('CLI --protect kohanim --lens all: עובר, 2 כהנים בדוח, תמונת בקרה (rc=%d)' % rc2.returncode,
      rc2.returncode == 0 and len(kr.get('kohanim', [])) >= 2 and os.path.exists(os.path.join(tmp, 'kc.png')))

im_ap, st_ap, fl_ap, inf_ap = S.apply_protect(ks, disp_k, 'menorah,kohanim')
check('apply_protect: כהנים מוגנים, אין מנורה בסצנה (flames=None)', len(inf_ap['kohanim']) >= 2 and inf_ap['menorah'] is None and fl_ap is None and st_ap[220, 200] > 0.5)


# ---------------- T-489 (לילה כד): אוויר רועד מעל המערכה – 0 מתחת לאש ובאזור המוגן
alt_h = big_fire.copy()
cv2.rectangle(alt_h, (300, 290), (340, 345), (0.80, 0.84, 0.86), -1)               # "כהן" מתחת לאש (לא מוגן) – בדיקת 0 מתחת
cv2.rectangle(alt_h, (330, 40), (350, 110), (0.80, 0.84, 0.86), -1)                # "כהן" מעל האש – מוגן
fm_h = S.fire_mask(alt_h)
reg_h, yb_h = S.heat_region(fm_h)
check('T-489 אזור האוויר הרועד: מעל האש כן (%.2f), מתחת לתחתית האש בדיוק 0' % reg_h[100, 320],
      yb_h is not None and reg_h[100, 320] > 0.2 and float(reg_h[yb_h + 1:].max()) == 0.0)
small = np.full((Hb, Wb, 3), (0.12, 0.14, 0.18), np.float32); cv2.ellipse(small, (300, 200), (3, 6), 0, 0, 360, (0.25, 0.70, 1.0), -1)
check('T-489 נר/אבוקה קטנה – אין אוויר רועד', float(S.heat_region(S.fire_mask(small))[0].max()) == 0.0)
hs_ = S.HeatShimmer(Wb, Hb, 1.0, 1)
st_h = np.zeros((Hb, Wb), np.float32); st_h[40:110, 330:350] = 1
zone_h = S.protect_zone(st_h, hs_.A)
dxh, dyh = hs_.field(0.3, reg_h, zone_h)
mag_h = np.hypot(dxh, dyh)
check('T-489 שדה ההזזה: עדין (מרבי %.2f פ\' ≤ %.1f), 0 באזור המוגן המורחב, 0 מתחת לאש' % (mag_h.max(), 2 * hs_.A),
      0.3 < mag_h.max() <= 2 * hs_.A and float(mag_h[zone_h].max()) == 0.0 and float(mag_h[yb_h + 1:].max()) == 0.0)
dxh2, _ = hs_.field(0.3 + 4 / 25, reg_h, zone_h)
sh_ = [np.abs(dxh2[60:200, 200:440] - np.roll(dxh[60:200, 200:440], -k, axis=0)).mean() for k in range(0, 40)]
check('T-489 הרעש עולה (ההתאמה הטובה בהזזה כלפי מעלה של %d שורות)' % int(np.argmin(sh_)), 10 <= int(np.argmin(sh_)) <= 30)
def _run(fxs, stat=None, **kw):
    r = {}; fr = list(S.render_shot(alt_h, np.full((Hb, Wb), 0.4, np.float32), None, 'crane_up', fxs, dur=0.6, fps=10, layers_n=2,
                                    report=r, static=stat, **kw)); return fr, r
f0, r0 = _run(['fire'], st_h); f1, r1 = _run(['fire', 'heat'], st_h)
d_ = [np.abs(a.astype(int) - b.astype(int)) for a, b in zip(f0, f1)]
yb_run = max(int(np.nonzero(S.fire_mask(alt_h) > 0.5)[0].max()), 0)
check('T-489 בשוט: מעל האש התמונה רועדת (הפרש ממוצע %.2f), דוח: מתחת לאש %.3f, מוגן %.3f, %d/6 פריימים' % (
      np.mean([d[60:200, 230:420].mean() for d in d_]), r1['heat_below_fire_max'], r1['heat_protect_max'], r1['heat_frames']),
      np.mean([d[60:200, 230:420].mean() for d in d_]) > 0.3 and r1['heat_below_fire_max'] == 0 and r1['heat_protect_max'] == 0 and r1['heat_frames'] == 6)
check('T-489 מתחת לאש ובכהן המוגן – התמונה זהה לשוט בלי heat (≤ 1 רמה; מרבי %d / %d)' % (
      max(int(d[yb_run + 20:].max()) for d in d_), max(int(d[45:105, 335:345].max()) for d in d_)),
      max(int(d[yb_run + 20:].max()) for d in d_) <= 1 and max(int(d[45:105, 335:345].max()) for d in d_) <= 1 and not r1['red_bad'])
_, rsh = _run(['fire', 'smoke_column', 'heat'])
check('T-489 גם בתוך עמוד העשן, והעמוד עדיין ישר (%.2f°)' % rsh['smoke_tilt_max'], rsh['heat_px_max'] > 0.3 and rsh['smoke_tilt_max'] < S.SMOKE_TILT_MAX)
# ---------------- T-487: גשם שאינו מכבה (אבות ה,ה)
f2, r2 = _run(['fire', 'rain'], st_h)
check('T-487 גשם: האש לא נחלשה (%.3f ≥ %.2f), אין טיפות באזור המוגן (%.4f), %d טיפות' % (
      r2['rain_fire_ratio_min'], S.RAIN_FIRE_MIN, r2['rain_protect_max'], r2['rain_drops']),
      r2['rain_fire_ratio_min'] >= S.RAIN_FIRE_MIN and r2['rain_protect_max'] == 0 and r2['rain_drops'] > 200 and not r2['red_bad'])
d2 = [np.abs(a.astype(int) - b.astype(int)) for a, b in zip(f0, f2)]
check('T-487 הגשם נראה (הפרש ממוצע %.2f) ונע כלפי מטה' % np.mean([d.mean() for d in d2]), np.mean([d.mean() for d in d2]) > 0.2)
rn = S.Rain(Wb, Hb, 1); rn.d[:] = 0.2                                              # כל הטיפות רחוקות
dw_near = np.full((Hb, Wb), 0.2, np.float32); dw_near[:, :320] = 0.9               # חצי שמאלי – קיר קרוב
lr_ = rn.layer(0.2, 25, dw_near)
check('T-487 טיפה רחוקה מוסתרת מאחורי עצם קרוב (מאחורי הקיר %.3f, בפתוח %.1f)' % (lr_[:, :315].sum(), lr_[:, 325:].sum()),
      lr_[:, :315].sum() == 0 and lr_[:, 325:].sum() > 1)
# ---------------- T-485: pillar = כינוי ל-smoke_column (גרסה אחת עם בדיקת נטייה)
_, rpl = _run(['fire', 'pillar'])
check('T-485 pillar → smoke_column: עמוד נוצר, נבדקה נטייה (%.2f°), דוח pillar נשמר לתאימות' % rpl.get('smoke_tilt_max', -1),
      isinstance(rpl.get('smoke_column'), dict) and rpl['pillar'].get('alias') == 'smoke_column' and rpl['smoke_tilt_max'] < S.SMOKE_TILT_MAX)
hp_ = os.path.join(tmp, 'heat.png'); cv2.imwrite(hp_, (alt_h * 255).astype(np.uint8))
rc3 = subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'still_to_motion.py'), '--img', hp_,
                      '--depth', 'heuristic', '--fx', 'fire,smoke_column,heat,rain', '--dur', '0.4', '--fps', '10', '--w', '640', '--h', '360',
                      '--lens', 'all', '--out', os.path.join(tmp, 'ht.mp4'), '--report', os.path.join(tmp, 'ht.json')], capture_output=True, text=True, encoding='utf-8', errors='replace')
check('CLI --fx fire,smoke_column,heat,rain --lens all: עובר, דוח (rc=%d)' % rc3.returncode,
      rc3.returncode == 0 and 'אוויר רועד' in rc3.stdout and 'גשם' in rc3.stdout and os.path.exists(os.path.join(tmp, 'ht.json')))

print('%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
