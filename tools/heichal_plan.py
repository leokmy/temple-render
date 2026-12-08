#!/usr/bin/env python3
# heichal_plan.py – "תכנית ההיכל וכליו": מבט-על בקנה מידה, ממקורות ומהמודל, עם בדיקה הלכתית (סוכן ד, 8.12.2026 אחה"צ).
#
# מה זה עושה:
#   1. מצייר תכנית מבט-על של ההיכל, אמה טרקסין וקודש הקודשים בקנה מידה (אמה = PX פיקסלים), בגופן BA Vilna, ריווח 0.2.
#      כל מידה שמצוירת נלקחת מ-data/measures.json (מזהה M0xx) או מפסוק/משנה שמצוינים בטבלת VESSELS למטה –
#      ולצד כל קו מידה כתוב המקור. אין במפה מספר בלי מקור; מה שהוא החלטת עיצוב – כתוב "החלטת עיצוב".
#   2. קורא מהמודל (work/model.blend, דרך bpy, קריאה בלבד – לעולם לא שומר) את תיבות הגבול של הכלים:
#      מנורה, שולחן, מזבח הזהב – ומצייר את טביעת הרגל האמיתית שלהם על התכנית.
#      כלי שחסר במודל מצויר כ"רוח" מקווקווה במקום שהמקור מחייב, עם התווית "חסר במודל".
#   3. מריץ בדיקות הלכתיות על המיקום והמידות ומדפיס PASS/FAIL/MISSING (וגם --json), ומצייר אותן בלוח הבדיקות שבתמונה.
#      קוד יציאה 1 אם יש FAIL (MISSING אינו כישלון – הכלי עוד לא נבנה).
#
# שימוש:
#   python3 -I tools/heichal_plan.py --blend work/model.blend --out work/out/heichal_plan.png [--json work/out/heichal_plan.json]
#   python3 -I tools/heichal_plan.py --objects objs.json --out plan.png     # בלי bpy: {"שם אובייקט": [[minx,miny,minz],[maxx,maxy,maxz]], ...}
#   python3 -I tools/heichal_plan.py --out plan.png                          # תכנית מקורות בלבד (כל הכלים כ"רוח")
#   דגלים: --font F.ttf  --tracking 0.2  --width 1920  --catalog data/measures.json  --dump-objects objs.json
#
# מערכת הצירים (כמו במודל): x = מזרח (+) / מערב (-), y = צפון (+) / דרום (-), z = גובה. אמה = יחידה אחת.
#   פני מערב של הפרוכת החיצונה x=-171 (M057), כותל דרום פנימי y=35 (M060), ומשם אורך 40 (M053) ורוחב 20 (M054).
import os, sys, json, glob, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[1:]
def arg(k, d=None): return a[a.index(k) + 1] if k in a else d
OUT = arg('--out', os.path.join(ROOT, 'work', 'out', 'heichal_plan.png'))
JSONOUT = arg('--json'); BLEND = arg('--blend'); OBJS = arg('--objects'); DUMP = arg('--dump-objects')
CAT = arg('--catalog', os.path.join(ROOT, 'data', 'measures.json'))
FONT = arg('--font'); TRK = arg('--tracking'); WIDTH = int(arg('--width', 1920))

# ---------------- קטלוג המידות ----------------
MS = {m['id']: m for m in json.load(open(CAT, encoding='utf-8'))}
def mv(i): return float(MS[i]['value_amot'])
def msrc(i):
    m = MS[i]; s = m.get('source') or ''
    if m.get('rambam') and m['rambam'] not in s: s += '; רמב"ם ' + m['rambam']
    return s

X_W = mv('M057')                 # פני מערב של 40 האמות (פרוכת חיצונה)
L = mv('M053'); Wd = mv('M054')  # 40 × 20
X_E = X_W + L                    # -131
Y_S = mv('M060'); Y_N = Y_S + Wd # 35 .. 55
Y_C = (Y_S + Y_N) / 2
WALL = mv('M052')                # כותל ההיכל 6
TRAK = mv('M058'); DVIR = mv('M061')
X_MID = X_W + L / 2              # חצי הבית (M067)
OFF_M = mv('M065'); OFF_S = mv('M066')

