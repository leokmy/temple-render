#!/usr/bin/env python3
# render_vs_gen_check.py – "המבנה נשמר?": תמונת מחולל שנעשתה "מן הרינדור" מול רינדור המקור (T-1218, הממציא, תחנה 4, 12.12.2026).
# טכני – אין מקור הלכתי. הכלי אינו בודק הלכה ואינו מחליף את הבודק ההלכתי ואת visual_qa; הוא מסנן רק דבר אחד:
# מחולל תמונות (Gemini / GPT) שקיבל רינדור של המודל ו"החיה" אותו – האם שמר על המבנה (קווי המתאר, הפרופורציות, קו האופק),
# או ששינה אותם. המידות שבמודל הן מן המקורות (data/measures.json); תמונה ששינתה את הפרופורציות איבדה אותן.
#
# מה נמדד (הכול על מפת קצוות, ולכן צבע, אור, מרקם ו"חיות" אינם מורידים ציון):
#   E1 התאמת קצוות – מתאם מנורמל (NCC) בין מפות הקצוות המטושטשות של שתי התמונות, כמו שהן (בלי הזזה ובלי מתיחה).
#   E2 התאמה מיטבית – אותו מתאם אחרי חיפוש מתיחה נפרדת לרוחב ולגובה (0.80–1.25) והזזה (עד 15%). אם המיטב רחוק מ-1.0 –
#      התמונה נמתחה / נחתכה אחרת: sx≠sy = שינוי פרופורציות; sx=sy≠1 = זום; הזזה גדולה = מסגור אחר.
#   E3 קו האופק – השורה שבה הקצה האופקי החזק ביותר ברינדור (גג חומה / קו רקיע), ומקומה בתמונת המחולל לפי התאמת סביבת האופק בפרופיל;
#      ההפרש באחוזי גובה. וגם ההזזה האנכית
#      שממקסמת את מתאם פרופיל הקצוות האופקיים (כל הקווים האופקיים יחד), וכן פרופיל הקצוות האנכיים (עמודים, קירות).
#   E4 אזור חלש – המתאם בכל תא של רשת 4×3 (רק תאים שיש בהם מבנה ברינדור); התא הנמוך = המקום שבו המחולל שינה הכי הרבה.
#   מידע בלבד: "צבעוניות" (Hasler–Süsstrunk) ורוויה ממוצעת של שתי התמונות – כמה התמונה חיה יותר מן הרינדור.
# פסיקה: PASS = המבנה נשמר; WARN = נשמר בכללו, אבל אזור אחד שונה / סטייה קטנה; FAIL = פרופורציות, מסגור או קו אופק שונו,
#   או שאין התאמה. קוד יציאה 1 כשיש FAIL. הספים כוילו על תמונות סינתטיות (tools/test_render_vs_gen_check.py) – ראה THRESH.
# מגבלות: שינוי מקומי קטן (חפץ אחד שזז מעט) עלול לעבור; דמויות שהמחולל הוסיף מורידות מעט את E1; רינדור כהה מאוד (לילה)
#   נותן מעט קצוות – הכלי מדווח "מעט מבנה" ואינו פוסק FAIL על סמך זה בלבד.
#
# שימוש:  python3 -I tools/render_vs_gen_check.py --render R.jpg --gen G.jpg [--gen G2.jpg ...] [--json out.json]
# רץ בלי bpy; צריך PIL, numpy, scipy.
import os, sys, json, argparse
import numpy as np
from scipy import ndimage

W_WORK = 320
SCALES = [round(0.80 + 0.05 * i, 2) for i in range(10)]          # 0.80 … 1.25
MAX_SHIFT = 0.15
THRESH = dict(ncc_best_fail=0.40,      # מתחת לזה – אין התאמת מבנה (תמונות מקדש שאינן מאותו רינדור נמדדו 0.14–0.32; זוג אמיתי 0.90)
              ncc_best_warn=0.55,
              keep_identity=0.92,      # אם המתאם "כמו שהן" ≥ 92% מן המיטבי – אין מתיחה (לא רודפים אחרי רעש)
              scale_tol=0.051,         # מתיחה מיטבית מעל 5% – FAIL
              shift_fail=0.05, shift_warn=0.025,
              horizon_fail=0.05, horizon_warn=0.025,
              cell_warn=0.10,          # תא שבו המתאם נמוך מזה – "אזור שונה"
              min_edge=0.004)          # חלק הפיקסלים שהם קצה ברינדור; מתחת לזה – "מעט מבנה"


