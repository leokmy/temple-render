#!/usr/bin/env python3
# tamid_film_plan.py – תסריט צילום מלא לסרט "תמיד של שחר – מקריאת הגבר לשיר" (הממציא, 8.12.2026).
# מקור הסדר והזמנים: data/avoda_timeline.json (T-252) ו-data/avoda_path.json (T-219) – 26 תחנות, תמיד א–ז, סדר אביי (יומא לג,א).
# מה הכלי עושה:
#   1. רשימת שוטים מלאה לחווה (shots/tamid_film_v1.json, פורמט tools/render_frames.py): שני שוטים (a/b) לכל תחנה מוצגת.
#      תחנות 1–12 – השוטים של האנימטיק T-266 (כבר עברו visual_qa בחווה); תחנות 13–26 – a מ-shots/avoda_path.json,
#      ו-b חדש: מסלול סביב אותה נקודת מבט (סיבוב/קירוב), נבחר במודל בקרני ray_cast – מרווח מן הקירות, קו ראייה פנוי,
#      לא בקודש הקדשים, בהיכל נשאר בהיכל ובחוץ לא נכנס להיכל/לאולם.
#   2. שעת היום לכל שוט לפי הדקה בציר הזמן: לפני עלות השחר – "night" (באבוקות, תמיד א,ג; ‎--predawn dawn לשמור על האנימטיק),
#      סביב ברקאי – "dawn", אחריו – "morning"; שוטי ההיכל שומרים את החשיפה שכוילה (‎-2, פריים 10801).
#   3. "כרטיס מקור" לכל שוט: שם התחנה, מראי המקום (מן הנתונים; סימון הלשון לכל כרטיס ולתכנית כולה מחושב מ-data/lashon_verified.json – T-552, T-1094), שורת תיאור במילים שלנו (עד 25 מילים),
#      הערך במחלקה העיונית (entries/<id>.json), וטיוטת קריינות. תחנות בלי דימוי (שתי הכתות, ברקאי, הזריקה) – כתובית בלבד
#      מעל השוט הבא; הזריקה – טקסט בלבד, בלי מצלמה ובלי זמן מסך משלה (אין דם – החלטת מיכאל).
#   4. בודק סדר (גם לכל רשימת שוטים קיימת, ‎--check): הסדר לפי n של התחנות (תמיד א–ז), 12 שלבי אביי, "חמש נרות ← דם התמיד ←
#      שתי נרות ← קטורת" (יומא לג,א; יומא יד,ב–טו,א), אין שחיטה לפני ברקאי וקול השער (תמיד ג,ב; ג,ז), אין שוט לזריקה,
#      שעת היום אינה חוזרת אחורה, משך כל שוט ≥ 1.5 ש', סכום הזמנים = אורך הסרט, שמות ייחודיים ושדות תקינים ל-render_frames.
# פלט: shots/tamid_film_v1.json, data/tamid_film_plan.json, ו-<out>/plan.html (עצמאי, RTL), <out>/cards.vtt (כתוביות המקור).
# שימוש:
#   python3 -I tools/tamid_film_plan.py --blend work/model.blend [--out work/tamid_film] [--predawn night|dawn]
#   python3 -I tools/tamid_film_plan.py --check shots/t266_tamid_animatic_v38.json      # בודק סדר בלבד, בלי מודל
#   בלי --blend: שוטי b חדשים נבנים גיאומטרית ומסומנים "לא אומת במודל" (WARN). קוד יציאה 1 על FAIL.
# המודל נפתח לקריאה בלבד – אין save. אין כאן רינדור; הרשימה נדחפת לחווה ועוברת shot_audit + visual_qa.
import os, sys, json, math, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from drawlib import Checks, open_model, argv_get, model_version

# T-440 (לילה כ): סדר הרמב"ם (תמידין ומוספין ו,ג – "ואחר שזורקין… מטיב… חמש הנרות"; כרבנן ביומא יד,ב–טו,א): דם התמיד ← חמש נרות.
# דעה אחרת – אבא שאול/אביי (יומא לג,א): חמש נרות ← דם התמיד. השם ABAYE נשמר לתאימות; data/decision_lamps_order.md
# T-465/T-478 (לילה כג): רמב"ם ו,ד – הקטורת ואחר כך הטבת שתי הנרות; ו,ה – האברים ואחר כך ברכת כהנים (אבא שאול/אביי ומשנה תמיד ו–ז – דעה אחרת)
ABAYE = ['maaracha_gdola', 'maaracha_ketoret', 'gizrei_etzim', 'dishun_pnimi', 'dam_tamid', 'hatava5', 'ketoret', 'hatava2',
         'evarim', 'mincha', 'chavitin', 'nesachim']
TIME_ORDER = {'night': 0, 'dawn': 1, 'morning': 2, 'noon': 3, 'sunset': 4}
RENDER_FIELDS = {'name', 'loc', 'target', 'lens', 'frame', 'exposure', 'scene_time', 'interior', 'fire_ok', 'hide', 'cut', 'clip_start',
                 'marker', 'at', 'ortho_scale', 'lamps_state', 'model_min', 'show'}   # lamps_state – T-393 (render_frames, מודל v50)
NAME_RE = re.compile(r'^(?:[A-Z][A-Z0-9]*_(\d{2})|[A-Z]+(\d{2}))_')   # TF_13_x_a / T266_04_x_b / AP13_x
CARD_MAX_WORDS = 25
MIN_SHOT = 1.5
# T-367 (לילה טז): השהיה בסוף שוט – התקיעה השלישית של השיר (S26_tekiot_prakim#3) נחתכה בסוף הסרט (temp_track T7, av_sync_board V5).
# "על כל פרק – תקיעה" (תמיד ז,ג; סוכה ה,ה "ותשע לתמיד של שחר"): שלוש תקיעות שלמות. השוט האחרון מתארך; אורך הסרט גדל באותה מידה.
TAIL_HOLD = {'TF_26_shir_b': (2.0, 'T-367: השהיה של 2 ש\' – שהתקיעה השלישית של השיר (S26_tekiot_prakim#3) תישמע עד סופה; תמיד ז,ג')}
# T-407 / T-400 (לילה יח, מודל v51): תחנות 3 (הכתות) ו-9 (ברקאי) – מוצגות. אין להן זמן מסך בציר הזמן (film_start = film_end),
# ולכן הן "גוזרות" את זמנן מתחילת התחנה המוצגת שאחריהן – באותו חלון שבו הייתה הכתובית שלהן (הכיור / לשכת הטלאים), כך שהקריינות,
# מפת הקול ואורך הסרט אינם זזים. המצלמות קבועות: הכתות – V46_kitot_night_a/b (T-272, v41/v46); ברקאי – הצופה kohen_tzofe_barkai
# על ראש החומה המזרחית (v51), פניו מזרחה ודרומה – "עד שבחברון". line – הכתובית שעל המסך (במילים שלנו + לשון המשנה שאומתה).
CARVE = {
    'kitot': dict(secs=5.52, model_min='v46',
                  a=dict(loc=[-170.0, 86.0, 31.0], target=[-170.0, 101.5, 17.5], lens=22),
                  b=dict(loc=[-171.0, 95.0, 22.5], target=[-150.0, 99.5, 18.5], lens=28),
                  line='שתי כתות יוצאות באבוקות, אלו במזרח ואלו במערב; נפגשות: "שלום, הכל שלום"'),
    'barkai': dict(secs=5.0, model_min='v51',
                   a=dict(loc=[240.5, 73.5, 26.5], target=[300.0, 20.0, 26.0], lens=32),
                   b=dict(loc=[243.0, 84.0, 26.0], target=[252.0, 66.0, 24.5], lens=28),
                   line='"צאו וראו אם הגיע זמן השחיטה" – והצופה משיב: "האיר פני כל המזרח"'),
}
# T-403 / T-405 (לילה יח, v51): אחרי שני שוטי השיר – העם בעזרת ישראל: "הגיעו לפרק, תקעו, והשתחוו העם" (תמיד ז,ג – אומת).
# c – העם עומדים (מבעד לשער ניקנור), d – משתחווים (yisrael_hisht_, שדה show ב-render_frames). הסרט מתארך בסכום שלהם,
# כך שסוף הסרט ≥ סוף הרמז האחרון במפת הקול + שנייה (P10).
SHIR_EXTRA = [
    dict(ab='c', secs=3.6, cam=dict(loc=[-14.0, 45.0, 21.5], target=[-60.0, 45.0, 16.0], lens=30, model_min='v51'),
         line='העם בעזרת ישראל, מאחורי הדוכן, פניהם אל המזבח וההיכל', refs=['תמיד ז,ג', 'כלים א,ח', 'מידות ב,ו']),
    dict(ab='d', secs=3.6, cam=dict(loc=[-38.0, -10.0, 36.0], target=[-40.0, 45.0, 14.0], lens=30, model_min='v51',
                                    show=['yisrael_hisht_'], hide=['yisrael_am_']),
         line='על כל פרק תקיעה, ועל כל תקיעה השתחויה', refs=['תמיד ז,ג', 'אבות ה,ה']),
]
SOUND_CUES = os.path.join(ROOT, 'data', 'sound_map_cues.json')
TAIL_PAD = 1.0


