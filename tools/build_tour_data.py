# נתונים לסיור בדפדפן (סוכן ב, 8.12.2026 – גרסה 30 של הסיור; T-230, T-220, T-284).
# שימוש:  python3 tools/build_tour_data.py <info.json של הסיור> <תיקיית פלט> [--html index.html של הסיור]
#   --html: מחליף בדף את גושי <script type="application/json" id=...> המוטמעים (avodaPath, avodaTime, narrationTamid, filmChapters,
#           payisRoles, routeTrack, entriesFallback מ-entries/bundle.json, measuresFallback מ-data/measures.json) – גרסה 32.
# כותב:
#   avoda_path.json  – 26 תחנות "סדר העבודה" מ-data/avoda_path.json (מודל v38+), עם המצלמה של כל תחנה מ-shots/avoda_path.json
#   avoda_time.json  – ציר הזמן מ-data/avoda_timeline.json (דקות מעלות השחר; העוגנים עם מקור). הזריקה – טקסט בלבד.
#   figure_census.json – "מפקד הדמויות" (גרסה 33, T-344; tools/tour_census.py) – גוש figureCensus.
#   avoda_clock.json, sound_map.json – "שעון העבודה" ו"מה שומעים כאן" (גרסה 34, T-354, T-362; tools/tour_clock_sound.py).
#   info.json        – info.json של הסיור + מפתחות חדשים לעצמים של v39 (בית המוקד ולשכותיו, הפשפש, השערים, שש הלשכות).
# כל מספר בטקסטים כאן לקוח מ-data/measures.json או מסומן "מידת מודל" כפי שנרשם בסקריפט הבנייה של המודל.
import json, sys, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = sys.argv[sys.argv.index('--html') + 1] if '--html' in sys.argv else None
# גרסה 37: --bundle <קובץ> – bundle של הערכים שנבנה ב-tools/build_entries_bundle.py --out (בלי לגעת ב-entries/bundle.json); ברירת מחדל entries/bundle.json
BUNDLE = sys.argv[sys.argv.index('--bundle') + 1] if '--bundle' in sys.argv else 'entries/bundle.json'
info_in, out = [a for i, a in enumerate(sys.argv[1:], 1) if a not in ('--html', '--bundle') and sys.argv[i - 1] not in ('--html', '--bundle')][:2]
os.makedirs(out, exist_ok=True)
J = lambda p: json.load(open(os.path.join(R, p)))

ap = J('data/avoda_path.json'); shots = {s['name']: s for s in J('shots/avoda_path.json')}
# גרסה 34 (לילה טו): הערך של התחנה בסיור – ערך ייעודי כשיש כזה ב-entries/ (בזיכרון בלבד; data/avoda_path.json לא משתנה),
# ו-more – ערכים נוספים לתחנה (כפתורים בלוח). ערך שאינו ב-entries/bundle.json – מדולג (למשל magrefa עד שייכתב).
_B = J(BUNDLE); _BIDS = set(_B['entries']) if isinstance(_B.get('entries'), dict) else {e['id'] for e in _B.get('entries', [])}
# גרסה 37 (לילה יט): ברקאי ולשכת הטלאים – הערכים הייעודיים שכבר ב-data/avoda_path.json (barkai, lishkat_hatlaim); zman_hatamid ו-tamid_shel_shachar – ל-more.
TOUR_ENTRY = {'shechita': 'shechitat_hatamid', 'shaar_heichal': 'shaar_haheichal', 'magrefa': 'magrefa',
              'nesachim': 'nisuch_hayayin'}
TOUR_MORE = {'kiyor1': ['kiyor', 'ben_katin'], 'trumat_hadeshen': ['esh_hamaaracha', 'kriat_hagever'], 'maarachot': ['esh_hamaaracha'],
             'barkai': ['zman_hatamid', 'tamid_shel_shachar'], 'tlaim': ['tamid_shel_shachar'], 'kitot': ['beit_hamoked'], 'shaar_heichal': ['heichal'], 'shechita': ['beit_hamitbechayim', 'tamid_shel_shachar'],
             'evarim_kevesh': ['kevesh', 'shechitat_hatamid'], 'machta': ['mizbeach'], 'magrefa': ['ulam'],
             'evarim_mizbeach': ['minchat_chavitin', 'kevesh'], 'nesachim': ['ben_arza', 'mizbeach', 'minchat_chavitin'], 'shir': ['shir_shel_yom', 'ben_arza', 'duchan'],
             'birkat_kohanim': ['duchan'], 'ketoret': ['mizbach_hazahav'], 'hatava5': ['hatavat_hanerot'], 'hatava2': ['hatavat_hanerot']}
