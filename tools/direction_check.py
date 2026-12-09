#!/usr/bin/env python3
# direction_check.py – "מצפן הכיוונים": בודק צפון/דרום/מזרח/מערב וימין/שמאל בכל הטקסטים, בנתוני המסלול ובמודל (הממציא, סבב לילה י, 9.12.2026).
#
# רשם האמת: data/directions.json – לכל מקום/כלי: הכיוון המחייב (במחלוקת – הרמב"ם), הדעה האחרת ומי אומר אותה, המקור, אובייקטי המודל,
# ונקודות בנתוני המסלול (route_track/avoda_path). ועוד שלושה כללי לשון: הכבש – עולים בימין (מזרח) ויורדים בשמאל (זבחים ו,ג);
# שחיטת התמיד – של שחר בקרן צפונית מערבית, של בין הערביים בקרן מזרחית צפונית (תמיד ד,א); פשפשי השער הגדול – נכנסים בצפוני (מידות ד,ב).
#
# שלוש שכבות:
#   1. טקסט – entries/*.json, data/*.json, player/*.json|*.vtt, shots/*titles*.json: כל משפט שמזכיר מקום מן הרשם ומילת כיוון
#      (בצפון/לדרומו/המזרחית/מערבית...). כיוון שאינו המחייב ואינו מיוחס (דפוס המשנה, נוסח, מחלוקת, דעה, בטעות, במודל...) – FAIL;
#      כשבמשפט כמה כיוונים וכמה מקומות (שיוך לפי קרבה) – WARN לבדיקה ידנית; דעה אחרת מיוחסת, טבלת מחלוקות, ציטוט מקור, יומן – INFO.
#      לא נחשבים: תנועה ("צפונה", "הופך פניו לצפון"), יחס למקום עצמו ("במזרח הכבש" אינו טענה על הכבש), "מערב עד בוקר".
#   2. נתוני מסלול – תחנות ורגלי הכבש בצד הנכון ביחס למרכז המסגרת (העזרה/ההיכל/המזבח).
#   3. המודל – מרכז האובייקטים ביחס למרכז המסגרת (bpy לקריאה בלבד, או --objects JSON, או --no-model).
# סטייה שיש לה משימה פתוחה ברשם (pending_task, למשל T-315 – הלשכות לפי הרמב"ם) מסומנת PENDING ואינה מעכבת.
#
# שימוש:
#   python3 -I tools/direction_check.py [--blend work/model.blend | --objects objs.json | --no-model] [--out work/directions] [--no-png]
#        [--extra tour/info.json,tour/index.html]  (קבצים נוספים, למשל של הסיור בדפדפן) [--dump-objects objs.json]
#   פלט: report.json, report.html (עצמאי, RTL), compass.svg/png (מפת העזרה: ירוק – כמו ההכרעה, אדום – הפוך, מקווקו – המקום לפי ההכרעה).
#   קוד יציאה 1 אם יש FAIL. אינו משנה שום קובץ במאגר ואינו שומר את המודל.
#
# הרחבת לילה יא (T-321, T-322):
#   * פינות (axis "corner" עם corner_words): ארבע לשכות עזרת נשים (מידות ב,ה) – בטקסט "(דרום-מזרח)" / "דרומית מזרחית" ליד שם הלשכה,
#     ובמודל – מרכז הלשכה מול מרכז עזרת נשים בשני הצירים, ו-title_he של האובייקט מול הרשם.
#   * "סמוכין למערב" (axis "order", הכרעת T-326): המנייה מן המערב – בכל רצף (sequences) סדר המשנה = x עולה; ברטנורא ותפא"י על שקלים ו,ג.
#     (axis "near" – כל אובייקט במחצית המערבית – נשאר בקוד לעובדות אחרות.)
#   * שכבת "רשם": לכל עובדה עם lashon_refs – "אומת" רק כשהמקור רשום ב-data/lashon_verified.json (סוכן המקורות); אחרת "לא אומת" (INFO).
#   * שכבת "שוטים" (--shots shots/a.json,shots/b.json | --shots all): שוט שמזהה התחנה/המקום בשמו (payis, gazit, kiyor, shechita,
#     kevesh_up...), בשדה station, או בכותרת שלו (*_titles.json), מכוון את המצלמה (target) או מציב דמות (figures) בצד הלא נכון – FAIL.
import os, sys, re, json, glob, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

DIRS = {'צפון': ('ns', 1), 'דרום': ('ns', -1), 'מזרח': ('ew', 1), 'מערב': ('ew', -1)}
ROOTS = [('צפון', r'צפו[נן]'), ('דרום', r'דרו[םמ]'), ('מזרח', r'מזרח'), ('מערב', r'מערב')]
PREFIX_OK = re.compile(r'^(?:ו?ש?[בלמה]?ה?|ו?מ[ןן]?ה?|ו?כ?ש?)$')
FRAME_FALLBACK = {'ezrat_nashim': (39.5, 45.0), 'azara': (-126.5, 45.0), 'heichal': (-161.5, 45.0), 'altar': (-71.0, 36.0), 'har': (0.0, 0.0), 'kevesh': (-71.0, 5.8)}
ATTRIB = re.compile(r'דפוס|נוסח|נ"א|לפי המשנה|לשון המשנה|במשנה|דעה|דעת|שיטת|מחלוקת|לעומת|ראב"ד|רש"י|תוספות|תוי"ט|תוספות יום טוב|'
                    r'בטעות|הפוך|הופך|הפוכ|יש להעביר|להעביר|יועבר|לשעבר|עד v\d|במודל|המודל|v3\d|v4\d|T-\d{3}|סטייה|אחרים אומרים|יש אומרים|ויש')
CTX_INFO = ('disputes', 'quote_short', 'quote', 'sources_checked', 'notes', 'changes_vs_drafts', 'note', 'lashon', 'history')
WORD = r'[א-ת"\'׳״]'


def load_registry(path=None):
    return json.load(open(path or os.path.join(ROOT, 'data', 'directions.json'), encoding='utf-8'))


# ---------------- מילות כיוון ----------------
def dir_tokens(text):
    """רשימת (התחלה, סוף, כיוון, המילה, תואר_של_שם_אחר) – רק מילות מיקום; לא תנועה, לא זמן ולא טווח ("מצפון לדרום", "צפון-דרום")."""
    out = []
    for d, rx in ROOTS:
        for m in re.finditer(rx, text):
            s = m.start(); e = m.end()
            while s > 0 and re.match(WORD, text[s - 1]): s -= 1
            while e < len(text) and re.match(WORD, text[e]): e += 1
            w = text[s:e]; pre = text[s:m.start()]; suf = text[m.end():e]
            if not PREFIX_OK.match(pre): continue
            if d == 'מערב' and (re.match(r'\s+(?:עד|ועד|שבת|יום|יו"ט|פסח)', text[e:e + 8]) or suf.startswith('ב')): continue  # "מערב עד בוקר"
            if suf == 'ה' and pre in ('', 'ו'): continue                                  # צפונה/מזרחה – תנועה
            before = text[max(0, s - 14):s]
            if pre.startswith(('ל', 'ול')) and re.search(r'(?:פני\w*|פונ\w*|פנה|פנו|הופך|הפך|ראש[והםן]|רגלי\w*|אחורי\w*)\s+$', before): continue   # "הופך פניו לצפון"; "ראשו לדרום" (תמיד ד,א) – כיוון גוף, לא מקום (בודק הלכתי, לילה טו)
            adj = pre.endswith('ה') and suf in ('י', 'ית', 'יים', 'יות', 'ים')            # "לפשפש הצפוני" – תואר של שם אחר
            out.append([s, e, d, w, adj])
    out.sort()
    drop = set()
    for i in range(len(out) - 1):
        a, b = out[i], out[i + 1]
        gap = text[a[1]:b[0]]
        if re.fullmatch(r'\s*[-–־]\s*|\s+|\s+או\s+', gap) and DIRS[a[2]][0] == DIRS[b[2]][0] and a[2] != b[2] and (
                re.search(r'[-–־]|או', gap) or (a[3].startswith('מ') and b[3].startswith('ל')) or
                (b[3].startswith('ו') and re.search(r'בין\s+$', text[max(0, a[0] - 6):a[0]]))):
            drop.update((i, i + 1))
    return [tuple(t) for i, t in enumerate(out) if i not in drop]


