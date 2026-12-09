#!/usr/bin/env python3
# avoda_timeline.py – T-252: ציר זמן משוער של עבודת תמיד של שחר, מקריאת הגבר עד שיר הלוים (הממציא, 8.12.2026).
#
# קורא את data/avoda_path.json (26 התחנות וסדרן – tools/avoda_path.py) ומוסיף להן ממד של זמן:
#   * עוגנים מן המקורות (איכותיים – אין במקורות דקות):
#       קריאת הגבר – זמן תרומת הדשן בכל יום ("בקריאת הגבר או סמוך לו") – יומא א,ח; תמיד א,ב
#       "האיר פני כל המזרח" (ברקאי) – תמיד ג,ב; יומא ג,א (כח,א); שחיטה משעה זו – רמב"ם תמידין ומוספין א,ב ("משיאור פני כל מזרח" – אומת)
#       אין שוחטים עד ששומעים את קול השער הגדול שנפתח – תמיד ג,ז
#       סוף זמן תמיד של שחר – ארבע שעות – עדויות ו,א; ברכות כו,ב–כז,א (תפילת השחר כנגד התמיד)
#   * משך כל תחנה – הערכת מודל לצורך הסרט והסיור בלבד (estimate=true), לא הלכה ולא מסורת. הסדר – לפי המקורות (avoda_path).
# בדיקות (FAIL = קוד יציאה 1): סדר התחנות זהה ל-avoda_path; תרומת הדשן לפני עלות השחר; השחיטה אחרי ברקאי ואחרי פתיחת השער;
#   "חמש נרות ← שחיטה ← שתי נרות ← קטורת" (יומא לג,א – אביי); הקטורת לפני האברים; סוף העבודה לפני ארבע שעות;
#   תחנת הזריקה – בלי מצלמה ובלי זמן מסך בסרט (אין דם – החלטת מיכאל); סכום זמני הסרט = היעד.
# פלט: data/avoda_timeline.json (לסיור ולסרט: start/end בדקות מעלות השחר, film_start/film_end בשניות, shot מ-avoda_path),
#      SVG+PNG של ציר הזמן (BA Vilna אם מותקן מקומית – פרטי, לא במאגר).
# שימוש: python3 -I tools/avoda_timeline.py [--path data/avoda_path.json] [--json data/avoda_timeline.json]
#                                          [--out work/drawings/avoda_timeline] [--film-seconds 150]
#                                          [--film-timing data/narration_schedule_tamid_v1.json]  (T-231: זמני מסך לפי הקריינות)
# התיאורים במילים שלנו; לשון המקורות – בשדה lashon של כל תחנה ועוגן (data/lashon_verified.json).
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import SVG, COL, Checks, legend_checks, argv_get, model_version, ROOT

a = sys.argv[1:]
PATH = argv_get(a, '--path', os.path.join(ROOT, 'data', 'avoda_path.json'))
JS = argv_get(a, '--json', os.path.join(ROOT, 'data', 'avoda_timeline.json'))
OUT = argv_get(a, '--out', os.path.join(ROOT, 'work', 'drawings', 'avoda_timeline'))
FILM = float(argv_get(a, '--film-seconds', '150'))
AP = json.load(open(PATH, encoding='utf-8'))
ST = sorted(AP['stations'], key=lambda s: s['n'])

# הערכת משך בדקות (הערכת מודל בלבד). המפתח – key ב-avoda_path. הנימוק בקצרה.
DUR = dict(
    moked=(10, 'השכמה וטבילה לפני בוא הממונה'), payis1=(5, 'פייס אחד'), kitot=(10, 'הקפת העזרה באבוקות'),
    kiyor1=(2, 'קידוש ידיים ורגליים'), trumat_hadeshen=(5, 'חתייה במחתה, ירידה והנחה'), makom_hadeshen=(5, 'צבירת הדשן וגחלים'),
    maarachot=(15, 'סידור שלוש מערכות'), payis2=(5, 'פייס של שלושה עשר'),
    barkai=(0, 'עוגן – רגע ולא משך'), tlaim=(8, 'השקאת הטלה מכוס זהב ובדיקתו'), shaar_heichal=(5, 'פתיחת שני הפשפשים והשער'),
    dishun_pnimi=(4, 'דישון מזבח הזהב'), hatava5=(6, 'הטבת חמש נרות'), shechita=(3, 'שחיטה'), zrika=(2, 'טקסט בלבד – לא מוצג'),
    evarim_kevesh=(15, 'הפשט ונתוח, הולכת האברים לכבש'), kriat_shema=(15, 'ברכה, עשרת הדברות, שמע, פייסות'),
    machta=(5, 'חתיית גחלים מן המערכה השנייה'), magrefa=(3, 'זריקת המגריפה'), maalot=(2, 'עליה במעלות'),
    hatava2=(3, 'הטבת שתי נרות'), ketoret=(5, 'הקטרה והשתחוויה'), birkat_kohanim=(3, 'ברכת כהנים'),
    evarim_mizbeach=(8, 'העלאת האברים מן הכבש למזבח'), nesachim=(3, 'ניסוך'), shir=(10, 'שיר של יום בחצוצרות'))
