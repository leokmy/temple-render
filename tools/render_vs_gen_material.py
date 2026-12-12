#!/usr/bin/env python3
# render_vs_gen_material.py – "החומר נשמר?": משלים ל-render_vs_gen_check (T-1253, הממציא, סבב תחנה 6, 12.12.2026).
# render_vs_gen_check בודק קצוות בלבד, ולכן נתן 98–100 לתמונות מחולל שבהן ציפוי הזהב של חזית האולם נעשה אבן.
# הכלי הזה בודק דבר אחד נוסף: באזורים שסומנו מראש (תיבות) כ-gold / copper / stone / linen – האם תמונת המחולל שמרה על החומר.
# הכללים שהכלי שומר עליהם (הכלי אינו פוסק הלכה ואינו מחליף את הבודק ההלכתי; הוא רק מסנן החלפת חומר בולטת):
#   gold   – ציפוי הזהב: "שכל הבית טוח בזהב, חוץ מאחר הדלתות" (מידות ד,א; M064 ב-data/measures.json). המשנה מדברת על "הבית";
#            ההחלטה שגם חזית האולם מצופה זהב היא החלטה קיימת ונעולה של המודל – הכלי אינו מחדש אותה ואינו דן בה.
#   copper – הכיור וכנו נחושת: "ועשית כיור נחשת וכנו נחשת" (שמות ל,יח). (M102 במודל הוא מידות הכיור – החלטת עיצוב, לא החומר.)
#   stone / linen – אין להם מקור כאן; הם אזורי ייחוס (אבן שלא תיעשה זהב, בד לבן שלא ייצבע).
#
# מה נמדד בכל תיבה, ברינדור ובתמונת המחולל (אחרי חיתוך המחולל ליחס הצדדים של הרינדור, 320 פיקסלים רוחב):
#   גוון (hue) ממוצע מעגלי משוקלל ברוויה; רוויה (saturation) חציונית; בהירות ממוצעת. פיקסלים חשוכים (V<0.15) והבזקים
#   לבנים (V>0.95 ורוויה<0.15) אינם נספרים. תיבה שפחות מ-25% ממנה שמיש – "לא נבדק" (WARN, לא PASS).
# פסיקה (הספים כוילו על זוגות אמיתיים מן התחנה – ראה THRESH ו-data/material_regions.json – ועל תמונות סינתטיות):
#   gold:   FAIL "זהב נעשה אפור-אבן" – רוויה < 0.30, או ירידה של ≥ 0.12 מן הרינדור אל מתחת ל-0.40.  WARN – רוויה < 0.38 או ירידה ≥ 0.12.
#           FAIL "זהב נעשה נחושת/אדום" – גוון < 22° או > 65°.  WARN – גוון < 27°.
#   copper: FAIL "נחושת נעשתה צהוב-זהב" – גוון ≥ 38°, או (גוון ≥ 35° והזזה של ≥ 7° מן הרינדור אל הצהוב),
#           או – כשיש באותה תמונה גם אזור gold – הנחושת אינה אדומה מן הזהב ב-2° לפחות.  WARN – גוון ≥ 34° או הזזה ≥ 5°.
#           FAIL "נחושת נעשתה אפורה" – רוויה < 0.25.  WARN – רוויה < 0.35.
#   stone:  FAIL "אבן נעשתה זהב" – רוויה ≥ 0.42 בגוון 25°–65° ועלייה של ≥ 0.12 מן הרינדור.  WARN – רוויה ≥ 0.36 או עלייה ≥ 0.15.
#   linen:  FAIL "הבד נצבע" – רוויה ≥ 0.35.  WARN – רוויה ≥ 0.26.
#   הערה (INFO): כשהאזור ברינדור עצמו אינו נראה כחומר שסומן (למשל ציפוי זהב שנראה בז' חיוור) – מדווח, לא נכשל:
#   זה סימן שצריך לכתוב למחולל במפורש מהו החומר.
# מגבלות: (1) התיבות ניתנות ביד – הכלי אינו יודע מה במודל זהב; תיבה שגויה = פסיקה שגויה. (2) באור חם הגוון של הזהב ושל הנחושת
#   במודל קרובים (כ-34° מול כ-30°), ולכן הבדיקה היחסית (נחושת מול זהב באותה תמונה) חזקה מן הסף המוחלט; בלי אזור gold היא לא רצה.
#   (3) אבן ירושלמית באור שקיעה מגיעה לרוויה 0.35 – קרוב לזהב חיוור; לכן יש תחום WARN ולא רק PASS/FAIL. (4) אין כאן בדיקת מרקם
#   (לוחות זהב מול אבני גזית) ואין בדיקת מבנה – את המבנה בודק render_vs_gen_check; מריצים את שניהם.
#
# שימוש:  python3 -I tools/render_vs_gen_material.py --render R.jpg --gen G.jpg [--gen G2.jpg ...]
#             --regions "gold:x0,y0,x1,y1[:שם];copper:x0,y0,x1,y1"      (יחידות 0–1, ראשית בפינה השמאלית-העליונה)
#         או --regions regions.json   – רשימה [{"label":"gold","box":[x0,y0,x1,y1],"name":"חזית האולם"}, ...],
#                                        או מילון {"<שם קובץ הרינדור בלי סיומת>": [רשימה כזו]} (כמו data/material_regions.json).
#         [--json out.json]
# קוד יציאה: 1 אם יש FAIL (כולל קובץ חסר / לא קריא), 2 על שגיאת שימוש, אחרת 0. בלי bpy ובלי scipy – numpy ו-PIL בלבד.
import os, sys, json, argparse
import numpy as np

