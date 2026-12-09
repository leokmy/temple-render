#!/usr/bin/env python3
# levels_profile.py – T-139: סרגל המפלסים – חתך אורך מזרח-מערב לאורך ציר הבית, נמדד מן המודל (הממציא, 8.12.2026).
#
# "הולך" וירטואלי יוצא משער המזרח של הר הבית ופוסע מערבה לאורך ציר ההיכל (y = אמצע רוחב ההיכל) עד הכותל המערבי.
# בכל 0.05 אמה נשלחת קרן מטה (bpy ray_cast) מגובה ההולך + 2.6 אמות (יכול לעלות מעלה של אמה ודוכן של 2.5, לא את המזבח),
# ונרשם המשטח הראשון מבין עצמי הרצפה בלבד (אנשים, כלים, אש ועשן – מדולגים). מן הפרופיל מזוהים המפלסים והמעלות:
#   הר הבית 0 → 12 מעלות החיל (6) → עזרת נשים 6 → 15 מעלות (7.5) → עזרת ישראל 13.5 → מעלה ודוכן (2.5) → עזרת כהנים 16
#   → 12 מעלות האולם (6) → האולם וההיכל 22. מעליהם: פתח ההיכל, פתח האולם, תקרת ההיכל וגג הבית – בקרניים אנכיות.
# כל מפלס מושווה ל-data/measures.json (M###) עם המקור; מספר המעלות וגובה כל שלב נבדקים לחוד (רמב"ם בית הבחירה ו,א–ה).
# תוספת: קווי הראייה מפתח ההיכל מזרחה מעל הכותל המזרחי הנמוך (מידות ב,ד) – נבדקים בקרניים אמיתיות במודל (דוח, לא מעכב).
#
# שימוש:
#   python3 -I tools/levels_profile.py --blend work/model.blend --out work/inventor/T-139_levels_profile [--json X.json] [--step 0.05]
#   (נוצרים <out>.svg ו-<out>.png; קוד יציאה 1 אם יש FAIL). המודל נפתח לקריאה בלבד – אין save.
# ספים: מפלס 0.1 אמה; שלב מעלה 0.05 אמה (פחות משליש טפח).
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import Catalog, Checks, SVG, COL, f2, tef, legend_checks, open_model, model_version, argv_get, ROOT

a = sys.argv[1:]
OUT = argv_get(a, '--out', os.path.join(ROOT, 'work', 'inventor', 'T-139_levels_profile'))
JS = argv_get(a, '--json')
STEP = float(argv_get(a, '--step', '0.05'))
CAT = Catalog(argv_get(a, '--catalog'))
M, MODE = open_model(argv_get(a, '--blend', os.path.join(ROOT, 'work', 'model.blend')))
if MODE != 'model':
    sys.exit('נדרש --blend (הכלי מודד בקרניים)')
TOL_L, TOL_S = 0.10, 0.05
CLIMB = 2.6
FLOORS = ('har__', 'chel__', 'en__', 'engate__', 'maalot15__', 'nikanor__', 'ezratIsr__', 'azara__', 'ezratKohanim__', 'duchan__',
          'maalotUlam__', 'ulamFloor', 'ulam__', 'bayit__', 'heichal__', 'dvir__', 'even__')
SKIP_SIGHT = ('body_', 'ketonet', 'avnet', 'migbaat', 'hair_', 'eye_', 'log', 'smoke', 'part', 'fire', 't164', 't166', 'city', 'archived',
              'parochet', 'menorah', 'mzahav', 'shulchan', 'lechem', 'levona', 'bazichin', 'heichal_door')
YC = CAT.v('M060') + CAT.v('M054') / 2          # ציר הבית (אמצע רוחב ההיכל)
X_W = CAT.v('M057'); X_HE = X_W + CAT.v('M053')  # פני ההיכל המזרחיים מבפנים
V = M.V; sc, dg = M.sc, M.dg

