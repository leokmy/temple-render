#!/usr/bin/env python3
# heichal_section.py – T-185: חתך-גובה של ההיכל וכליו, נמדד מן המודל (הממציא, 8.12.2026).
#
# חתך רוחב (צפון-דרום) במבט מערבה: צפון מימין. שני לוחות:
#   א. ההיכל כולו: רצפה, תקרה, אטם, גובה הבית – נמדדים בקרני ray_cast במודל (לא מתיבות גבול).
#   ב. הגדלה של הכלים: מנורה, מזבח הזהב, שולחן – הגובה נמדד מתיבת הגבול של האובייקט ב-bpy.
# כל קו מידה: המספר שנמדד, הערך ב-data/measures.json (M###) והמקור. סטייה מעל הסף – אדום ו-FAIL.
#
# שימוש:
#   python3 -I tools/heichal_section.py --blend work/model.blend --out work/drawings/heichal_section  [--json X.json]
#   (נוצרים <out>.svg ו-<out>.png; קוד יציאה 1 אם יש FAIL)
# הסף: כלים 0.05 אמה (פחות משליש טפח); בניין 0.1 אמה.
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import Catalog, Checks, SVG, COL, f2, tef, legend_checks, open_model, model_version, argv_get, ROOT

a = sys.argv[1:]
OUT = argv_get(a, '--out', os.path.join(ROOT, 'work', 'drawings', 'heichal_section'))
JS = argv_get(a, '--json')
CAT = Catalog(argv_get(a, '--catalog'))
M, MODE = open_model(argv_get(a, '--blend'), argv_get(a, '--objects'))
TOL_V, TOL_B = 0.05, 0.10

# ---------------- מדידה ----------------
Y_S = CAT.v('M060'); WD = CAT.v('M054'); Y_N = Y_S + WD; WALL = CAT.v('M052')
X_W = CAT.v('M057'); X_MID = X_W + CAT.v('M053') / 2
XS = X_MID - 10          # מקום החתך/הקרן: בחצי המערבי, מזרחה לכלים
YC = (Y_S + Y_N) / 2
meas = dict(floor=None, ceil=None, roof=None)
if MODE == 'model':
    up = M.ray((XS, YC, CAT.v('M042') + 0.5), (0, 0, 1))
    dn = M.ray((XS, YC, CAT.v('M042') + 0.5), (0, 0, -1))
    top = M.ray((XS, YC, 400), (0, 0, -1), skip=('smoke', 'part__', 'city', 'ground'))
    if dn: meas['floor'] = dn[0][1][2]
    if up: meas['ceil'] = up[0][1][2]; meas['ceil_obj'] = up[0][0]
    if top: meas['roof'] = top[0][1][2]; meas['roof_obj'] = top[0][0]

VES = [  # מפתח, שם, תחילית אובייקט, מזהה מידה לגובה
    dict(key='menorah', he='המנורה', pre='menorah__m_e0a82a', mid='M088', why='גובה 18 טפחים'),
    dict(key='mzahav', he='מזבח הזהב', pre='mzahav__m_e0a82a', mid='M127', why='אמתים קומתו כולל הקרנות – באמה בת 5 טפחים: 10 טפחים (כלים יז,י)'),
    dict(key='shulchan', he='השולחן', pre='shulchan__m_e0a82a', mid='M095', why='אמה וחצי קומתו (9 טפחים)'),
]
for v in VES:
    n = M.find(v['pre']) if M else None
    v['obj'] = n; v['box'] = M.box(n) if n else None
lamps = M.box(M.find('menorah_lamps')) if M and M.find('menorah_lamps') else None

C = Checks('heichal_section')
fl = meas['floor']; FLOOR = fl if fl is not None else CAT.v('M042')
C.measure('S1', 'רצפת ההיכל – גובה מוחלט', fl, CAT.v('M042'), TOL_B, 'M042', CAT.src('M042'))
C.measure('S2', 'גובה ההיכל מבפנים (רצפה עד תקרה)', None if meas['ceil'] is None or fl is None else meas['ceil'] - fl, CAT.v('M055'), TOL_B, 'M055', CAT.src('M055'),
          note='נמדד בקרן אנכית במרכז ההיכל; פגיעה ראשונה בתקרה: %s' % meas.get('ceil_obj'))
atam_base = CAT.v('M042') - CAT.v('M050')
C.measure('S3', 'גובה הבית מן האטם ועד הגג', None if meas['roof'] is None else meas['roof'] - atam_base, CAT.v('M049'), TOL_B, 'M049', CAT.src('M049') + '; אטם 6 – ' + CAT.src('M050'),
          note='בסיס האטם = רצפת ההיכל פחות 6 (M050) = %s' % f2(atam_base))