# T-389: "אין דם" – אין המילה "דם" (גם לא "הדם", "בדם", "ודם"...) בשום טקסט שנאמר או מוצג: line, narration_draft, title, כתוביות.
# אין חריג של "בלי דם" – הערת הפקה אינה נאמרת; משפט שמתחיל ב"במודל" (הערת הפקה) מוסר מן הנאמר ונשמר ב-production_note.
DAM_RE = re.compile(r'(?<![א-ת])[ובכלמהש]{0,3}דם(?:ו|ה|ם|ים)?(?![א-ת])')
# T-552 (סוכן א, לילה כז): סימון הלשון נבנה מ-data/lashon_verified.json (כמו T-533 / avoda_path.lashon_of) – לא "לא אומת" גורף.
_LVP = os.path.join(ROOT, 'data', 'lashon_verified.json')
_LV = json.load(open(_LVP, encoding='utf-8')).get('refs', {}) if os.path.exists(_LVP) else {}
try:   # לילה כח (סוכן ג): אותו זיהוי כמו lashon_audit/lashon_refs – טווחים ("ב,י–יב") ומפתחות עם סוגריים
    import lashon_refs as _LR
    _VER = _LR.la.load_verified(_LVP)[0]
except Exception:
    _LR, _VER = None, {}
def _is_verified(r, base):
    if base in _LV: return True
    if _LR is None: return False
    rs = _LR.refs_of([str(r)])
    return bool(rs) and all(_LR.la.verified_key(x, _VER) for x in rs)
def lashon_of(src, prefix='במילים שלנו'):
    """prefix + מה שאומת ב-lashon_verified ומה שלא (לפי שם המקור בלי הסוגריים)."""
    ok, no = [], []
    for r in (src or []):
        base = str(r).split(' (')[0].strip()
        (ok if _is_verified(r, base) else no).append(base)
    if not ok: return prefix + ' – לשון המקורות לא אומתה'
    return prefix + ' – אומת: ' + ', '.join(ok) + ((' | לא אומת: ' + ', '.join(no)) if no else '')

def plan_lashon(plan):
    """T-1094 (סוכן ג, תחנה 2): שורת הלשון של התכנית כולה – מחושבת לפי מקור מול data/lashon_verified.json (כמו lashon_of),
    במקום התווית הגורפת הישנה. מונה כל מראה מקום פעם אחת (כרטיסי השוטים והכתוביות); מה שלא אומת – נרשם בשמו."""
    seen, ok, no = set(), [], []
    cards = [(r.get('card') or {}).get('refs') or [] for r in plan.get('rows', [])] + [o.get('refs') or [] for o in plan.get('overlays', [])]
    for refs in cards:
        for r in refs:
            base = str(r).split(' (')[0].strip()
            if base in seen: continue
            seen.add(base); (ok if _is_verified(r, base) else no).append(base)
    if not seen: return 'אין מראי מקום בתכנית'
    if not no: return 'לשון המקורות: כל %d מראי המקום אומתו (data/lashon_verified.json)' % len(ok)
    return 'לשון המקורות: %d מתוך %d מראי מקום אומתו (data/lashon_verified.json) | לא אומתו: %s' % (len(ok), len(seen), ', '.join(no))

def spoken(text):
    """(הנאמר, הערת ההפקה): משפטים שמתחילים ב"במודל" – הערת הפקה, לא נאמרים ולא מוצגים."""
    parts = re.split(r'(?<=\.)\s+', text.strip())
    keep = [x for x in parts if not x.startswith('במודל')]; note = [x for x in parts if x.startswith('במודל')]
    return ' '.join(keep), ' '.join(note)
# כתוביות לתחנות שאין להן דימוי (במילים שלנו; סימון הלשון – lashon_of / TEXT_CARD_LASHON)
TEXT_CARDS = {
    'kitot': 'שתי כתות יוצאות באבוקות, זו במזרח וזו במערב, ובודקות את העזרה עד מקום עשיית החביתין',
    'barkai': '"האיר פני כל המזרח" – הממונה שואל, והצופה משיב: ברקאי. מעתה כשרה שחיטת התמיד',
    # T-574 (לילה כח): לשון הרמב"ם המאומתת (data/texts, ו,ג) – "ואחר שזורקין [את הדם]…"; המילה "דם" מושמטת (T-389, החלטת מיכאל)
    'zrika': 'הזריקה, ואחריה הטבת חמש הנרות: "ואחר שזורקין… מטיב זה שבהיכל חמש נרות ויוצאין" (רמב"ם תמידין ומוספין ו,ג; תמיד ד,א)',
}
# T-574: שדה lashon לכרטיסי טקסט שהלשון שלהם מצוטטת ואומתה (במקום "במילים שלנו")
TEXT_CARD_LASHON = {
    'zrika': 'לשון המקור – אומת מול data/texts (T-574): רמב"ם תמידין ומוספין ו,ג ("ואחר שזורקין… מטיב זה שבהיכל חמש נרות"), תמיד ד,א; המילה "דם" הושמטה במכוון (החלטת מיכאל)',
}



# T-231: אורך הקריינות לכל תחנה (מפתח avoda_path) – לכתוביות שבלי דימוי
def _narr_secs(path=os.path.join(ROOT, 'data', 'narration_tamid_v1.json'), wps=2.3, gap=0.35):
    try:
        from narration_sync import sentences, words
        S = sentences(json.load(open(path, encoding='utf-8')))
    except Exception:
        return {}
    out = {}
    for x in S:
        out[x['key']] = out.get(x['key'], -gap) + len(words(x['text'])) / wps + gap
    return {k: round(v, 2) for k, v in out.items()}
NARR_SECS = _narr_secs()

def load(p): return json.load(open(p, encoding='utf-8'))


def scene_time_for(minute, predawn):
    if minute < -10: return predawn
    if minute < 5: return 'dawn'
    return 'morning'


