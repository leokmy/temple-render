#!/usr/bin/env python3
"""build_tour_site.py – בונה את דף הסיור 360 לפרסום (ארטיפקט "סיור בבית המקדש – פנורמות").

הדף עצמו: player/tour/site/index.html. הנתונים: player/tour/pano_stations.json.
התמונות לא במאגר הראשי. הן נלקחות מענפי frames/<run> (פלט החווה) או מתיקיות מקומיות שניתנות ב---local.
שימוש: python3 tools/build_tour_site.py <תיקיית פלט> [--local DIR ...]
הפלט: <פלט>/index.html, <פלט>/stations.json, <פלט>/lab.js, <פלט>/measures.json, <פלט>/p/TPnn.jpg – ואז מפרסמים את התיקייה (publish_files, slug בתוך station_state).
"""
import json, os, re, subprocess, sys, glob, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*a, binary=False):
    r = subprocess.run(['git', '-C', ROOT] + list(a), capture_output=True)
    return r.stdout if binary else r.stdout.decode('utf-8', 'replace')


def frames_index():
    """שם קובץ -> (ענף, נתיב) בענף frames הכי חדש שמכיל אותו."""
    git('fetch', '-q', '--filter=blob:none', 'origin', '+refs/heads/frames/*:refs/remotes/origin/frames/*')
    refs = git('for-each-ref', '--sort=-committerdate', '--format=%(refname)', 'refs/remotes/origin/frames').split()
    idx = {}
    for ref in refs:
        for path in git('ls-tree', '-r', '--name-only', ref).split('\n'):
            if path.endswith('.jpg'):
                idx.setdefault(os.path.basename(path)[:-4], (ref, path))
    return idx


# ענן 31.12.2026 22:35: אימות הציטוטים בתוויות (אם הכלי או הטקסטים חסרים – הדף נבנה בלי הסימון)
try:
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import poi_quote_check as pqc
    QTEXTS = pqc.vq.load_texts(os.path.join(ROOT, 'data/texts')) or None
except Exception:
    pqc, QTEXTS = None, None


def main():
    out = sys.argv[1]
    local = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == '--local']
    os.makedirs(os.path.join(out, 'p'), exist_ok=True)
    d = json.load(open(os.path.join(ROOT, 'player/tour/pano_stations.json'), encoding='utf-8'))
    idx = frames_index()
    try:
        from PIL import Image
    except ImportError:
        Image = None
    st, miss = [], []
    for s in d['stations']:
        e = {k: s.get(k) for k in ('id', 'title', 'note', 'sources', 'status', 'model', 'loc', 'target', 'yaw_deg', 'eye_height', 'time', 'pitch0')}
        # ענן 22.12.2026 23:35: מחלוקות ודעות – פרק מקופל בדף, כדי שהתיאור יתאר את מה שרואים
        e['machlokot'] = [{k: m.get(k) for k in ('topic', 'model', 'text')} for m in s.get('machlokot', [])]
        # ענן 30.12.2026 17:35: תוויות מקום בתוך הפנורמה (u/v כמו בשכנים), עם הסבר קצר ומקור
        e['pois'] = [{k: q.get(k) for k in ('label', 'u', 'v', 'text', 'src', 'world')} for q in s.get('pois', [])]
        # ענן 31.12.2026 22:35: לכל תווית – כמה ציטוטים יש בה וכמה מהם אומתו מול data/texts (tools/poi_quote_check.py)
        if QTEXTS is not None:
            for q, e2 in zip(s.get('pois', []), e['pois']):
                qs = pqc.quotes(q.get('text'))
                if qs:
                    srcs = pqc.split_src(q.get('src'))
                    e2['qv'] = {'n': len(qs), 'ok': sum(pqc.check_quote(x, srcs, QTEXTS)['status'] in pqc.OK for x in qs)}
        e['neighbours'] = [{k: n.get(k) for k in ('id', 'u', 'v', 'distance')} for n in s.get('neighbours', [])]
        # ענן 21.12.2026 03:35: גרסאות קודמות של התחנה (טקסט בלבד – גרסת הדגם והסיבה להחלפה; בלי התמונות הישנות)
        e['prev'] = [{k: x.get(k) for k in ('model', 'reason')} for x in s.get('superseded', []) if x.get('model')]
        if s['status'] == 'passed' and s.get('file'):
            # ענן 20.12.2026: השוט קודם – שם שנגזר מ-file (למשל TP23_lishkat_hamedura) עלול להתאים לפריים ישן
            # בענף frames אחר, ואז הדף מציג את התחנה הישנה במקום הרענון שעבר בעין.
            names = [s['shot'], re.sub(r'^pano_|_v\d+[a-z]?\.jpg$', '', s['file'])]
            dst = os.path.join(out, 'p', s['id'] + '.jpg')
            src = None
            for nm in names:
                for L in local:
                    hits = sorted(glob.glob(os.path.join(L, '**', nm + '.jpg'), recursive=True), key=os.path.getmtime)
                    if hits: src = hits[-1]; break
                if src: break
            if src: shutil.copy(src, dst)
            else:
                for nm in names:
                    if nm in idx:
                        ref, path = idx[nm]
                        open(dst, 'wb').write(git('show', '%s:%s' % (ref, path), binary=True)); src = ref; break
            if src:
                if Image:
                    im = Image.open(dst).convert('RGB')
                    if im.width > 2048: im = im.resize((2048, 1024), Image.LANCZOS)
                    im.save(dst, quality=84, optimize=True)
                e['img'] = 'p/%s.jpg' % s['id']
            else:
                miss.append(s['id'])
        st.append(e)
    # ענן 22.12.2026 13:35: גרסת הדגם הנוכחית (models/VERSION) – הדף מראה אם תחנה רונדרה על גרסה קודמת
    try: model_now = open(os.path.join(ROOT, 'models/VERSION'), encoding='utf-8').read().strip()
    except OSError: model_now = ''
    # ענן 24.12.2026 05:34: מה השתנה בדגם ובאילו תחנות זה נראה (player/tour/model_changes.json) – כדי שדגם חדש שנוגע במזבח בלבד
    # לא יסמן את כל התחנות כ"ישנות"
    try: changes = json.load(open(os.path.join(ROOT, 'player/tour/model_changes.json'), encoding='utf-8'))
    except (OSError, ValueError): changes = []
    json.dump({'generated': d.get('generated'), 'model_now': model_now, 'model_changes': changes, 'stations': st}, open(os.path.join(out, 'stations.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    shutil.copy(os.path.join(ROOT, 'player/tour/site/index.html'), os.path.join(out, 'index.html'))
    # מעבדת המידות (19.12.2026): אותו lab.js של הסיור התלת-ממדי, ומאגר המידות שהמפרט מצטט
    shutil.copy(os.path.join(ROOT, 'player/tour/lab.js'), os.path.join(out, 'lab.js'))
    # רק השדות שהמעבדה מציגה (בלי guard_check הפנימי); רשומה בשורה
    K = ('id', 'component', 'axis_or_kind', 'value_amot', 'source', 'rambam', 'note', 'name')
    ms = [{k: m[k] for k in K if k in m} for m in json.load(open(os.path.join(ROOT, 'data/measures.json'), encoding='utf-8'))]
    open(os.path.join(out, 'measures.json'), 'w', encoding='utf-8').write('[\n' + ',\n'.join(json.dumps(m, ensure_ascii=False) for m in ms) + '\n]')
    print('stations %d, images %d, missing %s' % (len(st), sum(1 for e in st if e.get('img')), miss or '-'))


if __name__ == '__main__':
    main()