# גרסה 35 (לילה טז): שתי חצוצרות הכסף (chatzotzrot) בתחנות שיש בהן תקיעה – פתיחת השערים (ברקאי), הנסכים והשיר;
# "מיריחו היו שומעין" (kolot_yericho) – לא כאן: כפתור ליד כל קול המסומן jericho ב"מה שומעים כאן" (בדף). רק כשהערך קיים ב-bundle.
for _k, _ids in {'barkai': ['chatzotzrot'], 'nesachim': ['chatzotzrot'], 'shir': ['chatzotzrot']}.items():
    TOUR_MORE[_k] = TOUR_MORE.get(_k, []) + _ids
for _s in ap['stations']:
    _e = TOUR_ENTRY.get(_s['key'])
    if _e in _BIDS: _s['entry'] = _e
    _m = [x for x in TOUR_MORE.get(_s['key'], []) if x in _BIDS and x != _s.get('entry')]
    if _m: _s['more'] = list(dict.fromkeys(_m))
tl = J('data/avoda_timeline.json')
# גרסה 37: מצלמה לתחנה ששוטה אינו ב-shots/avoda_path.json (3 הכתות – TF_03_kitot_a, 9 ברקאי – TF_09_barkai_a) – מכל קובץ שוטים במאגר
import glob as _glob
for _p in sorted(_glob.glob(os.path.join(R, 'shots', '*.json'))):
    try: _d = json.load(open(_p))
    except Exception: continue
    for _s in (_d if isinstance(_d, list) else _d.get('shots', []) if isinstance(_d, dict) else []):
        if isinstance(_s, dict) and 'loc' in _s and 'target' in _s and _s.get('name'): shots.setdefault(_s['name'], _s)
# ברקאי: השוט b (אל הצופה שעל החומה המזרחית, T-400) – a מביט אל האופק ומסתיר את הצופה בסיור
TOUR_SHOT = {'barkai': 'TF_09_barkai_b'}
ENTRY_FALLBACK = {'moked': 'beit_hamoked', 'tlaim': 'beit_hamoked'}
# גרסה 38 (לילה כא, T-449): תג "מחלוקת" בתחנת הטבת חמש הנרות – שני הסדרים בשורה אחת, "בהרחבה" לערך hatavat_hanerot,
# וקישור לדף "סדר העבודה – אביי והרמב"ם" (T-450, tools/rambam_order.py). ההכרעה: data/decision_lamps_order.md (במחלוקת – הרמב"ם).
RAMBAM_ORDER_URL = 'https://claude.ai/artifact/QBgPAUewEz4R1ycoXqjCJx'
_HN = 'hatavat_hanerot' if 'hatavat_hanerot' in _BIDS else ('hatavat_haneirot' if 'hatavat_haneirot' in _BIDS else None)
TOUR_DISP = {'hatava5': {k: v for k, v in dict(
    tag='מחלוקת', q='מתי מטיבים את חמש הנרות?',
    views=[dict(who='רמב"ם (במודל)', view='אחרי הזריקה', ref='רמב"ם תמידין ומוספין ו,ג', model=True),
           dict(who='אביי אליבא דאבא שאול', view='לפני דם התמיד', ref='יומא לג,א; יומא יד,ב')],
    why='במחלוקת – הרמב"ם (כחכמים); סדר אביי – דעה אחרת, בערך ובדף ההשוואה.', entry=_HN, page=RAMBAM_ORDER_URL,
    page_title='סדר העבודה – אביי והרמב"ם').items() if v is not None}}
st = []
for s in ap['stations']:
    sh = shots.get(TOUR_SHOT.get(s['key']) or s.get('shot') or '')
    st.append({k: v for k, v in dict(
        n=s['n'], key=s['key'], title=s['title'], phase=s.get('phase'), what=s.get('what'), src=s.get('src'),
        entry=s.get('entry') or ENTRY_FALLBACK.get(s['key']), note=s.get('note'), more=s.get('more'), show=s.get('show'), text_only=s.get('text_only'),
        lr=s.get('lashon_refs'),  # גרסה 37 (T-424): מראי המקום שלשונם טרם אומתה (tools/lashon_refs.py); [] – "לשון המקורות אומתה"
        disp=TOUR_DISP.get(s['key']),  # גרסה 38 (T-449): תג "מחלוקת" בכרטיס התחנה
        pos=s.get('pos'), cam=({'loc': sh['loc'], 'target': sh['target']} if sh else None)).items() if v is not None})
json.dump(dict(title=ap['title'], model=ap['model'], lashon=ap['lashon'], order_source=ap['order_source'], stations=st),
          open(os.path.join(out, 'avoda_path.json'), 'w'), ensure_ascii=False, separators=(',', ':'))

