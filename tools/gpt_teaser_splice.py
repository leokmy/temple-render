# -*- coding: utf-8 -*-
"""T-460 v15 (סוכן ה, לילה לג): בניית טיזר GPT חי חדש מעל הטיזר הקודם – בלי לרנדר מחדש את השוטים שלא השתנו.
במכולה של 2 ליבות רינדור מלא של 17 שוטים (still_to_motion + עומק MiDaS) לוקח ~45 דק'; כאן מרנדרים רק את השוטים
החדשים (gpt_teaser.py --live על רשימה מצומצמת, החלקים s00..sNN.mp4 עם הכותרות), ושאר השוטים נחתכים מן הבסיס.

הכלל: שוטים שבבסיס היו רצופים ונשארו רצופים – נשארים יחד עם המעבר המקורי ביניהם ("רצף"). רצף נחתך מן הבסיס
מסוף המעבר שלפניו ועד תחילת המעבר שאחריו (גוף נקי בלבד). בין כל שני חלקים (רצף/שוט חדש) נבנה מעבר חדש באורך X –
מעבר עומק (depth_transition.py, לפי transition_in של השוט הנכנס) או xfade כגיבוי; כמו ב-gpt_teaser_live._concat_with_transitions.
הקול: temp_track_v2 מחדש – השיר נכנס עם השוט song_cue (כמו בבנייה המלאה).
שימוש:
  python3 -I tools/gpt_teaser_splice.py --base v14.mp4 --base_shots shots/gpt_teaser_v14_live.json \
      --shots shots/gpt_teaser_v15_live.json --new_parts <תיקיית _parts של הבנייה המצומצמת> --new_shots <json המצומצם> \
      --out T-460_gpt_teaser_v15_live.mp4 [--kbps 600]
"""
import argparse, json, os, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, W, H = 25, 1280, 720


def ff(*a):
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', *a], check=True)


def dur_of(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout.strip())


