#!/usr/bin/env python3
# queue_audit.py – מה באמת פתוח בתור (T-1106; נרשם בתור תחנה 2 גם כ-T-1105. הממציא, תחנה 2, 10.12.2026; הושלם בתחנה 3, 12.12.2026).
# טכני – אין מקור הלכתי.
#
# station_status סופר "פתוחה" כל משימה שלא סומנה בדיוק "✓ **T-מספר**" – ויוצאות מאות. הכלי הזה מחפש לכל משימה ראיה לסגירה:
#   (1) סימון ✓ בקובץ תור כלשהו – גם בצורות "✓ **T-678 (T-592)**", "✓ **T-465+T-478**", "✓ T-12";  "(א)" / "חלקי" = סגירה חלקית (נשארת פתוחה).
#   (2) שורת משימה בסעיף "הושלם" / "מה נעשה" / "מה נבנה" בלי ✓.
#   (3) המספר בהודעת קומיט (git log) – חוץ מטווחים ("T-1102–T-1110") ומרשימות "תור ..." / "משימות ...", שהם הגדרת משימות ולא ביצוען.
#   (4) קובץ הכרעה data/decision_t<מספר>.md.
#   (5) משימה מאוחרת שכותרתה מתחילה במספר הישן ("T-1107 ... **T-1074 – השתחוואת העם כקול**") – הישנה הוחלפה, והחדשה נשארת.
#   (6) "יתומה": מספר שיש לו ✓ בקובץ תור אבל שורת ההגדרה שלו אינה בקובצי התור שבמאגר (משימה שניתנה בהנחיה, או שהוגדרה
#       בדרייב) – נספרת כסגורה ומדווחת בנפרד (orphans); אינה נכנסת למניין "הוגדרו".
#   כפולות: מספר שהוגדר ביותר מקובץ תור אחד. אותו נמען – תזכורת; נמען אחר – חשד להתנגשות מספרים (collisions).
# משימה בלי ראיה – פתוחה. משימה שנזכרה אחר כך בסעיף "לא בוצע / חסום / חלקי" – פתוחה, עם הערה.
# לכל משימה פתוחה – הערכה מאיפה אפשר לבצע: [תחנה] / [סוכן א – Blender] / [לא מהתחנה] (פיגמה, GPT, Gemini, claude.ai, מיכאל).
# ההערכה היא מילות מפתח בלבד; סימון מפורש "[תחנה]" בשורת המשימה גובר.
# מגבלה: במאגר רדוד (shallow clone) git log רואה רק את הקומיטים האחרונים – הכלי מדווח כמה ראה.
#
# שימוש: python3 -I tools/queue_audit.py [--out queue/OPEN.md] [--json out.json] [--recent 250]
# רץ בלי scipy / ffmpeg / bpy.
import os, re, sys, glob, json, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T_RE = re.compile(r'T-(\d+)')
DEF_RE = re.compile(r'^\s*[-*]\s*\*\*T-(\d+)\*\*\s*((?:\[[^\]]*\]\s*)*)(.*)$')
DONE_BOLD = re.compile(r'✓\s*\*\*([^*]*)\*\*')
DONE_PLAIN = re.compile(r'✓\s*(T-\d+(?:\s*[+/,]\s*T-\d+)*)')
PARTIAL = re.compile(r'\([א-ת]\'?\)|חלקי')
RANGE = re.compile(r'T-\d+\s*[–—-]\s*T-\d+')
QUEUE_TALK = re.compile(r'(?:\bתור\b|משימות(?: חדשות)?|קובץ התור)[^;.\n]*')
FNAME = re.compile(r'new_tasks_(\d+)-(\d+)_(night|station)(\d+)')
SEC_DONE = ('הושלם', 'מה נעשה', 'מה נבנה')
SEC_BLOCKED = ('לא בוצע', 'חסום', 'חלקי')
NOT_STATION = re.compile(r'פיגמה|Figma|GPT|Gemini|ג\'מיני|claude\.ai|דורש את מיכאל|\[מיכאל|\[במאי התמונות')
LEAD_BR = re.compile(r'^(?:\[[^\]]*\]\s*)+')           # "**[תחנה+scipy]** **T-1074 – ..." – סוגריים מודגשים בראש הכותרת
SUPERSEDES = re.compile(r'^T-(\d+)\s*[–—-]\s')          # משימה שכותרתה מתחילה "T-1074 – ..." מחליפה את T-1074
BLENDER = re.compile(r'סוכן א\b|Blender|bpy|מודל וסרט|\[מודל')


