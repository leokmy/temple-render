#!/usr/bin/env python3
# azara_plan.py – T-186: תכנית העזרה (עזרת כהנים ועזרת ישראל) מבט-על, נמדדת מן המודל (הממציא, 8.12.2026).
#
# מזבח, קרנות, כבש, מעלות האולם, כיור, בית המטבחיים (טבעות, שולחנות, ננסין), עזרת כהנים ועזרת ישראל.
# כל מספר נמדד מתיבות הגבול של האובייקטים במודל (bpy, קריאה בלבד) ומושווה ל-data/measures.json (M###).
# מידות שאינן בקטלוג (חלוקת הצפון-דרום של מידות ה,ב) נבדקות מול המשנה בסטטוס WARN ולא FAIL – עד שיוכנסו לקטלוג.
# בדיקה מיוחדת: האם הכיור "מחוץ לרוחב המזבח" (משוך כלפי הדרום – מידות ג,ו; זבחים נט,א) – דוח בלבד (INFO).
#
# שימוש: python3 -I tools/azara_plan.py --blend work/model.blend --out work/drawings/azara_plan [--json X.json]
# מערכת הצירים: x = מזרח (+), y = צפון (+), z = גובה. אמה = יחידה. קוד יציאה 1 אם יש FAIL.
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import Catalog, Checks, SVG, COL, f2, tef, legend_checks, open_model, model_version, argv_get, ROOT

a = sys.argv[1:]
OUT = argv_get(a, '--out', os.path.join(ROOT, 'work', 'drawings', 'azara_plan'))
JS = argv_get(a, '--json')
CAT = Catalog(argv_get(a, '--catalog'))
M, MODE = open_model(argv_get(a, '--blend'), argv_get(a, '--objects'))
TOL = 0.1
NOTE_M52 = 'מידות ה,ב "הכבש והמזבח ששים ושתים" (אומת מול data/texts, לילה ל); אינו בקטלוג'

def B(pre, contains=''):
    if not M: return None
    n = M.find(pre, contains); return M.box(n) if n else None
O = dict(yesod=B('yesod__'), mizbeach=B('mizbeach__'), kranot=B('kranot__'), kevesh=B('kevesh__'), maalot=B('maalotUlam__'),
         ulam=B('ulam__m_ffffff'), ulamFloor=B('ulamFloor'), kiyor=B('kiyor__'), mukheni=B('kiyor_mukheni'), tabaot=B('mitbach__'),
         shulchanot=B('shulchanot__'), nanasim=B('nanasim__m_ffffff', '0.70'), ezratIsr=B('ezratIsr__'), heichal=B('heichal__m_ffffff'),
         sikra=B('sikra__'))
def X0(k): return O[k][0][0] if O.get(k) else None
def X1(k): return O[k][1][0] if O.get(k) else None
def Y0(k): return O[k][0][1] if O.get(k) else None
def Y1(k): return O[k][1][1] if O.get(k) else None
def Z0(k): return O[k][0][2] if O.get(k) else None
def Z1(k): return O[k][1][2] if O.get(k) else None
def sub(p, q): return None if p is None or q is None else p - q

C = Checks('azara_plan')
# המזבח
C.measure('A1', 'המזבח – יסוד התחתון מזרח-מערב', sub(X1('yesod'), X0('yesod')), CAT.v('M021'), TOL, 'M021', CAT.src('M021'))
C.measure('A2', 'המזבח – יסוד התחתון צפון-דרום', sub(Y1('yesod'), Y0('yesod')), CAT.v('M021'), TOL, 'M021', CAT.src('M021'))
# M030: "עשר אמות" – לרמב"ם (ב,ו) מקצתן בנות 5 טפחים, וכל הגובה 58 טפחים (הערת M030). המודל באמה בת 6, ולכן היעד 58/6 (v33, T-202).
C.measure('A3', 'המזבח – גובה עד ראש הקרנות (58 טפחים)', sub(Z1('kranot'), Z0('yesod')), 58 / 6.0 if CAT.v('M030') == 10 else CAT.v('M030'), TOL, 'M030', CAT.src('M030'),
          note='%s במודל; "עשר אמות" שמקצתן בנות 5 טפחים = 58 טפחים (רמב"ם ב,ו)' % tef(sub(Z1('kranot'), Z0('yesod')) or 0))