assert [s['key'] for s in tl['stations']] == [s['key'] for s in st], 'timeline and path differ'
# גרסה 37 ("שעון אחד"): חלון הסרט של כל תחנה – מן התכנית data/tamid_film_plan.json (שורות a/b), כך שגם 3 ו-9 (שבציר הזמן אורכן 0) מקבלות חלון;
# תחנה שאינה בתכנית – לפי ציר הזמן.
FP = {}
for _r in J('data/tamid_film_plan.json')['rows']:
    _n = _r.get('station_n')
    if _n is None: continue
    a0, b0 = FP.get(_n, (_r['start'], _r['end'])); FP[_n] = (round(min(a0, _r['start']), 2), round(max(b0, _r['end']), 2))
anchors = []
for a in tl['anchors']:
    q = (a.get('lashon_src') or [{}])[0]
    anchors.append({k: v for k, v in dict(key=a['key'], title=a['title'], note=a.get('note'), src=a.get('src'), minute=a.get('minute'),
                    quote=q.get('quote'), qref=q.get('ref'), url=q.get('url')).items() if v is not None})
json.dump(dict(title=tl['title'], units=tl['units'], lashon=tl['lashon'], no_blood=tl['no_blood'], film_seconds=tl['film_seconds'],
               anchors=anchors,
               stations=[dict(n=s['n'], key=s['key'], a=s['start_min'], b=s['end_min'], fa=FP.get(s['n'], (s['film_start'], s['film_end']))[0], fb=FP.get(s['n'], (s['film_start'], s['film_end']))[1],
                              text_only=bool(s.get('text_only')), show=s.get('show', True), basis=s.get('basis', '')) for s in tl['stations']]),
          open(os.path.join(out, 'avoda_time.json'), 'w'), ensure_ascii=False, separators=(',', ':'))

M = {m['id']: m for m in J('data/measures.json')}
assert M['M005']['value_amot'] == 20 and M['M131']['value_amot'] == 10 and M['M001']['value_amot'] == 500 and M['M003']['value_amot'] == 10
info = json.load(open(info_in))
MOKED_SRC = 'מידות א,ו–ח; תמיד א,א'
NEW = {
 'moked': dict(t='בית המוקד', m='24 אמה ממזרח למערב · 9 בעזרה + כותל 5 + 9 בחיל · כיפה (מידות מודל, v38)',
   d='"בית המוקד כיפה, ובית גדול היה" – חציו בקודש וחציו בחול; הכותל הצפוני של העזרה עובר בתוכו. ארבע לשכות בפינותיו, שתיים בקודש ושתיים בחול. כאן לנים הכהנים ושומרים (תמיד א,א). רוחב, עומק, גובה ורדיוס הכיפה – מידות מודל בלי מקור.', s=MOKED_SRC),
 'moked_tlaim': dict(t='לשכת טלאי קרבן', m='פינה מערבית-דרומית של בית המוקד · בקודש',
   d='ממנה מוציאים את הטלה לתמיד (תמיד ג,ג). המידות – החלטת עיצוב; הלשכה מוצגת כגוש פינה.', s='מידות א,ו; תמיד ג,ג'),
 'moked_lechem': dict(t='לשכת עושי לחם הפנים', m='פינה דרומית-מזרחית של בית המוקד · בקודש', d='המידות – החלטת עיצוב.', s='מידות א,ו'),
 'moked_avanim': dict(t='לשכת אבני המזבח', m='פינה מזרחית-צפונית של בית המוקד · בחול',
   d='בה גנזו בני חשמונאי את אבני המזבח ששיקצום מלכי יוון. המידות – החלטת עיצוב.', s='מידות א,ו'),
 'moked_tevila': dict(t='הלשכה היורדת לבית הטבילה', m='פינה צפונית-מערבית של בית המוקד · בחול',
   d='ממנה יורדים במסיבה שתחת הבירה לבית הטבילה. המידות – החלטת עיצוב.', s='מידות א,ו; א,ט; תמיד א,א'),
 'pishpash': dict(t='הפשפש הקטן', m='2 × 4 אמות – הנחת מודל (המידה אינה מפורשת)',
   d='אחד משני פתחי בית המוקד, הפתוח לעזרה. ר\' יהודה: "פשפש קטן היה, שבו נכנסין לבלוש את העזרה". גובה 4 – מעט מעל כהן של 3.5 אמות; רוחב – חצי מן הפתח לחיל.', s='מידות א,ז'),
 'moked_door_chel': dict(t='פתח בית המוקד לחיל', m='4 × 8 אמות (מידת מודל)', d='הפתח השני של בית המוקד, הפתוח לחיל.', s='מידות א,ז'),
 'heichal_pishpash': dict(t='פשפשי השער הגדול', m='שני פשפשין – צפוני ודרומי (מידתם במודל – החלטת עיצוב)',
   d='שני פשפשין היו לשער הגדול, אחד בצפון ואחד בדרום. בצפוני נכנסים לתא ומן התא להיכל; בדרומי לא נכנס אדם מעולם ("השער הזה סגור יהיה, לא יפתח"). בפשפש הצפוני נכנס הממונה לפתוח את השער הגדול (תמיד ג,ז).', s='מידות ד,ב; תמיד ג,ז; יחזקאל מד,ב'),
 'dvir': dict(t='קודש הקודשים', m='20 × 20 אמה', d='בבית שני לא היה בו ארון; אבן השתייה במקומו.', s='מידות ד,ז; יומא ה,ב'),
 'maalot15': dict(t='חמש עשרה המעלות', m='הפרש גובה 7.5 אמות (15 × חצי אמה)', d='מעזרת נשים לעזרת ישראל, כנגד חמש עשרה שירי המעלות.', s='מידות ב,ה'),
 'har': dict(t='הר הבית', m='500 × 500 אמה', d='חמש מאות אמה על חמש מאות אמה.', s='מידות ב,א'),
 # גרסה 35: המידה לפי M003 (הרמב"ם – חומה בגובה 10; לרש"י – רוחב), כמו המודל מ-v48 – לא "רוחב" סתם.
 'chel': dict(t='החיל', m=f"{M['M003']['component']}: {M['M003']['value_amot']:g} אמות – {M['M003']['axis_or_kind']} · {M['M004']['component']}: {M['M004']['value_amot']:g} אמות – {M['M004']['axis_or_kind']}",
   d='לפנים מן הסורג. בערך "הסורג והחיל" – השיטות והמקורות.', s=f"{M['M003']['source']}; רמב\"ם בית הבחירה ה,ג"),
 # גרסה 35: בלי המשפט הישן "במודל: מעלות החיל והפרצות לא שורטטו" – מ-v48 יש במודל חומת חיל (M003) ומעלות (M004).
 'soreg': dict(t='הסורג', m=f"גובה {M['M002']['axis_or_kind'].split('(')[1].rstrip(')')} · {M['M003']['component']} {M['M003']['value_amot']:g} אמות לפנים ממנו",
   d='לפנים מחומת הר הבית סורג גבוה עשרה טפחים, ושלוש עשרה פרצות היו בו שפרצום מלכי יון, וגדרום וגזרו כנגדם שלוש עשרה השתחוויות. הפרצות לא שורטטו במודל.',
   s='מידות ב,ג; רמב"ם בית הבחירה ה,ג'),
}
GATES = {'g-50': 'שער הניצוץ', 'g-80': 'שער הקרבן', 'g-65': 'שער המים', 'g-90': 'שער הבכורות', 'g-165': 'שער הדלק'}
for k, n in GATES.items():
    side = 'בצפון' if k in ('g-50', 'g-80') else 'בדרום'
    NEW[k] = dict(t=n, m='גובה 20 · רוחב 10 אמות', d=f'משערי העזרה {side}. שבעה שערים בעזרה: שלושה בצפון, שלושה בדרום ואחד במזרח. סדר השערים בכל צד – הנחת מודל.', s='מידות א,ד–ה; ב,ג')
