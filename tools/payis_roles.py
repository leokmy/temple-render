#!/usr/bin/env python3
# payis_roles.py – "מי עומד איפה": מפת שלושה עשר הכהנים של הפייס השני (הממציא, סבב לילה יא, 9.12.2026).
#
# קלט: data/payis_roles.json (התפקידים, המקורות, התחנה של כל אחד), data/avoda_path.json (מקום התחנות),
#      גבולות המודל (--objects objs.json שנשמר ב-direction_check --dump-objects, או --blend לקריאה בלבד, או ערכי ברירת מחדל של v43/v44).
# פלט (--out work/payis_roles): payis_roles.png/svg (1920×1080, לסרט ולסיור; כותרת BA Vilna ריווח 0.2), roles_tour.json (מקומות לסיור),
#      report.json – ובו הבדיקות. קוד יציאה 1 אם בדיקה נכשלה.
# בדיקות (כל אחת עם מקור):
#   K1 – שלושה עשר תפקידים: 4 עבודות + 9 מעלי אברים (תמיד ג,א; יומא ב,ג "שלשה עשר כהנים זכו בו"; יומא ב,ה "תמיד קרב בתשעה" – אומתו, T-333).
#   K2 – השוחט בקרן צפונית מערבית של המזבח (תמיד ד,א; אותו כלל R02 של direction_check).
#   K3 – הזורק – בלי מקום, בלי חץ ובלי סימון (החלטת מיכאל: אין דם; avoda_path: zrika text_only).
#   K4 – תשעת המעלים "מחצי כבש ולמטה במערבו" (תמיד ד,ג): מערבית למרכז הכבש ובחצי התחתון (הדרומי – שם רגלי הכבש).
#   K5 – מדשן מזבח הפנימי ומדשן המנורה בתוך ההיכל; המנורה בדרום (D12 ברשם הכיוונים).
#   K6 – אין דם: אין צבע אדום בשרטוט ואין המילה "דם" אלא בשלילה ("בלי דם", "אין דם").
#   K7 – כל התוויות עוברות את מצפן הכיוונים (direction_check.scan_text) בלי FAIL.
#   K8 – אימות לשון: lashon_ref של כל תפקיד מול data/lashon_verified.json (מה שאינו שם – "לא אומת", אינו מעכב).
# אינו משנה את המודל ואינו נוגע בשום קובץ במאגר.
import os, sys, re, json, colorsys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import direction_check as dc

FALLBACK = {'mizbeach': [-86.17, -55.83, 20.83, 51.17], 'yesod': [-87.0, -55.0, 20.0, 52.0], 'kevesh': [-79.0, -63.0, -10.0, 21.64],
            'heichal': [-192.0, -131.0, 35.0, 55.0], 'ulam': [-131.6, -108.4, -5.6, 95.6], 'mitbach': [-87.0, -55.0, 60.0, 84.0],
            'tabaot': [-83.55, -57.45, 62.95, 80.55], 'kiyor': [-102.73, -97.27, 8.27, 13.73], 'menorah': [-161.28, -160.72, 36.67, 38.33],
            'shulchan': [-162.0, -160.0, 52.0, 53.0], 'mzahav': [-157.42, -156.58, 44.58, 45.42], 'maalotUlam': [-109.0, -88.0, 15.0, 75.0],
            'heichalDoor': [-131.3, -125.0, 35.0, 55.0]}
VILNA = "'BAW Vilna', 'BA Vilna', 'FreeSerif', serif"


def load(p): return json.load(open(os.path.join(ROOT, p) if not os.path.isabs(p) else p, encoding='utf-8'))