C.measure('A3b', 'ראש המזבח בגובה הכבש (53 טפחים)', sub(Z1('mizbeach'), Z1('kevesh')), 0.0, TOL, 'M036', CAT.src('M036'))
C.measure('A4', 'קרנות המזבח – גובה קרן', sub(Z1('kranot'), Z0('kranot')), CAT.v('M031'), 0.05, 'M031', CAT.src('M031'),
          note='%s במודל; M031: 5 טפחים. קשור ל-M030 (10 כולל) ול"אמה בת חמשה טפחים" ליסוד, לסובב ולקרנות (כלים יז,י; מנחות צז,ב) – להכרעת הבודק ההלכתי' % tef(sub(Z1('kranot'), Z0('kranot')) or 0))
# הכבש
C.measure('A5', 'הכבש – רוחב', sub(X1('kevesh'), X0('kevesh')), CAT.v('M033'), TOL, 'M033', CAT.src('M033'))
C.measure('A6', 'הכבש – אורך', sub(Y1('kevesh'), Y0('kevesh')), 30 + 10 / 6.0 - 0.03, TOL, 'M034', CAT.src('M034'),
          note='v35: 32 במשנה; לרמב"ם 30 על הארץ + 10 טפחים מעל היסוד והסובב, פחות אויר מעט (ב,יג–יד; זבחים סב:) = 31.637')
C.measure('A7', 'הכבש – גובה', sub(Z1('kevesh'), Z0('kevesh')), CAT.v('M036'), TOL, 'M036', CAT.src('M036'))
# מזרח-מערב (מידות ה,א)
ulam_e = X1('ulam'); maal_w = X0('maalot')
C.measure('A8', 'בין האולם ולמזבח', sub(X0('yesod'), ulam_e), CAT.v('M038'), TOL, 'M038', CAT.src('M038'), note='מפני האולם המזרחיים (%s) עד היסוד (%s)' % (f2(ulam_e), f2(X0('yesod'))))
C.measure('A9', 'מעלות האולם – עומק', sub(X1('maalot'), X0('maalot')), CAT.v('M039'), TOL, 'M039', CAT.src('M039'))
C.measure('A10', 'מקום דריסת רגלי הכהנים (מן המזבח מזרחה)', sub(X0('ezratIsr'), X1('yesod')), CAT.v('M015'), TOL, 'M015', CAT.src('M015'))
C.measure('A11', 'עזרת ישראל – רוחב', sub(X1('ezratIsr'), X0('ezratIsr')), CAT.v('M014'), TOL, 'M014', CAT.src('M014'))
# צפון-דרום (מידות ה,ב) – לא בקטלוג
WALL_S, WALL_N = Y0('ezratIsr'), Y1('ezratIsr')
C.measure('A12', 'רוחב העזרה צפון-דרום', sub(WALL_N, WALL_S), 135, TOL, None, 'מידות ה,ב', note='פני הכתלים לפי רצפת עזרת ישראל')
it = C.measure('A13', 'הכבש והמזבח יחד', sub(Y1('yesod'), Y0('kevesh')), 62, TOL, None, NOTE_M52)
it = C.measure('A14', 'מן המזבח לטבעות', sub(Y0('tabaot'), Y1('yesod')), 8, TOL, None, NOTE_M52)
it = C.measure('A15', 'מקום הטבעות', sub(Y1('tabaot'), Y0('tabaot')), 24, TOL, None, NOTE_M52)
it = C.measure('A16', 'מן הטבעות לשולחנות', sub(Y0('shulchanot'), Y1('tabaot')), 4, TOL, None, NOTE_M52)
for c in C.items[-4:]:
    if c['status'] == 'FAIL': c['status'] = 'WARN'
