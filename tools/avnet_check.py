# -*- coding: utf-8 -*-
"""T-697 (סוכן ה, לילה לג): בדיקת "אבנט" לתמונות GPT/Gemini שבטיזר.
הכלל (רמב"ם כלי המקדש ח,א; ח,יא; יומא יב,ב – הכרעת T-682):
  avnet = "rakum"  – כהן בעבודה: אבנט רקום (תכלת, ארגמן, תולעת שני ושש). אבנט לבן בולט – FAIL.
  avnet = "bli"    – כהן שלא בשעת עבודה (למשל K23 – נעילה ושינה): בלי אבנט כלל. רצועה צבעונית במותניים – FAIL.
  avnet = "rachok" – כהנים רחוקים/קטנים שהחגורה בהם אינה ניכרת – בלי מדידה (הערה בלבד, כהכרעת הבודק).
כל שוט עם protect kohanim בטיזר חייב שדה avnet (אחרת FAIL – "לא נבדק").
המדידה: בכל תיבת כהן (kohanim_boxes, שברי התמונה אחרי crop) – רצועת המותניים (28%–55% מגובה התיבה, 20%–80% מרוחבה);
"צבעוניות" = אחוז הפיקסלים ברוויה > 0.35 ובבהירות > 0.15 בגוון כחול/סגול/אדום (200°–360° או 0°–15°).
rakum: נדרשת צבעוניות ≥ 3% לפחות בתיבה אחת; bli: צבעוניות ≤ 2% בכל התיבות.
זו בדיקת עזר אוטומטית – ההכרעה בעין (data/gpt_keyframes_review.md); הספים נבחרו על K29b/K32b (רקום) ו-K23 (בלי).
שימוש: python3 -I tools/avnet_check.py --shots shots/gpt_teaser_v15_live.json --imgs work/gpt [--report out.json]
"""
import argparse, json, sys
import numpy as np
from PIL import Image

ACT_MIN, BLI_MAX = 3.0, 2.0


def colorful(rgb):
    a = rgb.astype(np.float32) / 255; mx, mn = a.max(2), a.min(2); s = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, (60 * (g - b) / d) % 360, np.where(mx == g, 60 * (b - r) / d + 120, 60 * (r - g) / d + 240))
    m = (s > 0.35) & (mx > 0.15) & ((h >= 200) | (h <= 15))
    return float(m.mean() * 100)


def check_shot(sh, imgs):
    im = Image.open(f"{imgs}/{sh['img']}.png").convert('RGB')
    if sh.get('crop'):
        x0, y0, x1, y1 = sh['crop']; im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
    a = np.asarray(im); Hh, Ww = a.shape[:2]; vals = []
    for bx in (sh.get('kohanim_boxes') or '').split(';'):
        if not bx: continue
        x0, y0, x1, y1 = [float(v) for v in bx.split(',')]
        bh, bw = (y1 - y0), (x1 - x0)
        ya, yb = int((y0 + 0.28 * bh) * Hh), int((y0 + 0.55 * bh) * Hh); xa, xb = int((x0 + 0.2 * bw) * Ww), int((x0 + 0.8 * bw) * Ww)
        if yb - ya < 4 or xb - xa < 4: continue
        vals.append(round(colorful(a[ya:yb, xa:xb]), 2))
    return vals


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('--shots'); ap.add_argument('--imgs'); ap.add_argument('--report')
    A = ap.parse_args(argv)
    shots = json.load(open(A.shots, encoding='utf-8'))['shots']; out = []; nfail = 0
    for sh in shots:
        if 'kohanim' not in (sh.get('protect') or ''): continue
        kind = sh.get('avnet'); rec = {'img': sh['img'], 'avnet': kind, 'colorful_pct': None, 'result': 'PASS'}
        if kind not in ('rakum', 'bli', 'rachok'):
            rec['result'] = 'FAIL – אין שדה avnet (לא נבדק בעין)'
        elif kind != 'rachok':
            try:
                v = check_shot(sh, A.imgs); rec['colorful_pct'] = v
                if kind == 'rakum' and (not v or max(v) < ACT_MIN): rec['result'] = 'FAIL – כהן בעבודה בלי אבנט רקום ניכר'
                if kind == 'bli' and v and max(v) > BLI_MAX: rec['result'] = 'FAIL – רצועה צבעונית בכהן שלא בשעת עבודה'
            except FileNotFoundError:
                rec['result'] = 'SKIP – התמונה אינה במכולה'
        nfail += rec['result'].startswith('FAIL'); out.append(rec)
        print('%-6s %-34s %-7s %s' % (rec['result'][:4], sh['img'], kind, rec['colorful_pct']))
    print('אבנט: %d שוטים, %d FAIL' % (len(out), nfail))
    if A.report: json.dump(out, open(A.report, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 1 if nfail else 0


if __name__ == '__main__':
    sys.exit(main())
