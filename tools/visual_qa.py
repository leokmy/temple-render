#!/usr/bin/env python3
# visual_qa.py – בדיקת איכות אוטומטית לתמונות רינדור, לפני העלאה.
# שימוש:  python3 visual_qa.py תמונה.jpg [עוד תמונות או תיקייה...] [--json report.json] [--strict]
# לכל תמונה בודק:
#   brightness – בהירות ממוצעת (0–255). מתחת ל-35: חשוך מדי; מעל 205: חלבי/חשוף ביתר (כמו לפני T-093).
#   clipped    – אחוז פיקסלים שרופים (כל הערוצים ≥ 250). מעל 3%: נכשל.
#   crushed    – אחוז פיקסלים שחורים (כל הערוצים ≤ 5). מעל 8%: נכשל (פתחים/קירות שחורים, משולשים שחורים).
#   empty      – פריים ריק: סטיית תקן של הבהירות < 6, או פחות מ-12 גוונים שונים – תמונה בצבע אחד/ריקה.
#   black_tri  – פינות שחורות (משולשי T-092): פינה 6%×6% שרובה שחור.
# יציאה: קוד 0 אם הכול עבר, 1 אם תמונה כלשהי נכשלה. עם --strict גם אזהרות נחשבות כישלון.
import sys, os, json
import numpy as np
from PIL import Image

LIM = dict(dark=35, milky=205, clipped=3.0, crushed=8.0, std=6.0, levels=12, corner=0.6)

def check(path):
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
    fail, warn = [], []
    if r['std'] < LIM['std'] or r['levels'] < LIM['levels']: fail.append('פריים ריק או בצבע אחד')
    if r['brightness'] < LIM['dark']: fail.append('חשוך מדי (%.0f)' % r['brightness'])
    elif r['brightness'] > LIM['milky']: fail.append('חלבי/חשוף ביתר (%.0f)' % r['brightness'])
    if r['clipped'] > LIM['clipped']: fail.append('פיקסלים שרופים %.1f%%' % r['clipped'])
    elif r['clipped'] > LIM['clipped'] / 3: warn.append('מעט פיקסלים שרופים %.1f%%' % r['clipped'])
    if r['crushed'] > LIM['crushed']: fail.append('פיקסלים שחורים %.1f%%' % r['crushed'])
    elif r['crushed'] > LIM['crushed'] / 3: warn.append('מעט פיקסלים שחורים %.1f%%' % r['crushed'])
    if r['black_corners']: fail.append('פינה שחורה: ' + ','.join(r['black_corners']))
    r['fail'], r['warn'] = fail, warn
    r['ok'] = not fail
    return r

def main(argv):
    out_json = None; strict = '--strict' in argv
    if '--json' in argv: out_json = argv[argv.index('--json') + 1]
    paths = []
    skip = {out_json}
    for p in argv:
        if p.startswith('--') or p in skip: continue
        if os.path.isdir(p):
            paths += sorted(os.path.join(p, f) for f in os.listdir(p) if f.lower().endswith(('.jpg', '.jpeg', '.png')))
        elif os.path.isfile(p): paths.append(p)
    rep = [check(p) for p in paths]
    bad = 0
    for r in rep:
        ok = r['ok'] and not (strict and r['warn'])
        bad += not ok
        print(('PASS' if ok else 'FAIL'), r['file'], 'בהירות', r['brightness'], 'שרוף%', r['clipped'], 'שחור%', r['crushed'],
              '|', '; '.join(r['fail'] + r['warn']) or 'תקין')
    if out_json: json.dump(rep, open(out_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('סה"כ %d תמונות, %d נכשלו' % (len(rep), bad))
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
