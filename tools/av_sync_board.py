#!/usr/bin/env python3
# av_sync_board.py – "לוח קול-תמונה": בודק את האנימטיק/הסרט מול מפת הקול (הממציא, סבב לילה טו, 9.12.2026).
#
# קורא וידאו (אנימטיק או סרט, למשל T-363_tamid_animatic_temp_track_v1.mp4), את רמזי הקול (data/sound_map_cues.json)
# ואת לוח הקריינות (data/narration_schedule_tamid_v1.json – schedule_after_retime), ודוגם את הווידאו ב-2 פריימים לשנייה.
# בדיקות (FAIL רק על הפרת החלטה מחייבת; השאר WARN/INFO):
#   V1 "אין דם" (החלטת מיכאל; השחיטה והזריקה – כתובית/שקט בלבד, ראה tamid_film_plan): בכל פריים בחלונות השקט של
#      תחנות shechita/zrika – שיעור הפיקסלים האדומים-רוויים (גוון 345°–10°, רוויה >0.55, בהירות >0.2) עד 0.3% – אחרת FAIL.
#      בשאר הסרט – WARN מעל 2% (אש המערכה כתומה, גוון 15°–45°, ואינה נספרת).
#   V2 קול חזק (level ≥4) או שקט – הפריים בזמנו שייך לשוט של אותה תחנה (לפי לוח הקריינות) – WARN אם לא.
#   V3 פריים קפוא: אותה תמונה (הפרש ממוצע < 0.4/255) יותר מ-6 שניות – WARN (באנימטיק מותר; בסרט הסופי – לתקן).
#   V4 פריים שחור או ריק (בהירות ממוצעת < 6/255) – WARN.
#   V5 אורך הווידאו מכסה את הרמז האחרון (תקיעה שלישית של השיר) – WARN אם קצר יותר (הצליל ייחתך; תמיד ז,ג – תקיעה על כל פרק).
# פלט: work/av_sync/report.json, board.svg/png – גיליון אריחים: לכל רמז מרכזי הפריים בזמנו, התווית והמקור, ופס זמן של
#      שיעור האדום עם חלונות השקט מוצללים.
# שימוש: python3 -I tools/av_sync_board.py --video V.mp4 [--cues ...] [--schedule ...] [--out work/av_sync] [--no-png]
# קוד יציאה 1 אם יש FAIL.
import os, sys, json, argparse, subprocess, base64, html
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
FPS = 2
W, H = 256, 144
NO_BLOOD_STATIONS = ('shechita', 'zrika')
RED_FAIL, RED_WARN = 0.003, 0.02
FONT = "'BAW Vilna', 'BA Vilna', 'DejaVu Sans', sans-serif"


def frames(video):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-i', video, '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def red_ratio(f, solid=False):
    x = f.astype(np.float32) / 255.0
    mx, mn = x.max(axis=2), x.min(axis=2)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, (60 * ((g - b) / d)) % 360, np.where(mx == g, 60 * ((b - r) / d) + 120, 60 * ((r - g) / d) + 240))
    red = ((h >= 345) | (h <= 10)) & (s > 0.55) & (mx > 0.2)
    if solid:
        # T-374: רק כתם אדום "מלא" – פיקסל שכל 8 שכניו אדומים (שחיקה 3×3). קווים דקים – חוט הסיקרא (מידות ג,א)
        # ופסי האבנט (שש ותכלת וארגמן ותולעת שני) – נעלמים; שלולית או כתם נשארים.
        e = red.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                e[1:-1, 1:-1] &= red[1 + dy:red.shape[0] - 1 + dy, 1 + dx:red.shape[1] - 1 + dx]
        e[0, :] = e[-1, :] = False; e[:, 0] = e[:, -1] = False
        red = e
    return float(red.mean())


def station_at(sched, t):
    """התחנה שהחלון שלה מכיל את t (window של המשפט בלוח)."""
    for x in sched:
        w0, w1 = x['window']
        if w0 <= t < w1: return x['key'], x['shot']
    return None, None