def file_key(path):
    m = FNAME.search(os.path.basename(path))
    if not m: return (99, 99, 9, 0, os.path.basename(path))
    return (int(m.group(2)), int(m.group(1)), 0 if m.group(3) == 'night' else 1, int(m.group(4)), os.path.basename(path))


def where(text):
    """מאיפה אפשר לבצע – הערכה ממילות מפתח."""
    if '[תחנה' in text: return 'תחנה'
    if NOT_STATION.search(text): return 'לא מהתחנה'
    if BLENDER.search(text): return 'סוכן א – Blender'
    return 'תחנה'


def scan_queue(queue_dir):
    """מחזיר (tasks, order). tasks[n] = dict(id, file, to, title, done, partial, blocked)."""
    tasks = {}
    def get(n):
        return tasks.setdefault(n, dict(id='T-%d' % n, n=n, file=None, to='', flags='', title='', done=[], partial=[], blocked=[], defs=[]))
    for p in sorted(glob.glob(os.path.join(queue_dir, '*.md')), key=file_key):
        name = os.path.basename(p)
        if name == 'OPEN.md': continue
        try: lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
        except OSError: continue
        sec = ''
        for ln in lines:
            s = ln.strip()
            if s.startswith('#'): sec = s.lstrip('#').strip(); continue
            marked = set()
            for m in list(DONE_BOLD.finditer(ln)) + list(DONE_PLAIN.finditer(ln)):
                grp = m.group(1); part = bool(PARTIAL.search(grp))
                for t in T_RE.finditer(grp):
                    n = int(t.group(1)); marked.add(n)
                    (get(n)['partial'] if part else get(n)['done']).append('✓ ' + name)
            m = DEF_RE.match(ln)
            if not m: continue
            n = int(m.group(1))
            if n in marked or '✓' in ln: continue
            if any(k in sec for k in SEC_DONE) and not any(k in sec for k in SEC_BLOCKED):
                get(n)['done'].append('הושלם (בלי ✓) ' + name)
            elif any(k in sec for k in SEC_BLOCKED):
                get(n)['blocked'].append(name)
            else:
                t = get(n); brs = re.findall(r'\[([^\]]*)\]', m.group(2)); title = re.sub(r'\*\*', '', m.group(3)).strip()
                lead = LEAD_BR.match(title)                 # סוגריים מודגשים ("**[תחנה]**") – דגלים, לא חלק מהכותרת
                if lead: brs += re.findall(r'\[([^\]]*)\]', lead.group(0)); title = title[lead.end():].strip()
                t['defs'].append((name, brs[0].strip() if brs else ''))
                if t['file'] is None or (len(title) > len(t['title']) and not t['title']):
                    t.update(file=name, to=(brs[0].strip() if brs else t['to']), flags=' '.join('[%s]' % b for b in brs[1:]), title=title)
                else:
                    t['redefined'] = name                 # אותה משימה נרשמה שוב (תזכורת) – ההגדרה הראשונה נשארת
                    if any(b.startswith('תחנה') for b in brs) and '[תחנה' not in t['flags']: t['flags'] += ' [תחנה]'
    return tasks


def commit_numbers(root):
    """{מספר: hash קצר} מכל הודעות הקומיטים, בלי טווחים ובלי רשימות 'תור'/'משימות'. מחזיר גם (כמה קומיטים, האם רדוד)."""
    try:
        out = subprocess.run(['git', '-C', root, 'log', '--format=%h%x09%s %b%x00'], capture_output=True, timeout=60).stdout.decode('utf-8', 'replace')
        sh = subprocess.run(['git', '-C', root, 'rev-parse', '--is-shallow-repository'], capture_output=True, timeout=20).stdout.decode().strip() == 'true'
    except (OSError, subprocess.SubprocessError):
        return {}, 0, False
    found = {}; n = 0
    for rec in out.split('\x00'):
        rec = rec.strip()
        if not rec or '\t' not in rec: continue
        n += 1; h, msg = rec.split('\t', 1)
        msg = QUEUE_TALK.sub(' ', RANGE.sub(' ', msg))
        for t in T_RE.finditer(msg): found.setdefault(int(t.group(1)), h)
    return found, n, sh


def _norm_to(to):
    """נמען לצורך השוואה: 'הממציא / סוכן א' ו'סוכן א' חולקים נמען – משווים קבוצות."""
    return frozenset(x.strip() for x in re.split(r'[/,]', to) if x.strip())


