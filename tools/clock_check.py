#!/usr/bin/env python3
# clock_check.py – "בודק השעון" (הממציא, סבב לילה יג, 9.12.2026).
#
# מצליב את שעת היום שהשוט באמת מרונדר בה (פריים התאורה במודל: גובה השמש וצדה, ומפתח scene_time) מול המקום של השוט בסדר העבודה
# (data/avoda_timeline.json – דקות מ"האיר פני כל המזרח"; data/avoda_path.json – התחנות). כללים (כל אחד עם מקור):
#   C1 לפני ברקאי – לילה (FAIL אחרת): הממונה בא "מקריאת הגבר או סמוך לו" (יומא א,ח; תמיד א,ב), נוטלים "אבוקות דולקות" (תמיד א,ג),
#      והתורם הולך "לאור המערכה" (תמיד א,ד). אור הזריחה במודל (פריים 961, השמש 12° במזרח) הוא כבר "האיר פני כל המזרח" – לא לפניו.
#   C2 מברקאי והלאה – אור שחר או בוקר (FAIL על לילה): "האיר פני כל המזרח" – ברקאי (תמיד ג,ב; יומא כח,א), ואין שוחטים עד שנפתח
#      השער הגדול (תמיד ג,ז).
#   C3 שקיעה – רק לבין הערביים (FAIL בשוט של תמיד של שחר; WARN בשוט חופשי בלי תג "clock"): תמיד של בין הערביים נשחט בשמונה ומחצה
#      וקרב בתשע ומחצה (פסחים ה,א); תמיד של שחר – עד ארבע שעות (עדויות ו,א; ברכות כו,ב–כז,א). בשוט חופשי אפשר לסמן
#      "clock": "bein_haarbayim" | "laila" (אברים ופדרים מתעכלים כל הלילה – ויקרא ו,ב; ברכות א,א) | "architecture" (שוט מקום, בלי עבודה).
#   C4 הזריקה – אין שוט כלל (החלטת מיכאל: אין דם; avoda_timeline.no_blood).
#   C5 תווית scene_time שאינה תואמת את האור בפריים בפועל (frame מפורש) – WARN: החשיפה של render_frames כוילה לשעה אחרת (T-262).
#   C6 כותרת (shots/*_titles.json) שמזכירה שעה ("קריאת הגבר", "אבוקות", "ברקאי", "בין הערביים"...) על שוט שאורו בשעה אחרת – WARN.
#   I  שוט בתוך ההיכל: האור הוא אור השער והנרות; נבדק רק C1/C2 לפי הפריים (INFO על החשיפה הפנימית).
#
# שיוך שוט לתחנה: שדה "station" (גם הכינוי "payis" – פייס א/ב בלילה או ג–ד אחרי קריאת שמע, תמיד ה,ב), שם ממוספר
# (AP05_..., TF_05_..., T221_05_..., T266_05_... – המספר והמפתח), או מפתח חד-משמעי בשם (kitot, makom_hadeshen, shechita...).
# station שאינו תחנה (kiyor, kevesh, nikanor – מזהי מקום של direction_check) – שוט מקום, "חופשי".
# שוט בלי תחנה – "חופשי": נבדקים בו רק C3, C5, C6.
#
# אור המודל: data/clock_model_light.json (מפתחות השמש והסמנים, נאפה מן המודל ב- --bake). render_frames: frame מפורש > פריים scene_time
# (SCENE_FRAME) > סמן (marker+at) > frame_current של הסצנה.
#
# שימוש:
#   python3 -I tools/clock_check.py [--shots all | shots/a.json,shots/b.json] [--out work/clock_check] [--no-png]
#   python3 -I tools/clock_check.py --bake --blend work/model.blend      # אפייה מחדש של אור המודל (bpy, קריאה בלבד)
#   פלט: report.json, report.txt, timeline.png (ציר זמן: מקריאת הגבר עד השיר, שורה לכל רשימת שוטים). קוד יציאה 1 על FAIL.
#   בדיקות: python3 -I tools/test_clock_check.py
import os, sys, json, re, glob, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIGHT = os.path.join(ROOT, 'data', 'clock_model_light.json')
TIMELINE = os.path.join(ROOT, 'data', 'avoda_timeline.json')
PATHF = os.path.join(ROOT, 'data', 'avoda_path.json')
SCENE_FRAME = {'dawn': 961, 'morning': 8641, 'noon': 10801, 'sunset': 13700, 'night': 1}   # = render_frames.SCENE_FRAME
PHASE_HE = {'night': 'לילה', 'dawn': 'שחר', 'day': 'בוקר/יום', 'sunset': 'שקיעה'}
ST_PHASE = {'night': 'night', 'dawn': 'dawn', 'morning': 'day', 'noon': 'day', 'sunset': 'sunset'}