def split_sentences(text):
    """משפטים (לפי . ! ? ושורה) ובתוכם פסוקיות (לפי ;)."""
    res = []
    for sm in re.finditer(r'[^.!?\n]+', text):
        sent = sm.group(0)
        res.append((sent, sent.split(';')))
    return res


def find_aliases(text, fact):
    hits = []
    for a in sorted(fact['aliases'], key=len, reverse=True):
        for m in re.finditer(re.escape(a), text):
            s, e = m.start(), m.end()
            if e < len(text) and re.match(r'[א-ת]', text[e]): continue                    # חלק ממילה ארוכה יותר
            if s > 0 and re.match(r'[א-ת]', text[s - 1]) and not re.match(r'[ובלמהש]', text[s - 1]): continue
            if any(text[max(0, s - len(x)):s] == x for x in fact.get('exclude_before', [])): continue
            if any(text[e:e + len(x)] == x for x in fact.get('exclude_after', [])): continue
            if any(s >= h[0] and e <= h[1] for h in hits): continue
            hits.append((s, e))
    return sorted(hits)


def classify(claim, fact, attributed, confidence, ctx_info):
    bind = fact['binding']
    ok = (set(claim) == set(bind)) if isinstance(bind, list) else claim == bind
    if ok: return 'OK'
    if ctx_info or attributed: return 'INFO'
    return 'WARN' if confidence == 'low' else 'FAIL'


def ref_attributes(fact, ref):
    """פריט בשרשרת שה-ref שלו הוא מקור הדעה האחרת (למשל 'מידות ה,ד') – הכיוון מיוחס לו."""
    if not ref: return False
    m = re.match(r'\s*(\S+\s+[א-ת]{1,2}),', ref)
    key = m.group(1) if m else ref.strip()[:8]
    return any(key in o.get('by', '') for o in fact.get('other', []))


def pair_direction(clause, hs, he, toks, f, other_aliases):
    """הכיוון של מקום אחד בפסוקית: (כיוון, ביטחון) או None."""
    def usable(t):
        s, e, d, w, adj = t
        if DIRS[d][0] != f['axis']: return False
        nxt = re.sub(r'^[\s\-–־]*\S*(?:צפו[נן]|דרו[םמ]|מזרח|מערב)\S*', '', clause[e:e + 40])      # "דרומית-מזרחית של..."
        nxt = re.sub(r'^\s*(?:של\s+)?', '', nxt)
        own = [a for a in f['aliases'] if nxt.startswith(a) or nxt.startswith('ו' + a)]
        if own and not re.match(r'\s*(?:,|\s+ו)\s*\S', nxt[len(own[0]) + (1 if nxt.startswith('ו') else 0):]):
            return False                                                                           # "במזרח הכבש" – יחס אל המקום (לא ראש רשימה)
        oth = [a for a in other_aliases if nxt.startswith(a)]
        if oth and not re.match(r'\s*(?:,|\s+ו)\s*\S', nxt[len(oth[0]):]): return False            # "בצפון הכבש" – טענה על מקום אחר
        if adj and not (0 <= s - he <= 2): return False                                            # תואר של שם אחר ("הכותל הדרומי")
        if re.match(r'^ו?מ', w) and not w.startswith(('מזרח', 'מערב')) and not f.get('from_ok'):
            if re.search(r'מן\s+$', clause[max(0, s - 4):s]) or re.match(r'^ו?מ(?:ה)?(?:צפו|דרו)', w) or re.match(r'^ו?מ(?:ה)?מ(?:זרח|ערב)', w):
                return False                                                                       # "השורה השנייה מן הדרום" – נקודת מוצא, לא מקום
        if re.search(r'מן\s+$', clause[max(0, s - 4):s]) and not f.get('from_ok'): return False
        return True
    cand = [t for t in toks if usable(t)]
    if not cand: return None
    def inv(t):
        between = clause[min(he, t[0]):max(hs, t[1])] if t[0] >= he else clause[t[1]:hs]
        if any(w in between for w in f.get('invert_words', [])):
            return {'צפון': 'דרום', 'דרום': 'צפון', 'מזרח': 'מערב', 'מערב': 'מזרח'}[t[2]]
        return t[2]
    # 1. ראש הסוגריים: "שלושה בצפון (g-50, בית המוקד)"
    op = clause.rfind('(', 0, hs); cl = clause.rfind(')', 0, hs)
    if op > cl:
        head = [t for t in cand if t[1] <= op and op - t[1] <= 12]
        if head: return inv(head[-1]), 'high'
        # תווית בסוגריים בלי ראש כיוון ("עצים למערכה (שער הדלק), ... לשחיטה בצפון") – הכיוון שמחוץ לסוגריים שייך לביטוי אחר (לילה יא)
        ce = clause.find(')', he); ce = len(clause) if ce < 0 else ce
        inside = [t for t in cand if t[0] > op and t[1] <= ce]
        if not inside: return None
        cand = inside
    # 2. אותו מקטע בין פסיקים
    a = max(clause.rfind(',', 0, hs), clause.rfind('،', 0, hs)) + 1
    b = clause.find(',', he); b = len(clause) if b < 0 else b
    seg = [t for t in cand if t[0] >= a and t[1] <= b]
    if seg and len({inv(t) for t in seg}) == 1: return inv(seg[0]), 'high'
    if seg: cand = seg
    # 3. הפסוקית כולה
    if len({inv(t) for t in cand}) == 1: return inv(cand[0]), 'high'
    best = min(cand, key=lambda t: (min(abs(t[0] - he), abs(hs - t[1])), 0 if t[0] >= he else 1))
    return inv(best), 'low'


def corner_pair(clause, hits, toks):
    """T-321: זוג מילות כיוון צמודות משני צירים ("דרום-מזרח", "דרומית מזרחית") – הפינה של המקום. (כיוונים, ביטחון) או None."""
    pairs = []
    for a, b in zip(toks, toks[1:]):
        if DIRS[a[2]][0] != DIRS[b[2]][0] and re.fullmatch(r'\s*[-–־]?\s*', clause[a[1]:b[0]]):
            pairs.append((a[0], b[1], [a[2], b[2]]))
    if not pairs: return None
    if len(pairs) == 1 and len(hits) == 1: return pairs[0][2], 'high'
    hs, he = hits[0]
    # אותו מקטע (בין פסיקים/סוגריים) – ביטחון גבוה; אחרת הקרוב ביותר – נמוך
    def seg(i):
        a = max(clause.rfind(',', 0, i), clause.rfind(';', 0, i), clause.rfind('–', 0, i - 1) if i > 1 else -1)
        return a
    same = [p for p in pairs if seg(p[0]) == seg(hs) or (clause.rfind('(', 0, p[0]) > he - 1 and p[0] - he <= 3)]
    if len(same) == 1: return same[0][2], 'high'
    best = min(pairs, key=lambda p: min(abs(p[0] - he), abs(hs - p[1])))
    return best[2], 'low'


