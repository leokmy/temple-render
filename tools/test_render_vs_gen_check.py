#!/usr/bin/env python3
# בדיקות ל-render_vs_gen_check.py (T-1218, הממציא, תחנה 4). הרצה: python3 -I tools/test_render_vs_gen_check.py
# תמונות סינתטיות בלבד (PIL) – "רינדור" של חצר עם בניין, עמודים, מזבח וכבש, ו"תמונות מחולל" שנגזרות ממנו. בלי bpy, בלי קבצים חיצוניים.
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_vs_gen_check as V

OK = FAIL = 0


def case(name, got, want=True):
    global OK, FAIL
    if got == want: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, 'got', got, 'want', want)


W, H = 960, 540


def scene(horizon=0.46, bw=1.0, bh=1.0, altar_dx=0, vivid=False, figures=0, seed=0, altar_w=1.0):
    """חצר: שמים, רצפה, חומה, בניין עם ארבעה עמודים ופתח, מזבח וכבש. vivid – צבעים חיים, מרקם ואור (כמו מחולל)."""
    rng = np.random.RandomState(seed)
    sky = (60, 120, 220) if vivid else (150, 165, 185); floor = (225, 190, 130) if vivid else (170, 165, 155)
    wall = (240, 215, 160) if vivid else (190, 185, 175); bld = (255, 235, 180) if vivid else (205, 200, 190)
    gold = (255, 190, 40) if vivid else (190, 170, 110); dark = (40, 25, 15) if vivid else (70, 65, 60)
    im = Image.new('RGB', (W, H), sky); d = ImageDraw.Draw(im)
    hy = int(H * horizon)
    d.rectangle([0, hy, W, H], fill=floor)
    d.rectangle([0, hy - 60, W, hy], fill=wall)                                   # חומה
    cx = W // 2; w2 = int(150 * bw); top = hy - int(230 * bh)
    d.rectangle([cx - w2, top, cx + w2, hy], fill=bld)                             # בניין
    d.rectangle([cx - w2, top, cx + w2, top + 26], fill=gold)                      # כותרת זהב
    d.rectangle([cx - int(40 * bw), hy - int(150 * bh), cx + int(40 * bw), hy], fill=dark)   # פתח
    for k in (-0.8, -0.45, 0.45, 0.8):
        x = cx + int(k * w2); d.rectangle([x - 7, top + 26, x + 7, hy], fill=wall)   # עמודים
    ax = 250 + altar_dx; aw = int(60 * altar_w)
    d.rectangle([ax - aw, hy + 60, ax + aw, hy + 150], fill=wall)                  # מזבח
    d.polygon([(ax + aw, hy + 150), (ax + aw, hy + 60), (ax + aw + 150, hy + 150)], fill=bld)   # כבש
    for i in range(figures):                                                       # דמויות קטנות שהמחולל מוסיף
        x = int(rng.uniform(0.55, 0.95) * W); y = int(rng.uniform(hy + 70, H - 60))
        d.rectangle([x - 6, y - 34, x + 6, y], fill=(250, 250, 245)); d.ellipse([x - 5, y - 46, x + 5, y - 34], fill=(200, 160, 120))
    if vivid:
        a = np.asarray(im, dtype=np.float64)
        yy, xx = np.mgrid[0:H, 0:W]
        a *= (0.75 + 0.45 * np.exp(-(((xx - 0.7 * W) / (0.6 * W)) ** 2 + ((yy - 0.2 * H) / (0.8 * H)) ** 2)))[..., None]   # אור שמש מצד אחד
        tex = np.asarray(Image.fromarray((rng.rand(H // 4, W // 4) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), dtype=np.float64)
        a += (tex[..., None] - 128) * 0.10                                                                                # מרקם אבן
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    return im


R = scene()
r_same = V.compare(R, R)
case('אותה תמונה: PASS, ציון ≥ 95, בלי מתיחה ובלי הזזה', (r_same['verdict'], r_same['score'] >= 95, r_same['stretch_x'], r_same['stretch_y'], r_same['shift_x_pct'], r_same['shift_y_pct']),
     ('PASS', True, 1.0, 1.0, 0.0, 0.0))
g_good = scene(vivid=True, figures=5, seed=3)
r_good = V.compare(R, g_good)
case('מחולל נאמן (צבע חי, אור, מרקם, 5 דמויות): PASS, המבנה נשמר, בלי מתיחה', (r_good['verdict'], r_good['structure_kept'], r_good['stretch_x'], r_good['stretch_y']), ('PASS', True, 1.0, 1.0))
case('מחולל נאמן: התמונה חיה יותר מן הרינדור (צבעוניות ×≥2)', r_good['vivid_ratio'] >= 2.0)
case('מחולל נאמן באותו ציון בכמה זרעים (PASS ×4)', [V.compare(R, scene(vivid=True, figures=4, seed=s))['verdict'] for s in (1, 2, 5, 8)], ['PASS'] * 4)
case('גודל ויחס אחרים (1024×1024 חתוך מן המרכז אינו נכשל על גודל): מחולל נאמן ב-1280×720 – PASS', V.compare(R, g_good.resize((1280, 720)))['verdict'], 'PASS')
# מתיחה לרוחב של כל התמונה (פרופורציות שונו)
g_wide = g_good.resize((int(W * 1.2), H)).crop((int(W * 0.1), 0, int(W * 0.1) + W, H))
r_wide = V.compare(R, g_wide)
case('כל התמונה נמתחה לרוחב ×1.2: FAIL "פרופורציות שונו", המתיחה שנמצאה 1.15–1.25 לרוחב ו-1.0 לגובה',
     (r_wide['verdict'], any('פרופורציות' in i for i in r_wide['issues']), 1.15 <= r_wide['stretch_x'] <= 1.25, r_wide['stretch_y']), ('FAIL', True, True, 1.0))
g_tall = g_good.resize((W, int(H * 1.2))).crop((0, int(H * 0.1), W, int(H * 0.1) + H))
r_tall = V.compare(R, g_tall)
case('נמתחה לגובה ×1.2: FAIL "פרופורציות שונו"', (r_tall['verdict'], any('פרופורציות' in i for i in r_tall['issues']), 1.15 <= r_tall['stretch_y'] <= 1.25), ('FAIL', True, True))
g_zoom = g_good.resize((int(W * 1.15), int(H * 1.15))).crop((int(W * 0.075), int(H * 0.075), int(W * 0.075) + W, int(H * 0.075) + H))
r_zoom = V.compare(R, g_zoom)
case('זום ×1.15 (חיתוך אחר): FAIL "זום"', (r_zoom['verdict'], any('זום' in i for i in r_zoom['issues'])), ('FAIL', True))
# הבניין עצמו רחב ונמוך יותר (המחולל שינה את פרופורציות המבנה, המסגור נשאר)
r_bld = V.compare(R, scene(vivid=True, bw=1.35, bh=0.75, seed=3))
case('הבניין רחב ×1.35 ונמוך ×0.75: לא PASS, והציון נמוך משל המחולל הנאמן ב-15 נקודות לפחות', (r_bld['verdict'] != 'PASS', r_good['score'] - r_bld['score'] >= 15), (True, True))
# קו האופק זז
r_hor = V.compare(R, scene(vivid=True, horizon=0.58, seed=3))
case('קו האופק ירד מ-46% ל-58%: FAIL על קו האופק', (r_hor['verdict'], any('אופק' in i and i.startswith('FAIL') for i in r_hor['issues'])), ('FAIL', True))
case('קו האופק: נמדד נכון ברינדור (46%±3) ', abs(r_same['horizon_render_pct'] - 46) <= 3)
# מסגור הוזז
g_shift = Image.new('RGB', (W, H)); g_shift.paste(g_good, (int(W * 0.08), 0))
r_shift = V.compare(R, g_shift)
case('המסגור הוזז 8% ימינה: FAIL "מסגור הוזז", ההזזה שנמצאה 7–9%', (r_shift['verdict'], any('מסגור' in i for i in r_shift['issues']), 7 <= r_shift['shift_x_pct'] <= 9), ('FAIL', True, True))
# תמונה אחרת לגמרי
rng = np.random.RandomState(7)
other = Image.new('RGB', (W, H), (90, 140, 200)); d = ImageDraw.Draw(other)
for i in range(14):
    x, y = rng.randint(0, W), rng.randint(0, H); d.ellipse([x - 90, y - 60, x + 90, y + 60], fill=tuple(int(v) for v in rng.randint(40, 255, 3)))
r_other = V.compare(R, other)
case('תמונה אחרת לגמרי: FAIL, ציון < 40', (r_other['verdict'], r_other['score'] < 40), ('FAIL', True))
# שינוי מקומי: המזבח זז ורחב פי שניים – התא החלש הוא באזור המזבח (שמאל, למטה)
r_alt = V.compare(R, scene(vivid=True, altar_dx=-110, altar_w=2.0, seed=3))
case('המזבח זז והורחב: התא החלש בצד שמאל, ונמוך מן התא החלש של המחולל הנאמן', ('שמאל' in (r_alt['weak_cell'] or ''), r_alt['cell_min'] < r_good['cell_min']), (True, True))
# סדר הציונים: נאמן > מבנה שונה > תמונה אחרת
case('סדר הציונים: זהה ≥ נאמן > בניין שונה ≥ תמונה אחרת', r_same['score'] >= r_good['score'] > r_bld['score'] >= r_other['score'])
# רינדור כהה בלי מבנה – אזהרה ולא FAIL
blank = Image.new('RGB', (W, H), (8, 8, 10))
r_blank = V.compare(blank, g_good)
case('רינדור חשוך בלי קצוות: "מעט מבנה", לא FAIL', (r_blank['verdict'], any('מעט מבנה' in i for i in r_blank['issues'])), ('WARN', True))
case('הפלט בשורה אחת כולל פסיקה וציון', V.line('x.jpg', r_good).startswith('PASS x.jpg ציון'))
print('INFO נאמן: ציון %d, כמו שהן %.2f; בניין שונה: %d (%s); אופק: %d; אחר: %d' % (r_good['score'], r_good['ncc_identity'], r_bld['score'], r_bld['verdict'], r_hor['score'], r_other['score']))
print('%d/%d' % (OK, OK + FAIL)); sys.exit(1 if FAIL else 0)