# גרסה 41 (לילה לא, T-633): הטבלא והמפתחות בבית המוקד (מודל v57) ושני הספלים (מודל v55). אין מידה במודל – "אמה על אמה" לשון המשנה בלבד.
for _k, _v in {
 'moked_maftechot': dict(t='מפתחות העזרה והטבלא של שיש', m='ברצפת בית המוקד · "אמה על אמה" – לשון המשנה, לא מידה במודל',
   d='"וטבלא של שיש וטבעת היתה קבועה בה, ושלשלת שהמפתחות היו תלויות בה" – בערב מגביהים את הטבלא ונוטלים את המפתחות, נועלים, ומחזירים; הכהן ישן על הטבלא.', s='מידות א,ט; תמיד א,א'),
 'sfalim': dict(t='שני הספלים והטבלא שתחת הקרן', m='על ראש המזבח, בקרן מערבית דרומית (מודל v55)', d='שני ספלים של כסף – של יין ושל מים – לניסוך; וטבלא של שיש ברצפה לירידה לשיתין.', s='סוכה ד,ט; מידות ג,ג'),
}.items():
    info[_k] = _v
for k, v in NEW.items():
    info.setdefault(k, v)
for k in ('chel', 'soreg'):  # גרסה 35: מחליפים את הנוסח הישן שב-info.json של הסיור
    info[k] = NEW[k]