SRC = {
    'C1': 'יומא א,ח; תמיד א,ב; תמיד א,ג; תמיד א,ד',
    'C2': 'תמיד ג,ב; יומא כח,א; תמיד ג,ז',
    'C3': 'פסחים ה,א; רמב"ם תמידין ומוספין א,ג; עדויות ו,א; ברכות כו,ב–כז,א',
    'C4': 'החלטת מיכאל – אין דם; avoda_timeline.no_blood',
    'C5': 'render_frames T-262 (כיול החשיפה לפי שעה)',
    'C6': 'כותרות הטריילר מול האור',
}
# מפתחות שמותר לזהות כמחרוזת בשם השוט (חד-משמעיים). moked/kiyor/maalot/shir/payis – לא: יש שוטי מקום בשמות האלה.
SAFE_KEYS = ['kitot', 'makom_hadeshen', 'trumat_hadeshen', 'maarachot', 'tlaim', 'shaar_heichal', 'dishun_pnimi', 'hatava5',
             'shechita', 'evarim_kevesh', 'kriat_shema', 'machta', 'magrefa', 'hatava2', 'ketoret', 'birkat_kohanim',
             'evarim_mizbeach', 'nesachim', 'zrika']
ALIAS = {'payis': ['payis1', 'payis2', 'kriat_shema'], 'payis3': ['kriat_shema'], 'payis4': ['kriat_shema']}
TITLE_WORDS = [('night', ['קריאת הגבר', 'אבוקות', 'לאור המערכה', 'בלילה', 'לילה']),
               ('dawn', ['ברקאי', 'האיר פני', 'עלות השחר']),
               ('sunset', ['בין הערביים', 'שקיעה', 'בערב'])]
FREE_TAGS = {'bein_haarbayim': {'sunset', 'day'}, 'laila': {'night', 'sunset'}, 'architecture': {'night', 'dawn', 'day', 'sunset'}}


# ---------- אור המודל ----------
def load_light(p=LIGHT):
    return json.load(open(p, encoding='utf-8'))

def sun_at(frame, light):
    """המפתח האחרון שפריימו ≤ frame (המפתחות במודל קפיציים – CONSTANT)."""
    keys = sorted(light['sun_keys'], key=lambda k: k['frame']); cur = keys[0]
    for k in keys:
        if k['frame'] <= frame: cur = k
    return cur

def phase_of(sun):
    """night | dawn | day | sunset – לפי גובה השמש, האנרגיה והצד (x>0 מזרח)."""
    if sun['energy'] <= 0.01 or sun['elev'] < 0: return 'night'
    if sun['east'] < 0 and sun['elev'] < 10: return 'sunset'
    if sun['east'] > 0 and sun['elev'] < 15: return 'dawn'
    return 'day'

def effective_frame(sh, light):
    if 'frame' in sh: return int(sh['frame']), 'frame'
    st = sh.get('scene_time')
    if st in SCENE_FRAME: return SCENE_FRAME[st], 'scene_time=' + st
    if 'marker' in sh:
        marks = sorted((m['frame'], m['name']) for m in light['markers'])
        for i, (f0, nm) in enumerate(marks):
            if nm == sh['marker']:
                f1 = marks[i + 1][0] if i + 1 < len(marks) else light['frame_end'] + 1
                return f0 + int(float(sh.get('at', 0)) * (f1 - f0 - 1)), 'marker ' + nm
        return None, 'marker לא קיים: ' + sh['marker']
    return light['frame_current'], 'frame_current'