# T-1463 (סוכן ג, תחנה 14): תחנות שמראי המקום שלהן אינם מקוצצים לשלושה – בברכת הכהנים שני האחרונים (רמב"ם תפלה ונשיאת כפים יד,י;
# יומא לט,ב – T-1451) הם מראי המקום לדעה שפסקו מלברך בשם המפורש משמת שמעון הצדיק, ואסור שייעלמו מן הכרטיס בחילול הבא.
REFS_FULL = {'birkat_kohanim'}
CARD_REFS_NOTE = {'birkat_kohanim': 'T-1451 (תחנה 11, סוכן ג; הבודק ההלכתי, תחנה 10): נוספו מראי המקום לדעת הרמב"ם שפסקו מלברך בשם המפורש משמת שמעון הצדיק '
                                     '(תפלה ונשיאת כפים יד,י; יומא לט,ב). card.line והקריינות לא שונו – ממתין להכרעת מיכאל.'}


def short_srcs(src, k=3, key=None):
    if key in REFS_FULL: k = None
    out = []
    for s in src:
        s = re.sub(r'\s*\((?:מספר ההלכה|לשון)[^)]*\)', '', s).strip()
        if s not in out: out.append(s)
    return out[:k]


def words(s): return len(s.split())


def clip_words(s, n=CARD_MAX_WORDS):
    w = s.split()
    return s if len(w) <= n else ' '.join(w[:n]) + '…'


# ---------------------------------------------------------------- בודק הסדר
def station_of(name, by_n):
    m = NAME_RE.match(name)
    if not m: return None
    return by_n.get(int(m.group(1) or m.group(2)))


def check_order(shots, stations, C, label='', plan=None):
    """בודק רשימת שוטים מול סדר התחנות. shots: רשימת dict עם name (ואפשר scene_time). plan: תכנית מלאה (זמנים/כתוביות)."""
    by_n = {s['n']: s for s in stations}
    seq = []; skipped = []
    for sh in shots:
        st = station_of(sh['name'], by_n)
        if st is None: skipped.append(sh['name']); continue
        seq.append((sh, st))
    pre = (label + ': ') if label else ''
    if skipped:
        C.flag('O0', pre + 'שוטים שאינם תחנה (כיול/שונות) – מחוץ לבדיקת הסדר', True, ', '.join(skipped[:6]) + ('…' if len(skipped) > 6 else ''), status='INFO')
    ns = [st['n'] for _, st in seq]
    bad = [(a, b) for a, b in zip(ns, ns[1:]) if b < a]
    C.flag('O1', pre + 'סדר השוטים לפי סדר התחנות (תמיד א–ז)', not bad, '%d שוטים, %d תחנות' % (len(ns), len(set(ns))) if not bad else
           'חוזר אחורה: ' + ', '.join('%d→%d' % x for x in bad[:5]), None, 'תמיד א–ז; רמב"ם תמידין ומוספין ו')
    # סדר אביי – על השלבים שיש להם שוט, ובתכנית מלאה גם על הכתוביות (הזריקה) במקומן לפני השוט שמעליו הן מוצגות
    over = {}
    for ov in (plan or {}).get('overlays', []):
        if ov.get('over_shot'): over.setdefault(ov['over_shot'], []).append(by_n[ov['station_n']])
    tags = []
    for sh, st in seq:
        for s2 in over.get(sh['name'], []) + [st]:
            for t in s2.get('abaye') or []:
                if t not in tags: tags.append(t)
    idx = [ABAYE.index(t) for t in tags if t in ABAYE]
    ok = idx == sorted(idx)
    C.flag('O2', pre + 'סדר המערכה – רמב"ם ו (אביי, ובהטבת חמש נרות – כרבנן; %d מתוך 12 שלבים בסרט)' % len(idx), ok, ' ← '.join(t for t in tags if t in ABAYE) if ok else 'סדר שגוי: %s' % tags,
           None, 'יומא לג,א')
    # T-465/T-478: חמש נרות ← קטורת ← שתי נרות (רמב"ם ו,ד); אברים ← ברכת כהנים (רמב"ם ו,ה)
    key_first = {}
    for i, (_, st) in enumerate(seq): key_first.setdefault(st['key'], i)
    k = [key_first.get(x) for x in ('hatava5', 'ketoret', 'hatava2')]
    if None not in k:
        C.flag('O3', pre + 'הטבת חמש נרות ← קטורת ← שתי נרות (רמב"ם ו,ד)', k[0] < k[1] < k[2], 'מקומות %s' % k, None, 'רמב"ם תמידין ומוספין ו,ד; יומא יד,ב (חכמים); יומא לג,א – דעה אחרת')
    else:
        C.flag('O3', pre + 'הטבת חמש נרות ← קטורת ← שתי נרות (רמב"ם ו,ד)', True, 'לא כל השלבים ברשימה (%s)' % k, status='INFO')
    kb = [key_first.get(x) for x in ('evarim_mizbeach', 'birkat_kohanim')]
    if None not in kb:
        C.flag('O3b', pre + 'העלאת האברים ← ברכת כהנים (רמב"ם ו,ה)', kb[0] < kb[1], 'מקומות %s' % kb, None, 'רמב"ם תמידין ומוספין ו,ה; משנה תמיד ז,ב–ג – דעה אחרת')
    # אין שחיטה לפני ברקאי וקול השער
    ksh = key_first.get('shechita')
    if ksh is not None:
        ok3 = seq[ksh][1]['n'] > 9 and ('shaar_heichal' not in key_first or key_first['shaar_heichal'] < ksh)
        C.flag('O4', pre + 'השחיטה אחרי ברקאי ואחרי קול השער הגדול', ok3, 'פתיחת השער לפני השחיטה' if ok3 else 'השחיטה לפני פתיחת השער',
               None, 'תמיד ג,ב; תמיד ג,ז')
    # אין שוט לזריקה / לתחנה שאינה מוצגת
    nod = [sh['name'] for sh, st in seq if not st.get('show')]
    C.flag('O5', pre + 'אין שוט לתחנה שאינה מוצגת (הזריקה – טקסט בלבד)', not nod, 'אין' if not nod else ', '.join(nod), None, 'החלטת מיכאל: אין דם')
    # שעת היום אינה חוזרת אחורה (שוטי פנים – מדולגים)
    tl = [(sh['name'], TIME_ORDER[sh['scene_time']]) for sh, st in seq if sh.get('scene_time') in TIME_ORDER]
    back = [(a[0], b[0]) for a, b in zip(tl, tl[1:]) if b[1] < a[1]]
    if tl:
        C.flag('O6', pre + 'שעת היום מתקדמת (לילה ← שחר ← בוקר)', not back, '%d שוטים עם scene_time' % len(tl) if not back else
               'חוזר אחורה: ' + '; '.join('%s→%s' % x for x in back[:3]), None, 'תמיד א,ב; תמיד ג,ב')
    # לילה אחרי ברקאי – אסור; אור יום לפני קריאת הגבר – אזהרה
    late_night = [sh['name'] for sh, st in seq if sh.get('scene_time') == 'night' and st['n'] > 9]
    if tl:
        C.flag('O7', pre + 'אין שוט לילה אחרי ברקאי', not late_night, 'אין' if not late_night else ', '.join(late_night), None, 'תמיד ג,ב')
    # כל תחנה מוצגת – יש לה שוט (רק בתכנית מלאה)
    if plan:
        miss = [s['n'] for s in stations if s.get('show') and s['n'] not in set(ns)]
        C.flag('O8', pre + 'לכל תחנה מוצגת יש שוט', not miss, '%d תחנות מוצגות' % sum(1 for s in stations if s.get('show')) if not miss else 'חסר: %s' % miss)
    return seq