nan_line = (Y0('shulchanot') or 0) + 4          # קו הננסין לפי חשבון המשנה (השולחנות בתוך 4 האמות)
nan_c = None if O['nanasim'] is None else (Y0('nanasim') + Y1('nanasim')) / 2
d_wall = sub(WALL_N, Y1('nanasim'))
C.measure('A17', 'מן הננסין לכותל העזרה', d_wall, 8, TOL, None, NOTE_M52,
          note='קו הננסין לפי חשבון המשנה: %s; הננסין במודל %s–%s. השולחנות תופסים 2 אמות מתוך ה-4' % (f2(nan_line), f2(Y0('nanasim')), f2(Y1('nanasim'))))
C.items[-1]['measure_id'] = 'M120'; C.items[-1]['source'] = CAT.src('M120') or 'מידות ה,ב; רמב"ם בית הבחירה ה,יג'
if C.items[-1]['status'] == 'FAIL' and not CAT.v('M120'): C.items[-1]['status'] = 'WARN'
rem = sub(Y0('kevesh'), WALL_S)
# v34 (T-212): חלוקת המותר לפי הרמב"ם (בית הבחירה ה,יג–טו): 12.5 בין הכבש לכותל הדרומי ו-12.5 מקום הננסין (בית המטבחיים)
C.measure('A18', 'בין הכבש לכותל הדרומי (מחצית המותר)', rem, CAT.v('M122') or 12.5, TOL, 'M122', CAT.src('M122') or 'רמב"ם בית הבחירה ה,טו')
C.measure('A23', 'מכותל העזרה הצפוני עד כותל המזבח', sub(WALL_N, Y1('yesod')), CAT.v('M123') or 60.5, TOL, 'M123', CAT.src('M123') or 'רמב"ם בית הבחירה ה,טו')
C.measure('A24', 'מקום הננסין (בית המטבחיים)', sub(Y1('nanasim'), (Y1('tabaot') or 0) + 8), CAT.v('M121') or 12.5, TOL, 'M121', CAT.src('M121') or 'רמב"ם בית הבחירה ה,יג',
          note='מן הטבעות 4 לשולחנות ו-4 לננסין (מידות ה,ב), ומשם 12.5 עד הננסין')
# הכיור
K = O['kiyor']; KM = O['mukheni']
if K:
    ky0 = min(K[0][1], KM[0][1]) if KM else K[0][1]; ky1 = max(K[1][1], KM[1][1]) if KM else K[1][1]
    kx0, kx1 = K[0][0], K[1][0]; kcy = (K[0][1] + K[1][1]) / 2
    C.flag('A19', 'הכיור בין האולם ולמזבח', ulam_e <= kx0 and kx1 <= X0('yesod'), 'הכיור %s–%s, האולם %s, המזבח %s' % (f2(kx0), f2(kx1), f2(ulam_e), f2(X0('yesod'))), 'M101', CAT.src('M101'))
    alt_cy = (Y0('yesod') + Y1('yesod')) / 2
    C.flag('A20', 'הכיור משוך כלפי הדרום', kcy < alt_cy, 'מרכז הכיור %s אמות דרומית לציר המזבח' % f2(alt_cy - kcy), 'M101', CAT.src('M101'))
    out = ky1 < Y0('yesod')
    C.flag('A21', 'הכיור מחוץ לרוחב המזבח', out, ('כן – קצהו הצפוני (%s) %s אמות דרומית לקצה הדרומי של היסוד (%s); ' % (f2(ky1), f2(Y0('yesod') - ky1), f2(Y0('yesod'))) if out
            else 'לא – חופף לרוחב המזבח ב-%s אמות; ' % f2(ky1 - Y0('yesod'))) + 'מכוון לרוחב הכבש (%s–%s): %s' % (f2(Y0('kevesh')), f2(Y1('kevesh')), 'כן' if Y0('kevesh') <= ky0 and ky1 <= Y1('kevesh') else 'לא'),
           'M101', 'זבחים נט,א; מידות ג,ו (דוח – לא מעכב)', status='INFO')
    if O['maalot']:
        ov = not (ky1 <= Y0('maalot') or ky0 >= Y1('maalot')) and not (kx1 <= X0('maalot') or kx0 >= X1('maalot'))
        C.flag('A22', 'הכיור אינו חוסם את מעלות האולם', not ov, 'המעלות %s–%s צפון-דרום; הכיור %s–%s' % (f2(Y0('maalot')), f2(Y1('maalot')), f2(ky0), f2(ky1)), 'M101', 'החלטת מודל (M101)')
