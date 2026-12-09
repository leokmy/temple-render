#!/usr/bin/env python3
# tour_film_thumbs.py – "מן הסרט" בכרטיס התחנה בסיור (סוכן ב, סבב לילה כ, 9.12.2026, T-432).
#
# לכל תחנה מוצגת של data/avoda_path.json: תמונה ממוזערת אחת מן השוט של התחנה בסרט (data/tamid_film_plan.json),
# הפריים מן הריצה החדשה ביותר בחוות הרינדור שבה השוט **עבר visual_qa** (כמו בלוח הבמאי – tools/director_board.py:index_frames);
# פריים שלא עבר – אינו נבחר (התחנה נשארת בלי תמונה). רק רינדורים שלנו (ענפי frames/<run_id> של המאגר).
# זמן התחנה בסרט – film_start–film_end משעון האנימטיק (data/animatic_t407_timeline.json; אם חסר – חלון התכנית).
# הזריקה (15) – בלי תמונה (החלטת מיכאל: אין דם).
#
# פלט: <out>/film/<n>.jpg (JPEG ~320px, איכות 70) ו-<out>/film_thumbs.json – גוש filmThumbs לסיור (tools/build_tour_data.py מטמיע).
# שימוש: python3 -I tools/tour_film_thumbs.py --frames work/frames_board [--fetch 6] [--out work/tour_film] [--width 320]
import os, sys, json, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))


def J(p):
    return json.load(open(os.path.join(ROOT, p), encoding='utf-8'))


def station_windows():
    """{n: (a, b, source)} – משעון האנימטיק כשיש, אחרת מן התכנית."""
    W = {}
    for r in J('data/tamid_film_plan.json')['rows']:
        n = r.get('station_n')
        if n is None:
            continue
        a, b = W.get(n, (r['start'], r['end']))
        W[n] = (min(a, r['start']), max(b, r['end']))
    src = 'data/tamid_film_plan.json'
    tp = os.path.join(ROOT, 'data', 'animatic_t407_timeline.json')
    if os.path.exists(tp):
        t = json.load(open(tp, encoding='utf-8'))
        rows = t.get('stations') or t.get('rows') or []
        got = {}
        for r in rows if isinstance(rows, list) else []:
            n = r.get('station_n', r.get('n'))
            a = r.get('film_start', r.get('start')); b = r.get('film_end', r.get('end'))
            if isinstance(n, int) and isinstance(a, (int, float)) and isinstance(b, (int, float)):
                a0, b0 = got.get(n, (a, b)); got[n] = (min(a0, a), max(b0, b))
        if got:
            W.update(got); src = 'data/animatic_t407_timeline.json'
    return {n: (round(a, 2), round(b, 2)) for n, (a, b) in W.items()}, src


def build(frames, out, width=320):
    import director_board as db
    from PIL import Image
    best = db.index_frames(frames)
    try: meta = json.load(open(os.path.join(frames, 'runs_meta.json')))
    except Exception: meta = {}
    ap = J('data/avoda_path.json')
    plan = J('data/tamid_film_plan.json')['rows']
    W, wsrc = station_windows()
    os.makedirs(os.path.join(out, 'film'), exist_ok=True)
    res = []
    for s in ap['stations']:
        n = s['n']
        if not s.get('show', True) or s['key'] == 'zrika' or n not in W:
            continue
        shots = [r['shot'] for r in plan if r.get('station_n') == n]
        pick = next((sh for sh in shots if sh in best and best[sh]['ok']), None)
        rec = dict(n=n, key=s['key'], fa=W[n][0], fb=W[n][1], entry=s.get('entry'), shots=shots)
        if pick:
            b = best[pick]
            im = Image.open(b['path']).convert('RGB')
            im.thumbnail((width, width))
            fn = 'film/%02d.jpg' % n
            im.save(os.path.join(out, fn), 'JPEG', quality=70, optimize=True, progressive=True)
            rec.update(shot=pick, run=b['run'], run_at=meta.get(str(b['run'])), img=fn, w=im.size[0], h=im.size[1])
        else:
            rec['img'] = None
            rec['why'] = 'אין פריים שעבר visual_qa' if shots else 'אין שוט בתכנית'
        res.append(rec)
    doc = dict(title='מן הסרט', task='T-432', clock=wsrc, qa='רק פריים שעבר tools/visual_qa.py (הריצה החדשה ביותר) – רינדורים שלנו בלבד',
               no_blood='הזריקה – בלי תמונה', stations=res)
    json.dump(doc, open(os.path.join(out, 'film_thumbs.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return doc


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', default=os.path.join(ROOT, 'work', 'frames_board'))
    ap.add_argument('--fetch', type=int, default=0)
    ap.add_argument('--out', default=os.path.join(ROOT, 'work', 'tour_film'))
    ap.add_argument('--width', type=int, default=320)
    a = ap.parse_args(argv)
    if a.fetch:
        import director_board as db
        db.fetch_frames(ROOT, a.fetch, a.frames)
    d = build(a.frames, a.out, a.width)
    have = [s for s in d['stations'] if s.get('img')]
    print('מן הסרט: %d/%d תחנות עם תמונה (%s); בלי: %s' % (len(have), len(d['stations']), d['clock'],
          ', '.join('%d %s' % (s['n'], s['why']) for s in d['stations'] if not s.get('img')) or '—'))


if __name__ == '__main__':
    main()