# כלי ההיכל: שם אובייקט במודל (הזהב), מידות מהמקור, ומיקום "רוח" כשחסר.
# x של הרוח (מזרח-מערב בתוך החצי המערבי) – החלטת עיצוב, לא מקור; y – מהמקור.
VESSELS = [
    dict(key='shulchan', he='השולחן', obj='shulchan__m_e0a82a_0.90_0.24_', size=(2, 1), size_src='שמות כה,כג: "אמתים ארכו ואמה רחבו"',
         ghost=(X_MID - 6, Y_N - OFF_S), ghost_axis='x'),
    dict(key='menorah', he='המנורה', obj='menorah__m_e0a82a_0.90_0.24_', size=None, size_src='גובה 18 טפחים – מנחות כח,ב (לא נבדק כאן)',
         ghost=(X_MID - 6, Y_S + OFF_M), ghost_axis='y'),
    dict(key='mzahav', he='מזבח הזהב', obj='mzahav__m_e0a82a_0.90_0.24_', size=(5 / 6, 5 / 6), size_src='שמות ל,ב: "אמה ארכו ואמה רחבו" – באמה בת 5 טפחים (כלים יז,י; מנחות צז,ב; M127): 5×5 טפחים',
         ghost=(X_MID - 4, Y_C), ghost_axis='x'),
]

# ---------------- קריאת המודל ----------------
def boxes_from_blend(path):
    import bpy
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=path)   # קריאה בלבד; אין save בשום מקום בקובץ הזה
    out = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = [min(v[i] for v in bb) for i in range(3)]; mx = [max(v[i] for v in bb) for i in range(3)]
        if mx[0] > -200 and mn[0] < -120 and mn[1] < 62 and mx[1] > 28 and mn[2] < 30:   # רק סביבת ההיכל
            out[o.name] = [mn, mx, bool(o.hide_render)]
    return out