def scan_text(text, reg, where, entry_id=None, path='', ref=None):
    """מחזיר רשימת ממצאים לטקסט אחד."""
    found = []
    if not text or not re.search('|'.join(rx for _, rx in ROOTS) + r'|ימין|שמאל', text): return found
    facts = reg['facts']; frames = reg['frames']
    parts = path.split('/')
    ctx_info = any(k in parts for k in CTX_INFO) or 'quote' in path
    def add(st, f_id, subj, claim, bind, txt, how, src, pend):
        found.append(dict(layer='טקסט', status=st, fact=f_id, subject=subj, claim=claim, binding=bind, where=where, path=path,
                          text=txt.strip()[:220], how=how, source=src, pending=pend))
    for sent, clauses in split_sentences(text):
        attributed = bool(ATTRIB.search(sent))
        for clause in clauses:
            toks = dir_tokens(clause)
            if not toks: continue
            mentions = {}
            for f in facts:
                if f.get('requires') and f['requires'] not in sent: continue
                fx = f
                if f.get('aliases_ctx') and (f['aliases_ctx']['requires'] in text or 'lish' in where):   # "הגולה" לבדה – רק בהקשר של לשכות
                    fx = dict(f, aliases=f['aliases'] + f['aliases_ctx']['aliases'])
                h = find_aliases(clause, fx)
                if h: mentions[f['id']] = (fx, h)
            # שיוך מובלע: בערך של המקום עצמו – "בדרום העזרה" בלי שם המקום
            if not mentions and entry_id and parts[-1] == 'summary':
                own = [f for f in facts if entry_id in ([f['entry']] if isinstance(f.get('entry'), str) else (f.get('entry') or []))]   # T-396: entry – מזהה או רשימה
                if len(own) == 1 and own[0]['axis'] != 'corner':
                    f = own[0]; fr = frames[f['frame']]
                    for (s, e, d, w, adj) in toks:
                        if DIRS[d][0] == f['axis'] and any(clause[e:].lstrip().startswith(x) for x in fr['words']):
                            add(classify(d, f, attributed, 'high', ctx_info), f['id'], f['subject'], d, f['binding'], clause,
                                'מובלע (שם הערך)', f['source'], f.get('pending_task'))
            for fid, (f, hits) in mentions.items():
                attr = attributed or ref_attributes(f, ref)
                if f['axis'] in ('near', 'order'): continue
                if f['axis'] == 'corner' and f.get('corner_words'):          # T-321: "(דרום-מזרח)", "מקצועה דרומית מזרחית"
                    r = corner_pair(clause, hits, toks)
                    if r:
                        cl, conf = r
                        add(classify(cl, f, attr, conf, ctx_info), fid, f['subject'], ' '.join(cl), ' '.join(f['binding']), clause,
                            'פינה' + (' – שיוך לפי קרבה' if conf == 'low' else ''), f['source'], f.get('pending_task'))
                    continue
                if f['axis'] == 'corner':
                    cm = re.search(r'קרן\s+(\S+?)[\s\-־–]+(\S+)', sent)
                    if not cm: continue
                    cl = [d for g in cm.groups() for d, rx in ROOTS if re.search(rx, g)]
                    if len(cl) != 2: continue
                    add(classify(cl, f, attr, 'high', ctx_info), fid, f['subject'], ' '.join(cl), ' '.join(f['binding']), sent, 'קרן', f['source'], f.get('pending_task'))
                    continue
                others = [a for g in facts if g['id'] != fid for a in g['aliases'] + g.get('aliases_ctx', {}).get('aliases', [])]
                res = [r for r in (pair_direction(clause, hs, he, toks, f, others) for hs, he in hits) if r]
                if not res: continue
                hi = [r for r in res if r[1] == 'high']
                claim, conf = (hi or res)[0]
                add(classify(claim, f, attr, conf, ctx_info), fid, f['subject'], claim, f['binding'], clause,
                    'שיוך לפי קרבה' if conf == 'low' else 'כיוון יחיד במקטע', f['source'], f.get('pending_task'))
        # כללי לשון
        for p in reg.get('patterns', []):
            if p.get('corner_rule'):
                if not re.search(r'נשחט|שחיטת|שוחט|השחיטה|שוחטים|נשחטין', sent): continue
                for cm in re.finditer(r'קרן\s+(\S+?)[\s\-־–]+(\S+)', sent):
                    cl = {d for g in cm.groups() for d, rx in ROOTS if re.search(rx, g)}
                    if len(cl) != 2: continue
                    pre = sent[max(0, cm.start() - 70):cm.start()]
                    me = [m.end() for m in re.finditer(r'בין הערבי?ים', pre)]; ms = [m.end() for m in re.finditer(r'שחר', pre)]
                    erev = bool(me) and (not ms or me[-1] > ms[-1])
                    want = {'מזרח', 'צפון'} if erev else {'צפון', 'מערב'}
                    if cl == want: continue
                    add('INFO' if (attributed or ctx_info) else 'FAIL', p['id'], p['name'], ' '.join(sorted(cl)), ' '.join(sorted(want)), sent, 'כלל לשון', p['source'], None)
                continue
            if p.get('requires') and not re.search(p['requires'], sent): continue
            for rx in p.get('bad', []):
                m = re.search(rx, sent)
                if m:
                    neg = re.search(r'(?:בטעות|אסור|לא)\s+(?:\S+\s+)?$', sent[:m.start()])
                    add('INFO' if (ctx_info or neg) else 'FAIL', p['id'], p['name'], m.group(0), '', sent, 'כלל לשון', p['source'], None)
                    break
    return found


def walk_json(obj, path='', ref=None):
    """(נתיב, מחרוזת, ref של הפריט שבו היא נמצאת – לייחוס פריטי שרשרת למקורם)."""
    if isinstance(obj, str): yield path, obj, ref
    elif isinstance(obj, dict):
        r = obj.get('ref') if isinstance(obj.get('ref'), str) else ref
        for k, v in obj.items():
            if k != 'ref': yield from walk_json(v, path + '/' + str(k), r)
    elif isinstance(obj, list):
        for i, v in enumerate(obj): yield from walk_json(v, path + '/' + str(i), ref)


def text_files(root=ROOT):
    fs = [p for p in sorted(glob.glob(os.path.join(root, 'entries', '*.json'))) if os.path.basename(p) not in ('bundle.json', 'schema.json')]
    fs += [p for p in sorted(glob.glob(os.path.join(root, 'data', '*.json'))) if os.path.basename(p) != 'directions.json']
    fs += sorted(glob.glob(os.path.join(root, 'player', '*.json'))) + sorted(glob.glob(os.path.join(root, 'player', '*.vtt')))
    fs += sorted(glob.glob(os.path.join(root, 'shots', '*titles*.json')))
    return fs


def scan_repo(reg, root=ROOT, extra=()):
    found = []; n = 0
    for p in list(text_files(root)) + [x for x in extra if os.path.exists(x)]:
        rel = os.path.relpath(p, root)
        name = rel if not rel.startswith('..') else os.path.basename(p)
        if p.endswith('.vtt'):
            n += 1; found += scan_text(open(p, encoding='utf-8').read(), reg, name, path='/vtt'); continue
        if not p.endswith('.json'):     # HTML/JS: כל מחרוזת עברית בנפרד (מחרוזות JSON מוטמעות)
            raw = open(p, encoding='utf-8', errors='replace').read()
            for m in re.finditer(r'"((?:[^"\\\n]|\\.){3,2000})"', raw):
                t = m.group(1)
                if re.search(r'[א-ת]{3}', t):
                    t = t.replace('\\"', '"').replace('\\n', '\n'); n += 1
                    found += scan_text(t, reg, name, path='/html')
            continue
        try: d = json.load(open(p, encoding='utf-8'))
        except Exception: continue
        eid = d.get('id') if rel.startswith('entries') and isinstance(d, dict) else None
        for path, s, ref in walk_json(d):
            n += 1; found += scan_text(s, reg, rel, entry_id=eid, path=path, ref=ref)
    return found, n