# ---------- סדר העבודה ----------
def load_stations(tl_path=TIMELINE, path_path=PATHF):
    tl = json.load(open(tl_path, encoding='utf-8'))
    pth = {s['key']: s for s in json.load(open(path_path, encoding='utf-8'))['stations']}
    out = {}
    for s in tl['stations']:
        d = dict(s); d['interior'] = (pth.get(s['key'], {}).get('zone', '') or '').startswith(('heichal', 'ulam'))
        out[s['key']] = d
    return out, tl

def map_station(sh, stations):
    """מחזיר (רשימת מפתחות מועמדים, איך). ריק – שוט חופשי."""
    if sh.get('clock') == 'architecture': return [], 'clock=architecture'
    st = sh.get('station')
    if st:
        if st in stations: return [st], 'station'
        if st in ALIAS: return [k for k in ALIAS[st] if k in stations], 'station (כינוי %s)' % st
        return [], 'מקום (רשם הכיוונים), לא תחנה: %s' % st   # kiyor/kevesh/nikanor – שוט מקום; הקידוש בכיור בכל שעה
    nm = sh.get('name', '')
    bynum = {s['n']: k for k, s in stations.items()}
    m = re.search(r'(?:^|_)(?:AP)?(\d{2})_([a-z]+)', nm) or re.match(r'AP(\d{2})_([a-z]+)', nm)
    if m:
        n = int(m.group(1)); k = bynum.get(n)
        if k and k[:4] == m.group(2)[:4]: return [k], 'שם ממוספר'
    for k in SAFE_KEYS:
        if k in stations and re.search(r'(?:^|_)%s(?:_|$|\d)' % re.escape(k), nm): return [k], 'מפתח בשם'
    return [], 'חופשי'


# ---------- הבדיקה ----------
def need_for(station):
    """השלב הנדרש לתחנה: night לפני ברקאי, light (שחר/בוקר) ממנו והלאה."""
    return 'night' if station['start_min'] < 0 else 'light'

def ok_for(phase, need):
    return phase == 'night' if need == 'night' else phase in ('dawn', 'day')

