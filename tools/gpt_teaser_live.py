# -*- coding: utf-8 -*-
"""T-460 – טיזר GPT v2 "חי" (סוכן ה – במאי GPT, לילה כב, 9.12.2026; v4 – לילה כד: protect kohanim לצד mask_box, smoke_src).
במקום zoompan על שקופית (gpt_teaser.py v1), כל שוט מופק במנוע "תמונה חיה" tools/still_to_motion.py:
פרלקסה 2.5D לפי עומק MiDaS, הבהוב אש מקומי, גצים, עשן, קרני אור, אבק ורעד יד – לפי מפת אפקטים לכל תמונה
(shots/gpt_teaser_v2_live.json). בתמונות המנורה (K03, K13) – fire_soft: הבהוב עדין עם רצפה 0.9, כך שאף נר
מן השבעה אינו נעלם; אם המנוע תומך ב---protect menorah (T-462) – גם המנורה עצמה מוקפאת.
אחר כך: כותרת BA Vilna (ריווח 0.2) עם מקור, מעברי עמעום, כרטיס סיום, ופסקול temp_track_v2 שהשיר נופל על שוט הדוכן.
ה-LUT מוחל פעם אחת – בתוך still_to_motion. התמונות עצמן אינן במאגר (work/gpt, מן הדרייב תיקייה 04).
שימוש:
  python3 -I tools/gpt_teaser.py --live --imgs work/gpt --fonts work/fonts --lut work/temple_film.cube \
      --shots shots/gpt_teaser_v2_live.json --out work/t460/T-460_gpt_teaser_v2_live.mp4
"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1280, 720, 25
# v6 (סוכן ה, לילה כו; T-535): עטיפה ל-still_to_motion שמגבילה את מספר מקורות אור האש (firelight) – בלי דגל CLI במנוע
_S2M_WRAP = ("import sys; sys.path.insert(0, %r); import still_to_motion as S; _o = S.firelight_sources; _n = %d\n"
             "S.firelight_sources = lambda fm, img, disp, max_n=3, min_px=6: _o(fm, img, disp, max_n=min(max_n, _n), min_px=min_px)\n"
             "S.main(sys.argv[1:])")


_LTR = re.compile(r'[A-Za-z0-9](?:[A-Za-z0-9.\-/:]*[A-Za-z0-9])?')


def _runs(t):
    """T-493 (לילה כה): פירוק לרצפים – עברית תו-תו מימין לשמאל, ורצף לטיני/ספרות (GPT, T-460, 3.5) נשמר בסדר שמאל-לימין.
    בלי זה "GPT" צויר הפוך ("TPG") – כי כל תו הונח משמאל לקודמו."""
    out, i = [], 0
    for m in _LTR.finditer(t):
        out += [(ch, False) for ch in t[i:m.start()]]; out.append((m.group(0), True)); i = m.end()
    return out + [(ch, False) for ch in t[i:]]


def _run_w(d, s, f, trk):
    return sum(d.textlength(ch, font=f, features=['-kern']) for ch in s) + trk * (len(s) - 1)


def _track(d, t, f, x, y, fill, shadow=None):
    trk = 0.2 * f.size
    for s, ltr in _runs(t):
        if ltr:                                   # רצף לטיני: תופס את רוחבו משמאל ל-x ומצויר בתוכו משמאל לימין
            x -= _run_w(d, s, f, trk); xx = x
            for ch in s:
                if shadow is not None: shadow.text((xx + 2, y + 2), ch, font=f, fill=(0, 0, 0, 190))
                d.text((xx, y), ch, font=f, fill=fill); xx += d.textlength(ch, font=f, features=['-kern']) + trk
        else:
            x -= d.textlength(s, font=f, direction='rtl', features=['-kern'])
            if shadow is not None: shadow.text((x + 2, y + 2), s, font=f, fill=(0, 0, 0, 190))
            d.text((x, y), s, font=f, fill=fill)
        x -= trk
    return x


def _width(d, t, f):
    trk = 0.2 * f.size; rs = _runs(t)
    return sum(_run_w(d, s, f, trk) if l else d.textlength(s, font=f, direction='rtl', features=['-kern']) for s, l in rs) + trk * (len(rs) - 1)


TITLE_Y = {'bottom': H - 140, 'top': 56}
TITLE_FADE = (0.8, 0.8)        # כניסה מ-0.8 ש' (0.8 ש'), יציאה ב-D-1.6 (0.8 ש') – כמו ב-ffmpeg למטה


def title_box(med, sh, pos, pad=18):
    """T-603: תיבת הכותרת (פיקסלים ב-1280×720) – כולל שורת המקור והצל, עם שוליים."""
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    wmax = max(_width(d, sh['title'], ImageFont.truetype(med, 38)), _width(d, sh['src'], ImageFont.truetype(med, 23)))
    y0 = TITLE_Y[pos]; y1 = y0 + 38 * 1.55 + 23 * 1.55
    return (W - 74 - wmax - pad, y0 - pad, W - 74 + pad, y1 + pad)


def title_place(med, sh, rep_path, D):
    """T-603 (לילה כט): אם מרכז להבה נעה (torch_path_px בדוח המנוע) נכנס לתיבת הכותרת בזמן שהיא גלויה –
    הכותרת עולה לראש הפריים. מחזיר (מקום, מספר פריימים שבהם הלהבה בתוך התיבה במקום שנבחר)."""
    pts = []
    if sh.get('torch_path') and os.path.exists(rep_path):
        rp = json.load(open(rep_path, encoding='utf-8'))
        t0, t1 = TITLE_FADE[0], D - 1.6 + TITLE_FADE[1]
        pts = [(fr, x, y) for (fr, _i, x, y) in rp.get('torch_path_px') or [] if t0 * FPS <= fr <= t1 * FPS]
    res = {}
    for pos in (sh.get('title_pos', 'bottom'), 'top', 'bottom'):
        x0, y0, x1, y1 = title_box(med, sh, pos)
        res[pos] = len({fr for (fr, x, y) in pts if x0 <= x <= x1 and y0 <= y <= y1})
        if res[pos] == 0: return pos, 0
    pos = min(res, key=res.get); return pos, res[pos]


def remove_fill(src, rm, out, rep):
    """T-606 (לילה כט): patch_fill.py לפני still_to_motion; השופט (tex_diff/lum_diff/פשתן לבן) נכשל – SystemExit."""
    if not os.path.exists(out):
        cmd = [sys.executable, '-I', os.path.join(HERE, 'patch_fill.py'), '--img', src, '--out', out, '--boxes', rm['boxes'], '--report', rep]
        if rm.get('split'): cmd += ['--split', rm['split']]
        if rm.get('mode'): cmd += ['--mode', rm['mode']]
        if subprocess.run(cmd).returncode:
            raise SystemExit('FAIL T-606: patch_fill נכשל בשופט – ' + src)
    r = json.load(open(rep, encoding='utf-8'))
    if not r.get('ok'): raise SystemExit('FAIL T-606: ' + '; '.join(r.get('fails', [])))
    return out


def title_png(med, txt, src, path, pos='bottom'):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    y = TITLE_Y[pos]
    for t, size, a in ((txt, 38, 255), (src, 23, 210)):
        f = ImageFont.truetype(med, size)
        _track(d, t, f, W - 74, y, (245, 236, 214, a), ds)
        y += size * 1.55
    Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)), im).save(path)


def end_png(med, lines, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for i, (t, s) in enumerate(lines):
        f = ImageFont.truetype(med, s)
        x = (W + _width(d, t, f)) / 2
        _track(d, t, f, x, H / 2 - 60 + i * 95, (236, 214, 160, 255))
    im.convert('RGB').save(path)


def run_live(A):
    cfg = json.load(open(A.shots, encoding='utf-8'))
    shots = cfg['shots']; X = float(cfg.get('xfade', 1.0))
    med = os.path.join(A.fonts, 'vilna-medium.ttf')
    tmp = os.path.splitext(A.out)[0] + '_parts'; os.makedirs(tmp, exist_ok=True)
    s2m = os.path.join(HERE, 'still_to_motion.py')
    helptxt = subprocess.run([sys.executable, '-I', s2m, '--help'], capture_output=True, text=True).stdout
    has_protect = '--protect' in helptxt

    def one(i):
        sh = shots[i]; key = sh['img'] + ('_crop' if sh.get('crop') else '')
        raw = f'{tmp}/raw_{key}.mp4'; out = f'{tmp}/s{i:02d}.mp4'
        src = f"{A.imgs}/{sh['img']}.png"
        if sh.get('crop_tag'): key += '_' + sh['crop_tag']
        if sh.get('remove'):   # v9 (לילה כט; T-606): הסרת דמות/חפץ ב-patch_fill לפני התנועה; נכשל השופט – השוט נכשל
            src = remove_fill(src, sh['remove'], f'{tmp}/{key}_clean.png', f'{tmp}/rm_{key}.json')
        if sh.get('crop'):     # חיתוך (שברים 0–1) – להוציא מן הפריים פרט שנפסל (למשל שולחן בלי לחם הפנים)
            im = Image.open(src); x0, y0, x1, y1 = sh['crop']
            src = f'{tmp}/{key}.png'
            im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height))).save(src)
        raw = f'{tmp}/raw_{key}.mp4'
        if not os.path.exists(raw):
            cmd = [sys.executable, '-I', s2m, '--img', src, '--depth', 'midas',
                   '--move', sh['move'], '--amp', str(sh.get('amp', 1.0)), '--fx', ','.join(sh['fx']),
                   '--dur', str(sh['dur']), '--seed', str(i + 3), '--out', raw]
            if A.lut: cmd += ['--lut', A.lut]
            if sh.get('rays_src'): cmd += ['--rays_src', sh['rays_src']]
            prot = [p for p in sh.get('protect', '').split(',') if p]
            if sh.get('mask_box'):   # v3: תיבה ידנית למנורה (פיקסלים ב-1280×720) – הקפאה כגוף קשיח; ספירת הנרות – בעין (נרשם ב-'lamps_visual')
                import numpy as np
                m = np.zeros((H, W), np.uint8); x0, y0, x1, y1 = sh['mask_box']; m[y0:y1, x0:x1] = 255
                mp = f'{tmp}/mask_{key}.png'; Image.fromarray(m).save(mp); cmd += ['--mask_static', mp]
                prot = [p for p in prot if p != 'menorah']   # v4: המנורה כבר בתיבה הידנית; הכהנים – באיתור (T-474)
            if prot and has_protect:                          # v4 (T-485): protect kohanim / menorah,kohanim – גם יחד עם mask_box
                cmd += ['--protect', ','.join(prot)]
                if sh.get('kohanim_boxes'): cmd += ['--kohanim_boxes', sh['kohanim_boxes']]
                if 'kohanim' in prot: cmd += ['--kohanim_png', f'{tmp}/kohanim_{key}.png']
            if sh.get('smoke_src'): cmd += ['--smoke_src', sh['smoke_src']]   # v4 (T-477/T-485): מקור עמוד העשן
            for tp_ in sh.get('torch_path', []):              # v7 (לילה כז; T-544/T-547): אבוקה נעה – מסלול t:x:y[:d] בשברי התמונה (אחרי החיתוך)
                cmd += ['--torch_path', tp_]
            if sh.get('torch_nodraw'): cmd += ['--torch_nodraw']
            if sh.get('torch_amp'): cmd += ['--torch_amp', str(sh['torch_amp'])]
            if sh.get('torch_scale'): cmd += ['--torch_scale', str(sh['torch_scale'])]       # v8 (לילה כח; T-581): להבה קרובה גדולה יותר
            if sh.get('torch_reflect'): cmd += ['--torch_reflect', str(sh['torch_reflect'])] # v8: השתקפות ברצפה הרטובה
            if sh.get('torch_handle'): cmd += ['--torch_handle']                             # v8: מקל האבוקה
            lens = sh.get('lens', cfg.get('lens'))          # v3 (T-470): עדשה ואוויר – ערפל אווירי, הילה, ריקוד פילם
            if lens: cmd += ['--lens', lens]
            cmd += ['--report', f'{tmp}/rep_{key}.json']    # v3: דוח בדיקות לכל שוט (7 נרות, אין דם, עמוד העשן)
            if sh.get('firelight_src_max'):                 # v6 (T-535): מספר מקורות אור האש המרבי – דרך עטיפה, בלי לשנות את המנוע
                cmd = [sys.executable, '-I', '-c', _S2M_WRAP % (HERE, int(sh['firelight_src_max']))] + cmd[3:]
            r = subprocess.run(cmd)
            for _try in range(2):                           # v9 (לילה כט): ffmpeg שנקטע מבחוץ (BrokenPipe – תהליכים מקבילים במכולה) – ניסיון חוזר
                if not r.returncode or not os.path.exists(raw) or os.path.exists(f'{tmp}/rep_{key}.json'): break
                print('שוט %s נקטע – ניסיון חוזר %d' % (key, _try + 1), flush=True); r = subprocess.run(cmd)
            if r.returncode and sh.get('fallback_fx'):      # v6: שוט שנכשל (למשל נטיית עמוד העשן) – ניסיון שני באפקטים חלופיים
                print('שוט %s נכשל – ניסיון חלופי באפקטים %s' % (key, sh['fallback_fx']), flush=True)
                k = cmd.index('--fx'); cmd[k + 1] = ','.join(sh['fallback_fx']); r = subprocess.run(cmd)
            if r.returncode and '--protect' in cmd and 'menorah' in cmd[cmd.index('--protect') + 1]:
                # המנורה לא אותרה/לא נספרו 7 – ממשיכים עם הכהנים בלבד (אם יש), ההבהוב נשאר fire_soft
                k = cmd.index('--protect'); rest = [p for p in cmd[k + 1].split(',') if p != 'menorah']
                print('protect menorah נכשל ב-%s – ממשיכים עם %s' % (key, rest or 'בלי הקפאה'), flush=True)
                cmd = cmd[:k] + (['--protect', ','.join(rest)] if rest else []) + cmd[k + 2:]; r = subprocess.run(cmd)
            if r.returncode: raise SystemExit('still_to_motion נכשל: ' + key)
            tx = sh.get('torch_expect')                     # v7: מספר האבוקות הנעות בשוט – בדיוק כמספר המסלולים (תמיד א,ג "ושתי אבוקות" – אחת לכל כת)
            if tx is not None:
                rp = json.load(open(f'{tmp}/rep_{key}.json', encoding='utf-8')); got = len({i_ for (_f, i_, _x, _y) in rp.get('torch_path_px') or []})
                print('אבוקות נעות ב-%s: %d (נדרש %d), track_err_max %s' % (key, got, tx, rp.get('torch_track_err_max')), flush=True)
                if got != int(tx) or rp.get('fails'): os.replace(raw, raw[:-4] + '.FAIL.mp4'); raise SystemExit('FAIL אבוקות: ' + key)
            want = sh.get('firelight_expect')               # v6 (T-535/T-536): ספירת מקורות האור – למשל 1 ב-K11 ("מהלך לאור המערכה")
            if want is not None:
                rp = json.load(open(f'{tmp}/rep_{key}.json', encoding='utf-8')); got = len(rp.get('firelight_sources') or [])
                print('מקורות אור האש ב-%s: %d (נדרש %d)' % (key, got, want), flush=True)
                if got != int(want): os.replace(raw, raw[:-4] + '.FAIL.mp4'); raise SystemExit('FAIL מקורות אור: ' + key)
            print(' '.join(cmd[2:]), flush=True)
        D = sh['dur']
        tp = f'{tmp}/t{i:02d}.png'
        pos, hits = title_place(med, sh, f'{tmp}/rep_{key}.json', D)      # v9 (T-603): כותרת שאינה מסתירה את האבוקה
        title_png(med, sh['title'], sh['src'], tp, pos)
        with open(f'{tmp}/title_{i:02d}.json', 'w', encoding='utf-8') as f_:
            json.dump({'shot': i + 1, 'img': sh['img'], 'title_pos': pos, 'torch_in_title_frames': hits}, f_, ensure_ascii=False)
        if hits: raise SystemExit('FAIL T-603: מרכז הלהבה בתוך תיבת הכותרת ב-%d פריימים (%s)' % (hits, key))
        fc = (f"[1:v]format=rgba,fade=in:st=0.8:d=0.8:alpha=1,fade=out:st={D-1.6}:d=0.8:alpha=1[tt];"
              f"[0:v][tt]overlay=0:0,format=yuv420p[v]")
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', raw, '-loop', '1', '-t', str(D), '-i', tp,
                        '-filter_complex', fc, '-map', '[v]', '-t', str(D), '-c:v', 'libx264', '-preset', 'veryfast',
                        '-crf', '17', out], check=True)
        print('שוט', i + 1, sh['img'], 'מוכן', flush=True)
        return out

    with ThreadPoolExecutor(max(1, A.jobs)) as ex:
        parts = list(ex.map(one, range(len(shots))))
    ec = f'{tmp}/end.png'
    end_png(med, [('בית המקדש השני', 56), ('תמונות מפתח: GPT · תנועה ואור: מנוע "תמונה חיה" · מידות והכרעה: לפי המקורות', 21)], ec)
    END = 4.0
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-loop', '1', '-t', str(END), '-i', ec, '-vf',
                    f'fps={FPS},fade=in:st=0:d=1,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', f'{tmp}/end.mp4'], check=True)
    parts.append(f'{tmp}/end.mp4')
    durs = [s['dur'] for s in shots] + [END]
    ins = sum([['-i', p] for p in parts], []); fc = ''; last = '[0:v]'; off = 0.0; starts = [0.0]
    for j in range(1, len(parts)):
        off += durs[j - 1] - X; starts.append(off)
        fc += f"{last}[{j}:v]xfade=transition=fade:duration={X}:offset={off:.2f}[x{j}];"; last = f'[x{j}]'
    total = off + durs[-1]
    cue_i = next((k for k, s in enumerate(shots) if s.get('song_cue')), len(shots) - 1)
    a0 = float(cfg.get('song_at', 174.5)) - starts[cue_i] - 0.5        # השיר נכנס עם שוט הדוכן
    a0 = max(a0, 0.0)
    fc += f"[{len(parts)}:a]atrim={a0:.2f}:{a0+total:.2f},asetpts=PTS-STARTPTS,afade=in:d=1.5,afade=out:st={total-3}:d=3[a]"
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', *ins, '-i', A.audio, '-filter_complex', fc,
                    '-map', last, '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-c:a', 'aac',
                    '-b:a', '160k', '-movflags', '+faststart', A.out], check=True)
    # גיליון מגע: פריים מאמצע כל שוט
    sheet = os.path.splitext(A.out)[0] + '_contact.jpg'; tiles = []
    for k, st in enumerate(starts[:-1]):
        fp = f'{tmp}/mid{k:02d}.jpg'
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-ss', f'{st + durs[k] / 2:.2f}', '-i', A.out,
                        '-frames:v', '1', fp], check=True)
        tiles.append(fp)
    cols = 4; rows = (len(tiles) + cols - 1) // cols; tw, th = 480, 270
    cs = Image.new('RGB', (cols * tw, rows * th), (0, 0, 0))
    for k, fp in enumerate(tiles):
        cs.paste(Image.open(fp).resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    cs.save(sheet, quality=88)
    print(json.dumps({'out': A.out, 'contact': sheet, 'seconds': round(total, 2), 'shots': len(shots),
                      'protect_menorah': has_protect, 'mid_frames': tiles}, ensure_ascii=False))