BOX = {}
if BLEND: BOX = boxes_from_blend(BLEND)
elif OBJS: BOX = json.load(open(OBJS, encoding='utf-8'))
if DUMP: json.dump(BOX, open(DUMP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
SRC_MODE = 'model' if BOX else 'sources-only'

def vbox(v):
    b = BOX.get(v['obj'])
    if b is None:   # גם וריאנטים בשם (shulchan_*, mzahav.001 ...)
        for k, bb in BOX.items():
            if k.split('__')[0].split('.')[0].lower().startswith(v['key']) and 'e0a82a' in k: b = bb; break
    if b is None or (len(b) > 2 and b[2]): return None
    return b[0], b[1]

# ---------------- בדיקות ----------------
CHECKS = []
def chk(name, ok, detail, src, status=None):
    CHECKS.append(dict(name=name, status=status or ('PASS' if ok else 'FAIL'), detail=detail, src=src))

def f2(x): return ('%d' % round(x)) if abs(x - round(x)) < 0.01 else ('%.2f' % x).rstrip('0').rstrip('.')
TOL = 0.15
found = {}
for v in VESSELS:
    b = vbox(v); found[v['key']] = b
    if b is None:
        chk(v['he'] + ' – קיים במודל', False, 'חסר במודל', msrc('M067'), status='MISSING'); continue
    mn, mx = b; cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
    chk(v['he'] + ' בחצי המערבי', mx[0] <= X_MID + 1e-6 and mn[0] >= X_W, 'קצהו המזרחי %s אמות מהפרוכת, חצי הבית %s' % (f2(mx[0] - X_W), f2(X_MID - X_W)), msrc('M067'))
    if v['size']:
        dx, dy = mx[0] - mn[0], mx[1] - mn[1]; want = sorted(v['size']); got = sorted([dx, dy])
        chk(v['he'] + ' – מידות', all(abs(g - w) <= 0.06 for g, w in zip(got, want)), '%s×%s (נדרש %s×%s)' % (f2(dx), f2(dy), f2(v['size'][0]), f2(v['size'][1])), v['size_src'])
for key, wall, off, mid in [('shulchan', Y_N, OFF_S, 'M066'), ('menorah', Y_S, OFF_M, 'M065')]:
    b = found.get(key)
    if b:
        cy = (b[0][1] + b[1][1]) / 2; d = abs(wall - cy)
        chk(('השולחן משוך מכותל צפון' if key == 'shulchan' else 'המנורה משוכה מכותל דרום'), abs(d - off) <= TOL,
            'מרכז %s אמות מהכותל (נדרש %s)' % (f2(d), f2(off)), msrc(mid))
if found.get('menorah'):
    mn, mx = found['menorah']
    chk('נרות המנורה צפון-דרום', (mx[1] - mn[1]) > (mx[0] - mn[0]), 'צפון-דרום %s > מזרח-מערב %s' % (f2(mx[1] - mn[1]), f2(mx[0] - mn[0])), msrc('M068'))
if found.get('mzahav'):
    mn, mx = found['mzahav']; cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
    chk('מזבח הזהב ממוצע בין השולחן למנורה', abs(cy - Y_C) <= 0.5, 'מרכז %s אמות מציר ההיכל' % f2(abs(cy - Y_C)), 'יומא לג,ב; מנחות צח,ב')
    others = [((found[k][0][0] + found[k][1][0]) / 2) for k in ('shulchan', 'menorah') if found.get(k)]
    if others:
        chk('מזבח הזהב משוך כלפי חוץ (מזרחה)', cx >= max(others) - 1e-6, 'מזבח %s אמות מהפרוכת, שולחן/מנורה %s' % (f2(cx - X_W), f2(max(others) - X_W)), 'יומא לג,ב ("ממוצע ומשוך כלפי חוץ")')

# ---------------- ציור ----------------
from PIL import Image, ImageDraw, ImageFont

def find_font():
    if FONT: return FONT, FONT, float(TRK or (0.2 if 'vilna' in FONT.lower() else 0))
    for d in [os.path.join(ROOT, 'work', 'fonts'), os.path.join(os.getcwd(), 'work', 'fonts'), os.path.expanduser('~/.fonts'), '/usr/share/fonts']:
        if not os.path.isdir(d): continue
        fs = sorted(f for f in glob.glob(d + '/**/*', recursive=True) if 'vilna' in os.path.basename(f).lower()
                    and 'title' not in os.path.basename(f).lower() and 'hollow' not in os.path.basename(f).lower() and f.lower().endswith(('.ttf', '.otf')))
        if fs:
            def pick(*p):
                for q in p:
                    c = [f for f in fs if q in os.path.basename(f).lower()]
                    if c: return c[0]
                return fs[0]
            return pick('bold', 'medium', 'regular'), pick('medium', 'regular', 'bold'), float(TRK or 0.2)
    dj = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    return dj, dj.replace('-Bold', ''), float(TRK or 0)
FP1, FP2, TRACK = find_font()

def is_rtl(ch): return '֐' <= ch <= '׿'
def vis(s):
    """סדר תצוגה פשוט (כיוון בסיס ימין-לשמאל): רצפי ספרות/לטינית נשמרים בסדרם, השאר מתהפך, סוגריים מתחלפים."""
    n = len(s); cls = []
    for k, ch in enumerate(s):
        if is_rtl(ch): cls.append('R')
        elif ch.isascii() and ch.isalnum(): cls.append('L')
        elif ch in '-−' and k + 1 < n and s[k + 1].isdigit(): cls.append('L')
        else: cls.append('N')
    for k in range(n):   # ניטרלי בין שני L (כמו 2.5, 2×1, -157) – L
        if cls[k] == 'N':
            l = next((cls[m] for m in range(k - 1, -1, -1) if cls[m] != 'N'), 'R')
            r = next((cls[m] for m in range(k + 1, n) if cls[m] != 'N'), 'R')
            if l == r == 'L' and s[k] in '.,×:/_' : cls[k] = 'L'
            else: cls[k] = 'R'
    out, k = [], 0
    while k < n:
        m = k
        while m < n and cls[m] == cls[k]: m += 1
        seg = s[k:m]; out.append(seg if cls[k] == 'L' else seg[::-1].translate(str.maketrans('()[]', ')(][')))
        k = m
    return ''.join(reversed(out))

S = WIDTH / 1920.0
def F(sz, sub=False): return ImageFont.truetype(FP2 if sub else FP1, max(9, int(sz * S)))
def tw(s, f): s = vis(s); return sum(f.getlength(ch) for ch in s) + TRACK / 10 * f.size * max(0, len(s) - 1)
def dtext(dr, xy, s, f, fill, anchor='l'):
    x, y = xy; w = tw(s, f)
    if anchor == 'r': x -= w
    elif anchor == 'c': x -= w / 2
    for ch in vis(s):
        dr.text((x, y), ch, font=f, fill=fill); x += f.getlength(ch) + TRACK / 10 * f.size

W, H = WIDTH, int(WIDTH * 9 / 16)
BG = (212, 199, 172); INK = (52, 40, 28); GOLD = (196, 150, 40); STONE = (178, 164, 140); RED = (170, 40, 30); GREEN = (40, 120, 60); BLUE = (40, 70, 140)
im = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(im)

# קנה מידה: מ-x=-194 (קצת מערבית לדביר) עד -123 (מזרחית לכותל המזרחי)
VX0, VX1 = X_W - TRAK - DVIR - 2.5, X_E + WALL + 2.5
VY0, VY1 = Y_S - WALL - 3.5, Y_N + WALL + 2
PX = min((W - 420 * S) / (VX1 - VX0), (H - 150 * S - 250 * S) / (VY1 - VY0))
OX = 150 * S; OY = 150 * S
def P(x, y): return (OX + (x - VX0) * PX, OY + (VY1 - y) * PX)
def rect(x0, y0, x1, y1, **k):
    (a0, b0), (a1, b1) = P(x0, y0), P(x1, y1); dr.rectangle([min(a0, a1), min(b0, b1), max(a0, a1), max(b0, b1)], **k)
def dashed(p, q, fill, w=2, dash=10):
    (x0, y0), (x1, y1) = p, q; n = max(1, int(math.hypot(x1 - x0, y1 - y0) / dash))
    for i in range(0, n, 2):
        t0, t1 = i / n, min(1, (i + 1) / n)
        dr.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=fill, width=w)
def dashrect(x0, y0, x1, y1, fill, w=2):
    for p, q in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]: dashed(P(*p), P(*q), fill, w, 8 * S)