def hits(o, d, maxn=60):
    o = V(o); d = V(d).normalized(); out = []
    for _ in range(maxn):
        ok, loc, n, i, ob, m = sc.ray_cast(dg, o, d)
        if not ok: break
        if not ob.hide_render: out.append((ob.name, V(loc), V(n)))
        o = loc + d * 1e-4
    return out

def box(pre):
    n = M.find(pre); return M.box(n) if n else None

# ---------------- 1. הפרופיל ----------------
hb = box('hbwall__')
X_E = (hb[1][0] if hb else 250) - 2.5          # מתחילים בתוך הר הבית, ממערב לכותל המזרחי
X_END = (hb[0][0] if hb else -250) + 5.5
yes = box('yesod__'); miz = box('mizbeach__'); kr = box('kranot__')
ALT = (yes[0][0], yes[1][0]) if yes else None
xs, zs, objs = [], [], []
z = 0.0
n = int(round((X_E - X_END) / STEP))
for k in range(n + 1):
    x = X_E - k * STEP
    if ALT and ALT[0] <= x <= ALT[1]:          # תחת המזבח – רצפתו היא תחתית היסוד
        xs.append(x); zs.append(yes[0][2]); objs.append('mizbeach(yesod base)'); z = yes[0][2]; continue
    got = None
    for name, loc, nn in hits((x, YC, z + CLIMB), (0, 0, -1)):
        if abs(nn.z) > 0.7 and name.startswith(FLOORS):
            got = (loc.z, name); break
    if got: z = got[0]
    xs.append(x); zs.append(z); objs.append(got[1] if got else '—')

# מישורים (plateaus) ומעלות
segs = []   # [x_start(east), x_end(west), z, obj]
for x, zz, ob in zip(xs, zs, objs):
    if segs and abs(segs[-1][2] - zz) < 1e-3: segs[-1][1] = x
    else: segs.append([x, x, zz, ob])
def plateau_at(x):
    for s in segs:
        if s[1] - 1e-9 <= x <= s[0] + 1e-9: return s
    return None
def run(x_from, z_to):
    """המעלות מן המישור שב-x_from מערבה עד המישור הראשון בגובה z_to. מחזיר שלבים (גובה), משטחים (עומק) וקצות התחום."""
    i0 = next((i for i, s in enumerate(segs) if s[1] - 1e-9 <= x_from <= s[0] + 1e-9), None)
    if i0 is None: return None
    i1 = next((i for i in range(i0 + 1, len(segs)) if abs(segs[i][2] - z_to) < TOL_L), None)
    if i1 is None: return None
    risers = [round(segs[i][2] - segs[i - 1][2], 4) for i in range(i0 + 1, i1 + 1)]
    if any(h <= 0 for h in risers): return None
    tiny = [h for h in risers if h < TOL_S]           # הפרש משטחים זעיר (למשל 13.5/13.53) – אינו מעלה
    risers = [h for h in risers if h >= TOL_S]
    treads = [round(segs[i][0] - segs[i][1] + STEP, 3) for i in range(i0 + 1, i1)]
    return dict(risers=risers, tiny=tiny, treads=treads, x_east=segs[i0][1], x_west=segs[i1][0], z_from=segs[i0][2], z_to=segs[i1][2])

C = Checks('levels_profile')
def lev(cid, name, x, mid, want=None, src=None, note=''):
    s = plateau_at(x); got = s[2] if s else None
    it = C.measure(cid, name, got, CAT.v(mid) if want is None else want, TOL_L, mid, src or CAT.src(mid), note=note or ('נמדד ב-x=%s על %s' % (f2(x), s[3] if s else '—')))
    it['x'] = x; return it
def steps(cid, name, r, nsteps, rise, mid, step_h=0.5, src=None, extra=''):
    if r is None:
        return C.flag(cid, name, False, 'המעלות לא זוהו בפרופיל', mid, src or CAT.src(mid), status='MISSING')
    tot = sum(r['risers']); bad = [h for h in r['risers'] if abs(h - step_h) > TOL_S]
    ok = len(r['risers']) == nsteps and abs(tot - rise) <= TOL_L and not bad
    det = '%d מעלות (נדרש %d), עלייה %s (נדרש %s), שלב %s–%s (נדרש %s)%s' % (len(r['risers']), nsteps, f2(tot), f2(rise),
          f2(min(r['risers'])), f2(max(r['risers'])), f2(step_h), extra)
    it = C.flag(cid, name, ok, det, mid, src or CAT.src(mid)); it.update(run=r); return it

