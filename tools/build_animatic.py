# build_animatic.py – T-266: אנימטיק "תמיד של שחר" מפריימי החווה (סוכן א, 8.12.2026).
# לכל תחנה מוצגת שני פריימים (<prefix>_<nn>_<key>_a / _b): Ken Burns עדין (זום 1.00→1.06) ומעבר רך מ-a ל-b בתוך התחנה,
# ובין התחנות xfade של 0.6 שניות. כותרת קטנה לכל תחנה: שם התחנה (BA Vilna, ריווח אותיות 0.2), מראה המקום כלשון התיאור
# ב-data/avoda_path.json (במילים שלנו – "לא אומת") ומראה המקום במסכת תמיד. כרטיס פתיחה קצר. בלי פסקול.
# שימוש:
#   python3 tools/build_animatic.py --frames <פריימים> --stations work/avoda_v38/avoda_path.json --out work/out/T-266.mp4 \
#          [--prefix T266] [--n 10] [--seg 3.6] [--fonts work/fonts] [--lut work/temple_film.cube]
# הגופן: BAVilna-Medium.ttf (או vilna-medium.ttf) ב---fonts – פרטי, לא במאגר. אם חסר – גופן מערכת עברי (DejaVu/Noto), ונרשם אזהרה.
# אין דם: תחנת "זריקה" (show=false) אינה נכנסת; אין כהן בהיכל – נבדק לפני הרינדור ב-shot_audit.
import argparse, json, os, subprocess, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ap = argparse.ArgumentParser()
ap.add_argument('--frames'); ap.add_argument('--stations'); ap.add_argument('--out'); ap.add_argument('--prefix', default='T266')
ap.add_argument('--n', type=int, default=10); ap.add_argument('--seg', type=float, default=3.6); ap.add_argument('--fonts', default='work/fonts')
ap.add_argument('--lut', default='work/temple_film.cube'); ap.add_argument('--title', default='תמיד של שחר')
# T-221 (v39): --timeline data/avoda_timeline.json – משך כל תחנה = film_end-film_start של ציר הזמן (לפחות --min-seg), במקום --seg קבוע
ap.add_argument('--timeline'); ap.add_argument('--no-text', action='store_true')  # בלי כותרות – כשגופן BA Vilna אינו במכולה (החלטת מיכאל: כותרות רק ב-BA Vilna)
ap.add_argument('--min-seg', type=float, default=3.0)
# T-231 (v41): --vtt player/narration_tamid_v1.he.vtt – כתוביות הקריינות: גרסה צרובה (--out, BA Vilna, ריווח 0.2) וגרסה עם מסלול
# כתוביות רך mov_text (<out>_soft.mp4); כרטיס התחנה עובר לראש הפריים. הזמנים ב-VTT יחסיים לתחילת התחנה הראשונה – מוזזים בכרטיס הפתיחה.
ap.add_argument('--vtt'); ap.add_argument('--reuse', action='store_true'); ap.add_argument('--vtt-offset', type=float)
# T-272: --insert <פריים>:<תחנה> – פריים לתחנה שבלי דימוי (למשל שתי הכתות, תחנה 3) – מוצג בחלון הכתובית שלה מעל השוט המארח
ap.add_argument('--insert', action='append', default=[]); ap.add_argument('--plan')
ap.add_argument('--subtitle', default='סדר העבודה – התחנות הראשונות, לפי מסכת תמיד'); ap.add_argument('--model', default='v38')
# T-307: --board data/film_board_t108.json – אנימטיק הסרט המלא: כל סצנה במשך שבלוח (seconds), פריימים מן הלוח (נמצאים ב---frames,
# רשימת תיקיות מופרדת בפסיק, חיפוש רקורסיבי; ברירת מחדל work/film_board/frames של film_board.py --fetch); כותרת סצנה BA Vilna ריווח 0.2;
# --scene-video 11=<mp4> – סצנה שכולה סרטון קיים; --scene-frames 6א=a.jpg,b.jpg – פריימים חדשים לפני פריימי הלוח.
ap.add_argument('--board'); ap.add_argument('--scene-video', action='append', default=[]); ap.add_argument('--scene-frames', action='append', default=[])
# T-330: --scene-insert 11@105.93=<png>:6 – תמונת-מסך (למשל מפת שלושה עשר הכהנים של payis_roles.py) בתוך סצנה שכולה סרטון, בשנייה
# הנתונה של הסרטון (לפני התחנה שאחריה), במשך הנתון; הסצנה מתארכת בהתאם (בלי LUT – זו גרפיקה, לא פריים מן המודל).
ap.add_argument('--scene-insert', action='append', default=[])
ap.add_argument('--board-shot', type=float, default=7.0); ap.add_argument('--board-max', type=int, default=6)
# T-377 (לילה יז): --no-intro – בלי כרטיס פתיחה: התחנה הראשונה מתחילה ב-0, כמו זמני הרמזים ב-data/sound_map_cues.json (הפסקול הזמני)
ap.add_argument('--no-intro', action='store_true')
# T-430 (לילה כא): --motion – כשיש פריים <תחנה>_c (מצלמה שנדחפה קדימה מ-b, shots/tf_v51_motion.json) – a→b→c בתוך התחנה
ap.add_argument('--motion', action='store_true')
A = ap.parse_args()
W, H, FPS, XF = 1280, 720, 25, 0.6
O = os.path.splitext(A.out)[0] + '_parts'; os.makedirs(O, exist_ok=True)
FONT = next((p for p in [os.path.join(A.fonts, n) for n in ('BAVilna-Medium.ttf', 'vilna-medium.ttf', 'ba-vilna-medium.ttf')] if os.path.exists(p)), None)
if not FONT:
    FONT = next(iter(glob.glob('/usr/share/fonts/**/NotoSansHebrew*.ttf', recursive=True) + glob.glob('/usr/share/fonts/**/DejaVuSans.ttf', recursive=True)))
    print('WARN: BA Vilna חסר – גופן מערכת', FONT)