WAIT_DAWN = 10   # המתנה משוערת בין הפייס השני לברקאי (משתנה מיום ליום – אין שיעור)
FOUR_HOURS = 240  # ארבע שעות – בדיקה גסה בדקות מעלות השחר (שעות זמניות – לא מחושבות כאן)
ANCHORS = [
    dict(key='kriat_hagever', title='קריאת הגבר', note='זמן תרומת הדשן בכל יום – "או סמוך לו, בין לפניו בין לאחריו"', src=['יומא א,ח', 'תמיד א,ב'], at='trumat_hadeshen'),
    dict(key='alot', title='האיר פני כל המזרח', note='ברקאי – מכאן כשר לשחיטת התמיד', src=['תמיד ג,ב', 'יומא ג,א (כח,א)', 'רמב"ם תמידין ומוספין א,ב (זמן השחיטה)'], at='barkai'),
    dict(key='shaar', title='קול השער הגדול', note='אין שוחטים עד ששומעים את קול השער שנפתח', src=['תמיד ג,ז'], at='shaar_heichal_end'),
    dict(key='arba_shaot', title='ארבע שעות', note='סוף זמן תמיד של שחר (מחוץ לציר – העבודה מסתיימת הרבה לפניו)', src=['עדויות ו,א', 'ברכות כו,ב–כז,א'], at=None),
]

# ---- חישוב הזמנים: אחורה מן הברקאי לתחנות שלפניו, קדימה ממנו לתחנות שאחריו ----
ib = next(i for i, s in enumerate(ST) if s['key'] == 'barkai')
T = {}
t = -WAIT_DAWN
for s in reversed(ST[:ib]):
    d = DUR.get(s['key'], (5, 'ברירת מחדל'))[0]; T[s['key']] = (t - d, t); t -= d
t = 0.0
for s in ST[ib:]:
    d = DUR.get(s['key'], (5, 'ברירת מחדל'))[0]; T[s['key']] = (t, t + d); t += d
T0 = T['trumat_hadeshen'][0]
def rel(m): return 'עם עלות השחר' if abs(m) < 0.5 else ('%.0f דק׳ %s' % (abs(m), 'לפני' if m < 0 else 'אחרי'))

# ---- זמן מסך בסרט: יחסי לשורש המשך, מינימום 3 שניות; הזריקה והתחנות שאינן מוצגות – 0 ----
def on_film(s): return bool(s.get('show')) and bool(s.get('shot')) and s['key'] != 'zrika'
wts = {s['key']: (math.sqrt(DUR[s['key']][0]) if on_film(s) else 0.0) for s in ST}
tot = sum(wts.values()) or 1.0
n_on = sum(1 for v in wts.values() if v)
MINS = 3.0
secs = {k: (MINS + (FILM - MINS * n_on) * v / tot) if v else 0.0 for k, v in wts.items()}
# T-231: זמני מסך מוצעים מסנכרון הקריינות (data/narration_schedule_tamid_v1.json → suggested_timing) גוברים על החישוב.
# --film-timing <קובץ>: לכל תחנה מוצגת שיש לה film_seconds_suggested – הזמן המוצע; האורך הכולל נשמר (מנורמל ליעד).
FT = argv_get(a, '--film-timing', None)
FILM_TIMING_SRC = None
if FT:
    _sg = json.load(open(FT, encoding='utf-8')).get('suggested_timing', {})
    _sug = {r['key']: float(r['film_seconds_suggested']) for r in _sg.get('stations', []) if r.get('film_seconds_suggested')}
    if '--film-seconds' not in a and _sg.get('total_suggested'):
        FILM = float(_sg['total_suggested'])          # הקריינות השלמה ארוכה מ-150 ש' – אורך הסרט לפי ההצעה (בלי --film-seconds מפורש)
    for k in list(secs):
        if secs[k] and k in _sug:
            secs[k] = _sug[k]
    _tot = sum(secs.values()) or 1.0
    if abs(_tot - FILM) > 0.05:
        secs = {k: v * FILM / _tot for k, v in secs.items()}
    FILM_TIMING_SRC = os.path.relpath(os.path.abspath(FT), ROOT)
