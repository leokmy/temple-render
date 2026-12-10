#!/usr/bin/env python3
# בדיקות יחידה ל-station_status.py (T-1101, הממציא, תחנה 1). הרצה: python3 -I tools/test_station_status.py
# מאגר סינתטי בתיקייה זמנית + ריצה על המאגר האמיתי. בלי bpy, scipy, ffmpeg ורשת.
import os, sys, json, tempfile, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import station_status as S

OK = FAIL = 0


def case(name, got, want):
    global OK, FAIL
    if got == want: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, 'got', got, 'want', want)


def w(root, rel, text):
    p = os.path.join(root, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(text)


with tempfile.TemporaryDirectory() as R:
    w(R, 'models/VERSION', 'v99\n')
    w(R, 'entries/a.json', '{}'); w(R, 'entries/b.json', '{}'); w(R, 'entries/bundle.json', '{}')
    w(R, 'tools/plain.py', 'import os, json\n')
    w(R, 'tools/blend.py', 'import bpy\n')
    w(R, 'tools/snd.py', 'import numpy as np\nfrom scipy import signal\n')
    w(R, 'tools/uses_snd.py', 'import snd\n')
    w(R, 'tools/vid.py', "import subprocess\nsubprocess.run(['ffmpeg', '-i', 'x'])\n")
    w(R, 'tools/uses_vid.py', 'import vid\n')
    w(R, 'tools/mention.py', '# הכלי אינו צריך scipy ולא import bpy בהערה\nx = "import bpy"\n')
    w(R, 'tools/lazy.py', 'import os, plain\ndef f():\n    import snd\n    import bpy\n')
    w(R, 'tools/test_plain.py', 'import plain\n')
    w(R, 'tools/test_snd.py', 'import uses_snd\n')
    w(R, 'queue/q1.md', '# סוכן\n## הושלם\n- ✓ **T-5** נעשה\n## משימות חדשות (T-10–T-12)\n- **T-10** [סוכן א] **כותרת עשר:** פרטים\n'
                        '- **T-11** [סוכן ג] אחת עשרה\n- **T-12** שתים עשרה\n')
    w(R, 'queue/q2.md', '## הושלם\n- ✓ **T-11** נעשה\n- **T-77** לא משימה חדשה (בסעיף הושלם)\n## לא בוצע\n- **T-10** חסום\n'
                        '## משימות חדשות\n- **T-13** [סוכן א] שלוש עשרה\n')
    caps = dict(modules=dict(bpy=False, numpy=True, scipy=False, PIL=True), programs=dict(ffmpeg=False, git=True, gh=True, xz=True))
    st = S.build(R, caps=caps, now=datetime.datetime(2026, 12, 10, 17, 0, 0))

    case('גרסת המודל', st['model_version'], 'v99')
    case('מספר הערכים (בלי bundle)', st['entries'], 2)
    case('שעה', st['time'], '2026-12-10T17:00:00')
    case('אין git בתיקייה זמנית – last_commit None', st['last_commit'], None)
    q = st['queue']
    case('משימות שהוגדרו', q['defined'], 4)
    case('משימות פתוחות', [t['id'] for t in q['open_tasks']], ['T-10', 'T-12', 'T-13'])
    case('open_recent', q['open_recent'], 3)
    case('נמען', q['open_tasks'][0]['to'], 'סוכן א')
    case('כותרת בלי כוכביות', q['open_tasks'][0]['title'], 'כותרת עשר: פרטים')
    case('פילוח לפי נמען', q['open_by_assignee'], {'סוכן א': 2, 'לא צוין': 1})
    case('משימה מחוץ ל"משימות חדשות" אינה נספרת', any(t['id'] == 'T-77' for t in q['open_tasks']), False)
    f = st['tools']['files']
    case('כלי פשוט – רץ', (f['plain.py']['needs'], f['plain.py']['runnable']), ([], True))
    case('bpy – חסום', (f['blend.py']['needs'], f['blend.py']['runnable']), (['bpy'], False))
    case('scipy – חסום', f['snd.py']['missing'], ['scipy'])
    case('scipy דרך ייבוא של כלי אחר', f['uses_snd.py']['missing'], ['scipy'])
    case('scipy דרך שתי רמות ייבוא (בדיקה)', f['test_snd.py']['missing'], ['scipy'])
    case('ffmpeg – חסום', f['vid.py']['missing'], ['ffmpeg'])
    case('ffmpeg לא עובר בייבוא', f['uses_vid.py']['runnable'], True)
    case('אזכור בהערה או במחרוזת אינו דרישה', f['mention.py']['needs'], [])
    case('ייבוא עצל בתוך פונקציה של כלי אחר אינו דרישה (bpy ישיר – כן)', f['lazy.py']['needs'], ['bpy'])
    case('bpy_tools', st['tools']['bpy_tools'], ['blend.py', 'lazy.py'])
    case('סיכום כלים', (st['tools']['total'], st['tools']['runnable']), (10, 4))
    case('סיכום בדיקות', (st['tools']['tests_total'], st['tools']['tests_runnable']), (2, 1))
    case('blocked_by', st['tools']['blocked_by'], {'bpy': ['blend.py', 'lazy.py'], 'ffmpeg': ['vid.py'], 'scipy': ['snd.py', 'test_snd.py', 'uses_snd.py']})
    caps2 = dict(modules=dict(bpy=True, numpy=True, scipy=True, PIL=True), programs=dict(ffmpeg=True, git=True, gh=True, xz=True))
    case('כשהכול מותקן – הכול רץ', S.build(R, caps=caps2)['tools']['runnable'], 10)
    s = S.summary(st)
    case('סיכום בעברית כולל את החסר', 'חסר במחשב: bpy, scipy, ffmpeg' in s and 'v99' in s, True)
    json.dumps(st, ensure_ascii=False); case('הפלט הוא JSON תקין', True, True)

# --- המאגר האמיתי ---
real = S.build()
case('אמיתי: גרסת מודל קיימת', bool(real['model_version']), True)
case('אמיתי: יש ערכים', real['entries'] > 50, True)
case('אמיתי: יש משימות פתוחות', real['queue']['open'] > 0, True)
rf = real['tools']['files']
case('אמיתי: sfx_shir דורש scipy', 'scipy' in rf['sfx_shir.py']['needs'], True)
case('אמיתי: nisuch_shir_sync אינו דורש דבר', rf['nisuch_shir_sync.py']['needs'], [])
case('אמיתי: station_status אינו דורש דבר', rf['station_status.py']['needs'], [])
case('אמיתי: capabilities נמדד', set(real['capabilities']['modules']) == set(S.MODULES), True)
print('INFO', S.summary(real).replace('\n', ' | '))

print('%d/%d' % (OK, OK + FAIL))
sys.exit(1 if FAIL else 0)