def load(path, size=None):
    from PIL import Image
    im = Image.open(path).convert('RGB')
    return im if size is None else im.resize(size, Image.LANCZOS)


def fit_to(gen, aspect):
    """חותכים את תמונת המחולל ממרכזה ליחס הצדדים של הרינדור (המחולל מחזיר לעתים 16:9 מעוגל אחרת)."""
    w, h = gen.size
    if w / h > aspect: nw = int(round(h * aspect)); x0 = (w - nw) // 2; return gen.crop((x0, 0, x0 + nw, h))
    nh = int(round(w / aspect)); y0 = (h - nh) // 2; return gen.crop((0, y0, w, y0 + nh))


def gray(im):
    a = np.asarray(im, dtype=np.float64) / 255.0
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def edges(g, sigma=1.6):
    """(עוצמת קצה מנורמלת 0–1, |gx|, |gy|). הנרמול לאחוזון 99 של התמונה עצמה – כדי שתמונה ניגודית לא 'תנצח'."""
    s = ndimage.gaussian_filter(g, sigma)
    gx = ndimage.sobel(s, axis=1); gy = ndimage.sobel(s, axis=0)
    mag = np.hypot(gx, gy); ref = np.percentile(mag, 99) or 1.0
    f = lambda x: np.clip(np.abs(x) / ref, 0, 1)
    return f(mag), f(gx), f(gy)


def soft(e, sigma=2.0):
    return ndimage.gaussian_filter(e, sigma)


def _unit(a):
    a = a - a.mean(); n = np.sqrt((a * a).sum())
    return a / n if n > 1e-12 else a * 0


def ncc(a, b):
    return float((_unit(a) * _unit(b)).sum())


def ncc_shift(a, b, max_frac=MAX_SHIFT):
    """המתאם המרבי בין a ל-b מוזז, וההזזה (dx, dy) של b ביחס ל-a בפיקסלים. FFT, מחזורי."""
    A = np.fft.rfft2(_unit(a)); B = np.fft.rfft2(_unit(b))
    c = np.fft.irfft2(np.conj(A) * B, s=a.shape)
    h, w = a.shape; my = int(h * max_frac); mx = int(w * max_frac)
    ys = np.r_[0:my + 1, h - my:h]; xs = np.r_[0:mx + 1, w - mx:w]
    sub = c[np.ix_(ys, xs)]; i, j = np.unravel_index(np.argmax(sub), sub.shape)
    dy = ys[i] if ys[i] <= my else ys[i] - h; dx = xs[j] if xs[j] <= mx else xs[j] - w
    return float(sub[i, j]), int(dx), int(dy)


def stretch(e, sx, sy):
    """מותחים את המפה סביב מרכזה: תוכן רחב פי sx וגבוה פי sy."""
    h, w = e.shape
    return ndimage.affine_transform(e, [1.0 / sy, 1.0 / sx], offset=[(h - 1) / 2 * (1 - 1.0 / sy), (w - 1) / 2 * (1 - 1.0 / sx)], order=1, mode='constant')


def profile_shift(pr, pg, max_frac=MAX_SHIFT):
    """הזזה חד-ממדית של pg ביחס ל-pr שממקסמת את המתאם; מחזיר (מתאם, הזזה בפיקסלים)."""
    n = len(pr); m = int(n * max_frac); best = (-2.0, 0)
    for d in range(-m, m + 1):
        a = pr[max(0, -d):n - max(0, d)]; b = pg[max(0, d):n - max(0, -d)]
        c = ncc(a, b)
        if c > best[0]: best = (c, d)
    return best


def horizon_row(gy_abs):
    """השורה של הקצה האופקי החזק ביותר (בין 8% ל-92% מן הגובה), כחלק מן הגובה; ופרופיל הקצוות האופקיים."""
    h = gy_abs.shape[0]; p = ndimage.gaussian_filter1d(gy_abs.mean(axis=1), 1.5)
    lo, hi = int(0.08 * h), int(0.92 * h)
    return float((lo + int(np.argmax(p[lo:hi]))) / h), p


def horizon_in_gen(pr, pg, hr, half=0.18, max_frac=MAX_SHIFT):
    """איפה נמצא בתמונת המחולל קו האופק של הרינדור: מתאימים את סביבת האופק (±18% מן הגובה) בפרופיל הרינדור לפרופיל
    המחולל מוזז. כך קו אופקי אחר שהתחזק בצבע (גג חומה) אינו נחשב 'אופק שזז'. מחזיר (שורה כחלק מן הגובה, מתאם)."""
    n = len(pr); c0 = int(hr * n); m = int(n * max_frac); k = int(half * n); best = (-2.0, 0)
    for d in range(-m, m + 1):
        lo, hi = max(0, c0 - k, -d), min(n, c0 + k, n - d)
        if hi - lo < k: continue
        c = ncc(pr[lo:hi], pg[lo + d:hi + d])
        if c > best[0]: best = (c, d)
    return (c0 + best[1]) / n, best[0]