fs, F = 0.0, {}
for s in ST:
    F[s['key']] = (round(fs, 2), round(fs + secs[s['key']], 2)); fs += secs[s['key']]

# ---- לשון המקורות: מה שאומת מול מקור פתוח – data/lashon_verified.json (T-222, 8.12.2026) ----
_LV = os.path.join(ROOT, 'data', 'lashon_verified.json')
LV = json.load(open(_LV, encoding='utf-8'))['refs'] if os.path.exists(_LV) else {}
# T-399 (סוכן ג, לילה כד): טווח (תמיד ב,א–ה) ומראה מקום בנוסח אחר – לפי lashon_audit.verified_key, כמו lashon_refs,
# כדי שהתחנה לא תסומן "לא אומת" כשהלשון כבר אומתה (lashon_audit "לסנכרן").
try:
    sys.path.insert(0, os.path.join(ROOT, 'tools')); import lashon_audit as _la
    _VER = _la.load_verified(_LV)[0] if os.path.exists(_LV) else {}
except Exception:
    _la, _VER = None, {}
def _vkeys(r):
    if _la is None: return []
    out = []
    for _, _, ref, _ in _la.find_refs(_la.norm(r)) or []:
        k = _la.verified_key(ref, _VER)
        if not k: return []
        out += [x.strip() for x in k.split(' + ')]
    return out
def lashon_of(src):
    ok, no, keys = [], [], []
    for r in src:
        base = r.split(' (')[0].strip()
        if base in LV: ok.append(base); keys.append(base); continue
        vk = [k for k in _vkeys(base) if k in LV]
        if vk: ok.append(base); keys += [k for k in vk if k not in keys]
        else: no.append(r)
    if not ok: return 'לא אומת', []
    txt = 'אומת: ' + ', '.join(ok) + ((' | לא אומת: ' + ', '.join(no)) if no else '')
    return txt, [dict(ref=k, quote=LV[k]['quote'], url=LV[k]['url']) for k in keys if LV[k].get('quote') and LV[k].get('url')]
for an in ANCHORS:
    an['lashon'], an['lashon_src'] = lashon_of(an['src'])

C = Checks('avoda_timeline')
C.flag('B1', 'סדר התחנות זהה ל-avoda_path', [s['n'] for s in ST] == list(range(1, len(ST) + 1)), '%d תחנות, n רציף' % len(ST), None, AP.get('order_source'))
C.flag('B2', 'תרומת הדשן לפני עלות השחר', T['trumat_hadeshen'][1] <= 0, 'מסתיימת ' + rel(T['trumat_hadeshen'][1]), None, 'יומא א,ח; תמיד א,ב')
C.flag('B3', 'השחיטה אחרי ברקאי', T['shechita'][0] >= T['barkai'][0], 'השחיטה ' + rel(T['shechita'][0]), None, 'תמיד ג,ב; יומא ג,א')
C.flag('B4', 'השחיטה אחרי קול השער', T['shechita'][0] >= T['shaar_heichal'][1], 'השער: %s; השחיטה: %s' % (rel(T['shaar_heichal'][1]), rel(T['shechita'][0])), None, 'תמיד ג,ז')
ab = ['shechita', 'hatava5', 'ketoret', 'hatava2', 'evarim_mizbeach', 'birkat_kohanim', 'nesachim']   # T-440: רמב"ם ו,ג; T-465/T-478: ו,ד–ה
C.flag('B5', 'רמב"ם ו,ג–ה: דם התמיד ← חמש נרות ← קטורת ← שתי נרות ← אברים ← ברכת כהנים ← נסכים (אביי ומשנה תמיד ו–ז – דעה אחרת)', all(T[ab[i]][1] <= T[ab[i + 1]][0] for i in range(len(ab) - 1)),
       ' ← '.join('%.0f' % T[k][0] for k in ab) + ' (דקות אחרי עלות השחר)', None, 'רמב"ם תמידין ומוספין ו,ג; יומא לג,א (אביי – דעה אחרת)')
