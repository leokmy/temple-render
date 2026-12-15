#!/usr/bin/env python3
# station_engine.py – מנוע הרינדור הרציף של תחנת Windows (15.12.2026). בלי Claude ובלי טוקנים: רק עבודה מכנית.
# מה הוא עושה, בלולאה:
#   1. git pull --ff-only כל 10 דקות (קורא בלבד; לעולם אינו עושה קומיט או דחיפה).
#   2. מוריד מן החווה כל ענף frames/<run_id> חדש אל work/frames/<run_id>/ (התמונות לא נכנסות למאגר).
#   3. מרנדר במחשב הזה כל רשימת שוטים ב-queue/local/*.json שעוד לא רונדרה, אל work/out/local/<שם>/, ומריץ visual_qa.
#      הגדרות רינדור: השדה "_render" בשוט הראשון ({"w","h","s"}); בלי שדה – 1280x720, 32 דגימות (פנורמה: pano_w של השוט).
#      לפני רינדור: אם המודל הפרוס אינו models/VERSION – setup_win.py (פורס מחדש ומריץ measure_guard; נכשל – לא מרנדרים).
#   4. כותב דופק ב-work/engine_status.json (השעה, מה רץ, מה נגמר, שגיאה אחרונה).
# הפעלה (מתזמן המשימות, "אם כבר רץ – אל תפעיל שוב"):  <venv>\Scripts\python.exe -X utf8 -I tools\station_engine.py
# עצירה: ליצור את הקובץ work\engine.stop
import os, sys, json, time, subprocess, tarfile, io, glob, datetime, traceback

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(REPO, 'work')
PY = sys.executable
STATUS = os.path.join(WORK, 'engine_status.json')
os.makedirs(WORK, exist_ok=True)
st = {'started': datetime.datetime.now().isoformat(timespec='seconds'), 'done': [], 'frames': [], 'error': None}


def now():
    return datetime.datetime.now().isoformat(timespec='seconds')


def save(**kw):
    st.update(kw); st['heartbeat'] = now()
    st['done'] = st['done'][-50:]; st['frames'] = st['frames'][-50:]
    json.dump(st, open(STATUS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def git(*a, binary=False):
    r = subprocess.run(['git', '-C', REPO] + list(a), capture_output=True)
    if binary: return r.returncode, r.stdout
    return r.returncode, r.stdout.decode('utf-8', 'replace') + r.stderr.decode('utf-8', 'replace')


def pull():
    rc, out = git('pull', '-q', '--ff-only')
    if rc: save(error='git pull: ' + out.strip()[:300])


def farm_frames():
    rc, out = git('ls-remote', 'origin', 'refs/heads/frames/*')
    if rc: return
    have = set(os.listdir(os.path.join(WORK, 'frames'))) if os.path.isdir(os.path.join(WORK, 'frames')) else set()
    runs = sorted((l.split('refs/heads/frames/')[1] for l in out.splitlines() if 'refs/heads/frames/' in l), reverse=True)[:6]
    for run in runs:
        if run in have: continue
        if git('fetch', '-q', '--depth', '1', 'origin', 'frames/' + run)[0]: continue
        rc, data = git('archive', 'FETCH_HEAD', binary=True)
        if rc: continue
        dst = os.path.join(WORK, 'frames', run); os.makedirs(dst, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(data)) as t:
            t.extractall(dst, filter='data')
        st['frames'].append({'run': run, 'at': now(), 'n': len(glob.glob(os.path.join(dst, '*.jpg')))}); save()


def model_ok():
    want = open(os.path.join(REPO, 'models', 'VERSION'), encoding='utf-8').read().strip()
    mark = os.path.join(WORK, 'model.version')
    if os.path.exists(os.path.join(WORK, 'model.blend')) and os.path.exists(mark) and open(mark).read().strip() == want:
        return True
    save(running='setup_win ' + want)
    r = subprocess.run([PY, '-X', 'utf8', '-I', os.path.join(REPO, 'tools', 'setup_win.py')], capture_output=True)
    if r.returncode == 0:
        open(mark, 'w').write(want); return True
    save(error='setup_win/measure_guard נכשל – לא מרנדרים: ' + r.stdout.decode('utf-8', 'replace')[-400:])
    return False


def power_ok():
    """רינדור מקומי רק בחשמל ובסוללה מעל 30% (15.12: המחשב נרדם ב-15:49 כשהסוללה התרוקנה תחת רינדור)."""
    if os.name != 'nt': return True
    import ctypes
    class S(ctypes.Structure):
        _fields_ = [('ac', ctypes.c_ubyte), ('flag', ctypes.c_ubyte), ('pct', ctypes.c_ubyte), ('r', ctypes.c_ubyte),
                    ('life', ctypes.c_ulong), ('full', ctypes.c_ulong)]
    s = S()
    if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(s)): return True
    if s.flag & 128 or s.pct == 255: return True  # אין סוללה
    ok = s.ac == 1 and s.pct >= 30
    save(power={'ac': s.ac, 'pct': s.pct, 'ok': ok})
    return ok


def local_queue():
    for f in sorted(glob.glob(os.path.join(REPO, 'queue', 'local', '*.json'))):
        name = os.path.splitext(os.path.basename(f))[0]
        out = os.path.join(WORK, 'out', 'local', name)
        if os.path.exists(os.path.join(out, 'DONE')): continue
        if not power_ok(): return
        if not model_ok(): return
        try:
            shots = json.load(open(f, encoding='utf-8'))
        except Exception as e:
            save(error='%s: JSON פגום (%s)' % (name, e)); continue
        r0 = (shots[0].get('_render') or {}) if shots else {}
        os.makedirs(out, exist_ok=True)
        t0 = time.time(); save(running=name)
        with open(os.path.join(out, 'render.log'), 'w', encoding='utf-8') as lg:
            rc = subprocess.run([PY, '-X', 'utf8', '-I', os.path.join(REPO, 'tools', 'render_frames.py'),
                                 '--blend', os.path.join(WORK, 'model.blend'), '--tex', os.path.join(WORK, 'tex'),
                                 '--shots', f, '--out', out, '--w', str(r0.get('w', 1280)), '--h', str(r0.get('h', 720)),
                                 '--s', str(r0.get('s', 32))], stdout=lg, stderr=subprocess.STDOUT,
                                env=dict(os.environ, TEMPLE_THREADS='8')).returncode
        qa = subprocess.run([PY, '-X', 'utf8', '-I', os.path.join(REPO, 'tools', 'visual_qa.py'), out,
                             '--json', os.path.join(out, 'qa.json')], capture_output=True).returncode
        open(os.path.join(out, 'DONE'), 'w', encoding='utf-8').write(json.dumps(
            {'rc': rc, 'qa_rc': qa, 'sec': int(time.time() - t0), 'at': now()}))
        st['done'].append({'list': name, 'rc': rc, 'qa_rc': qa, 'sec': int(time.time() - t0), 'at': now()})
        save(running=None)


def main():
    last_pull = 0
    sys.path.insert(0, os.path.join(REPO, 'tools'))
    from shabbat_guard import is_shabbat
    while not os.path.exists(os.path.join(WORK, 'engine.stop')):
        if is_shabbat():  # שישה ימים בשבוע – בשבת לא עובדים
            save(running=None, shabbat=now()); time.sleep(300); continue
        try:
            if time.time() - last_pull > 600:
                pull(); farm_frames(); last_pull = time.time()
            local_queue()
            save(running=None)
        except Exception:
            save(error=traceback.format_exc()[-600:])
        time.sleep(60)
    save(running=None, stopped=now())


if __name__ == '__main__':
    main()