LV = {}
LV['har'] = lev('L1', 'רצפת הר הבית', X_E - 60, 'M010', 0.0, 'M010 (הערה: גובה הר הבית במודל = 0)')
chel = run(X_E - 60, CAT.v('M004'))
steps('L2', '12 מעלות החיל', chel, 12, CAT.v('M004'), 'M004', extra='; "רום המעלה חצי אמה"')
xs_en = (chel['x_west'] - 40) if chel else 60
LV['en'] = lev('L3', 'עזרת נשים (ראש מעלות החיל)', xs_en, 'M004', CAT.v('M004'), CAT.src('M004') + ' (6 = 12 × חצי אמה)')
m15 = run(xs_en, CAT.v('M010'))
steps('L4', '15 המעלות לעזרת ישראל', m15, 15, CAT.v('M009'), 'M009', extra='; "מוקפות כחצי גורן עגולה"')
xs_isr = (m15['x_west'] - 10) if m15 else -38
LV['isr'] = lev('L5', 'עזרת ישראל', xs_isr, 'M010')
duch = run(xs_isr, CAT.v('M020'))
if duch:
    rs = duch['risers']; ok = len(rs) == 4 and abs(rs[0] - CAT.v('M016')) <= TOL_S and all(abs(h - 0.5) <= TOL_S for h in rs[1:])
    it = C.flag('L6', 'מעלה של אמה ודוכן בשלוש מעלות של חצי אמה', ok, 'שלבים: %s (נדרש 1, ½, ½, ½); יחד %s (נדרש %s)' % (
        ', '.join(f2(h) for h in rs), f2(sum(rs)), f2(CAT.v('M018'))), 'M016–M018', CAT.src('M018')); it.update(run=duch)
else:
    C.flag('L6', 'מעלה של אמה ודוכן', False, 'לא זוהו בציר', 'M018', CAT.src('M018'), status='MISSING')
LV['koh'] = lev('L7', 'עזרת כהנים', ((duch['x_west'] if duch else -47) + (ALT[1] if ALT else -56)) / 2, 'M020')
if yes:
    C.measure('L8', 'המזבח עומד על רצפת עזרת כהנים', yes[0][2], CAT.v('M020'), TOL_L, 'M020', CAT.src('M020'), note='תחתית היסוד')
if kr and yes:
    # כמו A3 ב-azara_plan (v33, T-202): "עשר אמות" שמקצתן בנות 5 טפחים = 58 טפחים לרמב"ם (בית הבחירה ב,ו)
    alt_h = 58 / 6.0 if CAT.v('M030') == 10 else CAT.v('M030')
    it = C.measure('L9', 'ראש המזבח (כולל הקרנות, 58 טפחים)', kr[1][2], CAT.v('M020') + alt_h, TOL_L, 'M030', CAT.src('M030'),
                   note='16 + 58 טפחים (%s); רמב"ם בית הבחירה ב,ו – T-202' % f2(alt_h))
