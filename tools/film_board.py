#!/usr/bin/env python3
# film_board.py – "לוח הסרט המלא" (T-108): גיליון סיפור (storyboard) של כל סצנות הסרט מתוך הפריימים שכבר רונדרו בחווה,
# עם תקציב זמן לפי הקריינות, מקור לכל סצנה, בדיקות הלכה/סדר, ורשימת רינדור-מחדש לכל מה שחסר או ישן (הממציא, לילה ט 9.12.2026).
#
# שימוש:
#   python3 -I tools/film_board.py [--fetch] [--fonts work/fonts] [--out work/film_board] [--publish]
#   python3 -I tools/film_board.py --check [--index X.json] [--narration N.json] [--scenes S.json] --out DIR   (בלי תמונות; לבדיקות)
#
# מה הכלי עושה:
#  1. אינדקס: כל ענפי frames/<run_id> (עם --fetch – מושך את החסרים מ-origin, --depth 1), כל jpg נחלץ ל-<out>/frames/<run>/,
#     עובר tools/visual_qa.py (check) ומקבל גרסת מודל: קידומת V37_ / סיומת _v37 בשם → שם רשימת השוטים (…_v31.json) → טבלת הטריילרים
#     שבקובץ הסצנות → זמן הריצה מול היסטוריית models/VERSION. נשמר ל-<out>/index.json (אפשר להזין חזרה ב---index).
#  2. התאמה: כל סצנה ב-data/film_scenes_t108.json מקבלת את הפריימים שתואמים לתבניות שלה; מכל שם נשמרת הגרסה החדשה ביותר;
#     "טרי" = QA עבר וגרסת המודל ≥ min_version של הסצנה (הסיבה – בשדה why).
#  3. זמן: לכל סצנה צורך = מילים/2.3 + 2.5 ש' בין משפטים + 3 ש' נשימה; סצנה עם fixed_seconds (תמיד של שחר – האנימטיק T-231) קבועה;
#     היתרה עד 600 ש' (פחות כרטיסי פתיחה וסיום) מתחלקת לפי הצורך. מספר השוטים הדרוש = ceil(משך / 7 ש').
#  4. פלט: board.png (גיליון: פס זמן + כרטיס לכל סצנה – פריים ראשי ושני משניים, כותרת BA Vilna בריווח 0.2, מקורות, משך, מצב כיסוי),
#     board.html, report.json; ועם --publish: data/film_board_t108.json (התכנית) ו-shots/t108_rerender.json – רשימת שוטים לחווה
#     מהגדרות השוטים הקיימות ב-shots/*.json עבור סצנות שכיסוין ישן/חלקי (שם חדש T108_<סצנה>_<שם>).
#
# בדיקות (קוד יציאה 1 על FAIL):
#  B1 סדר הסצנות וכותרותיהן זהים לנוסח הקריינות;  B2 לכל סצנה מקור (מראי מקום מהקריינות) ו-why;  B3 סך הזמן = היעד;
#  B4 כל סצנה ארוכה מן הקריינות שלה;  B5 אין דם – לא בקול, לא בכותרת ולא בשם של שום פריים שמתאים לסצנה (זריקה/דם/blood/zrika);
#  B6 כל פריים שנבחר עבר visual_qa;  B7 אין כהן בפריים של ההיכל/הפרוכות (סצנות 9, 10, 11א – החלטת מיכאל, T-105);
#  B8 BA Vilna נמצא (WARN – אחרת גופן חלופי, לא לפרסום);  B9 entry_id של כל משפט קיים ב-entries/ (WARN);
#  B10 כיסוי – סצנה בלי שום פריים טרי (WARN), סצנה בלי שום פריים (WARN "חסר שוט").
# המודל אינו נפתח כלל. גופני BA Vilna פרטיים – נקראים מ---fonts ואינם במאגר.
import os, sys, re, json, glob, math, subprocess, datetime, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[1:]
def arg(k, d=None): return a[a.index(k) + 1] if k in a else d
OUT = os.path.abspath(arg('--out', os.path.join(ROOT, 'work', 'film_board')))
NARR = arg('--narration', os.path.join(ROOT, 'data', 'narration_film_final.json'))
SCN = arg('--scenes', os.path.join(ROOT, 'data', 'film_scenes_t108.json'))
FONTS = arg('--fonts', os.path.join(ROOT, 'work', 'fonts'))
INDEX = arg('--index'); CHECK = '--check' in a; FETCH = '--fetch' in a; PUBLISH = '--publish' in a
os.makedirs(OUT, exist_ok=True)
narr = json.load(open(NARR, encoding='utf-8')); cfg = json.load(open(SCN, encoding='utf-8'))
def git(*c): return subprocess.run(['git', '-C', ROOT] + list(c), capture_output=True, text=True).stdout

