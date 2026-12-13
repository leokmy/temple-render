#!/usr/bin/env python3
# בדיקות ל-queue_audit.py (T-1106 / T-1105, הממציא, תחנה 2; הושלם בתחנה 3 – יתומות וכפולות). הרצה: python3 -I tools/test_queue_audit.py
# מאגר git סינתטי בתיקייה זמנית (קובצי תור, קומיטים, קובץ הכרעה) + המאגר האמיתי. בלי scipy / ffmpeg / bpy.
import os, sys, shutil, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import queue_audit as Q

OK = FAIL = 0


def case(name, got, want=True):
    global OK, FAIL
    if got == want: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, 'got', got, 'want', want)


TMP = tempfile.mkdtemp(prefix='t_qa_')
os.makedirs(os.path.join(TMP, 'queue')); os.makedirs(os.path.join(TMP, 'data'))


def w(rel, text):
    open(os.path.join(TMP, rel), 'w', encoding='utf-8', newline='\n').write(text)


def git(*a):
    subprocess.run(['git', '-C', TMP, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', '-c', 'commit.gpgsign=false'] + list(a),
                   check=True, capture_output=True)


w('queue/new_tasks_9-12_night5.md', '''# משימות חדשות – לילה ה
- **T-1** [סוכן א] **שוט ראשון:** לרנדר.
- **T-2** [סוכן ג] בדיקת לשון.
- **T-3** [הממציא] כלי חדש.
- **T-4** [סוכן ד] ערך חדש.
- **T-5** [סוכן ב] סיור – תיקון.
- **T-6** [במאי התמונות] תמונה חדשה.
- **T-7** [סוכן ג] הכרעה במחלוקת.
- **T-8** [הממציא] קול ישן.
- **T-9** [סוכן ג] **[תחנה]** משימה שתיחסם.
- **T-10** [הממציא] משימה משולבת א.
- **T-11** [הממציא] משימה משולבת ב.
- **T-12** [סוכן א] משימה בשלבים.
- **T-13** [הממציא] בדיקה מול GPT באתר.
- **T-14** [סוכן ב] נשארת פתוחה.
''')
w('queue/new_tasks_10-12_night6.md', '''# לילה ו
## הושלם
- ✓ **T-1** שוט ראשון רונדר.
- **T-4** הערך נכתב (בלי סימון).
- ✓ **T-10+T-11** שתיהן יחד.
- ✓ **T-12 (א)** השלב הראשון בלבד.
## לא בוצע / חסום
- **T-9** אין רשת.
## משימות חדשות (T-20–T-22)
- **T-20** [הממציא] **[תחנה+scipy]** **T-8 – קול ישן:** גרסה חדשה של המשימה.
- **T-21** [סוכן א] דבר חדש.
- **T-22** [בודק הלכתי] לבדוק את T-21 ואת T-14.
''')
w('queue/new_tasks_10-12_station1_x.md', '''# תחנה 1
## הושלם
- ✓ T-2 בלי הדגשה.
## משימות חדשות
- **T-14** [סוכן ב] תזכורת: עדיין פתוחה.
''')
w('data/decision_t7.md', 'הכרעה\n')
git('init', '-q'); git('add', '-A'); git('commit', '-q', '-m', 'סוכן ג: תור T-1–T-14; משימות חדשות T-20, T-21')
w('data/x.txt', '1'); git('add', '-A'); git('commit', '-q', '-m', 'סוכן ב (תחנה 1): T-5 תיקון הסיור; תור T-20–T-22')
w('data/x.txt', '2'); git('add', '-A'); git('commit', '-q', '-m', 'הממציא: בדיקה נוספת\n\nגוף ההודעה: נסגרה גם T-3.')

a = Q.audit(TMP)
op = {t['n']: t for t in a['open_tasks']}; cl = {t['n']: t for t in a['closed_tasks']}
case('הוגדרו 17 משימות', a['defined'], 17)
case('✓ **T-1** – סגורה', 1 in cl)
case('✓ T-2 בלי הדגשה – סגורה', 2 in cl)
case('T-3 בגוף הודעת קומיט – סגורה', 3 in cl and cl[3]['evidence'][0].startswith('קומיט'))
case('T-4 בסעיף "הושלם" בלי ✓ – סגורה', 4 in cl)
case('T-5 בהודעת קומיט – אינה ברשימת הפתוחות (תנאי המשימה)', 5 in cl and 5 not in op)
case('T-6 של במאי התמונות – פתוחה, לא מהתחנה', op.get(6, {}).get('where'), 'לא מהתחנה')
case('T-7 – קובץ הכרעה – סגורה', 7 in cl and cl[7]['evidence'] == ['data/decision_t7.md'])
case('T-8 הוחלפה ב-T-20; T-20 פתוחה', (cl.get(8, {}).get('evidence'), 20 in op), (['הוחלפה ב-T-20'], True))
case('T-9 חסומה – פתוחה עם הערה, [תחנה] מפורש', (9 in op, op[9]['blocked'], op[9]['where']), (True, ['new_tasks_10-12_night6.md'], 'תחנה'))
case('✓ **T-10+T-11** – שתיהן סגורות', 10 in cl and 11 in cl)
case('✓ **T-12 (א)** – חלקית, נשארת פתוחה', (12 in op, bool(op[12]['partial'])), (True, True))
case('T-13 – GPT באתר – לא מהתחנה', op[13]['where'], 'לא מהתחנה')
case('T-14 – הוגדרה שוב כתזכורת: פתוחה, ההגדרה הראשונה נשמרת', (14 in op, op[14]['file']), (True, 'new_tasks_9-12_night5.md'))
case('טווח "תור T-1–T-14" ו"משימות חדשות T-20, T-21" בקומיט אינם סוגרים', 14 in op and 20 in op and 21 in op and 22 in op)
case('T-21 של סוכן א – Blender; T-22 – תחנה (אזכור T-14 בתוך כותרת אינו סוגר)', (op[21]['where'], op[22]['where']), ('סוכן א – Blender', 'תחנה'))
case('פתוחות בדיוק: 6, 9, 12, 13, 14, 20, 21, 22', sorted(op), [6, 9, 12, 13, 14, 20, 21, 22])
case('שלושה קומיטים נסרקו', a['commits_seen'], 3)
a2 = Q.audit(TMP, use_git=False)
case('בלי git: T-3 ו-T-5 חוזרות להיות פתוחות', sorted(t['n'] for t in a2['open_tasks']), [3, 5, 6, 9, 12, 13, 14, 20, 21, 22])
md = Q.render(a, recent=250, date='בדיקה')
case('OPEN.md: כל פתוחה מופיעה וסגורה לא', all('**T-%d**' % n in md for n in op) and not any('**T-%d**' % n in md for n in cl))
case('OPEN.md: "בוצע חלקית" ו"נרשם כחסום"', 'בוצע חלקית' in md and 'נרשם כחסום' in md)
md_old = Q.render(a, recent=5)
case('OPEN.md: משימות ישנות – שורת מספרים בלבד', 'T-6' in md_old.split('## פתוחות ישנות יותר')[1] and '**T-6** [' not in md_old)
case('סדר הקבצים: לילה 5 (9.12) ← לילה 6 (10.12) ← תחנה 1 (10.12)',
     sorted(['new_tasks_10-12_station1_x.md', 'new_tasks_10-12_night6.md', 'new_tasks_9-12_night5.md'], key=Q.file_key),
     ['new_tasks_9-12_night5.md', 'new_tasks_10-12_night6.md', 'new_tasks_10-12_station1_x.md'])
w('queue/OPEN.md', md); a3 = Q.audit(TMP)
case('OPEN.md עצמו אינו נסרק כקובץ תור', (a3['defined'], a3['open']), (a['defined'], a['open']))
# --- יתומות וכפולות (תחנה 3) ---
case('כפולות: T-14 הוגדרה בשני קבצים, אותו נמען – כפולה פתוחה, לא התנגשות', (a['duplicates'], a['open_duplicates'], a['collisions']), ([14], [14], []))
case('אין יתומות במאגר הסינתטי הבסיסי', a['orphans'], [])
w('queue/new_tasks_12-12_station3_y.md', '''# תחנה 3
## הושלם
- ✓ **T-30** משימה שניתנה בהנחיה ולא הוגדרה בתור.
- ✓ **T-31 (א)** חלקית ולא מוגדרת.
## משימות חדשות
- **T-21** [סוכן ד] מספר שנלקח שוב לדבר אחר.
- **T-13** [הממציא / סוכן ה] תזכורת עם נמען משותף.
''')
a4 = Q.audit(TMP); op4 = {t['n'] for t in a4['open_tasks']}; cl4 = {t['n'] for t in a4['closed_tasks']}
case('יתומה: ✓ T-30 בלי הגדרה – סגורה, מדווחת, מחוץ למניין "הוגדרו"', (a4['orphans'], 30 in cl4, a4['defined'], a4['closed']), ([30], True, a['defined'], a['closed']))
case('✓ חלקי בלי הגדרה (T-31) – לא יתומה ולא פתוחה', 31 not in cl4 and 31 not in op4)
case('התנגשות: T-21 הוגדרה שוב לנמען אחר; T-13 עם נמען משותף – כפולה בלבד', (a4['collisions'], a4['duplicates']), ([21], [13, 14, 21]))
case('הפתוחות לא השתנו מן התוספת', op4, set(op))
md4 = Q.render(a4)
case('OPEN.md: סעיפי יתומות, כפולות והתנגשות', all(k in md4 for k in ('## יתומות', 'T-30', '## כפולות עם נמען שונה', '## פתוחות שהוגדרו ביותר מקובץ אחד')))
case('אין משימה שהיא גם פתוחה וגם סגורה (סינתטי)', not (op4 & cl4))
# --- "כנראה נסגרה" (T-1184, תחנה 4): ראיה עקיפה, בנפרד מ"פתוחה" ---
case('סינתטי בסיסי: אין "כנראה נסגרה" (אין אזכורים מחוץ ל-queue ואין קבצים בשם)', a['likely_closed'], [])
w('queue/new_tasks_12-12_station4_z.md', '''# תחנה 4
## משימות חדשות
- **T-40** [הממציא] לבנות את `tools/new_tool.py` עם בדיקה.
- **T-41** [הממציא] לבנות את tools/missing_tool.py.
- **T-42** [סוכן ג] דוח לשון.
- **T-43** [סוכן ג] דבר שאין לו שום ראיה.
- **T-44** [הממציא] לשפר את night_report.py.
''')
os.makedirs(os.path.join(TMP, 'tools')); os.makedirs(os.path.join(TMP, 'docs'))
w('tools/new_tool.py', '# כלי חדש\n'); w('tools/night_report.py', '# T-9: דוח לילה\n')
w('docs/report.md', 'דוח: T-42 בוצעה – דוח הלשון נכתב. T-12 הושלמה.\n')
# T-1227 (תחנה 6): תמונת מצב של התור מחוץ ל-queue/ (ושם הכלי עצמו) אינה ראיה – המשימה מופיעה שם דווקא כי היא פתוחה
os.makedirs(os.path.join(TMP, 'work', 'out', 't1102'))
w('work/out/t1102/OPEN.md', '- **T-43** [תחנה] דבר שאין לו שום ראיה\n'); w('work/out/t1102/open.json', '{"open": ["T-43", "T-41"]}\n')
w('tools/queue_audit.py', '# דוגמה: T-43\n'); w('tools/test_queue_audit.py', '# דוגמה: T-43, T-41\n')
a5 = Q.audit(TMP); op5 = {t['n']: t for t in a5['open_tasks']}
case('T-1227: אזכור רק בתמונת מצב של התור (work/out/.../OPEN.md, open.json) או בכלי הביקורת עצמו – אינו ראיה', (op5[43]['likely'], op5[41]['likely']), ([], []))
case('T-40: הקובץ שהמשימה ביקשה קיים – כנראה נסגרה', op5[40]['likely'], ['הקובץ קיים: tools/new_tool.py'])
case('T-41: הקובץ לא קיים – פתוחה בלי ראיה', op5[41]['likely'], [])
case('T-42: אזכור בדוח docs/ – כנראה נסגרה', op5[42]['likely'], ['נזכרת ב-docs/report.md'])
case('T-43: בלי ראיה – פתוחה', op5[43]['likely'], [])
case('T-44: שם קובץ בלי תיקייה נמצא במאגר', op5[44]['likely'], ['הקובץ קיים: tools/night_report.py'])
case('T-9 (חסומה) ו-T-12 (חלקית) – אזכור אינו הופך אותן ל"כנראה נסגרה"', (op5[9]['likely'], op5[12]['likely']), ([], []))
case('"כנראה נסגרה" אינה סוגרת: נשארות ברשימת הפתוחות, והמניין הוגדרו = נסגרו + פתוחות',
     (a5['likely_closed'], {40, 42, 44} <= set(op5), a5['defined'] == a5['closed'] + a5['open'], a5['closed']), ([40, 42, 44], True, True, a4['closed']))
md5 = Q.render(a5, recent=3)   # כל מה שעד T-41 – "ישנות"
sec_open = md5.split('## פתוחות ישנות יותר')[1].split('## כנראה נסגרו')[0]; sec_lik = md5.split('## כנראה נסגרו')[1].split('\n## ')[0]
case('OPEN.md: בישנות – T-40 בסעיף "כנראה נסגרו" ולא בין הפתוחות; T-41 בין הפתוחות ולא ב"כנראה נסגרו"',
     ('T-40' in sec_lik, 'T-40' in sec_open, 'T-41' in sec_open, 'T-41' in sec_lik), (True, False, True, False))
case('OPEN.md: בחדשות – הערת "כנראה נסגרה" ליד T-42', '*כנראה נסגרה: נזכרת ב-docs/report.md*' in md5)
case('אזכור בתוך queue/ אינו ראיה (T-14 נזכרת בכותרת T-22)', op5[14]['likely'], [])
# --- T-1300 (תחנה 8): מסמכי בקשה/ביקורת אינם ראיה; קיום קובץ הוא ראיה רק אם נולד אחרי הגדרת המשימה (מאגר git סינתטי) ---
os.makedirs(os.path.join(TMP, 'data'), exist_ok=True)
w('data/gemini_request_13-12_x.md', 'בקשה: T-43 – תמונה.\n'); w('data/checker_station9.md', 'נמצא: T-43 עדיין פתוחה; T-41 חסרה.\n')
a6 = Q.audit(TMP); op6 = {t['n']: t for t in a6['open_tasks']}
case('T-1300: אזכור רק ב-data/gemini_request_* / data/checker_station* – אינו ראיה', (op6[43]['likely'], op6[41]['likely']), ([], []))
case('T-1300: אזכור בדוח רגיל (docs/report.md) נשאר ראיה', op6[42]['likely'], ['נזכרת ב-docs/report.md'])
case('T-1300 born_after_task: בלי נתוני git – ההתנהגות הישנה (קיום = ראיה, מסומן "בלי מידע")', Q.born_after_task(['tools/a.py'], 'q.md', {}), (['tools/a.py'], ['tools/a.py']))
case('T-1300 born_after_task: קובץ שנולד לפני קובץ התור – אינו ראיה; אחריו או באותו קומיט – ראיה',
     Q.born_after_task(['tools/old.py', 'tools/new.py', 'tools/same.py'], 'q.md', {'queue/q.md': 5, 'tools/old.py': 2, 'tools/new.py': 7, 'tools/same.py': 5}),
     (['tools/new.py', 'tools/same.py'], []))
case('T-1300 born_after_task: מאגר רדוד – שניהם בקומיט הגבול (0): הסדר אינו ידוע, נוסח ישן; קובץ מן הגבול ומשימה מאוחרת – אינו ראיה',
     (Q.born_after_task(['tools/a.py'], 'q.md', {'queue/q.md': 0, 'tools/a.py': 0}, shallow=True), Q.born_after_task(['tools/a.py'], 'q.md', {'queue/q.md': 3, 'tools/a.py': 0}, shallow=True)),
     ((['tools/a.py'], ['tools/a.py']), ([], [])))
shutil.rmtree(TMP, ignore_errors=True)
G = tempfile.mkdtemp(prefix='t_qa_git_')
def wg(rel, text):
    q = os.path.join(G, rel); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'w', encoding='utf-8', newline='\n').write(text)