# T-368 (לילה טז): מצב הנרות בכל שוט לפי סדר אביי – "חמש נרות קודמות לדם התמיד, ודם התמיד קודם להטבת שתי נרות"
# (יומא לג,א; תמיד ג,ט; ו,א – אומת). המצב נגזר מן התחנות שכבר עברו בסרט (הטבה = ניקוי והדלקה מחדש).
LAMPS = {'before': 'לפני ההטבה – שבעת הנרות כפי שהם מן הערב',
         'hatava5': 'בהטבת חמש נרות',
         '5of7': 'חמש מוטבות, שתיים עדיין לא (אחרי הטבת חמש ולפני הטבת שתיים)',
         'hatava2': 'בהטבת שתי הנרות',
         '7of7': 'כל השבע מוטבות'}


def lamps_states(plan, shots=None):
    """shot.lamps_state לכל שורה בתכנית, לפי מקום השורה ביחס לתחנות hatava5 ו-hatava2."""
    seen5 = seen2 = False
    for r in plan['rows']:
        k = r['station_key']
        if k == 'hatava5': st = 'hatava5'; seen5 = True
        elif k == 'hatava2': st = 'hatava2'; seen2 = True
        elif seen2: st = '7of7'
        elif seen5: st = '5of7'
        else: st = 'before'
        r['lamps_state'] = st; r['lamps_state_he'] = LAMPS[st]
        if shots is not None:   # T-393: גם בשוט עצמו – render_frames (v50) מעמעם את הנרות שטרם הוטבו
            for s in shots:
                if s['name'] == r['shot']: s['lamps_state'] = st


def check_lamps(plan, C):
    """L1: מצב הנרות עולה בסדר אביי; בשוטי השחיטה – 5of7, ובשוט אחרי הטבת שתיים – 7of7."""
    order = list(LAMPS)
    rows = [r for r in plan['rows'] if 'lamps_state' in r]
    seq = [order.index(r['lamps_state']) for r in rows]
    mono = all(a <= b for a, b in zip(seq, seq[1:]))
    sh = [r['shot'] for r in rows if r['station_key'] == 'shechita' and r['lamps_state'] != 'before']   # T-440: השחיטה לפני הטבת חמש (רמב"ם ו,ג)
    k2 = [r['shot'] for r in rows if r['station_key'] == 'ketoret' and r['lamps_state'] != '5of7']   # T-465: הקטורת לפני הטבת שתיים (רמב"ם ו,ד)
    ok = bool(rows) and mono and not sh and not k2
    C.flag('L1', 'מצב הנרות לפי סדר הרמב"ם (דם התמיד ← חמש ← קטורת ← שתיים)', ok,
           '%d שוטים; בשחיטה – לפני ההטבה (רמב"ם ו,ג), בקטורת 5/7, אחרי הטבת שתיים 7/7 (ו,ד)' % len(rows) if ok else 'סדר: %s; שחיטה: %s; קטורת: %s' % (mono, sh, k2),
           None, 'יומא לג,א; תמיד ג,ט; ו,א (אומת)')


def retime_to_clock(plan, clock):
    """T-416 (לילה יט): שעון אחד. clock – אנימטיק (למשל data/animatic_t407_timeline.json: stations[].key/film_start/film_end,
    film_seconds). כל תחנה בתכנית מקבלת את החלון שלה בשעון האנימטיק והקול: שתי שורות (a/b) – חצי לכל שוט; יותר (השיר: a,b,c,d) –
    לפי היחס של משכי השורות שנבנו. הכתוביות זזות עם השוט שמתחתיהן. מחזיר (אורך הסרט, מספר השורות שזזו, תחנות בלי שעון)."""
    win = {s['key']: (s['film_start'], s['film_end']) for s in clock.get('stations', [])
           if isinstance(s.get('film_start'), (int, float)) and s.get('film_end', 0) > s['film_start']}
    by = {}
    for r in plan['rows']: by.setdefault(r['station_key'], []).append(r)
    moved, missing, delta = 0, [], {}
    for key, rs in by.items():
        if key not in win: missing.append(key); continue
        f0, f1 = win[key]
        w = [0.5, 0.5] if len(rs) == 2 else [r['dur'] for r in rs]
        tot = sum(w); t = f0
        for r, x in zip(rs, w):
            t1 = f1 if r is rs[-1] else round(t + (f1 - f0) * x / tot, 2)
            if abs(r['start'] - t) > 0.01 or abs(r['end'] - t1) > 0.01: moved += 1
            delta[r['shot']] = round(t - r['start'], 2)
            r['start'], r['end'], r['dur'] = round(t, 2), round(t1, 2), round(t1 - t, 2)
            if r.get('hold'): r['hold']['note'] = 'T-416: השהיה בתוך חלון השיר בשעון האנימטיק'
            t = t1
    for o in plan.get('overlays', []):
        if o.get('over_shot') in delta: o['at'] = round(o['at'] + delta[o['over_shot']], 2)
    end = max(r['end'] for r in plan['rows'])
    fs = clock.get('film_seconds') or end
    return round(max(fs, end), 2), moved, missing


