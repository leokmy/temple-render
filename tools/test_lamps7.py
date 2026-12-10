#!/usr/bin/env python3
# test_lamps7.py – בדיקות ל-lamps7 (T-664, הממציא, לילה לב): שבעת הנרות, כל נר לעצמו. תמונות סינתטיות בלבד (בלי GPT).
# שימוש: python3 -I tools/test_lamps7.py
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lamps7 as L7
import still_to_motion as S

cases = []
def check(name, ok):
    cases.append(bool(ok)); print('%s  %s' % ('✓' if ok else '✗', name))


def synth(n=7, w=640, h=360):
    """מנורה סינתטית: רקע כהה, קנה וגביעים מוזהבים, n להבות לבנות-צהובות בשורה (3+1+3 כשיש 7)."""
    img = np.full((h, w, 3), (18, 22, 30), np.float32) / 255
    xs = [int(w * (0.25 + 0.5 * i / max(n - 1, 1))) for i in range(n)]
    gold = np.array([40, 150, 205], np.float32) / 255
    cv2.rectangle(img, (w // 2 - 4, 110), (w // 2 + 4, 330), gold.tolist(), -1)
    for x in xs:
        cv2.rectangle(img, (x - 9, 100), (x + 9, 112), gold.tolist(), -1)         # גביע
        cv2.ellipse(img, (x, 88), (4, 11), 0, 0, 360, (0.80, 0.97, 1.0), -1)       # להבה
        cv2.ellipse(img, (x, 91), (2, 5), 0, 0, 360, (1.0, 1.0, 1.0), -1)          # ליבה
    return img, xs


img, xs = synth()
box = (int(0.2 * 640), 70, int(0.8 * 640), 340)

# 1. איתור הלהבות
fl = L7.find_flames(img, box)
check('7 להבות אותרו (%d)' % len(fl), len(fl) == 7)
check('מרכזי הלהבות במקומם (סטייה מרבית %.2f פ\')' % max(abs(a['cx'] - b) for a, b in zip(fl, xs)),
      len(fl) == 7 and max(abs(a['cx'] - b) for a, b in zip(fl, xs)) < 2.0)
check('הפתילה מתחת לקצה ובגובה הגביע', all(a['tip'] < a['base'] <= 104 for a in fl))
img6, _ = synth(6)
check('מנורה של 6 נרות – נמצאו 6 (לא "משלים" ל-7)', len(L7.find_flames(img6, box)) == 6)

# 2. ההבהוב: אף נר לא כבה, כל נר חי, ונרות בלתי תלויים
t = np.arange(0, 10, 1 / 25)
ok_floor, ok_alive, corr = True, True, []
for seed in range(1, 11):
    F = L7.LampFlicker(7, seed); s = F.series(t)
    ok_floor &= bool(s.min() >= L7.FLOOR - 1e-9)
    ok_alive &= bool((s.std(0) > 0.01).all())
    corr.append(L7.max_corr(F.series(np.arange(0, 3, 1 / 25))))     # גם בשוט קצר של 3 שניות
check('רצפת הבהירות ≥ %.2f בכל נר, 10 זרעים × 10 ש\' – אף נר לא כבה' % L7.FLOOR, ok_floor)
check('כל נר מהבהב (סטיית תקן > 0.01)', ok_alive)
check('מתאם מרבי בין שני נרות %.2f ≤ %.2f (נר-נר, לא גלובלי), גם בשוט של 3 ש\'' % (max(corr), L7.CORR_MAX), max(corr) <= L7.CORR_MAX)
same = np.tile(np.sin(t)[:, None], (1, 7))
check('הבהוב גלובלי (כל הנרות יחד) מזוהה – מתאם 1.0', abs(L7.max_corr(same) - 1.0) < 1e-6)
F = L7.LampFlicker(7, 1)
sway = max(abs(F.state(i, x)[2]) for i in range(7) for x in t)
check('נטייה זעירה בלבד – היכל סגור (≤ %.2f מגובה הלהבה; %.3f)' % (L7.SWAY, sway), sway <= L7.SWAY + 1e-9)
check('זרעים שונים → הבהוב שונה', abs(L7.LampFlicker(7, 1).state(0, 1.0)[0] - L7.LampFlicker(7, 2).state(0, 1.0)[0]) > 1e-6)

# 3. החלה על הפריים: 7 נרות בכל פריים, שיא בהירות לא יורד, אין אדום, ומחוץ לנרות – כלום לא השתנה
bad, pr_min, red, far = [], 9.0, 0.0, 0.0
for k in range(60):
    col, info = L7.apply_lamps(img.copy(), fl, F, k / 25)
    o8 = np.clip(col * 255, 0, 255).astype(np.uint8)
    n = S.count_lamps(o8, box)
    if n != 7: bad.append((k, n))
    pr_min = min(pr_min, min(p for _, p in info))
    red = max(red, S.red_growth(np.clip(img * 255, 0, 255).astype(np.uint8), o8))
    far = max(far, float(np.abs(col[250:, :] - img[250:, :]).max()))
check('7 נרות בכל אחד מ-60 פריימים (count_lamps)%s' % ('' if not bad else ' – חריגים %s' % bad[:4]), not bad)
check('שיא הבהירות בכל נר ≥ %.2f מן המקור (%.3f)' % (L7.FLOOR - 0.02, pr_min), pr_min >= L7.FLOOR - 0.02)
check('אין דם: אדום רווי חדש 0 (%.5f)' % red, red == 0.0)
check('הרגל והבסיס לא השתנו (הפרש מרבי %.4f)' % far, far < 1e-6)
c0, _ = L7.apply_lamps(img.copy(), fl, F, 0.0); c1, _ = L7.apply_lamps(img.copy(), fl, F, 0.37)
check('הלהבות זזות בין פריימים (הפרש מרבי %.3f)' % float(np.abs(c0 - c1).max()), float(np.abs(c0 - c1).max()) > 0.02)
ys, xs_ = np.nonzero(np.abs(c0 - c1).max(2) > 1e-4)
check('ההילה דועכת בתוך החלון – אין "בלוק" (שינוי בשורת השוליים העליונה ≤ 0.002)',
      all(float(np.abs(c0 - c1)[max(0, int(a['tip'] - 1.4 * a['h'])), :].max()) <= 0.002 for a in fl))

# 4. במנוע עצמו (render_shot): מנורה מוגנת + lamps7 – הדוח
disp = np.clip(np.linspace(0.2, 0.8, 360, dtype=np.float32)[:, None] * np.ones((1, 640), np.float32), 0, 1)
st = np.zeros((360, 640), np.float32); st[70:340, int(0.2 * 640):int(0.8 * 640)] = 1
rep = {}
for _ in S.render_shot(img, disp, None, 'dolly_in', ['lamps7'], 0.8, 25, 0.5, 1, static=st, report=rep): pass
check('render_shot: 7/7 להבות, 0 פריימים חריגים, אין נר כבה',
      rep.get('lamps7_n') == 7 and not rep['flames_bad'] and not rep['lamps7_low'])
check('render_shot: מתאם בין נרות %.2f ≤ %.2f' % (rep.get('lamps7_corr_max', 1), L7.CORR_MAX), rep.get('lamps7_corr_max', 1) <= L7.CORR_MAX)
rep6 = {}
img6c = img6.copy()
for _ in S.render_shot(img6c, disp, None, 'dolly_in', ['lamps7'], 0.2, 25, 0.5, 1, static=st, report=rep6, flames=7): pass
check('render_shot: מנורה של 6 נרות → נרשם כשל (lamps7_low)', bool(rep6.get('lamps7_low')))

# 5. T-759 (לילה לו): נר שכבוי כבר במקור – ראשי קנים ידניים/לפי הגביעים, והדלקה מנר חברו
def synth_dark(lit_idx, w=640, h=360):
    im, xs_ = synth(7, w, h)
    for i, x in enumerate(xs_):
        if i in lit_idx: continue
        im[76:100, x - 6:x + 7] = np.array((18, 22, 30), np.float32) / 255            # בלי להבה – רק הגביע
        cv2.line(im, (x, 96), (x, 100), (0.08, 0.10, 0.12), 1)                         # פתילה כהה
    return im, xs_
imd, xsd = synth_dark({3, 4})
heads_m = L7.parse_heads(','.join('%d' % x for x in xsd) + '@100', 640, 360)
check('parse_heads: 7 ראשים, פיקסלים/שברים', len(heads_m) == 7 and
      L7.parse_heads('0.5,0.6@0.25', 640, 360) == [(320.0, 90.0), (384.0, 90.0)] and L7.parse_heads('auto', 640, 360) is None)
fa = L7.flames_at_heads(imd, heads_m)
check('flames_at_heads: רק שתי להבות (באמצע) – %s' % [round(f['cx']) for f in fa],
      len(fa) == 2 and abs(fa[0]['cx'] - xsd[3]) < 2 and abs(fa[1]['cx'] - xsd[4]) < 2)
hc = L7.find_heads_by_cups(imd, box, 7)
check('find_heads_by_cups: 7 ראשים לפי הגביעים (סטייה %s)' % (None if len(hc) != 7 else round(max(abs(a[0] - b) for a, b in zip(hc, xsd)), 1)),
      len(hc) == 7 and max(abs(a[0] - b) for a, b in zip(hc, xsd)) <= 5 and all(95 <= y <= 106 for _, y in hc))
mh = L7.merge_heads(fa, heads_m, 360, imd)
check('merge_heads: 7 נרות, כבויים במקור %s, תורם קרוב' % [i for i, L in enumerate(mh) if L.get('src_dark')],
      [i for i, L in enumerate(mh) if L.get('src_dark')] == [0, 1, 2, 5, 6] and mh[0]['donor'] == 3 and mh[6]['donor'] == 4)
class _Id:
    def point(self, x, y, d, cam): return x, y
scr = L7.to_screen(mh, _Id(), None, 0.5)
check('to_screen שומר src_dark/donor/dark_ref', all(('src_dark' in a) == ('src_dark' in b) and a.get('donor') == b.get('donor')
                                                   for a, b in zip(mh, scr)))
Fd = L7.LampFlicker(7, 3)
lit0 = [0, 0, 0, 1, 1, 0, 0]
c_off, _ = L7.apply_lamps(imd.copy(), mh, Fd, 0.3, lit=lit0)
check('לפני ההדלקה – הכבויים נשארים כבויים (2 נראים, 0 זוהרים)', L7.lit_count_screen(c_off, mh, lit0) == (2, 0))
lit1 = [0, 0, 0, 1, 1, 0, 1.0]
c_on, _ = L7.apply_lamps(imd.copy(), mh, Fd, 0.3, lit=lit1)
v_on = c_on.max(2); x6 = int(xsd[6])
check('אחרי ההדלקה – בראש הקנה השביעי להבה (שיא %.2f ≥ 0.85)' % float(v_on[78:98, x6 - 4:x6 + 5].max()),
      float(v_on[78:98, x6 - 4:x6 + 5].max()) >= 0.85)
check('ספירה: 3 דולקים נראים', L7.lit_count_screen(c_on, mh, [0, 0, 0, 1, 1, 0, 1])[0] == 3)
check('הגביע והרגל מתחת לנר הנדלק לא הוחלפו (הפרש מתחת לשפה ≤ 0.12)', float(np.abs(c_on[115:, :] - imd[115:, :]).max()) <= 0.12)
c_half, _ = L7.apply_lamps(imd.copy(), mh, Fd, 0.3, lit=[0, 0, 0, 1, 1, 0, 0.3])
check('הלהבה צומחת: חלקית קטנה מן המלאה', float(c_half[60:98, x6 - 8:x6 + 9].sum()) < float(c_on[60:98, x6 - 8:x6 + 9].sum()))
imz, _ = synth_dark(set())
mz = L7.merge_heads([], heads_m, 360, imz)
cz, _ = L7.apply_lamps(imz.copy(), mz, Fd, 0.3, lit=[0, 0, 0, 0, 0, 0, 1.0])
check('בלי שום נר דולק – להבה מדומה (שיא %.2f ≥ 0.8)' % float(cz.max(2)[60:100, x6 - 4:x6 + 5].max()),
      all(L.get('donor') is None for L in mz) and float(cz.max(2)[60:100, x6 - 4:x6 + 5].max()) >= 0.8)
cdr = (cz - imz)[..., 2] - (cz - imz)[..., 0]
check('הלהבה המדומה – צהובה-כתומה, לא אדומה רוויה (אדום חדש %.5f)' % S.red_growth(np.clip(imz * 255, 0, 255).astype(np.uint8),
      np.clip(cz * 255, 0, 255).astype(np.uint8)), S.red_growth(np.clip(imz * 255, 0, 255).astype(np.uint8),
      np.clip(cz * 255, 0, 255).astype(np.uint8)) < 0.002)
repd = {}
for _ in S.render_shot(imd, disp, None, 'dolly_in', ['lamps7'], 1.6, 25, 0.5, 1, static=st, report=repd, lamps_lit='0001100',
                       lamps_ignite=(99, 99, 99, 99, 0.4), lamp_heads=heads_m): pass
check('render_shot עם lamp_heads: 7 נרות, הדלקה של השביעי, בלי חריגות ספירה (%s)' % (repd.get('lamps7_count_bad') or [])[:3],
      repd.get('lamps7_n') == 7 and repd.get('lamps7_src_dark') == [0, 1, 2, 5, 6] and not repd['lamps7_count_bad']
      and not repd['lamps7_merge_bad'] and not repd['lamps7_low'])

print('%d/%d' % (sum(cases), len(cases)))
sys.exit(0 if all(cases) else 1)
