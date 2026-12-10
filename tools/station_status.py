#!/usr/bin/env python3
# station_status.py – לוח מצב מקומי לתחנה (T-1101, הממציא, סבב תחנה 1, 10.12.2026).
# תחליף מקומי ללוח המצב שבדף claude.ai (שאין אליו גישה מן התחנה): קובץ status.json אחד שעונה על
#   "מה המצב, ומה אפשר להריץ כאן" – בלי bpy, בלי scipy, בלי ffmpeg ובלי רשת.
#
# מה נכתב:
#   time            – שעת ההפקה (מקומית).
#   model_version   – models/VERSION.
#   last_commit     – הקומיט האחרון (hash, תאריך, כותרת) – מ-git; None אם git לא זמין.
#   entries         – מספר הערכים ב-entries/ (בלי bundle.json).
#   queue           – משימות לפי קובצי queue/: כל "**T-מספר**" שהוגדר בסעיף "משימות חדשות", פחות כל משימה
#                     שסומנה "✓ **T-מספר**" בקובץ כלשהו. הערכה: משימה שנסגרה בלי סימון ✓ תיספר כפתוחה.
#                     open_recent – הפתוחות מבין 150 המספרים העליונים (הסבבים האחרונים) – המספר השימושי יותר.
#                     לכל משימה פתוחה: הקובץ, הנמען (מה שבסוגריים המרובעים) והשורה הראשונה.
#   capabilities    – מה קיים במחשב: מודולי פייתון (bpy, numpy, scipy, PIL) ותוכנות (ffmpeg, git, gh, xz).
#                     שים לב: גם כש-bpy קיים, בתחנה רק סוכן א מריץ אותו (8GB – תהליך Blender אחד); tools.bpy_tools מונה אותם.
#   tools           – לכל tools/*.py: מה הוא דורש (bpy / scipy / ffmpeg / PIL) והאם אפשר להריץ אותו כאן;
#                     ולבדיקות (test_*.py) – כמה אפשר להריץ וכמה חסומות, ולמה.
#
# שימוש: python3 -I tools/station_status.py [--root .] [--out <קובץ>] [--print]
#   ברירת המחדל של --out: work/station_status/status.json (work/ אינו במאגר).
import os, re, sys, json, glob, shutil, subprocess, datetime, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULES = ('bpy', 'numpy', 'scipy', 'PIL')
PROGRAMS = ('ffmpeg', 'git', 'gh', 'xz')
NEED_RE = {'bpy': re.compile(r'^\s*(?:import|from)\s+bpy\b', re.M),
           'scipy': re.compile(r'^\s*(?:import|from)\s+scipy\b', re.M),
           'PIL': re.compile(r'^\s*(?:import|from)\s+PIL\b', re.M),
           'ffmpeg': re.compile(r"\[\s*['\"]ff(?:mpeg|probe)['\"]")}       # רק קריאה בפועל (שם התוכנה בראש רשימת פקודה), לא אזכור בשם
# ייבוא של כלי אחר מאותה תיקייה – רק בראש הקובץ (בלי הזחה); ייבוא בתוך פונקציה הוא ייבוא עצל ואינו דרישה להרצה
LOCAL_IMPORT = re.compile(r'^(?:import\s+([\w ,]+)|from\s+(\w+)\s+import)', re.M)
RECENT = 150      # "אחרונות": 150 המספרים העליונים – בערך שלושת הסבבים האחרונים
TASK_DEF = re.compile(r'^\s*[-*]\s*\*\*T-(\d+)\*\*\s*(\[[^\]]*\])?\s*(.*)$')
TASK_DONE = re.compile(r'✓\s*\*\*T-(\d+)\*\*')


def capabilities():
    mods = {m: importlib.util.find_spec(m) is not None for m in MODULES}
    progs = {p: shutil.which(p) is not None for p in PROGRAMS}
    return dict(modules=mods, programs=progs)


def tool_needs(tools_dir):
    """{שם הקובץ: רשימת דרישות} – כולל דרישות שמגיעות דרך ייבוא של כלי אחר מאותה תיקייה (עד סגירה)."""
    src = {}
    for p in sorted(glob.glob(os.path.join(tools_dir, '*.py'))):
        try: src[os.path.basename(p)[:-3]] = open(p, encoding='utf-8', errors='replace').read()
        except OSError: pass
    direct = {n: {k for k, rx in NEED_RE.items() if rx.search(s)} for n, s in src.items()}
    deps = {}
    for n, s in src.items():
        names = set()
        for lst, frm in LOCAL_IMPORT.findall(s):
            names |= {x.split(' as ')[0].strip() for x in lst.split(',')} if lst else {frm}
        deps[n] = {m for m in names if m in src and m != n}
    full = {n: set(v) for n, v in direct.items()}
    changed = True
    while changed:
        changed = False
        for n in full:
            for d in deps[n]:
                add = (full[d] - {'ffmpeg'}) - full[n]        # ffmpeg נדרש רק למי שמריץ אותו בעצמו; ייבוא מודול אינו מריץ ffmpeg
                if add: full[n] |= add; changed = True
    return {n + '.py': sorted(v) for n, v in full.items()}