def check_shot(sh, stations, light, titles=None):
    """מחזיר dict: name, frame, sun, phase, stations, verdict, issues[(level, rule, msg, src)]."""
    iss = []
    fr, how = effective_frame(sh, light)
    r = {'name': sh.get('name'), 'frame': fr, 'frame_from': how}
    if fr is None:
        iss.append(('WARN', 'C0', how, '')); r.update(phase=None, sun=None, stations=[], issues=iss, verdict='WARN'); return r
    sun = sun_at(fr, light); ph = phase_of(sun)
    r.update(sun=round(sun['elev'], 1), phase=ph)
    if sh.get('superseded_by'):   # T-351: רשימה שהוחלפה (ארכיון במקומה – כלים עוד קוראים ממנה מצלמות) – לא נבדקת, INFO בלבד
        r.update(stations=[], map='superseded', verdict='FREE',
                 issues=[('INFO', 'A', 'הוחלף ב-%s – לא לרנדר; לא נבדק' % sh['superseded_by'], '')]); return r
    cands, mhow = map_station(sh, stations); r['stations'] = cands; r['map'] = mhow
    if 'לא מוכר' in mhow: iss.append(('WARN', 'C0', mhow, ''))
    # C4
    if 'zrika' in cands:
        iss.append(('FAIL', 'C4', 'שוט לתחנת הזריקה – אסור שוט כלל (טקסט בלבד)', SRC['C4']))
    # C5
    st = sh.get('scene_time')
    if st in ST_PHASE and 'frame' in sh and ST_PHASE[st] != ph and not (st == 'dawn' and ph == 'day'):
        iss.append(('WARN', 'C5', 'scene_time=%s אבל frame %d הוא %s (שמש %.1f°) – החשיפה כוילה לשעה אחרת' %
                    (st, fr, PHASE_HE[ph], sun['elev']), SRC['C5']))
    if cands:
        st_objs = [stations[k] for k in cands]
        good = [s for s in st_objs if ok_for(ph, need_for(s))]
        r['at'] = st_objs[0]['key']
        if ph == 'sunset':
            iss.append(('FAIL', 'C3', 'אור שקיעה בתחנה של תמיד של שחר (%s)' % '/'.join(s['title'] for s in st_objs), SRC['C3']))
        elif not good:
            s = st_objs[0]
            if need_for(s) == 'night':
                iss.append(('FAIL', 'C1', '%s (דקה %g, לפני ברקאי) מרונדר ב%s – השמש %.1f°; נדרש לילה/לאור המערכה' %
                            (s['title'], s['start_min'], PHASE_HE[ph], sun['elev']), SRC['C1']))
            else:
                iss.append(('FAIL', 'C2', '%s (דקה %g, אחרי ברקאי) מרונדר בלילה – נדרש אור שחר/בוקר' %
                            (s['title'], s['start_min']), SRC['C2']))
        r['at'] = (good or st_objs)[0]['key']
        if len(cands) > 1 and good:
            iss.append(('INFO', 'C0', 'כינוי – מתאים ל%s' % good[0]['title'], ''))
        if any(s['interior'] for s in st_objs) and ph != 'night':
            iss.append(('INFO', 'I', 'בתוך ההיכל/האולם – האור דרך השער; החשיפה %s' % sh.get('exposure', 'לפי scene_time'), ''))
    else:
        if ph == 'sunset':
            tag = sh.get('clock')
            if tag in FREE_TAGS and 'sunset' in FREE_TAGS[tag]:
                iss.append(('INFO', 'C3', 'שקיעה מסומנת %s' % tag, SRC['C3']))
            else:
                iss.append(('WARN', 'C3', 'שוט חופשי באור שקיעה – רק לבין הערביים או לאש של הלילה; סמן "clock"', SRC['C3']))
    # C6
    for t in (titles or []):
        for want, words in TITLE_WORDS:
            hit = [w for w in words if w in t]
            if not hit: continue
            okp = {'night': {'night'}, 'dawn': {'dawn', 'night'}, 'sunset': {'sunset'}}[want]
            if ph not in okp:
                iss.append(('WARN', 'C6', 'הכותרת "%s" (%s) על שוט ב%s' % (t[:40], hit[0], PHASE_HE[ph]), SRC['C6']))
    lv = [i[0] for i in iss]
    r['verdict'] = 'FAIL' if 'FAIL' in lv else 'WARN' if 'WARN' in lv else ('PASS' if cands or 'C3' in [i[1] for i in iss] else 'FREE')
    r['issues'] = iss
    return r


def load_shot_files(spec):
    files = sorted(glob.glob(os.path.join(ROOT, 'shots', '*.json'))) if spec in (None, 'all') else \
        [p if os.path.isabs(p) else os.path.join(ROOT, p) for p in spec.split(',')]
    lists, titles = {}, {}
    for f in files:
        d = json.load(open(f, encoding='utf-8'))
        rel = os.path.relpath(f, ROOT).replace(os.sep, '/')   # T-1159: מפתח אחיד גם ב-Windows
        if isinstance(d, list) and d and isinstance(d[0], list):   # *_titles.json: [t, shotA, shotB, text, src]
            titles[rel] = d
        elif isinstance(d, list):
            lists[rel] = [s for s in d if isinstance(s, dict) and 'name' in s]
    return lists, titles

def run(spec=None, light=None, stations=None):
    light = light or load_light()
    if stations is None: stations, _ = load_stations()
    lists, titles = load_shot_files(spec)
    byname = {}
    for f, shs in lists.items():
        for s in shs: byname.setdefault(s['name'], (f, s))
    tmap = {}
    for f, rows in titles.items():
        for row in rows:
            for nm in row[1:3]: tmap.setdefault(nm, []).append(row[3])
    res = {}
    for f, shs in lists.items():
        res[f] = [check_shot(s, stations, light, tmap.get(s['name'])) for s in shs]
    # כותרות שמפנות לשוט שאינו ברשימות שנבדקו – אזהרה
    missing = sorted({nm for nm in tmap if nm not in byname})
    return res, missing