def kevesh_slots(kb, n=9):
    """מקומות לתשעת המעלים: מחצי הכבש ולמטה (y קטן – רגלי הכבש בדרום), במערבו (x קטן ממרכז הכבש)."""
    cx = (kb[0] + kb[1]) / 2; ymid = (kb[2] + kb[3]) / 2
    xs = [kb[0] + (cx - kb[0]) * f for f in (0.22, 0.52, 0.82)]
    ys = [kb[2] + (ymid - kb[2]) * f for f in (0.15, 0.5, 0.85)]
    return [[round(x, 2), round(y, 2)] for y in reversed(ys) for x in xs][:n]


def place(roles, stations, B):
    out = []; slots = kevesh_slots(B['kevesh']); k = 0
    for r in roles:
        r = dict(r)
        if r.get('text_only'): r['pos'] = None
        elif r.get('carrier'): r['pos'] = slots[k]; k += 1
        else:
            st = stations.get(r['station'])
            r['pos'] = [round(st[0], 2), round(st[1], 2)] if st else None
        out.append(r)
    return out


def red_colors(svg_text):
    """צבעים אדומים ב-SVG (גוון 0–20° או 340–360°, רוויה מעל 0.45, בהירות 0.12–0.7) – לבדיקת "אין דם"."""
    bad = set()
    for h in re.findall(r'#([0-9a-fA-F]{6})\b', svg_text):
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
        if (hh * 360 < 20 or hh * 360 > 340) and ss > 0.45 and 0.12 < ll < 0.7: bad.add('#' + h)
    return sorted(bad)


def blood_words(texts):
    out = []
    for t in texts:
        for m in re.finditer(r'(?<![א-ת])ו?ה?דם(?![א-ת])', t):
            if not re.search(r'(?:בלי|אין|ללא|לא)\s+$', t[max(0, m.start() - 6):m.start()]): out.append(t)
    return out


def checks(roles, B, reg, verified, svg_text, texts):
    res = []
    def add(cid, ok, name, detail, src, status=None):
        res.append(dict(id=cid, status=status or ('PASS' if ok else 'FAIL'), name=name, detail=detail, source=src))
    carriers = [r for r in roles if r.get('carrier')]
    add('K1', len(roles) == 13 and len(carriers) == 9 and len({r['n'] for r in roles}) == 13, 'שלושה עשר כהנים: 4 עבודות ו-9 מעלי אברים',
        '%d תפקידים, %d מעלים' % (len(roles), len(carriers)), 'תמיד ג,א (רשימת תשעת החלקים – אומת); יומא ב,ג ("שלשה עשר כהנים זכו בו" – אומת); יומא ב,ה ("תמיד קרב בתשעה" – אומת; T-333)')
    sh = next(r for r in roles if r['id'] == 'shochet')
    st, got, want, txt, _ = dc.judge_point(reg, B, {'rule': 'R02'}, sh['pos'], 'shechita_shachar')
    add('K2', st == 'OK', 'השוחט – קרן צפונית מערבית (של שחר)', 'נמצא %s; %s' % (got, txt), 'תמיד ד,א (אומת: "של שחר היה נשחט על קרן צפונית מערבית")')
    zr = next(r for r in roles if r['id'] == 'zorek')
    zr_drawn = 'data-role="zorek"' in svg_text
    add('K3', zr['pos'] is None and not zr_drawn, 'הזורק – בלי מקום, חץ או סימון', 'pos=%s; מסומן בשרטוט: %s' % (zr['pos'], 'כן' if zr_drawn else 'לא'),
        'החלטת מיכאל – אין דם; avoda_path: zrika text_only')
    kb = B['kevesh']; kcx = (kb[0] + kb[1]) / 2; kmy = (kb[2] + kb[3]) / 2
    bad = [r['he'] for r in carriers if not (r['pos'] and r['pos'][0] < kcx and kb[2] <= r['pos'][1] <= kmy and kb[0] <= r['pos'][0])]
    add('K4', not bad, 'תשעת המעלים – מחצי כבש ולמטה במערבו', ('מחוץ למקום: ' + ', '.join(bad)) if bad else
        'כולם בין x=%.1f ל-%.1f (מרכז הכבש %.1f) ובין y=%.1f ל-%.1f (חצי הכבש %.1f)' % (kb[0], kcx, kcx, kb[2], kmy, kmy), 'תמיד ד,ג (אומת: "הלכו ונתנום מחצי כבש ולמטה במערבו ומלחום")')
    hb = B['heichal']; inner = [r for r in roles if r['id'] in ('dishun_pnimi', 'menorah')]
    ins = all(r['pos'] and hb[0] <= r['pos'][0] <= hb[1] and hb[2] <= r['pos'][1] <= hb[3] for r in inner)
    mn = next(r for r in inner if r['id'] == 'menorah')
    msd = dc.side_of(mn['pos'], dc.center(hb), 'ns')[0] if mn['pos'] else None
    add('K5', ins and msd == 'דרום', 'מדשן מזבח הפנימי ומדשן המנורה – בהיכל; המנורה בדרום', 'בהיכל: %s; צד המנורה: %s' % ('כן' if ins else 'לא', msd),
        'תמיד ג,ט; שמות כו,לה; רשם הכיוונים D12')
    reds = red_colors(svg_text); bw = blood_words(texts)
    add('K6', not reds and not bw, 'אין דם – אין אדום בשרטוט ואין "דם" אלא בשלילה', 'צבעים אדומים: %s; מילים: %s' % (reds or 'אין', bw[:2] or 'אין'), 'החלטת מיכאל (אין דם)')
    fails = []
    for t in texts: fails += [x for x in dc.scan_text(t, reg, 'payis_roles', path='/text') if x['status'] == 'FAIL']
    add('K7', not fails, 'תוויות השרטוט מול מצפן הכיוונים', ('%d FAIL: ' % len(fails) + fails[0]['text'][:80]) if fails else '0 FAIL ב-%d תוויות' % len(texts), 'data/directions.json')
    nv = sorted({r['lashon_ref'] for r in roles if dc.norm_ref(r['lashon_ref']) not in verified})
    add('K8', True, 'אימות לשון', ('לא אומת: ' + ', '.join(nv)) if nv else 'כל lashon_ref רשומים ב-lashon_verified.json', 'data/lashon_verified.json',
        status='INFO' if nv else 'PASS')
    return res