# ---------------- המודל ----------------
def model_bounds_bpy(blend):
    import bpy
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=blend)
    out = {}
    for o in bpy.data.objects:
        if o.type == 'EMPTY' and o.instance_collection and not o.hide_render and o.name.startswith(('kohen_', 'levi_')):   # T-322: דמויות
            out.setdefault('__figures__', {})[o.name] = [round(v, 3) for v in o.matrix_world.translation] + [str(o.get('station', ''))]
            continue
        if o.type != 'MESH' or o.hide_render: continue
        if any(c.name.startswith('archive') for c in o.users_collection): continue
        base = o.name.split('__')[0]
        if o.get('side'): out.setdefault('__sides__', {}).setdefault(base, str(o.get('side')))    # תיוג side (T-263)
        if o.get('title_he'): out.setdefault('__titles__', {}).setdefault(base, str(o.get('title_he')))   # T-321: "(דרום-מזרח)" בכותרת
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        b = [min(v.x for v in bb), max(v.x for v in bb), min(v.y for v in bb), max(v.y for v in bb)]
        if base in out:
            a = out[base]; out[base] = [min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3])]
        else: out[base] = b
    return out


def center(b): return ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2)


def frame_center(reg, bounds, frame):
    for p in reg['frames'].get(frame, {}).get('prefixes', []):
        if bounds and p in bounds: return center(bounds[p])
    return FRAME_FALLBACK[frame]


def side_of(pt, fc, axis, tol=0.5):
    if axis == 'ns': dv = pt[1] - fc[1]; return ('צפון' if dv > tol else 'דרום' if dv < -tol else None), dv
    dv = pt[0] - fc[0]; return ('מזרח' if dv > tol else 'מערב' if dv < -tol else None), dv


def corner_of(pt, fc, tol=0.5):
    return [d for d in (side_of(pt, fc, 'ns', tol)[0], side_of(pt, fc, 'ew', tol)[0]) if d]


def same_dirs(a, b):
    a = [a] if isinstance(a, str) else list(a); b = [b] if isinstance(b, str) else list(b)
    return set(a) == set(b)


def title_dirs(title, axis):
    """כיווני המיקום שבכותרת אובייקט ("לשכת הנזירים (דרום-מזרח)"), לפי הציר; פינה – כל הכיוונים."""
    m = re.search(r'\(([^)]*)\)', title or '')
    if not m: return []
    ds = [t[2] for t in dir_tokens(m.group(1).replace('-', ' '))]
    return ds if axis == 'corner' else [d for d in ds if DIRS[d][0] == axis]


def bbox_of(bounds, names):
    bs = [bounds[p] for p in names if p in bounds and not p.startswith('__')]
    if not bs: return None
    return [min(x[0] for x in bs), max(x[1] for x in bs), min(x[2] for x in bs), max(x[3] for x in bs)]


def check_model(reg, bounds):
    res = []
    for f in reg['facts']:
        if not f.get('model'): continue
        if f['axis'] == 'facing' or not isinstance(f['model'], list): continue   # כיוון פנים (D30) – figure_census F16; 'model' שם הוא הערת מצב (בודק הלכתי, לילה טו)
        for p in f['model']:                                            # T-321: כותרת האובייקט מול הרשם
            td = title_dirs((bounds.get('__titles__') or {}).get(p), f['axis'])
            if td and not same_dirs(td, f['binding']):
                res.append(dict(layer='מודל', status='FAIL', fact=f['id'], subject=f['subject'] + ' – כותרת', claim=' '.join(td),
                                binding=' '.join(f['binding']) if isinstance(f['binding'], list) else f['binding'],
                                text='title_he של %s: "%s"' % (p, bounds['__titles__'][p]), source=f['source'], pending=f.get('pending_task')))
        if f['axis'] == 'corner':
            b = bbox_of(bounds, f['model'])
            if not b:
                res.append(dict(layer='מודל', status='WARN', fact=f['id'], subject=f['subject'], claim='—', binding=' '.join(f['binding']),
                                text='אובייקט חסר במודל: ' + ', '.join(f['model']), source=f['source'], pending=f.get('pending_task'))); continue
            fc = frame_center(reg, bounds, f['frame']); got = corner_of(center(b), fc)
            st = 'OK' if same_dirs(got, f['binding']) else ('PENDING' if f.get('pending_task') else 'FAIL')
            res.append(dict(layer='מודל', status=st, fact=f['id'], subject=f['subject'], claim=' '.join(got) or 'במרכז', binding=' '.join(f['binding']),
                            text='מרכז %s (%.1f, %.1f) מול מרכז %s (%.1f, %.1f)' % ('/'.join(f['model']), center(b)[0], center(b)[1],
                                 reg['frames'][f['frame']]['he'], fc[0], fc[1]), source=f['source'], pending=f.get('pending_task'), bbox=b, frame=f['frame'], axis='corner'))
            continue
        if f['axis'] == 'order':                                         # T-326: "סמוכין למערב" = המנייה מן המערב
            for sq in f.get('sequences', []):
                ps = [p for p in sq['model'] if p in bounds]
                if len(ps) < 2: continue
                xs = [center(bounds[p])[0] for p in ps]
                frm = f['binding']                                       # מערב: x עולה לפי סדר המשנה
                ok = all(b > a for a, b in zip(xs, xs[1:])) if frm == 'מערב' else all(b < a for a, b in zip(xs, xs[1:]))
                pend = sq.get('pending_task') or f.get('pending_task')
                bb = [min(bounds[p][0] for p in ps), max(bounds[p][1] for p in ps), min(bounds[p][2] for p in ps), max(bounds[p][3] for p in ps)]
                res.append(dict(layer='מודל', status='OK' if ok else ('PENDING' if pend else 'FAIL'), fact=f['id'], subject='%s – %s' % (f['subject'], sq['side']),
                                claim='סדר x: ' + ' ← '.join('%s %.0f' % (p, x) for p, x in zip(ps, xs)), binding='המנייה מן ה' + frm,
                                text='%s (%s)%s' % (', '.join(ps), sq['source'], '' if ok else ' – ' + sq.get('note', f.get('note', ''))[:90]),
                                source=f['source'], pending=pend, bbox=bb, frame=f['frame'], axis='order'))
            continue
        if f['axis'] == 'near':                                          # "סמוכין למערב" – כל אובייקט לחוד
            fc = frame_center(reg, bounds, f['frame'])
            for p in f['model']:
                if p not in bounds: continue
                b = bounds[p]; got, dv = side_of(center(b), fc, 'ew')
                ok = got == f['binding']
                tt = (bounds.get('__titles__') or {}).get(p, p)
                res.append(dict(layer='מודל', status='OK' if ok else ('PENDING' if f.get('pending_task') else 'FAIL'), fact=f['id'], subject='%s – %s' % (f['subject'], tt),
                                claim='במחצית ה%s' % (got or 'אמצע'), binding='סמוך ל' + f['binding'],
                                text='%s: מרכז x=%.1f מול אמצע %s x=%.1f (%+.1f אמה)%s' % (p, center(b)[0], reg['frames'][f['frame']]['he'], fc[0], dv,
                                     '' if ok else ' – ' + f.get('note', '')[:90]), source=f['source'], pending=f.get('pending_task'), bbox=b, frame=f['frame'], axis='near'))
            continue
        bs = [bounds[p] for p in f['model'] if p in bounds and p != '__sides__']
        if not bs:
            res.append(dict(layer='מודל', status='WARN', fact=f['id'], subject=f['subject'], claim='—', binding=f['binding'],
                            text='אובייקט חסר במודל: ' + ', '.join(f['model']), source=f['source'], pending=f.get('pending_task'))); continue
        b = [min(x[0] for x in bs), max(x[1] for x in bs), min(x[2] for x in bs), max(x[3] for x in bs)]
        fc = frame_center(reg, bounds, f['frame']); got, dv = side_of(center(b), fc, f['axis'])
        st = 'OK' if got == f['binding'] else ('PENDING' if f.get('pending_task') else 'FAIL')
        for p in f['model']:
            tag = (bounds.get('__sides__') or {}).get(p)
            if tag and tag != f['binding']:
                res.append(dict(layer='מודל', status='FAIL', fact=f['id'], subject=f['subject'] + ' – תיוג', claim=tag, binding=f['binding'],
                                text='התכונה side של %s היא "%s" (המקום בפועל: %s) – התיוג לא עודכן' % (p, tag, got), source=f['source'], pending=f.get('pending_task')))
        res.append(dict(layer='מודל', status=st, fact=f['id'], subject=f['subject'], claim=got or 'על הציר', binding=f['binding'],
                        text='מרכז %s (%.1f, %.1f) מול מרכז %s (%.1f, %.1f): הפרש %.1f אמה' % ('/'.join(f['model']), center(b)[0], center(b)[1],
                             reg['frames'][f['frame']]['he'], fc[0], fc[1], dv), source=f['source'], pending=f.get('pending_task'), bbox=b, frame=f['frame'], axis=f['axis']))
    return res


