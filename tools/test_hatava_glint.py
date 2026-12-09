#!/usr/bin/env python3
# test_hatava_glint.py – בדיקות ל-T-692 (מצב הטבה: שני נרות דולקים, הדלקה מחדש) ול-T-693 (ברק כל נר על הזהב וברצפה)
# ול-T-694 (ספירה לפני העדשה ובדיקת מיזוג בפלט). הממציא, לילה לג. תמונות סינתטיות בלבד (בלי GPT).
# שימוש: python3 -I tools/test_hatava_glint.py
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lamps7 as L7
import still_to_motion as S


def synth(n=7, w=640, h=360):
    """כמו ב-test_lamps7: מנורה סינתטית – רקע כהה, קנה וגביעים מוזהבים, n להבות בשורה."""
    img = np.full((h, w, 3), (18, 22, 30), np.float32) / 255
    xs = [int(w * (0.25 + 0.5 * i / max(n - 1, 1))) for i in range(n)]
    gold = np.array([40, 150, 205], np.float32) / 255
    cv2.rectangle(img, (w // 2 - 4, 110), (w // 2 + 4, 330), gold.tolist(), -1)
    for x in xs:
        cv2.rectangle(img, (x - 9, 100), (x + 9, 112), gold.tolist(), -1)
        cv2.line(img, (x, 112), (x, 200), gold.tolist(), 3)                       # קנה
        cv2.ellipse(img, (x, 88), (4, 11), 0, 0, 360, (0.80, 0.97, 1.0), -1)
        cv2.ellipse(img, (x, 91), (2, 5), 0, 0, 360, (1.0, 1.0, 1.0), -1)
    return img, xs

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))

print('\n— T-692/T-693/T-694 —')
img, xs = synth()
# רצפה מבריקה מתחת למנורה (לבדיקת פס ההשתקפות)
img[300:, :] = np.array([70, 95, 120], np.float32) / 255
box = (int(0.2 * 640), 70, int(0.8 * 640), 340)
fl = L7.find_flames(img, box)
F = L7.LampFlicker(7, 3)

# 1. parse_lit / LitSchedule
check('parse_lit: "0000011" → 2 דולקים', L7.parse_lit('0000011', 7) == [0, 0, 0, 0, 0, 1, 1])
try:
    L7.parse_lit('000011', 7); ok = False
except ValueError:
    ok = True
check('parse_lit: 6 ספרות ל-7 נרות → שגיאה (לא "משלימים")', ok)
sc = L7.LitSchedule(L7.parse_lit('0000011', 7), [1.0, 1.6, 2.2, 2.8, 3.4])
check('הטבה: בתחילה 2 דולקים (תמיד ג,ט – "שני נרות מזרחיים דולקים")', sc.count(0.0) == 2)
check('אחרי כל ההדלקות – 7 דולקים (רמב"ם תמידין ג,יב – "מדליק נר שכבה")', sc.count(4.5) == 7)
check('הספירה עולה בצעדים של נר אחד (2→3→…→7)',
      [sc.count(t) for t in (0.5, 1.4, 2.0, 2.6, 3.2, 3.8)] == [2, 3, 4, 5, 6, 7])
check('באמצע הדלקה – "לא מיושב" (אין ספירה דו-משמעית)', not sc.settled(1.25) and sc.settled(0.5) and sc.settled(1.7))
check('אף נר דולק אינו כבה לעולם (frac של דולק = 1 בכל t)', all(sc.frac(6, t) == 1.0 for t in np.arange(0, 5, 0.1)))

# 2. נר כבוי: הלהבה מוסרת, הפתילה כהה, אין הילה
lit = [0, 0, 0, 0, 0, 1, 1]
col, info = L7.apply_lamps(img.copy(), fl, F, 0.3, lit=[float(v) for v in lit])
o8 = np.clip(col * 255, 0, 255).astype(np.uint8)
n_seen, n_dark = L7.lit_count_screen(o8, fl, [bool(v) for v in lit])
check('2 דולקים נראים, 0 כבויים זוהרים (seen=%d, dark=%d)' % (n_seen, n_dark), n_seen == 2 and n_dark == 0)
pk = [float(col[int(a['tip']):int(a['base']), int(a['cx']) - 3:int(a['cx']) + 4].max()) for a in fl]
check('נר כבוי – שיא בהירות ≤ 0.5 משל הדולק (מרבי %.2f / %.2f)' % (max(pk[:5]), min(pk[5:])), max(pk[:5]) <= 0.5 * min(pk[5:]))
check('נר כבוי – peak_ratio = None (בדיקת "לא כבה" אינה חלה); דולק – מספר', all(p is None for _, p in info[:5]) and all(p is not None for _, p in info[5:]))
far = float(np.abs(col[250:300, :] - img[250:300, :]).max())
check('הרגל לא השתנתה במצב הטבה (%.4f)' % far, far < 1e-6)

