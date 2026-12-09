# נתונים לסיור בדפדפן (סוכן ב, 8.12.2026 – גרסה 30 של הסיור; T-230, T-220, T-284).
# שימוש:  python3 tools/build_tour_data.py <info.json של הסיור> <תיקיית פלט>
# כותב:
#   avoda_path.json  – 26 תחנות "סדר העבודה" מ-data/avoda_path.json (מודל v38+), עם המצלמה של כל תחנה מ-shots/avoda_path.json
#   avoda_time.json  – ציר הזמן מ-data/avoda_timeline.json (דקות מעלות השחר; העוגנים עם מקור). הזריקה – טקסט בלבד.
#   info.json        – info.json של הסיור + מפתחות חדשים לעצמים של v39 (בית המוקד ולשכותיו, הפשפש, השערים, שש הלשכות).
# כל מספר בטקסטים כאן לקוח מ-data/measures.json או מסומן "מידת מודל" כפי שנרשם בסקריפט הבנייה של המודל.
import json, sys, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
info_in, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
J = lambda p: json.load(open(os.path.join(R, p)))

ap = J('data/avoda_path.json'); shots = {s['name']: s for s in J('shots/avoda_path.json')}
tl = J('data/avoda_timeline.json')
ENTRY_FALLBACK = {'moked': 'beit_hamoked', 'tlaim': 'beit_hamoked'}
st = []
for s in ap['stations']:
    sh = shots.get(s.get('shot') or '')
    st.append({k: v for k, v in dict(
        n=s['n'], key=s['key'], title=s['title'], phase=s.get('phase'), what=s.get('what'), src=s.get('src'),
        entry=s.get('entry') or ENTRY_FALLBACK.get(s['key']), note=s.get('note'), show=s.get('show'), text_only=s.get('text_only'),
        pos=s.get('pos'), cam=({'loc': sh['loc'], 'target': sh['target']} if sh else None)).items() if v is not None})
json.dump(dict(title=ap['title'], model=ap['model'], lashon=ap['lashon'], order_source=ap['order_source'], stations=st),
          open(os.path.join(out, 'avoda_path.json'), 'w'), ensure_ascii=False, separators=(',', ':'))

assert [s['key'] for s in tl['stations']] == [s['key'] for s in st], 'timeline and path differ'
anchors = []
for a in tl['anchors']:
    q = (a.get('lashon_src') or [{}])[0]
    anchors.append({k: v for k, v in dict(key=a['key'], title=a['title'], note=a.get('note'), src=a.get('src'), minute=a.get('minute'),
                    quote=q.get('quote'), qref=q.get('ref'), url=q.get('url')).items() if v is not None})
json.dump(dict(title=tl['title'], units=tl['units'], lashon=tl['lashon'], no_blood=tl['no_blood'], film_seconds=tl['film_seconds'],
               anchors=anchors,
               stations=[dict(n=s['n'], key=s['key'], a=s['start_min'], b=s['end_min'], fa=s['film_start'], fb=s['film_end'],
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
 'chel': dict(t='החיל', m='רוחב 10 אמות', d='לפנים מן הסורג – עשר אמות סביב לעזרות.', s='מידות ב,ג'),
}
GATES = {'g-50': 'שער הניצוץ', 'g-80': 'שער הקרבן', 'g-65': 'שער המים', 'g-90': 'שער הבכורות', 'g-165': 'שער הדלק'}
for k, n in GATES.items():
    side = 'בצפון' if k in ('g-50', 'g-80') else 'בדרום'
    NEW[k] = dict(t=n, m='גובה 20 · רוחב 10 אמות', d=f'משערי העזרה {side}. שבעה שערים בעזרה: שלושה בצפון, שלושה בדרום ואחד במזרח. סדר השערים בכל צד – הנחת מודל.', s='מידות א,ד–ה; ב,ג')
for k, v in NEW.items():
    info.setdefault(k, v)
# גרסה 31 (9.12, T-317): שש הלשכות לפי מודל v43 – הגזית, הגולה והעץ בצפון; המלח, הפרוה והמדיחין בדרום (רמב"ם בית הבחירה ה,יז;
# דפוס המשנה מידות ה,ג–ד – הפוך, כהערה). גוברים על info.json הקודם של הסיור (שבו העץ "בדרום" והפרוה "בצפון" – לפי v42).
RAMBAM_N = 'בצפון העזרה (לפי הרמב"ם בית הבחירה ה,יז וגירסת יומא יט.; בדפוס המשנה מידות – בדרום).'
RAMBAM_S = 'בדרום העזרה (לפי הרמב"ם בית הבחירה ה,יז וגירסת יומא יט.; בדפוס המשנה מידות – בצפון).'
info['parvah'] = dict(t='לשכת הפרוה', d=RAMBAM_S + ' שם היו מולחים עורות קדשים, ועל גגה בית טבילה לכהן גדול ביום הכיפורים.', s='מידות ה,ג; רמב"ם בית הבחירה ה,יז')
info['etz'] = dict(t='לשכת העץ', d=RAMBAM_N + ' אחת משלוש הלשכות שבצפון.', s='מידות ה,ד; רמב"ם בית הבחירה ה,יז')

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
    s = SENT.get((int(m.group(1)), int(m.group(2)))) if m else None
    assert s, ('cue without sentence', c['id'])
    assert s['text'] == c['text'], ('vtt text differs from narration_tamid_v1', c['id'])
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
ENTRY_IDS = set(J('entries/bundle.json').get('entries', {}) if isinstance(J('entries/bundle.json').get('entries'), dict) else [e['id'] for e in J('entries/bundle.json').get('entries', [])])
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
