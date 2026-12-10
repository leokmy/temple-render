#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""menorah_qa.py – T-900 (הממציא, לילה מב): ספירת שבעת נרות המנורה בפריימי החווה, ומצב ההטבה לפי lamps_state.

עד עכשיו visual_qa בדק בהירות, פיקסלים שרופים ואדום – אבל לא את הדבר שהכי אסור לטעות בו בשוטי ההיכל: שהמנורה דולקת
בשבעה נרות, ושבשעת ההטבה דווקא שני הנרות שנשארו להטבה השנייה הם העמומים. איתור לפי צבע בלבד (still_to_motion.detect_menorah)
נכשל ב-6 מתוך 7 פריימי מנורה מן החווה (הגביעים המוזהבים לבנים כמעט כמו הלהבה). לכן החלון של כל להבה נלקח מן המודל:
render_frames כותב לכל שוט שהמנורה בפריים <name>_menorah.json (menorah_probe – הטלת menorah_flames_n1..n7 אל המצלמה,
גודל מלא ובגודל שרונדר, עמום לפי lamps_state, גלוי/מוסתר), וכאן נמדד בתמונה עצמה מה באמת יצא ברינדור:
  lit  – בתוך תיבת הלהבה (כפי שרונדרה) יש פיקסל לוהט (V>HOT_V, רוויה<HOT_S – ליבה לבנה-צהובה, כמו flame_core_frac של T-878).
  top  – שבר הפיקסלים הלוהטים בחציו העליון של חלון הגודל המלא (להבה עמומה, dim_scale 0.55 מן הפתילה, אינה מגיעה אליו):
         להבה מלאה – 0.17–0.33 (רינדור v68: TF_13_hatava5_b, V50_menorah_5of7), עמומה – 0.00–0.03.
כשל (FAIL): במודל אין בדיוק 7 להבות; נר גלוי שאינו דולק; נר שאמור להיות מלא ונראה עמום, או עמום שנראה מלא.
להבה קטנה מ-MIN_H פיקסלים בגובה – נבדק רק שהיא דולקת. להבה מוסתרת (עמוד, כהן) או מחוץ לפריים – לא נספרת, ונרשמת.

