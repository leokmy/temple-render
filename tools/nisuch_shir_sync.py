#!/usr/bin/env python3
# nisuch_shir_sync.py – "ניסוך היין והשיר בסנכרון" (T-1072, הממציא, סבב תחנה 1, 10.12.2026).
#
# בודק את ציר הזמן של סוף התמיד – מן החצוצרות שעל שלחן החלבים ועד סוף השיר – בשלושה קבצים יחד:
#   data/sound_map_cues.json (הרמזים, בזמני הסרט), data/shir_shel_yom_film.json (פרקי השיר והכתוביות),
#   ו-tools/sfx_shir.py / tools/sfx_chatzotzrot.py (מה שהקול הסינתטי משמיע בפועל בתוך כל רמז שיש לו "sfx").
# הכלי אינו מסנתז קול ואינו צריך scipy/ffmpeg/bpy – רק JSON וחשבון זמנים, ולכן רץ בתחנה.
#
# מקור (הלשונות אומתו מול data/texts בלילות קודמים – decision_t686.md, sfx_shir.py):
#   תמיד ז,ג – "תקעו והריעו ותקעו. באו ועמדו אצל בן ארזא, אחד מימינו ואחד משמאלו. שחה לנסך, והניף הסגן בסודרים,
#     והקיש בן ארזא בצלצל, ודברו הלוים בשיר. הגיעו לפרק, תקעו, והשתחוו העם. על כל פרק, תקיעה".
#   רמב"ם תמידין ומוספין ו,ז – "הקיש זה בצלצל ותקעו אלו בחצוצרות ודברו הלוים בשיר. הגיעו לפרק תקעו";
#     ו,ה – "ותוקעין תשע תקיעות על פרקי השיר" (בסרט: אות אחת לכל פרק – קיצור מסומן, decision_t686).
#   רמב"ם כלי המקדש ג,ב ("בעת ניסוך היין"); ג,ד ("והצלצל אחד בלבד"); ערכין ב,ה ("והצלצל לבד"); ערכין ב,ג (חליל – לא בחול).
#   הכרעת הפרויקט (T-686): התקיעה בתחילת כל פרק, כרמב"ם ותוספות סוכה נד,א; הדעה האחרת (ברטנורא) – בסוף הפרק.
#
# בדיקות (FAIL – סדר שסותר את המשנה/הרמב"ם או קבצים שסותרים זה את זה; WARN – עיצוב):
#   N1  החצוצרות (תר"ת) נגמרות לפני הנפת הסודרין.
#   N2  הסודרין לפני הצלצל (FAIL); הפער ביניהם ≤ 0.5 ש' (WARN).
#   N3  השיר מתחיל אחרי הצלצל: S26_shir.t0 ≥ S25_tziltzal.t0 (לשון T-1072).
#   N4  אין שיר/כינור/נבל (רמז או sfx) שמתחיל לפני הצלצל.
#   N5  שלוש תקיעות פרקים בדיוק.
#   N6  התקיעה הראשונה: אחרי תחילת הצלצל ונגמרת לפני השירה (FAIL); סמוכה לצלצל ≤ 1 ש' (WARN – "הקיש זה... ותקעו אלו").
#   N7  התקיעות השנייה והשלישית בתוך חלון השיר; אין תקיעה אחרי סוף השיר.
#   N8  data/shir_shel_yom_film.json תואם לרמזים: כל פרק מתחיל כשהתקיעה שלפניו נגמרת (±0.05), הפרק האחרון נגמר עם השיר,
#       וכל כתובית בתוך הפרק שלה ולא בזמן תקיעה.
#   N9  מה שנשמע בפועל כשמיישמים כל רמז לפי שדה ה-"sfx" שלו: שלוש תקיעות פרקים בדיוק (לא כפולות).
#       הקול shir_halviim כולל בתוכו צלצל ותקיעה לכל פרק; אם גם הרמזים S26_tekiot_prakim נושאים sfx "tekia" – כל תקיעה נשמעת פעמיים.
#   N10 צלצל אחד בלבד נשמע (ערכין ב,ה; רמב"ם כלי המקדש ג,ד).
#   N11 חלונות השירה שבתוך shir_halviim תואמים לפרקים שבקובץ הסרט (±0.3 ש') – אחרת הכתוביות אינן על השירה.
#   N12 יום חול: אין חליל ואין שופר ברמזי S25/S26.
#   N13 (T-1299, תחנה 7 – משלים את T-1107) "ועל כל תקיעה השתחויה" (תמיד ז,ג; רמב"ם תמידין ומוספין ו,ז – "תקעו והשתחוו כל העם"):
#       בדוח של פס הקול (temp_track: "hishtachavayot") – שלוש השתחוויות בדיוק, אחת לכל תקיעת פרק (לפי "after"), כל אחת
#       מתחילה בסוף התקיעה שלה או עד 0.3 ש' אחריו (לפי ה-onset שנמדד בקול, מול זמני הרמזים **הנוכחיים**), ואינה בחלון שקט.
#       בלי דוח פס קול – SKIP. N13b: המתאם בין הערוצים של כל השתחוויה (המון ולא קול משוכפל) בתחום [-0.3, 0.6] – FAIL אם חורג;
#       WARN אם פס הקול נבנה לפני T-1299 ואין בו מדידה.
#
# T-1102 / T-1114 (תחנה 2): מקור אחד לכל קול. ברמז S26_shir – "sfx_args": {"plan": "film", "tekiot": false, "tziltzal": false}:
#   השיר אינו משמיע צלצל ותקיעות (הם באים מ-S25_tziltzal, sfx "tziltzal", ומ-S26_tekiot_prakim, sfx "tekia"), וחלונות השירה
#   נלקחים מפרקי data/shir_shel_yom_film.json (sfx_shir.plan_from_film). בלי sfx_args – הקול העצמאי (צלצל ותקיעות בתוכו).
#
# שימוש: python3 -I tools/nisuch_shir_sync.py [--cues data/sound_map_cues.json] [--film data/shir_shel_yom_film.json]
#           [--track assets/audio/temp_track_vN_report.json | --track none] [--json out.json]
#        ברירת המחדל של --track: הדוח בעל מספר הגרסה הגבוה ביותר ב-assets/audio (היום v3).
# קוד יציאה 1 אם יש FAIL.
import os, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, 'tools')
CUES = os.path.join(ROOT, 'data', 'sound_map_cues.json')
FILM = os.path.join(ROOT, 'data', 'shir_shel_yom_film.json')