else:
    C.flag('A19', 'הכיור קיים במודל', False, 'חסר במודל', 'M101', CAT.src('M101'), status='MISSING')

# ---------------- ציור ----------------
W, H = 1920, 1080
S = SVG(W, H)
S.rect(0, 0, W, 96, COL['paper'])
S.text(W - 50, 62, 'העזרה – תכנית מבט על', 46, anchor='right', weight='bold', title=True)
S.text(W - 50, 88, 'עזרת כהנים ועזרת ישראל · כל מספר נמדד מן המודל %s ומושווה ל-data/measures.json · באמות · צפון למעלה, מזרח ימינה' % model_version(), 17, anchor='right')
VX0, VX1, VY0, VY1 = -131, -29, (WALL_S or -22.5) - 5, (WALL_N or 112.5) + 3
PX = min((780 - 40) / (VX1 - VX0), (1050 - 120) / (VY1 - VY0))
OX, OY = 40, 120
def P(x, y): return (OX + (x - VX0) * PX, OY + (VY1 - y) * PX)
def R(b, fill, stroke=COL['ink'], sw=1, dash=None, op=None):
    if not b: return
    x, y = P(b[0][0], b[1][1]); x2, y2 = P(b[1][0], b[0][1]); S.rect(x, y, x2 - x, y2 - y, fill, stroke, sw, dash, op)
def lab(x, y, s, size=14, col=None, anc='middle', w='normal'): S.text(*P(x, y), s, size, col, anc, w)
# רצפה וכתלים
R([[VX0, WALL_S, 0], [VX1, WALL_N, 0]], COL['paper'], None)
R([[VX0, WALL_N, 0], [VX1, WALL_N + 2.5, 0]], COL['stone']); R([[VX0, WALL_S - 2.5, 0], [VX1, WALL_S, 0]], COL['stone'])
R(O['ezratIsr'], '#e3d9c2'); S.text(*P(-38.5, 50), 'עזרת ישראל', 15, None, 'middle', rot=-90)
R(O['ulam'], COL['stone']); lab((X0('ulam') + X1('ulam')) / 2, 45, 'האולם', 16, w='bold')
if O['maalot']:
    R(O['maalot'], COL['stone2'])
    for k in range(1, 12):
        x = X0('maalot') + k * (X1('maalot') - X0('maalot')) / 12; S.line(*P(x, Y0('maalot')), *P(x, Y1('maalot')), COL['grey'], 0.8)
    lab((X0('maalot') + X1('maalot')) / 2, Y1('maalot') + 1.2, '12 מעלות', 13)