def git(*a):
    return subprocess.run(['git', '-C', G, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', '-c', 'commit.gpgsign=false', '-c', 'core.autocrlf=false'] + list(a),
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
if git('init', '-q').returncode == 0:
    wg('data/measures.json', '{}\n'); wg('tools/old_tool.py', '# כלי ותיק\n'); git('add', '-A'); git('commit', '-q', '-m', 'בסיס')
    wg('queue/new_tasks_13-12_station8_x.md', '''# תחנה 8
## משימות חדשות
- **T-50** [הממציא] לתקן מידה בקובץ data/measures.json.
- **T-51** [הממציא] לבנות את `tools/fresh_tool.py`.
- **T-52** [הממציא] לשפר את tools/old_tool.py ולהוסיף את tools/absent.py.
- **T-53** [הממציא] לבנות את tools/uncommitted.py.
'''); git('add', '-A'); git('commit', '-q', '-m', 'הגדרות')
    wg('tools/fresh_tool.py', '# חדש\n'); git('add', '-A'); rc_ = git('commit', '-q', '-m', 'כלי חדש').returncode
    wg('tools/uncommitted.py', '# עוד לא נכנס\n')
    g = Q.audit(G); og = {t['n']: t for t in g['open_tasks']}
    case('T-1300 git: שלושה קומיטים נבנו ונקראו לידות הקבצים', (rc_, g['file_births'] >= 4), (0, True))
    case('T-1300 git: T-50 – data/measures.json היה קיים לפני המשימה – אינו ראיה', og[50]['likely'], [])
    case('T-1300 git: T-51 – הקובץ נוצר אחרי המשימה – כנראה נסגרה', og[51]['likely'], ['הקובץ נוצר אחרי המשימה: tools/fresh_tool.py'])
    case('T-1300 git: T-52 – כלי ותיק וקובץ חסר – אינם ראיה', og[52]['likely'], [])
    case('T-1300 git: T-53 – קובץ קיים שעוד לא ב-git – ראיה בנוסח הישן', og[53]['likely'], ['הקובץ קיים: tools/uncommitted.py'])
    case('T-1300 git: נספרו שני אזכורי קובץ שכבר היה קיים; כולן נשארות פתוחות', (g['named_pre_existing'], g['likely_closed'], g['open']), (2, [51, 53], 4))
    case('T-1300 git: בלי git (use_git=False) – ההתנהגות הישנה גם ל-T-50', {t['n']: t for t in Q.audit(G, use_git=False)['open_tasks']}[50]['likely'], ['הקובץ קיים: data/measures.json'])
else:
    print('SKIP T-1300 git: git init נכשל – לא נבדק')
shutil.rmtree(G, ignore_errors=True)

# --- המאגר האמיתי ---
r = Q.audit()
ro = {t['n'] for t in r['open_tasks']}; rc = {t['n'] for t in r['closed_tasks']}
case('אמיתי: יש משימות, ואין משימה שהיא גם פתוחה וגם סגורה', r['defined'] > 100 and not (ro & rc))
case('אמיתי: T-1072 ו-T-1101 (✓ בתחנה 1) סגורות', 1072 in rc and 1101 in rc)
case('אמיתי: T-1074 הוחלפה ב-T-1107', any(t['n'] == 1074 and 'הוחלפה ב-T-1107' in t['evidence'] for t in r['closed_tasks']))
case('אמיתי: render רץ ומכיל את הסיכום', 'פתוחות:' in Q.render(r))
case('אמיתי: T-1101 יתומה (✓ בלי הגדרה בתור); מניין: הוגדרו = נסגרו + פתוחות', 1101 in r['orphans'] and r['defined'] == r['closed'] + r['open'])
rl = set(r['likely_closed'])
case('אמיתי: "כנראה נסגרו" – תת-קבוצה של הפתוחות, ואינה ריקה ואינה הכול', rl <= ro and 0 < len(rl) < len(ro))
mdr = Q.render(r)
case('אמיתי: OPEN.md מפריד "כנראה נסגרו" מן הפתוחות הישנות', '## כנראה נסגרו' in mdr and 'פתוחות בלי שום ראיה' in mdr)
# T-1300: המשימות שנמצאו בתחנה 6 – חמש פתוחות בלי ראיה, T-1104 סגורה
case('אמיתי T-1300: T-1035, T-1043, T-1046, T-1075, T-1108 פתוחות ואינן "כנראה נסגרו"', ({1035, 1043, 1046, 1075, 1108} <= ro, {1035, 1043, 1046, 1075, 1108} & rl), (True, set()))
case('אמיתי T-1300: T-1104 סגורה (✓ בתחנה 6)', (1104 in rc, 1104 in ro), (True, False))
case('אמיתי T-1300: אין "כנראה נסגרה" שהראיה היחידה שלה מסמך בקשה/ביקורת',
     [t['n'] for t in r['open_tasks'] if any('gemini_request_' in e or 'checker_station' in e for e in t.get('likely', []) if e.startswith('נזכרת'))], [])
# T-1371: שם קובץ שלפניו תחילית עברית עם מקף
_pm = lambda t: [m.group(1) for m in Q.PATH_RE.finditer(t)]
case('T-1371: "ב-data/measures.json"', _pm('לתקן ב-data/measures.json את הרשומה'), ['data/measures.json'])
case('T-1371: "ל-tools/x.py" ו"שב-OPEN.md"', _pm('להעביר ל-tools/x.py את מה שב-OPEN.md'), ['tools/x.py', 'OPEN.md'])
case('T-1371: מקף עברי (מקף עליון)', _pm('ב\u05bedata/a.json'), ['data/a.json'])
case('T-1371: בלי תחילית – כמו קודם', _pm('`tools/a_b.py` ו-data/c.json, וגם x.md.'), ['tools/a_b.py', 'data/c.json', 'x.md'])
case('T-1371: מקף בתוך שם לטיני אינו חותך אותו', _pm('my-data/x.json וגם pre-tools/y.py'), [])
case('T-1371: שם קובץ עברי עם מקפים נשאר שלם', _pm('ראה הנחיות-משותפות-לסוכנים.md'), ['הנחיות-משותפות-לסוכנים.md'])
case('T-1371: שם עם מקף נשאר שלם', _pm('ב-new_tasks_13-12_a.md'), ['new_tasks_13-12_a.md'])
print('INFO אמיתי: הוגדרו %d, נסגרו %d, פתוחות %d' % (r['defined'], r['closed'], r['open']))
print('%d/%d' % (OK, OK + FAIL)); sys.exit(1 if FAIL else 0)
