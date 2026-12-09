#!/usr/bin/env python3
# "מפקד הדמויות" בסיור (סוכן ב, לילה יג, 9.12.2026 – T-344; גרסה 33 של הסיור).
# בונה את גוש הנתונים figureCensus מתוך:
#   work/figure_census/report.json  (tools/figure_census.py – מקום, כיוון הפנים ותחנה לכל דמות במודל, ובדיקות F1–F15)
#   data/figure_stations.json       (התחנה והנימוק/המקור לכל דמות)
#   data/avoda_path.json            (סדר העבודה: מספר התחנה, שמה והערך שלה ב-entries/)
# כללים (החלטות מיכאל): כהנים ולויים בצבעים שונים (kind); אין סימון לזורק ואין סמן לדמות שבידה מזרק (אין דם) – הם נזכרים
# ברשימה בכתב בלבד (hidden), בלי מקום; אין דמות בקודש הקדשים; גובה הדמות 3.5 אמות.
# קואורדינטות: Blender (x מזרח, y צפון, z מעלה); הסיור ממיר ב-b2e.
# שימוש כספרייה: build(report, table, avoda_path, entry_ids) → dict. נקרא מ-tools/build_tour_data.py; בדיקה: tools/test_tour_census.py
import re

ROLE = {  # שם התפקיד לפי פרוטוטיפ הדמות (instance collection)
    'kohen_A': 'כהן', 'kohen_B': 'כהן נושא גזירי עצים', 'kohen_ketoret': 'כהן – כף הקטורת', 'kohen_machta': 'כהן – המחתה',
    'kohen_levona': 'כהן – כלי הלבונה', 'kohen_chatzotzra': 'כהן בחצוצרה', 'kohen_avuka': 'כהן באבוקה', 'kohen_omed': 'כהן',
    'levi_shar': 'לוי – שר על הדוכן', 'levi_kinor': 'לוי – כינור', 'levi_nevel': 'לוי – נבל', 'levi_tziltzal': 'לוי – צלצל',
}
BY_NAME = [  # לפי שם הדמות (גובר על הפרוטוטיפ)
    (r'shochet', 'השוחט'), (r'ochez_tamid_N', 'האוחז ברגלים'), (r'ochez_tamid_W', 'האוחז בידיים'), (r'payis_memune', 'הממונה'),
    (r'kohen_payis_\d+', 'כהן בעיגול הפייס'), (r'ben_arza', 'בן ארזא – הצלצל'), (r'kita_E', 'כהן בכת המזרחית'), (r'kita_W', 'כהן בכת המערבית'),
    (r'kevesh_up', 'עולה בכבש'), (r'kevesh_down', 'יורד בכבש'),
]
# דמות שאסור לסמן: הזורק, ומי שבידו מזרק (כלי קבלת הדם) – החלטת מיכאל: אין דם
HIDE = re.compile(r'zorek|zrika|mizrak')
DVIR_X = -192.0          # ממערב לפרוכת – קודש הקדשים (figure_census F11)
GROUP_NOTE = {None: 'דמויות בלי תחנה בסדר העבודה'}


def role_of(f):
    for pat, he in BY_NAME:
        if re.search(pat, f['name']): return he
    return ROLE.get(f['col'], 'כהן' if f['name'].startswith('kohen_') else 'לוי')


def src_of(why):
    """המקורות שבסוגריים שבנימוק (בלי מספרי משימות ומודלים)."""
    out = []
    for g in re.findall(r'\(([^()]*)\)', why or ''):
        for x in [y.strip() for y in g.split(';')]:
            if x and not re.match(r'^(v\d+|T-\d+|כלי T-\d+)', x) and re.search(r'[א-ת]', x): out.append(x)
    return '; '.join(dict.fromkeys(out))


GENERIC_KEYS = ('kohen_', 'levi_')  # מפתחות כלליים ב-model_index (בגדי כהונה, הדוכן) – לא גוברים על ערך התחנה


def own_entry(name, model_index, entry_ids):
    """גרסה 34: ערך ייעודי לדמות לפי model_index של entries/bundle.json (התאמה מלאה או הקידומת הארוכה), בלי המפתחות הכלליים."""
    if not model_index: return None
    best, bl = None, 0
    for k, v in model_index.items():
        if k in GENERIC_KEYS or len(k) <= 2 or not name.startswith(k) or len(k) <= bl: continue
        if entry_ids and v not in entry_ids: continue
        best, bl = v, len(k)
    return best