W_WORK, H_WORK = 320, 180
LABELS = ('gold', 'copper', 'stone', 'linen')
LABEL_HE = dict(gold='זהב', copper='נחושת', stone='אבן', linen='בד לבן')
SOURCE = dict(gold='מידות ד,א (M064)', copper='שמות ל,יח', stone='אזור ייחוס – אין מקור', linen='אזור ייחוס – אין מקור')
THRESH = dict(
    v_dark=0.15, hl_v=0.95, hl_s=0.15, min_usable=0.25,
    # זהב. נמדד בתחנה (רוויה חציונית): זהב שנשמר 0.42–0.75; זהב שנעשה אבן 0.14–0.35; הרינדורים עצמם 0.19–0.52.
    gold_sat_fail=0.30, gold_sat_warn=0.38, gold_drop=0.12, gold_drop_floor=0.40,
    gold_hue_lo_fail=22.0, gold_hue_lo_warn=27.0, gold_hue_hi_fail=65.0,
    # נחושת. נמדד: הכיור ברינדור 29.5°–30.4°, בתמונות המחולל 20.9°–31.1°; הזהב באותן תמונות 33°–39°.
    copper_hue_fail=38.0, copper_hue_soft=35.0, copper_shift_fail=7.0, copper_hue_warn=34.0, copper_shift_warn=5.0,
    copper_vs_gold_min=2.0, copper_sat_fail=0.25, copper_sat_warn=0.35,
    stone_sat_fail=0.42, stone_rise_fail=0.12, stone_sat_warn=0.36, stone_rise_warn=0.15, stone_hue=(25.0, 65.0),
    linen_sat_fail=0.35, linen_sat_warn=0.26,
)


def load(path):
    from PIL import Image
    return Image.open(path).convert('RGB')


def fit_to(gen, aspect):
    """חותכים את תמונת המחולל ממרכזה ליחס הצדדים של הרינדור (כמו ב-render_vs_gen_check)."""
    w, h = gen.size
    if w / h > aspect: nw = int(round(h * aspect)); x0 = (w - nw) // 2; return gen.crop((x0, 0, x0 + nw, h))
    nh = int(round(w / aspect)); y0 = (h - nh) // 2; return gen.crop((0, y0, w, y0 + nh))


def to_work(im, aspect=None):
    from PIL import Image
    if aspect is not None: im = fit_to(im, aspect)
    return np.asarray(im.resize((W_WORK, H_WORK), Image.LANCZOS), dtype=np.float64) / 255.0


def hsv(a):
    """a – מערך (...,3) בתחום 0–1. מחזיר גוון במעלות, רוויה, בהירות."""
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(axis=-1); mn = a.min(axis=-1); d = mx - mn; dd = np.maximum(d, 1e-9)
    h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60.0
    h = np.where(d < 1e-9, 0.0, h)
    s = np.where(mx > 0, d / np.maximum(mx, 1e-9), 0.0)
    return h, s, mx