def jpg_b64(f):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-i', '-',
                        '-frames:v', '1', '-q:v', '4', '-f', 'mjpeg', '-'], input=f.tobytes(), capture_output=True, check=True)
    return base64.b64encode(r.stdout).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--cues', default=os.path.join(ROOT, 'data', 'sound_map_cues.json'))
    ap.add_argument('--schedule', default=os.path.join(ROOT, 'data', 'narration_schedule_tamid_v1.json'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'work', 'av_sync'))
    ap.add_argument('--no-png', action='store_true')
    ap.add_argument('--mode', choices=['tamid', 'trailer'], default='tamid',
                    help='trailer (T-374): אין רמזי קול בזמני הטריילר – V1 בחלונות השוטים של השחיטה/הזריקה (--titles), או בכל הסרט; V2/V5 מדולגים')
    ap.add_argument('--titles', help='trailer: קובץ הכותרות של build_trailer ([t0, a, b, כותרת, מקור]; חלון 5.5 ש׳)')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cues = json.load(open(a.cues, encoding='utf-8'))['cues']
    sched = json.load(open(a.schedule, encoding='utf-8'))['suggested_timing']['schedule_after_retime']
    F = frames(a.video)
    dur = len(F) / FPS
    reds = [red_ratio(f, solid=True) for f in F]       # V1 – כתם אדום מלא (T-374)
    reds_raw = [red_ratio(f) for f in F]               # V1b ופס הזמן – כל פיקסל אדום
    checks = []
    add = lambda **k: checks.append(k)

    blood = [(c['t0'], max(c['t1'], c['t0'] + 0.5), c['id']) for c in cues if c['kind'] == 'שקט' and c['station'] in NO_BLOOD_STATIONS]
    if a.mode == 'trailer':
        cues = []
        if a.titles:
            T = json.load(open(a.titles, encoding='utf-8'))
            # v28 (לילה כא): שוט תמונה חיצונית {"t0","image",...} – נבדק לפי שם התמונה (gpt / image)
            T = [[w['t0'], w.get('gpt') or os.path.basename(w.get('image', '')), ''] if isinstance(w, dict) else w for w in T]
            blood = [(float(w[0]), float(w[0]) + 5.5, w[1] + '/' + w[2]) for w in T
                     if any(k in (w[1] + w[2]).lower() for k in ('shechita', 'zrika', 'dam_', 'kabala', 'haktar_dam'))]
        else:
            blood = [(0.0, dur + 1.0, 'trailer_all')]
    for t0, t1, cid in blood:
        idx = [i for i in range(len(F)) if t0 <= i / FPS < t1]
        worst = max((reds[i] for i in idx), default=0)
        add(id='V1', cue=cid, name='אין דם בחלון השחיטה/הזריקה', status='PASS' if worst <= RED_FAIL else 'FAIL',
            detail=f'שיעור אדום מרבי {worst*100:.2f}% ב-{len(idx)} פריימים ({t0:.1f}–{t1:.1f} ש׳)', source='החלטת מיכאל: אין דם')
    hot = [(i / FPS, r) for i, r in enumerate(reds_raw) if r > RED_WARN and not any(t0 <= i / FPS < t1 for t0, t1, _ in blood)]
    add(id='V1b', name='אדום רווי מחוץ לחלונות השקט', status='WARN' if hot else 'PASS',
        detail=('%d פריימים, למשל ' % len(hot) + ', '.join(f'{t:.1f}ש׳ {r*100:.1f}%' for t, r in hot[:5])) if hot else 'אין',
        source='החלטת מיכאל: אין דם')

    key = [c for c in cues if (int(c.get('level', 0)) >= 4 or c['kind'] == 'שקט') and not c.get('in_narration')]
    tiles = []
    for c in key:
        t = min(c['t0'] + min(0.5, (c['t1'] - c['t0']) / 2), dur - 1 / FPS)
        st, shot = station_at(sched, t)
        ok = st == c['station']
        add(id='V2', cue=c['id'], name='הפריים בזמן הקול שייך לתחנה', status='PASS' if ok else 'WARN',
            detail=f"t={t:.2f}: רמז {c['station']} / תמונה {st} ({shot})", source=c.get('source', ''))
        tiles.append((c, t, st, shot, ok, F[int(t * FPS)]))

    run, longest = 0, (0, 0)
    for i in range(1, len(F)):
        same = np.abs(F[i].astype(np.int16) - F[i - 1]).mean() < 0.4
        run = run + 1 if same else 0
        if run > longest[0]: longest = (run, (i - run) / FPS)
    frz = longest[0] / FPS
    add(id='V3', name='פריים קפוא מעל 6 ש׳', status='WARN' if frz > 6 else 'PASS', detail=f'הרצף הארוך ביותר {frz:.1f} ש׳ מ-{longest[1]:.1f}')
    dark = [i / FPS for i, f in enumerate(F) if f.mean() < 6]
    add(id='V4', name='פריים שחור', status='WARN' if dark else 'PASS', detail=f'{len(dark)} פריימים' + (f' (ראשון {dark[0]:.1f}ש׳)' if dark else ''))
    last = max((c['t1'] for c in cues), default=0.0)
    if a.mode == 'trailer': add(id='V5', name='הווידאו מכסה את הרמז האחרון', status='INFO', detail='טריילר – אין רמזי קול מפת הקול')
    else: add(id='V5', name='הווידאו מכסה את הרמז האחרון', status='PASS' if dur + 0.5 >= last else 'WARN',
        detail=f'וידאו {dur:.2f} ש׳, רמז אחרון מסתיים ב-{last:.2f}')

    # גיליון
    cols, tw, th = 4, 384, 216
    rows = (len(tiles) + cols - 1) // cols
    BW, top, cap = cols * (tw + 24) + 24, 110, 74
    stripH = 150
    BH = top + rows * (th + cap + 20) + stripH + 60
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{BW}" height="{BH}" font-family="{FONT}">',
         f'<rect width="{BW}" height="{BH}" fill="#14110d"/>',
         f'<text x="{BW-24}" y="52" fill="#e8d9b0" font-size="34" font-weight="bold" direction="rtl" text-anchor="start" letter-spacing="0.2em">לוח קול–תמונה · תמיד של שחר</text>',
         f'<text x="{BW-24}" y="88" fill="#b8a888" font-size="18" direction="rtl" text-anchor="start">{html.escape(os.path.basename(a.video))} · {dur:.1f} ש׳ · {len(tiles)} רמזים מרכזיים (קול חזק או שקט) · ירוק = התמונה מאותה תחנה</text>']
    for k, (c, t, st, shot, ok, f) in enumerate(tiles):
        col, row = k % cols, k // cols
        x = BW - 24 - (col + 1) * (tw + 24) + 24
        y = top + row * (th + cap + 20)
        o.append(f'<image x="{x}" y="{y}" width="{tw}" height="{th}" xlink:href="data:image/jpeg;base64,{jpg_b64(f)}"/>')
        col_c = '#6fbf73' if ok else '#e0a040'
        o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" fill="none" stroke="{col_c}" stroke-width="3"/>')
        o.append(f'<text x="{x+tw-6}" y="{y+th+24}" fill="#efe4c8" font-size="17" direction="rtl" text-anchor="start">{t:.1f} ש׳ · {html.escape(c["label"][:32] + ("…" if len(c["label"]) > 32 else ""))}</text>')
        o.append(f'<text x="{x+tw-6}" y="{y+th+48}" fill="#a8987a" font-size="14" direction="rtl" text-anchor="start">{html.escape((c.get("source") or "")[:40])}</text>')
        o.append(f'<text x="{x+6}" y="{y+th+48}" fill="{col_c}" font-size="13">{html.escape(str(shot))}</text>')
    sy = BH - stripH - 30
    o.append(f'<text x="{BW-24}" y="{sy-10}" fill="#e8d9b0" font-size="18" direction="rtl" text-anchor="start">שיעור אדום רווי לאורך הסרט (סף FAIL {RED_FAIL*100:.1f}% בחלונות השקט המוצללים; סף WARN {RED_WARN*100:.0f}%)</text>')
    sx0, sx1 = 24, BW - 24
    X = lambda t: sx0 + (sx1 - sx0) * t / max(dur, 1)
    for t0, t1, cid in blood:
        o.append(f'<rect x="{X(t0):.1f}" y="{sy}" width="{X(t1)-X(t0):.1f}" height="{stripH-30}" fill="#4a4a52"/>')
    o.append(f'<rect x="{sx0}" y="{sy}" width="{sx1-sx0}" height="{stripH-30}" fill="none" stroke="#6a5f4a"/>')
    scale = (stripH - 30) / 0.05
    pts = ' '.join(f'{X(i/FPS):.1f},{sy+stripH-30-min(r,0.05)*scale:.1f}' for i, r in enumerate(reds))
    o.append(f'<polyline points="{pts}" fill="none" stroke="#d8c070" stroke-width="1.5"/>')
    yw = sy + stripH - 30 - RED_WARN * scale
    o.append(f'<line x1="{sx0}" x2="{sx1}" y1="{yw:.1f}" y2="{yw:.1f}" stroke="#e0a040" stroke-dasharray="6 4"/>')
    for s in range(0, int(dur) + 1, 20):
        o.append(f'<text x="{X(s):.1f}" y="{sy+stripH-10}" fill="#a8987a" font-size="13" text-anchor="middle">{s}</text>')
    o.append('</svg>')
    svg = os.path.join(a.out, 'board.svg')
    open(svg, 'w', encoding='utf-8').write('\n'.join(o))
    png = None
    if not a.no_png:
        from drawlib import to_png
        png = to_png(svg, os.path.join(a.out, 'board.png'))
    summ = {s: sum(1 for c in checks if c['status'] == s) for s in ('PASS', 'WARN', 'FAIL')}
    rep = {'tool': 'av_sync_board', 'video': os.path.basename(a.video), 'duration': round(dur, 2), 'fps_sampled': FPS,
           'summary': summ, 'checks': checks, 'red_ratio': [round(r, 5) for r in reds], 'outputs': {'svg': svg, 'png': png}}
    json.dump(rep, open(os.path.join(a.out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(summ, ensure_ascii=False))
    for c in checks:
        if c['status'] != 'PASS': print(c['id'], c['status'], c.get('cue', ''), c['detail'])
    return 1 if summ['FAIL'] else 0


if __name__ == '__main__':
    sys.exit(main())