R(O['tabaot'], '#d9ccb0'); _ty = (Y0('tabaot') + Y1('tabaot')) / 2; lab(-71, _ty, 'מקום הטבעות', 15); lab(-71, _ty - 3.5, 'בית המטבחיים', 12, COL['grey'])
R(O['shulchanot'], COL['stone2']); lab(-71, Y1('shulchanot') + 1.2, 'שולחנות', 12)
R(O['nanasim'], COL['ink']); lab(-71, Y1('nanasim') + 1.7, 'ננסין', 12)
if O['nanasim'] and O['tabaot']: R([[X0('tabaot'), Y1('tabaot') + 8, 0], [X1('tabaot'), Y1('nanasim'), 0]], COL['blue'], None, op=0.06); lab(-71, (Y1('tabaot') + 8 + Y1('nanasim')) / 2, 'מקום הננסין 12.5', 12, COL['blue'])
R(O['kevesh'], COL['stone2']); lab(-71, (Y0('kevesh') + Y0('yesod')) / 2, 'הכבש', 15, w='bold')
R(O['yesod'], COL['stone']); R(O['mizbeach'], COL['stone2'])
if O['kranot']:
    kx0, ky0, kx1, ky1 = O['kranot'][0][0], O['kranot'][0][1], O['kranot'][1][0], O['kranot'][1][1]
    for (x, y) in [(kx0, ky0), (kx1 - 1, ky0), (kx0, ky1 - 1), (kx1 - 1, ky1 - 1)]: R([[x, y, 0], [x + 1, y + 1, 0]], COL['grey'])