def audit(root=ROOT, queue_dir=None, use_git=True):
    queue_dir = queue_dir or os.path.join(root, 'queue')
    tasks = scan_queue(queue_dir)
    commits, n_commits, shallow = commit_numbers(root) if use_git else ({}, 0, False)
    decisions = {int(m.group(1)) for f in glob.glob(os.path.join(root, 'data', 'decision_t*.md')) for m in [re.search(r'decision_t(\d+)', os.path.basename(f))] if m}
    open_, closed, orphans = [], [], []
    superseded = {}
    for n, t in tasks.items():
        m = SUPERSEDES.match(t['title'] or '')
        if m and t['file'] is not None and int(m.group(1)) < n: superseded[int(m.group(1))] = n
    for n in sorted(tasks):
        t = tasks[n]
        if t['file'] is None:                              # מספר שלא הוגדר בקובצי התור שבמאגר
            if t['done']:                                  # ✓ בלי הגדרה – "יתומה": סגורה, ומדווחת בנפרד
                t['evidence'] = list(t['done']); t['where'] = ''; t['orphan'] = True; closed.append(t); orphans.append(t)
            continue
        ev = list(t['done'])
        if n in superseded: ev.append('הוחלפה ב-T-%d' % superseded[n])
        if n in commits: ev.append('קומיט ' + commits[n])
        if n in decisions: ev.append('data/decision_t%d.md' % n)
        t['evidence'] = ev; t['where'] = where(' '.join(['[%s]' % t['to'], t['flags'], t['title']]))
        (closed if ev else open_).append(t)
    dups = [t for t in tasks.values() if len({f for f, _ in t['defs']}) > 1]
    for t in dups:
        sets = [_norm_to(to) for _, to in t['defs'] if to]
        t['collision'] = any(not (a & b) for a in sets for b in sets)
    return dict(tool='queue_audit', task='T-1106', defined=len(open_) + len(closed) - len(orphans), closed=len(closed) - len(orphans), open=len(open_),
                orphans=sorted(t['n'] for t in orphans), duplicates=sorted(t['n'] for t in dups),
                collisions=sorted(t['n'] for t in dups if t['collision']),
                open_duplicates=sorted(t['n'] for t in dups if t in open_),
                commits_seen=n_commits, shallow=shallow, decisions=len(decisions), open_tasks=open_, closed_tasks=closed,
                closed_by=dict(mark=sum(any(e.startswith('✓') for e in t['evidence']) for t in closed if not t.get('orphan')),
                               section_only=sum(not any(e.startswith('✓') for e in t['evidence']) and any(e.startswith('הושלם') for e in t['evidence']) for t in closed),
                               commit_only=sum(all(e.startswith('קומיט') for e in t['evidence']) for t in closed),
                               decision_only=sum(all(e.startswith('data/') for e in t['evidence']) for t in closed),
                               superseded_only=sum(all(e.startswith('הוחלפה') for e in t['evidence']) for t in closed)))


