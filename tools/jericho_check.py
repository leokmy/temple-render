#!/usr/bin/env python3
# jericho_check.py – "שקט ליריחו" (T-1022, הממציא, לילה מו, 10.12.2026): בדיקה אחת על כל הפסקול מול רשימת תמיד ג,ח.
#
# מקור: תמיד ג,ח (אומת מול data/texts/Mishnah_Tamid.json) – "מיריחו היו שומעין קול שער הגדול שנפתח... קול המגרפה... קול העץ שעשה
#   בן קטין מוכני לכיור... קול גביני כרוז... קול החליל... קול הצלצל... קול השיר... קול השופר. ויש אומרים, אף קול של כהן גדול
#   בשעה שהוא מזכיר את השם ביום הכפורים".
# הסרט מציג תמיד של שחר ביום חול (data/sound_map_cues.json: "day": "chol"), ולכן:
#   – שישה קולות שייכים ליום חול: שער הגדול, מגריפה, מוכני, גביני כרוז, צלצל, שיר.
#   – שלושה אינם ביום חול: חליל (ערכין ב,ג – "בשנים עשר יום בשנה"; רמב"ם כלי המקדש ג,ו); שופר (בחול – חצוצרות, תמיד ז,ג;
#     שופר במקדש – ראש השנה ג,ג–ד); הזכרת השם בפי כהן גדול – "ביום הכפורים" (תמיד ג,ח, "ויש אומרים").
#
# בדיקות:
#   J1 כל קול מן הרשימה שמופיע ברמזים – level ≥ 4 ו-jericho=true ("מיריחו היו שומעין").           [לא מעכב – WARN בבונה]
#   J2 קולות יום החול שחסרים בסרט – רשימה (WARN בלבד: הסרט אינו חייב להציג את כולם).
#   J3 אין קול אסור ביום חול: חליל, שופר, הזכרת השם – לא בכלי, לא ב-sfx ולא בתיאור הרמז
#      (תיאור "בלי שופר" / "אין חליל" – מותר). גם sfx_library.check_cues.                         [מעכב – קוד יציאה 2]
#   J4 (עם --video וקובץ sfx צמוד <video>.sfx.json, שכותב sfx_library.apply_sfx): כל קול שנוסף לסרט עבר את בדיקותיו,
#      ובסרט הסופי הוא נשמע – החלון החזק של 100 ms ב-400 ms מן האירוע העיקרי ≥ רמת הקול 0.5–2.5 ש' לפניו + 1.5 dB.              [לא מעכב – WARN]
# קוד יציאה: 2 – J3 (אסור להעלות); 1 – J1/J4 FAIL; 0 – תקין.
# שימוש: python3 -I tools/jericho_check.py [--cues data/sound_map_cues.json] [--video out.mp4 [--sfx_json out_sfx.json]] [--out dir]
import os, sys, json, re, argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

# הרשימה של תמיד ג,ח – בסדר המשנה
JERICHO = [
    dict(key='shaar_gadol', he='קול שער הגדול שנפתח', sfx={'gate_gadol'}, words=['שער הגדול'], chol=True),
    dict(key='magrefa', he='קול המגרפה', sfx={'magrefa'}, words=['מגריפה', 'מגרפה'], chol=True),
    dict(key='mochni', he='קול העץ שעשה בן קטין מוכני לכיור', sfx={'mochni'}, words=['מוכני'], chol=True),
    dict(key='gevini', he='קול גביני כרוז', sfx={'kriat_hagever'}, words=['קריאת הגבר', 'גביני', 'כרוז'], chol=True),
    dict(key='chalil', he='קול החליל', sfx={'chalil'}, instr={'חליל'}, words=['חליל'], chol=False,
         why='ערכין ב,ג ("ובשנים עשר יום בשנה החליל מכה לפני המזבח"); רמב"ם כלי המקדש ג,ו'),
    dict(key='tziltzal', he='קול הצלצל', instr={'צלצל'}, words=['צלצל'], chol=True),
    dict(key='shir', he='קול השיר', sfx={'shir_halviim'}, instr={'שיר'}, words=[], chol=True),
    dict(key='shofar', he='קול השופר', sfx={'shofar'}, instr={'שופר'}, words=['שופר'], chol=False,
         why='בחול – חצוצרות (תמיד ז,ג); שופר במקדש – ראש השנה ג,ג–ד'),
    dict(key='shem', he='קול כהן גדול בשעה שהוא מזכיר את השם', words=['מזכיר את השם', 'השם המפורש', 'שם המפורש'], chol=False,
         why='"ביום הכפורים" (תמיד ג,ח, ויש אומרים)'),
]
MAIN_T = {'gate_gadol': lambda T: T['boom'], 'mochni': lambda T: T['atzira'], 'magrefa': lambda T: T['kol'][0],
          'kriat_hagever': lambda T: T['kria1'][0],
          # T-1039/T-1040 (לילה מז): השיר – תחילת השירה בפרק הראשון; החצוצרות – התקיעה הראשונה (אינן ברשימת תמיד ג,ח, אבל J4 בודק שנשמעות)
          'shir_halviim': lambda T: T['shir1'][0], 'chatzotzrot': lambda T: T['tekia1'][0], 'tekia': lambda T: T['tekia1'][0]}


def _mentions(label, word):
    """אזכור חיובי של word בתיאור; "בלי שופר" / "אין חליל" / "ללא ה..." – אינו נחשב."""
    for m in re.finditer(re.escape(word), label or ''):
        if not re.search(r'(בלי|אין|ללא)\s*ה?$', label[max(0, m.start() - 6):m.start()].strip()): return True
    return False