def colorfulness(im):
    a = np.asarray(im, dtype=np.float64); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    rg = r - g; yb = 0.5 * (r + g) - b
    c = float(np.hypot(rg.std(), yb.std()) + 0.3 * np.hypot(rg.mean(), yb.mean()))
    mx = a.max(axis=2); mn = a.min(axis=2)
    sat = float(np.mean(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)))
    return round(c, 1), round(sat, 3)


def compare(render, gen, thresh=None):
    """render, gen – PIL.Image. מחזיר dict עם המדדים והפסיקה."""
    T = dict(THRESH, **(thresh or {}))
    rw, rh = render.size; aspect = rw / rh
    size = (W_WORK, int(round(W_WORK / aspect)))
    from PIL import Image
    R = render.convert('RGB').resize(size, Image.LANCZOS); G = fit_to(gen.convert('RGB'), aspect).resize(size, Image.LANCZOS)
    er, rgx, rgy = edges(gray(R)); eg, ggx, ggy = edges(gray(G))
    sr, sg = soft(er), soft(eg)
    h, w = sr.shape
    edge_frac = float((er > 0.35).mean())
    ncc0 = ncc(sr, sg)
    best = (-2.0, 1.0, 1.0, 0, 0)
    for sx in SCALES:
        for sy in SCALES:
            c, dx, dy = ncc_shift(stretch(sr, sx, sy), sg)
            if c > best[0]: best = (c, sx, sy, dx, dy)
    c1, dx1, dy1 = ncc_shift(sr, sg)                       # בלי מתיחה, עם הזזה
    nb, sx, sy, dx, dy = best
    if c1 >= T['keep_identity'] * nb: nb, sx, sy, dx, dy = c1, 1.0, 1.0, dx1, dy1
    if ncc0 >= T['keep_identity'] * nb: nb, sx, sy, dx, dy = ncc0, 1.0, 1.0, 0, 0
    hr, pr = horizon_row(rgy); _, pg = horizon_row(ggy); hg, _hc = horizon_in_gen(pr, pg, hr)
    cy, sh_y = profile_shift(pr, pg)
    px_r = ndimage.gaussian_filter1d(rgx.mean(axis=0), 1.5); px_g = ndimage.gaussian_filter1d(ggx.mean(axis=0), 1.5)
    cx, sh_x = profile_shift(px_r, px_g)
    cells = []
    for i in range(3):
        for j in range(4):
            ys = slice(i * h // 3, (i + 1) * h // 3); xs = slice(j * w // 4, (j + 1) * w // 4)
            if (er[ys, xs] > 0.35).mean() < T['min_edge'] * 2: cells.append(None); continue
            cells.append(round(ncc(sr[ys, xs], sg[ys, xs]), 3))
    live = [c for c in cells if c is not None]
    cell_min = min(live) if live else None
    weak = None
    if live:
        k = cells.index(cell_min); weak = '%s-%s' % (('עליון', 'אמצע', 'תחתון')[k // 4], ('שמאל', 'שמאל-מרכז', 'ימין-מרכז', 'ימין')[k % 4])
    cr, satr = colorfulness(R); cg, satg = colorfulness(G)
    issues = []
    def add(level, msg): issues.append((level, msg))
    low = edge_frac < T['min_edge']
    if low: add('WARN', 'מעט מבנה ברינדור (%.2f%% קצוות) – ההשוואה חלשה' % (100 * edge_frac))
    if nb < T['ncc_best_fail']: add('WARN' if low else 'FAIL', 'אין התאמת קצוות (מיטבי %.2f < %.2f)' % (nb, T['ncc_best_fail']))
    elif nb < T['ncc_best_warn']: add('WARN', 'התאמת קצוות חלשה (מיטבי %.2f)' % nb)
    if nb >= T['ncc_best_fail']:
        if abs(sx / sy - 1) > T['scale_tol']: add('FAIL', 'פרופורציות שונו: רוחב ×%.2f, גובה ×%.2f' % (sx, sy))
        elif abs(sx - 1) > T['scale_tol']: add('FAIL', 'זום / חיתוך אחר: ×%.2f' % sx)
        fx, fy = abs(dx) / w, abs(dy) / h
        if max(fx, fy) > T['shift_fail']: add('FAIL', 'מסגור הוזז: %.1f%% לרוחב, %.1f%% לגובה' % (100 * dx / w, 100 * dy / h))
        elif max(fx, fy) > T['shift_warn']: add('WARN', 'מסגור הוזז מעט: %.1f%% לרוחב, %.1f%% לגובה' % (100 * dx / w, 100 * dy / h))
        dh = abs(hg - hr); dprof = abs(sh_y) / h
        if dprof > T['horizon_fail'] or (dh > T['horizon_fail'] and dprof > T['horizon_warn']):
            add('FAIL', 'קו האופק / הקווים האופקיים זזו: אופק %.1f%% ← %.1f%% מן הגובה, הזזת כלל הקווים %.1f%%' % (100 * hr, 100 * hg, 100 * sh_y / h))
        elif dh > T['horizon_fail'] or dprof > T['horizon_warn']:
            add('WARN', 'הקו האופקי הראשי שונה (%.1f%% ← %.1f%%; הזזת כלל הקווים %.1f%%)' % (100 * hr, 100 * hg, 100 * sh_y / h))
        if cell_min is not None and cell_min < T['cell_warn']: add('WARN', 'אזור שונה: %s (מתאם %.2f)' % (weak, cell_min))
    verdict = 'FAIL' if any(l == 'FAIL' for l, _ in issues) else 'WARN' if issues else 'PASS'
    # ציון 0–100: המתאם המיטבי, פחות קנסות על מתיחה, הזזה ואופק
    pen = 2.0 * (abs(sx - 1) + abs(sy - 1)) + 3.0 * (abs(dx) / w + abs(dy) / h) + 2.0 * abs(hg - hr)
    score = int(round(100 * max(0.0, min(1.0, nb / 0.75)) * max(0.0, 1 - pen)))
    return dict(verdict=verdict, structure_kept=verdict != 'FAIL', score=score, issues=['%s: %s' % x for x in issues],
                ncc_identity=round(ncc0, 3), ncc_best=round(nb, 3), stretch_x=sx, stretch_y=sy,
                shift_x_pct=round(100 * dx / w, 1), shift_y_pct=round(100 * dy / h, 1),
                horizon_render_pct=round(100 * hr, 1), horizon_gen_pct=round(100 * hg, 1),
                rows_profile_ncc=round(cy, 3), rows_profile_shift_pct=round(100 * sh_y / h, 1),
                cols_profile_ncc=round(cx, 3), cols_profile_shift_pct=round(100 * sh_x / w, 1),
                cells=cells, cell_min=cell_min, weak_cell=weak, edge_frac_render=round(edge_frac, 4),
                colorfulness_render=cr, colorfulness_gen=cg, saturation_render=satr, saturation_gen=satg,
                vivid_ratio=round(cg / cr, 2) if cr else None, work_size=list(size))


def line(name, r):
    return '%s %s ציון %d | קצוות: כמו שהן %.2f, מיטבי %.2f (רוחב ×%.2f, גובה ×%.2f, הזזה %+.1f%%/%+.1f%%) | אופק %.1f%%←%.1f%% | תא חלש %s | צבעוניות %.0f←%.0f (×%s)%s' % (
        r['verdict'], name, r['score'], r['ncc_identity'], r['ncc_best'], r['stretch_x'], r['stretch_y'], r['shift_x_pct'], r['shift_y_pct'],
        r['horizon_render_pct'], r['horizon_gen_pct'], ('%s %.2f' % (r['weak_cell'], r['cell_min'])) if r['cell_min'] is not None else '—',
        r['colorfulness_render'], r['colorfulness_gen'], r['vivid_ratio'], ('\n    ' + '\n    '.join(r['issues'])) if r['issues'] else '')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--render', required=True); ap.add_argument('--gen', action='append', required=True); ap.add_argument('--json')
    A = ap.parse_args()
    R = load(A.render); out = []; bad = 0
    for g in A.gen:
        r = compare(R, load(g)); r['gen'] = os.path.basename(g); r['render'] = os.path.basename(A.render); out.append(r)
        print(line(os.path.basename(g), r)); bad += r['verdict'] == 'FAIL'
    if A.json: json.dump(out, open(A.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('render_vs_gen_check: %d תמונות, FAIL %d' % (len(out), bad))
    sys.exit(1 if bad else 0)
