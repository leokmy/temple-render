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
 'parvah': dict(t='לשכת הפרוה', m='בצפון העזרה', d='שם היו מולחים עורות קדשים, ועל גגה בית טבילה לכהן גדול ביום הכיפורים.', s='מידות ה,ג; רמב"ם בית הבחירה ה,יז'),
 'etz': dict(t='לשכת העץ', m='בדרום העזרה', d='אחת משלוש הלשכות שבדרום.', s='מידות ה,ד; רמב"ם בית הבחירה ה,יז'),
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
json.dump(info, open(os.path.join(out, 'info.json'), 'w'), ensure_ascii=False, indent=1)
print('stations', len(st), 'anchors', len(anchors), 'info', len(info))