for i, v in enumerate(VES):
    b = v['box']
    h = None if b is None else b[1][2] - b[0][2]
    v['h'] = h
    it = C.measure('S%d' % (4 + i), v['he'] + ' – גובה', h, CAT.v(v['mid']), TOL_V, v['mid'], CAT.src(v['mid']),
                   note='%s; נמדד %s' % (v['why'], '—' if h is None else tef(h)))
    if b is not None:
        C.measure('S%db' % (4 + i), v['he'] + ' – עומד על הרצפה', b[0][2] - FLOOR, 0.0, TOL_V, 'M042', CAT.src('M042'))
if lamps and VES[0]['box']:
    C.flag('S7', 'נרות המנורה מעל הגובה', True, 'הנרות מגיעים עד %s מעל הרצפה (%s); 18 הטפחים נמדדו לגוף המנורה' % (f2(lamps[1][2] - FLOOR), tef(lamps[1][2] - FLOOR)),
           'M088', 'מנחות כח,ב', status='INFO')

# ---------------- ציור ----------------
W, H = 1920, 1080
S = SVG(W, H)
S.rect(0, 0, W, 96, COL['paper'])
S.text(W - 50, 62, 'ההיכל וכליו – חתך גובה', 46, anchor='right', weight='bold', title=True)
S.text(W - 50, 88, 'חתך רוחב במבט מערבה (צפון מימין) · כל מספר נמדד מן המודל %s ומושווה ל-data/measures.json · באמות' % model_version(), 17, anchor='right')

# לוח א: ההיכל כולו
PA = dict(x0=60, x1=700, y0=160, y1=760)
Z0, Z1 = atam_base - 4, (meas['roof'] or 116) + 4
YA0, YA1 = Y_S - WALL - 4, Y_N + WALL + 4
ka = min((PA['x1'] - PA['x0']) / (YA1 - YA0), (PA['y1'] - PA['y0']) / (Z1 - Z0))
cxa = 380 - (YA0 + YA1) / 2 * ka
def A(y, z): return (cxa + y * ka, PA['y1'] - (z - Z0) * ka)
S.text(PA['x1'], 128, 'א. הבית כולו', 22, anchor='right', weight='bold')
ceil = meas['ceil'] or (FLOOR + 40); roof = meas['roof'] or (atam_base + 100)
# אטם
x, y = A(Y_S - WALL, FLOOR); x2, y2 = A(Y_N + WALL, atam_base); S.rect(x, y, x2 - x, y2 - y, COL['stone'], COL['ink'], 1)
# כתלים
for y0 in (Y_S - WALL, Y_N):
    x, y = A(y0, roof); x2, y2 = A(y0 + WALL, FLOOR); S.rect(x, y, x2 - x, y2 - y, COL['stone2'], COL['ink'], 1)
# חלל ההיכל ותקרה
x, y = A(Y_S, ceil); x2, y2 = A(Y_N, FLOOR); S.rect(x, y, x2 - x, y2 - y, COL['paper'], COL['ink'], 1.5)
x, y = A(Y_S, ceil + 1.2); x2, y2 = A(Y_N, ceil); S.rect(x, y, x2 - x, y2 - y, COL['gold'], COL['ink'], 1)
# העלייה ומעליה
x, y = A(Y_S, roof); x2, y2 = A(Y_N, ceil + 1.2); S.rect(x, y, x2 - x, y2 - y, COL['stone2'], COL['ink'], 1, op=0.55)
S.text(*A(YC, (ceil + roof) / 2), 'העלייה והתקרות', 15, anchor='middle')
# כלים מוקטנים
for v in VES:
    b = v['box']
    if b: x, y = A(b[0][1], b[1][2]); x2, y2 = A(b[1][1], b[0][2]); S.rect(x, y, x2 - x, y2 - y, COL['gold'])