C.flag('B6', 'סוף העבודה לפני ארבע שעות', T['shir'][1] < FOUR_HOURS, 'שיר הלוים מסתיים ' + rel(T['shir'][1]), None, 'עדויות ו,א; ברכות כז,א')
zr = next(s for s in ST if s['key'] == 'zrika')
C.flag('B7', 'הזריקה – בלי מצלמה ובלי זמן מסך (אין דם)', not zr.get('shot') and secs['zrika'] == 0, 'shot=%s, film=%.1f ש׳' % (zr.get('shot'), secs['zrika']), None, 'החלטת מיכאל')
C.flag('B8', 'סכום זמני הסרט = היעד', abs(fs - FILM) < 0.05, '%.2f / %.0f ש׳' % (fs, FILM), None, 'tools/avoda_timeline.py')
C.flag('B9', 'משך התחנות הוא הערכת מודל', True, 'כל משך מסומן estimate=true; העוגנים – מן המקורות, בלי דקות', None, 'החלטת מודל', status='INFO')

out_st = []
for s in ST:
    k = s['key']
    out_st.append(dict(n=s['n'], key=k, title=s['title'], phase=s['phase'], src=s['src'], entry=s.get('entry'), shot=s.get('shot') if on_film(s) else None,
                       show=on_film(s), text_only=(k == 'zrika'), start_min=T[k][0], end_min=T[k][1], estimate=True, basis=DUR.get(k, (0, ''))[1],
                       film_start=F[k][0], film_end=F[k][1], lashon=lashon_of(s['src'])[0], lashon_src=lashon_of(s['src'])[1]))
for an in ANCHORS:
    an['minute'] = (T0 if an['at'] == 'trumat_hadeshen' else 0.0 if an['at'] == 'barkai' else T['shaar_heichal'][1] if an['at'] == 'shaar_heichal_end' else None)
rep = dict(tool='avoda_timeline', task='T-252', model=model_version(), title='ציר הזמן של תמיד של שחר – משוער',
           units='דקות מעלות השחר ("האיר פני כל המזרח" = 0); film_* בשניות', film_seconds=FILM, film_timing_source=FILM_TIMING_SRC, wait_before_dawn=WAIT_DAWN,
           lashon='לשון המשנה אומתה מול מקור פתוח רק במה שמסומן "אומת" (data/lashon_verified.json, עם קישור); השאר – לא אומת. המשכים – הערכת מודל לסרט ולסיור, לא הלכה.',
           no_blood=AP.get('no_blood'), anchors=ANCHORS, stations=out_st, summary=C.summary(), checks=C.items)

# ---------------- ציור ----------------
W, H = 1920, 1080
S = SVG(W, H)
S.rect(0, 0, W, 100, COL['paper'])
S.text(W - 50, 62, 'תמיד של שחר – ציר זמן משוער', 46, anchor='right', weight='bold', title=True)
S.text(W - 50, 90, 'מקריאת הגבר עד שיר הלוים · הסדר לפי תמיד א–ז, יומא לג,א (אביי) ורמב"ם תמידין ומוספין ו · המשכים – הערכת מודל בלבד · מודל %s' % model_version(), 17, anchor='right')
tmin, tmax = math.floor((T0 - 50) / 10) * 10, math.ceil((T['shir'][1] + 5) / 10) * 10
XL, XR, YA = 70, W - 70, 470
def X(m): return XR - (m - tmin) * (XR - XL) / (tmax - tmin)    # מימין לשמאל: המוקדם בימין
S.rect(X(0), 130, XR - X(0), 380, '#d9d2c0', None, op=0.55)   # לילה (לפני עלות השחר)
S.text(XR - 8, 150, 'לפני עלות השחר', 15, COL['grey'], 'right')
S.text(X(0) - 8, 150, 'אחרי "האיר פני כל המזרח"', 15, COL['grey'], 'right')
S.line(XL, YA, XR, YA, COL['ink'], 2)
for m in range(int(tmin), int(tmax) + 1, 10):
    S.line(X(m), YA - 5, X(m), YA + 5, COL['ink'], 1.2); S.text(X(m), YA + 22, str(abs(m)), 13, COL['grey'], 'middle')