def check_data(reg, bounds, root=ROOT):
    res = []; cache = {}
    def stations(fn):
        if fn not in cache:
            p = os.path.join(root, fn)
            cache[fn] = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
        return cache[fn]
    for f in reg['facts']:
        for dp in f.get('data_points', []):
            d = stations(dp['file'])
            for s in d.get('stations', []):
                if s.get('key') not in dp['keys'] or not s.get('pos'): continue
                fc = frame_center(reg, bounds, f['frame']); got, dv = side_of(s['pos'], fc, f['axis'])
                mb = [bounds[p] for p in f.get('model', []) if bounds and p in bounds]
                model_ok = bool(mb) and side_of(center(mb[0]), fc, f['axis'])[0] == f['binding']
                note = ''
                if got != f['binding']:
                    # המודל כבר כהכרעה והנתונים לא – סתירה של ממש; אחרת – סטייה ידועה עם משימה פתוחה
                    st = 'FAIL' if (model_ok or not f.get('pending_task')) else 'PENDING'
                    if model_ok: note = ' – המודל כבר בצד ה%s; הנתונים לא עודכנו' % f['binding']
                else:
                    st = 'OK'
                    if mb and dp.get('near_model'):
                        b = mb[0]; dx = max(b[0] - s['pos'][0], 0, s['pos'][0] - b[1]); dy = max(b[2] - s['pos'][1], 0, s['pos'][1] - b[3])
                        dist = (dx * dx + dy * dy) ** 0.5
                        if dist > dp['near_model']: st = 'FAIL'; note = ' – רחוקה %.1f אמה מ-%s' % (dist, f['model'][0])
                res.append(dict(layer='נתונים', status=st, fact=f['id'], subject=f['subject'], claim=got or 'על הציר', binding=f['binding'],
                                where=dp['file'], text='תחנה %s (%s) ב-(%.1f, %.1f): %s%s' % (s['key'], s.get('title', ''), s['pos'][0], s['pos'][1], dp['why'], note),
                                source=f['source'], pending=f.get('pending_task'), pos=s['pos'][:2], model_center=center(mb[0]) if mb else None))
    # R01 – רגלי הכבש: עלייה במזרח (x גדול ממרכז הכבש), ירידה במערב
    kc = center(bounds['kevesh']) if bounds and 'kevesh' in bounds else FRAME_FALLBACK['kevesh']
    for s in stations('data/route_track_tamid.json').get('stations', []):
        for leg in s.get('legs', []):
            k = leg.get('kind', '')
            if not k.startswith('kevesh_') or not leg.get('pts'): continue
            up = k.startswith('kevesh_up'); x = leg['pts'][0][0] if up else leg['pts'][-1][0]
            ok = (x > kc[0]) if up else (x < kc[0])
            heels = k.endswith('_heels')     # הנסכים – "חוזרין על עקביהן" (זבחים ו,ג; T-302): יוצא מן הכלל
            res.append(dict(layer='נתונים', status='OK' if ok else ('INFO' if heels else 'FAIL'), fact='R01', subject='הכבש – %s' % ('עלייה בימין' if up else 'ירידה בשמאל'),
                            claim='מזרח' if x > kc[0] else 'מערב', binding='מזרח' if up else 'מערב', where='data/route_track_tamid.json',
                            text='תחנה %s, רגל %s: x=%.2f מול מרכז הכבש %.2f' % (s.get('key'), k, x, kc[0]), source='זבחים ו,ג; M037', pending=None))
    # R02 – מקום השחיטה של שחר: צפון-מערב למרכז המזבח
    ac = frame_center(reg, bounds, 'altar')
    for s in stations('data/avoda_path.json').get('stations', []):
        if s.get('key') == 'shechita' and s.get('pos'):
            ok = s['pos'][0] < ac[0] and s['pos'][1] > ac[1]
            res.append(dict(layer='נתונים', status='OK' if ok else 'FAIL', fact='R02', subject='שחיטת תמיד של שחר – קרן צפונית מערבית',
                            claim='%s %s' % ('צפון' if s['pos'][1] > ac[1] else 'דרום', 'מערב' if s['pos'][0] < ac[0] else 'מזרח'), binding='צפון מערב',
                            where='data/avoda_path.json', text='תחנת השחיטה ב-(%.1f, %.1f), מרכז המזבח (%.1f, %.1f)' % (s['pos'][0], s['pos'][1], ac[0], ac[1]),
                            source='תמיד ד,א (לשון אומתה – lashon_verified)', pending=None))
    return res


# ---------------- רשם: אימות לשון (T-321) ----------------
def norm_ref(r): return re.sub(r'[\s"״׳\']+', '', r or '')


def check_lashon(reg, root=ROOT):
    """לכל עובדה/כלל עם lashon_refs: "אומת" רק כשהמקור רשום ב-data/lashon_verified.json; אחרת "לא אומת" (INFO, אינו מעכב)."""
    p = os.path.join(root, 'data', 'lashon_verified.json')
    refs = {}
    if os.path.exists(p):
        try: refs = {norm_ref(k): v for k, v in json.load(open(p, encoding='utf-8')).get('refs', {}).items()}
        except Exception: refs = {}
    res = []
    for f in reg['facts'] + reg.get('patterns', []):
        for r in f.get('lashon_refs', []):
            v = refs.get(norm_ref(r))
            res.append(dict(layer='רשם', status='OK' if v else 'INFO', fact=f['id'], subject=f.get('subject', f.get('name', '')), claim='אומת' if v else 'לא אומת',
                            binding=r, where='data/lashon_verified.json', text=(v.get('quote', '')[:120] + ' – ' + v.get('url', '')[:90]) if isinstance(v, dict) else
                            'המקור עדיין אינו ב-lashon_verified.json – הלשון לא אומתה (סוכן המקורות)', source=f.get('source', ''), pending=None))
    return res


# ---------------- שוטים (T-322) ----------------
def shot_files(spec, root=ROOT):
    if spec in ('all', '*'): return sorted(glob.glob(os.path.join(root, 'shots', '*.json')))
    out = []
    for x in spec.split(','):
        x = x.strip()
        if not x: continue
        out += sorted(glob.glob(x if os.path.isabs(x) else os.path.join(root, x))) or [os.path.join(root, x)]
    return out


def shot_hits(name, reg, station=None):
    """[(רשומת shot_keys, from_) ...] לפי מזהי התחנה/המקום בשם השוט (מופרדים ב-_), או בשדה station."""
    n = '_' + (station or name).lower() + '_'
    out = []
    for sk in reg.get('shot_keys', []):
        for k in sk['keys']:
            m = re.search(r'_(from_)?' + re.escape(k) + r'\d*(?=_)', n)
            if not m: continue
            if any(n[m.end():].startswith('_' + x) for x in sk.get('exclude_after', [])): continue
            out.append((sk, bool(m.group(1)))); break
    # "kevesh_up" כולל גם "kevesh": הכלל המפורט גובר
    if any(sk.get('rule', '').startswith('R01') for sk, _ in out): out = [(sk, fr) for sk, fr in out if sk.get('fact') != 'D09']
    return out