mu = run(LV['koh']['x'], CAT.v('M042'))
ub = box('ulam__m_ffffff')
steps('L10', '12 מעלות האולם', mu, 12, CAT.v('M040'), 'M040', extra='; מתחילות על %s (M041)' % f2(CAT.v('M041')))
if mu:
    C.measure('L11', 'מעלות האולם – עומק מזרח-מערב', None if not ub else mu['x_east'] - ub[1][0], CAT.v('M039'), TOL_L, 'M039', CAT.src('M039'),
              note='מן המעלה הראשונה עד פני האולם')
    tr = mu['treads'] + ([round(mu['x_west'] - ub[1][0], 3)] if ub else [])
    tr = [t for t in tr if t > 0.05]              # v52: המדרך העליון מגיע עד פני האולם – אין שארית
    # v52 (T-520): כרמב"ם בית הבחירה ו,ד – "רום כל מעלה חצי אמה ושלחה חצי אמה", בלי רובדים (עד v51: אמה אמה ורובד 3 ×3, ו-4)
    ok = len(tr) in (11, 12) and all(abs(p - 0.5) <= TOL_L for p in tr)
    C.flag('L11b', 'מעלות האולם – שלח כל מעלה חצי אמה, בלי רובדים', ok, 'נמדד %s (נדרש: 12 × חצי אמה)' % ','.join(f2(t) for t in tr),
           'M039', 'רמב"ם בית הבחירה ו,ד (אומת – data/texts); דעה אחרת: מידות ג,ו כנוסח ברטנורא (M133/M134 – לא במודל)', status='PASS' if ok else 'WARN')
LV['heichal'] = lev('L12', 'רצפת ההיכל', X_HE - 10, 'M042')
LV['ulam'] = lev('L13', 'רצפת האולם', X_HE + 9.5, 'M042', CAT.v('M042'), CAT.src('M042') + ' (שווה להיכל)')

# קרניים אנכיות: פתחים, תקרה, גג
def up(x, z0, skip=SKIP_SIGHT):
    for name, loc, nn in hits((x, YC, z0), (0, 0, 1)):
        if not name.startswith(skip): return loc.z, name
    return None, None
def down_top(x):
    for name, loc, nn in hits((x, YC, 400), (0, 0, -1)):
        if not name.startswith(SKIP_SIGHT + ('ground', 'smoke')): return loc.z, name
    return None, None
FL = CAT.v('M042')
ceil, ceil_o = up(X_HE - 10, FL + 1)
C.measure('L14', 'תקרת ההיכל (מן הרצפה)', None if ceil is None else ceil - FL, CAT.v('M055'), TOL_L, 'M055', CAT.src('M055'), note=str(ceil_o))
ulam_in = X_HE + 6 + CAT.v('M046') / 2
lint_u, lo = up(ulam_in, FL + 1)
C.measure('L15', 'פתח האולם – גובה (קרן אנכית באולם)', None if lint_u is None else lint_u - FL, CAT.v('M043'), TOL_L, 'M043', CAT.src('M043'),
          note='משקוף ב-%s (M045: %s)' % (f2(lint_u), f2(CAT.v('M045'))))
lint_h, lh = up(X_HE + 3, FL + 1)
it = C.measure('L16', 'פתח ההיכל – גובה', None if lint_h is None else lint_h - FL, 20.0, TOL_L, None, 'מידות ד,א ("פתחו של היכל גבהו עשרים אמה") – אינו בקטלוג',
               note='קרן אנכית בעובי הכותל; פגיעה: %s' % lh)
if it['status'] == 'FAIL': it['status'] = 'WARN'
roof, ro = down_top(X_HE - 10)
atam = CAT.v('M042') - CAT.v('M050')
C.measure('L17', 'גג הבית מעל האטם', None if roof is None else roof - atam, CAT.v('M049'), TOL_L, 'M049', CAT.src('M049') + '; אטם 6 – M050',
          note='גג %s, בסיס האטם %s' % (f2(roof), f2(atam)))
we, _ = down_top(X_E + 1.5); ww, _ = down_top(X_END - 1.5)
C.measure('L18', 'הכותל המזרחי של הר הבית', we, CAT.v('M006'), TOL_L, 'M006', CAT.src('M006') + ' (המספר – החלטת עיצוב)')
it = C.measure('L19', 'הכותל המערבי של הר הבית', ww, CAT.v('M007'), TOL_L, 'M007', 'מידת מודל בלי מקור (M007)')
it['status'] = 'INFO' if it['status'] == 'PASS' else it['status']