# ---------- פלט ----------
def summarize(res):
    tot = {'PASS': 0, 'WARN': 0, 'FAIL': 0, 'FREE': 0}
    per = {}
    for f, rs in res.items():
        c = {'PASS': 0, 'WARN': 0, 'FAIL': 0, 'FREE': 0}
        for r in rs: c[r['verdict']] += 1; tot[r['verdict']] += 1
        per[f] = c
    return tot, per

def write_txt(res, missing, path, light):
    tot, per = summarize(res)
    L = ['בודק השעון – %s (מודל %s)' % ('תמיד של שחר מול אור המודל', light.get('model', '?')),
         'סה"כ: PASS %(PASS)d · WARN %(WARN)d · FAIL %(FAIL)d · חופשי בלי הערה %(FREE)d' % tot, '']
    for f, rs in res.items():
        c = per[f]
        if not (c['PASS'] or c['WARN'] or c['FAIL']): continue
        L.append('%s – PASS %d WARN %d FAIL %d (חופשי %d)' % (f, c['PASS'], c['WARN'], c['FAIL'], c['FREE']))
        for r in rs:
            for lv, rule, msg, src in r['issues']:
                if lv in ('FAIL', 'WARN'): L.append('  %s %s %s: %s  [%s]' % (lv, rule, r['name'], msg, src))
    if missing: L += ['', 'כותרות שמפנות לשוט שאינו באף רשימה: ' + ', '.join(missing)]
    open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    return '\n'.join(L)

# T-1159 (הממציא, תחנה 4, 12.12.2026): בלי libraqm (Pillow ב-Windows) אסור להעביר ל-Pillow direction='rtl' – הוא זורק KeyError,
# ו-farm_preflight נכשל בתחנה גם כשאין כשל תוכן. בלי raqm מסדרים את השורה בסדר חזותי בעצמנו (visual_rtl) ומציירים
# בלי direction. עם raqm – הקוד הישן בדיוק. הבדיקות C1–C6 אינן נוגעות בציור ולא שונו.
def has_raqm():
    try:
        from PIL import features
        return bool(features.check('raqm'))
    except Exception:
        return False

_MIRROR = {'(': ')', ')': '(', '[': ']', ']': '[', '{': '}', '}': '{', '<': '>', '>': '<'}
_LTR_RUN = re.compile(r'[A-Za-z0-9]+(?:[._:/%+\-][A-Za-z0-9]+)*')

def visual_rtl(s):
    """שורה עברית (עם מספרים/לטינית בתוכה) בסדר חזותי, לציור משמאל לימין בלי libraqm:
    הופכים את סדר התווים, משקפים סוגריים, ומחזירים רצפי ספרות/לטינית לסדרם."""
    if not re.search(r'[\u0590-\u05FF]', s): return s
    v = ''.join(_MIRROR.get(c, c) for c in reversed(s))
    return _LTR_RUN.sub(lambda m: m.group(0)[::-1], v)

def rtl_text(raqm=None):
    """(מחרוזת לציור, פרמטרים ל-Pillow) – עם raqm: direction='rtl'; בלי: סדר חזותי ובלי direction."""
    raqm = has_raqm() if raqm is None else raqm
    return (lambda s: (s, {'direction': 'rtl'})) if raqm else (lambda s: (visual_rtl(s), {}))

PH_COL = {'night': (34, 44, 92), 'dawn': (232, 140, 60), 'day': (236, 200, 70), 'sunset': (190, 50, 60), None: (128, 128, 128)}