def region_stats(a, box, thresh=None):
    """סטטיסטיקת חומר בתיבה: hue (ממוצע מעגלי משוקלל ברוויה), sat (חציון), val (ממוצע), usable (חלק הפיקסלים שנספרו)."""
    t = dict(THRESH, **(thresh or {})); H, W = a.shape[:2]; x0, y0, x1, y1 = box
    ys = slice(int(y0 * H), max(int(y0 * H) + 1, int(round(y1 * H)))); xs = slice(int(x0 * W), max(int(x0 * W) + 1, int(round(x1 * W))))
    px = a[ys, xs].reshape(-1, 3); h, s, v = hsv(px)
    ok = (v >= t['v_dark']) & ~((v > t['hl_v']) & (s < t['hl_s']))
    usable = float(ok.mean()) if ok.size else 0.0
    if not ok.any(): return dict(hue=None, sat=None, val=None, usable=0.0)
    w = np.maximum(s[ok], 1e-6); ang = np.deg2rad(h[ok])
    hue = float(np.rad2deg(np.arctan2((w * np.sin(ang)).sum(), (w * np.cos(ang)).sum())) % 360.0)
    return dict(hue=round(hue, 1), sat=round(float(np.median(s[ok])), 3), val=round(float(v[ok].mean()), 3), usable=round(usable, 2))


def hue_diff(a, b):
    """a−b במעלות, בתחום (−180, 180]. חיובי = a צהוב/ירוק יותר מ-b (בתחום החם)."""
    return (a - b + 180.0) % 360.0 - 180.0


def looks_like(label, st, t):
    """האם אזור (ברינדור) נראה כחומר שסומן – לצורך הערת INFO בלבד."""
    if st['sat'] is None: return None
    if label == 'gold': return st['sat'] >= t['gold_sat_warn'] and t['gold_hue_lo_warn'] <= st['hue'] <= t['gold_hue_hi_fail']
    if label == 'copper': return st['sat'] >= t['copper_sat_warn'] and st['hue'] < t['copper_hue_warn']
    if label == 'stone': return st['sat'] < t['stone_sat_warn']
    return st['sat'] < t['linen_sat_warn']