def draw(roles, B, meta, ver, out_svg, out_png):
    from drawlib import SVG, COL, esc, to_png
    W, H = 1920, 1080
    sv = SVG(W, H); sv.ff = VILNA
    X0, X1, Y0, Y1 = -172.0, -44.0, -16.0, 92.0
    s = min(1080 / (X1 - X0), 860 / (Y1 - Y0)); ox, oy = 40, 175
    def P(x, y): return ox + (x - X0) * s, oy + (Y1 - y) * s
    def R(b, **k):
        x1, y1 = P(b[0], b[3]); x2, y2 = P(b[1], b[2]); sv.rect(x1, y1, x2 - x1, y2 - y1, **k)
    texts = []
    def T(x, y, t, *a, **k): texts.append(t); sv.text(x, y, t, *a, **k)
    GOLD, INK, STONE, BLUE = '#c4962a', COL['ink'], COL['stone'], '#2a4a8c'
    sv.add('<text x="%d" y="78" font-size="58" fill="%s" text-anchor="middle" direction="rtl" font-family="%s" letter-spacing="0.2em">%s</text>' % (
        W / 2, INK, esc(VILNA), esc(meta['title'])))
    texts.append(meta['title'])
    sub = 'מי עומד איפה – תמיד של שחר · כל עיגול ממוספר הוא כהן (3.5 אמות, יחף, בבגדי כהונה – כאן מלמעלה, בלי פנים) · אין דם · מודל %s' % ver
    T(W / 2, 122, sub, 21, COL['grey'], 'middle')
    # רקע: העזרה, האולם, ההיכל, המזבח, הכבש, בית המטבחיים
    sv.rect(*P(X0, Y1), (X1 - X0) * s, (Y1 - Y0) * s, fill=COL['paper'], stroke=COL['grey'], sw=1)
    for k, fill, lab in [('ulam', COL['stone2'], 'האולם'), ('heichal', COL['stone2'], 'ההיכל'), ('maalotUlam', '#e4d9c2', ''), ('mitbach', '#e4d9c2', 'בית המטבחיים'),
                         ('yesod', STONE, ''), ('mizbeach', '#cbb991', 'המזבח'), ('kevesh', '#d9c8a0', 'הכבש')]:
        if k not in B: continue
        b = [max(B[k][0], X0), min(B[k][1], X1), max(B[k][2], Y0), min(B[k][3], Y1)]
        R(b, fill=fill, stroke=COL['grey'], sw=1.2)
        if lab:
            cx, cy = P((b[0] + b[1]) / 2, b[3]); T(cx, cy + 24, lab, 19, COL['grey'], 'middle', 'bold')
    for k, lab, dy in [('kiyor', 'הכיור', 22), ('menorah', 'המנורה', 22), ('shulchan', 'השולחן', -12), ('mzahav', 'מזבח הזהב', -14)]:
        if k in B:
            cx, cy = P(*dc.center(B[k])); sv.circle(cx, cy, 4, COL['bronze'])
            T(cx - (34 if k in ('mzahav', 'menorah') else 0), cy + dy, lab, 14, COL['bronze'], 'middle')
    # חצי הכבש ולמטה במערבו – אזור מקווקו
    kb = B['kevesh']; kcx = (kb[0] + kb[1]) / 2; kmy = (kb[2] + kb[3]) / 2
    R([kb[0], kcx, kb[2], kmy], fill='none', stroke=GOLD, sw=2.5, dash='7,5')
    lx, ly = P(kcx, kb[2]); T(lx, ly + 26, '"מחצי כבש ולמטה במערבו" (תמיד ד,ג)', 17, INK, 'middle', 'bold')
    # מקום השחיטה – רק המקום
    sh = next(r for r in roles if r['id'] == 'shochet')
    px, py = P(*sh['pos']); sv.add('<circle cx="%.1f" cy="%.1f" r="26" fill="none" stroke="%s" stroke-width="2" stroke-dasharray="5,4"/>' % (px, py, INK))
    T(px, py - 34, 'מקום השחיטה – קרן צפונית מערבית', 16, INK, 'middle')
    # הכהנים: עיגול זהב ממוספר (אין צורה של פנים)
    for r in roles:
        if not r['pos']: continue
        x, y = P(*r['pos']); rr, fs = (10, 12) if r.get('carrier') else (15, 17)
        sv.add('<g data-role="%s"><circle cx="%.1f" cy="%.1f" r="%d" fill="%s" stroke="%s" stroke-width="2"/>'
               '<text x="%.1f" y="%.1f" font-size="%d" text-anchor="middle" fill="#fff" font-weight="bold">%d</text></g>' % (
                   r['id'], x, y, rr, GOLD, INK, x, y + fs * 0.36, fs, r['n']))
    # שושנת רוחות
    rx, ry = 95, 1000
    sv.line(rx, ry - 40, rx, ry + 40, INK, 2); sv.line(rx - 40, ry, rx + 40, ry, INK, 2)
    for t, x, y in [('צפון', rx, ry - 48), ('דרום', rx, ry + 62), ('מזרח', rx + 68, ry + 6), ('מערב', rx - 68, ry + 6)]: T(x, y, t, 16, INK, 'middle', 'bold')
    # לוח: שלושה עשר התפקידים
    xr = W - 40; y = 205
    T(xr, y, 'באו והפיסו – מי זוכה במה', 30, INK, 'right', 'bold'); y += 18
    T(xr, y + 22, meta['count_short'], 16, COL['grey'], 'right'); y += 64
    for r in roles:
        sv.add('<circle cx="%.1f" cy="%.1f" r="14" fill="%s" stroke="%s" stroke-width="1.5"/>' % (xr - 14, y - 7, GOLD if r['pos'] else COL['paper'], INK))
        sv.text(xr - 14, y - 1, str(r['n']), 16, '#fff' if r['pos'] else INK, 'middle', 'bold')
        if r.get('carrier'):
            T(xr - 40, y, r['he'] + ' – לכבש', 21, INK, 'right', 'bold'); y += 33
        else:
            T(xr - 40, y, r['he'], 22, INK, 'right', 'bold')
            T(xr - 40, y + 23, r['what'] + ' (' + r['ref'] + ')', 15, COL['grey'] if r['pos'] else BLUE, 'right'); y += 56
    y += 8
    for line in meta['notes']:
        T(xr, y, line, 16, INK, 'right'); y += 25
    T(W / 2, H - 22, 'הזורק (2) – נזכר בשמו בלבד, בלי מקום ובלי סימון · השוחט – רק המקום · מקומות: data/avoda_path.json ומן המודל · כלי: tools/payis_roles.py', 17, COL['grey'], 'middle')
    sv.save(out_svg, None)
    svg_text = open(out_svg, encoding='utf-8').read()
    return svg_text, texts