def judge_point(reg, bounds, sk, pt, name):
    """(מצב, נמצא, מחייב, טקסט, מרכז האובייקט) לנקודה אחת (מטרת המצלמה, מקומה, או דמות)."""
    facts = {f['id']: f for f in reg['facts']}
    if sk.get('rule') == 'R02':
        ac = frame_center(reg, bounds, 'altar')
        erev = bool(re.search(r'erev|bein|arbayim|haarbayim', name.lower()))
        want = ['מזרח', 'צפון'] if erev else ['צפון', 'מערב']
        got = corner_of(pt, ac)
        return ('OK' if same_dirs(got, want) else 'FAIL'), ' '.join(got), ' '.join(want), 'מול מרכז המזבח (%.1f, %.1f); %s' % (
            ac[0], ac[1], 'תמיד של בין הערביים' if erev else 'תמיד של שחר'), ac
    if sk.get('rule', '').startswith('R01'):
        kc = center(bounds['kevesh']) if bounds and 'kevesh' in bounds else FRAME_FALLBACK['kevesh']
        up = sk['rule'] == 'R01up'; got = 'מזרח' if pt[0] > kc[0] else 'מערב'; want = 'מזרח' if up else 'מערב'
        return ('OK' if got == want else 'FAIL'), got, want, '%s: x=%.1f מול מרכז הכבש %.1f (זבחים ו,ג)' % ('עלייה בימין' if up else 'ירידה בשמאל', pt[0], kc[0]), kc
    f = facts[sk['fact']]
    fc = frame_center(reg, bounds, f['frame'])
    got = corner_of(pt, fc) if f['axis'] == 'corner' else [d for d in [side_of(pt, fc, f['axis'])[0]] if d]
    mb = bbox_of(bounds, f.get('model', [])) if bounds else None
    ok = same_dirs(got, f['binding'])
    txt = 'מול מרכז %s (%.1f, %.1f)' % (reg['frames'][f['frame']]['he'], fc[0], fc[1])
    if not ok:
        model_ok = bool(mb) and same_dirs(corner_of(center(mb), fc) if f['axis'] == 'corner' else [side_of(center(mb), fc, f['axis'])[0]], f['binding'])
        st = 'PENDING' if (f.get('pending_task') and not model_ok) else 'FAIL'
        if not got: st = 'WARN'
        if mb: txt += '; %s במודל ב-(%.1f, %.1f)' % ('/'.join(f['model']), center(mb)[0], center(mb)[1])
        fr = bbox_of(bounds, reg['frames'][f['frame']].get('prefixes', [])) if (bounds and sk.get('frame_inside_warn')) else None
        if st == 'FAIL' and fr and fr[0] <= pt[0] <= fr[1] and fr[2] <= pt[1] <= fr[3]:
            st = 'WARN'; txt += '; המטרה על %s עצמו (לא על המקום)' % reg['frames'][f['frame']]['he']
    else:
        st = 'OK'
        if mb and sk.get('near'):
            dx = max(mb[0] - pt[0], 0, pt[0] - mb[1]); dy = max(mb[2] - pt[1], 0, pt[1] - mb[3]); dist = (dx * dx + dy * dy) ** 0.5
            if dist > sk['near']: st = 'WARN'; txt += '; רחוק %.1f אמה מ-%s' % (dist, f['model'][0])
    return st, ' '.join(got) or 'על הציר', ' '.join(f['binding']) if isinstance(f['binding'], list) else f['binding'], txt, center(mb) if mb else None


def load_shot_list(p):
    try: d = json.load(open(p, encoding='utf-8'))
    except Exception: return None
    if isinstance(d, dict): d = d.get('shots', [])
    return d if isinstance(d, list) else None


def check_shots(reg, bounds, files, root=ROOT):
    """שכבת השוטים: מזהה בשם/station/כותרת → המקום ברשם; target (או loc ב-from_, או figures) בצד הלא נכון – FAIL."""
    res = []; skipped = 0
    facts = {f['id']: f for f in reg['facts']}
    index = {}                                       # שם שוט → (שוט, קובץ) מכל רשימות השוטים במאגר (לפענוח הכותרות)
    for p in sorted(glob.glob(os.path.join(root, 'shots', '*.json'))) + list(files):
        if 'titles' in os.path.basename(p): continue
        for s in load_shot_list(p) or []:
            if isinstance(s, dict) and s.get('name'): index.setdefault(s['name'], (s, p))
    def emit(sk, s, pt, kind, rel, via, multi):
        st, got, want, txt, mc = judge_point(reg, bounds, sk, pt, s['name'])
        if st == 'FAIL' and s.get('direction_exempt'): st = 'INFO'; txt += ' – direction_exempt: ' + str(s['direction_exempt'])[:80]
        elif st == 'FAIL' and multi: st = 'WARN'; txt += ' – כמה מקומות בשם השוט (שוט רחב?)'
        fid = sk.get('fact') or sk.get('rule')[:3]
        subj = facts[sk['fact']]['subject'] if sk.get('fact') else {'R02': 'שחיטת התמיד', 'R01up': 'הכבש – עלייה בימין', 'R01down': 'הכבש – ירידה בשמאל'}[sk['rule']]
        src = facts[sk['fact']]['source'] if sk.get('fact') else ('תמיד ד,א' if sk['rule'] == 'R02' else 'זבחים ו,ג; M037')
        res.append(dict(layer='שוטים', status=st, fact=fid, subject=subj, claim=got, binding=want, where=rel, path='/' + s['name'],
                        text='%s %s (%.1f, %.1f) %s [%s]' % (kind, s['name'], pt[0], pt[1], txt, via), source=src,
                        pending=facts[sk['fact']].get('pending_task') if sk.get('fact') else None, pos=list(pt[:2]),
                        cam=list(s['loc'][:2]) if s.get('loc') else None, model_center=list(mc) if mc else None))
    for p in files:
        rel = os.path.relpath(p, root); rel = rel if not rel.startswith('..') else os.path.basename(p)
        lst = load_shot_list(p)
        if lst is None: continue
        if 'titles' in os.path.basename(p):          # [זמן, שוט ראשון, שוט אחרון, כותרת, מקור]
            for row in lst:
                if not (isinstance(row, list) and len(row) >= 4 and isinstance(row[3], str)): continue
                ment = []
                for f in reg['facts']:
                    if f['axis'] in ('near', 'order') or not f['aliases']: continue
                    fx = dict(f, aliases=f['aliases'] + f.get('aliases_ctx', {}).get('aliases', [])) if f.get('aliases_ctx') and 'לשכ' in row[3] else f
                    if find_aliases(row[3], fx): ment.append(f['id'])
                if len(ment) != 1: continue          # כותרת של כמה מקומות – לא מכריעה על שוט אחד
                sk = next((k for k in reg.get('shot_keys', []) if k.get('fact') == ment[0]), {'fact': ment[0]})
                for nm in {row[1], row[2]}:
                    s = index.get(nm, (None,))[0]
                    if not s: continue
                    if not s.get('target'): skipped += 1; continue
                    emit(sk, s, s['target'], 'מטרת המצלמה של', rel, 'כותרת: ' + row[3][:40], False)
            continue
        for s in lst:
            if not isinstance(s, dict) or not s.get('name'): continue
            hits = shot_hits(s['name'], reg, s.get('station'))
            if not hits: continue
            if not s.get('target') and not s.get('figures'): skipped += 1; continue
            multi = len({sk.get('fact') or sk.get('rule') for sk, _ in hits}) > 1
            for sk, from_ in hits:
                if from_ and s.get('loc'): emit(sk, s, s['loc'], 'מקום המצלמה (from_) של', rel, 'שם', multi)
                elif s.get('target'): emit(sk, s, s['target'], 'מטרת המצלמה של', rel, 'station' if s.get('station') else 'שם', multi)
                for fg in s.get('figures') or []:
                    pt = fg.get('pos') if isinstance(fg, dict) else fg
                    if pt: emit(sk, s, pt, 'דמות (%s) בשוט' % (fg.get('role', '') if isinstance(fg, dict) else ''), rel, 'figures', multi)
    return res, skipped