# ------------------------------------------------------------------ 1. אינדקס הפריימים
def model_timeline():
    """[(זמן ISO, גרסה)] מהיסטוריית models/VERSION (המאגר רדוד – מה שיש)."""
    tl = []
    for line in git('log', '--format=%H %cI', '--', 'models/VERSION').split('\n'):
        if not line.strip(): continue
        h, t = line.split()
        m = re.search(r'(\d+)', git('show', h + ':models/VERSION'))
        if m: tl.append((t, int(m.group(1))))
    return sorted(tl)

def run_version(fname, subject, when, tl):
    m = re.match(r'^V(\d+)_', fname) or re.search(r'_v(\d+)[a-z]?\.jpg$', fname)
    if m: return int(m.group(1)), 'שם הפריים'
    m = re.search(r'([\w-]+)\.json', subject or '')
    if m:
        lst = m.group(1); t = re.match(r'trailer_v(\d+)', lst)
        if t and t.group(1) in cfg.get('trailer_model_versions', {}): return cfg['trailer_model_versions'][t.group(1)], 'טבלת הטריילרים'
        v = re.search(r'(?:^|_)v(\d+)(?:_|$)', lst)
        if v and not t: return int(v.group(1)), 'שם רשימת השוטים'
    best = None
    for t, v in tl:
        if t <= when: best = v
    return (best, 'זמן הריצה') if best else (0, 'לא ידוע')