def main(a):
    def arg(k, d=None): return a[a.index(k) + 1] if k in a else d
    out = arg('--out', os.path.join(ROOT, 'work', 'payis_roles')); os.makedirs(out, exist_ok=True)
    reg = dc.load_registry()
    meta = load(arg('--roles', 'data/payis_roles.json'))
    B = dict(FALLBACK)
    if arg('--objects'): B.update({k: v for k, v in load(arg('--objects')).items() if not k.startswith('__')})
    elif arg('--blend'): B.update({k: v for k, v in dc.model_bounds_bpy(arg('--blend')).items() if not k.startswith('__')})
    stations = {s['key']: s['pos'] for s in load('data/avoda_path.json').get('stations', []) if s.get('pos')}
    roles = place(meta['roles'], stations, B)
    vp = os.path.join(ROOT, 'data', 'lashon_verified.json')
    verified = {dc.norm_ref(k) for k in (json.load(open(vp, encoding='utf-8')).get('refs', {}) if os.path.exists(vp) else {})}
    ver = open(os.path.join(ROOT, 'models', 'VERSION')).read().strip() if os.path.exists(os.path.join(ROOT, 'models', 'VERSION')) else '?'
    meta = dict(meta, count_short='שלושה עשר כהנים – תמיד ג,א; יומא ב,ג ("שלשה עשר כהנים זכו בו")',
                notes=['תשעת המעלים נותנים את האברים, הסולת, החביתין והיין', 'מחצי הכבש ולמטה במערבו, ומולחים אותם (תמיד ד,ג).',
                       'אחר כך יורדים ללשכת הגזית לקרות את שמע.'])
    svg_p = os.path.join(out, 'payis_roles.svg'); png_p = os.path.join(out, 'payis_roles.png')
    svg_text, texts = draw(roles, B, meta, ver, svg_p, png_p)
    ch = checks(roles, B, reg, verified, svg_text, texts)
    from drawlib import to_png
    to_png(svg_p, png_p)
    json.dump(dict(tool='payis_roles', model=ver, roles=[{k: r.get(k) for k in ('n', 'id', 'he', 'what', 'station', 'pos', 'ref', 'lashon_ref', 'text_only', 'carrier')} for r in roles]),
              open(os.path.join(out, 'roles_tour.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(dict(tool='payis_roles', model=ver, checks=ch), open(os.path.join(out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for c in ch: print(c['status'], c['id'], c['name'], '|', c['detail'][:110], '|', c['source'])
    fails = sum(c['status'] == 'FAIL' for c in ch)
    print('FAIL:', fails, '→', out)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