TRT, SUD, TZI, SHIR, TEK = 'S25_chatzotzrot_trt', 'S25_sudarin', 'S25_tziltzal', 'S26_shir', 'S26_tekiot_prakim'
SHIR_INSTR = ('שיר', 'כינור', 'נבל')
CHOL_FORBIDDEN = ('חליל', 'שופר')
SRC = 'תמיד ז,ג; רמב"ם תמידין ומוספין ו,ה–ז; רמב"ם כלי המקדש ג,ב–ד; ערכין ב,ג; ב,ה'
EPS = 0.05
HISHT_MAX_DELAY = 0.3       # N13: תחילת ההשתחוויה – עד 0.3 ש' אחרי סוף התקיעה (T-1107)
HISHT_EARLY_TOL = 0.04      # N13: ולא לפני סוף התקיעה (סבילות המדידה של temp_track, ONSET_TOL)
HISHT_CORR = (-0.3, 0.6)    # N13b: כמו temp_track.HISHT_CORR_MIN / HISHT_CORR_MAX


def latest_track():
    """דוח פס הקול בעל מספר הגרסה הגבוה ביותר (assets/audio/temp_track_vN_report.json), או None."""
    import glob, re
    best = (-1, None)
    for p in glob.glob(os.path.join(ROOT, 'assets', 'audio', 'temp_track_v*_report.json')):
        m = re.search(r'temp_track_v(\d+)_report\.json$', p)
        if m and int(m.group(1)) > best[0]: best = (int(m.group(1)), p)
    return best[1]