# גרסה 31 (9.12, T-317): שש הלשכות לפי מודל v43 – הגזית, הגולה והעץ בצפון; המלח, הפרוה והמדיחין בדרום (רמב"ם בית הבחירה ה,יז;
# דפוס המשנה מידות ה,ג–ד – הפוך, כהערה). גוברים על info.json הקודם של הסיור (שבו העץ "בדרום" והפרוה "בצפון" – לפי v42).
RAMBAM_N = 'בצפון העזרה (לפי הרמב"ם בית הבחירה ה,יז וגירסת יומא יט.; בדפוס המשנה מידות – בדרום).'
RAMBAM_S = 'בדרום העזרה (לפי הרמב"ם בית הבחירה ה,יז וגירסת יומא יט.; בדפוס המשנה מידות – בצפון).'
info['parvah'] = dict(t='לשכת הפרוה', d=RAMBAM_S + ' שם היו מולחים עורות קדשים, ועל גגה בית טבילה לכהן גדול ביום הכיפורים.', s='מידות ה,ג; רמב"ם בית הבחירה ה,יז')
info['etz'] = dict(t='לשכת העץ – לשכת כהן גדול (לשכת פרהדרין)', d=RAMBAM_N + ' אחת משלוש הלשכות שבצפון. היא לשכת כהן גדול, היא לשכת פרהדרין (פירוש המשניות לרמב"ם מידות ה; T-774, data/decision_t758.md).', s='מידות ה,ד; רמב"ם בית הבחירה ה,יז; פירוש המשניות לרמב"ם מידות ה; יומא יט,א', entry='lishchot_haazara')

# ---- גרסה 31 (9.12, T-237): רצועת הקריינות – כל משפט של player/narration_tamid_v1.he.vtt עם ה-entry_id שלו
import re
def vtt_cues(path):
    cues, blk = [], open(path, encoding='utf-8').read().replace('\r', '').split('\n\n')
    sec = lambda x: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*x.split(':'))
    for b in blk:
        L = [l for l in b.strip().split('\n') if l.strip()]
        i = next((k for k, l in enumerate(L) if '-->' in l), None)
        if i is None: continue
        a, z = [sec(t.strip().split(' ')[0]) for t in L[i].split('-->')]
        cues.append(dict(id=L[i - 1].strip() if i else '', a=round(a, 2), b=round(z, 2), text=' '.join(L[i + 1:])))
    return cues
nt = J('data/narration_tamid_v1.json')
SENT = {(s['station'], s['sentence']): s for s in nt['stations'] + ([nt['barkai']] if isinstance(nt.get('barkai'), dict) else nt.get('barkai') or [])}
KEY2N = {s['key']: s['n'] for s in st}
narr = []
for c in vtt_cues(os.path.join(R, 'player/narration_tamid_v1.he.vtt')):
    m = re.match(r'n(\d+)-(\d+)$', c['id'])
    if c['id'].startswith('cap-'): continue  # גרסה 41: כתוביות קול (T-596, למשל cap-S02_gvini – הכרוז) אינן משפטי קריינות
    s = SENT.get((int(m.group(1)), int(m.group(2)))) if m else None
    assert s, ('cue without sentence', c['id'])
    if s['text'] != c['text']:  # גרסה 32: אזהרה במקום עצירה – הסיור מציג את נוסח ה-VTT (מה שנשמע); את הפער מתקן סוכן המקורות
        print('WARN vtt text differs from narration_tamid_v1', c['id'], '| vtt:', c['text'], '| json:', s['text'])
    narr.append(dict(c, station=s['station'], key=s.get('key'), entry=s.get('entry_id'), src=s.get('source'), cue=s.get('cue'),
                     url=next((q.get('url') for q in s.get('sources') or [] if q.get('url')), None)))
json.dump(dict(title='קריינות – תמיד של שחר', vtt='player/narration_tamid_v1.he.vtt', data='data/narration_tamid_v1.json',
               lashon='המשפטים בלשוננו, צמודים ללשון המקור (data/lashon_verified.json); הזריקה – ציון במילה אחת, בלי תיאור.', cues=narr),
          open(os.path.join(out, 'narration_tamid.json'), 'w'), ensure_ascii=False, separators=(',', ':'))

# ---- גרסה 31 (9.12, T-310): "פרקי הסרט" – 15 הסצנות של data/film_board_t108.json כקפיצות מצלמה, עם הקריינות הסופית
# (data/narration_film_final.json), המקורות וה-entry_ids. המצלמה של כל סצנה – שוט רינדור קיים (Blender: x מזרח, y צפון, z מעלה),
# נבחר לפי מודל v43 (הגזית בצפון – shots/trailer_v22.json); בתוך ההיכל – לא בקודש הקדשים.
SHOTS = {}
import glob
for p in sorted(glob.glob(os.path.join(R, 'shots', '*.json'))):
    try: d = json.load(open(p))
    except Exception: continue
    for s in (d if isinstance(d, list) else d.get('shots', []) if isinstance(d, dict) else []):
        if isinstance(s, dict) and 'loc' in s and 'target' in s: SHOTS.setdefault(s['name'], dict(loc=s['loc'], target=s['target'], file=os.path.relpath(p, R)))