import re
TOK = re.compile(r'[A-Za-z0-9]+(?:[.,:][0-9]+)*|.')
MIRROR = str.maketrans('()', ')(')
LUT = A.lut if A.lut and os.path.exists(A.lut) else None

def text_img(lines, path, bottom=True, top=False, band_alpha=90):
    """lines: (טקסט, גודל, אלפא, ריווח) – כל אות לחוד מימין לשמאל, ריווח 0.2 em (החלטת מיכאל)."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); out = []
    if A.no_text: im.save(path); return
    for txt, size, alpha, trk in lines:
        while True:
            f = ImageFont.truetype(FONT, size); tk = trk * size
            toks = TOK.findall(txt.translate(MIRROR))   # מספרים ואותיות לטיניות – יחידה אחת משמאל לימין; סוגריים במראה
            ws = [d.textlength(ch, font=f, direction='ltr' if ch[0].isascii() and ch[0].isalnum() else 'rtl', features=['-kern']) for ch in toks]
            if sum(ws) + tk * (len(toks) - 1) <= W - 140 or size <= 16: break
            size -= 1
        out.append((toks, f, size, alpha, ws, tk))
    tot = sum(o[2] * 1.45 for o in out)
    y0 = 40 if top else (H - 50 - tot if bottom else (H - tot) / 2)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    if bottom or top:  # רצועה כהה עדינה מאחורי הכותרת
        band = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(band).rectangle([0, 0, W, int(y0 + tot + 18)] if top else [0, int(y0 - 22), W, H], fill=(0, 0, 0, band_alpha))
        sh = Image.alpha_composite(sh, band.filter(ImageFilter.GaussianBlur(18))); ds = ImageDraw.Draw(sh)
    for txt, f, size, alpha, ws, tk in out:
        tw = sum(ws) + tk * (len(txt) - 1); x = (W - 60) if (top or (bottom and not CENTER[0])) else (W + tw) / 2
        for ch, wd in zip(txt, ws):
            x -= wd; ds.text((x + 2, y0 + 2), ch, font=f, fill=(0, 0, 0, int(200 * alpha / 255))); d.text((x, y0), ch, font=f, fill=(245, 236, 214, alpha)); x -= tk
        y0 += size * 1.45
    sh = sh.filter(ImageFilter.GaussianBlur(2)); Image.alpha_composite(sh, im).save(path)

CENTER = [False]
def run(c): subprocess.run(c, check=True)
def wrap(s, n=70):
    if len(s) <= n: return [s]
    cut = s.rfind(' ', 0, n); cut = cut if cut > 0 else n
    return [s[:cut], s[cut + 1:]][:2]

if A.board:   # T-307: אנימטיק הסרט המלא לפי לוח הסרט (data/film_board_t108.json) – ראה board_mode למטה
    import math, sys
    B = json.load(open(A.board, encoding='utf-8'))
    dirs = [d for d in (A.frames or 'work/film_board/frames').split(',') if d]
    def find(fn):
        if os.path.isabs(fn) and os.path.exists(fn): return fn
        for d in dirs:
            g = glob.glob(os.path.join(d, '**', os.path.basename(fn)), recursive=True)
            if g: return sorted(g)[-1]
        return None
    VID = dict(s.split('=', 1) for s in A.scene_video)
    EXTRA = {}
    for s in A.scene_frames:
        k, v = s.split('=', 1); EXTRA.setdefault(k, []).extend(v.split(','))
    lut = f"lut3d=file='{LUT}'," if LUT else ''
    segs, rep = [], []
    text_img([(A.title, 60, 255, 0.2), (A.subtitle, 26, 220, 0.2), ('אנימטיק – מודל ' + A.model, 20, 180, 0.2)], O + '/b_intro.png', bottom=False)
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x0d0b09:s={W}x{H}:r={FPS}:d=4', '-loop', '1', '-i', O + '/b_intro.png',
         '-filter_complex', '[1]format=rgba,fade=in:st=0.2:d=0.6:alpha=1[t];[0][t]overlay=shortest=1,format=yuv420p', '-t', '4', '-r', str(FPS), O + '/b00.mp4'])
    segs.append((O + '/b00.mp4', 4.0))
    for si, sc in enumerate(B['scenes'], 1):
        sec = float(sc['seconds']); out = O + '/b%02d.mp4' % si
        if sc['scene'] in VID:      # סצנה שכולה סרטון קיים (11 – אנימטיק התמיד)
            built = not (A.reuse and os.path.exists(out))
            if built:
                run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VID[sc['scene']], '-vf', f'scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p',
                     '-t', '%.3f' % sec, '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', out])
            ins = [x.split('=', 1) for x in A.scene_insert if x.split('@', 1)[0] == sc['scene']] if built else []
            inserted = []
            for spec, img in ins:     # T-330: תמונה בתוך הסרטון בנקודה t
                t = float(spec.split('@', 1)[1]); img, d = (img.rsplit(':', 1) + ['6'])[:2]; d = float(d)
                tmp = out[:-4] + '_ins.mp4'
                fc = (f'[0:v]trim=0:{t},setpts=PTS-STARTPTS[a];[0:v]trim=start={t},setpts=PTS-STARTPTS[c];'
                      f'[1:v]scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0xe9e1cc,'
                      f'fps={FPS},format=yuv420p,trim=0:{d},setpts=PTS-STARTPTS,fade=in:st=0:d=0.5,fade=out:st={d - 0.5}:d=0.5[b];'
                      '[a][b][c]concat=n=3:v=1:a=0,format=yuv420p[v]')
                run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', out, '-loop', '1', '-t', str(d + 0.2), '-i', img, '-filter_complex', fc, '-map', '[v]',
                     '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', tmp])
                os.replace(tmp, out); inserted.append(dict(at=t, image=os.path.basename(img), seconds=d))
            dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout)
            segs.append((out, dur)); rep.append(dict(scene=sc['scene'], title=sc['title'], seconds=round(dur, 2), video=os.path.basename(VID[sc['scene']]), inserts=inserted)); continue
        cand = EXTRA.get(sc['scene'], []) + [f['file'] for f in sc['frames']]
        fr = []
        for c in cand:
            p = find(c)
            if p and p not in fr: fr.append(p)
        k = max(1, min(len(fr), A.board_max, math.ceil(sec / A.board_shot)))
        fr = fr[:k]
        text_img([('%s. %s' % (sc['scene'], sc['title']), 34, 250, 0.2), (' · '.join(sc.get('sources', [])[:4]), 17, 210, 0.2)], O + '/bt%02d.png' % si, top=True, band_alpha=80)
        rep.append(dict(scene=sc['scene'], title=sc['title'], seconds=sec, frames=[os.path.basename(f) for f in fr]))
        if A.reuse and os.path.exists(out) and os.path.getsize(out) > 1000: segs.append((out, sec)); continue
        if not fr:   # אין פריים – כרטיס כהה עם הכותרת
            run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x0d0b09:s={W}x{H}:r={FPS}:d={sec}', '-loop', '1', '-i', O + '/bt%02d.png' % si,
                 '-filter_complex', '[1]format=rgba[t];[0][t]overlay=shortest=1,format=yuv420p', '-t', str(sec), out]); segs.append((out, sec)); continue
        d = (sec + (len(fr) - 1) * XF) / len(fr); n = int(d * FPS)
        ins, fc = [], []
        for j, p in enumerate(fr):
            ins += ['-loop', '1', '-t', '%.3f' % d, '-i', p]
            z0, dz, px = (1.0, 0.06, -24) if j % 2 == 0 else (1.06, -0.05, 24)
            fc.append(f"[{j}]{lut}scale={int(W*1.5)}:{int(H*1.5)},zoompan=z='{z0}+{dz}*on/{n}':x='iw/2-(iw/zoom/2)+{px}*on/{n}':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},trim=duration={d:.3f},setpts=PTS-STARTPTS[c{j}]")
        prev, t = 'c0', d
        for j in range(1, len(fr)):
            fc.append(f'[{prev}][c{j}]xfade=transition=fade:duration={XF}:offset={t - XF:.3f}[x{j}]'); prev = f'x{j}'; t += d - XF
        ti = len(fr); ins += ['-loop', '1', '-t', '%.3f' % sec, '-i', O + '/bt%02d.png' % si]
        fc.append(f'[{ti}]format=rgba,fade=in:st=0.4:d=0.6:alpha=1,fade=out:st={min(7.0, sec - 1.2):.2f}:d=0.8:alpha=1[tt];[{prev}][tt]overlay=shortest=1,format=yuv420p[v]')
        run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-t', '%.3f' % sec, '-r', str(FPS),
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', out])
        segs.append((out, sec)); print('סצנה', sc['scene'], '%.1f ש\'' % sec, len(fr), 'פריימים', flush=True)
    text_img([('סוף האנימטיק', 40, 240, 0.2), ('המידות לפי מסכת מידות, תמיד, יומא, זבחים והרמב"ם', 22, 210, 0.2)], O + '/b_end.png', bottom=False)
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x0d0b09:s={W}x{H}:r={FPS}:d=4', '-loop', '1', '-i', O + '/b_end.png',
         '-filter_complex', '[1]format=rgba,fade=in:st=0.3:d=0.6:alpha=1[t];[0][t]overlay=shortest=1,format=yuv420p', '-t', '4', '-r', str(FPS), O + '/b99.mp4'])
    segs.append((O + '/b99.mp4', 4.0))
    ins = sum([['-i', p] for p, _ in segs], []); fc = []; prev = '0:v'; t = segs[0][1]
    for i in range(1, len(segs)):
        fc.append(f'[{prev}][{i}:v]xfade=transition=fade:duration={XF}:offset={t - XF:.3f}[x{i}]'); prev = f'x{i}'; t = t - XF + segs[i][1]
    fc.append(f'[{prev}]fade=out:st={t - 0.8:.3f}:d=0.8,format=yuv420p[vo]')
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[vo]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '23',
         '-movflags', '+faststart', A.out])
    json.dump(dict(board=A.board, duration=round(t, 2), font=os.path.basename(FONT), lut=bool(LUT), scenes=rep), open(O + '/manifest.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('OK', A.out, os.path.getsize(A.out), 'bytes, %.1fs' % t, 'scenes', len(rep), 'font', os.path.basename(FONT), 'lut', bool(LUT))
    sys.exit(0)

D = json.load(open(A.stations, encoding='utf-8'))
_TL0 = {t['key']: t for t in json.load(open(A.timeline, encoding='utf-8'))['stations']} if A.timeline else {}
# T-447 (לילה כא): תחנה שבשעון מסומנת text_only (הזריקה) נכנסת ככרטיס טקסט בלבד – בלי תמונה ובלי קול (אין דם)
st = [s for s in D['stations'] if s.get('show') or _TL0.get(s['key'], {}).get('text_only')][:A.n]
segs = []
# כרטיס פתיחה
text_img([(A.title, 60, 255, 0.2), (A.subtitle, 26, 220, 0.2), ('אנימטיק – מודל ' + A.model, 20, 180, 0.2)], O + '/t_intro.png', bottom=False)
if not A.no_intro:
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x0d0b09:s={W}x{H}:r={FPS}:d=3', '-loop', '1', '-i', O + '/t_intro.png',
         '-filter_complex', '[1]format=rgba,fade=in:st=0.2:d=0.6:alpha=1[t];[0][t]overlay=shortest=1,format=yuv420p', '-t', '3', '-r', str(FPS), O + '/s00.mp4'])
    segs.append((O + '/s00.mp4', 3.0))
# T-300: --insert <פריים>:<n> לתחנה מוצגת (לא כתובית) – מחליף את פריימי התחנה (הראשון → a, השני → b), למשל שוט הפייס T-283 בתחנה 2
_PLAN_OV = {o['station_n'] for o in json.load(open(A.plan or 'data/tamid_film_plan.json', encoding='utf-8')).get('overlays', [])} if A.insert else set()
REPL = {}
for spec in list(A.insert):
    img, stn = spec.rsplit(':', 1)
    if int(stn) not in _PLAN_OV and any(x['n'] == int(stn) for x in st):
        REPL.setdefault(int(stn), []).append(img); A.insert.remove(spec)
TLD = {t['key']: t for t in json.load(open(A.timeline, encoding='utf-8'))['stations']} if A.timeline else {}
used = []
for k, s in enumerate(st, 1):
    if _TL0.get(s['key'], {}).get('text_only'):   # T-447: כרטיס טקסט (הזריקה) – רקע כהה, הטקסט במרכז
        tl = _TL0[s['key']]; seg = max(1.0, tl['film_end'] - tl['film_start'] + XF); out = O + '/s%02d.mp4' % k
        CENTER[0] = True
        text_img([(tl.get('card') or s['title'], 34, 240, 0.2)], O + '/t%02d.png' % k, bottom=False)
        CENTER[0] = False
        run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x0d0b09:s={W}x{H}:r={FPS}:d={seg:.3f}', '-loop', '1', '-i', O + '/t%02d.png' % k,
             '-filter_complex', f'[1]format=rgba,fade=in:st=0.35:d=0.4:alpha=1,fade=out:st={seg - 0.75:.3f}:d=0.4:alpha=1[t];[0][t]overlay=shortest=1,format=yuv420p',
             '-t', '%.3f' % seg, '-r', str(FPS), out])
        segs.append((out, seg)); used.append('card:' + s['key']); print('כרטיס טקסט', s['key'], '%.2f ש\'' % seg); continue
    base = '%s_%02d_%s' % (A.prefix, s['n'], s['key'])
    g = sorted(glob.glob(os.path.join(A.frames, '%s_%02d_*_a.jpg' % (A.prefix, s['n']))))   # המפתח בשם הקובץ יכול להיות מקוצר (kiyor/kiyor1)
    if g: base = os.path.basename(g[0])[:-6]
    a, b = os.path.join(A.frames, base + '_a.jpg'), os.path.join(A.frames, base + '_b.jpg')
    if not os.path.exists(a): a, b = b, a
    if not os.path.exists(a): print('חסר פריים לתחנה', s['n'], base); continue
    if not os.path.exists(b): b = a
    c = os.path.join(A.frames, base + '_c.jpg') if A.motion else None   # T-430 (לילה כא): פריים c – מצלמה שנדחפה קדימה מ-b
    c = c if c and os.path.exists(c) else None
    if s['n'] in REPL: a = REPL[s['n']][0]; b = (REPL[s['n']] + [a])[1]; print('תחנה %d – פריימים חלופיים:' % s['n'], os.path.basename(a), os.path.basename(b))
    seg = max(A.min_seg, TLD[s['key']]['film_end'] - TLD[s['key']]['film_start'] + XF) if s['key'] in TLD else A.seg
    n = int(seg * FPS)
    used += [os.path.basename(a), os.path.basename(b)]
    tamid = [x for x in s['src'] if x.startswith('תמיד')] or s['src'][:1]
    if A.vtt:   # עם קריינות – כרטיס מקוצר בראש הפריים; התיאור נשמע בקול ונכתב למטה
        text_img([('%d. %s' % (s['n'], s['title']), 28, 240, 0.2), (' · '.join(tamid), 16, 200, 0.2)], O + '/t%02d.png' % k, top=True, band_alpha=70)
    else:
        lines = [('%d. %s' % (s['n'], s['title']), 34, 255, 0.2)] + [(t, 21, 225, 0.05) for t in wrap(' '.join(x for x in re.split(r'(?<=\.)\s+', s['what']) if not x.startswith('במודל')))]   # T-389: הערת הפקה אינה מוצגת + [(' · '.join(tamid) + ' (לשון המשנה במילים שלנו – לא אומתה)', 17, 200, 0.05)]
        text_img(lines, O + '/t%02d.png' % k)
    lut = f"lut3d=file='{LUT}'," if LUT else ''
    SC = 1.5 if c else 2   # T-430: שלוש שכבות – הגדלה 1.5 (מהירות; מכולה של 2 מעבדים)
    z = lambda inp, lab, z0, dz, px: (f"[{inp}]{lut}scale={int(W*SC)}:{int(H*SC)},zoompan=z='{z0}+{dz}*on/{n}':x='iw/2-(iw/zoom/2)+{px}*on/{n}':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}[{lab}]")
    fc = ';'.join([z(0, 'A', 1.0, 0.06, -20), z(1, 'B', 1.03, 0.04, 20),
                   f"[A][B]blend=all_expr='A*(1-min(1,max(0,(N/{n}-0.40)/0.30)))+B*min(1,max(0,(N/{n}-0.40)/0.30))'[v]",
                   f'[2]format=rgba,fade=in:st=0.3:d=0.5:alpha=1,fade=out:st={seg-0.7}:d=0.5:alpha=1[t]', '[v][t]overlay,format=yuv420p'])
    if c:   # שלושה פריימים: a (דחיפה) → b (דחיפה 1.00→1.08) → c (המצלמה הקרובה, 1.00→1.05) – תנועה קדימה רציפה בקירוב
        e = lambda f0, f1: f"min(1,max(0,(N/{n}-{f0})/{f1 - f0}))"
        fc = ';'.join([z(0, 'A', 1.0, 0.05, -18), z(1, 'B', 1.0, 0.08, 0), z(3, 'C', 1.0, 0.05, 14),
                       f"[A][B]blend=all_expr='A*(1-{e(0.28, 0.42)})+B*{e(0.28, 0.42)}'[ab]",
                       f"[ab][C]blend=all_expr='A*(1-{e(0.62, 0.76)})+B*{e(0.62, 0.76)}'[v]",
                       f'[2]format=rgba,fade=in:st=0.3:d=0.5:alpha=1,fade=out:st={seg-0.7}:d=0.5:alpha=1[t]', '[v][t]overlay,format=yuv420p'])
        used.append(os.path.basename(c))
    out = O + '/s%02d.mp4' % k
    if A.reuse and os.path.exists(out) and os.path.getsize(out) > 1000:   # מכונה איטית – קטע שכבר נבנה בהרצה קודמת
        segs.append((out, seg)); continue
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-loop', '1', '-i', a, '-loop', '1', '-i', b, '-loop', '1', '-i', O + '/t%02d.png' % k,
         *(['-loop', '1', '-i', c] if c else []), '-filter_complex', fc, '-t', str(seg), '-r', str(FPS),
         *(['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18'] if c else []), out])
    segs.append((out, seg))
# שרשור עם xfade
ins = sum([['-i', p] for p, _ in segs], []); fc = []; prev = '0:v'; t = segs[0][1]
for i in range(1, len(segs)):
    off = t - XF; fc.append(f'[{prev}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]'); prev = f'x{i}'; t = off + segs[i][1]
fc.append(f'[{prev}]fade=out:st={t-0.6:.3f}:d=0.6,format=yuv420p[vo]')
OFF = A.vtt_offset if A.vtt_offset is not None else (0.0 if A.no_intro else segs[0][1] - XF)   # תחילת התחנה הראשונה בסרטון

def parse_vtt(path):
    def sec(x):
        h, m, r = x.split(':'); return int(h) * 3600 + int(m) * 60 + float(r)
    cues, blk = [], open(path, encoding='utf-8').read().replace('\r', '').split('\n\n')
    for b in blk:
        ls = [l for l in b.split('\n') if l.strip()]
        i = next((j for j, l in enumerate(ls) if '-->' in l), None)
        if i is None: continue
        a, b2 = ls[i].split('-->'); cues.append((sec(a.strip()), sec(b2.split()[0]), ' '.join(ls[i + 1:])))
    return cues

# T-272: פריימים לתחנות בלי דימוי – בחלון הכתובית שלהן (מתוך data/tamid_film_plan.json overlays)
inserts = []
if A.insert:
    P = json.load(open(A.plan or 'data/tamid_film_plan.json', encoding='utf-8'))
    for spec in A.insert:
        img, stn = spec.rsplit(':', 1)
        ov = next(o for o in P['overlays'] if o['station_n'] == int(stn))
        inserts.append((img, ov['at'] + OFF, ov['at'] + ov['dur'] + OFF, ov))
        text_img([('%d. %s' % (ov['station_n'], ov['title']), 28, 240, 0.2), (' · '.join(ov['refs']), 16, 200, 0.2)], O + '/ins%s.png' % stn, top=bool(A.vtt), band_alpha=70)
over_in, over_fc, n_in = [], [], len(segs)
cur = 'vo'
for j, (img, t0, t1, ov) in enumerate(inserts):
    d = t1 - t0; n = int(d * FPS); lut = f"lut3d=file='{LUT}'," if LUT else ''
    over_in += ['-loop', '1', '-t', '%.3f' % d, '-i', img, '-loop', '1', '-t', '%.3f' % d, '-i', O + '/ins%d.png' % ov['station_n']]
    a, b = n_in, n_in + 1; n_in += 2
    over_fc.append(f"[{a}]{lut}scale={W*2}:{H*2},zoompan=z='1.0+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},format=yuva420p,"
                   f"fade=in:st=0:d=0.5:alpha=1,fade=out:st={d-0.5:.3f}:d=0.5:alpha=1,setpts=PTS+{t0:.3f}/TB[i{j}]")
    over_fc.append(f"[{b}]format=rgba,fade=in:st=0.3:d=0.4:alpha=1,fade=out:st={d-0.6:.3f}:d=0.4:alpha=1,setpts=PTS+{t0:.3f}/TB[it{j}]")
    over_fc.append(f"[{cur}][i{j}]overlay=eof_action=pass[o{j}a];[o{j}a][it{j}]overlay=eof_action=pass[o{j}]"); cur = f'o{j}'
fc += over_fc
clean = os.path.splitext(A.out)[0] + '_clean.mp4' if A.vtt else A.out
fc[-1] = fc[-1]  # noqa
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, *over_in, '-filter_complex', ';'.join(fc), '-map', f'[{cur}]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '24',
     '-movflags', '+faststart', clean])
subs = []
if A.vtt:
    cues = parse_vtt(A.vtt)
    sv = os.path.splitext(A.out)[0] + '.he.vtt'
    ts = lambda x: '%02d:%02d:%06.3f' % (x // 3600, (x % 3600) // 60, x % 60)
    with open(sv, 'w', encoding='utf-8') as f:
        f.write('WEBVTT\n\n')
        for i, (a, b, txt) in enumerate(cues, 1): f.write('%d\n%s --> %s\n%s\n\n' % (i, ts(a + OFF), ts(b + OFF), txt))
    soft = os.path.splitext(A.out)[0] + '_soft.mp4'
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', clean, '-i', sv, '-map', '0:v', '-map', '1:s', '-c:v', 'copy', '-c:s', 'mov_text',
         '-metadata:s:s:0', 'language=heb', '-metadata:s:s:0', 'title=קריינות', '-movflags', '+faststart', soft])
    # צריבה: תמונת PNG לכל כתובית (BA Vilna, ריווח 0.2), מוצגת בחלון הזמן שלה
    CENTER[0] = True
    ci, cf, prev2 = [], [], '0:v'
    for i, (a, b, txt) in enumerate(cues, 1):
        pth = O + '/cue%02d.png' % i
        lines = [(l, 30, 250, 0.2) for l in wrap(txt, 58)]
        text_img(lines, pth, bottom=True, band_alpha=110)
        ci += ['-i', pth]
        cf.append(f"[{prev2}][{i}:v]overlay=enable='between(t,{a + OFF:.3f},{b + OFF:.3f})'[c{i}]"); prev2 = f'c{i}'
    cf[-1] = cf[-1].rsplit('[', 1)[0] + ',format=yuv420p[cv]'
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', clean, *ci, '-filter_complex', ';'.join(cf), '-map', '[cv]', '-c:v', 'libx264', '-preset', 'medium',
         '-crf', '25', '-movflags', '+faststart', A.out])
    subs = [sv, soft]
print('OK', A.out, os.path.getsize(A.out), 'bytes, %.1fs' % t, 'stations', len(segs) - 1, 'font', os.path.basename(FONT), 'lut', bool(LUT), 'subs', subs, 'inserts', len(inserts))
json.dump(dict(used=used, font=os.path.basename(FONT), lut=bool(LUT), duration=round(t, 2), vtt=A.vtt, vtt_offset=OFF, inserts=[i[0] for i in inserts]),
          open(O + '/manifest.json', 'w'), ensure_ascii=False)
