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

# T-1139 (הממציא, תחנה 3, 12.12.2026): בלי libraqm (Pillow ב-Windows) אסור להעביר ל-Pillow direction / features – הוא זורק
# KeyError. הכותרת ממילא מצוירת אות-אות מימין לשמאל (כל אות מונחת משמאל לקודמתה, ריווח 0.2), ולכן בלי raqm מציירים כל אות
# בפריסה הבסיסית: לאות עברית בודדת אין כיוון ואין kerning, והתוצאה זהה. סימני ניקוד/טעמים (אם יהיו) נצמדים לאות שלפניהם
# ואינם מקבלים ריווח. העיצוב לא משתנה: BA Vilna, ריווח 0.2 מגודל הגופן. עם raqm – הקוד הישן בדיוק.
try:
    from PIL import features as _pil_features
    RAQM = bool(_pil_features.check('raqm'))
except Exception:
    RAQM = False
_MARK = re.compile(r'[\u0591-\u05BD\u05BF\u05C1\u05C2\u05C4\u05C5\u05C7]')


def _kw(rtl=False):
    """הפרמטרים ש-Pillow מקבל רק עם libraqm."""
    if not RAQM: return {}
    return dict(direction='rtl', features=['-kern']) if rtl else dict(features=['-kern'])


def _runs(t):
    """T-493 (לילה כה): פירוק לרצפים – עברית תו-תו מימין לשמאל, ורצף לטיני/ספרות (GPT, T-460, 3.5) נשמר בסדר שמאל-לימין.
    בלי זה "GPT" צויר הפוך ("TPG") – כי כל תו הונח משמאל לקודמו."""
    out, i = [], 0
    for m in _LTR.finditer(t):
        out += _heb(t[i:m.start()]); out.append((m.group(0), True)); i = m.end()
    return out + _heb(t[i:])


def _heb(seg):
    """קטע עברי לרשימת (אות, False). בלי raqm – סימן ניקוד נצמד לאות שלפניו (יחידה אחת, בלי ריווח ביניהם)."""
    if RAQM: return [(ch, False) for ch in seg]
    out = []
    for ch in seg:
        if out and _MARK.match(ch): out[-1] = (out[-1][0] + ch, False)
        else: out.append((ch, False))
    return out


def _run_w(d, s, f, trk):
    return sum(d.textlength(ch, font=f, **_kw()) for ch in s) + trk * (len(s) - 1)


def _track(d, t, f, x, y, fill, shadow=None):
    trk = 0.2 * f.size
    for s, ltr in _runs(t):
        if ltr:                                   # רצף לטיני: תופס את רוחבו משמאל ל-x ומצויר בתוכו משמאל לימין
            x -= _run_w(d, s, f, trk); xx = x
            for ch in s:
                if shadow is not None: shadow.text((xx + 2, y + 2), ch, font=f, fill=(0, 0, 0, 190))
                d.text((xx, y), ch, font=f, fill=fill); xx += d.textlength(ch, font=f, **_kw()) + trk
        else:
            x -= d.textlength(s, font=f, **_kw(True))
            if shadow is not None: shadow.text((x + 2, y + 2), s, font=f, fill=(0, 0, 0, 190), **_kw(True))
            d.text((x, y), s, font=f, fill=fill, **_kw(True))
        x -= trk
    return x


def _width(d, t, f):
    trk = 0.2 * f.size; rs = _runs(t)
    return sum(_run_w(d, s, f, trk) if l else d.textlength(s, font=f, **_kw(True)) for s, l in rs) + trk * (len(rs) - 1)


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


def _ff(args):
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', *args], check=True)