def build_index():
    import importlib.util
    spec = importlib.util.spec_from_file_location('visual_qa', os.path.join(ROOT, 'tools', 'visual_qa.py'))
    vq = importlib.util.module_from_spec(spec); spec.loader.exec_module(vq)
    if FETCH:
        for line in git('ls-remote', 'origin', 'refs/heads/frames/*').split('\n'):
            if not line.strip(): continue
            run = line.split('refs/heads/frames/')[1]
            if not git('rev-parse', '--verify', '-q', 'refs/remotes/origin/frames/' + run).strip():
                git('fetch', '-q', '--depth', '1', 'origin', 'frames/%s:refs/remotes/origin/frames/%s' % (run, run))
    tl = model_timeline(); idx = []
    for ref in git('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin/frames').split():
        run = ref.split('/')[-1]; subj, when = git('log', '-1', '--format=%s%x09%cI', ref).strip().split('\t')
        d = os.path.join(OUT, 'frames', run)
        if not os.path.isdir(d):
            os.makedirs(d, exist_ok=True)
            arch = subprocess.run(['git', '-C', ROOT, 'archive', ref], capture_output=True).stdout
            subprocess.run(['tar', '-x', '-C', d], input=arch)
        for f in sorted(glob.glob(os.path.join(d, '*.jpg'))):
            fn = os.path.basename(f); v, how = run_version(fn, subj, when, tl); q = vq.check(f)
            idx.append(dict(run=run, file=fn, path=os.path.relpath(f, OUT), version=v, version_from=how, when=when,
                            shots=re.search(r'([\w./-]+\.json)', subj).group(1) if '.json' in subj else '',
                            qa_ok=bool(q['ok']), qa_fail=q['fail'], brightness=q['brightness']))
    json.dump(idx, open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return idx

idx = json.load(open(INDEX, encoding='utf-8')) if INDEX else build_index()

def norm(fn):
    """שם השוט בלי גרסה ובלי מספר פריים של תנועה: V39_X / X_v37 / FIRE_v37_X / T101_S04_move_007 → שם אחד."""
    n = re.sub(r'\.jpg$', '', fn); n = re.sub(r'^V\d+_', '', n); n = re.sub(r'_v\d+[a-z]?(?=_|$)', '', n)
    return re.sub(r'_\d{3}$', '', n)

# ------------------------------------------------------------------ 2. התאמה וזמן
CH = []
def chk(cid, name, status, detail, src=''): CH.append(dict(id=cid, name=name, status=status, detail=detail, source=src))
BLOOD = re.compile(r'(^|[\s"״\'(])(ו?ה?דם|דמים|ו?ה?זריקה|זריקת|ה?דמו)([\s,.;:"״)]|$)')
BLOOD_EN = re.compile(r'zrika|blood|_dam_|dam_', re.I)

scenes_n = narr['scenes']; scenes_c = cfg['scenes']
order_n = [s['scene'] for s in scenes_n]; order_c = [s['scene'] for s in scenes_c]
chk('B1', 'סדר הסצנות זהה לנוסח הקריינות', 'PASS' if order_n == order_c else 'FAIL',
    'קריינות: %s | לוח: %s' % (' '.join(order_n), ' '.join(order_c)), 'data/narration_film_final.json')
byn = {s['scene']: s for s in scenes_n}
WPS, GAP, LT, SPS = cfg['words_per_second'], cfg['gap_between_sentences'], cfg['lead_tail_seconds'], cfg['seconds_per_shot']
rows = []
for c in scenes_c:
    n = byn.get(c['scene'])
    if not n: continue
    sents = n['sentences']; words = sum(len(s['text'].split()) for s in sents)
    need = words / WPS + GAP * max(0, len(sents) - 1) + LT
    srcs = []
    for s in sents:
        for p in re.split(r';\s*', s.get('source') or ''):
            if p and p not in srcs: srcs.append(p)
    pats = [re.compile(p) for p in c['patterns']]
    cand = {}
    for f in idx:
        nm = norm(f['file'])
        if not any(p.search(nm) or p.search(f['file']) for p in pats): continue
        if nm not in cand or (f['version'], f['run']) > (cand[nm]['version'], cand[nm]['run']): cand[nm] = f
    cand = list(cand.values())
    fresh = [f for f in cand if f['qa_ok'] and f['version'] >= c['min_version']]
    stale = [f for f in cand if f['qa_ok'] and f['version'] < c['min_version']]
    bad = [f for f in cand if not f['qa_ok']]
    def rank(f):  # עדיפות לתבנית הראשונה, אחר כך גרסה חדשה, ואז בהירות סבירה
        pi = next(i for i, p in enumerate(pats) if p.search(norm(f['file'])) or p.search(f['file']))
        return (pi, -f['version'], abs(f['brightness'] - 120))
    fresh.sort(key=rank); stale.sort(key=rank)
    rows.append(dict(scene=c['scene'], title=n['title'], words=words, sentences=len(sents), need=round(need, 1),
                     fixed=c.get('fixed_seconds'), fixed_from=c.get('fixed_from'), sources=srcs, why=c.get('why', ''),
                     min_version=c['min_version'], fresh=fresh, stale=stale, qa_bad=bad,
                     entry_ids=sorted({s.get('entry_id') for s in sents if s.get('entry_id')}),
                     spoken=' '.join(s['text'] for s in sents)))

T = cfg['target_seconds'] - cfg['open_card_seconds'] - cfg['close_card_seconds']
fixed = sum(r['fixed'] for r in rows if r['fixed']); flex = [r for r in rows if not r['fixed']]
need_flex = sum(r['need'] for r in flex); spare = T - fixed - need_flex
for r in rows:
    r['seconds'] = float(r['fixed']) if r['fixed'] else r['need'] + spare * r['need'] / need_flex
t = float(cfg['open_card_seconds'])
for r in rows:
    r['seconds'] = round(r['seconds'], 2); r['start'] = round(t, 2); t += r['seconds']; r['end'] = round(t, 2)
    r['shots_needed'] = 0 if r['fixed'] else max(2, math.ceil(r['seconds'] / SPS))
    pool = r['fresh'] + r['stale']
    if r['fixed'] and len(pool) > 3:   # סצנה קבועה (אנימטיק) – פריימים מפוזרים לאורך סדר התחנות
        srt = sorted(pool, key=lambda f: f['file']); pool = [srt[len(srt) // 6], srt[len(srt) // 2], srt[5 * len(srt) // 6]]
    r['chosen'] = pool[:max(3, r['shots_needed'])]
    nf = len(r['fresh'])
    r['coverage'] = 'מלא' if r['fixed'] or nf >= r['shots_needed'] else 'חלקי' if nf else 'ישן בלבד' if r['stale'] else 'חסר'
total = round(t + cfg['close_card_seconds'], 2)

chk('B2', 'מקור ו-why לכל סצנה', 'PASS' if all(r['sources'] and r['why'] for r in rows) else 'FAIL',
    '; '.join(r['scene'] for r in rows if not (r['sources'] and r['why'])) or '%d סצנות' % len(rows))
chk('B3', 'סך הזמן = %d ש\'' % cfg['target_seconds'], 'PASS' if abs(total - cfg['target_seconds']) < 0.5 and spare >= 0 else 'FAIL',
    'סה"כ %.1f ש\'; קבוע %.0f; צורך קריינות %.1f; מרווח %.1f' % (total, fixed, need_flex, spare))
short = [r['scene'] for r in rows if not r['fixed'] and r['seconds'] + 0.01 < r['need']]
chk('B4', 'כל סצנה ארוכה מן הקריינות שלה', 'FAIL' if short else 'PASS', ', '.join(short) or 'קצב %.1f מילים לשנייה' % WPS)
blood = [r['scene'] for r in rows if BLOOD.search(r['spoken']) or BLOOD.search(r['title'])]
blood += ['%s:%s' % (r['scene'], f['file']) for r in rows for f in r['fresh'] + r['stale'] if BLOOD_EN.search(f['file'])]  # כל המאגר של הסצנה, לא רק הנבחרים
chk('B5', 'אין דם – בקול, בכותרת ובפריים', 'FAIL' if blood else 'PASS', ', '.join(blood) or 'נקי', 'החלטת מיכאל; תמיד ד,א – טקסט בלבד')
qbad = ['%s:%s' % (r['scene'], f['file']) for r in rows for f in r['chosen'] if not f['qa_ok']]
chk('B6', 'כל פריים שנבחר עבר visual_qa', 'FAIL' if qbad else 'PASS', ', '.join(qbad) or '%d פריימים' % sum(len(r['chosen']) for r in rows))
kh = ['%s:%s' % (r['scene'], f['file']) for r in rows if r['scene'] in ('9', '10', '11א')
      for f in r['chosen'] if re.search(r'kohen|K164_|kohanim', f['file'], re.I)]
chk('B7', 'אין כהן בפריים של ההיכל והפרוכות', 'FAIL' if kh else 'PASS', ', '.join(kh) or 'נקי', 'T-105')
vil = [f for f in glob.glob(os.path.join(FONTS, '*')) if 'vilna' in os.path.basename(f).lower() and f.lower().endswith(('.otf', '.ttf'))] if FONTS and os.path.isdir(FONTS) else []
chk('B8', 'BA Vilna לכותרות (ריווח 0.2)', 'PASS' if vil or CHECK else 'WARN', os.path.basename(vil[0]) if vil else 'לא נמצא – גופן חלופי, לא לפרסום')
have = {os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(ROOT, 'entries', '*.json'))}
miss_e = sorted({'%s:%s' % (r['scene'], e) for r in rows for e in r['entry_ids'] if e not in have})
chk('B9', 'entry_id קיים ב-entries/', 'WARN' if miss_e else 'PASS', ', '.join(miss_e) or '%d ערכים' % len({e for r in rows for e in r['entry_ids']}))
gaps = ['%s (%s)' % (r['scene'], r['coverage']) for r in rows if r['coverage'] in ('ישן בלבד', 'חסר')]
chk('B10', 'כיסוי – פריים טרי לכל סצנה', 'WARN' if gaps else 'PASS', ', '.join(gaps) or 'לכל סצנה פריים טרי')

# ------------------------------------------------------------------ 3. רשימת רינדור-מחדש
shotdefs = {}
for p in sorted(glob.glob(os.path.join(ROOT, 'shots', '*.json')), key=os.path.getmtime):
    try: L = json.load(open(p, encoding='utf-8'))
    except Exception: continue
    if isinstance(L, dict): L = L.get('shots', [])
    for s in L if isinstance(L, list) else []:
        if isinstance(s, dict) and s.get('name') and ('loc' in s or 'marker' in s): shotdefs[s['name']] = (s, os.path.basename(p))
rerender, unresolved = [], []
for r in rows:
    if r['fixed'] or r['coverage'] == 'מלא': continue
    deficit = r['shots_needed'] - len(r['fresh'])
    for f in r['stale'][:deficit]:
        key = re.sub(r'\.jpg$', '', f['file']); d = shotdefs.get(key)
        if not d: unresolved.append('%s:%s' % (r['scene'], key)); continue
        s = dict(d[0]); s['name'] = 'T108_%s_%s' % (r['scene'].replace('א', 'a'), norm(f['file']))
        s['_from'] = '%s (%s, v%d < v%d)' % (key, d[1], f['version'], r['min_version'])
        rerender.append(s)
    if not r['fresh'] and not r['stale']: unresolved.append('%s: אין שוט – צריך מצלמה חדשה' % r['scene'])
chk('B11', 'רשימת רינדור-מחדש', 'INFO', '%d שוטים; בלי הגדרה: %s' % (len(rerender), ', '.join(unresolved) or 'אין'))

fails = [c for c in CH if c['status'] == 'FAIL']
rep = dict(tool='film_board', task='T-108', date=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
           total_seconds=total, frames_indexed=len(idx), runs=len({f['run'] for f in idx}), checks=CH,
           scenes=[{k: (v if k not in ('fresh', 'stale', 'qa_bad', 'chosen') else [dict(file=f['file'], run=f['run'], version=f['version']) for f in v])
                    for k, v in r.items() if k != 'spoken'} for r in rows],
           rerender=len(rerender), unresolved=unresolved)
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for c in CH: print('%-4s %-5s %s – %s' % (c['id'], c['status'], c['name'], c['detail']))
print('סה"כ %.1f ש\', %d פריימים מ-%d ריצות; כיסוי: %s' % (total, len(idx), rep['runs'], ' '.join('%s:%s' % (r['scene'], r['coverage']) for r in rows)))
if CHECK: sys.exit(1 if fails else 0)

if PUBLISH:
    plan = dict(tool='film_board', task='T-108', by=cfg['by'], date=rep['date'], target_seconds=cfg['target_seconds'], total_seconds=total,
                note='משך כל סצנה – הערכת מודל לפי קצב הקריינות, לא הלכה. הפריימים – מענפי frames/<run>; "טרי" = גרסת מודל ≥ min_version.',
                scenes=[dict(scene=r['scene'], title=r['title'], start=r['start'], end=r['end'], seconds=r['seconds'], words=r['words'],
                             sources=r['sources'], entry_ids=r['entry_ids'], coverage=r['coverage'], shots_needed=r['shots_needed'],
                             fixed_from=r['fixed_from'], min_version=r['min_version'], why=r['why'],
                             frames=[dict(file=f['file'], run=f['run'], version=f['version'], fresh=f in r['fresh']) for f in r['chosen']])
                        for r in rows])
    json.dump(plan, open(os.path.join(ROOT, 'data', 'film_board_t108.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(rerender, open(os.path.join(ROOT, 'shots', 't108_rerender.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ------------------------------------------------------------------ 4. הגיליון
from PIL import Image, ImageDraw, ImageFont
TF = next((f for f in vil if 'bold' in f.lower()), None) or (vil[0] if vil else '/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf')
BODY, BODYB = '/usr/share/fonts/truetype/freefont/FreeSerif.ttf', '/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf'
def F(p, s): return ImageFont.truetype(p, s)
MIRROR = {'(': ')', ')': '(', '[': ']', ']': '['}
def title_text(d, xr, y, s, size, fill, spacing=0.2, maxw=None):
    """כותרת מימין לשמאל, אות-אות, ריווח 0.2 em (החלטת מיכאל); maxw – מקטין את הגופן עד שהכותרת נכנסת."""
    while maxw and size > 18:
        f = F(TF, size); w = sum(d.textlength(t, font=f) + spacing * size * (0.5 if t == ' ' else 1) for t in re.findall(r'\d+|.', s))
        if w <= maxw: break
        size -= 2
    f = F(TF, size); x = xr
    for tk in re.findall(r'\d+|.', s):
        tk = MIRROR.get(tk, tk); w = d.textlength(tk, font=f); x -= w
        d.text((x, y), tk, font=f, fill=fill); x -= spacing * size * (0.5 if tk == ' ' else 1)
def rtl(d, xr, y, s, size, fill, bold=False, maxw=None):
    f = F(BODYB if bold else BODY, size)
    while maxw and d.textlength(s, font=f, direction='rtl') > maxw and len(s) > 4: s = s[:-2].rstrip() + '…'
    w = d.textlength(s, font=f, direction='rtl'); d.text((xr - w, y), s, font=f, fill=fill, direction='rtl')

BG, INK, MUT, GOLD = (24, 21, 17), (240, 232, 214), (170, 158, 136), (212, 172, 92)
COLC = {'מלא': (92, 168, 104), 'חלקי': (214, 170, 72), 'ישן בלבד': (204, 112, 64), 'חסר': (190, 64, 64)}
COLS, CW, TH = 3, 760, 428; CH_ = TH + 250; PADX = 40
HEADH = 250; nrow = math.ceil(len(rows) / COLS)
W, H = COLS * CW + (COLS + 1) * PADX, HEADH + nrow * (CH_ + PADX) + 80
im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
title_text(d, W - PADX, 28, 'לוח הסרט המלא – בית המקדש השני', 64, GOLD)
rtl(d, W - PADX, 112, 'T-108 · %d סצנות · %.0f שניות · %d פריימים מ-%d ריצות חווה · %s' % (len(rows), total, len(idx), rep['runs'], rep['date']), 30, MUT)
# פס הזמן
bx0, bx1, by = PADX, W - PADX, 170
d.rectangle([bx0, by, bx1, by + 44], fill=(48, 43, 36))
sc = (bx1 - bx0) / cfg['target_seconds']
for r in rows:
    xa, xb = bx1 - r['end'] * sc, bx1 - r['start'] * sc
    d.rectangle([xa + 1, by, xb - 1, by + 44], fill=COLC[r['coverage']])
    f = F(BODYB, 22); s = r['scene']
    if xb - xa > 30: d.text(((xa + xb) / 2 - d.textlength(s, font=f) / 2, by + 9), s, font=f, fill=BG)
for k in range(0, cfg['target_seconds'] + 1, 60):
    x = bx1 - k * sc; d.line([x, by + 44, x, by + 54], fill=MUT); f = F(BODY, 18); s = '%d:%02d' % (k // 60, k % 60)
    d.text((x - d.textlength(s, font=f) / 2, by + 56), s, font=f, fill=MUT)
def thumb(f, w, h):
    try: t = Image.open(os.path.join(OUT, f['path'])).convert('RGB')
    except Exception: return None
    r0 = t.width / t.height; t = t.crop(((t.width - t.height * w / h) / 2, 0, (t.width + t.height * w / h) / 2, t.height)) if r0 > w / h else t
    return t.resize((w, h), Image.LANCZOS)
for i, r in enumerate(rows):
    col, row = i % COLS, i // COLS
    x1 = W - PADX - col * (CW + PADX); x0 = x1 - CW; y0 = HEADH + row * (CH_ + PADX)
    d.rectangle([x0, y0, x1, y0 + CH_], fill=(36, 32, 27))
    ch = r['chosen']; mw = int(CW * 0.66); sw = CW - mw - 6; shh = (TH - 6) // 2
    slots = [(x1 - mw, y0, mw, TH), (x0, y0, sw, shh), (x0, y0 + shh + 6, sw, shh)]
    for k, (sx, sy, w_, h_) in enumerate(slots):
        if k < len(ch) and (tm := thumb(ch[k], w_, h_)):
            im.paste(tm, (sx, sy))
            if ch[k] not in r['fresh']:
                d.rectangle([sx, sy, sx + w_ - 1, sy + h_ - 1], outline=COLC['ישן בלבד'], width=5)
            f = F(BODY, 17); nm_ = norm(ch[k]['file']); lab = '%s · v%d' % (nm_, ch[k]['version'])
            while d.textlength(lab, font=f) > w_ - 16 and len(nm_) > 6: nm_ = nm_[:-2]; lab = '%s… · v%d' % (nm_, ch[k]['version'])
            d.rectangle([sx, sy + h_ - 26, sx + d.textlength(lab, font=f) + 12, sy + h_], fill=(0, 0, 0))
            d.text((sx + 6, sy + h_ - 24), lab, font=f, fill=INK)
        else:
            d.rectangle([sx, sy, sx + w_ - 1, sy + h_ - 1], fill=(52, 30, 28)); f = F(BODYB, 26)
            rtl(d, sx + w_ - 16, sy + h_ / 2 - 16, 'אין פריים – צריך שוט', 26 if k == 0 else 20, (220, 150, 140), bold=True)
    if r['fixed']:
        f = F(BODYB, 22); s = 'אנימטיק T-231 · %d ש\'' % r['fixed']
        d.rectangle([x1 - mw, y0, x1 - mw + d.textlength(s, font=f, direction='rtl') + 20, y0 + 36], fill=GOLD)
        rtl(d, x1 - mw + d.textlength(s, font=f, direction='rtl') + 10, y0 + 5, s, 22, BG, bold=True)
    ty = y0 + TH + 16
    title_text(d, x1 - 18, ty, '%s. %s' % (r['scene'], r['title']), 40, GOLD, maxw=CW - 200)
    badge = r['coverage']; f = F(BODYB, 24); bw = d.textlength(badge, font=f, direction='rtl') + 24
    d.rounded_rectangle([x0 + 16, ty + 6, x0 + 16 + bw, ty + 42], 8, fill=COLC[badge]); rtl(d, x0 + 4 + bw, ty + 10, badge, 24, BG, bold=True)
    rtl(d, x1 - 18, ty + 66, 'מקור: ' + '; '.join(r['sources']), 23, INK, maxw=CW - 36)
    rtl(d, x1 - 18, ty + 102, 'מ-%d:%02d עד %d:%02d · %.1f ש\' · %d מילים · שוטים טריים %d/%d · מודל ≥ v%d' % (
        r['start'] // 60, r['start'] % 60, r['end'] // 60, r['end'] % 60, r['seconds'], r['words'], len(r['fresh']),
        r['shots_needed'], r['min_version']), 22, MUT, maxw=CW - 36)
    rtl(d, x1 - 18, ty + 138, r['why'], 20, MUT, maxw=CW - 36)
    rtl(d, x1 - 18, ty + 172, 'ערכים: ' + ', '.join(r['entry_ids']), 20, MUT, maxw=CW - 36)
leg = '   '.join('■ %s' % k for k in COLC)
rtl(d, W - PADX, H - 60, 'מקרא כיסוי: ירוק – מלא, צהוב – חלקי, כתום – ישן בלבד (מסגרת כתומה = פריים ממודל ישן), אדום – חסר. כותרות BA Vilna ריווח 0.2. אין דם; בהיכל – בלי כהנים.', 22, MUT)
im.save(os.path.join(OUT, 'board.png'), optimize=True)
im.convert('RGB').save(os.path.join(OUT, 'board.jpg'), quality=86)

# board.html – עצמאי, RTL
e = html.escape
rowsh = ''.join('<tr><td>%s</td><td>%s</td><td>%.1f</td><td>%s</td><td style="color:%s">%s</td><td>%d/%d</td><td>%s</td></tr>' % (
    e(r['scene']), e(r['title']), r['seconds'], e('; '.join(r['sources'])), '#%02x%02x%02x' % COLC[r['coverage']], e(r['coverage']),
    len(r['fresh']), r['shots_needed'], e(', '.join(norm(f['file']) + ' v%d' % f['version'] for f in r['chosen']))) for r in rows)
chh = ''.join('<li><b>%s %s</b> – %s: %s</li>' % (e(c['id']), e(c['status']), e(c['name']), e(c['detail'])) for c in CH)
open(os.path.join(OUT, 'board.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8"><title>לוח הסרט המלא</title><style>body{font-family:serif;background:#181511;color:#f0e8d6;margin:24px}'
    'td,th{border-bottom:1px solid #444;padding:4px 8px;vertical-align:top}table{border-collapse:collapse}h1{letter-spacing:.2em;color:#d4ac5c}</style>'
    '<h1>לוח הסרט המלא (T-108)</h1><p>סה"כ %.1f ש\' · %d פריימים מ-%d ריצות · %s</p><ul>%s</ul><table><tr><th>סצנה</th><th>כותרת</th><th>ש\'</th><th>מקור</th><th>כיסוי</th><th>טרי/נדרש</th><th>פריימים</th></tr>%s</table>'
    % (total, len(idx), rep['runs'], e(rep['date']), chh, rowsh))
print('נכתב: %s/board.png, board.jpg, board.html, report.json%s' % (OUT, ' + data/film_board_t108.json, shots/t108_rerender.json' if PUBLISH else ''))
sys.exit(1 if fails else 0)