# כותרת
FT, FL, FS, FX = F(52), F(26), F(19, True), F(17, True)
dtext(dr, (W - 60 * S, 26 * S), 'ההיכל וכליו – תכנית מבט על', FT, INK, 'r')
dtext(dr, (W - 60 * S, 92 * S), 'קנה מידה באמות · כל מידה עם מקורה · מקור הנתונים: ' + ('מודל v' + open(os.path.join(ROOT, 'models', 'VERSION')).read().strip().lstrip('v') if SRC_MODE == 'model' and os.path.exists(os.path.join(ROOT, 'models', 'VERSION')) else 'מקורות בלבד'), FS, INK, 'r')

# כתלים: כותל ההיכל 6 (M052) בצפון ובדרום, ובמזרח עם פתח
TB = STONE
rect(X_W - TRAK - DVIR, Y_N, X_E + WALL, Y_N + WALL, fill=TB)
rect(X_W - TRAK - DVIR, Y_S - WALL, X_E + WALL, Y_S, fill=TB)
rect(X_W - TRAK - DVIR - 2, Y_S - WALL, X_W - TRAK - DVIR, Y_N + WALL, fill=TB)   # כותל מערבי (ציורי)
DOOR = 10.0  # פתחו של היכל רחבו עשר אמות – מידות ד,א
rect(X_E, Y_N, X_E + WALL, Y_C + DOOR / 2, fill=TB); rect(X_E, Y_S, X_E + WALL, Y_C - DOOR / 2, fill=TB)
# רצפות
rect(X_W, Y_S, X_E, Y_N, fill=(226, 215, 192), outline=INK, width=2)
rect(X_W - TRAK - DVIR, Y_S, X_W - TRAK, Y_N, fill=(218, 205, 180), outline=INK, width=2)
# חצי ההיכל המערבי (M067) – הצללה
rect(X_W, Y_S, X_MID, Y_N, fill=(222, 206, 172))
dashed(P(X_MID, Y_S), P(X_MID, Y_N), BLUE, 2, 12 * S)
dtext(dr, (P(X_MID, Y_N)[0] - 8 * S, P(X_MID, Y_C - 2.2)[1]), 'חצי הבית ולפנים – כאן הכלים', FX, BLUE, 'r')
dtext(dr, (P(X_MID, Y_N)[0] - 8 * S, P(X_MID, Y_C - 2.2)[1] + 24 * S), msrc('M067'), FX, BLUE, 'r')
# שתי הפרוכות באמה טרקסין (M058); החיצונה פתוחה בדרום, הפנימית בצפון (M060, יומא ה,א)
x1, x2 = P(X_W - TRAK, 0)[0], P(X_W, 0)[0]
dr.line([P(X_W, Y_S + 1.6), P(X_W, Y_N)], fill=RED, width=max(3, int(4 * S)))
dr.line([P(X_W - TRAK, Y_S), P(X_W - TRAK, Y_N - 1.6)], fill=RED, width=max(3, int(4 * S)))
# מסלול הכהן הגדול בין הפרוכות (יומא ה,א) – רמז בלבד
dashed(P(X_W - 0.5, Y_S + 0.8), P(X_W - 0.5, Y_N - 0.8), (150, 90, 80), 1, 6 * S)
dtext(dr, P(X_W - TRAK - DVIR / 2, Y_C + 1.2), 'קודש הקודשים', F(30), INK, 'c')
dtext(dr, P(X_W - TRAK - DVIR / 2, Y_C - 1.4), 'עשרים על עשרים – ' + msrc('M061'), FX, INK, 'c')
dtext(dr, P(X_E - 6, Y_C + 0.9), 'ההיכל', F(34), INK, 'c')