def hishtachavaya_results(teks, track):
    """N13 / N13b – ראה הערת הפתיחה. teks – רמזי תקיעות הפרקים (הנוכחיים); track – דוח temp_track (dict) או None."""
    if track is None:
        return [dict(id='N13', status='SKIP', msg='אין דוח פס קול (--track) – ההשתחוויות לא נבדקו')]
    hs = [h for h in track.get('hishtachavayot') or [] if not h.get('cut')]
    bad = []; delays = []
    if len(hs) != 3: bad.append('%d השתחוויות בפס הקול (צריך 3)' % len(hs))
    ids = [c['id'] for c in teks]
    for c in teks:
        m = [h for h in hs if h.get('after') == c['id']]
        if len(m) != 1: bad.append('%s: %d השתחוויות (צריך 1)' % (c['id'], len(m))); continue
        h = m[0]
        if h.get('in_silence'): bad.append('%s: ההשתחוויה בחלון שקט – אינה נשמעת' % c['id'])
        on = h.get('onset')
        if on is None: bad.append('%s: ההשתחוויה אינה נשמעת (אין onset)' % c['id']); continue
        d = float(on) - float(c['t1']); delays.append(round(d, 3))
        if d < -HISHT_EARLY_TOL: bad.append('%s: ההשתחוויה מתחילה %.2f ש\' לפני סוף התקיעה' % (c['id'], -d))
        elif d > HISHT_MAX_DELAY + 1e-6: bad.append('%s: ההשתחוויה מתחילה %.2f ש\' אחרי סוף התקיעה (עד %.1f)' % (c['id'], d, HISHT_MAX_DELAY))
    orphan = [str(h.get('after')) for h in hs if h.get('after') not in ids]
    if orphan: bad.append('השתחוויה בלי תקיעת פרק: ' + ', '.join(orphan))
    res = [dict(id='N13', status='FAIL' if bad else 'PASS',
                msg='; '.join(bad) if bad else 'שלוש השתחוויות, אחת לכל תקיעה; האיחור אחרי סוף התקיעה %s ש\' (עד %.1f)' % (delays, HISHT_MAX_DELAY))]
    cc = [h.get('channel_corr') for h in hs]
    if hs and all(v is None for v in cc):
        res.append(dict(id='N13b', status='WARN', msg='בפס הקול אין מדידת מתאם בין הערוצים (נבנה לפני T-1299 – ההשתחוויה במונו)'))
    elif hs:
        out = ['%s: %s' % (h.get('after'), v) for h, v in zip(hs, cc) if v is None or not (HISHT_CORR[0] <= v <= HISHT_CORR[1])]
        res.append(dict(id='N13b', status='FAIL' if out else 'PASS',
                        msg=('המתאם בין הערוצים אינו של המון: ' + ', '.join(out)) if out else 'המתאם בין הערוצים %s – המון (בתחום %s)' % (cc, list(HISHT_CORR))))
    return res


def _sfx_modules():
    """sfx_shir, sfx_chatzotzrot – בשביל timeline() בלבד (חשבון זמנים). בלי scipy: מייבאים עם scipy מדומה, ומנקים אחר כך."""
    sys.path.insert(0, HERE) if HERE not in sys.path else None
    try:
        import sfx_shir, sfx_chatzotzrot
        return sfx_shir, sfx_chatzotzrot
    except ImportError:
        from unittest import mock
        names = ['scipy', 'scipy.signal', 'scipy.io', 'scipy.io.wavfile']
        own = ['sfx_shir', 'sfx_chatzotzrot', 'sfx_gever', 'gate_sound', 'sfx_library']
        for m in own: sys.modules.pop(m, None)
        fake = {n: mock.MagicMock() for n in names}
        with mock.patch.dict(sys.modules, fake):
            import sfx_shir, sfx_chatzotzrot
        for m in own: sys.modules.pop(m, None)          # שלא יישאר מודול עם scipy מדומה למי שמייבא אחרינו
        return sfx_shir, sfx_chatzotzrot