def retime_in_place(argv, CLOCK, clock_rel, PATH, C):
    """T-416: מתזמן מחדש את data/tamid_film_plan.json הקיים (בלי לבנות מצלמות מחדש – שומר lashon_refs, הערות והוספות ידניות),
    משלים card.entry מ-avoda_path (E3), ומעדכן film_seconds. רשימת השוטים לא משתנה. ‎--rebuild – בנייה מלאה ואז תזמון."""
    pp = argv_get(argv, '--out-plan', os.path.join(ROOT, 'data', 'tamid_film_plan.json'))
    doc = load(pp)
    ent = {s['key']: s.get('entry') for s in PATH['stations']}
    fixed = 0
    for r in doc['rows']:
        e = ent.get(r['station_key'])
        if e and (r.get('card') or {}).get('entry') != e:
            r['card']['entry'] = e; fixed += 1
            ep = os.path.join(ROOT, 'entries', e + '.json')
            if os.path.exists(ep): r['card']['entry_title'] = load(ep).get('title')
    FS, moved, missing = retime_to_clock(doc, CLOCK)
    rel = os.path.relpath(os.path.abspath(clock_rel), ROOT)
    C.flag('K1', 'שעון אחד: התכנית על שעון האנימטיק והקול (%s)' % rel, not missing,
           '%d שורות תוזמנו מחדש; אורך %.2f ש\'; entry הושלם ב-%d שורות' % (moved, FS, fixed) + ('' if not missing else '; בלי שעון: ' + ', '.join(missing)),
           None, 'T-416; יומא לג,א (הסדר)')
    rows = doc['rows']
    short = [r['shot'] for r in rows if r['dur'] < MIN_SHOT]
    C.flag('K2', 'כל שוט ≥ %.1f ש\' אחרי התזמון' % MIN_SHOT, not short, ', '.join(short) or 'אין', None, 'T-416')
    gaps = [b['shot'] for a, b in zip(rows, rows[1:]) if abs(a['end'] - b['start']) > 0.011]
    C.flag('K3', 'רצף בלי חורים/חפיפות', not gaps, ', '.join(gaps) or 'רציף', None, 'T-416')
    lce = last_cue_end()
    C.flag('K4', 'סוף הסרט ≥ סוף הרמז האחרון + שנייה', lce is None or FS >= lce + TAIL_PAD - 0.01, '%.2f ≥ %.2f' % (FS, (lce or 0) + TAIL_PAD), None, 'T-403; תמיד ז,ג')
    doc.update(film_seconds=FS, clock=rel, clock_note='T-416 (לילה יט): חלונות התחנות על שעון האנימטיק והקול; a/b – חצי לכל שוט, השיר – לפי היחס')
    [c.update(detail=c.get('detail') or '—') for c in C.items]; C.printout(); print(C.summary())
    json.dump(doc, open(pp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    vtt(doc, os.path.join(argv_get(argv, '--out', os.path.join(ROOT, 'work', 'tamid_film')), 'cards.vtt'))
    print('->', pp)
    return 1 if any(c['status'] == 'FAIL' for c in C.items) else 0


def apply_hold(plan, film_seconds):
    """TAIL_HOLD: מאריך שוטים בתכנית (dur/end) ודוחה את מה שאחריהם; מחזיר את אורך הסרט החדש."""
    shift, moved = 0.0, {}
    for r in plan['rows']:
        moved[r['shot']] = shift; r['start'] = round(r['start'] + shift, 2)
        if r['shot'] in TAIL_HOLD:
            h, why = TAIL_HOLD[r['shot']]; r['dur'] = round(r['dur'] + h, 2); r['hold'] = dict(seconds=h, why=why); shift += h
        r['end'] = round(r['start'] + r['dur'], 2)
    for o in plan.get('overlays', []):            # כתובית זזה עם השוט שמתחתיה
        if moved.get(o.get('over_shot')): o['at'] = round(o['at'] + moved[o['over_shot']], 2)
    return round(film_seconds + shift, 2)


def check_no_blood(plan, C):
    """N-dam (T-389): אין המילה "דם" בשום טקסט שנאמר או מוצג – שורות (title, card.title, card.line, narration_draft) וכתוביות."""
    hits = []
    for r in plan.get('rows', []):
        c = r.get('card') or {}
        for k, t in (('title', r.get('title')), ('card.title', c.get('title')), ('card.line', c.get('line')), ('narration_draft', r.get('narration_draft'))):
            if t and DAM_RE.search(t): hits.append('%s.%s' % (r['shot'], k))
    for o in plan.get('overlays', []):
        for k in ('title', 'text'):
            if o.get(k) and DAM_RE.search(o[k]): hits.append('overlay %s.%s' % (o.get('station_key'), k))
    C.flag('N-dam', 'אין "דם" בנאמר ובמוצג', not hits, 'אין' if not hits else ', '.join(hits[:5]), None, 'החלטת מיכאל "אין דם"; יומא לג,א – הסדר בלשון הגמרא בלבד')


def check_plan(plan, shots, film_seconds, C):
    check_no_blood(plan, C)
    names = [s['name'] for s in shots]
    dup = sorted({n for n in names if names.count(n) > 1})
    C.flag('P1', 'שמות שוטים ייחודיים', not dup, '%d שוטים' % len(names) if not dup else 'כפולים: %s' % dup)
    badf = []
    for s in shots:
        extra = set(s) - RENDER_FIELDS
        if extra or not (('loc' in s and 'target' in s) or 'marker' in s): badf.append('%s %s' % (s['name'], sorted(extra)))
        if s.get('scene_time') and s['scene_time'] not in TIME_ORDER: badf.append(s['name'] + ' scene_time')
    C.flag('P2', 'שדות תקינים ל-render_frames.py', not badf, 'תקין' if not badf else '; '.join(badf[:4]))
    rows = plan['rows']
    short = [r['shot'] for r in rows if r['dur'] < MIN_SHOT - 1e-6]
    C.flag('P3', 'משך כל שוט ≥ %.1f ש\'' % MIN_SHOT, not short, 'קצר ביותר %.2f ש\'' % min(r['dur'] for r in rows) if not short else ', '.join(short))
    tot = sum(r['dur'] for r in rows)
    gaps = [r['shot'] for a, r in zip(rows, rows[1:]) if abs(a['end'] - r['start']) > 0.011]
    C.flag('P4', 'הזמנים רציפים וסכומם = אורך הסרט', abs(tot - film_seconds) < 0.05 and not gaps, '%.2f ש\' מתוך %.2f' % (tot, film_seconds) +
           ('' if not gaps else '; רווח לפני ' + ', '.join(gaps[:3])))
    longw = [r['shot'] for r in rows if words(r['card']['line']) > CARD_MAX_WORDS] + [o['station_key'] for o in plan['overlays'] if words(o['text']) > CARD_MAX_WORDS]
    C.flag('P5', 'כרטיסי המקור – עד %d מילים, במילים שלנו' % CARD_MAX_WORDS, not longw, 'תקין' if not longw else ', '.join(longw))
    nosrc = [r['shot'] for r in rows if not r['card']['refs']]
    C.flag('P6', 'לכל שוט מראה מקום', not nosrc, 'תקין' if not nosrc else ', '.join(nosrc))
    zr = [o for o in plan['overlays'] if o['station_key'] == 'zrika']
    ok = len(zr) == 1 and zr[0].get('image') is None and not any(r['station_key'] == 'zrika' for r in rows)
    C.flag('P7', 'הזריקה – כתובית בלבד, בלי מצלמה ובלי זמן מסך משלה', ok, 'כתובית מעל השוט הבא' if ok else 'שגוי', None, 'החלטת מיכאל: אין דם; תמיד ד,א')
    misse = [r['card']['entry'] for r in rows if r['card']['entry'] and not os.path.exists(os.path.join(ROOT, 'entries', r['card']['entry'] + '.json'))]
    C.flag('P8', 'הערכים המקושרים קיימים ב-entries/', not misse, 'תקין' if not misse else ', '.join(sorted(set(misse))))
    le = last_cue_end()
    if le is not None:
        endf = max(r['end'] for r in rows)
        C.flag('P10', 'סוף הסרט ≥ סוף הרמז האחרון במפת הקול + %.0f ש\'' % TAIL_PAD, endf >= le + TAIL_PAD - 1e-6,
               'סוף הסרט %.2f, הרמז האחרון (עם ההשתחוויה) %.2f' % (endf, le), None, 'תמיד ז,ג (על כל תקיעה השתחויה); T-403')
    unv = [s['shot'] for s in plan['rows'] if s.get('verified') is False]
    C.flag('P9', 'שוטי b חדשים נבדקו במודל (מרווח, קו ראייה, תחום)', not unv, 'כולם' if not unv else '%d לא נבדקו (בלי --blend)' % len(unv),
           status=None if not unv else 'WARN')


# ---------------------------------------------------------------- מצלמות b
class Geo:
    def __init__(self, blend):
        self.M, self.mode = open_model(blend) if blend else (None, 'none')
        if not self.M: return
        bpy = self.M.bpy
        for c in bpy.data.collections: c.hide_viewport = c.hide_render
        for o in bpy.data.objects: o.hide_viewport = o.hide_render
        bpy.context.view_layer.update(); self.M.dg = bpy.context.evaluated_depsgraph_get()
        B = lambda p, c='': self.M.box(self.M.find(p, c)) if self.M.find(p, c) else None
        self.H, self.U = B('heichal__m_ffffff'), B('ulam__m_ffffff')
        self.HX0, self.HX1 = self.H[0][0], self.H[1][0]
        self.DVIR_X1 = self.HX0 + 20   # קודש הקדשים 20 אמה (מידות ד,ז)
        # ראשי הדמויות (כהנים ולוים – EMPTY עם instance_collection, כמו ב-shot_audit): מרכז הראש כ-3.2 אמה מעל הבסיס
        self.HEADS = [tuple(o.matrix_world.translation + self.M.V((0, 0, 3.2))) for o in bpy.data.objects
                      if o.type == 'EMPTY' and o.instance_collection and not o.hide_render]
    SKIP = ('body_', 'ketonet', 'avnet', 'migbaat', 'hair_', 'eye_', 'log', 'smoke', 'part_', 'fire', 't164', 't166', 'archived', 'rf_cam')

    def in_dvir(self, p): return self.HX0 - 1 < p[0] < self.DVIR_X1 + 1.0 and self.H[0][1] - 1 < p[1] < self.H[1][1] + 1
    def in_heichal(self, p): return self.HX0 + 20 <= p[0] <= self.HX1 and self.H[0][1] <= p[1] <= self.H[1][1]
    def in_ulam(self, p): return self.U[0][0] <= p[0] <= self.U[1][0] and self.U[0][1] <= p[1] <= self.U[1][1]
    def first(self, o, d):
        h = self.M.ray(o, d, skip=self.SKIP); return h[0] if h else None
    def clear(self, p, r=0.9):
        for d in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]:
            h = self.first(p, d)
            if h and math.dist(p, h[1]) < r: return False
        return True
    def los(self, cam, tgt):
        d = [tgt[i] - cam[i] for i in range(3)]; L = math.sqrt(sum(x * x for x in d)); h = self.first(cam, d)
        return h is None or math.dist(cam, h[1]) >= L - 1.2

    def faces_ok(self, cam, tgt, lens, max_frac=0.065, head=0.45, sensor_h=36 * 9 / 16):
        """פנים לא מזוהות: כל ראש בשדה הראייה תופס פחות מ-7% מגובה הפריים (כמו shot_audit סעיף 9)."""
        f = [tgt[i] - cam[i] for i in range(3)]; L = math.sqrt(sum(x * x for x in f)); f = [x / L for x in f]
        half = math.atan(18.0 / lens)   # חצי זווית אופקית (חיישן 36 מ"מ)
        for h in self.HEADS:
            v = [h[i] - cam[i] for i in range(3)]; d = math.sqrt(sum(x * x for x in v))
            if d < 1e-3: return False
            cosang = sum(v[i] * f[i] for i in range(3)) / d
            if cosang < math.cos(half * 1.1): continue
            if head * lens / (d * cosang * sensor_h) > max_frac: return False   # עומק לאורך ציר המצלמה, כמו ב-shot_audit; מרווח ביטחון 6.5%
        return True

    def b_camera(self, a, zone, figures=True):
        """מצלמה שנייה לתחנה: סיבוב סביב המטרה וקירוב קל. מחזיר (shot, verified, note)."""
        loc, tgt = a['loc'], a['target']
        dx, dy = loc[0] - tgt[0], loc[1] - tgt[1]; r0 = math.hypot(dx, dy); az0 = math.atan2(dy, dx)
        # בתחנה עם דמויות – לא מתקרבים (פנים לא מזוהות, החלטת מיכאל; shot_audit סעיף 9: ראש עד 7% מגובה הפריים)
        fs = (1.0, 1.15, 1.3) if figures else (0.85, 1.0, 0.7, 1.15)
        cands = [(yaw, f) for yaw in (25, -25, 40, -40, 15, -15, 55, -55) for f in fs]
        for yaw, f in cands:
            az = az0 + math.radians(yaw); r = r0 * f
            cam = [tgt[0] + r * math.cos(az), tgt[1] + r * math.sin(az), loc[2] - (1 - f) * 0.6 * (loc[2] - tgt[2])]
            if not self.M:
                return cam, False, 'סיבוב %+d°, מרחק ×%.2f – לא אומת במודל' % (yaw, f)
            if self.in_dvir(cam): continue
            if zone == 'heichal' and not self.in_heichal(cam): continue
            if zone != 'heichal' and (self.in_heichal(cam) or self.in_ulam(cam)): continue
            if not self.clear(cam) or not self.los(cam, tgt): continue
            if figures and not self.faces_ok(cam, tgt, a.get('lens', 30)): continue
            return cam, True, 'סיבוב %+d°, מרחק ×%.2f – מרווח, קו ראייה וגודל הפנים נבדקו במודל' % (yaw, f)
        return None, False, 'לא נמצאה מצלמה שנייה'


# ---------------------------------------------------------------- בניית התכנית
def build(TL, PATH, BASE, REUSE, geo, predawn, prefix='TF'):
    paths = {s['n']: s for s in PATH['stations']}
    base = {s['name']: s for s in BASE}
    reuse = {}
    for s in REUSE:
        m = NAME_RE.match(s['name'])
        if m and s['name'][-2:] in ('_a', '_b'): reuse.setdefault(int(m.group(1) or m.group(2)), {})[s['name'][-1]] = s
    shots, rows, overlays, notes = [], [], [], []
    pending = []   # כתוביות שממתינות לשוט הבא
    carve = 0.0    # T-407/T-400: זמן שתחנה בלי זמן מסך גזרה מתחילת התחנה המוצגת הבאה
    for st in TL['stations']:
        p = paths[st['n']]
        st = dict(st, abaye=p.get('abaye'), zone=p.get('zone'), what=p.get('what', ''))
        if st['show'] and st['key'] in CARVE and st['film_end'] - st['film_start'] < 0.01:
            cv = CARVE[st['key']]; st['film_end'] = round(st['film_start'] + cv['secs'], 2)
        elif st['show'] and carve:
            st['film_start'] = round(st['film_start'] + carve, 2); carve = 0.0
        if not st['show']:
            txt = TEXT_CARDS.get(st['key'], st['title'])
            ov = dict(station_n=st['n'], station_key=st['key'], title=st['title'], text=txt, refs=short_srcs(st['src'], key=st['key']), image=None,
                      lashon=TEXT_CARD_LASHON.get(st['key']) or lashon_of(st['src']))
            overlays.append(ov); pending.append(ov); continue
        stime = scene_time_for(st['start_min'], predawn)
        interior = st['zone'] == 'heichal'
        pair = []
        src_ab = reuse.get(st['n'], {})
        for ab in ('a', 'b'):
            name = '%s_%02d_%s_%s' % (prefix, st['n'], st['key'], ab); verified = None; how = ''
            if st['key'] in CARVE:
                cv = CARVE[st['key']]; s0 = dict(cv[ab], model_min=cv['model_min']); how = 'מצלמה קבועה (CARVE, לילה יח)'
            elif ab in src_ab:
                s0 = dict(src_ab[ab]); how = 'מן האנימטיק T-266 (%s)' % s0['name']
            elif ab == 'a' and st.get('shot') in base:
                s0 = dict(base[st['shot']]); how = 'מצלמת התחנה %s (avoda_path)' % st['shot']
            else:
                a0 = pair[0][0]
                cam, verified, how = geo.b_camera(a0, st['zone'], figures=p.get('figure') != 'none')
                if cam is None:
                    notes.append('תחנה %d: %s – b = a' % (st['n'], how)); s0 = dict(a0); verified = None; how = 'b = a (' + how + ')'
                else:
                    s0 = dict(a0, loc=[round(v, 2) for v in cam], lens=a0.get('lens', 30) if p.get('figure') != 'none' else min(int(a0.get('lens', 30)) + 4, 40))
            s0 = {k: v for k, v in s0.items() if k in RENDER_FIELDS}
            s0['name'] = name
            if interior:
                s0.setdefault('frame', 10801); s0.setdefault('exposure', -2.0); s0.pop('scene_time', None)
            else:
                s0.pop('frame', None); s0.pop('exposure', None); s0['scene_time'] = stime
            pair.append((s0, verified, how))
        f0, f1 = st['film_start'], st['film_end']; mid = round((f0 + f1) / 2, 2)
        if st['key'] in CARVE: carve = CARVE[st['key']]['secs']
        entry = st.get('entry') or p.get('entry')   # T-416: ברקאי – entry מ-avoda_path כשאין בציר הזמן (tamid_continuity E3)
        etitle = None
        if entry and os.path.exists(os.path.join(ROOT, 'entries', entry + '.json')):
            etitle = load(os.path.join(ROOT, 'entries', entry + '.json')).get('title')
        for (s0, verified, how), (t0, t1) in zip(pair, [(f0, mid), (mid, f1)]):
            shots.append(s0)
            said, pnote = spoken(st['what'])
            row = dict(shot=s0['name'], station_n=st['n'], station_key=st['key'], title=st['title'], phase=st['phase'],
                       start=round(t0, 2), end=round(t1, 2), dur=round(t1 - t0, 2), minute=[st['start_min'], st['end_min']],
                       scene_time=s0.get('scene_time', 'interior'), lens=s0.get('lens'), origin=how,
                       card=dict(title='%d. %s' % (st['n'], st['title']), refs=short_srcs(st['src'], key=st['key']),
                                 line=clip_words(CARVE[st['key']]['line'] if st['key'] in CARVE else said), entry=entry, entry_title=etitle,
                                 lashon=lashon_of(st['src'], 'תיאור במילים שלנו')),
                       narration_draft=said, figure=p.get('figure'))
            if st['key'] in CARD_REFS_NOTE: row['card']['refs_note'] = CARD_REFS_NOTE[st['key']]
            if pnote: row['production_note'] = pnote
            if verified is not None: row['verified'] = verified
            if pending and s0['name'].endswith('_a'):
                for ov in pending:
                    # T-231: כתובית בלי דימוי נשארת על המסך כאורך הקריינות שלה (data/narration_tamid_v1.json, 2.3 מילים לשנייה),
                    # ולא פחות מ-3 ש' לחלקה; כל הכתוביות יחד – עד 90% מזמן התחנה שמתחתיה.
                    base_d = min(3.0, 0.45 * (f1 - f0)) / len(pending)
                    talk = NARR_SECS.get(ov['station_key'], 0.0)
                    ov.update(over_shot=s0['name'], at=row['start'], dur=round(min(max(base_d, talk + 0.3), 0.9 * (f1 - f0) / len(pending)), 2))
                for i, ov in enumerate(pending): ov['at'] = round(row['start'] + i * ov['dur'], 2)
                pending = []
            rows.append(row)
        if st['key'] == 'shir':
            t = f1
            for x in SHIR_EXTRA:
                s0 = dict(x['cam'], name='%s_%02d_%s_%s' % (prefix, st['n'], st['key'], x['ab']), scene_time=stime)
                shots.append(s0)
                rows.append(dict(rows[-1], shot=s0['name'], start=round(t, 2), end=round(t + x['secs'], 2), dur=x['secs'], lens=s0['lens'],
                                 scene_time=stime, origin='T-403/T-405: העם בעזרת ישראל (v51)', narration_draft=x['line'],
                                 card=dict(rows[-1]['card'], refs=list(x['refs']), line=x['line'])))
                rows[-1].pop('verified', None); rows[-1].pop('production_note', None)
                t += x['secs']
    extra = round(sum(x['secs'] for x in SHIR_EXTRA), 2) if any(r['station_key'] == 'shir' for r in rows) else 0.0
    return shots, dict(rows=rows, overlays=overlays, notes=notes, extra_seconds=extra)


def last_cue_end(path=SOUND_CUES):
    """סוף הרמז האחרון במפת הקול, כולל ההשתחוויה שאחרי כל תקיעת פרק (temp_track T9: 1.2 ש' מסוף התקיעה); None אם אין מפה."""
    try:
        cues = load(path)['cues']
    except Exception:
        return None
    ends = [float(c['t1']) for c in cues if c.get('t1') is not None]
    ends += [float(c['t1']) + 1.2 for c in cues if str(c.get('id', '')).startswith('S26_tekiot_prakim')]
    return max(ends) if ends else None


# ---------------------------------------------------------------- פלטים
def vtt(plan, path):
    def ts(x): return '%02d:%02d:%06.3f' % (x // 3600, (x % 3600) // 60, x % 60)
    out = ['WEBVTT', '', 'NOTE תמיד של שחר – כרטיסי מקור (tools/tamid_film_plan.py). %s.' % plan_lashon(plan), '']
    # כרטיס התחנה על כל זמן התחנה (a+b); אם יש כתובית לתחנה שאין לה דימוי – היא קודמת, והכרטיס מתחיל אחריה
    ev = []
    for r in plan['rows']:
        if not r['shot'].endswith('_a'): continue
        end = max(x['end'] for x in plan['rows'] if x['station_n'] == r['station_n'])
        ovs = [o for o in plan['overlays'] if o.get('over_shot') == r['shot']]
        t0 = max([r['start']] + [o['at'] + o['dur'] for o in ovs])
        ev += [(o['at'], o['at'] + o['dur'], '%s\n%s' % (o['text'], ' · '.join(o['refs']))) for o in ovs]
        ev.append((t0, end, '%s\n%s' % (r['card']['title'], ' · '.join(r['card']['refs']))))
    for i, (a, b, t) in enumerate(sorted(ev), 1): out += [str(i), '%s --> %s' % (ts(a), ts(b)), t, '']
    open(path, 'w', encoding='utf-8').write('\n'.join(out))


def html_report(plan, checks, film_seconds, path):
    E = html.escape
    col = {'night': '#2b3350', 'dawn': '#b5764a', 'morning': '#d9b866', 'interior': '#8a6a2a'}
    bar = ''.join('<div class="seg" style="width:%.3f%%;background:%s" title="%s · %s – %s ש\'"></div>' % (
        100 * r['dur'] / film_seconds, col.get(r['scene_time'], '#999'), E(r['shot']), r['start'], r['end']) for r in plan['rows'])
    ovs = {o.get('over_shot'): o for o in plan['overlays']}
    trs = []
    for r in plan['rows']:
        c = r['card']; ov = ovs.get(r['shot'])
        ent = ('<a href="https://github.com/leokmy/temple-render/blob/main/entries/%s.json">%s</a>' % (E(c['entry']), E(c['entry_title'] or c['entry']))) if c['entry'] else '—'
        ovh = ('<div class="ov">כתובית: %s <small>(%s)</small></div>' % (E(ov['text']), E(' · '.join(ov['refs'])))) if ov else ''
        ver = {True: '✓ נבדק במודל', False: '⚠ לא נבדק'}.get(r.get('verified'), '')
        trs.append('<tr><td class="num">%.2f–%.2f</td><td><b>%s</b><br><small>%s</small></td><td><span class="chip" style="background:%s">%s</span></td>'
                   '<td><code>%s</code><br><small>%s %s</small></td><td>%s<br><small>%s</small>%s</td><td>%s</td></tr>' % (
                       r['start'], r['end'], E(c['title']), E(r['phase']), col.get(r['scene_time'], '#999'), E(r['scene_time']),
                       E(r['shot']), E(r['origin']), ver, E(c['line']), E(' · '.join(c['refs'])), ovh, ent))
    ck = ''.join('<li class="%s"><b>%s</b> %s – %s <small>%s</small></li>' % (c['status'], c['status'], E(c['name']), E(str(c.get('detail', ''))), E(c.get('source') or ''))
                 for c in checks)
    doc = '''<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>תמיד של שחר – תסריט צילום</title><style>
:root{--bg:#f6f0e2;--ink:#34281c;--line:#d6c9ad;--card:#fffaf0}
@media (prefers-color-scheme:dark){:root{--bg:#1d1913;--ink:#eadfc8;--line:#4a3f30;--card:#2a241b}}
body{background:var(--bg);color:var(--ink);font-family:"BA Vilna","Noto Sans Hebrew","David",sans-serif;margin:0;padding:16px;line-height:1.5}
h1{letter-spacing:.2em;font-weight:600;margin:.2em 0}.sub{opacity:.8}
.bar{display:flex;height:22px;border-radius:4px;overflow:hidden;margin:12px 0;direction:ltr}.seg{border-left:1px solid #0003}
table{border-collapse:collapse;width:100%;background:var(--card);font-size:14px}td,th{border-bottom:1px solid var(--line);padding:6px;vertical-align:top;text-align:right}
.num{font-variant-numeric:tabular-nums;white-space:nowrap}.chip{color:#fff;border-radius:10px;padding:1px 8px;font-size:12px}
.ov{margin-top:4px;padding:3px 6px;border-right:3px solid #b5764a;background:#b5764a22}
li.FAIL{color:#b02a1e}li.WARN{color:#b0751a}ul{padding-right:18px}.wrap{overflow-x:auto}small{opacity:.8}
</style></head><body>
<h1>תמיד של שחר – מקריאת הגבר לשיר</h1>
<div class="sub">תסריט צילום · @N@ שוטים · @SEC@ שניות · מודל @VER@ · סדר: תמיד א–ז, אביי (יומא לג,א), רמב"ם תמידין ומוספין ו · @LASHON@; התיאורים במילים שלנו · הזריקה – כתובית בלבד</div>
<div class="bar">@BAR@</div>
<div class="sub">לילה (באבוקות) · שחר · בוקר · פנים ההיכל</div>
<h2>בדיקות</h2><ul>@CK@</ul>
<h2>השוטים</h2><div class="wrap"><table><tr><th>שניות</th><th>תחנה</th><th>שעה</th><th>שוט</th><th>כרטיס מקור</th><th>ערך</th></tr>@TR@</table></div>
</body></html>'''
    for k, v in (('@N@', str(len(plan['rows']))), ('@LASHON@', E(plan_lashon(plan))), ('@SEC@', '%.0f' % film_seconds), ('@VER@', E(model_version())), ('@BAR@', bar), ('@CK@', ck), ('@TR@', ''.join(trs))):
        doc = doc.replace(k, v)
    open(path, 'w', encoding='utf-8').write(doc)


def usage():
    """T-595 (סוכן א, לילה כט): ‎-h / ‎--help / הרצה בלי פרמטרים – מדפיס את ההסבר ויוצא, בלי לבנות ובלי לכתוב קובץ
    (קודם לכן ‎-h בנה מחדש את התכנית ודרס את shots/tamid_film_v1.json ואת data/tamid_film_plan.json)."""
    with open(os.path.abspath(__file__), encoding='utf-8') as f:
        lines = f.read().split('\n')
    print('\n'.join(l[2:] if l.startswith('# ') else l.lstrip('#') for l in lines[1:40] if l.startswith('#')))
    print('\nלבנייה מחדש (כותב shots/tamid_film_v1.json ו-data/tamid_film_plan.json): ‎--blend <model> או ‎--rebuild.')


def main(argv):
    if not argv or any(a in ('-h', '--help', 'help') for a in argv):
        usage(); return 0
    out = argv_get(argv, '--out', os.path.join(ROOT, 'work', 'tamid_film'))
    os.makedirs(out, exist_ok=True)
    # T-416: --timeline מקבל גם שעון אנימטיק (data/animatic_t407_timeline.json – תחנות בלי start_min): אז ציר הזמן של העבודה
    # נשאר data/avoda_timeline.json, והתכנית מתוזמנת מחדש על שעון האנימטיק והקול. אפשר גם --clock <קובץ> במפורש.
    TL = load(argv_get(argv, '--timeline', os.path.join(ROOT, 'data', 'avoda_timeline.json')))
    CLOCK, clock_rel = None, argv_get(argv, '--clock', None)
    if TL.get('stations') and 'start_min' not in TL['stations'][0]:
        CLOCK, clock_rel = TL, argv_get(argv, '--timeline'); TL = load(os.path.join(ROOT, 'data', 'avoda_timeline.json'))
    elif clock_rel:
        CLOCK = load(clock_rel)
    PATH = load(argv_get(argv, '--path', os.path.join(ROOT, 'data', 'avoda_path.json')))
    stations = [dict(s, abaye=p.get('abaye')) for s, p in zip(TL['stations'], PATH['stations'])]
    C = Checks('tamid_film_plan')
    if CLOCK and '--rebuild' not in argv:
        return retime_in_place(argv, CLOCK, clock_rel, PATH, C)
    if '--check' in argv:
        for f in argv_get(argv, '--check').split(','):
            check_order(load(f), stations, C, os.path.basename(f))
        [c.update(detail=c.get('detail') or '—') for c in C.items]; C.printout(); print(C.summary())
        return 1 if any(c['status'] == 'FAIL' for c in C.items) else 0
    BASE = load(argv_get(argv, '--base-shots', os.path.join(ROOT, 'shots', 'avoda_path.json')))
    REUSE = load(argv_get(argv, '--reuse', os.path.join(ROOT, 'shots', 't266_tamid_animatic_v38.json')))
    predawn = argv_get(argv, '--predawn', 'night')
    geo = Geo(argv_get(argv, '--blend'))
    shots, plan = build(TL, PATH, BASE, REUSE, geo, predawn)
    check_order(shots, stations, C, plan=plan)
    FS = apply_hold(plan, TL['film_seconds'] + plan.get('extra_seconds', 0.0))
    if CLOCK:
        FS, moved, missing = retime_to_clock(plan, CLOCK)
        C.flag('K1', 'שעון אחד: התכנית על שעון האנימטיק והקול (%s)' % os.path.relpath(os.path.abspath(clock_rel), ROOT), not missing,
               '%d שורות תוזמנו מחדש; אורך %.2f ש\'' % (moved, FS) + ('' if not missing else '; בלי שעון: ' + ', '.join(missing)),
               None, 'T-416; יומא לג,א (הסדר)')
        plan['clock'] = os.path.relpath(os.path.abspath(clock_rel), ROOT)
    lamps_states(plan, shots)
    check_plan(plan, shots, FS, C)
    check_lamps(plan, C)
    [c.update(detail=c.get('detail') or '—') for c in C.items]; C.printout(); print(C.summary())
    sp = argv_get(argv, '--out-shots', os.path.join(ROOT, 'shots', 'tamid_film_v1.json'))
    pp = argv_get(argv, '--out-plan', os.path.join(ROOT, 'data', 'tamid_film_plan.json'))
    with open(sp, 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(s, ensure_ascii=False) for s in shots) + '\n]\n')
    doc = dict(tool='tamid_film_plan', model=model_version(), title='תמיד של שחר – מקריאת הגבר לשיר: תסריט צילום',
               film_seconds=FS, film_seconds_timeline=TL['film_seconds'], predawn=predawn, shots_file=os.path.relpath(sp, ROOT),
               order_source='תמיד א–ז; יומא לג,א (אביי); רמב"ם תמידין ומוספין ו', lashon=plan_lashon(plan) + '; כרטיסים במילים שלנו',
               no_blood='הזריקה – כתובית בלבד, בלי מצלמה ובלי זמן מסך משלה (החלטת מיכאל)', model_checked=geo.M is not None,
               **plan, summary=C.summary(), checks=C.items)
    json.dump(doc, open(pp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    html_report(plan, C.items, FS, os.path.join(out, 'plan.html'))
    vtt(plan, os.path.join(out, 'cards.vtt'))
    print('->', sp, pp, os.path.join(out, 'plan.html'), os.path.join(out, 'cards.vtt'))
    return 1 if any(c['status'] == 'FAIL' for c in C.items) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
