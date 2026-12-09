# -*- coding: utf-8 -*-
"""T-198 (אישור מיכאל 9.12): הורדת לשון המקורות (עברית) מספריא לאימות ציטוטים – רץ בחוות (GitHub Actions), כי ספריא חסומה מן המכולה.
פלט: data/texts/<ספר>.json = {"chapters": {"1": [...]}} (מקרא/משנה/רמב"ם) או {"dafs": {"2a": [...]}} (גמרא); versions = שם הגרסה והרישיון."""
import json, os, re, sys, time, urllib.request, urllib.parse
BOOKS = ['Mishnah_Middot', 'Mishnah_Tamid', 'Mishnah_Yoma', 'Mishnah_Zevachim', 'Mishnah_Menachot', 'Mishnah_Arakhin',
         'Mishnah_Sukkah', 'Mishnah_Shekalim', 'Pirkei_Avot', 'Mishnah_Kelim', 'Mishnah_Megillah',
         'Mishneh_Torah,_The_Chosen_Temple', 'Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein',
         'Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings', 'Mishneh_Torah,_Service_on_the_Day_of_Atonement',
         'Exodus', 'Leviticus', 'Numbers', 'Psalms', 'II_Chronicles',
         # T-198 (סוכן ג, לילה כא): ספרים שמצוטטים בערכים ולא היו ברשימה
         'Deuteronomy', 'I_Kings', 'Ezekiel', 'I_Chronicles', 'Mishnah_Berakhot', 'Mishnah_Pesachim', 'Mishnah_Sotah',
         'Mishnah_Eduyot', 'Mishnah_Rosh_Hashanah', 'Mishneh_Torah,_Entering_the_Sanctuary', 'Mishneh_Torah,_Sacrificial_Procedure',
         # סוכן ג, לילה כב: ספרים שמצוטטים בערכים ועדיין "אין טקסט"
         'Isaiah', 'I_Samuel', 'Job', 'Lamentations',
         # T-481 (סוכן ג, לילה כג): הלכות תפילה ונשיאת כפיים (פרק יד – ברכת כהנים במקדש) והלכות פסולי המוקדשין
         'Mishneh_Torah,_Prayer_and_the_Priestly_Blessing', 'Mishneh_Torah,_Disqualified_Offerings']
# T-481: שם הקובץ במאגר ← שמות אפשריים בספריא (השם "Entering the Sanctuary" אינו קיים בספריא, ולכן יצא קובץ ריק)
ALIAS = {'Mishneh_Torah,_Entering_the_Sanctuary': ['Mishneh_Torah,_Admission_into_the_Sanctuary', 'Mishneh_Torah,_Entering_the_Sanctuary',
                                                   'Mishneh_Torah,_Entrance_into_the_Sanctuary'],
         'Mishneh_Torah,_Prayer_and_the_Priestly_Blessing': ['Mishneh_Torah,_Prayer_and_the_Priestly_Blessing', 'Mishneh_Torah,_Prayer_and_Priestly_Blessing'],
         'Mishneh_Torah,_Disqualified_Offerings': ['Mishneh_Torah,_Sacrifices_Rendered_Unfit', 'Mishneh_Torah,_Disqualified_Offerings',
                                                   'Mishneh_Torah,_Offerings_Rendered_Unfit']}
TALMUD = ['Yoma', 'Tamid', 'Zevachim', 'Menachot', 'Arakhin', 'Sukkah', 'Megillah', 'Berakhot', 'Rosh_Hashanah', 'Pesachim', 'Sotah', 'Taanit']
START = {'Tamid': 25, 'Meilah': 15}   # בבלי תמיד מתחיל בדף כה,ב (סבב לילה כא: בלי זה הקובץ ריק)
OUT = 'data/texts'; os.makedirs(OUT, exist_ok=True)
# לילה כא (סוכן ג): ברירת המחדל של ספריא למשנה היא "Kehati Mishna" – Copyright; המאגר ציבורי, ולכן רק נוסח פתוח:
OPEN_HE = ['Torat Emet 357', 'Mishnah, ed. Romm, Vilna 1913', 'Torat Emet 363', 'Miqra according to the Masorah']
def get(ref):
    j = get1(ref)
    if j and j.get('heLicense') == 'Copyright':
        for v in OPEN_HE:
            k = get1(ref, v)
            if k and k.get('he') and k.get('heLicense') != 'Copyright': return k
        print('אין נוסח פתוח', ref, file=sys.stderr); return None
    return j
def get1(ref, version=None):
    u = 'https://www.sefaria.org/api/texts/' + urllib.parse.quote(ref) + ('/he/' + urllib.parse.quote(version.replace(' ', '_')) if version else '') + '?lang=he&context=0&pad=0&commentary=0'
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'temple-render'}), timeout=60) as r:
                return json.load(r)
        except Exception as e:
            if k == 3: print('נכשל', ref, e, file=sys.stderr); return None
            time.sleep(3 * (k + 1))
def clean(s): return re.sub(r'<[^>]+>', '', s) if isinstance(s, str) else s
def ver(d, j):
    v = [j.get('heVersionTitle'), j.get('heLicense')]
    if v[0] and v not in d['versions']: d['versions'].append(v)
only = set(sys.argv[1:])
for b in BOOKS:
    if only and b not in only: continue
    for src in ALIAS.get(b, [b]):
        d = {'ref': src, 'chapters': {}, 'versions': []}; ch = 1
        while ch < 200:
            j = get(f'{src}.{ch}')
            if not j or not j.get('he'): break
            he = j['he'] if isinstance(j['he'], list) else [j['he']]
            d['chapters'][str(ch)] = [clean(x) for x in he]; ver(d, j); ch += 1; time.sleep(0.4)
        if d['chapters']: break
        print('אין טקסט בשם', src, file=sys.stderr)
    if not d['chapters']: print('ריק – לא נכתב', b, file=sys.stderr); continue
    json.dump(d, open(f'{OUT}/{b}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(b, len(d['chapters']))
for b in TALMUD:
    if only and b not in only: continue
    d = {'ref': b, 'dafs': {}, 'versions': []}; miss = 0; n = START.get(b, 2)
    while miss < 4 and n < 200:
        for s in 'ab':
            j = get(f'{b}.{n}{s}')
            if not j or not j.get('he'): miss += 1; continue
            miss = 0; d['dafs'][f'{n}{s}'] = [clean(x) for x in j['he']]; ver(d, j); time.sleep(0.4)
        n += 1
    if not d['dafs']: print('ריק – לא נכתב', b, file=sys.stderr); continue
    json.dump(d, open(f'{OUT}/{b}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(b, len(d['dafs']))