# קווי מידה
def dim_h(xa, xb, y, text, src, col=INK, below=False):
    pa, pb = P(xa, y), P(xb, y); dr.line([pa, pb], fill=col, width=2)
    for p in (pa, pb): dr.line([(p[0], p[1] - 8 * S), (p[0], p[1] + 8 * S)], fill=col, width=2)
    yy = pa[1] + (6 * S if below else -50 * S)
    dtext(dr, ((pa[0] + pb[0]) / 2, yy), text, FL, col, 'c'); dtext(dr, ((pa[0] + pb[0]) / 2, yy + 27 * S), src, FX, col, 'c')
def dim_v(x, ya, yb, text, src, col=INK, left=True):
    pa, pb = P(x, ya), P(x, yb); dr.line([pa, pb], fill=col, width=2)
    for p in (pa, pb): dr.line([(p[0] - 8 * S, p[1]), (p[0] + 8 * S, p[1])], fill=col, width=2)
    xx = pa[0] + (-12 * S if left else 12 * S); ym = (pa[1] + pb[1]) / 2 - 22 * S
    dtext(dr, (xx, ym), text, FL, col, 'r' if left else 'l'); dtext(dr, (xx, ym + 27 * S), src, FX, col, 'r' if left else 'l')

dim_h(X_W, X_E, Y_N + WALL + 0.4, 'אורך ההיכל %s אמה' % f2(L), msrc('M053'))
dim_h(X_W - TRAK - DVIR, X_W - TRAK, Y_N + WALL + 0.4, 'קודש הקודשים %s' % f2(DVIR), msrc('M061'))
dim_h(X_W - TRAK - 0.0, X_W, Y_S - WALL - 0.4, 'אמה טרקסין %s' % f2(TRAK), msrc('M058'), RED, below=True)
dim_v(X_E + WALL + 6, Y_S, Y_N, 'רוחב %s' % f2(Wd), msrc('M054'), left=False)
dim_h(X_E, X_E + WALL, Y_S - WALL - 0.4, 'כותל %s' % f2(WALL), msrc('M052'), below=True)
dim_v(X_E + 3, Y_C - DOOR / 2, Y_C + DOOR / 2, 'פתח 10', 'מידות ד,א', left=False)

# קווי 2.5 אמות מהכתלים (M065/M066)
for y, txt, mid in [(Y_N - OFF_S, 'שולחן: 2.5 אמות מכותל צפון', 'M066'), (Y_S + OFF_M, 'מנורה: 2.5 אמות מכותל דרום', 'M065')]:
    dashed(P(X_W + 0.3, y), P(X_MID + 2.5, y), GREEN, 2, 10 * S)
    pa = P(X_MID + 2.7, y); dtext(dr, (pa[0], pa[1] - 13 * S), txt + ' – ' + msrc(mid), FX, GREEN, 'l')

# הכלים
for v in VESSELS:
    b = found.get(v['key'])
    if b:
        mn, mx = b; rect(mn[0], mn[1], mx[0], mx[1], fill=GOLD, outline=INK, width=2)
        if v['key'] == 'menorah':   # שבעה נרות לאורך ציר הנרות
            ax_y = (mx[1] - mn[1]) >= (mx[0] - mn[0]); cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
            for i in range(7):
                t = -0.45 + 0.15 * i
                p = P(cx, mn[1] + (mx[1] - mn[1]) * (t + 0.5)) if ax_y else P(mn[0] + (mx[0] - mn[0]) * (t + 0.5), cy)
                r = 4 * S; dr.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(250, 210, 90), outline=INK)
        lab, col = v['he'], INK; cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
    else:
        gx, gy = v['ghost']; sx, sy = (v['size'] or (1.2, 2.2 if v['ghost_axis'] == 'y' else 1.2))
        if v['size'] and v['ghost_axis'] == 'x': sx, sy = max(v['size']), min(v['size'])
        dashrect(gx - sx / 2, gy - sy / 2, gx + sx / 2, gy + sy / 2, RED, 2)
        lab, col, cx, cy = v['he'] + ' – חסר במודל', RED, gx, gy
    if v['key'] == 'mzahav' or not b and v['key'] == 'mzahav': q = P(cx + 1.2, cy); dtext(dr, (q[0], q[1] - 14 * S), lab, F(22), col, 'l')
    else:
        q = P(cx + 1.6, cy + (-1.6 if cy > Y_C else 1.6)); dtext(dr, (q[0], q[1] - 14 * S), lab, F(22), col, 'l')