def match(cue, item):
    if cue.get('sfx') and cue['sfx'] in item.get('sfx', set()): return True
    if cue.get('instrument') and cue['instrument'] in item.get('instr', set()): return True
    lab = cue.get('label', '')
    if cue.get('kind') == 'שקט' and item['chol']: return False     # "רגע שקט לפני הצלצל" – רמז שקט, לא הקול עצמו
    if item['key'] == 'shir':   # "שיר" – רק כלי שיר / שיר הלויים, לא כל מילה
        return cue.get('instrument') == 'שיר' or 'בשיר' in lab or 'שיר של יום' in lab
    return any(_mentions(lab, w) for w in item['words'])


def check_cues(cues, day='chol'):
    res = dict(J1=[], J2=[], J3=[], present={})
    for it in JERICHO:
        hits = [c for c in cues if match(c, it)]
        if hits: res['present'][it['key']] = [c['id'] for c in hits]
        if day == 'chol' and not it['chol']:
            for c in hits: res['J3'].append('%s: %s אינו ביום חול – %s' % (c['id'], it['he'], it['why']))
            continue
        if not hits:
            if it['chol']: res['J2'].append(it['he'])
            continue
        for c in hits:
            if c.get('level', 0) < 4 or not c.get('jericho'):
                res['J1'].append('%s: %s – level %s, jericho %s (צריך level ≥ 4 ו-jericho, תמיד ג,ח)' % (c['id'], it['he'], c.get('level'), c.get('jericho')))
    import sfx_library
    res['J3'] += ['check_cues: ' + f for f in sfx_library.check_cues(cues, day)]
    return res


def check_video(video, sfx_json):
    """J4: כל דוח sfx – PASS, והאירוע העיקרי נשמע בסרט הסופי."""
    import gate_sound as G
    reps = json.load(open(sfx_json, encoding='utf-8'))
    reps = reps.get('reports', reps) if isinstance(reps, dict) else reps
    audio = G.read_audio(video); sr = G.SR; out = []
    for r in reps:
        if r.get('kind') == 'esh': continue      # מצע (פולי אש) – אינו מקולות תמיד ג,ח
        if 'error' in r: out.append(dict(shot=r.get('shot'), ok=False, why=r['error'])); continue
        kind = r.get('kind', 'gate_gadol'); T = r['timeline']
        if kind not in MAIN_T: continue          # מצע (פולי אש) – אינו מקולות תמיד ג,ח
        if r['checks'].get('fails'): out.append(dict(shot=r.get('shot'), kind=kind, ok=False, why='; '.join(r['checks']['fails']))); continue
        t = MAIN_T[kind](T); at = r['at']
        # עוצמת האירוע: החלון החזק ביותר של 100 ms בתוך 400 ms מן האירוע (הלם קצר נשמע לפי השיא הקצר, לא לפי ממוצע ארוך)
        ev = max(G._rms_db(audio[int((t + d) * sr):int((t + d + 0.1) * sr)]) for d in np.arange(0, 0.31, 0.02)); pre = G._rms_db(audio[max(0, int((at - 2.5) * sr)):max(1, int((at - 0.5) * sr))])
        out.append(dict(shot=r.get('shot'), kind=kind, t=round(t, 2), event_db=round(ev, 1), before_db=round(pre, 1), ok=ev >= pre + 1.5,
                        why='' if ev >= pre + 1.5 else 'האירוע (%.1f dB) אינו בולט (≥1.5 dB) מעל הקול שלפניו (%.1f dB)' % (ev, pre)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cues', default=os.path.join(ROOT, 'data', 'sound_map_cues.json'))
    ap.add_argument('--video'); ap.add_argument('--sfx_json'); ap.add_argument('--out')
    A = ap.parse_args()
    d = json.load(open(A.cues, encoding='utf-8')); day = d.get('day', 'chol')
    res = check_cues(d['cues'], day)
    if A.video:
        sj = A.sfx_json or os.path.splitext(A.video)[0] + '.sfx.json'
        res['J4'] = check_video(A.video, sj) if os.path.exists(sj) else 'אין קובץ sfx צמוד (%s) – לא נבדק' % os.path.basename(sj)
    j4f = [x for x in res.get('J4', []) if isinstance(x, dict) and not x['ok']] if isinstance(res.get('J4'), list) else []
    code = 2 if res['J3'] else 1 if (res['J1'] or j4f) else 0
    head = ('FAIL (J3 – קול אסור ביום חול: אסור להעלות)' if code == 2 else 'FAIL' if code else 'PASS')
    summ = '%s – תמיד ג,ח: בסרט %d/6 קולות יום החול (%s); J1 %d, J3 %d%s' % (
        head, sum(1 for it in JERICHO if it['chol'] and it['key'] in res['present']), ', '.join(sorted(res['present'])) or '—',
        len(res['J1']), len(res['J3']), '' if 'J4' not in res else '; J4 ' + (res['J4'] if isinstance(res['J4'], str) else '%d/%d נשמעים' % (
            sum(1 for x in res['J4'] if x['ok']), len(res['J4']))))
    print(summ)
    for k in ('J1', 'J3'):
        for f in res[k]: print(k, f)
    if res['J2']: print('J2 (מידע) חסרים בסרט:', ', '.join(res['J2']))
    for x in j4f: print('J4', x.get('shot'), x.get('why'))
    if A.out:
        os.makedirs(A.out, exist_ok=True)
        json.dump(dict(summary=summ, source='תמיד ג,ח; ערכין ב,ג; תמיד ז,ג; ראש השנה ג,ג–ד', **res),
                  open(os.path.join(A.out, 'jericho_check.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(code)


if __name__ == '__main__':
    main()