def cut(src, t0, t1, out):
    ff('-ss', f'{t0:.3f}', '-i', src, '-t', f'{t1 - t0:.3f}', '-an', '-vf', f'fps={FPS},format=yuv420p',
       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', out)
    return out


def detect_cuts(path, n_shots, X, min_gap=1.8):
    """T-850 (לילה מ): איתור המעברים בסרטון הבסיס. לכל פריים – מרחק בין פריים t−0.5 ש' ל-t+0.5 ש' (היסטוגרמת צבע 8×8×8
    ועוד ממוצעי רשת 4×4, עמידים לתנועת מצלמה); n_shots שיאים (n_shots−1 בין השוטים ועוד אחד אל כרטיס הסיום), מרחק מזערי
    min_gap. שיא = מרכז המעבר. מחזיר S (תחילת כל שוט כולל המעבר הנכנס) ומשכים: dur[i] = S[i+1] − S[i] + X."""
    import numpy as np
    w, h = 96, 52
    raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', path, '-vf', f'fps={FPS},scale={w}:{h}',
                          '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    q = (F // 32).astype(np.int32); idx = (q[..., 0] * 64 + q[..., 1] * 8 + q[..., 2]).reshape(len(F), -1)
    Hh = np.stack([np.bincount(r, minlength=512) for r in idx]).astype(float); Hh /= Hh.sum(1, keepdims=True)
    G = F.reshape(len(F), 4, h // 4, 4, w // 4, 3).mean((2, 4)).reshape(len(F), -1)
    k = int(round(FPS * X / 2)); d = np.zeros(len(F))
    for t in range(k, len(F) - k):
        d[t] = 50 * np.abs(Hh[t + k] - Hh[t - k]).sum() + np.abs(G[t + k] - G[t - k]).mean()
    picked = []
    for t in np.argsort(-d):
        if all(abs(t - p) > min_gap * FPS for p in picked): picked.append(int(t))
        if len(picked) == n_shots: break
    if len(picked) < n_shots: raise SystemExit('detect_cuts: נמצאו %d מעברים מתוך %d' % (len(picked), n_shots))
    mids = sorted(t / FPS for t in picked)
    S = [0.0] + [m - X / 2 for m in mids[:-1]]; ends = [m - X / 2 for m in mids]   # ends[-1] = תחילת המעבר אל כרטיס הסיום
    durs = [ends[i] - S[i] + X for i in range(n_shots)]
    return S, durs


def body_lengths(pieces, S, bsh, X, n_base, min_body=2.5):
    """T-1015 (סוכן ה, לילה מו): כמה זמן "נקי" (בלי מעבר) נשאר לכל שוט בסיס בגרסה החדשה.
    שוט i תופס בבסיס [S[i], S[i]+dur_i] כולל המעברים שלו. החלק נחתך מן הבסיס בלי המעבר שבקצה (X), ובשרשור מוסר ממנו
    עוד X בכל קצה שיש בו מעבר חדש – ולכן שוט בסיס בודד בין שני שוטים חדשים מאבד 4X (שוט של 5 ש׳ נשאר עם שנייה אחת).
    זה שורש השחיקה של v24–v27 (K41b 1.0 ש׳, K04b 0.9). מחזיר [(אינדקס השוט ברשימה החדשה, גוף נקי בשניות)] לשוטים הקצרים."""
    out = []
    for n, p in enumerate(pieces):
        if p['kind'] != 'base': continue
        i, j = p['first_b'], p['last_b']
        t0 = S[i] + (X if i > 0 else 0.0)
        t1 = (S[j] + bsh[j]['dur']) if j == n_base - 1 else S[j] + bsh[j]['dur'] - X
        if n > 0: t0 += X                            # המעבר החדש הנכנס
        if n < len(pieces) - 1: t1 -= X              # המעבר החדש היוצא
        for k, b in zip(p['shots'], range(i, j + 1)):
            a0 = S[b] + (X if b > 0 else 0.0); a1 = S[b] + bsh[b]['dur'] - (X if b < n_base - 1 else 0.0)   # גוף הבסיס של השוט
            body = min(a1, t1) - max(a0, t0)
            if body < min_body: out.append((k, round(body, 2)))
    return out


def jericho_after(video):
    """T-1047 (סוכן ה, לילה מז): jericho_check (תמיד ג,ח) על הסרט שנבנה – J4 נרשם (WARN, לא מעכב); J3 (קול אסור ביום חול) מעכב."""
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'jericho_check.py'), '--video', video],
                       capture_output=True, text=True)
    summ = (r.stdout.strip().splitlines() or ['(אין פלט)'])[0]
    print('jericho_check:', summ, flush=True)
    if r.returncode == 2:
        raise SystemExit('FAIL J3 (jericho_check): קול אסור ביום חול – אסור להעלות: ' + r.stdout)
    return dict(code=r.returncode, summary=summ, lines=r.stdout.strip().splitlines()[1:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--min_body', type=float, default=2.5, help='T-1015: גוף נקי מזערי לשוט בסיס (שניות)')
    ap.add_argument('--allow_short', action='store_true', help='T-1015: להמשיך גם כשיש שוט בסיס שגופו קצר (נרשם בפלט)')
    ap.add_argument('--detect_cuts', action='store_true', help='T-850: זמני הבסיס מן הסרטון (שיאי שינוי) ולא מן dur שברשימה')
    ap.add_argument('--base'); ap.add_argument('--base_shots'); ap.add_argument('--shots')
    ap.add_argument('--new_parts'); ap.add_argument('--new_shots'); ap.add_argument('--out')
    ap.add_argument('--cuts', help='לילה מג: מרכזי המעברים בבסיס בשניות, מופרדים בפסיקים (n_shots ערכים – האחרון אל כרטיס הסיום), '
                    'כפי שנקבעו בעין מרצועת תמונות עם חותמות זמן; גובר על --detect_cuts')
    ap.add_argument('--audio', default='assets/audio/temp_track_v2.m4a'); ap.add_argument('--kbps', type=int, default=600)
    A = ap.parse_args()
    base = json.load(open(A.base_shots, encoding='utf-8')); X = float(base.get('xfade', 1.0))
    bsh = base['shots']; bidx = {s['img']: i for i, s in enumerate(bsh)}
    S = [0.0]
    if A.cuts:
        mids = [float(x) for x in A.cuts.split(',')]
        if len(mids) != len(bsh): raise SystemExit('--cuts: %d ערכים, צריך %d' % (len(mids), len(bsh)))
        S = [0.0] + [m - X / 2 for m in mids[:-1]]; ends = [m - X / 2 for m in mids]
        for i, s in enumerate(bsh): s['dur'] = ends[i] - S[i] + X
        print('מעברים ידניים בבסיס:', mids, flush=True)
    elif A.detect_cuts:
        # T-850 (לילה מ): זמני הבסיס מן הסרטון עצמו – המשכים שברשימה ('dur') אינם תואמים לבסיס שנבנה בחיתוך (באג לילה לט)
        S, durs = detect_cuts(A.base, len(bsh), X)
        for s, d in zip(bsh, durs): s['dur'] = d
        print('מעברים שזוהו בבסיס:', [round(t + X / 2, 2) for t in S[1:]], flush=True)
    else:
        for s in bsh[:-1]: S.append(S[-1] + s['dur'] - X)
    base_len = dur_of(A.base)
    cfg = json.load(open(A.shots, encoding='utf-8')); shots = cfg['shots']
    newl = json.load(open(A.new_shots, encoding='utf-8'))['shots']; nidx = {s['img']: i for i, s in enumerate(newl)}
    tmp = os.path.splitext(A.out)[0] + '_splice'; os.makedirs(tmp, exist_ok=True)
    # 1. חלוקה לחלקים: רצפי בסיס ושוטים חדשים
    pieces = []   # dict(kind, shots=[k...], path, first_img)
    for k, sh in enumerate(shots):
        if sh.get('from_base'):
            i = bidx[sh['img']]
            if pieces and pieces[-1]['kind'] == 'base' and pieces[-1]['last_b'] == i - 1:
                pieces[-1]['shots'].append(k); pieces[-1]['last_b'] = i
            else:
                pieces.append({'kind': 'base', 'shots': [k], 'first_b': i, 'last_b': i})
        else:
            pieces.append({'kind': 'new', 'shots': [k], 'path': os.path.join(A.new_parts, 's%02d.mp4' % nidx[sh['img']])})
    if not shots[-1].get('from_base'):
        # לילה מד (סוכן ה): השוט האחרון חדש – כרטיס הסיום של הבסיס אינו נכלל, ולכן נבנה כרטיס סיום חדש (4 ש') כחלק נוסף
        sys.path.insert(0, HERE); import gpt_teaser_live as _gl
        ec = f'{tmp}/end.png'; fonts = os.environ.get('TEASER_FONTS', 'work/fonts')
        _gl.end_png(os.path.join(fonts, 'vilna-medium.ttf'),
                    [('בית המקדש השני', 56), ('תמונות מפתח: GPT · תנועה ואור: מנוע "תמונה חיה" · מידות והכרעה: לפי המקורות', 21)], ec)
        ff('-loop', '1', '-t', '4.0', '-i', ec, '-vf', f'fps={FPS},format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', f'{tmp}/end.mp4')
        pieces.append({'kind': 'end', 'shots': [], 'path': f'{tmp}/end.mp4'})
    # T-1015 (לילה מו): בדיקת שחיקה – לפני החיתוך. שוט בסיס שגופו הנקי בגרסה החדשה קצר מ---min_body – נכשל, עם הצעה לרנדר אותו
    short = body_lengths(pieces, S, bsh, X, len(bsh), A.min_body)
    if short:
        msg = '; '.join('%s %.2f ש׳' % (shots[k]['img'], b) for k, b in short)
        print('T-1015: שוטי בסיס שגופם קצר מ-%.1f ש׳: %s' % (A.min_body, msg), flush=True)
        if not A.allow_short:
            raise SystemExit('FAIL T-1015 (שחיקת splice): %s – לרנדר אותם מחדש ("from_base": false), או --allow_short' % msg)
    for n, p in enumerate(pieces):
        if p['kind'] == 'base':
            i, j = p['first_b'], p['last_b']
            t0 = S[i] + (X if i > 0 else 0.0)
            t1 = base_len if j == len(bsh) - 1 else S[j] + bsh[j]['dur'] - X   # הרצף האחרון כולל את כרטיס הסיום
            p['path'] = cut(A.base, t0, t1, f'{tmp}/piece{n:02d}.mp4'); p['t'] = (round(t0, 2), round(t1, 2))
        p['len'] = dur_of(p['path'])
    # 2. מעברים חדשים בין החלקים
    dt = os.path.join(HERE, 'depth_transition.py'); log = []; segs = []
    for n in range(1, len(pieces)):
        a, b = pieces[n - 1], pieces[n]
        a_tail = cut(a['path'], a['len'] - X, a['len'], f'{tmp}/tail{n:02d}.mp4')
        b_head = cut(b['path'], 0, X, f'{tmp}/head{n:02d}.mp4')
        sh = shots[b['shots'][0]] if b['shots'] else {'img': 'END'}; tr = sh.get('transition_in') or {}
        seg = f'{tmp}/join{n:02d}.mp4'; rec = {'join': n, 'into': sh['img'], 'mode': 'xfade'}
        if tr.get('mode') == 'depth':
            rp = f'{tmp}/join{n:02d}.json'
            cmd = [sys.executable, '-I', dt, '--a', a_tail, '--b', b_head, '--out', seg, '--seg_only', '--dur', f'{X:.3f}',
                   '--fps', str(FPS), '--w', str(W), '--h', str(H), '--report', rp,
                   '--anchor_a', str(tr.get('anchor_a', 'auto')), '--anchor_b', str(tr.get('anchor_b', 'auto')),
                   '--zoom_a', str(tr.get('zoom_a', 1.6)), '--zoom_b', str(tr.get('zoom_b', 1.3)), '--bloom', str(tr.get('bloom', 0.35))]
            prot = tr.get('protect', sh.get('protect', ''))
            if prot: cmd += ['--protect', prot]
            r = subprocess.run(cmd, capture_output=True, text=True)
            ok = r.returncode == 0 and os.path.exists(seg)
            rep = json.load(open(rp, encoding='utf-8')) if os.path.exists(rp) else {}
            rec.update(mode='depth' if ok else 'xfade (גיבוי)', fails=rep.get('fails'))
        if rec['mode'] != 'depth':
            ff('-i', a_tail, '-i', b_head, '-filter_complex',
               f'[0:v][1:v]xfade=transition=fade:duration={X - 0.04:.3f}:offset=0.02,format=yuv420p[v]',
               '-map', '[v]', '-t', f'{X:.3f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', seg)
        segs.append(seg); log.append(rec); print('חיבור', n, sh['img'], rec['mode'], flush=True)
    # 3. שרשור: כל חלק בלי X בקצוות שיש בהם מעבר חדש
    lst = f'{tmp}/concat.txt'; starts = {}; t = 0.0
    with open(lst, 'w') as f:
        for n, p in enumerate(pieces):
            s0 = X if n > 0 else 0.0; s1 = p['len'] - (X if n < len(pieces) - 1 else 0.0)
            body = cut(p['path'], s0, s1, f'{tmp}/body{n:02d}.mp4')
            p['start'] = t - (X if n > 0 else 0.0)   # תחילת החלק בציר הזמן (כולל המעבר הנכנס)
            f.write(f"file '{os.path.abspath(body)}'\n"); t += s1 - s0
            if n < len(pieces) - 1: f.write(f"file '{os.path.abspath(segs[n])}'\n"); t += X
    total = t
    vid = f'{tmp}/video.mp4'
    ff('-f', 'concat', '-safe', '0', '-i', lst, '-vf', f'fps={FPS},format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', vid)
    # זמני תחילה לכל שוט (לשיר ולגיליון)
    for n, p in enumerate(pieces):
        if p['kind'] == 'new': starts[p['shots'][0]] = (p['start'], shots[p['shots'][0]]['dur'])
        elif p['kind'] == 'base':
            for k, i in zip(p['shots'], range(p['first_b'], p['last_b'] + 1)):   # זמן בסיס τ ↦ τ − t0 + start
                starts[k] = (max(S[i] - p['t'][0] + p['start'], p['start']), bsh[i]['dur'])
    cue = next((k for k, s in enumerate(shots) if s.get('song_cue')), len(shots) - 1)
    a0 = max(float(cfg.get('song_at', 174.5)) - starts[cue][0] - 0.5, 0.0)
    # 4. קול ודחיסה בשני מעברים (מגבלת הדרייב ~7MB)
    fc = f"[1:a]atrim={a0:.2f}:{a0 + total:.2f},asetpts=PTS-STARTPTS,afade=in:d=1.5,afade=out:st={total - 3:.2f}:d=3[a]"
    pl = f'{tmp}/pass'
    ff('-i', vid, '-i', A.audio, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow',
       '-b:v', f'{A.kbps}k', '-pass', '1', '-passlogfile', pl, '-an', '-f', 'mp4', os.devnull)
    ff('-i', vid, '-i', A.audio, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow',
       '-b:v', f'{A.kbps}k', '-pass', '2', '-passlogfile', pl, '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', A.out)
    # 4ב. T-952: אפקטי קול לפי השוט ("sfx": "gate_gadol" – קול שער הגדול, tools/gate_sound.py)
    sfx_rep = []
    if any(s.get('sfx') for s in shots):
        sys.path.insert(0, HERE); import gate_sound
        sfx_rep = gate_sound.apply_sfx(A.out, shots, [starts[k] for k in range(len(shots))], X, report_dir=tmp)
    jer = jericho_after(A.out)                    # T-1047 (סוכן ה, לילה מז)
    # 5. גיליון מגע מאמצע כל שוט
    tiles = []
    for k in range(len(shots)):
        st, d = starts[k]; fp = f'{tmp}/mid{k:02d}.jpg'
        ff('-ss', f'{st + d / 2:.2f}', '-i', A.out, '-frames:v', '1', fp); tiles.append(fp)
    cols = 4; rows = (len(tiles) + cols - 1) // cols; tw, th = 480, 270
    cs = Image.new('RGB', (cols * tw, rows * th))
    for k, fp in enumerate(tiles): cs.paste(Image.open(fp).resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    sheet = os.path.splitext(A.out)[0] + '_contact.jpg'; cs.save(sheet, quality=88)
    rep = {'out': A.out, 'seconds': round(total, 2), 'shots': len(shots), 'size_mb': round(os.path.getsize(A.out) / 1e6, 2),
           'pieces': [{'kind': p['kind'], 'shots': [shots[k]['img'] for k in p['shots']], 'base_t': p.get('t')} for p in pieces],
           'joins': log, 'sfx': sfx_rep, 'jericho': jer, 'song_a0': round(a0, 2), 'contact': sheet, 'mid_frames': tiles}
    json.dump(rep, open(os.path.splitext(A.out)[0] + '_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: rep[k] for k in ('out', 'seconds', 'shots', 'size_mb', 'song_a0')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