def judge_region(label, rs, gs, gold_gen_hue=None, thresh=None):
    """פסיקה לאזור אחד. rs / gs – region_stats של הרינדור ושל המחולל. מחזיר (status, [הודעות])."""
    t = dict(THRESH, **(thresh or {})); msgs = []; level = ['PASS']
    def add(lv, m):
        msgs.append('%s %s' % (lv, m))
        if lv == 'FAIL' or (lv == 'WARN' and level[0] == 'PASS'): level[0] = lv
    he = LABEL_HE[label]
    if gs['usable'] < t['min_usable'] or gs['sat'] is None:
        add('WARN', 'לא נבדק – רק %d%% מן התיבה בתמונת המחולל אינו חשוך/שרוף' % round(gs['usable'] * 100)); return level[0], msgs
    r_ok = rs['usable'] >= t['min_usable'] and rs['sat'] is not None
    if not r_ok: msgs.append('INFO ברינדור התיבה חשוכה (%d%% שמיש) – אין השוואה לרינדור, רק ספים מוחלטים' % round(rs['usable'] * 100))
    elif looks_like(label, rs, t) is False:
        msgs.append('INFO ברינדור עצמו האזור אינו נראה %s (גוון %.0f°, רוויה %.2f) – כדאי לכתוב למחולל במפורש מהו החומר' % (he, rs['hue'], rs['sat']))
    ds = (gs['sat'] - rs['sat']) if r_ok else 0.0; dh = hue_diff(gs['hue'], rs['hue']) if r_ok else 0.0
    if label == 'gold':
        if gs['sat'] < t['gold_sat_fail']: add('FAIL', 'זהב נעשה אפור-אבן: רוויה %.2f (סף %.2f)' % (gs['sat'], t['gold_sat_fail']))
        elif -ds >= t['gold_drop'] and gs['sat'] < t['gold_drop_floor']:
            add('FAIL', 'זהב נעשה אפור-אבן: הרוויה ירדה מ-%.2f ל-%.2f' % (rs['sat'], gs['sat']))
        elif gs['sat'] < t['gold_sat_warn']: add('WARN', 'זהב חיוור: רוויה %.2f (סף %.2f)' % (gs['sat'], t['gold_sat_warn']))
        elif -ds >= t['gold_drop']: add('WARN', 'הזהב דהה ביחס לרינדור: %.2f ← %.2f' % (gs['sat'], rs['sat']))
        if gs['sat'] >= t['gold_sat_fail']:
            if gs['hue'] < t['gold_hue_lo_fail'] or gs['hue'] > t['gold_hue_hi_fail']:
                add('FAIL', 'זהב שינה גוון (נחושת/אדום או ירוק): %.0f° (מותר %.0f°–%.0f°)' % (gs['hue'], t['gold_hue_lo_fail'], t['gold_hue_hi_fail']))
            elif gs['hue'] < t['gold_hue_lo_warn']: add('WARN', 'זהב נוטה לנחושת: גוון %.0f°' % gs['hue'])
    elif label == 'copper':
        if gs['sat'] < t['copper_sat_fail']: add('FAIL', 'נחושת נעשתה אפורה: רוויה %.2f (סף %.2f)' % (gs['sat'], t['copper_sat_fail']))
        else:
            if gs['sat'] < t['copper_sat_warn']: add('WARN', 'נחושת דהויה: רוויה %.2f' % gs['sat'])
            if gs['hue'] >= t['copper_hue_fail'] and gs['hue'] <= 90:
                add('FAIL', 'נחושת נעשתה צהוב-זהב: גוון %.0f° (סף %.0f°)' % (gs['hue'], t['copper_hue_fail']))
            elif gs['hue'] >= t['copper_hue_soft'] and dh >= t['copper_shift_fail'] and gs['hue'] <= 90:
                add('FAIL', 'נחושת נעשתה צהוב-זהב: גוון %.0f°, הזזה של %+.0f° מן הרינדור' % (gs['hue'], dh))
            elif gold_gen_hue is not None and hue_diff(gold_gen_hue, gs['hue']) < t['copper_vs_gold_min']:
                add('FAIL', 'נחושת נעשתה צהוב-זהב: אינה אדומה מן הזהב שבאותה תמונה (נחושת %.0f°, זהב %.0f°)' % (gs['hue'], gold_gen_hue))
            elif (gs['hue'] >= t['copper_hue_warn'] and gs['hue'] <= 90) or dh >= t['copper_shift_warn']:
                add('WARN', 'נחושת נוטה לצהוב: גוון %.0f° (הזזה %+.0f° מן הרינדור)' % (gs['hue'], dh))
            elif gs['hue'] > 90 and gs['hue'] < 330: add('FAIL', 'נחושת בגוון שאינו חם: %.0f°' % gs['hue'])
    elif label == 'stone':
        lo, hi = t['stone_hue']
        if gs['sat'] >= t['stone_sat_fail'] and lo <= gs['hue'] <= hi and (not r_ok or ds >= t['stone_rise_fail']):
            add('FAIL', 'אבן נעשתה זהב: רוויה %.2f בגוון %.0f°%s' % (gs['sat'], gs['hue'], (' (ברינדור %.2f)' % rs['sat']) if r_ok else ''))
        elif gs['sat'] >= t['stone_sat_warn'] or ds >= t['stone_rise_warn']:
            add('WARN', 'אבן רוויה מדי: %.2f%s' % (gs['sat'], (' (ברינדור %.2f)' % rs['sat']) if r_ok else ''))
    else:
        if gs['sat'] >= t['linen_sat_fail']: add('FAIL', 'הבד נצבע: רוויה %.2f בגוון %.0f° (סף %.2f)' % (gs['sat'], gs['hue'], t['linen_sat_fail']))
        elif gs['sat'] >= t['linen_sat_warn']: add('WARN', 'הבד אינו לבן נקי: רוויה %.2f' % gs['sat'])
    return level[0], msgs


def parse_regions(spec, render_path=None):
    """מחרוזת 'label:x0,y0,x1,y1[:שם];...' או נתיב ל-JSON. מחזיר רשימת dict(label, box, name). ValueError על קלט שגוי."""
    if os.path.isfile(spec):
        d = json.load(open(spec, encoding='utf-8'))
        if isinstance(d, dict):
            stem = os.path.splitext(os.path.basename(render_path or ''))[0]
            if 'regions' in d and isinstance(d['regions'], list): d = d['regions']
            elif stem in d: d = d[stem]
            else: raise ValueError('בקובץ %s אין רשומה לרינדור "%s"' % (spec, stem))
        items = [dict(label=x.get('label'), box=x.get('box'), name=x.get('name') or '') for x in d]
    else:
        items = []
        for part in [p for p in spec.split(';') if p.strip()]:
            f = part.strip().split(':')
            if len(f) < 2: raise ValueError('אזור לא תקין: "%s" (הצורה: label:x0,y0,x1,y1[:שם])' % part)
            try: box = [float(v) for v in f[1].split(',')]
            except ValueError: raise ValueError('תיבה לא מספרית: "%s"' % part)
            items.append(dict(label=f[0].strip().lower(), box=box, name=':'.join(f[2:]).strip()))
    if not items: raise ValueError('לא ניתנו אזורים')
    for it in items:
        if it['label'] not in LABELS: raise ValueError('תווית לא מוכרת "%s" (מותר: %s)' % (it['label'], ', '.join(LABELS)))
        b = it['box']
        if not (isinstance(b, (list, tuple)) and len(b) == 4): raise ValueError('תיבה צריכה ארבעה מספרים: %s' % (b,))
        b = [float(v) for v in b]; it['box'] = b
        if not (0 <= b[0] < b[2] <= 1 and 0 <= b[1] < b[3] <= 1): raise ValueError('תיבה מחוץ לתחום 0–1 או הפוכה: %s' % (b,))
        if not it['name']: it['name'] = LABEL_HE[it['label']]
    return items


