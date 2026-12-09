# -*- coding: utf-8 -*-
"""בדיקות ל-tools/patch_fill.py (T-582): מילוי בהעתקת מרקם מול inpaint של OpenCV. תמונות סינתטיות בלבד (אין תמונות GPT
במאגר). הרצה: python3 -I tools/test_patch_fill.py"""
import os, sys
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_fill as P

ok_n = bad_n = 0


def check(name, cond, extra=''):
    global ok_n, bad_n
    if cond: ok_n += 1
    else: bad_n += 1
    print(('PASS ' if cond else 'FAIL ') + name + (('  ' + extra) if extra else ''))


def bricks(h=180, w=240, seed=1):
    rng = np.random.default_rng(seed)
    img = np.empty((h, w, 3), np.float32); img[:] = (0.32, 0.38, 0.46)     # אבן חמה (BGR), לא "פשתן"

    for y in range(0, h, 16):
        off = 12 if (y // 16) % 2 else 0
        img[y:y + 2, :] = 0.22
        for x in range(-off, w, 32): img[y:y + 16, max(0, x):max(0, x) + 2] = 0.22
    img += rng.normal(0, 0.035, img.shape).astype(np.float32)
    return np.clip(img, 0, 1)


# 1. מרקם לבנים: טלאים עוברים את סף המרקם, TELEA נכשל בו (המדד מבדיל בין מילוי אמיתי לכתם מרוח)
img = bricks()
hole = np.zeros(img.shape[:2], bool); hole[60:120, 90:150] = True
f = P.patch_fill(img, hole, seed=0)
m = P.fill_metrics(img, f, hole); mt = P.fill_metrics(img, P.telea(img, hole), hole)
check('לבנים: tex_diff ≤ 0.15 בטלאים', m['tex_diff'] <= P.TEX_MAX, str(m['tex_diff']))
check('לבנים: TELEA נכשל במרקם (> 0.15)', mt['tex_diff'] > P.TEX_MAX, str(mt['tex_diff']))
check('לבנים: בהירות החור כסביבה (≤ 0.08)', m['lum_diff'] <= P.LUM_MAX, str(m['lum_diff']))
check('מחוץ לחור – אף פיקסל לא השתנה', m['outside_max'] == 0.0)
# תפרי הטיח נמשכים: שבר הפיקסלים הכהים בחור דומה לשברם בסביבה
dark_in = float((f[hole].mean(1) < 0.35).mean()); dark_all = float((img[~hole].mean(1) < 0.35).mean())
check('לבנים: תפרים בתוך החור (שבר כהה ±40%)', abs(dark_in - dark_all) <= 0.4 * dark_all, '%.3f/%.3f' % (dark_in, dark_all))

# 2. הסרת "כהן" – גוף לבן על רצפת אבן: לא נשאר לבן בחור, והשופט מעביר
img2 = bricks(seed=3)
fig = np.zeros(img2.shape[:2], np.uint8)
cv2.ellipse(fig, (120, 95), (12, 34), 0, 0, 360, 1, -1); cv2.circle(fig, (120, 56), 7, 1, -1)
img2[fig > 0] = (0.88, 0.9, 0.9)
box = (85 / 240, 40 / 180, 155 / 240, 140 / 180)
filled, hole2, rep = P.remove(img2, boxes=[box], seed=0)
check('הסרת דמות: לא נשאר פשתן לבן (white_in ≤ 1%)', rep['metrics']['white_in'] <= 0.01, str(rep['metrics']['white_in']))
check('הסרת דמות: PASS בשופט', rep['ok'], '; '.join(rep['fails']))
check('הסרת דמות: TELEA נכשל באותה תיבה', bool(rep['telea_fails']), '; '.join(rep['telea_fails']))

# 3. mode figure – המסכה תופסת את הגוף הלבן ואינה תופסת את כל התיבה
fm = P.figure_mask(img2, P.boxes_mask(img2.shape, [box]))
cover = float(fm[fig > 0].mean()); frac = float(fm.sum()) / float(P.boxes_mask(img2.shape, [box]).sum())
check('figure: הגוף מכוסה ≥ 95%', cover >= 0.95, '%.3f' % cover)
check('figure: המסכה קטנה מן התיבה', frac < 0.95, '%.3f' % frac)

# 4. קו מבנה (split): שני משטחים – "כבש" בהיר ו"קיר" כהה מחולקים באלכסון; בלי split הגבול נשבר, עם split נשאר ישר
h, w = 180, 240
yy, xx = np.mgrid[:h, :w]
line = (0.2, 0.0, 0.9, 1.0)
A = P.side_mask((h, w), line)
img3 = bricks(seed=5) * 0.7
rng = np.random.default_rng(9)
ramp = np.clip(0.62 + rng.normal(0, 0.03, (h, w, 3)).astype(np.float32) + 0.06 * ((yy // 10) % 2)[..., None], 0, 1)
img3 = np.where(A[..., None], ramp, img3).astype(np.float32)
hole3 = np.zeros((h, w), bool); hole3[60:120, 110:170] = True
fs, _ = P.split_fill(img3, hole3, line, seed=0)
ref_side = A[hole3]
err = float(np.abs(fs[hole3].mean(1) - img3[hole3].mean(1)).mean())
side_ok = float(((fs[hole3].mean(1) > 0.45) == ref_side).mean())
check('split: כל צד של הקו מקבל את המשטח שלו (≥ 97% מהפיקסלים)', side_ok >= 0.97, '%.3f' % side_ok)
check('split: שגיאת בהירות ממוצעת מול האמת ≤ 0.06', err <= 0.06, '%.3f' % err)

# 5. כמה חורים רחוקים – כל אחד בחיתוך משלו (קבוצות), ואף אחד אינו נשאר ריק
img4 = bricks(h=160, w=320, seed=7)
hole4 = np.zeros(img4.shape[:2], bool); hole4[40:70, 30:60] = True; hole4[90:130, 240:280] = True
f4, info4 = P.patch_fill(img4, hole4, seed=0, return_info=True)
check('שני חורים רחוקים → שתי קבוצות', info4.get('groups') == 2, str(info4))
m4 = P.fill_metrics(img4, f4, hole4)
check('שני חורים: PASS בשופט', not P.judge(m4), '; '.join(P.judge(m4)))

# 6. מיזוג פואסון: הסביבה מוארת בשיפוע (זוהר) – המילוי ממשיך את השיפוע, השפה רציפה
img5 = bricks(seed=11) * np.linspace(0.6, 1.4, 240, dtype=np.float32)[None, :, None]
img5 = np.clip(img5, 0, 1)
hole5 = np.zeros(img5.shape[:2], bool); hole5[70:110, 150:200] = True
raw = P.patch_fill(img5, hole5, seed=0)
pb = P.lum_match(img5, raw, hole5)
edge = cv2.dilate(hole5.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~hole5
inner_edge = hole5 & ~cv2.erode(hole5.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
jump = abs(float(cv2.blur(pb, (5, 5))[inner_edge].mean()) - float(cv2.blur(img5, (5, 5))[edge].mean()))
check('פואסון: אין קפיצת בהירות בשפת החור (≤ 0.03)', jump <= 0.03, '%.4f' % jump)
check('פואסון: מחוץ לחור ללא שינוי', float(np.abs(pb - img5)[~hole5].max()) == 0.0)

# 7. השופט תופס חור כהה ("מלבן") ומרוח
dark = img.copy(); dark[hole] *= 0.5
check('שופט: חור כהה → FAIL', any('lum_diff' in x for x in P.judge(P.fill_metrics(img, dark, hole))))
smear = img.copy(); smear[hole] = img[~hole].mean(0)
check('שופט: כתם אחיד → FAIL מרקם', any('tex_diff' in x for x in P.judge(P.fill_metrics(img, smear, hole))))

# 8. דטרמיניזם: אותו seed – אותה תוצאה
f_again = P.patch_fill(img, hole, seed=0)
check('אותו seed → אותה תוצאה', float(np.abs(f_again - f).max()) == 0.0)

print('\n%d/%d' % (ok_n, ok_n + bad_n))
sys.exit(1 if bad_n else 0)