def figure_station_table(root=ROOT):
    """T-334: data/figure_stations.json (מפקד הדמויות) – תחנה לכל דמות שאין לה שדה station במודל."""
    try: return {k: v.get('station') for k, v in json.load(open(os.path.join(root, 'data', 'figure_stations.json'), encoding='utf-8')).get('figures', {}).items()}
    except Exception: return {}


def check_figures(reg, bounds, table=None):
    """T-322: דמויות במודל (kohen_*/levi_*) ששמן מזהה תחנה/מקום (kohen_06_kevesh_up_east, kohen_payis_01, kohen_10_azara_kiyor) – בצד הנכון.
    T-334: גם לפי התחנה – שדה station במודל, ואם אין – data/figure_stations.json; כללי השם והתחנה מצטרפים."""
    res = []
    table = figure_station_table() if table is None else table
    for name, v in sorted(((bounds or {}).get('__figures__') or {}).items()):
        st = (v[3] if len(v) > 3 and v[3] else None) or table.get(name)
        hits = shot_hits(name, reg)
        for h in (shot_hits(name, reg, st) if st else []):
            if (h[0].get('fact'), h[0].get('rule')) not in [(x[0].get('fact'), x[0].get('rule')) for x in hits]: hits.append(h)
        multi = len({sk.get('fact') or sk.get('rule') for sk, _ in hits}) > 1
        for sk, _ in hits:
            st_, got, want, txt, mc = judge_point(reg, bounds, sk, v[:3], name)
            if st_ == 'FAIL' and multi: st_ = 'WARN'
            res.append(dict(layer='דמויות', status=st_, fact=sk.get('fact') or sk['rule'][:3], subject=name, claim=got, binding=want, where='model',
                            path='/' + name, text='דמות %s ב-(%.1f, %.1f) %s%s' % (name, v[0], v[1], txt, (' [station=%s]' % st) if st else ''), source='', pending=None, pos=v[:2]))
    return res


# ---------------- פלט ----------------
def summarize(items):
    s = {}
    for it in items:
        s.setdefault(it['layer'], {}).setdefault(it['status'], 0); s[it['layer']][it['status']] += 1
    return s