# ---------------- 2. קווי הראייה (מידות ב,ד) ----------------
# מן פתח ההיכל (פני הכותל המזרחי של ההיכל, בציר) מזרחה, בשיפועים שונים. קרן "פנויה" – לא פגעה בשום דבר עד מעבר לכותל המזרחי.
XS0 = X_HE + 6 + 0.05
x_wall = hb[1][0] if hb else 250
sight = []
for zi in range(0, 40):
    z0 = FL + 0.25 + zi * 0.5
    if lint_h and z0 >= lint_h: break
    for si in range(0, 121):
        s = -0.02 + si * 0.0005
        d = V((1, 0, s)).normalized(); blocked = None
        for name, loc, nn in hits((XS0, YC, z0), d, 20):
            if name.startswith(SKIP_SIGHT + ('ground',)): continue
            if loc.x < x_wall + 0.5: blocked = (name.split('__')[0], round(loc.x, 1), round(loc.z, 1))
            break
        sight.append(dict(z0=z0, s=s, blocked=blocked, z_wall=z0 + s * (x_wall - XS0)))
clear = [r for r in sight if not r['blocked']]
lim = {}
for r in sight:
    if r['blocked']: lim[r['blocked'][0]] = lim.get(r['blocked'][0], 0) + 1
if clear:
    smax = max(r['s'] for r in clear); best = max(clear, key=lambda r: r['s'])
    over26 = [r for r in clear if r['z_wall'] > CAT.v('M007')]
    det = ('%d קווים פנויים מתוך %d; השיפוע התלול ביותר 1:%d (עולה %s אמה לכל 100 מזרחה) – מגובה %s בפתח; עובר מעל הכותל המזרחי בגובה %s. '
           'אילו היה הכותל המזרחי %s כשאר הכתלים – נשארים %d קווים' % (len(clear), len(sight), round(1 / smax) if smax > 0 else 0, f2(smax * 100),
           f2(best['z0']), f2(best['z_wall']), f2(CAT.v('M007')), len(over26)))
    C.flag('L20', 'קו ראייה מפתח ההיכל מעל הכותל המזרחי', True, det, 'M006', 'מידות ב,ד (דוח – לא מעכב)', status='INFO')
else:
    C.flag('L20', 'קו ראייה מפתח ההיכל מעל הכותל המזרחי', False, 'אין קו פנוי; חוסמים: %s' % lim, 'M006', 'מידות ב,ד', status='WARN')

# ---------------- 3. ציור ----------------
W, H = 1920, 1500
S = SVG(W, H)
S.rect(0, 0, W, 100, COL['paper'])
S.text(W - 50, 62, 'סרגל המפלסים – חתך אורך מזרח-מערב', 46, anchor='right', weight='bold', title=True)
S.text(W - 50, 90, 'לאורך ציר הבית (y=%s), במבט צפונה: מזרח מימין · נמדד בקרניים מן המודל %s ומושווה ל-data/measures.json · באמות' % (f2(YC), model_version()), 17, anchor='right')
X0v, X1v = X_END - 4, X_E + 4
kx = (W - 100) / (X1v - X0v)
def PX(x): return W - 50 - (X1v - x) * kx     # מזרח מימין

# לוח א – קנה מידה אמיתי
ZA0, ZA1 = -3, 122; ya_bot = 560
def A(x, z): return (PX(x), ya_bot - (z - ZA0) * kx)
S.text(W - 50, 132, 'א. בקנה מידה אחיד (אורך = גובה)', 22, anchor='right', weight='bold')
def sil(b, fill, op=None):
    if not b: return
    x1, y1 = A(b[1][0], b[1][2]); x0, y0 = A(b[0][0], b[0][2]); S.rect(x0, y1, x1 - x0, y0 - y1, fill, COL['ink'], 0.8, op=op)