# קווי מידה
def stat(it): return COL['red'] if it['status'] == 'FAIL' else COL['ink']
c2, c3 = C.items[1], C.items[2]
xa, ya = A(Y_S - WALL - 1.5, FLOOR); xb, yb = A(Y_S - WALL - 1.5, ceil)
S.dim(xa, ya, xb, yb, 'פנים %s נמדד' % f2(c2['measured']), 'נדרש %s · %s · %s' % (f2(c2['expected']), c2['measure_id'], CAT.m['M055']['source']), stat(c2), side=-1, size=16)
xa, ya = A(Y_N + WALL + 1.5, atam_base); xb, yb = A(Y_N + WALL + 1.5, roof)
S.dim(xa, ya, xb, yb, 'הבית %s נמדד' % f2(c3['measured']), 'נדרש %s · %s · %s' % (f2(c3['expected']), c3['measure_id'], CAT.m['M049']['source']), stat(c3), side=1, size=16)
xa, ya = A(Y_S, atam_base - 2); xb, yb = A(Y_N, atam_base - 2)
S.dim(xa, ya, xb, yb, 'רוחב %s' % f2(WD), CAT.src('M054'), side=-1, size=15)
S.text(*A(YC, (FLOOR + atam_base) / 2 - 0.6), 'אטם %s · M050' % f2(CAT.v('M050')), 14, anchor='middle')
S.text(*A(YC, FLOOR + 20), 'ההיכל', 26, anchor='middle', weight='bold')
S.text(*A(Y_S - WALL, Z0 + 0.3), 'דרום', 15, anchor='left'); S.text(*A(Y_N + WALL, Z0 + 0.3), 'צפון', 15, anchor='right')

# לוח ב: הגדלת הכלים
PB = dict(x0=760, x1=1870, y0=150, y1=760)
YB0, YB1 = Y_S - 0.6, Y_N + 0.6
ZB0, ZB1 = FLOOR - 0.35, FLOOR + 4.1
kb = min((PB['x1'] - PB['x0']) / (YB1 - YB0), (PB['y1'] - PB['y0']) / (ZB1 - ZB0))
cxb = (PB['x0'] + PB['x1']) / 2 - (YB0 + YB1) / 2 * kb
def B(y, z): return (cxb + y * kb, PB['y1'] - (z - ZB0) * kb)
S.text(PB['x1'], 138, 'ב. הכלים בהגדלה (אותו חתך) – גובה נמדד מתיבת הגבול של כל כלי במודל', 22, anchor='right', weight='bold')
x, y = B(YB0, FLOOR); x2, y2 = B(YB1, ZB0); S.rect(x, y, x2 - x, y2 - y, COL['stone'])
for yy in (Y_S, Y_N):   # פני הכתלים
    x, y = B(yy, ZB1); S.line(x, y, x, B(0, FLOOR)[1], COL['grey'], 2, '8,5')