def write_html(rep, path):
    col = {'FAIL': '#b02a1e', 'WARN': '#b0751a', 'PENDING': '#6a3d9a', 'INFO': '#2a4a8c', 'OK': '#2a7a3c'}
    rows = []
    order = {'FAIL': 0, 'PENDING': 1, 'WARN': 2, 'INFO': 3, 'OK': 4}
    for it in sorted(rep['items'], key=lambda i: (order[i['status']], i['layer'], i['fact'])):
        if it['status'] == 'OK' and it['layer'] == 'טקסט': continue
        b = it['binding'] if isinstance(it['binding'], str) else ' '.join(it['binding'])
        rows.append('<tr><td style="color:%s;font-weight:bold">%s</td><td>%s</td><td>%s – %s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            col[it['status']], it['status'], it['layer'], it['fact'], html.escape(it['subject']), html.escape(str(it['claim'])), html.escape(b),
            html.escape(it.get('where', '') + ' ' + it.get('path', '')), html.escape(it['text']) + ('<br><small>%s · %s</small>' % (html.escape(it['source']), it['pending'] or '') )))
    summ = ''.join('<li>%s: %s</li>' % (k, ', '.join('%s %d' % kv for kv in sorted(v.items()))) for k, v in rep['summary'].items())
    doc = ('<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           '<title>מצפן הכיוונים</title><style>body{font-family:"BA Vilna",FreeSerif,serif;background:#f6f0e2;color:#34281c;margin:16px}'
           'h1{letter-spacing:0.2em}table{border-collapse:collapse;width:100%%;font-size:14px}td,th{border:1px solid #d6c9ad;padding:4px;vertical-align:top}'
           'th{background:#ece3cf}</style></head><body><h1>מצפן הכיוונים</h1><p>%s · מודל %s · %d טקסטים נסרקו · תמונת מצב %s</p><ul>%s</ul>'
           '<p>הכרעה: %s</p><table><tr><th>מצב</th><th>שכבה</th><th>מקום</th><th>נאמר/נמצא</th><th>מחייב</th><th>היכן</th><th>הקשר ומקור</th></tr>%s</table></body></html>') % (
        html.escape(rep['convention']), rep['model'], rep['texts_scanned'], rep['date'], summ, html.escape(rep['rule']), '\n'.join(rows))
    open(path, 'w', encoding='utf-8').write(doc)


def draw_compass(rep, reg, bounds, out_svg, out_png):
    from drawlib import SVG, COL, esc
    W, H = 1920, 1080
    sv = SVG(W, H)
    X0, X1, Y0, Y1 = -240.0, 120.0, -60.0, 140.0
    s = min(1150 / (X1 - X0), 860 / (Y1 - Y0)); ox, oy = 40, 150
    def P(x, y): return ox + (x - X0) * s, oy + (Y1 - y) * s
    def R(b, **k):
        x1, y1 = P(b[0], b[3]); x2, y2 = P(b[1], b[2]); sv.rect(x1, y1, x2 - x1, y2 - y1, **k)
    sv.add('<text x="%d" y="70" font-size="46" fill="%s" text-anchor="middle" direction="rtl" font-family="BAW Vilna, BA Vilna" letter-spacing="0.2em">%s</text>' % (
        W / 2, COL['ink'], esc('מצפן הכיוונים')))
    sv.text(W / 2, 108, 'כל צפון/דרום/מזרח/מערב וימין/שמאל בטקסטים, בנתוני המסלול ובמודל – מול ההכרעה (במחלוקת – הרמב"ם) · מודל %s' % rep['model'], 20, COL['grey'], 'middle')
    for key, fill in [('har', None), ('chel', None), ('azara', COL['stone2']), ('en', COL['stone2']), ('heichal', COL['stone']), ('ulam', COL['stone']), ('mizbeach', COL['stone'])]:
        if bounds and key in bounds and key not in ('har', 'chel'): R(bounds[key], fill=fill, stroke=COL['grey'], sw=1)
    SHORT = {'D08': 'בית המטבחיים', 'D11': 'שולחן', 'D12': 'מנורה', 'D13': '', 'D14': '', 'D16': 'עזרת נשים', 'D17': 'דביר', 'D18': '', 'D10': 'כיור'}
    LOFF = {'D11': 22, 'D12': -14, 'D17': 0}
    for it in rep['items']:
        if it['layer'] != 'מודל' or 'bbox' not in it: continue
        b = it['bbox']; c = {'OK': COL['green'], 'PENDING': '#6a3d9a', 'FAIL': COL['red']}.get(it['status'], COL['warn'])
        if b[1] < X0 or b[0] > X1: continue
        big = (b[1] - b[0]) > 100
        R(b, fill='none' if big else c, stroke=c, sw=2, op=None if big else 0.55)
        cx, cy = P(*center(b))
        if it['status'] != 'OK':
            fc = frame_center(reg, bounds, it['frame'])
            if it.get('axis') in ('near', 'order'): mb = None                     # "סמוכין למערב" – אין מקום מחייב מדויק
            elif it.get('axis') == 'corner':
                mb = list(b)
                if not same_dirs([d for d in it['claim'].split() if DIRS.get(d, ('',))[0] == 'ns'], [d for d in it['binding'].split() if DIRS[d][0] == 'ns']):
                    mb[2], mb[3] = 2 * fc[1] - b[3], 2 * fc[1] - b[2]
                if not same_dirs([d for d in it['claim'].split() if DIRS.get(d, ('',))[0] == 'ew'], [d for d in it['binding'].split() if DIRS[d][0] == 'ew']):
                    mb[0], mb[1] = 2 * fc[0] - b[1], 2 * fc[0] - b[0]
            elif it['claim'] in ('צפון', 'דרום'): mb = [b[0], b[1], 2 * fc[1] - b[3], 2 * fc[1] - b[2]]
            else: mb = [2 * fc[0] - b[1], 2 * fc[0] - b[0], b[2], b[3]]
            if mb:
                R(mb, fill='none', stroke=c, sw=2.5, dash='8,5')
                mx, my = P(*center(mb)); sv.line(cx, cy, mx, my, c, 2.5, '4,4'); sv.circle(mx, my, 5, c)
        lab = '' if it.get('axis') in ('near', 'order') else SHORT.get(it['fact'], it['subject'].replace('לשכת ', '').replace('שער ', ''))
        if lab: sv.text(cx, cy + 5 - LOFF.get(it['fact'], 0) * (1 if it['fact'] != 'D12' else -1) * (1 if it['fact'] == 'D11' else 1), lab, 15, COL['ink'], 'middle', 'bold')
    # תחנות המסלול שנבדקו: עיגול ירוק/אדום, וחץ מן התחנה השגויה אל המקום במודל
    for it in rep['items']:
        if it['layer'] != 'נתונים' or not it.get('pos'): continue
        c = COL['green'] if it['status'] == 'OK' else COL['red'] if it['status'] == 'FAIL' else '#6a3d9a'
        px, py = P(*it['pos'])
        if it['status'] != 'OK' and it.get('model_center'):
            qx, qy = P(*it['model_center']); sv.line(px, py, qx, qy, c, 2.5, '10,6')
        sv.circle(px, py, 7 if it['status'] != 'OK' else 5, c, '#fff')
    # T-322: שוטים שנכשלו – קו מן המצלמה אל המטרה השגויה (משולש = מצלמה, ריבוע = מטרה)
    seen_pt = set()
    for it in rep['items']:
        if it['layer'] != 'שוטים' or it['status'] != 'FAIL' or not it.get('pos'): continue
        k = (round(it['pos'][0]), round(it['pos'][1]))
        if k in seen_pt: continue
        seen_pt.add(k)
        px, py = P(*it['pos'])
        if it.get('cam'):
            qx, qy = P(*it['cam']); sv.line(qx, qy, px, py, COL['red'], 1.5, '3,3')
            sv.add('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s" opacity="0.8"/>' % (qx, qy - 6, qx - 5, qy + 4, qx + 5, qy + 4, COL['red']))
        sv.rect(px - 4, py - 4, 8, 8, fill=COL['red'], stroke='#fff', sw=1)
    # שושנת רוחות
    rx, ry = 95, 1000
    sv.line(rx, ry - 45, rx, ry + 45, COL['ink'], 2); sv.line(rx - 45, ry, rx + 45, ry, COL['ink'], 2)
    for t, x, y in [('צפון', rx, ry - 52), ('דרום', rx, ry + 66), ('מזרח', rx + 75, ry + 6), ('מערב', rx - 75, ry + 6)]: sv.text(x, y, t, 17, COL['ink'], 'middle', 'bold')
    # לוח צד
    xr = W - 40; y = 170
    sv.text(xr, y, 'סיכום', 28, COL['ink'], 'right', 'bold'); y += 40
    for lay, d in rep['summary'].items():
        sv.text(xr, y, '%s: %s' % (lay, ' · '.join('%s %d' % kv for kv in sorted(d.items()))), 18, COL['ink'], 'right'); y += 28
    y += 14
    sv.text(xr, y, 'ממצאים מעכבים וסטיות ידועות', 24, COL['ink'], 'right', 'bold'); y += 34
    shown = [i for i in rep['items'] if i['status'] in ('FAIL', 'PENDING')]
    seen = set()
    for it in shown:
        k = (it['layer'], it['fact'], it.get('where', ''), it['text'][:40])
        if k in seen: continue
        seen.add(k)
        if y > H - 60: sv.text(xr, y, '… ועוד – ראה report.html', 16, COL['grey'], 'right'); break
        c = COL['red'] if it['status'] == 'FAIL' else '#6a3d9a'
        line = '%s %s · %s: נאמר %s, מחייב %s' % (it['status'], it['layer'], it['subject'], it['claim'], it['binding'] if isinstance(it['binding'], str) else ' '.join(it['binding']))
        sv.text(xr, y, line[:62], 16, c, 'right', 'bold'); y += 21
        sub = (it.get('where', '') + ' – ' + it['text'])[:78]
        sv.text(xr, y, sub, 13, COL['grey'], 'right'); y += 25
    sv.text(W / 2, H - 18, 'ירוק – כמו ההכרעה · סגול – סטייה ידועה עם משימה פתוחה · אדום – סטייה · מקווקו – המקום לפי ההכרעה · עיגולים – תחנות המסלול (route_track/avoda_path)', 17, COL['ink'], 'middle')
    return sv.save(out_svg, out_png)


def run(reg=None, bounds=None, model_label='בלי מודל', root=ROOT, extra=(), shots=()):
    reg = reg or load_registry()
    items, n = scan_repo(reg, root, extra)
    if bounds: items += check_model(reg, bounds)
    items += check_data(reg, bounds, root)
    items += check_lashon(reg, root)
    if bounds: items += check_figures(reg, bounds)
    sh_skip = 0
    if shots:
        sh, sh_skip = check_shots(reg, bounds, shots, root); items += sh
    import datetime
    ver = open(os.path.join(root, 'models', 'VERSION')).read().strip() if os.path.exists(os.path.join(root, 'models', 'VERSION')) else '?'
    return dict(tool='direction_check', model=ver if bounds else model_label, date=datetime.date.today().isoformat(), convention=reg['convention'], rule=reg['rule'],
                texts_scanned=n, shot_files=[os.path.relpath(p, root) for p in shots], shots_unresolved=sh_skip, summary=summarize(items), items=items)


def main(a):
    def arg(k, d=None): return a[a.index(k) + 1] if k in a else d
    out = arg('--out', os.path.join(ROOT, 'work', 'directions')); os.makedirs(out, exist_ok=True)
    reg = load_registry(arg('--registry'))
    bounds = None
    if '--no-model' not in a:
        if arg('--objects'): bounds = json.load(open(arg('--objects'), encoding='utf-8'))
        else:
            blend = arg('--blend', os.path.join(ROOT, 'work', 'model.blend'))
            if os.path.exists(blend): bounds = model_bounds_bpy(blend)
        if bounds and arg('--dump-objects'): json.dump(bounds, open(arg('--dump-objects'), 'w'), indent=0)
    rep = run(reg, bounds, extra=[x for x in (arg('--extra') or '').split(',') if x], shots=shot_files(arg('--shots')) if arg('--shots') else ())
    json.dump(rep, open(os.path.join(out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    write_html(rep, os.path.join(out, 'report.html'))
    if '--no-png' not in a: draw_compass(rep, reg, bounds, os.path.join(out, 'compass.svg'), os.path.join(out, 'compass.png'))
    for lay, d in rep['summary'].items(): print(lay, d)
    if rep.get('shot_files'): print('שוטים: %d קבצים, %d שוטי סמן/בלי מטרה לא נבדקו' % (len(rep['shot_files']), rep['shots_unresolved']))
    for it in rep['items']:
        if it['status'] in ('FAIL', 'PENDING', 'WARN'):
            print(it['status'], it['layer'], it['fact'], it['subject'], '| נאמר:', it['claim'], '| מחייב:', it['binding'], '|', it.get('where', ''), it.get('path', ''), '|', it['text'][:140])
    fails = sum(1 for i in rep['items'] if i['status'] == 'FAIL')
    print('FAIL:', fails, '→', out)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