def shir_kwargs(c, cues, film):
    """הפרמטרים ש-sfx_shir.timeline / mix מקבלים עבור רמז השיר, לפי "sfx_args" שלו (T-1102). plan: "film" – מקובץ הסרט."""
    a = dict(c.get('sfx_args') or {}); kw = dict(tekiot=bool(a.get('tekiot', True)), tziltzal=bool(a.get('tziltzal', True)))
    if a.get('plan') == 'film':
        if film is None: raise ValueError('%s: plan "film" בלי קובץ סרט' % c['id'])
        import sfx_shir
        kw['plan'] = sfx_shir.plan_from_film(film, cues, float(c['t0']))
    elif a.get('plan'):
        kw['plan'] = [tuple(p) for p in a['plan']]
    return kw


def heard(cues, mods=None, film=None):
    """מה נשמע כשכל רמז מיושם לפי ה-sfx שלו (או, בלי sfx, לפי הכלי שברמז): רשימת (זמן, סוג, מזהה הרמז).
    סוגים: 'tekia' (אות חצוצרות אחת), 'terua', 'tziltzal', 'shir' (חלון שירה: זמן = תחילתו, ועוד שדה סוף)."""
    S, C = mods or _sfx_modules()
    ev = []
    for c in cues:
        t0, t1, k = float(c['t0']), float(c['t1']), c.get('sfx')
        if k == 'shir_halviim':
            kw = shir_kwargs(c, cues, film)
            T = S.timeline(span=max(t1 - t0, 0.1), **kw)
            if 'tziltzal' in T: ev.append(dict(t=t0 + T['tziltzal'], kind='tziltzal', cue=c['id']))
            for p in range(1, T['prakim'] + 1):
                if 'tekia%d' % p in T: ev.append(dict(t=t0 + T['tekia%d' % p][0], kind='tekia', cue=c['id'], perek=p))
                ev.append(dict(t=t0 + T['shir%d' % p][0], t1=t0 + T['shir%d' % p][1], kind='shir', cue=c['id'], perek=p))
        elif k in ('tekia', 'chatzotzrot'):
            T = C.timeline('T' if k == 'tekia' else 'TRT', tekia=min(0.9, max(0.45, (t1 - t0 - 0.28) / 3)) if k == 'chatzotzrot' else 0.9)
            for name, v in T.items():
                if name == 'end': continue
                ev.append(dict(t=t0 + v[0], kind='tekia' if name.startswith('tekia') else 'terua', cue=c['id']))
        elif k == 'tziltzal' or c.get('instrument') == 'צלצל':
            ev.append(dict(t=t0, kind='tziltzal', cue=c['id']))
        elif c.get('instrument') == 'חצוצרה':
            ev.append(dict(t=t0, kind='tekia', cue=c['id']))
        elif c.get('instrument') in SHIR_INSTR:
            ev.append(dict(t=t0, t1=t1, kind='shir', cue=c['id']))
    return sorted(ev, key=lambda e: e['t'])


def _clusters(ts, tol=0.3):
    out = []
    for t in sorted(ts):
        if out and t - out[-1][-1] <= tol: out[-1].append(t)
        else: out.append([t])
    return out