def _concat_with_transitions(shots, parts, durs, X, tmp, A):
    """T-628: חיבור השוטים בקטעי מעבר נפרדים. החיבור לפני שוט j (j≥1) נקבע ב-shots[j]['transition_in'];
    {"mode":"depth","anchor_a":"x,y|auto","anchor_b":...,"zoom_a":1.6,"zoom_b":1.3,"bloom":0.35,"protect":"kohanim"}.
    בלי השדה (או לכרטיס הסיום) – xfade רגיל. מחזיר נתיב לסרטון בלי קול; האורך = סכום durs פחות X לכל חיבור."""
    dt = os.path.join(HERE, 'depth_transition.py'); log = []
    N = len(parts); segs = []
    for j in range(1, N):
        a_tail, b_head = f'{tmp}/tail{j:02d}.mp4', f'{tmp}/head{j:02d}.mp4'
        _ff(['-sseof', f'-{X:.3f}', '-i', parts[j - 1], '-t', f'{X:.3f}', '-an', '-vf', f'fps={FPS},format=yuv420p',
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', a_tail])
        _ff(['-i', parts[j], '-t', f'{X:.3f}', '-an', '-vf', f'fps={FPS},format=yuv420p',
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', b_head])
        seg = f'{tmp}/join{j:02d}.mp4'
        tr = shots[j].get('transition_in') if j < len(shots) else None
        rec = {'join': j, 'into': shots[j]['img'] if j < len(shots) else 'end', 'mode': 'xfade'}
        if tr and tr.get('mode') == 'depth':
            rp = f'{tmp}/join{j:02d}.json'
            cmd = [sys.executable, '-I', dt, '--a', a_tail, '--b', b_head, '--out', seg, '--seg_only',
                   '--dur', f'{X:.3f}', '--fps', str(FPS), '--w', str(W), '--h', str(H), '--report', rp,
                   '--anchor_a', str(tr.get('anchor_a', 'auto')), '--anchor_b', str(tr.get('anchor_b', 'auto')),
                   '--zoom_a', str(tr.get('zoom_a', 1.6)), '--zoom_b', str(tr.get('zoom_b', 1.3)),
                   '--bloom', str(tr.get('bloom', 0.35))]
            prot = tr.get('protect', shots[j].get('protect', ''))
            if prot: cmd += ['--protect', prot]
            r = subprocess.run(cmd, capture_output=True, text=True)
            ok = r.returncode == 0 and os.path.exists(seg)
            rep = json.load(open(rp, encoding='utf-8')) if os.path.exists(rp) else {}
            rec.update(mode='depth' if ok else 'xfade (גיבוי – מעבר העומק נכשל)', fails=rep.get('fails'),
                       max_step=rep.get('max_step'), cut_step=rep.get('cut_step'), xfade_max_step=rep.get('xfade_max_step'))
            if not ok: print('מעבר עומק %d נכשל – xfade: %s' % (j, rep.get('fails') or r.stderr[-300:]), flush=True)
        if rec['mode'] != 'depth':
            _ff(['-i', a_tail, '-i', b_head, '-filter_complex',
                 f'[0:v][1:v]xfade=transition=fade:duration={X - 0.04:.3f}:offset=0.02,format=yuv420p[v]',
                 '-map', '[v]', '-t', f'{X:.3f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', seg])
        segs.append(seg); log.append(rec); print('חיבור', j, rec['mode'], flush=True)
    # גופי השוטים: בלי X הראשונות (אם יש חיבור לפניהם) ובלי X האחרונות (אם יש חיבור אחריהם)
    lst = f'{tmp}/concat.txt'
    with open(lst, 'w') as f:
        for j in range(N):
            s0 = X if j > 0 else 0.0; s1 = durs[j] - (X if j < N - 1 else 0.0)
            body = f'{tmp}/body{j:02d}.mp4'
            _ff(['-ss', f'{s0:.3f}', '-i', parts[j], '-t', f'{s1 - s0:.3f}', '-an', '-vf', f'fps={FPS},format=yuv420p',
                 '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', body])
            f.write(f"file '{os.path.abspath(body)}'\n")
            if j < N - 1: f.write(f"file '{os.path.abspath(segs[j])}'\n")
    vid = f'{tmp}/video_tr.mp4'
    _ff(['-f', 'concat', '-safe', '0', '-i', lst, '-vf', f'fps={FPS},format=yuv420p', '-c:v', 'libx264',
         '-preset', 'veryfast', '-crf', '14', vid])
    with open(f'{tmp}/transitions.json', 'w', encoding='utf-8') as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    return vid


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
            if sh.get('breath_amp') is not None: cmd += ['--breath_amp', str(sh['breath_amp'])]   # v12 (לילה לה; T-744): עוצמת הנשימה לפי מקום – 0.5 בהיכל
            if sh.get('lamps_lit'): cmd += ['--lamps_lit', str(sh['lamps_lit'])]                  # v12 (T-740): מצב הטבה – אילו נרות דולקים
            if sh.get('lamps_ignite'): cmd += ['--lamps_ignite', str(sh['lamps_ignite'])]         # v12 (T-740): הדלקה מחדש בזמן השוט
            if sh.get('lamp_heads'): cmd += ['--lamp_heads', str(sh['lamp_heads'])]               # v14 (לילה לז; T-786): ראשי הקנים – הדלקת נר שכבוי במקור מנר חברו
            for k_ in ('shadow_amp', 'shadow_mode', 'shadow_src'):                               # v14 (לילה לז; T-785): הצל החי; v15 (לילה לח; T-805): מקור הצל – אבוקה נעה
                if sh.get(k_) is not None: cmd += [f'--{k_}', str(sh[k_])]
            if sh.get('torch_follow'): cmd += ['--torch_follow']                                 # v15 (לילה לח; T-805): הלהבה נגזרת ונעה עם המסלול
            for k_ in ('cloth_fire', 'cloth_inertia', 'cloth_gait'):                             # v13 (לילה לו; T-763/T-766): אוויר חם, אינרציה, הליכה
                if sh.get(k_): cmd += [f'--{k_}', str(sh[k_])]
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
            if r.returncode and 'fire_shadow' in sh['fx']:  # v14 (לילה לז; T-785): הצל החי נכשל (שורש > 3 פיקס', צל על הדמות, צל קפוא) – ניסיון בלי הצל, ונרשם
                print('שוט %s נכשל עם fire_shadow – ניסיון בלי הצל החי' % key, flush=True)
                try:
                    with open(f'{tmp}/shadow_fail_{key}.json', 'w', encoding='utf-8') as f_:
                        json.dump(json.load(open(f'{tmp}/rep_{key}.json', encoding='utf-8')), f_, ensure_ascii=False)
                except Exception:
                    pass
                k = cmd.index('--fx'); cmd[k + 1] = ','.join(x for x in sh['fx'] if x != 'fire_shadow'); r = subprocess.run(cmd)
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
        if sh.get('subtitle'):
            # v27 (לילה מה; T-978): כתובית משנה אחרי הכותרת באותו מקום ובאותו גופן – הכותרת יוצאת ב-subtitle_at−0.8,
            # הכתובית נכנסת ב-subtitle_at ויוצאת ב-D−1.6 (למשל K60: "לא היה שוחט השוחט – עד ששומע קול שער הגדול שנפתח")
            sa = float(sh.get('subtitle_at', D / 2)); sp_ = f'{tmp}/sub{i:02d}.png'
            title_png(med, sh['subtitle'], sh.get('subtitle_src', ''), sp_, pos)
            fc = (f"[1:v]format=rgba,fade=in:st=0.8:d=0.8:alpha=1,fade=out:st={sa-0.8:.2f}:d=0.7:alpha=1[tt];"
                  f"[2:v]format=rgba,fade=in:st={sa:.2f}:d=0.8:alpha=1,fade=out:st={D-1.6}:d=0.8:alpha=1[ss];"
                  f"[0:v][tt]overlay=0:0[v1];[v1][ss]overlay=0:0,format=yuv420p[v]")
            ins_ = ['-loop', '1', '-t', str(D), '-i', tp, '-loop', '1', '-t', str(D), '-i', sp_]
        else:
            fc = (f"[1:v]format=rgba,fade=in:st=0.8:d=0.8:alpha=1,fade=out:st={D-1.6}:d=0.8:alpha=1[tt];"
                  f"[0:v][tt]overlay=0:0,format=yuv420p[v]")
            ins_ = ['-loop', '1', '-t', str(D), '-i', tp]
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', raw, *ins_,
                        '-filter_complex', fc, '-map', '[v]', '-t', str(D), '-c:v', 'libx264', '-preset', 'veryfast',
                        '-crf', '17', out], check=True)
        print('שוט', i + 1, sh['img'], 'מוכן', flush=True)
        return out

    # v28 (לילה מו; T-1015): שוט שנכשל אינו עוצר את שאר השוטים – כולם מרונדרים (raw נשמר לשימוש חוזר), והכישלונות
    # מדווחים יחד בסוף. קודם SystemExit בשוט אחד הפיל את כל הבנייה, ובבנייה מלאה של 35 שוטים זה בזבז עשרות דקות.
    def safe(i):
        try:
            return one(i), None
        except BaseException as e:                      # SystemExit מ-one() – כישלון בדיקה של שוט
            return None, '%s: %s' % (shots[i]['img'], e)
    with ThreadPoolExecutor(max(1, A.jobs)) as ex:
        res = list(ex.map(safe, range(len(shots))))
    errs = [e for _p, e in res if e]
    if errs: raise SystemExit('שוטים שנכשלו (%d): %s' % (len(errs), ' | '.join(errs)))
    parts = [p for p, _e in res]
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
    ai = len(parts)
    if any(s.get('transition_in') for s in shots):
        # v11 (לילה לא; T-628): transition_in {"mode":"depth",...} – "מעבר עומק" (tools/depth_transition.py, T-627) במקום xfade.
        # כל חיבור נבנה כקטע נפרד באורך X (עומק, או xfade כגיבוי), והשוטים נקצצים סביבו – אותו תזמון בדיוק כמו שרשרת
        # ה-xfade, כך שהשיר והגיליון לא זזים. מעבר עומק שנכשל בבדיקות שלו (אין דם, דמות נקרעה, 7 נרות, קפיצה) – חוזר ל-xfade
        # ונרשם ב-transitions.json.
        vid = _concat_with_transitions(shots, parts, durs, X, tmp, A)
        ins, fc, last, ai = ['-i', vid], '', '0:v', 1
    cue_i = next((k for k, s in enumerate(shots) if s.get('song_cue')), len(shots) - 1)
    a0 = float(cfg.get('song_at', 174.5)) - starts[cue_i] - 0.5        # השיר נכנס עם שוט הדוכן
    a0 = max(a0, 0.0)
    fc += f"[{ai}:a]atrim={a0:.2f}:{a0+total:.2f},asetpts=PTS-STARTPTS,afade=in:d=1.5,afade=out:st={total-3}:d=3[a]"
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', *ins, '-i', A.audio, '-filter_complex', fc,
                    '-map', last, '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-c:a', 'aac',
                    '-b:a', '160k', '-movflags', '+faststart', A.out], check=True)
    if any(s.get('sfx') for s in shots):   # T-952: קול שער הגדול (tools/gate_sound.py)
        sys.path.insert(0, HERE); import gate_sound
        gate_sound.apply_sfx(A.out, shots, [(starts[k], durs[k]) for k in range(len(shots))], X, report_dir=tmp)
    # T-1047 (סוכן ה, לילה מז): jericho_check אוטומטי – J4 נרשם (WARN), J3 מעכב
    sys.path.insert(0, HERE); import gpt_teaser_splice as _gs; _gs.jericho_after(A.out)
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