def compare(render, gen, regions, thresh=None):
    """render, gen – תמונות PIL; regions – מ-parse_regions. מחזיר dict(verdict, regions=[...])."""
    R = to_work(render); G = to_work(gen, render.size[0] / render.size[1])
    stats = [(reg, region_stats(R, reg['box'], thresh), region_stats(G, reg['box'], thresh)) for reg in regions]
    gold_h = [gs['hue'] for reg, rs, gs in stats if reg['label'] == 'gold' and gs['sat'] is not None and gs['sat'] >= THRESH['gold_sat_fail']]
    gold_hue = float(np.median(gold_h)) if gold_h else None
    out = []
    for reg, rs, gs in stats:
        st, msgs = judge_region(reg['label'], rs, gs, gold_hue if reg['label'] == 'copper' else None, thresh)
        out.append(dict(label=reg['label'], name=reg['name'], box=reg['box'], source=SOURCE[reg['label']], status=st, render=rs, gen=gs, issues=msgs))
    sts = [o['status'] for o in out]
    return dict(verdict='FAIL' if 'FAIL' in sts else 'WARN' if 'WARN' in sts else 'PASS', regions=out)


def fmt(st):
    return 'לא נמדד' if st['sat'] is None else 'גוון %.0f° רוויה %.2f בהירות %.2f' % (st['hue'], st['sat'], st['val'])


def lines(name, r):
    out = ['%s %s' % (r['verdict'], name)]
    for o in r.get('regions', []):
        out.append('    %-4s %s "%s" [%s]: רינדור %s → מחולל %s' % (o['status'], o['label'], o['name'], o['source'], fmt(o['render']), fmt(o['gen'])))
        out += ['         ' + m for m in o['issues']]
    out += ['    ' + m for m in r.get('issues', [])]
    return '\n'.join(out)


def main(argv):
    ap = argparse.ArgumentParser(description='בדיקת חומר באזורים מסומנים: רינדור מול תמונת מחולל (משלים ל-render_vs_gen_check; T-1253)')
    ap.add_argument('--render', required=True); ap.add_argument('--gen', action='append', required=True)
    ap.add_argument('--regions', required=True, help='"gold:x0,y0,x1,y1[:שם];copper:..." או קובץ JSON'); ap.add_argument('--json')
    A = ap.parse_args(argv)
    try: regions = parse_regions(A.regions, A.render)
    except (ValueError, OSError) as e: print('שגיאת שימוש: %s' % e); return 2
    out = []; bad = 0
    try: R = load(A.render)
    except Exception as e:
        print('FAIL  הרינדור לא נקרא: %s (%s)' % (A.render, e)); return 1
    for g in A.gen:
        try: r = compare(R, load(g), regions)
        except Exception as e: r = dict(verdict='FAIL', regions=[], issues=['FAIL תמונת המחולל לא נקראה: %s' % e])
        r['gen'] = os.path.basename(g); r['render'] = os.path.basename(A.render); out.append(r)
        print(lines(os.path.basename(g), r)); bad += r['verdict'] == 'FAIL'
    if A.json:
        os.makedirs(os.path.dirname(os.path.abspath(A.json)), exist_ok=True)
        json.dump(dict(tool='render_vs_gen_material', task='T-1253', note='בדיקת חומר באזורים שסומנו ביד; משלים ל-render_vs_gen_check; אינו פוסק הלכה',
                       sources=SOURCE, thresholds=THRESH, results=out), open(A.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('render_vs_gen_material: %d תמונות, %d אזורים בכל אחת, FAIL %d (בדיקת חומר בלבד – את המבנה בודק render_vs_gen_check)' % (len(out), len(regions), bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