def compute(cues, film=None, mods=None, day='chol', track=None):
    """מחזיר רשימת תוצאות: dict(id, status PASS/FAIL/WARN/SKIP, msg)."""
    res = []
    def add(i, ok, msg, warn=False):
        res.append(dict(id=i, status='PASS' if ok else ('WARN' if warn else 'FAIL'), msg=msg))
    by = {c['id']: c for c in cues}
    teks = sorted([c for c in cues if c['id'].startswith(TEK)], key=lambda c: c['t0'])
    missing = [i for i in (TRT, SUD, TZI, SHIR) if i not in by]
    if missing:
        add('N0', False, 'חסרים רמזים: ' + ', '.join(missing)); return res
    trt, sud, tzi, shir = by[TRT], by[SUD], by[TZI], by[SHIR]

    add('N1', trt['t1'] <= sud['t0'] + 1e-6, 'תר"ת נגמרת %.2f, הסודרין %.2f' % (trt['t1'], sud['t0']))
    add('N2', sud['t1'] <= tzi['t0'] + 1e-6, 'הסודרין נגמרים %.2f, הצלצל %.2f' % (sud['t1'], tzi['t0']))
    if sud['t1'] <= tzi['t0'] + 1e-6 and tzi['t0'] - sud['t1'] > 0.5:
        add('N2b', False, 'פער של %.2f ש\' בין הסודרין לצלצל (הסודרין הם האות לצלצל)' % (tzi['t0'] - sud['t1']), warn=True)
    add('N3', shir['t0'] >= tzi['t0'] - 1e-6, 'הצלצל %.2f, השיר %.2f' % (tzi['t0'], shir['t0']))
    early = [c['id'] for c in cues if (c.get('instrument') in SHIR_INSTR or c.get('sfx') == 'shir_halviim') and c['t0'] < tzi['t0'] - 1e-6]
    add('N4', not early, 'שיר לפני הצלצל: ' + ', '.join(early) if early else 'אין שיר או כלי שיר לפני הצלצל')
    try:
        ev = heard(cues, mods, film)
    except (ValueError, KeyError) as e:      # sfx_args שאי אפשר לממש (למשל תקיעה בתוך קול השיר שמתחילה לפני תחילת הרמז)
        add('N9', False, 'sfx_args של רמז השיר אינם ישימים: %s' % e); return res
    # תחילת השירה בפה: ברמז עם sfx shir_halviim – חלון השירה הראשון שבתוך הקול (הרמז עצמו כולל גם את הצלצל והתקיעה)
    sing0 = min([e['t'] for e in ev if e['kind'] == 'shir' and e['cue'] == SHIR] or [shir['t0']])
    add('N5', len(teks) == 3, '%d תקיעות פרקים (צריך 3)' % len(teks))
    if teks:
        k1 = teks[0]
        add('N6', k1['t0'] >= tzi['t0'] - 1e-6 and k1['t1'] <= sing0 + EPS,
            'התקיעה הראשונה %.2f–%.2f; הצלצל %.2f, השירה %.2f' % (k1['t0'], k1['t1'], tzi['t0'], sing0))
        gap = k1['t0'] - tzi['t1']
        if gap > 1.0:
            add('N6b', False, 'התקיעה הראשונה %.2f ש\' אחרי סוף הצלצל – ברמב"ם הן סמוכות ("הקיש זה בצלצל ותקעו אלו")' % gap, warn=True)
        late = [c['id'] for c in teks[1:] if not (shir['t0'] - EPS <= c['t0'] and c['t1'] <= shir['t1'] + EPS)]
        after = [c['id'] for c in teks if c['t0'] >= shir['t1'] - EPS]
        add('N7', not late and not after, ('מחוץ לחלון השיר: ' + ', '.join(late + after)) if late or after else 'התקיעות השנייה והשלישית בתוך השיר, ואין תקיעה אחריו')

    prakim = None
    if film is None:
        res.append(dict(id='N8', status='SKIP', msg='אין קובץ סרט'))
    else:
        prakim = film.get('prakim', {}).get('list', []); bad = []
        if len(prakim) != len(teks): bad.append('%d פרקים מול %d תקיעות' % (len(prakim), len(teks)))
        for p in prakim:
            tb = by.get(p.get('tekia_before'))
            if tb is None: bad.append('פרק %s: tekia_before לא קיים ברמזים' % p.get('perek')); continue
            if abs(p['t0'] - tb['t1']) > EPS: bad.append('פרק %s מתחיל %.2f, התקיעה שלפניו נגמרת %.2f' % (p['perek'], p['t0'], tb['t1']))
        if prakim and abs(prakim[-1]['t1'] - shir['t1']) > EPS: bad.append('הפרק האחרון נגמר %.2f, השיר %.2f' % (prakim[-1]['t1'], shir['t1']))
        pk = {p['perek']: p for p in prakim}
        for s in film.get('subtitles', {}).get('cues', []):
            p = pk.get(s.get('perek'))
            if p is None or s['t0'] < p['t0'] - 1e-6 or s['t1'] > p['t1'] + 1e-6: bad.append('כתובית %s מחוץ לפרק שלה' % s.get('id'))
            if any(s['t0'] < c['t1'] - 1e-6 and c['t0'] < s['t1'] - 1e-6 for c in teks): bad.append('כתובית %s בזמן תקיעה' % s.get('id'))
        add('N8', not bad, '; '.join(bad) if bad else 'קובץ הסרט תואם לרמזים (%d פרקים)' % len(prakim))

    tk = [e['t'] for e in ev if e['kind'] == 'tekia' and tzi['t0'] - 1e-6 <= e['t'] <= shir['t1'] + 1.0]
    cl = _clusters(tk)
    srcs = sorted({e['cue'] for e in ev if e['kind'] == 'tekia' and tzi['t0'] - 1e-6 <= e['t'] <= shir['t1'] + 1.0})
    add('N9', len(cl) == 3, '%d תקיעות פרקים נשמעות (צריך 3): %s; מקורן: %s' % (len(cl), ', '.join('%.2f' % c[0] for c in cl), ', '.join(srcs)))
    tz = [e for e in ev if e['kind'] == 'tziltzal']
    add('N10', len(_clusters([e['t'] for e in tz])) == 1,
        '%d הקשות צלצל נשמעות (צריך 1): %s' % (len(tz), ', '.join('%s %.2f' % (e['cue'], e['t']) for e in tz)))
    win = [e for e in ev if e['kind'] == 'shir' and 'perek' in e]
    if prakim and win:
        bad = ['פרק %d: השירה נשמעת %.2f–%.2f, בקובץ הסרט %.2f–%.2f' % (e['perek'], e['t'], e['t1'], p['t0'], p['t1'])
               for e in win for p in prakim if p['perek'] == e['perek'] and (abs(e['t'] - p['t0']) > 0.3 or abs(e['t1'] - p['t1']) > 0.3)]
        if len(win) != len(prakim): bad.append('%d חלונות שירה מול %d פרקים' % (len(win), len(prakim)))
        add('N11', not bad, '; '.join(bad) if bad else 'חלונות השירה שבקול תואמים לפרקים')
    else:
        res.append(dict(id='N11', status='SKIP', msg='אין sfx של שיר או אין קובץ סרט'))
    if day == 'chol':
        forb = [c['id'] for c in cues if c['id'].startswith(('S25', 'S26')) and (c.get('instrument') in CHOL_FORBIDDEN or c.get('sfx') in ('shofar', 'chalil'))]
        add('N12', not forb, 'כלי אסור ביום חול: ' + ', '.join(forb) if forb else 'אין חליל ואין שופר')
    res += hishtachavaya_results(teks, track)       # T-1299: N13, N13b
    return res