S.text(B(Y_S, ZB1)[0] + 6, B(0, ZB1)[1] + 18, 'כותל דרום', 14, anchor='left')
S.text(B(Y_N, ZB1)[0] - 6, B(0, ZB1)[1] + 18, 'כותל צפון', 14, anchor='right')
# סרגל טפחים
for k in range(0, 25):
    z = FLOOR + k / 6.0; x, y = B(YB0, z)
    S.line(x, y, x + (14 if k % 6 == 0 else 7), y, COL['ink'], 1)
    if k % 6 == 0: S.text(x + 18, y + 5, '%d' % (k // 6), 13, anchor='left')
S.text(B(YB0, FLOOR)[0] + 4, B(0, ZB1)[1] + 40, 'אמות (שנתות = טפח)', 13, anchor='left')

def draw_menorah(b):
    (y0, z0), (y1, z1) = (b[0][1], b[0][2]), (b[1][1], b[1][2]); ym = (y0 + y1) / 2; g = COL['gold']
    x, y = B(ym, z1); xb, yb = B(ym, z0); S.line(x, y, xb, yb, g, 7)
    x0, ybase = B(ym - 0.35, z0); x1, _ = B(ym + 0.35, z0); S.poly([(x0, ybase), (x1, ybase), ((x0 + x1) / 2, ybase - 0.45 * kb)], g)
    for k, rr in enumerate([0.27, 0.53, 0.8]):   # קנים עגולים (חצאי עיגול) – החלטת מיכאל
        r = rr * (y1 - y0) / 2 * 1.0; cz = z1 - 0.18 - (0.0)
        R = r * kb; cxp, czp = B(ym, z1 - 0.15)
        bot = czp + R * 0.95
        S.add('<path d="M %.1f %.1f A %.1f %.1f 0 0 0 %.1f %.1f" fill="none" stroke="%s" stroke-width="6"/>' % (cxp - R, czp, R, R * 0.95, cxp + R, czp, g))
    for k in range(7):
        yy = y0 + (y1 - y0) * (0.5 + (k - 3) * 0.8 / 6 * (1 if True else 1)) if False else ym + (k - 3) * (y1 - y0) * 0.8 / 6
        x, y = B(yy, z1); S.circle(x, y - 3, 5, COL['gold2'], COL['ink'])
def draw_box(b, legs=False, horns=False):
    (y0, z0), (y1, z1) = (b[0][1], b[0][2]), (b[1][1], b[1][2]); g = COL['gold']
    if legs:
        x, y = B(y0, z1); x2, _ = B(y1, z1 - 0.12); S.rect(x, y, x2 - x, 0.12 * kb, g, COL['ink'], 1)
        for yy in (y0 + 0.05, y1 - 0.13):
            x, y = B(yy, z1 - 0.12); x2, y2 = B(yy + 0.08, z0); S.rect(x, y, x2 - x, y2 - y, g, COL['ink'], 1)
        S.text(*B((y0 + y1) / 2, z1 + 0.08), 'מבט מצד הרוחב (ארכו מזרח-מערב)', 12, anchor='middle')
    else:
        hz = 1 / 6.0 if horns else 0
        x, y = B(y0, z1 - hz); x2, y2 = B(y1, z0); S.rect(x, y, x2 - x, y2 - y, g, COL['ink'], 1)
        if horns:
            for yy in (y0, y1 - 0.16):
                x, y = B(yy, z1); x2, y2 = B(yy + 0.16, z1 - hz); S.rect(x, y, x2 - x, y2 - y, g, COL['ink'], 1)
for v in VES:
    b = v['box']
    if b is None:
        continue
    if v['key'] == 'menorah': draw_menorah(b)
    elif v['key'] == 'shulchan': draw_box(b, legs=True)
    else: draw_box(b, horns=True)
    it = next(c for c in C.items if c['name'] == v['he'] + ' – גובה')
    side = -1 if v['key'] == 'shulchan' else 1
    yy = b[0][1] - 0.35 if side < 0 else b[1][1] + 0.35
    xa, ya = B(yy, b[0][2]); xb, yb = B(yy, b[1][2])
    ly = (ya + yb) / 2 if v['key'] != 'shulchan' else yb - 110
    S.dim(xa, ya, xb, yb, '%s %s' % (v['he'], f2(it['measured'])), '= %s · נדרש %s' % (tef(it['measured']), f2(it['expected'])), stat(it), side=side, size=17, ly=ly)
    S.text(xa + (12 if side > 0 else -12), ly + 36, '%s · %s' % (it['measure_id'], it['source']), 13, stat(it), 'left' if side > 0 else 'right')
NOTES = ['מה נמדד ואיך:',
         'המנורה – גובה 18 טפחים (מנחות כח,ב; M088). נמדד גוף המנורה; הנרות נרשמים לחוד.',
         'מזבח הזהב – "ואמתים קמתו ממנו קרנתיו" (שמות ל,ב) באמה בת 5 טפחים = 10 טפחים (כלים יז,י; M127). כולל הקרנות.',
         'השולחן – "ואמה וחצי קמתו" (שמות כה,כג; M095) = 9 טפחים.',
         'גובה ההיכל – 40 אמה (מידות ד,ו; M055): קרן אנכית במודל מן הרצפה עד הפגיעה הראשונה בתקרה.',
         'סף: כלים %s אמה (פחות משליש טפח), בניין %s אמה. סטייה מעל הסף – אדום ו-FAIL.' % (f2(TOL_V), f2(TOL_B))]
for i, t in enumerate(NOTES): S.text(PB['x1'], 200 + i * 30, t, 19 if i == 0 else 17, anchor='right', weight='bold' if i == 0 else 'normal')
x, y = B(YC, ZB0); S.text(x, y + 22, 'רצפת ההיכל %s (M042)' % f2(FLOOR), 15, anchor='middle')

# לוח בדיקות
S.rect(40, 800, W - 80, 260, COL['paper'])
S.text(W - 60, 832, 'בדיקה: %s' % ' · '.join('%s %d' % kv for kv in C.summary().items()), 20, anchor='right', weight='bold')
legend_checks(S, C.items, W - 60, 864, W - 120, size=15, cols=2)
S.text(W - 60, 1066, 'גופן: %s · הסף: כלים %s אמה, בניין %s אמה · tools/heichal_section.py (T-185)' % ('BA Vilna' if S.vilna else 'גופן מערכת (BA Vilna פרטי – לא במאגר)', f2(TOL_V), f2(TOL_B)), 13, COL['grey'], 'right')

png = S.save(OUT + '.svg', OUT + '.png')
C.printout()
rep = dict(tool='heichal_section', task='T-185', model=model_version(), mode=MODE, svg=OUT + '.svg', png=png, section_x=XS,
           raw=meas, vessels={v['key']: dict(obj=v['obj'], box=v['box']) for v in VES}, summary=C.summary(), checks=C.items)
if JS: json.dump(rep, open(JS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('summary', rep['summary'], '| out', OUT + '.svg', png)
sys.exit(1 if any(c['status'] == 'FAIL' for c in C.items) else 0)