# קווי ראייה (מאחור)
if clear:
    for r in sorted(clear, key=lambda r: r['s'])[::max(1, len(clear) // 14)] + [max(clear, key=lambda r: r['s'])]:
        S.line(*A(XS0, r['z0']), *A(X1v, r['z0'] + r['s'] * (X1v - XS0)), COL['blue'], 0.8, '5,4')
for pre, fill in [('bayit__m_ffffff', COL['stone2']), ('ulam__m_ffffff', COL['stone']), ('nikanor__m_c2733e', COL['bronze']),
                  ('engate__', COL['stone'])]:
    sil(box(pre), fill, 0.55)
# חלל ההיכל והאולם
if ceil: sil([[X_W, 0, FL], [X_HE, 0, ceil]], COL['paper'])
if lint_u: sil([[X_HE + 6, 0, FL], [X_HE + 6 + CAT.v('M046'), 0, lint_u]], COL['paper'])
pts = [A(xs[0], ZA0)] + [A(x, z) for x, z in zip(xs, zs)] + [A(xs[-1], ZA0)]
S.poly(pts[::4] + [pts[-1]], '#cbbb98', COL['ink'], 1)
sil(yes, COL['stone']); sil(miz, COL['stone2']); sil(kr, COL['grey'])
if hb:
    S.rect(*A(x_wall - 5, we or 22), 5 * kx, ((we or 22) - ZA0) * kx, COL['stone'], COL['ink'], 1)
    S.rect(*A(hb[0][0], ww or 26), 5 * kx, ((ww or 26) - ZA0) * kx, COL['stone'], COL['ink'], 1)
for z, lab in [(0, '0'), (22, '22'), (62, '62'), (116, '116')]:
    S.line(PX(X0v) - 8, A(0, z)[1], PX(X0v), A(0, z)[1], COL['ink'], 1); S.text(PX(X0v) - 10, A(0, z)[1] + 5, lab, 13, anchor='left')
S.text(*A(X_W + 20, (FL + (ceil or 62)) / 2), 'ההיכל', 20, anchor='middle', weight='bold')
S.text(*A(X_W + 20, (ceil or 62) + 25), 'הבית %s מעל האטם' % f2(None if roof is None else roof - atam), 15, anchor='middle')
S.text(*A(x_wall - 6, (we or 22) + 2), 'הכותל המזרחי %s (M006)' % f2(we), 14, anchor='right')
S.text(*A((hb[0][0] if hb else X0v) + 6, (ww or 26) + 2), 'הכותל המערבי %s (M007)' % f2(ww), 14, anchor='left')
S.text(*A(-56, 30), 'המזבח', 14, anchor='middle')
if clear:
    S.text(*A(160, 52), 'קווי ראייה פנויים מפתח ההיכל מזרחה (מידות ב,ד)', 15, COL['blue'], 'middle')

# לוח ב – גבהים מוגדלים ×4
ZB0, ZB1 = -1.5, 27.5; kz = kx * 4; yb_bot = 1090
def B(x, z): return (PX(x), yb_bot - (z - ZB0) * kz)
S.text(W - 50, 612, 'ב. המפלסים והמעלות – הגובה מוגדל פי 4', 22, anchor='right', weight='bold')
pts = [B(xs[0], ZB0)] + [B(x, z) for x, z in zip(xs, zs)] + [B(xs[-1], ZB0)]
S.poly(pts, '#d9ccb0', COL['ink'], 1.2)
sil2 = lambda b, fill: b and S.rect(B(b[0][0], 0)[0], B(0, b[1][2])[1], (b[1][0] - b[0][0]) * kx, (b[1][2] - b[0][2]) * kz, fill, COL['ink'], 0.8)
sil2(yes, COL['stone']); sil2(miz, COL['stone2']); sil2(kr, COL['grey'])
S.text(B(-72, 0)[0], B(0, 26.6)[1], 'המזבח 58 טפחים (ראשו %s)' % f2(kr[1][2] if kr else None), 13, anchor='middle')
# קווי עזר אופקיים לכל מפלס
LEVS = [(0, 'הר הבית', 'M010'), (CAT.v('M004'), 'עזרת נשים', 'M004'), (CAT.v('M010'), 'עזרת ישראל', 'M010'),
        (CAT.v('M020'), 'עזרת כהנים', 'M020'), (CAT.v('M042'), 'האולם וההיכל', 'M042')]
for z, nm, mid in LEVS:
    y = B(0, z)[1]; S.line(PX(X0v), y, PX(X1v), y, COL['grey'], 0.7, '3,5')
    S.text(PX(X1v) - 4, y - 4, '%s · %s · %s' % (f2(z), nm, mid), 13, COL['grey'], 'right')
# תוויות מפלסים (נמדד)
def st(it): return COL['red'] if it['status'] == 'FAIL' else COL['warn'] if it['status'] in ('WARN', 'MISSING') else COL['green']
for key, it in LV.items():
    x = it['x']; z = it['measured'] if it['measured'] is not None else 0
    if key == 'ulam': continue
    cx, cy = B(x, z)
    S.circle(cx, cy, 5, st(it), COL['ink'])
    dy = 26 if key == 'isr' else -12
    S.text(cx, cy + dy, '%s %s' % (it['name'].split(' (')[0], f2(it['measured'])), 15, st(it) if it['status'] == 'FAIL' else COL['ink'], 'middle', 'bold')
# קווי מידה לכל גרם מעלות
for cid in ('L2', 'L4', 'L6', 'L10'):
    it = next((c for c in C.items if c['id'] == cid), None)
    if not it or 'run' not in it: continue
    r = it['run']; xd = r['x_east'] + (6 if cid == 'L6' else 2.2)
    col = COL['red'] if it['status'] == 'FAIL' else COL['ink']
    lab = ('%s + %d × %s' % (f2(r['risers'][0]), len(r['risers']) - 1, f2(r['risers'][1]))) if cid == 'L6' else (
          '%d × %s' % (len(r['risers']), f2(max(r['risers'], key=r['risers'].count))))
    S.dim(*B(xd, r['z_from']), *B(xd, r['z_to']), lab, '%s = %s' % (f2(sum(r['risers'])), it['measure_id']), col, side=1, size=14, off=6)
# סרגל אמות
for xx in range(int(X0v // 10 * 10), int(X1v) + 1, 10):
    y = yb_bot + 8; S.line(PX(xx), y, PX(xx), y + (10 if xx % 50 == 0 else 5), COL['ink'], 1)
    if xx % 50 == 0: S.text(PX(xx), y + 26, '%d' % xx, 12, anchor='middle')
S.text(PX(X1v), yb_bot + 44, 'x באמות (מרכז הר הבית = 0) · מזרח →', 13, anchor='left')

# לוח בדיקות
S.rect(40, 1150, W - 80, 335, COL['paper'])
S.text(W - 60, 1182, 'בדיקה: %s' % ' · '.join('%s %d' % kv for kv in C.summary().items()), 20, anchor='right', weight='bold')
yy = legend_checks(S, [c for c in C.items if c['id'] != 'L20'], W - 60, 1212, W - 120, size=14, cols=2)
l20 = next(c for c in C.items if c['id'] == 'L20')
S.text(W - 60, yy + 8, 'L20 קווי ראייה (מידות ב,ד, דוח): ' + l20['detail'], 13, COL['blue'], 'right')
S.text(W - 60, 1474, 'גופן: %s · ספים: מפלס %s, שלב %s אמה · tools/levels_profile.py (T-139) · רמב"ם בית הבחירה ו,א–ה' % (
    'BA Vilna' if S.vilna else 'גופן מערכת (BA Vilna פרטי – לא במאגר)', f2(TOL_L), f2(TOL_S)), 13, COL['grey'], 'right')

png = S.save(OUT + '.svg', OUT + '.png')
C.printout()
rep = dict(tool='levels_profile', task='T-139', model=model_version(), mode=MODE, svg=OUT + '.svg', png=png, axis_y=YC, step=STEP,
           plateaus=[dict(x_east=round(s[0], 2), x_west=round(s[1], 2), z=round(s[2], 3), obj=s[3]) for s in segs if s[0] - s[1] >= 0.2],
           sight=dict(total=len(sight), clear=len(clear), blockers=lim), summary=C.summary(), checks=C.items)
if JS: json.dump(rep, open(JS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('summary', rep['summary'], '| out', OUT + '.svg', png)
sys.exit(1 if any(c['status'] == 'FAIL' for c in C.items) else 0)