# חץ צפון וסרגל
nx, ny = W - 90 * S, OY + 40 * S
dr.polygon([(nx, ny - 30 * S), (nx - 12 * S, ny + 6 * S), (nx + 12 * S, ny + 6 * S)], fill=INK)
dtext(dr, (nx, ny + 10 * S), 'צפון', FX, INK, 'c')
dr.line([(nx - 22 * S, ny + 48 * S), (nx + 22 * S, ny + 48 * S)], fill=INK, width=3)
dr.polygon([(nx + 30 * S, ny + 48 * S), (nx + 18 * S, ny + 41 * S), (nx + 18 * S, ny + 55 * S)], fill=INK)
dtext(dr, (nx, ny + 58 * S), 'מזרח', FX, INK, 'c')
sx0, sy0 = OX, 70 * S
dr.rectangle([sx0, sy0, sx0 + 5 * PX, sy0 + 8 * S], fill=INK)
dtext(dr, (sx0 + 5 * PX + 10 * S, sy0 - 10 * S), '5 אמות', FX, INK, 'l')

# לוח הבדיקות
by = P(0, VY0)[1] + 6 * S
dtext(dr, (W - 60 * S, by), 'בדיקה הלכתית של המודל', FL, INK, 'r'); by += 36 * S
col_w = (W - 120 * S) / 2; FC = F(18, True)
for i, c in enumerate(CHECKS):
    colx = W - 60 * S - (i % 2) * col_w; yy = by + (i // 2) * 30 * S
    colr = {'PASS': GREEN, 'FAIL': RED, 'MISSING': (150, 110, 40)}[c['status']]
    r = 8 * S; cxm, cym = colx - r, yy + 12 * S
    dr.ellipse([cxm - r, cym - r, cxm + r, cym + r], fill=colr)
    if c['status'] == 'PASS': dr.line([(cxm - 4 * S, cym), (cxm - 1 * S, cym + 4 * S), (cxm + 5 * S, cym - 4 * S)], fill=BG, width=max(2, int(2 * S)))
    else: dr.line([(cxm - 4 * S, cym - 4 * S), (cxm + 4 * S, cym + 4 * S)], fill=BG, width=2); dr.line([(cxm - 4 * S, cym + 4 * S), (cxm + 4 * S, cym - 4 * S)], fill=BG, width=2)
    s = '%s – %s (%s)' % (c['name'], c['detail'], c['src'])
    while tw(s, FC) > col_w - 40 * S and len(s) > 10: s = s[:-2]
    dtext(dr, (colx - 2 * r - 8 * S, yy), s, FC, INK, 'r')

dtext(dr, (W - 60 * S, H - 30 * S), 'מיקום הכלים במזרח-מערב בתוך החצי המערבי – החלטת עיצוב; השיעור 2.5 אמות נמדד למרכז הכלי (כמו measure_guard)', F(15, True), INK, 'r')
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
im.save(OUT, quality=92)

for c in CHECKS: print('%-7s %s | %s | %s' % (c['status'], c['name'], c['detail'], c['src']))
print('font:', os.path.basename(FP1), '+', os.path.basename(FP2), 'tracking', TRACK, '| mode', SRC_MODE, '| out', OUT)
if JSONOUT:
    json.dump(dict(out=OUT, mode=SRC_MODE, font=os.path.basename(FP1), tracking=TRACK, checks=CHECKS,
                   vessels={k: (None if b is None else [list(b[0]), list(b[1])]) for k, b in found.items()}),
              open(JSONOUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.exit(1 if any(c['status'] == 'FAIL' for c in CHECKS) else 0)
