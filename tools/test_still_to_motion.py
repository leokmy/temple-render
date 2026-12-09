#!/usr/bin/env python3
# test_still_to_motion.py – בדיקות למנוע "תמונה חיה" (T-459, הממציא, לילה כא). רץ על תמונות סינתטיות בלבד (בלי GPT ובלי מודל).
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

print('%d/%d עברו' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