def draw_png(res, stations, tl, path, raqm=None):
    from PIL import Image, ImageDraw, ImageFont
    RT = rtl_text(raqm)
    WF = os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts')   # גופני המערכת ב-Windows (T-1159) – לא נכנסים למאגר
    def F(sz, b=False):
        for p in (['/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf', os.path.join(WF, 'davidbd.ttf'), os.path.join(WF, 'arialbd.ttf')] if b else []) + [
                  '/usr/share/fonts/truetype/freefont/FreeSerif.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                  os.path.join(WF, 'david.ttf'), os.path.join(WF, 'arial.ttf')]:
            if os.path.exists(p): return ImageFont.truetype(p, sz)
        return ImageFont.load_default()
    rows = [(f, rs) for f, rs in res.items() if any(r['stations'] for r in rs)]
    W, LBL, TOP, RH = 1800, 330, 170, 34
    H = TOP + RH * len(rows) + 140
    m0, m1 = -70, 102
    X = lambda m: 40 + (W - LBL - 80) * (m - m0) / (m1 - m0)
    im = Image.new('RGB', (W, H), (247, 243, 234)); d = ImageDraw.Draw(im)
    def rtl(x, y, s, f, fill=(40, 30, 20), anchor_right=True):
        s, kw = RT(s)
        w = d.textlength(s, font=f, **kw); d.text((x - w if anchor_right else x - w / 2, y), s, font=f, fill=fill, **kw)
    rtl(W - 30, 18, 'בודק השעון – אור המודל מול סדר העבודה של תמיד של שחר', F(34, True))
    rtl(W - 30, 62, 'לפני ברקאי: לילה, לאור המערכה (תמיד א,ד) · מברקאי: שחר/בוקר (תמיד ג,ב) · שקיעה – רק לבין הערביים (פסחים ה,א)', F(20))
    # רקע: לילה / אור
    d.rectangle([X(m0), TOP - 10, X(0), H - 90], fill=(222, 226, 240)); d.rectangle([X(0), TOP - 10, X(m1), H - 90], fill=(252, 240, 214))
    for s in stations.values():
        if s['start_min'] is None: continue
        x0, x1 = X(s['start_min']), X(max(s['end_min'], s['start_min'] + 0.6))
        d.line([x0, TOP - 10, x0, H - 90], fill=(200, 192, 178))
        d.text(((x0 + x1) / 2 - 6, TOP - 38), str(s['n']), font=F(16, True), fill=(90, 70, 50))
    for j, a in enumerate([a for a in tl['anchors'] if a.get('minute') is not None]):
        x = X(a['minute']); d.line([x, TOP - 50, x, H - 90 + 22 * (j % 2)], fill=(150, 40, 30), width=3)
        rtl(x - 4, H - 84 + 22 * (j % 2), a['title'], F(18, True), fill=(150, 40, 30), anchor_right=False)
    for i, (f, rs) in enumerate(rows):
        y = TOP + i * RH + RH / 2
        d.text((W - LBL + 10, y - 10), os.path.basename(f), font=F(17), fill=(40, 30, 20))
        d.line([X(m0), y, X(m1), y], fill=(210, 204, 192))
        slot = {}
        for r in rs:
            if not r['stations']: continue
            s = stations[r.get('at') or r['stations'][0]]
            k = s['key']; j = slot.get(k, 0); slot[k] = j + 1
            span = max(s['end_min'] - s['start_min'], 1.5)
            x = X(s['start_min'] + min(span * (0.2 + 0.18 * j), span * 0.95)); rr = 7
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=PH_COL[r['phase']], outline=(60, 50, 40))
            if r['verdict'] == 'FAIL':
                d.line([x - 11, y - 11, x + 11, y + 11], fill=(210, 0, 0), width=4); d.line([x - 11, y + 11, x + 11, y - 11], fill=(210, 0, 0), width=4)
            elif r['verdict'] == 'WARN':
                d.ellipse([x - 11, y - 11, x + 11, y + 11], outline=(230, 120, 0), width=3)
    # מקרא
    lx = 60
    for ph in ('night', 'dawn', 'day', 'sunset'):
        d.ellipse([lx, H - 40, lx + 16, H - 24], fill=PH_COL[ph], outline=(60, 50, 40))
        t, kw = RT('אור ' + PHASE_HE[ph]); w = d.textlength(t, font=F(18), **kw)
        d.text((lx + 24, H - 48), t, font=F(18), fill=(40, 30, 20), **kw); lx += int(w) + 60
    lx += 20
    d.line([lx + 10, H - 46, lx + 26, H - 30], fill=(210, 0, 0), width=4); d.line([lx + 10, H - 30, lx + 26, H - 46], fill=(210, 0, 0), width=4)
    d.text((lx + 34, H - 48), 'FAIL', font=F(18), fill=(40, 30, 20))
    d.ellipse([lx + 100, H - 46, lx + 118, H - 28], outline=(230, 120, 0), width=3); d.text((lx + 124, H - 48), 'WARN', font=F(18), fill=(40, 30, 20))
    rtl(W - 30, H - 30, 'ציר: דקות מ"האיר פני כל המזרח" (avoda_timeline – משכים משוערים, לא הלכה)', F(16))
    im.save(path)


