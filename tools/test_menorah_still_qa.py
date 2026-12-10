#!/usr/bin/env python3
"""T-927 + T-926 (הממציא, לילה מג): menorah_still_qa – ספירת שבעת הנרות בתמונות GPT/Gemini (בלי מודל) ובקליפ החי.
מנורה סינתטית: שבעה גביעים מוזהבים על קנים, להבות לבנות-צהובות, רקע כהה חם. נבדק: 7 ראשים, דפוס דולקים, שניים סמוכים,
ראש שמיני, להבה צפה, ברק על גביע שאינו להבה, תמונה מדורגת (LUT), להבה חלשה, פרספקטיבה, אין מנורה, ובדיקת קליפ מול LitSchedule.
מקור: שמות כה,לז; רמב"ם בית הבחירה ג,ז; תמיד ג,ט; ו,א; רמב"ם תמידין ומוספין ג,יב–יג."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cv2
import menorah_still_qa as M

cases = []
def check(name, ok):
    cases.append(bool(ok)); print(('✓ ' if ok else '✗ ') + name)

W, H = 1280, 720
GOLD = (40, 150, 215)        # BGR – זהב חם (גוון ~21 ב-OpenCV)
rng = np.random.default_rng(7)


def menorah(lit='1111111', n=7, x0=420, sp=70, y=260, persp=0.0, glint=(), stray=None, weak=(), grade=False, bg_gold=False):
    im = np.zeros((H, W, 3), np.float32)
    im[:] = (20, 34, 52)
    if bg_gold: im[:, :] = (22, 70, 108)    # קיר מוזהב כהה (כמו K41b)
    im += rng.normal(0, 3, im.shape)
    xs = []; x = float(x0)
    for i in range(n):
        xs.append(x); x += sp * (1 + persp * (i - n / 2) / n)
    cx = xs[n // 2]
    for i, x in enumerate(xs):
        xi = int(x)
        cv2.ellipse(im, (xi, y + 10), (int(0.22 * sp), int(0.12 * sp)), 0, 0, 360, GOLD, -1)          # הגביע
        cv2.rectangle(im, (xi - 3, y + 10), (xi + 3, y + int(1.6 * sp)), GOLD, -1)                      # הקנה
        cv2.ellipse(im, (xi, y + int(0.9 * sp)), (5, 5), 0, 0, 360, GOLD, -1)                          # כפתור
    cv2.rectangle(im, (int(xs[0]), y + int(1.6 * sp)), (int(xs[-1]), y + int(1.6 * sp) + 6), GOLD, -1)
    cv2.rectangle(im, (int(cx) - 5, y + int(1.6 * sp)), (int(cx) + 5, y + int(4.5 * sp)), GOLD, -1)
    def flame(x, k=1.0):
        h, w = int(0.42 * sp * k), max(2, int(0.07 * sp * k))
        cv2.ellipse(im, (int(x), y - h // 2), (w + 3, h // 2 + 3), 0, 0, 360, (90, 190, 255), -1)       # הילה כתומה
        cv2.ellipse(im, (int(x), y - h // 2), (w, h // 2), 0, 0, 360, (225, 250, 255), -1)              # ליבה
    for i, x in enumerate(xs):
        if i < len(lit) and lit[i] == '1': flame(x, 0.55 if i in weak else 1.0)
    for i in glint: cv2.circle(im, (int(xs[i]) + 6, y + 12), 2, (250, 252, 255), -1)
    if stray is not None: flame(stray)
    im = np.clip(im, 0, 255)
    if grade: im = np.clip(im * np.array([0.80, 0.88, 0.92]), 0, 255)
    return im.astype(np.uint8)


r = M.check_img(menorah('1111111'))
check('7 דולקים – נמצאה, 7 ראשים, דפוס 1111111, בלי כשל', r['found'] and len(r['heads']) == 7 and r['pattern'] == '1111111' and not r['fail'])
check('expect all – עובר', not M.check_img(menorah('1111111'), 'all')['fail'])
r = M.check_img(menorah('0001100'), 'found2')
check('נכנס ומצא – שניים סמוכים (0001100), found2 עובר', r['pattern'] == '0001100' and not r['fail'])
check('0001100 מול expect all – נכשל', bool(M.check_img(menorah('0001100'), 'all')['fail']))
check('שניים לא סמוכים (0100100) מול found2 – נכשל', bool(M.check_img(menorah('0100100'), 'found2')['fail']))
check('דפוס מפורש 0000110 – עובר', not M.check_img(menorah('0000110'), '0000110')['fail'])
r = M.check_img(menorah('0101011'))
check('בלי ציפייה: דפוס אחר – אזהרה בלבד', not r['fail'] and any('לבודק' in w for w in r['warn']))
r = M.check_img(menorah('11111111', n=8, x0=380))
check('שמונה ראשי קנים סדירים – FAIL', any('שמיני' in f for f in r['fail']))
r = M.check_img(menorah('1111111', stray=420 + 3.5 * 70))
check('להבה צפה בין הקנים – FAIL', any('אינה על ראש קנה' in f for f in r['fail']))
r = M.check_img(menorah('0001100', glint=(0, 1, 5)))
check('ברק לבן קטן על גביע – אינו להבה', r['pattern'] == '0001100')
r = M.check_img(menorah('0001100', grade=True), 'found2')
check('תמונה מדורגת (LUT, ליבה ≈0.88) – הדפוס נשמר, סף יחסי', r['pattern'] == '0001100' and not r['fail'] and r['hot_v'] < 0.9)
r = M.check_img(menorah('0001100', weak=(4,)))
check('להבה חלשה ליד חזקה – דולקת, עם אזהרת "חלש"', r['pattern'] == '0001100' and any('חלש' in w for w in r['warn']))
r = M.check_img(menorah('1111111', persp=0.35, x0=380))
check('פרספקטיבה (מרווחים מתרחבים) – 7 ראשים, 1111111', r['found'] and r['pattern'] == '1111111' and not r['fail'])
r = M.check_img(menorah('1111111', bg_gold=True))
check('קיר מוזהב אחיד מאחור – עדיין 7 ראשים', r['found'] and r['pattern'] == '1111111')
blank = (np.zeros((H, W, 3)) + (30, 95, 140) + rng.normal(0, 4, (H, W, 3))).clip(0, 255).astype(np.uint8)
r = M.check_img(blank)
check('בלי מנורה – לא אותרה, בלי כשל', not r['found'] and not r['fail'])
check('בלי מנורה ו-expect – כשל', bool(M.check_img(blank, 'all')['fail']))
big = cv2.resize(menorah('0001100'), (1536, 864))
check('תמונת פיגמה 1536×864 – מוקטנת לגודל העבודה', M.check_img(big, 'found2')['pattern'] == '0001100')
hs = M._rim_line([(100, 200), (170, 201), (240, 202), (310, 170), (380, 204), (450, 205), (520, 206)], 70)
check('_rim_line – ראש שטיפס אל ההילה מוצב על קו השפות', abs(hs[3][1] - 203) < 2 and hs[0][1] == 200)
check('parse_expect – all/found2/ריק', M.parse_expect('all') == '1111111' and M.parse_expect('found2') == 'found2' and M.parse_expect(None) is None)
try: M.parse_expect('0101'); bad = False
except ValueError: bad = True
check('parse_expect – 4 ספרות זורק שגיאה', bad)

# ---- T-926: קליפ – הנר השביעי נדלק בשנייה 1.0 (מנר חברו), והבדיקה מול LitSchedule
tmp = tempfile.mkdtemp(); vid = os.path.join(tmp, 'clip.mp4')
vw = cv2.VideoWriter(vid, cv2.VideoWriter_fourcc(*'mp4v'), 25, (W, H))
for f in range(50):
    t = f / 25.0
    vw.write(menorah('0001101' if t >= 1.15 else '0001100', x0=420 + int(t * 6)))   # המצלמה נעה מעט
vw.release()
rc = M.check_clip(vid, 0.0, 1.9, lit='0001100', ignite=['99', '99', '99', '99', '1.0'], step=0.2)
check('קליפ: הדלקה בזמנה – כל הפריימים היציבים תקינים', not rc['fail'] and rc['frames'] >= 9)
rc2 = M.check_clip(vid, 0.0, 1.9, lit='0001100', ignite=(), step=0.2)
check('קליפ: הנר נדלק בלי שנקבע בלוח – נתפס', any('נדרש 0001100' in f for f in rc2['fail']))
rc3 = M.check_clip(vid, 0.0, 1.9, lit='0001100', ignite=['99', '99', '99', '99', '0.2'], step=0.2)
check('קליפ: ההדלקה נקבעה מוקדם מדי – נתפס', bool(rc3['fail']))

# ---- שילוב ב-visual_qa (menorah_qa.fallback): תמונת GPT בשם menora – נספרת מן התמונה
import visual_qa as V
pg = os.path.join(tmp, 'GPT_K99_menora_ok.png'); cv2.imwrite(pg, menorah('0001100'))
q = V.check(pg)
check('visual_qa – תמונת GPT תקינה: המנורה בלי כשל, והדפוס נרשם', not q['menorah']['fail'] and q['menorah'].get('pattern') == '0001100')
pg8 = os.path.join(tmp, 'GPT_K99_menora_8.png'); cv2.imwrite(pg8, menorah('11111111', n=8, x0=380))
q = V.check(pg8)
check('visual_qa – תמונת GPT עם שמונה ראשי קנים: נכשלת', not q['ok'] and any('שמיני' in f for f in q['fail']))

print('%d/%d' % (sum(cases), len(cases)))
if __name__ == '__main__':
    sys.exit(0 if all(cases) else 1)