# 3. הדלקה: הלהבה צומחת מן הפתילה
hs = []
for a in (0.0, 0.3, 0.6, 1.0):
    c, _ = L7.apply_lamps(img.copy(), fl, F, 0.3, lit=[a] * 7)
    L = fl[3]; reg = c[int(L['tip'] - 0.5 * L['h']):int(L['base']) + 1, int(L['cx']) - 4:int(L['cx']) + 5].max(axis=2)
    rows = np.nonzero(reg.max(axis=1) > 0.7)[0]
    hs.append(len(rows))
check('הלהבה צומחת בהדלקה: גובה בשורות %s – עולה' % hs, hs[0] <= hs[1] <= hs[2] <= hs[3] and hs[3] > hs[0])

# 4. T-693 ברק על הזהב: עוקב אחרי ההבהוב של אותו נר, ולא של שכניו
G, Gn = [], []
t = np.arange(0, 4, 1 / 25)
for x in t:
    _, g = L7.apply_glints(img.copy(), fl, F, x, floor_y=300)
    G.append(g); Gn.append([F.state(i, x)[0] for i in range(7)])
G, Gn = np.array(G), np.array(Gn)
cself = min(float(np.corrcoef(G[:, i], Gn[:, i])[0, 1]) for i in range(7))
check('מתאם ברק ↔ הבהוב של אותו נר ≥ %.2f (מזערי %.3f)' % (L7.GLINT_CORR_MIN, cself), cself >= L7.GLINT_CORR_MIN)
check('ברקי הנרות בלתי תלויים: מתאם בין נרות ≤ %.2f (%.3f)' % (L7.CORR_MAX, L7.max_corr(G)), L7.max_corr(G) <= L7.CORR_MAX)
amp = float(np.abs(G).max())
check('הברק נראה אך מתון: שינוי מרבי באזור הזהב 1%%–15%% (%.3f)' % amp, 0.01 <= amp <= 0.15)
c0, _ = L7.apply_glints(img.copy(), fl, F, 0.0, floor_y=300); c1, _ = L7.apply_glints(img.copy(), fl, F, 0.41, floor_y=300)
dfl = float(np.abs(c0[300:] - c1[300:]).max())
check('פס השתקפות מהבהב ברצפה (הפרש מרבי %.4f > 0.003)' % dfl, dfl > 0.003)
dbg = float(np.abs(c0[:60] - img[:60]).max())
check('הרקע מעל הנרות לא השתנה (%.5f)' % dbg, dbg < 1e-6)
red = S.red_growth(np.clip(img * 255, 0, 255).astype(np.uint8), np.clip(c0 * 255, 0, 255).astype(np.uint8))
check('אין דם: הברק אינו מוסיף אדום רווי (%.5f)' % red, red == 0.0)
cd, gd = L7.apply_glints(img.copy(), fl, F, 0.0, lit=[0.0] * 7, floor_y=300)
check('נר כבוי – הזהב סביבו מתעמעם (כל הברקים < 0: מרבי %.3f)' % max(gd), max(gd) < 0)

# 5. במנוע (render_shot): הטבה עם הדלקה מחדש, ספירה בכל פריים, וברק
disp = np.clip(np.linspace(0.2, 0.8, 360, dtype=np.float32)[:, None] * np.ones((1, 640), np.float32), 0, 1)
st = np.zeros((360, 640), np.float32); st[70:340, int(0.2 * 640):int(0.8 * 640)] = 1
rep = {}
for _ in S.render_shot(img, disp, None, 'dolly_in', ['lamps7'], 2.4, 25, 0.5, 1, static=st, report=rep,
                       lamps_lit='0000011', lamps_ignite=[0.5, 0.9, 1.3, 1.7, 2.1]): pass
check('render_shot הטבה: 0 פריימים בספירה שגויה (%s)' % rep.get('lamps7_count_bad', [])[:3], not rep.get('lamps7_count_bad'))
check('render_shot הטבה: אין מיזוג/כבוי זוהר בפלט (%s)' % rep.get('lamps7_merge_bad', [])[:3], not rep.get('lamps7_merge_bad'))
check('render_shot הטבה: אף נר דולק לא כבה', not rep.get('lamps7_low'))
gcm = rep.get('lamps7_glint_corr_min')
check('render_shot: מתאם ברק-הבהוב %s ≥ %.2f' % (gcm, L7.GLINT_CORR_MIN), gcm is not None and gcm >= L7.GLINT_CORR_MIN)
rep7 = {}
for _ in S.render_shot(img, disp, None, 'dolly_in', ['lamps7'], 0.8, 25, 0.5, 1, static=st, report=rep7): pass
check('render_shot רגיל (7 דולקים): 0 חריגים', not rep7.get('lamps7_count_bad') and not rep7.get('lamps7_merge_bad') and not rep7['lamps7_low'])
# שלילי: מצב "הטבה" שמבקש 3 דולקים בתמונה – חייב להיכשל אם נר כבוי עדיין זוהר (סימולציה: lit שגוי מול תוכן)
o_bad = np.clip(img * 255, 0, 255).astype(np.uint8)          # המקור – 7 דולקים, אבל "אמורים" 2
sb, db = L7.lit_count_screen(o_bad, fl, [False] * 5 + [True] * 2)
check('שלילי: 7 דולקים כשנדרשים 2 → "כבוי זוהר" מזוהה (%d)' % db, db == 5)

print('%d/%d' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