# ---------- אפייה מן המודל ----------
def bake(blend, out=LIGHT):
    import bpy
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
    sc = bpy.context.scene
    S = next(o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN' and not o.hide_render)
    def sample(f):
        sc.frame_set(f); dv = S.matrix_world.to_3x3() @ Vector((0, 0, -1))
        return {'frame': f, 'elev': round(math.degrees(math.asin(max(-1, min(1, -dv.z)))), 2), 'east': round(-dv.x, 3),
                'north': round(-dv.y, 3), 'energy': round(S.data.energy, 3)}
    same = lambda a, b: abs(a['elev'] - b['elev']) < 0.05 and abs(a['energy'] - b['energy']) < 0.01 and abs(a['east'] - b['east']) < 0.01
    keys = [sample(sc.frame_start)]; prev = keys[0]; step = 120; f = sc.frame_start
    while f < sc.frame_end:
        g = min(f + step, sc.frame_end); s = sample(g)
        if not same(prev, s):   # חיפוש בינארי של פריים המעבר (המפתחות קפיציים)
            lo, hi = f, g
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if same(prev, sample(mid)): lo = mid
                else: hi = mid
            s = sample(hi); keys.append(s); prev = s; f = hi
        else: f = g
    ver = open(os.path.join(ROOT, 'models', 'VERSION')).read().strip() if os.path.exists(os.path.join(ROOT, 'models', 'VERSION')) else '?'
    data = {'tool': 'clock_check --bake', 'model': ver, 'note': 'מפתחות השמש של הסצנה (קפיציים) והסמנים; x>0 מזרח. נאפה מן המודל לקריאה בלבד.',
            'frame_start': sc.frame_start, 'frame_end': sc.frame_end, 'frame_current': sc.frame_current,
            'sun_keys': keys, 'markers': [{'frame': m.frame, 'name': m.name} for m in sorted(sc.timeline_markers, key=lambda m: m.frame)]}
    json.dump(data, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('נאפה: %d מפתחות שמש, %d סמנים → %s' % (len(keys), len(data['markers']), out))


def lashon_status(src=SRC, p=os.path.join(ROOT, 'data', 'lashon_verified.json')):
    """לכל כלל – אילו מראי מקום אומתו (data/lashon_verified.json, סוכן המקורות) ואילו לא."""
    try: refs = json.load(open(p, encoding='utf-8'))['refs']
    except Exception: refs = {}
    out = {}
    for k, v in src.items():
        parts = [x.strip() for x in v.split(';') if x.strip()]
        out[k] = {'אומת': [x for x in parts if x in refs], 'לא אומת': [x for x in parts if x not in refs and re.search(r'[א-ת]+ [א-ת"]+,', x)]}
    return out


def main(a):
    def arg(k, d=None): return a[a.index(k) + 1] if k in a else d
    if '--bake' in a: bake(arg('--blend', os.path.join(ROOT, 'work', 'model.blend'))); return 0
    out = arg('--out', os.path.join(ROOT, 'work', 'clock_check')); os.makedirs(out, exist_ok=True)
    light = load_light(); stations, tl = load_stations()
    res, missing = run(arg('--shots', 'all'), light, stations)
    tot, per = summarize(res)
    json.dump({'tool': 'clock_check', 'model_light': light.get('model'), 'rules': SRC, 'lashon': lashon_status(), 'total': tot, 'per_file': per,
               'missing_title_shots': missing, 'results': res}, open(os.path.join(out, 'report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    txt = write_txt(res, missing, os.path.join(out, 'report.txt'), light)
    if '--no-png' not in a: draw_png(res, stations, tl, os.path.join(out, 'timeline.png'))
    print(txt)
    return 1 if tot['FAIL'] else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