הלכה (מחייב):
- "ועשית את נרתיה שבעה" (שמות כה,לז); "שבעת נרותיה מעכבין זה את זה" (רמב"ם בית הבחירה ג,ז).
- אין נר כבה במודל: לפני ההטבה הנרות "מן הערב" – עמומים, לא כבויים (תמיד ו,א "מצא... דולקין").
- סדר אביי: הטבת חמש נרות ← דם התמיד ← הטבת שתי נרות (יומא לג,א; תמיד ג,ט; ו,א). lamps_state: before – כל השבע עמומות;
  hatava5/5of7 – חמש מלאות ושתיים (sc['lamps_spec'].two, כעת 3,4 – הנחת מודל, T-718) עמומות; hatava2/7of7 – כל השבע מלאות.

שימוש: python3 tools/menorah_qa.py <פריים.jpg או תיקייה>...   (visual_qa קורא ל-check אוטומטית כשיש <name>_menorah.json)
"""
import os, re, sys, json
import numpy as np
from PIL import Image

HOT_V, HOT_S = 0.90, 0.35   # ליבה לוהטת (0..1)
TOP = 0.50                  # חלון top: מ-15% מעל ראש הלהבה המלאה ועד מחציתה (להבה עמומה, 0.55 מן הבסיס, אינה מגיעה לשם)
FULL_MIN = 0.10             # top ≥ – להבה מלאה (נמדד ברינדור v68, 640 פיקסלים: 0.17–0.33)
DIM_MAX = 0.06              # top < – להבה עמומה (נמדד: 0.00–0.03); בין השניים – אזהרה (לא ברור)
LIT_H, LIT_TOP = 8.0, 0.70  # להבה בגובה 8 פיקסלים ומעלה: 'דולק' נמדד רק ב-70% העליונים שלה (נר שנמחק – ברק הפיה נשאר בתחתית; נמדד 0 מול 41 ומעלה)
MIN_H = 4.0                 # גובה מזערי (פיקסלים) של חלון הגודל המלא כדי להכריע מלאה/עמומה
NAME_RE = re.compile(r'menora|hatava|nerot|heichal', re.I)   # T-927: גם menora (שמות GPT_K33b_menora_...)


def hot_mask(a):
    """a: RGB float 0..1 → מסכת ליבה לוהטת."""
    v = a.max(axis=2); s = (v - a.min(axis=2)) / np.maximum(v, 1e-6)
    return (v > HOT_V) & (s < HOT_S)


def _win(b, h_img, w_img, top_only=False):
    x0, y0, x1, y1 = b; hh = y1 - y0
    m = 0.5 if top_only else 1.0          # תיבת הלהבה כפי שרונדרה – פיקסל שוליים לכל צד (להבה עמומה קטנה, הילה של העדשה)
    X0, X1 = int(np.floor(x0 - m)), int(np.ceil(x1 + m))
    if top_only: Y0, Y1 = int(np.floor(y0 - 0.15 * hh)), int(np.ceil(y0 + TOP * hh))
    elif hh >= LIT_H: Y0, Y1 = int(np.floor(y0 - m)), int(np.ceil(y0 + LIT_TOP * hh))   # בלי תחתית הלהבה – שם ברק הפתילה והפיה
    else: Y0, Y1 = int(np.floor(y0 - m)), int(np.ceil(y1 + m))
    X0, Y0 = max(X0, 0), max(Y0, 0); X1, Y1 = min(X1, w_img), min(Y1, h_img)
    return (X0, Y0, X1, Y1) if X1 > X0 and Y1 > Y0 else None


def json_for(img_path):
    p = os.path.splitext(img_path)[0] + '_menorah.json'
    return p if os.path.isfile(p) else None


def check(img_path, probe=None):
    """מחזיר dict: n_model, in_frame, visible, lit, measured [{ner, dim_exp, lit, top, state}], fail [], warn []."""
    if probe is None:
        jp = json_for(img_path)
        if jp is None: return None
        probe = json.load(open(jp, encoding='utf-8'))
    im = Image.open(img_path).convert('RGB')
    a = np.asarray(im, dtype=np.float32) / 255.0
    sx, sy = im.size[0] / float(probe.get('w', im.size[0])), im.size[1] / float(probe.get('h', im.size[1]))
    H, W = a.shape[:2]; hot = hot_mask(a)
    fail, warn, rows = [], [], []
    if probe.get('n_model') != 7: fail.append('במודל %s להבות מנורה, לא 7 (רמב"ם בית הבחירה ג,ז)' % probe.get('n_model'))
    for f in probe['flames']:
        r = dict(ner=f['ner'], dim_exp=bool(f['dim']), in_frame=f['in_frame'], visible=f['visible'])
        # T-1030 (א) (סוכן א, לילה מז): lamps_state=found2 – "מצא שני נרות מזרחיים דולקים" (תמיד ו,א; ג,ט): רק העמומים (two) דולקים,
        # חמשת האחרים כבים (מוסתרים ברינדור בכוונה). נר כבה שנראה דולק – כשל; עמום שלא נמדד (רחוק) – אזהרה בלבד.
        off_exp = probe.get('lamps_state') == 'found2' and not f['dim']; r['off_exp'] = off_exp
        if off_exp:
            if f['in_frame'] and f['visible'] and f.get('bbox') and not f.get('hidden'):
                sc = lambda b: [b[0] * sx, b[1] * sy, b[2] * sx, b[3] * sy]; w1 = _win(sc(f['bbox']), H, W)
                if w1 and hot[w1[1]:w1[3], w1[0]:w1[2]].any(): fail.append('נר %d דולק, ולפי found2 צריך להיות כבה (תמיד ו,א)' % f['ner'])
            r['state'] = 'כבוי (found2)'; rows.append(r); continue
        if f.get('hidden'): fail.append('נר %d מוסתר ברינדור (hide_render)' % f['ner'])
        if not (f['in_frame'] and f['visible'] and f.get('bbox')): rows.append(r); continue
        sc = lambda b: [b[0] * sx, b[1] * sy, b[2] * sx, b[3] * sy]
        b, bf = sc(f['bbox']), sc(f['bbox_full'] or f['bbox'])
        w1 = _win(b, H, W)
        r['lit'] = bool(w1 and hot[w1[1]:w1[3], w1[0]:w1[2]].any())
        if bf[3] - bf[1] >= MIN_H:
            w2 = _win(bf, H, W, top_only=True)
            r['top'] = round(float(hot[w2[1]:w2[3], w2[0]:w2[2]].mean()), 3) if w2 else None
        if not r['lit']: r['state'] = 'כבוי'
        elif r.get('top') is None: r['state'] = 'דולק'
        elif r['top'] >= FULL_MIN: r['state'] = 'מלא'
        elif r['top'] < DIM_MAX: r['state'] = 'עמום'
        else: r['state'] = 'לא ברור'
        rows.append(r)
        if r['state'] == 'כבוי' and probe.get('lamps_state') == 'found2':
            warn.append('נר %d (עמום לפי found2) לא נמדד דולק בפריים – רחוק/קטן' % f['ner'])
        elif r['state'] == 'כבוי':
            fail.append('נר %d אינו דולק בפריים (שבעת נרותיה מעכבין – רמב"ם בית הבחירה ג,ז)' % f['ner'])
        elif r['state'] == 'עמום' and not r['dim_exp']:
            fail.append('נר %d עמום, ולפי lamps_state=%s צריך להיות מלא (יומא לג,א)' % (f['ner'], probe.get('lamps_state')))
        elif r['state'] == 'מלא' and r['dim_exp']:
            fail.append('נר %d מלא, ולפי lamps_state=%s צריך להיות עמום – טרם הוטב (יומא לג,א)' % (f['ner'], probe.get('lamps_state')))
        elif r['state'] == 'לא ברור':
            warn.append('נר %d – גודל הלהבה לא ברור (top %.2f)' % (f['ner'], r['top']))
    vis = [r for r in rows if r.get('lit') is not None]
    out = dict(n_model=probe.get('n_model'), lamps_state=probe.get('lamps_state'),
               in_frame=sum(1 for f in probe['flames'] if f['in_frame']), visible=len(vis),
               lit=sum(1 for r in vis if r.get('lit')), full=sum(1 for r in vis if r.get('state') == 'מלא'),
               dim=sum(1 for r in vis if r.get('state') == 'עמום'), measured=rows, fail=fail, warn=warn)
    if out['in_frame'] == 0:
        out['summary'] = 'מנורה: אינה בפריים (n_model=%s)' % out['n_model']; return out
    out['summary'] = 'מנורה: %d/%d דולקים (%d בפריים, %d גלויים; מלאים %d, עמומים %d; lamps_state=%s)' % (
        out['lit'], 7, out['in_frame'], out['visible'], out['full'], out['dim'], out['lamps_state'])
    if out['visible'] < out['in_frame']:
        hid = [r['ner'] for r in rows if r['in_frame'] and not r['visible']]
        out['summary'] += ' – מוסתרים: %s' % ','.join(map(str, hid))
    return out


def fallback(img_path):
    """בלי _menorah.json (פריים ישן, תמונת GPT/Gemini) ושם שוט של מנורה/היכל: ספירה מן התמונה עצמה (T-927,
    menorah_still_qa – שורת שבעה גביעים, להבה מעל כל ראש). כשל רק על ראש קנה שמיני או להבה שאינה על קנה; הדפוס – הערה."""
    if not NAME_RE.search(os.path.basename(img_path)): return None
    out = dict(fail=[], warn=['שוט מנורה/היכל בלי _menorah.json – ספירת הנרות מן המודל לא נבדקה (לרנדר מחדש ב-render_frames של T-900)'],
               summary='מנורה: לא נבדק')
    try:
        import cv2, menorah_still_qa as S
        img = cv2.imread(img_path)
        r = S.check_img(img) if img is not None else None
    except Exception as ex:
        out['warn'].append('ספירה מן התמונה נכשלה: %s' % ex); return out
    if r and r['found']:
        out['fail'] += r['fail']; out['warn'] += r['warn']
        out['summary'] = 'מנורה (מן התמונה, T-927): ' + r['summary'].split(': ', 1)[-1]
        out['pattern'] = r['pattern']
    return out


def main(argv):
    paths = []
    for p in argv:
        if os.path.isdir(p): paths += sorted(os.path.join(p, f) for f in os.listdir(p) if f.lower().endswith(('.jpg', '.png')) and not f.endswith('_kohanim.png'))
        elif os.path.isfile(p): paths.append(p)
    bad = 0
    for p in paths:
        r = check(p) or fallback(p)
        if r is None: continue
        bad += bool(r['fail'])
        print(('FAIL' if r['fail'] else 'PASS'), os.path.basename(p), '|', r['summary'], '|', '; '.join(r['fail'] + r['warn']) or 'תקין')
        for m in r.get('measured', []):
            if m.get('lit') is not None: print('   נר %d %s top=%s %s' % (m['ner'], 'עמום-צפוי' if m['dim_exp'] else 'מלא-צפוי', m.get('top'), m['state']))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