SCENE_CAM = {'1': 'T266_V38_moked_from_chel_NW', '2': 'V43_S02_soreg_chel', '3': 'V34_ezrat_nashim_aerial', '5': 'V39_duchan_wide',
             '6': 'V39_altar_from_north', '6א': 'V39_K_kevesh', '7': 'V39_kiyor', '7א': 'V43_gazit_north_ext', '8': 'V39_ULAM_full_a',
             '9': 'V37_HV01_wide_all_three', '11': 'AP02_payis1', '11א': 'V39_HEICHAL_morning_menorah', '12': 'V39_FIRE_smoke_wide_east'}
MANUAL_CAM = {  # אין שוט רינדור ייעודי – מצלמה של הסיור (מידות לפי data/measures.json; המיקום – מן המודל)
    '4': dict(loc=[10.0, 45.0, 10.5], target=[-34.0, 45.0, 20.0], file='סיור – מעזרת הנשים (רצפה 6) אל המעלות ושער ניקנור'),
    '10': dict(loc=[-150.0, 45.0, 25.4], target=[-171.0, 45.0, 25.0], file='סיור – ההיכל מול הפרוכות (לא בקודש הקדשים)'),
}
fb, fn = J('data/film_board_t108.json'), J('data/narration_film_final.json')
NF = {s['scene']: s for s in fn['scenes']}
ENTRY_IDS = set(J(BUNDLE).get('entries', {}) if isinstance(J(BUNDLE).get('entries'), dict) else [e['id'] for e in J(BUNDLE).get('entries', [])])
chap = []
for sc in fb['scenes']:
    cam = MANUAL_CAM.get(sc['scene']) or SHOTS.get(SCENE_CAM.get(sc['scene'], ''))
    assert cam, ('no camera for scene', sc['scene'])
    sents = [dict(text=x['text'], src=x.get('source'), entry=x.get('entry_id')) for x in NF.get(sc['scene'], {}).get('sentences', [])]
    chap.append(dict(scene=sc['scene'], title=sc['title'], a=sc['start'], b=sc['end'], src=sc['sources'], entries=sc['entry_ids'],
                     coverage=sc.get('coverage'), cam=dict(loc=cam['loc'], target=cam['target']), cam_from=cam.get('file') or SCENE_CAM.get(sc['scene']),
                     shot=SCENE_CAM.get(sc['scene']), sentences=sents, avoda=(sc['scene'] == '11')))
