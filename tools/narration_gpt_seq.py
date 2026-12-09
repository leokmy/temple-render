#!/usr/bin/env python3
# narration_gpt_seq.py – בודק קריינות לרצף ה-GPT (סוכן ג, לילה כב, 9.12.2026).
# קלט: data/narration_gpt_seq_v1.json + shots/gpt_tamid_seq_v2.json (T-483, לילה כג; התאמה לפי קוד Kxx). בודק לכל משפט:
#   G1 השוט קיים ובאותו סדר; G2 ספירת מילים ≤ wps × (dur − xfade − offset) ועד 25 מילים;
#   G3 כל quote מאומת מול data/texts (tools/verify_quote.verify) – "אומת"/"אומת (כתיב)", ומילות הציטוט נאמרות בקול (≥ 60%);
#   G4 אין בקול: דם, זורק, זריקה, שחיטה, שוחט; G5 entry_id קיים ב-entries/.
# פלט: work/narration_gpt_seq/report.json, player/narration_gpt_seq_v1.he.vtt (לוח זמנים לפי gpt_sequence: start = Σ(dur − xfade)).
# שימוש: python3 -I tools/narration_gpt_seq.py [--narr ...] [--shots ...]  · קוד יציאה 1 על FAIL.
import os, sys, json, re, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import verify_quote as V

BAN = re.compile(r'(?<![א-ת])[ובהלשמ]?(?:דם|דמו|דמה|זורק|זורקו|זריקה|זריקת|שחיטה|שחיטת|שוחט|השוחט)(?![א-ת])')
OK = {'אומת', 'אומת (כתיב)'}


def words(t):
    return [w for w in re.split(r'[\s–—-]+', re.sub(r'[^\sא-ת–—-]', ' ', t)) if w]


def ts(x):
    return f'{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{x % 60:06.3f}'


def check_line(ln, dur, xf, wps, texts, res, tag):
    w = len(words(ln['text']))
    win = dur - xf - ln.get('offset', 0)
    if w > 25 or w > wps * win + 0.01:
        res.append(('FAIL', tag, f'{w} מילים בחלון {win:.1f} ש\' (מותר {int(wps * win)})'))
    if BAN.search(ln['text']):
        res.append(('FAIL', tag, 'מילה אסורה בקול: ' + BAN.search(ln['text']).group()))
    spoken = set(V.norm(ln['text'], True).split())
    for q in ln.get('quotes', []):
        r = V.verify(q['quote'], q['ref'], texts)
        q['lashon'] = 'אומת' if r['status'] in OK else 'לא אומת – ' + r['status']
        q['url'] = r.get('url')
        if r['status'] not in OK:
            res.append(('FAIL', tag, f"ציטוט לא אומת: {q['ref']} – {q['quote']} ({r['status']})"))
        qw = [x for x in V.norm(re.sub(r'…|\.\.\.', ' ', q['quote']), True).split()]
        cov = sum(x in spoken for x in qw) / max(1, len(qw))
        if cov < 0.6 and not tag.startswith('pending'):
            res.append(('WARN', tag, f"מילות הציטוט נאמרות רק ב-{cov:.0%}: {q['quote']}"))
    if ln.get('entry_id') and not os.path.exists(os.path.join(ROOT, 'entries', ln['entry_id'] + '.json')):
        res.append(('WARN', tag, 'אין ערך ' + ln['entry_id']))
    return w


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--narr', default=os.path.join(ROOT, 'data', 'narration_gpt_seq_v1.json'))
    ap.add_argument('--shots', default=os.path.join(ROOT, 'shots', 'gpt_tamid_seq_v2.json'))  # T-483: הרצף v2 (K12 הוצא)
    ap.add_argument('--write', action='store_true', help='לכתוב lashon/url חזרה לקובץ הקריינות')
    a = ap.parse_args()
    N = json.load(open(a.narr, encoding='utf-8'))
    S = json.load(open(a.shots, encoding='utf-8'))['shots']
    texts = V.load_texts(os.path.join(ROOT, 'data', 'texts'))
    wps, xf = N.get('wps', 2.3), N.get('xfade', 1.0)
    res, vtt, t = [], ['WEBVTT', ''], 0.0
    starts = {}
    # T-483: התאמה לפי קוד התמונה (K13_ketoret ↔ K13_ketoret_crop – חיתוך של הבודק ההלכתי)
    code = lambda x: x.split('_')[0]
    for sp in S:
        starts[code(sp['img'])] = t; t += sp['dur'] - xf
    order = [code(sp['img']) for sp in S]
    lines = N['lines']
    idx = [order.index(code(ln['img'])) if code(ln['img']) in order else -1 for ln in lines]
    for ln, i in zip(lines, idx):
        if i < 0:
            res.append(('FAIL', ln['img'], 'השוט אינו ברצף')); continue
        sp = S[i]
        w = check_line(ln, sp['dur'], xf, wps, texts, res, ln['img'])
        ln['words'] = w
        s0 = starts[code(ln['img'])] + ln.get('offset', 0); s1 = s0 + w / wps
        ln['start'], ln['end'] = round(s0, 2), round(s1, 2)
        vtt += [f'{ts(s0)} --> {ts(s1)}', ln['text'], '']
    if idx != sorted(idx):
        res.append(('FAIL', 'סדר', 'סדר המשפטים אינו כסדר השוטים'))
    for ln in N.get('pending', []):
        ln['words'] = check_line(ln, ln.get('suggested_dur', 8.0), xf, wps, texts, res, 'pending:' + ln['img'])
        for q in [{'ref': ln.get('subtitle_src', '').split(';')[0].strip(), 'quote': ln.get('subtitle', '')}]:
            if q['quote']:
                r = V.verify(q['quote'], q['ref'], texts)
                ln['subtitle_lashon'] = 'אומת' if r['status'] in OK else r['status']
                if r['status'] not in OK:
                    res.append(('FAIL', 'pending:' + ln['img'], 'כתובית לא אומתה: ' + q['quote']))
    covered = {code(ln['img']) for ln in lines}
    for sp in S:
        if code(sp['img']) not in covered:
            res.append(('INFO', sp['img'], 'שוט בלי קריינות'))
    out = os.path.join(ROOT, 'work', 'narration_gpt_seq'); os.makedirs(out, exist_ok=True)
    nf = sum(r[0] == 'FAIL' for r in res); nw = sum(r[0] == 'WARN' for r in res)
    json.dump({'fail': nf, 'warn': nw, 'results': res, 'lines': lines}, open(os.path.join(out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    os.makedirs(os.path.join(ROOT, 'player'), exist_ok=True)
    open(os.path.join(ROOT, 'player', 'narration_gpt_seq_v1.he.vtt'), 'w', encoding='utf-8').write('\n'.join(vtt))
    if a.write:
        json.dump(N, open(a.narr, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); open(a.narr, 'a').write('\n')
    for r in res:
        print(*r, sep=' | ')
    print(f'narration_gpt_seq: {len(lines)} משפטים, {len(N.get("pending", []))} ממתינים – FAIL {nf}, WARN {nw}')
    return 1 if nf else 0


if __name__ == '__main__':
    sys.exit(main())