def build(report, table, avoda_path, entry_ids=(), model_index=None):
    AP = {s['key']: s for s in avoda_path['stations']}
    TB = table.get('figures', {})
    figs, hidden = [], []
    for f in report['figures']:
        kind = 'levi' if f['name'].startswith('levi_') else 'kohen'
        row = TB.get(f['name'], {})
        st = AP.get(f.get('station') or '') or {}
        why = row.get('why', '')
        item = {k: v for k, v in dict(
            id=f['name'], kind=kind, he=role_of(f), proto=f['col'], pos=[round(v, 2) for v in f['pos']], rz=f.get('rz'),
            facing=f.get('facing'), station=f.get('station'), sn=st.get('n'), station_title=st.get('title'),
            entry=own_entry(f['name'], model_index, entry_ids) or st.get('entry'), sentry=st.get('entry'), why=why, src=src_of(why) or None).items() if v is not None}
        if HIDE.search(f['name'] + ' ' + f['col'] + ' ' + str(f.get('station'))):
            hidden.append(dict(id=f['name'], he='כהן ובידו מזרק ריק – תצוגת כלי שרת' if 'mizrak' in f['col'] else role_of(f),
                               why='בלי סמן ובלי מקום בשכבה – החלטת מיכאל: אין דם (הזריקה – בכתב בלבד).'))
            continue
        figs.append(item)
    # קבוצות לפי תחנה, בסדר העבודה
    order = {s['key']: s['n'] for s in avoda_path['stations']}
    groups = {}
    for f in figs:
        g = groups.setdefault(f.get('station'), dict(station=f.get('station'), sn=f.get('sn'), title=f.get('station_title') or GROUP_NOTE[None],
                                                     entry=f.get('sentry'), kohanim=0, leviim=0, ids=[]))
        g['kohanim' if f['kind'] == 'kohen' else 'leviim'] += 1; g['ids'].append(f['id'])
    for g in groups.values():
        P = [f['pos'] for f in figs if f['id'] in g['ids']]
        g['c'] = [round(sum(p[i] for p in P) / len(P), 2) for i in range(3)]
    G = sorted(groups.values(), key=lambda g: order.get(g['station'], 999))
    checks = [dict(id=c['id'], status=c['status'], name=c['name'], detail=c['detail'], source=c['source']) for c in report.get('checks', [])
              if not HIDE.search(str(c.get('figure') or '')) or c['status'] == 'PASS']
    # הבדיקה (גם ב-test_tour_census.py)
    assert figs, 'no figures'
    assert all(not HIDE.search(f['id'] + ' ' + f['proto']) for f in figs), 'zorek/mizrak must not be marked'
    assert all(f['pos'][0] > DVIR_X for f in figs), 'figure inside kodesh hakodashim'
    assert all(f['kind'] in ('kohen', 'levi') for f in figs)
    assert all(f.get('station') is None or f.get('sn') for f in figs), 'station not in avoda_path'
    missing = sorted({e for f in figs for e in (f.get('entry'), f.get('sentry')) if e} - set(entry_ids)) if entry_ids else []
    return dict(title='מפקד הדמויות', model=report.get('model'), tool='tools/figure_census.py', table='data/figure_stations.json',
                height=3.5, height_src='החלטת מיכאל – כהן בגובה 3.5 אמות; יחפים, בבגדי כהונה, בלי פנים מזוהות',
                colors=dict(kohen='כהנים – לבן-פשתן עם טבעת זהב', levi='לויים – כחול'),
                rule='בלי סמן לזורק ולמזרק – אין דם; הזריקה בכתב בלבד.',
                counts=dict(kohanim=sum(f['kind'] == 'kohen' for f in figs), leviim=sum(f['kind'] == 'levi' for f in figs),
                            hidden=len(hidden), total=len(report['figures'])),
                fails=sum(c['status'] == 'FAIL' for c in report.get('checks', [])), missing_entries=missing,
                figures=figs, hidden=hidden, groups=G, checks=checks)
