#!/usr/bin/env python3
# continuity_strip.py – הממציא, סבב לילה יח (9.12.2026): "רצועת הרצף" של תמיד של שחר – תמונה אחת לכל הסרט.
#
# ציר זמן אחד (ימין = תחילת הסרט) ושבעה פסים, מתוך tools/tamid_continuity.py:
#   1 תכנית הסרט (data/tamid_film_plan.json) – בלוק לכל תחנה, מספר התחנה
#   2 שעון האנימטיק והקול (data/animatic_t377_timeline.json) – אותו בלוק בזמני suggested_timing; קו אדום מקשר כשהסטייה > 1 ש'
#   3 רמזי הקול (data/sound_map_cues.json) – פס לכל רמז, גובה לפי level; שקט – אפור מנוקד
#   4 קריינות  5 ערך  6 מקור – ירוק = יש, אדום = חסר (לפי התחנה)
#   7 לשון – כמה מראי מקום של התחנה טרם אומתו (lashon_refs, T-406): 0 ירוק, 1–2 ענבר, 3+ אדום
# תחנות שאינן מוצגות (3 הכיתות, 9 ברקאי, 15 זריקה – טקסט בלבד) – סימן משולש בין שכנותיהן, עם שם.
# סוף הסרט וסוף רמז הקול האחרון – קווים אנכיים. למטה: רשימת הפערים (FAIL/WARN).
# פלט: work/out/tamid_continuity_strip.svg + .png (rsvg-convert, דרך drawlib). ללוח המצב (latest.jpg) ולתיקייה 12.
# שימוש: python3 -I tools/continuity_strip.py [--root .] [--out work/out] [--timeline data/animatic_t377_timeline.json]
import os, sys, json, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import tamid_continuity as tc  # noqa: E402
from drawlib import SVG       # noqa: E402

C = {'ink': '#1d1a16', 'mute': '#6b645a', 'grid': '#d9d2c4', 'ok': '#3f7d4e', 'warn': '#c98a1b', 'bad': '#b23a2e',
     'plan': '#8a6d3b', 'clock': '#3d5a80', 'snd': '#5b6f8c', 'sil': '#9a948a', 'hid': '#7a3e6e'}