def render(a, recent=250, date=''):
    op = a['open_tasks']; top = max([t['n'] for t in op + a['closed_tasks']] or [0]); cut = top - recent
    L = ['# מה באמת פתוח בתור' + (' – %s' % date if date else ''), '',
         'נוצר ב-`tools/queue_audit.py` (T-1106). **לא לערוך ביד** – להריץ שוב. משימה נחשבת סגורה אם יש לה ✓ בקובץ תור, שורה בסעיף "הושלם", '
         'אזכור בהודעת קומיט (לא טווח ולא רשימת תור), או קובץ הכרעה `data/decision_t<מספר>.md`.', '',
         '- הוגדרו בקובצי התור: **%d**; נסגרו: **%d** (✓ %d; "הושלם" בלי ✓ %d; רק קומיט %d; רק קובץ הכרעה %d; הוחלפו במשימה חדשה %d); **פתוחות: %d**.' % (
             a['defined'], a['closed'], a['closed_by']['mark'], a['closed_by']['section_only'], a['closed_by']['commit_only'], a['closed_by']['decision_only'],
             a['closed_by']['superseded_only'], a['open']),
         '- יתומות (✓ בלי שורת הגדרה בקובצי התור שבמאגר – נספרות סגורות, מחוץ למניין): **%d**. כפולות (הוגדרו ביותר מקובץ אחד): **%d**, '
         'מהן %d עדיין פתוחות ו-%d עם נמען שונה (חשד להתנגשות מספרים).' % (len(a['orphans']), len(a['duplicates']), len(a['open_duplicates']), len(a['collisions'])),
         '- קומיטים שנסרקו: %d%s.' % (a['commits_seen'], ' (מאגר רדוד – קומיטים ישנים יותר לא נראים, ולכן משימות ישנות עלולות להיראות פתוחות)' if a['shallow'] else ''),
         '- "מאיפה": הערכה ממילות מפתח – **תחנה** / **סוכן א – Blender** / **לא מהתחנה** (פיגמה, GPT, Gemini, claude.ai, מיכאל).', '']
    new = [t for t in op if t['n'] > cut]; old = [t for t in op if t['n'] <= cut]
    cnt = {}
    for t in new: cnt[t['where']] = cnt.get(t['where'], 0) + 1
    L += ['## פתוחות מ-%d המספרים האחרונים (T-%d ומעלה): %d' % (recent, cut + 1, len(new)),
          'מהן: ' + '; '.join('%s – %d' % kv for kv in sorted(cnt.items(), key=lambda kv: -kv[1])) + '.' if cnt else '', '']
    by = {}
    for t in new: by.setdefault(t['to'] or 'לא צוין', []).append(t)
    for to in sorted(by, key=lambda k: (-len(by[k]), k)):
        L.append('### %s (%d)' % (to, len(by[to])))
        for t in sorted(by[to], key=lambda t: -t['n']):
            title = t['title'] if len(t['title']) <= 150 else t['title'][:150].rsplit(' ', 1)[0] + '…'
            note = ''
            if t['partial']: note += ' — *בוצע חלקית*'
            if t['blocked']: note += ' — *נרשם כחסום/לא בוצע ב-%s*' % t['blocked'][-1].replace('new_tasks_', '').replace('.md', '')
            L.append('- **%s** [%s] %s%s (`%s`)' % (t['id'], t['where'], title, note, t['file'].replace('new_tasks_', '').replace('.md', '')))
        L.append('')
    L += ['## פתוחות ישנות יותר (עד T-%d): %d' % (cut, len(old)),
          'בלי ראיה לסגירה בקובצי התור ובקומיטים שנסרקו. רובן כנראה נסגרו או הוחלפו – לבדוק לפני שלוקחים.', '']
    by = {}
    for t in old: by.setdefault(t['to'] or 'לא צוין', []).append(t)
    for to in sorted(by, key=lambda k: (-len(by[k]), k)):
        L.append('- **%s** (%d): %s' % (to, len(by[to]), ', '.join(t['id'] for t in sorted(by[to], key=lambda t: t['n']))))
    if a['collisions']:
        L += ['', '## כפולות עם נמען שונה (חשד להתנגשות מספרים): %d' % len(a['collisions']), ', '.join('T-%d' % n for n in a['collisions'])]
    if a['open_duplicates']:
        L += ['', '## פתוחות שהוגדרו ביותר מקובץ אחד (תזכורות): %d' % len(a['open_duplicates']), ', '.join('T-%d' % n for n in a['open_duplicates'])]
    if a['orphans']:
        L += ['', '## יתומות (✓ בלי הגדרה בתור שבמאגר): %d' % len(a['orphans']), ', '.join('T-%d' % n for n in a['orphans'])]
    return '\n'.join(L).rstrip() + '\n'


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--root', default=ROOT); ap.add_argument('--out'); ap.add_argument('--json')
    ap.add_argument('--recent', type=int, default=250); ap.add_argument('--date', default=''); ap.add_argument('--no_git', action='store_true')
    A = ap.parse_args()
    a = audit(A.root, use_git=not A.no_git)
    md = render(a, A.recent, A.date)
    if A.out: open(A.out, 'w', encoding='utf-8', newline='\n').write(md)
    if A.json: json.dump(a, open(A.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    w = {}
    for t in a['open_tasks']:
        if t['n'] > max(x['n'] for x in a['open_tasks']) - A.recent: w[t['where']] = w.get(t['where'], 0) + 1
    print('queue_audit: הוגדרו %d, נסגרו %d, פתוחות %d; יתומות %d, כפולות %d (פתוחות %d, נמען שונה %d); מ-%d האחרונים: %s; קומיטים שנסרקו %d%s' % (
        a['defined'], a['closed'], a['open'], len(a['orphans']), len(a['duplicates']), len(a['open_duplicates']), len(a['collisions']), A.recent, json.dumps(w, ensure_ascii=False), a['commits_seen'], ' (רדוד)' if a['shallow'] else ''))