S.text(XL, YA + 42, 'דקות אחרי עלות השחר (משוער) ←', 13, COL['grey'], 'left'); S.text(XR, YA + 42, '→ דקות לפני עלות השחר (משוער)', 13, COL['grey'], 'right')
PH = {'לפני עלות השחר': '#7a6a9c', 'קודם השחיטה': COL['blue'], 'עלות השחר': '#3c7a8c', 'משהאיר המזרח': COL['bronze'], 'אחר השחיטה': COL['green'],
      'קודם הקטורת': COL['warn'], 'הקטורת': COL['gold'], 'אחר הקטורת': COL['red']}
for i, s in enumerate(out_st):
    a0, a1 = X(s['start_min']), X(s['end_min']); row = i % 3
    yb = YA - 40 - row * 46; w = max(a0 - a1, 3)
    col = PH.get(s['phase'], COL['grey'])
    if s['text_only']:
        S.rect(a1, yb - 18, w, 22, 'none', COL['grey'], 1.2, '4,3')
    elif s['key'] == 'barkai':
        S.circle(a0, yb - 7, 7, COL['gold2'], COL['ink'])
    else:
        S.rect(a1, yb - 18, w, 22, col, COL['ink'], 0.8, None, 0.85 if s['show'] else 0.35)
    S.text((a0 + a1) / 2, yb - 2, str(s['n']), 13, '#ffffff' if (s['show'] and not s['text_only'] and s['key'] != 'barkai') else COL['ink'], 'middle', 'bold')
    S.line((a0 + a1) / 2, yb + 4, (a0 + a1) / 2, YA, COL['grey'], 0.5, '2,3')
for j, an in enumerate(a for a in ANCHORS if a['minute'] is not None):
    x = X(an['minute']); yt = 188 + 52 * (j % 2 == 0 and j > 0); S.line(x, 170, x, YA + 8, COL['red'], 1.6, '7,4')
    S.text(x - 6, yt, an['title'], 16, COL['red'], 'right', 'bold'); S.text(x - 6, yt + 19, '; '.join(an['src'][:2]), 12, COL['red'], 'right')
S.text(XL + 4, 188, '← ארבע שעות (עדויות ו,א): הרבה מחוץ לציר', 14, COL['red'], 'left')
# מקרא השלבים
lx = XR
for ph, col in PH.items():
    S.rect(lx - 16, 532, 16, 14, col, COL['ink'], 0.6); S.text(lx - 22, 545, ph, 13, COL['ink'], 'right'); lx -= 30 + 8.2 * len(ph)
S.rect(lx - 16, 532, 16, 14, 'none', COL['grey'], 1, '4,3'); S.text(lx - 22, 545, 'טקסט בלבד (אין דם)', 13, COL['ink'], 'right')
# רשימת התחנות בשני טורים
half = (len(out_st) + 1) // 2
for i, s in enumerate(out_st):
    colx = W - 50 if i < half else W / 2 - 10; y = 585 + (i % half) * 27
    film = ('%.0f–%.0f ש׳' % (s['film_start'], s['film_end'])) if s['show'] else ('טקסט' if s['text_only'] else '—')
    S.text(colx, y, '%d. %s' % (s['n'], s['title'][:44]), 14, COL['ink'], 'right', 'bold')
    S.text(colx - 420, y, '%s · %s · %s' % (s['src'][0], rel(s['start_min']), film), 12, COL['grey'], 'right')
S.text(W - 50, H - 14, 'ש׳ = זמן מסך בסרט (%.0f ש׳ סה"כ) · לשון העוגנים אומתה (data/lashon_verified.json) · tools/avoda_timeline.py (T-252) · גופן: %s' % (FILM, 'BA Vilna' if S.vilna else 'גופן מערכת'), 12, COL['grey'], 'right')

png = S.save(OUT + '.svg', OUT + '.png')
rep['svg'], rep['png'] = os.path.relpath(OUT + '.svg', ROOT), (os.path.relpath(png, ROOT) if png else None)
os.makedirs(os.path.dirname(os.path.abspath(JS)), exist_ok=True)
json.dump(rep, open(JS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
C.printout()
print('summary', rep['summary'], '| json', JS, '| png', png, '| end %.0f min after dawn, trumat %.0f min before' % (T['shir'][1], -T0))
sys.exit(1 if any(c['status'] == 'FAIL' for c in C.items) else 0)
