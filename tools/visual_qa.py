#!/usr/bin/env python3
# visual_qa.py – בדיקת איכות אוטומטית לתמונות רינדור, לפני העלאה.
# שימוש:  python3 visual_qa.py תמונה.jpg [עוד תמונות או תיקייה...] [--json report.json] [--strict] [--ref מקור.png]
# לכל תמונה בודק:
#   brightness – בהירות ממוצעת (0–255). מתחת ל-35: חשוך מדי; מעל 205: חלבי/חשוף ביתר (כמו לפני T-093).
#   clipped    – אחוז פיקסלים שרופים (כל הערוצים ≥ 250). מעל 3%: נכשל.
#   crushed    – אחוז פיקסלים שחורים (כל הערוצים ≤ 5). מעל 8%: נכשל (פתחים/קירות שחורים, משולשים שחורים).
#   empty      – פריים ריק: סטיית תקן של הבהירות < 6, או פחות מ-12 גוונים שונים – תמונה בצבע אחד/ריקה.
#   black_tri  – פינות שחורות (משולשי T-092): פינה 6%×6% שרובה שחור.
#   red_sat    – T-464 (אין דם): אחוז פיקסלים באדום רווי (גוון 0–8° או 352–360°, רוויה > 0.7). מעל 1%: אזהרה בלבד
#                (לבדוק בעין שאינו נראה כדם או כיין שנראה כדם). עם --ref <תמונת מקור>: אדום חדש מעל 0.2% מן המקור – אזהרה.
#   menorah    – T-900 (לילה מב): כשליד הפריים יש <name>_menorah.json (render_frames כותב אותו לכל שוט שהמנורה בפריים) –
#                tools/menorah_qa.check: שבע להבות במודל, כל נר גלוי דולק, והעמומים הם בדיוק אלה שלפי lamps_state טרם הוטבו
#                (שמות כה,לז; רמב"ם בית הבחירה ג,ז; יומא לג,א). כשל – FAIL. שוט מנורה/היכל בלי הקובץ – אזהרה "לא נבדק".
# יציאה: קוד 0 אם הכול עבר, 1 אם תמונה כלשהי נכשלה. עם --strict גם אזהרות נחשבות כישלון.
import sys, os, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import menorah_qa

LIM = dict(dark=35, milky=205, clipped=3.0, crushed=8.0, std=6.0, levels=12, corner=0.6, red=1.0, red_growth=0.2)


def red_sat(a):
    """a: RGB float 0..255 → מסכת אדום רווי (כמו still_to_motion.red_mask)."""
    mx, mn = a.max(axis=2), a.min(axis=2)
    s = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    hue = np.where(mx == r, (60 * (g - b) / np.maximum(mx - mn, 1e-6)) % 360, -1)
    return (mx == r) & ((hue <= 8) | (hue >= 352)) & (s > 0.7) & (mx > 50)


def check(path, ref=None):
    im = Image.open(path).convert('RGB')
    a = np.asarray(im, dtype=np.float32)
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    r = {'file': os.path.basename(path), 'size': list(im.size)}
    r['brightness'] = round(float(lum.mean()), 1)
    r['clipped'] = round(float((a.min(axis=2) >= 250).mean() * 100), 2)
    r['crushed'] = round(float((a.max(axis=2) <= 5).mean() * 100), 2)
    r['std'] = round(float(lum.std()), 1)
    r['levels'] = int(len(np.unique((lum / 4).astype(np.uint8))))
    h, w = lum.shape; ch, cw = max(1, int(h * .06)), max(1, int(w * .06))
    corners = {'tl': lum[:ch, :cw], 'tr': lum[:ch, -cw:], 'bl': lum[-ch:, :cw], 'br': lum[-ch:, -cw:]}
    r['black_corners'] = [k for k, c in corners.items() if (c <= 6).mean() > LIM['corner']]
    rm = red_sat(a)
    r['red_sat'] = round(float(rm.mean() * 100), 2)
    fail, warn = [], []
    if r['red_sat'] > LIM['red']: warn.append('אדום רווי %.1f%% – לוודא שאינו נראה כדם (T-464)' % r['red_sat'])
    if ref is not None:
        b = np.asarray(Image.open(ref).convert('RGB').resize(im.size), dtype=np.float32)
        new = rm & ~red_sat(b)
        r['red_new'] = round(float(new.mean() * 100), 3)
        if r['red_new'] > LIM['red_growth']: warn.append('אדום רווי חדש מול המקור %.2f%% (T-464)' % r['red_new'])
    if r['std'] < LIM['std'] or r['levels'] < LIM['levels']: fail.append('פריים ריק או בצבע אחד')
    if r['brightness'] < LIM['dark']: fail.append('חשוך מדי (%.0f)' % r['brightness'])
    elif r['brightness'] > LIM['milky']: fail.append('חלבי/חשוף ביתר (%.0f)' % r['brightness'])
    if r['clipped'] > LIM['clipped']: fail.append('פיקסלים שרופים %.1f%%' % r['clipped'])
    elif r['clipped'] > LIM['clipped'] / 3: warn.append('מעט פיקסלים שרופים %.1f%%' % r['clipped'])
    if r['crushed'] > LIM['crushed']: fail.append('פיקסלים שחורים %.1f%%' % r['crushed'])
    elif r['crushed'] > LIM['crushed'] / 3: warn.append('מעט פיקסלים שחורים %.1f%%' % r['crushed'])
    if r['black_corners']: fail.append('פינה שחורה: ' + ','.join(r['black_corners']))
    try:                                   # T-900: ספירת שבעת הנרות ומצב ההטבה
        m = menorah_qa.check(path) or menorah_qa.fallback(path)
    except Exception as ex:
        m = dict(fail=[], warn=['בדיקת המנורה נכשלה: %s' % ex], summary='מנורה: שגיאה')
    if m:
        r['menorah'] = {k: v for k, v in m.items() if k != 'measured'}
        fail += m['fail']; warn += m['warn']
    r['fail'], r['warn'] = fail, warn
    r['ok'] = not fail
    return r

def main(argv):
    out_json = None; strict = '--strict' in argv
    if '--json' in argv: out_json = argv[argv.index('--json') + 1]
    ref = argv[argv.index('--ref') + 1] if '--ref' in argv else None
    paths = []
    skip = {out_json, ref}
    for p in argv:
        if p.startswith('--') or p in skip: continue
        if os.path.isdir(p):
            paths += sorted(os.path.join(p, f) for f in os.listdir(p) if f.lower().endswith(('.jpg', '.jpeg', '.png')))
        elif os.path.isfile(p): paths.append(p)
    rep = [check(p, ref) for p in paths]
    bad = 0
    for r in rep:
        ok = r['ok'] and not (strict and r['warn'])
        bad += not ok
        print(('PASS' if ok else 'FAIL'), r['file'], 'בהירות', r['brightness'], 'שרוף%', r['clipped'], 'שחור%', r['crushed'],
              '|', '; '.join(r['fail'] + r['warn']) or 'תקין',
              ('| ' + r['menorah']['summary']) if r.get('menorah', {}).get('n_model') else '')
    if out_json: json.dump(rep, open(out_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('סה"כ %d תמונות, %d נכשלו' % (len(rep), bad))
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