def draw(root, out, timeline):
    rep = tc.build(root, timeline)
    plan = tc.load(root, 'data/tamid_film_plan.json') or {}
    cues = (tc.load(root, 'data/sound_map_cues.json') or {}).get('cues') or []
    tl = tc.load(root, timeline) if timeline else None
    clock = {s['key']: (s['film_start'], s['film_end'], s.get('n')) for s in ((tl or {}).get('stations') or [])
             if isinstance(s.get('film_start'), (int, float))}
    rows = sorted(plan.get('rows') or [], key=lambda r: r.get('start') or 0)
    st_by = {t['key']: t for t in rep['stations']}
    win = {}
    for r in rows:
        k = r.get('station_key')
        a, b = win.get(k, (r['start'], r['end']))
        win[k] = (min(a, r['start']), max(b, r['end']))
    t_end = max([rep['summary']['film_end']] + [c.get('t1') or 0 for c in cues] + [v[1] for v in clock.values()] + [1]) + 2

    W, X0, X1 = 1800, 60, 1560          # X1 = ימין הציר (t=0); תוויות הפסים מימין לו
    def x(t):
        return X1 - (X1 - X0) * t / t_end
    issues = [i for i in rep['issues'] if i['severity'] != 'INFO']
    H = 560 + 22 * min(len(issues), 14)
    s = SVG(W, H)
    s.ff = "'FreeSerif', 'DejaVu Sans', serif" if not s.vilna else s.ff
    sm = rep['summary']
    s.text(W - 30, 44, 'רצף "תמיד של שחר" – תכנית, קול, קריינות, ערך ומקור', 28, C['ink'], 'right', 'bold', title=True)
    s.text(W - 30, 76, '%s · %s · %d תחנות מוצגות, %d שלמות · FAIL %d · WARN %d · מראי מקום לא מאומתים: %d' % (
        rep['generated'], sm['status'], sm['shown'], sm['complete'], sm['fail'], sm['warn'], sm['unverified_refs']),
        17, C['mute'], 'right')
    # ציר
    Y = 110
    for t in range(0, int(t_end) + 1, 10):
        s.line(x(t), Y, x(t), Y + 370, C['grid'], 1)
        s.text(x(t), Y - 6, '%d' % t, 12, C['mute'], 'middle')
    lanes = [('תכנית הסרט', 40), ('שעון האנימטיק והקול', 40), ('רמזי הקול', 50), ('קריינות', 26), ('ערך', 26), ('מקור', 26),
             ('לשון לא אומתה', 26)]
    ys, y = {}, Y + 12
    for name, h in lanes:
        ys[name] = (y, h)
        s.text(W - 30, y + h / 2 + 6, name, 16, C['ink'], 'right', 'bold')
        y += h + 14
    # 1 תכנית + 2 שעון
    for k, (a, b) in win.items():
        n = (st_by.get(k) or {}).get('n')
        y0, h = ys['תכנית הסרט']
        s.rect(x(b), y0, x(a) - x(b), h, C['plan'], '#ffffff', 1.5, op=0.85)
        s.text((x(a) + x(b)) / 2, y0 + h / 2 + 5, str(n), 14, '#ffffff', 'middle', 'bold')
        if k in clock:
            ca, cb, _ = clock[k]
            y1, h1 = ys['שעון האנימטיק והקול']
            s.rect(x(cb), y1, x(ca) - x(cb), h1, C['clock'], '#ffffff', 1.5, op=0.85)
            s.text((x(ca) + x(cb)) / 2, y1 + h1 / 2 + 5, str(n), 14, '#ffffff', 'middle', 'bold')
            if abs(ca - a) > 1.0:
                s.line(x(a), y0 + h, x(ca), y1, C['bad'], 1.4)
    # 3 קול
    y0, h = ys['רמזי הקול']
    for c in cues:
        t0, t1 = c.get('t0'), c.get('t1')
        if not isinstance(t0, (int, float)):
            continue
        t1 = t1 if isinstance(t1, (int, float)) and t1 > t0 else t0 + 0.4
        lv = c.get('level') or 0
        hh = max(6, h * lv / 5.0)
        if c.get('kind') == 'שקט' or lv == 0:
            s.rect(x(t1), y0 + h - 8, max(2, x(t0) - x(t1)), 8, C['sil'], dash='3,2', op=0.6)
        else:
            s.rect(x(t1), y0 + h - hh, max(2, x(t0) - x(t1)), hh, C['snd'], op=0.75)
    # 4–7 לפי תחנה (בשעון האנימטיק אם יש, אחרת התכנית)
    for t in rep['stations']:
        k = t['key']
        ab = clock.get(k, win.get(k))
        if not ab or not t['shown']:
            continue
        a, b = ab[0], ab[1]
        for lane, okv in (('קריינות', t['narration'] > 0), ('ערך', t['entry_ok']), ('מקור', t['src'] > 0)):
            y0, h = ys[lane]
            s.rect(x(b) + 1, y0, x(a) - x(b) - 2, h, C['ok'] if okv else C['bad'], op=0.8)
        y0, h = ys['לשון לא אומתה']
        u = len(t['unverified'])
        s.rect(x(b) + 1, y0, x(a) - x(b) - 2, h, C['ok'] if u == 0 else (C['warn'] if u <= 2 else C['bad']), op=0.8)
        if u:
            s.text((x(a) + x(b)) / 2, y0 + h / 2 + 5, str(u), 13, '#ffffff', 'middle', 'bold')
    # תחנות שאינן מוצגות – משולש בגבול שבין השכנות
    seq = [t for t in rep['stations']]
    for i, t in enumerate(seq):
        if t['shown']:
            continue
        prev = next((p for p in reversed(seq[:i]) if p['shown'] and (clock.get(p['key']) or win.get(p['key']))), None)
        tt = (clock.get(prev['key']) or win.get(prev['key']))[1] if prev else 0
        y0 = Y + 4
        s.poly([(x(tt), y0 + 12), (x(tt) - 7, y0), (x(tt) + 7, y0)], C['hid'])
        s.text(x(tt), Y + 404, '%s %s' % (t['n'], (t['title'] or t['key']).split('–')[0].strip()), 13, C['hid'], 'middle', 'bold')
    # סופים
    fe = sm['film_end']
    s.line(x(fe), Y, x(fe), Y + 380, C['plan'], 2, '6,3')
    s.text(x(fe) - 4, Y + 392, 'סוף התכנית %.1f' % fe, 12, C['plan'], 'left')
    tc1 = [c['t1'] for c in cues if isinstance(c.get('t1'), (int, float))]
    if tc1:
        s.line(x(max(tc1)), Y, x(max(tc1)), Y + 380, C['bad'], 2, '2,3')
        s.text(x(max(tc1)) - 4, Y + 376, 'סוף הקול %.1f' % max(tc1), 12, C['bad'], 'left')
    # פערים
    y = Y + 440
    s.text(W - 30, y, 'פערים', 18, C['ink'], 'right', 'bold')
    for i in issues[:14]:
        y += 22
        s.text(W - 30, y, '%s %s %s%s' % (i['severity'], i['code'], ('[%s %s] ' % (i['n'] or '', i['station'])) if i['station'] else '',
                                          i['msg'][:150]), 14, C['bad'] if i['severity'] == 'FAIL' else C['warn'], 'right')
    if not issues:
        s.text(W - 30, y + 22, 'אין פערים', 14, C['ok'], 'right')
    os.makedirs(out, exist_ok=True)
    svg = os.path.join(out, 'tamid_continuity_strip.svg')
    png = s.save(svg, os.path.join(out, 'tamid_continuity_strip.png'))
    return rep, svg, png


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--out', default=None)
    ap.add_argument('--timeline', default='data/animatic_t377_timeline.json')
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    rep, svg, png = draw(root, a.out or os.path.join(root, 'work', 'out'), a.timeline)
    print('continuity_strip: %s – %s' % (rep['summary']['status'], png or svg))
    return 0


if __name__ == '__main__':
    sys.exit(main())