missing = sorted({e for c in chap for e in c['entries'] + [s['entry'] for s in c['sentences'] if s['entry']]} - ENTRY_IDS)
json.dump(dict(title='פרקי הסרט', board='data/film_board_t108.json', narration='data/narration_film_final.json', total=fb['total_seconds'],
               note=fb['note'], scenes=chap), open(os.path.join(out, 'film_chapters.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('narration cues', len(narr), 'film scenes', len(chap), 'entries missing', missing)
json.dump(info, open(os.path.join(out, 'info.json'), 'w'), ensure_ascii=False, indent=1)
print('stations', len(st), 'anchors', len(anchors), 'info', len(info))

# ---- גרסה 32 (9.12, T-331): "מי עומד איפה" – שלושה עשר הכהנים של הפייס השני (tools/payis_roles.py → work/payis_roles/roles_tour.json).
# 12 סמנים; הזורק – בתקציר בלבד, בלי מקום ובלי סמן (החלטת מיכאל: אין דם). גובה כל סמן – מגובה התחנה ב-data/avoda_path.json
# (Blender z); הסיור מוריד אותו לרצפה/לכבש בקרן ray_cast. לשון – רק מ-data/lashon_verified.json (מה שאינו שם – לא מצוטט).
import subprocess
rp = os.path.join(R, 'work', 'payis_roles', 'roles_tour.json')
if not os.path.exists(rp):
    subprocess.run([sys.executable, '-I', os.path.join(R, 'tools', 'payis_roles.py')], check=True, stdout=subprocess.DEVNULL)
rt, pr, LV = json.load(open(rp)), J('data/payis_roles.json'), J('data/lashon_verified.json')['refs']
APOS = {s['key']: s for s in ap['stations']}
PICK = {('shochet', 'תמיד ד,א'): 'quote2', ('menorah', 'תמיד ג,ט'): 'quote3', ('dishun_pnimi', 'תמיד ג,ט'): 'quote'}
def refs_of(r):
    out_, tr = [], ''
    for x in [y.strip() for y in r.split(';') if y.strip()]:
        m = re.match(r'^(\D+?)\s+(\S+,\S+)$', x)
        if m: tr = m.group(1)
        out_.append(x if m else (tr + ' ' + x).strip())
    return out_
roles = []
for r in rt['roles']:
    st_ = APOS.get(r['station']) or {}
    lash = []
    for ref in refs_of(r['ref']):
        q = LV.get(ref)
        if not q: continue
        k = PICK.get((r['id'], ref), 'quote')
        if k == 'quote' and ref == 'תמיד ד,א': continue  # ד,א quote1 = עקידה – לא שייך לתפקיד
        lash.append(dict(ref=ref, quote=q.get(k) or q['quote'], url=q.get('url'), site=q.get('site')))
    pos3 = [r['pos'][0], r['pos'][1], (st_.get('pos') or [0, 0, 16.0])[2]] if r.get('pos') else None
    roles.append({k: v for k, v in dict(n=r['n'], id=r['id'], he=r['he'], what=r.get('what'), station=r['station'],
              station_title=st_.get('title'), station_entry=st_.get('entry'), pos=pos3, ref=r['ref'], lashon=lash,
              carrier=r.get('carrier'), text_only=r.get('text_only')).items() if v is not None})
marked = [r for r in roles if r.get('pos')]
zorek = [r for r in roles if r['id'] == 'zorek']
assert len(roles) == 13 and len(marked) == 12, ('payis roles', len(roles), len(marked))
assert zorek and not zorek[0].get('pos') and zorek[0].get('text_only'), 'zorek must be text only'
assert all(r['pos'][0] > -171 for r in marked), 'marker inside kodesh hakodashim'
json.dump(dict(title=pr['title'], model=rt.get('model'), count_source=pr['count_source'], rule=pr['rule'], carriers_note=pr['carriers_note'],
               entry='payis', src='תמיד ג,א; ד,ג', roles=roles),
          open(os.path.join(out, 'payis_roles.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('payis roles', len(roles), 'markers', len(marked))

# ---- גרסה 32 (9.12, T-301): מסלול הכהן במפה הקטנה – data/route_track_tamid.json (tools/route_minimap.py; זמנים בשניות הסרט,
# timing suggested = זמני רצועת הקריינות). לכל תחנה – הערך שלה מ-data/avoda_path.json; הזריקה – אינה ברשימה (text_only, בלי סמן).
tr_ = J('data/route_track_tamid.json')
R2 = lambda p: [round(p[0], 2), round(p[1], 2)]
rst = []
for s in tr_['stations']:
    a = APOS.get(s['key']) or {}
    rst.append({k: v for k, v in dict(n=s['n'], key=s['key'], title=s['title'], src=s.get('src'), pos=R2(s['pos']), a=s['start'], b=s['end'],
                w=s['walk_end'], marker=s.get('marker'), entry=a.get('entry') or ENTRY_FALLBACK.get(s['key']),
                legs=[dict(k=l['kind'], p=[R2(q) for q in l['pts']]) for l in s.get('legs', [])]).items() if v is not None})
assert not any(s['key'] == 'zrika' for s in rst), 'zrika must not be on the map'
json.dump(dict(title=tr_['title'], model=tr_['model'], timing=tr_['timing'], total=tr_['film_seconds'], units=tr_['units'], rules=tr_['rules'],
               stations=rst, text_only=[dict(n=t['n'], key=t['key'], title=t['title'], a=t['at'], d=t['dur'], refs=t.get('refs')) for t in tr_['text_only'] if t['key'] != 'zrika']),
          open(os.path.join(out, 'route_track.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('route stations', len(rst), 'total', tr_['film_seconds'])

# ---- גרסה 33 (9.12, לילה יג, T-344): "מפקד הדמויות" – כל הדמויות במודל (tools/figure_census.py → work/figure_census/report.json)
# עם התחנה בסדר העבודה, כיוון הפנים והמקור (data/figure_stations.json); כהנים ולויים בצבעים שונים; בלי סמן לזורק ולמזרק (אין דם).
# הבנייה והבדיקות – tools/tour_census.py (בדיקה: tools/test_tour_census.py). הדוח חסר → מריצים את המפקד (צריך את work/model.blend).
sys.path.insert(0, os.path.join(R, 'tools'))
import tour_census
cp = os.path.join(R, 'work', 'figure_census', 'report.json')
if not os.path.exists(cp):
    subprocess.run([sys.executable, '-I', os.path.join(R, 'tools', 'figure_census.py'), '--out', os.path.dirname(cp), '--no-png'], check=True, stdout=subprocess.DEVNULL)
fc_ = tour_census.build(json.load(open(cp)), J('data/figure_stations.json'), ap, ENTRY_IDS, model_index=_B.get('model_index'))
assert fc_['fails'] == 0, 'figure_census has FAIL – fix the model before publishing the layer'
assert not fc_['missing_entries'], ('census entries missing in entries/', fc_['missing_entries'])
json.dump(fc_, open(os.path.join(out, 'figure_census.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('figure census', fc_['counts'], 'groups', len(fc_['groups']))

# ---- גרסה 34 (9.12, לילה טו, T-354, T-362): "שעון העבודה" ו"מה שומעים כאן" – tools/tour_clock_sound.py
# (בדיקה: tools/test_tour_clock_sound.py). לכל תחנה: תג שעה (לילה, לאור המערכה / ברקאי / בוקר; "משוער – לא הלכה") ומקדם החושך
# לתאורת הסצנה, ורשימת הקולות עם מקור, "אומת"/"לא אומת" ו"נשמע עד יריחו" (תמיד ג,ח). שחיטה וזריקה – שקט בלבד (אין דם).
import tour_clock_sound
LVR = J('data/lashon_verified.json')['refs']
ck_ = tour_clock_sound.build_clock(tl, ap, LVR)
sm_ = tour_clock_sound.build_sound(J('data/sound_events.json'), J('data/sound_map_cues.json'), ap, LVR)
json.dump(ck_, open(os.path.join(out, 'avoda_clock.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(sm_, open(os.path.join(out, 'sound_map.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
# ---- גרסה 37 (לילה יט): העם בעזרת ישראל (tools/tour_am.py → data/tour_am_yisrael.json, מודל v51) – עומדים ומשתחווים; בסיור:
# כפתור "והשתחוו העם" בתחנת השיר (T-404; תמיד ז,ג) וערך hishtachavaya. בלי פנים (בלי עיניים), בגד צמר – לא בגדי כהונה.
amy = J('data/tour_am_yisrael.json')
assert all(-44.0 < f['pos'][0] < -33.0 for f in amy['figures'] if f['kind'] == 'am'), 'am outside ezrat yisrael'
amy['entry'] = 'hishtachavaya' if 'hishtachavaya' in _BIDS else None
json.dump(amy, open(os.path.join(out, 'am_yisrael.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('avoda clock', [x['phase'] for x in ck_['stations']].count('laila'), 'night stations; sound events', sm_['count'])

# ---- גרסה 38 (לילה כא, T-432): "מן הסרט" – תמונה ממוזערת אחת לתחנה מן השוט שלה (רק פריים שעבר visual_qa; רק רינדורים שלנו)
# וזמן התחנה בסרט (שעון t407). נבנה ב-tools/tour_film_thumbs.py → work/tour_film/film_thumbs.json; התמונות – film/NN.jpg בארטיפקט בלבד.
FT = os.path.join(R, 'work', 'tour_film', 'film_thumbs.json')
if os.path.exists(FT):
    ft_ = json.load(open(FT, encoding='utf-8'))
    _keys = {x['key'] for x in st}
    ft_['stations'] = [x for x in ft_['stations'] if x['key'] in _keys and x['key'] != 'zrika']
    assert not any(x['key'] == 'zrika' and x.get('img') for x in ft_['stations']), 'zrika must have no image'
    json.dump(ft_, open(os.path.join(out, 'film_thumbs.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print('film thumbs', sum(1 for x in ft_['stations'] if x.get('img')), '/', len(ft_['stations']))

if HTML:
    html = open(HTML, encoding='utf-8').read()
    BLK = {'avodaPath': 'avoda_path.json', 'avodaTime': 'avoda_time.json', 'narrationTamid': 'narration_tamid.json',
           'filmChapters': 'film_chapters.json', 'payisRoles': 'payis_roles.json', 'routeTrack': 'route_track.json', 'figureCensus': 'figure_census.json',
           'avodaClock': 'avoda_clock.json', 'soundMap': 'sound_map.json', 'amYisrael': 'am_yisrael.json'}
    if os.path.exists(os.path.join(out, 'film_thumbs.json')): BLK['filmThumbs'] = 'film_thumbs.json'  # גרסה 38
    def put(html, bid, txt):
        txt = txt.replace('</', '<\\/')
        pat = re.compile(r'(<script type="application/json" id="' + bid + r'">)(.*?)(</script>)', re.S)
        if pat.search(html): return pat.sub(lambda m: m.group(1) + txt + m.group(3), html, count=1), 'replaced'
        anchor = '<script type="importmap">'
        assert anchor in html, 'no importmap anchor'
        return html.replace(anchor, '<script type="application/json" id="' + bid + '">' + txt + '</script>\n' + anchor, 1), 'added'
    for bid, fn in BLK.items():
        html, how = put(html, bid, open(os.path.join(out, fn), encoding='utf-8').read()); print('html', bid, how)
    html, how = put(html, 'entriesFallback', json.dumps(J(BUNDLE), ensure_ascii=False, separators=(',', ':'))); print('html entriesFallback', how)
    html, how = put(html, 'measuresFallback', json.dumps(J('data/measures.json'), ensure_ascii=False, separators=(',', ':'))); print('html measuresFallback', how)
    open(HTML, 'w', encoding='utf-8').write(html)