def run(cues_path=CUES, film_path=FILM, track_path='auto'):
    """track_path: 'auto' – הדוח האחרון ב-assets/audio; None / 'none' – בלי (N13 מדולג); או נתיב לדוח של temp_track."""
    d = json.load(open(cues_path, encoding='utf-8'))
    film = json.load(open(film_path, encoding='utf-8')) if film_path and os.path.exists(film_path) else None
    if track_path == 'auto': track_path = latest_track()
    elif track_path in (None, 'none'): track_path = None
    elif not os.path.exists(track_path): raise SystemExit('FAIL: דוח פס הקול לא נמצא: %s' % track_path)
    track = json.load(open(track_path, encoding='utf-8')) if track_path else None
    return compute(d['cues'], film, day=d.get('day', 'chol'), track=track)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--cues', default=CUES); ap.add_argument('--film', default=FILM); ap.add_argument('--json')
    ap.add_argument('--track', default='auto', help='T-1299: דוח temp_track לבדיקת ההשתחוויות (N13); auto – האחרון ב-assets/audio; none – בלי')
    A = ap.parse_args()
    res = run(A.cues, A.film, A.track)
    for r in res: print(r['status'], r['id'], r['msg'])
    nf = sum(r['status'] == 'FAIL' for r in res); nw = sum(r['status'] == 'WARN' for r in res)
    print('nisuch_shir_sync: %s – %d FAIL, %d WARN (מקור: %s)' % ('FAIL' if nf else 'PASS', nf, nw, SRC))
    if A.json:
        json.dump(dict(tool='nisuch_shir_sync', task='T-1072', source=SRC, results=res), open(A.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(1 if nf else 0)