def tools_report(tools_dir, caps):
    have = {k for k, v in list(caps['modules'].items()) + list(caps['programs'].items()) if v}
    needs = tool_needs(tools_dir); rows = {}
    for n, nd in needs.items():
        miss = [x for x in nd if x not in have]
        rows[n] = dict(needs=nd, missing=miss, runnable=not miss)
    tests = {n: r for n, r in rows.items() if n.startswith('test_')}
    blocked = {}
    for n, r in rows.items():
        for m in r['missing']: blocked.setdefault(m, []).append(n)
    return dict(total=len(rows), runnable=sum(r['runnable'] for r in rows.values()),
                tests_total=len(tests), tests_runnable=sum(r['runnable'] for r in tests.values()),
                bpy_tools=sorted(n for n, r in rows.items() if 'bpy' in r['needs']),
                blocked_by={k: sorted(v) for k, v in sorted(blocked.items())}, files=rows)


def queue_report(queue_dir):
    defined = {}; done = set()
    for p in sorted(glob.glob(os.path.join(queue_dir, '*.md')), key=os.path.getmtime):
        name = os.path.basename(p); in_new = False
        try: lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
        except OSError: continue
        for ln in lines:
            for m in TASK_DONE.finditer(ln): done.add(int(m.group(1)))
            if ln.lstrip().startswith('#'): in_new = 'משימות חדשות' in ln; continue
            m = TASK_DEF.match(ln)
            if m and in_new and '✓' not in ln:
                defined[int(m.group(1))] = dict(id='T-%s' % m.group(1), file=name, to=(m.group(2) or '').strip('[]'),
                                                title=re.sub(r'\*\*', '', m.group(3)).strip()[:140])
    open_ = [defined[k] for k in sorted(defined) if k not in done]
    by_to = {}
    for t in open_: by_to[t['to'] or 'לא צוין'] = by_to.get(t['to'] or 'לא צוין', 0) + 1
    top = max(defined) if defined else 0
    return dict(files=len(glob.glob(os.path.join(queue_dir, '*.md'))), defined=len(defined), done=len(done & set(defined)),
                open=len(open_), open_recent=sum(int(t['id'][2:]) > top - RECENT for t in open_), open_by_assignee=dict(sorted(by_to.items(), key=lambda kv: -kv[1])), open_tasks=open_,
                note='הערכה מקובצי queue/: משימה שנסגרה בלי סימון ✓ **T-מספר** נספרת כפתוחה')


def last_commit(root):
    try:
        out = subprocess.run(['git', '-C', root, 'log', '-1', '--format=%h%x09%cI%x09%s'], capture_output=True, text=True, encoding='utf-8', timeout=20)
        if out.returncode != 0 or not out.stdout.strip(): return None
        h, d, s = out.stdout.strip().split('\t', 2); return dict(hash=h, date=d, subject=s)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def build(root=ROOT, caps=None, now=None):
    caps = caps or capabilities()
    vp = os.path.join(root, 'models', 'VERSION')
    version = open(vp, encoding='utf-8').read().strip() if os.path.exists(vp) else None
    entries = [p for p in glob.glob(os.path.join(root, 'entries', '*.json')) if os.path.basename(p) != 'bundle.json']
    return dict(tool='station_status', time=(now or datetime.datetime.now()).isoformat(timespec='seconds'), model_version=version,
                last_commit=last_commit(root), entries=len(entries), queue=queue_report(os.path.join(root, 'queue')),
                capabilities=caps, tools=tools_report(os.path.join(root, 'tools'), caps))


def summary(st):
    c = st['capabilities']; t = st['tools']; q = st['queue']
    miss = [k for k, v in list(c['modules'].items()) + list(c['programs'].items()) if not v]
    lines = ['מצב התחנה – %s' % st['time'], 'מודל: %s; קומיט אחרון: %s; ערכים: %d' % (
                 st['model_version'], (st['last_commit'] or {}).get('hash'), st['entries']),
             'משימות: %d פתוחות מתוך %d שהוגדרו (%d קובצי תור); מהן %d מ-%d המספרים האחרונים' % (q['open'], q['defined'], q['files'], q['open_recent'], RECENT),
             'כלים: %d מתוך %d אפשר להריץ כאן; בדיקות: %d מתוך %d' % (t['runnable'], t['total'], t['tests_runnable'], t['tests_total']),
             'חסר במחשב: ' + (', '.join(miss) if miss else 'כלום')]
    lines.append('כלים שדורשים bpy (בתחנה – רק סוכן א מריץ): %d' % len(t.get('bpy_tools', [])))
    for k, v in t['blocked_by'].items(): lines.append('  חסום בגלל %s: %d כלים' % (k, len(v)))
    return '\n'.join(lines)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--root', default=ROOT); ap.add_argument('--out'); ap.add_argument('--print', action='store_true')
    A = ap.parse_args()
    st = build(A.root)
    out = A.out or os.path.join(A.root, 'work', 'station_status', 'status.json')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    json.dump(st, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(summary(st)); print('נכתב:', out)
    if A.print: print(json.dumps(st, ensure_ascii=False, indent=1))