_ay = (Y0('yesod') + Y1('yesod')) / 2; lab(-71, _ay + 1, 'המזבח', 18, w='bold')
if O['sikra']: lab(-71, _ay - 3, 'חוט הסיקרא', 11, COL['red'])
if K:
    (x0, y0), (x1, y1) = P(K[0][0], K[1][1]), P(K[1][0], K[0][1]); S.circle((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, COL['bronze'], COL['ink'])
    R(KM, COL['bronze'], op=0.6); lab((K[0][0] + K[1][0]) / 2, K[0][1] - 3.3, 'הכיור', 14, w='bold')
    # רצועת רוחב המזבח – לבדיקת A21
    S.rect(*P(ulam_e, Y1('yesod')), (X0('yesod') - ulam_e) * PX, (Y1('yesod') - Y0('yesod')) * PX, COL['blue'], None, op=0.07)
    S.line(*P(ulam_e, Y0('yesod')), *P(X0('yesod'), Y0('yesod')), COL['blue'], 1.2, '6,4')
    lab(-98, Y0('yesod') + 1.2, 'רוחב המזבח', 11, COL['blue'])
# קווי מידה מזרח-מערב (בדרום)
def st(cid): c = next(c for c in C.items if c['id'] == cid); return c, (COL['red'] if c['status'] == 'FAIL' else COL['warn'] if c['status'] == 'WARN' else COL['ink'])
yd = WALL_S + 6.5
for cid, xa, xb in [('A8', ulam_e, X0('yesod')), ('A10', X1('yesod'), X0('ezratIsr')), ('A11', X0('ezratIsr'), X1('ezratIsr'))]:
    c, col = st(cid); S.dim(*P(xa, yd), *P(xb, yd), f2(c['measured']), c.get('measure_id') or '', col, side=1, size=16)
c, col = st('A1'); S.dim(*P(X0('yesod'), yd), *P(X1('yesod'), yd), f2(c['measured']), 'M021', col, side=-1, size=16)
# שרשרת צפון-דרום (מידות ה,ב) לאורך x=-50
xc = -50.5
chain = [('A18', WALL_S, Y0('kevesh'), None), ('A13', Y0('kevesh'), Y1('yesod'), None), ('A14', Y1('yesod'), Y0('tabaot'), None), ('A15', Y0('tabaot'), Y1('tabaot'), None),
         ('A16', Y1('tabaot'), Y0('shulchanot'), None), ('A24', (Y1('tabaot') or 0) + 8, Y1('nanasim'), None), ('A17', Y1('nanasim'), WALL_N, None)]
for cid, ya, yb, _ in chain:
    if ya is None or yb is None: continue
    c, col = st(cid); val = c.get('measured') if c.get('measured') is not None else (yb - ya)
    # T-267: מזהה המידה (או "ה,ב" למידה שאינה בקטלוג) מתחת למספר; A18 – התווית מתחת לקווי המזרח-מערב כדי שלא תתנגש ב-M015
    S.dim(*P(xc, ya), *P(xc, yb), f2(val), c.get('measure_id') or 'ה,ב', col, side=-1 if cid == 'A18' else 1, size=14, off=8,
          ly=P(xc, WALL_S + 2.2)[1] if cid == 'A18' else None)
# T-267: המזבח אחרי ההזזה (v34) – 60.5 מכותל העזרה הצפוני עד כותל המזבח, קו מידה נפרד ממערב למזבח
c23, col23 = st('A23')
if c23.get('measured') is not None:
    xm = X0('yesod') - 1.5
    S.dim(*P(xm, Y1('yesod')), *P(xm, WALL_N), f2(c23['measured']), 'M123', col23, side=-1, size=17, off=9, ly=P(xm, 106)[1])
    for i, t in enumerate(['מן הכותל הצפוני', 'עד כותל המזבח', '8+12.5+8+24+8', 'רמב"ם ה,יג–טו']):
        S.text(*P(xm - 1.2, 99 - i * 2.6), t, 12, COL['blue'] if i == 3 else col23, 'right', 'bold' if i < 2 else 'normal')
# צפון
nx, ny = 70, 150
S.poly([(nx, ny - 24), (nx - 10, ny + 6), (nx + 10, ny + 6)], COL['ink']); S.text(nx, ny + 24, 'צפון', 13, anchor='middle')
x0s, y0s = 50, 1060; S.rect(x0s, y0s - 6, 10 * PX, 6, COL['ink']); S.text(x0s + 10 * PX + 8, y0s, '10 אמות', 13, anchor='left')

# לוח הבדיקות בצד ימין
PXR = W - 50
S.rect(820, 120, W - 860, 940, COL['paper'])
S.text(PXR - 10, 158, 'בדיקה: %s' % ' · '.join('%s %d' % kv for kv in C.summary().items()), 22, anchor='right', weight='bold')
yy = legend_checks(S, C.items, PXR - 10, 196, W - 900, size=15, cols=1)
NOTES = ['WARN – מידה ממשנה שאינה עדיין בקטלוג, או פרשנות פתוחה; INFO – דוח בלבד. FAIL – סטייה ממידה בקטלוג מעל %s אמה.' % f2(TOL),
         'A21: הכיור "בין האולם ולמזבח ומשוך כלפי הדרום" (מידות ג,ו). אם יצא לגמרי מרוחב המזבח – ראו זבחים נט,א; דוח בלבד.',
         'A3–A4: מ-v33 המזבח 58 טפחים לפי הרמב"ם (יסוד 5, סובב 30, עוד 18, קרן 5); ראש המזבח בגובה הכבש (T-202).',
         'A18, A23, A24: מ-v34 המזבח 60.5 מן הכותל הצפוני, 12.5 מן הכבש לכותל הדרומי ומקום הננסין 12.5 (רמב"ם ה,יג–טו; T-212).']
for i, t in enumerate(NOTES): S.text(PXR - 10, yy + 20 + i * 26, t, 14, COL['grey'], 'right')
S.text(PXR - 10, 1048, 'גופן: %s · tools/azara_plan.py (T-186, T-267)' % ('BA Vilna' if S.vilna else 'גופן מערכת (BA Vilna פרטי – לא במאגר)'), 13, COL['grey'], 'right')

png = S.save(OUT + '.svg', OUT + '.png')
C.printout()
rep = dict(tool='azara_plan', task='T-186', model=model_version(), mode=MODE, svg=OUT + '.svg', png=png,
           objects={k: v for k, v in O.items()}, summary=C.summary(), checks=C.items)
if JS: json.dump(rep, open(JS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('summary', rep['summary'], '| out', OUT + '.svg', png)
sys.exit(1 if any(c['status'] == 'FAIL' for c in C.items) else 0)
