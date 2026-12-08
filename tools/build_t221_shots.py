# build_t221_shots.py – רשימת שוטים לרצף "מקריאת הגבר לשיר" (T-221), לתחנות שלפני עלות השחר בכיול לילה (T-229),
# לשוט הגג "האיר פני כל המזרח" (T-224) ולפשפש של בית המוקד (T-228). סוכן א, 8.12.2026, מודל v39.
# שימוש: python3 tools/build_t221_shots.py  ->  shots/t221_seq_v39.json
# לכל תחנה מוצגת ב-data/avoda_timeline.json (show=true) שני פריימים <T221>_<nn>_<key>_a/_b:
#   a – המצלמה של shots/avoda_path.json (או של t266 לתחנות 1–12, שעברו visual_qa בריצה 48138204865); b – מצלמת t266_b, ואם אין –
#   סיבוב של 18 מעלות סביב המטרה והגבהה של 1.5 אמה.
# שעה: תחנות שלפני "ברקאי" (תמיד ג,ב) – "night" (T-229: "מהלך לאור המערכה", תמיד א,ד – אין אור יום; האור מן המערכה);
#   פתיחת ההיכל והטלאים – "dawn"; השאר – "morning"; בתוך ההיכל – החשיפה של avoda_path (‎-2, פריים 10801).
# אין זריקה (show=false בציר הזמן) – אין לה שוט. אין דמויות בהיכל – נבדק ב-shot_audit.
import json, math, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(os.path.join(R, p), encoding='utf-8'))
TL = J('data/avoda_timeline.json')['stations']
PATH = {s['key']: s for s in J('data/avoda_path.json')['stations']}
AP = {s['name']: s for s in J('shots/avoda_path.json')}
T266 = {s['name']: s for s in J('shots/t266_tamid_animatic_v38.json')}
INTERIOR = {'dishun_pnimi', 'hatava5', 'hatava2', 'ketoret'}
# כיוון הסיבוב לכל תחנה (shot_audit 8.12: shechita_b ב-+18 נכנסה לגוף המזבח; shir_b – פנים 7%, רחוק יותר)
ORBIT = {'shechita': (-24.0, 1.5, 0), 'shir': (18.0, 1.5, 4)}

def orbit(s, deg=18.0, dz=1.5):
    lx, ly, lz = s['loc']; tx, ty, tz = s['target']; a = math.radians(deg)
    dx, dy = lx - tx, ly - ty
    return [round(tx + dx * math.cos(a) - dy * math.sin(a), 2), round(ty + dx * math.sin(a) + dy * math.cos(a), 2), round(lz + dz, 2)]

out = []; night = True
for st in TL:
    if st['key'] == 'barkai': night = False
    if not st.get('show'): continue
    p = PATH[st['key']]; n = p['n']; ap = AP[st['shot']]
    ta = next((v for k, v in T266.items() if k.startswith('T266_%02d_' % n) and k.endswith('_a')), None)
    tb = next((v for k, v in T266.items() if k.startswith('T266_%02d_' % n) and k.endswith('_b')), None)
    a = dict(loc=(ta or ap)['loc'], target=(ta or ap)['target'], lens=(ta or ap)['lens'])
    b = dict(loc=tb['loc'], target=tb['target'], lens=tb['lens']) if tb else dict(loc=orbit(ap, *ORBIT.get(st['key'], (18.0, 1.5, 0))[:2]), target=ap['target'], lens=max(20, ap['lens'] - 4 - ORBIT.get(st['key'], (0, 0, 0))[2]))
    for tag, cam in (('a', a), ('b', b)):
        s = dict(name='T221_%02d_%s_%s' % (n, st['key'], tag), **cam)
        if st['key'] in INTERIOR: s.update(frame=10801, exposure=-2.0)
        elif night:
            # ריצה 48150194958: 'night' (+2) נראה כמו יום ושרף את ראש המזבח (05a, 07a – 3–4% שרופים). חשיפה +0.8, ובראש המזבח 0.0
            s['exposure'] = 0.0 if st['key'] in ('trumat_hadeshen', 'maarachot') else 0.8; s['frame'] = 1
            s['T229'] = 'לפני עלות השחר – לאור המערכה (תמיד א,ד)'
        elif st['key'] in ('tlaim', 'shaar_heichal'): s['scene_time'] = 'dawn'
        else: s['scene_time'] = 'morning'
        if st['key'] == 'kriat_shema': s['exposure'] = -3.0   # ריצה 48150194958: 'morning' ‎-4 חשוך מדי (34) – הפנים מול לשכת הגזית בצל
        if ap.get('fire_ok'): s['fire_ok'] = True
        s['film'] = [st['film_start'], st['film_end']]
        out.append(s)
# T-224: מן הגג מזרחה, לפני הנץ (השמש ‎-0.5° – פריים 1). חשיפה +1 (+2 נמדד 165 – בהיר מדי לאור טרום-זריחה; בדיקה מקומית 8.12).
out += [dict(name='T224_roof_east', loc=[-108, 85, 120.5], target=[200, 45, 90], lens=28, frame=1, exposure=1.0,
             note='תמיד ג,ב; יומא כח. – "האיר פני כל המזרח"; מצלמה בגובה עין על גג הבית'),
        dict(name='T224_roof_hebron', loc=[-108, 2, 120.5], target=[200, -150, 90], lens=24, frame=1, exposure=1.0,
             note='"עד שבחברון" – מבט מזרחה-דרומה; חברון עצמה אינה בנויה במודל')]
# T-228: הפשפש הקטן מבית המוקד לעזרה – ביום ובלילה
out += [dict(name='T228_pishpash_noon', loc=[-160.0, 86.0, 20.5], target=[-170.0, 103.5, 19.0], lens=30, frame=10801, exposure=-2.8),   # ‎-4 – חשוך מדי (32), ריצה 48150194958
        dict(name='T228_pishpash_night', loc=[-160.0, 86.0, 20.5], target=[-170.0, 103.5, 19.0], lens=30, frame=1, exposure=0.8)]
FIX = [x for x in out if 'exposure' in x and not x['name'].startswith('T224') and x.get('frame') != 10801 or x['name'] in ('T228_pishpash_noon',)]
json.dump(FIX, open(os.path.join(R, 'shots/t221_fix_v39.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(out, open(os.path.join(R, 'shots/t221_seq_v39.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('shots', len(out))
