#!/usr/bin/env python3
# בדיקות ל-lashon_audit.py (T-386, הממציא, לילה יז) על מאגר זעיר מסונתז.
import os, sys, json, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import lashon_audit as la
ok = 0
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, '' if cond else info); ok += bool(cond)
    if not cond: sys.exit(1)

# 1. זיהוי מראי מקום
refs = [r[2] for r in la.find_refs('תמיד ז,ג ("תקעו והשתחוו") ורמב"ם כלי המקדש ג,ג; רמב"ם תמידין ומוספין ו (מספר ההלכה)')]
check('זיהוי משנה ורמב"ם', refs == ['תמיד ז,ג', 'רמב"ם כלי המקדש ג,ג', 'רמב"ם תמידין ומוספין ו'], refs)
check('"תמיד של שחר" אינו מראה מקום', la.find_refs('תמיד של שחר – לא אומת') == [])
check('טווח: ג,ו–ז נשמר; א–משמר נחתך', [r[2] for r in la.find_refs('תמיד ג,ו–ז; מידות א,א–משמרות')] == ['תמיד ג,ו–ז', 'מידות א,א'])
check('דברי הימים ב', [r[2] for r in la.find_refs('דברי הימים ב ה,יב')] == ['דברי הימים ב ה,יב'])
check('גימטריה', la.gem('טו') == 15 and la.gem('קעו') == 176 and la.gem('של') == 330 and la.gem('לש') is None)
check('מפתחות lashon_verified', {'יומא ג,א', 'יומא כח,א'} <= la.ref_variants('יומא ג,א (כח,א)')
      and 'רמב"ם תמידין ומוספין א,י' in la.ref_variants('רמב"ם תמידין ומוספין א,י–יא'))
# "אומת: X | לא אומת: Y" – הסימון חל על Y (T-399, לילה יח)
_t = 'אומת: תמיד ג,ב | לא אומת: יומא כח,א, תמיד ה,ב'
_v, _ = la.load_verified('/nonexistent')
_v = {'תמיד ג,ב': {'key': 'תמיד ג,ב'}, 'יומא כח,א': {'key': 'יומא כח,א'}}
check('רשימה אחרי "לא אומת:" – הראשון שלא אומת', la.locate(_t, la.MARK.search(_t), '', _v)[2] == 'תמיד ה,ב',
      la.locate(_t, la.MARK.search(_t), '', _v))

# תווית בתוך מרכאות אינה סימון (לילה לז, T-775)
check('"לא אומת" במרכאות – אזכור תווית, לא נספר', list(la.occurrences('הסטטוס "אומת"/"לא אומת" לכל קול')) == []
      and list(la.occurrences("{'לא אומת'}")) == [] and len(list(la.occurrences('תמיד ז,ג – לא אומת'))) == 1
      and len(list(la.occurrences('"רמב"ם ז,ה – מספר לא אומת"'))) == 1)

# 2. מאגר זעיר
T = tempfile.mkdtemp()
for d in ('data', 'entries', 'tools'):
    os.makedirs(os.path.join(T, d))
def w(p, o):
    json.dump(o, open(os.path.join(T, p), 'w', encoding='utf-8'), ensure_ascii=False)
w('data/lashon_verified.json', {'refs': {'ערכין ב,ה': {'quote': 'והצלצל לבד', 'url': 'https://mishnah.org/x'}},
                                'not_verified': {'תמיד ז,ד': 'חסום'}})
w('data/sound_events.json', {'events': [
    {'id': 'S1', 'wording': 'ערכין ב,ה: "והצלצל לבד" – לא אומת'},                                  # לסנכרן
    {'id': 'S2', 'wording': 'תמיד ז,ג: "הגיעו לפרק תקעו והשתחוו העם" – לא אומת'},
    {'id': 'S3', 'wording': 'רמב"ם כלי המקדש ג,ג (מספר ההלכה – לא אומת)'}]})
w('data/sound_map_cues.json', {'cues': [{'id': 'C1', 'source': 'תמיד ז,ג (לשון לא אומתה)'}]})
w('data/narration_x.json', {'lines': [{'text': 'שיר של יום', 'src': ['תמיד ז,ד'], 'lashon': 'לא אומת'}]})   # מקור מן השכן
w('entries/good.json', {'id': 'good', 'status': 'נבדק', 'chain': [
    {'ref': 'מידות ב,ו', 'quote_short': 'שלש מעלות של חצי אמה', 'quote_from': 'measures.json; לא אומתה מחדש בסבב זה'},
    {'ref': 'אבות ה,ה', 'point': 'משתחווים רווחים (לשון לא אומתה)'}]})
w('entries/draft.json', {'id': 'draft', 'status': 'טיוטה', 'chain': [
    {'ref': 'יומא כא,א', 'quote_short': 'ניסי דבראי', 'quote_from': 'פרשנים – לא אומת'}]})
w('entries/access.json', {'id': 'access', 'status': 'טיוטה', 'sources_checked': [                  # T-817: הערת גישה
    {'source': 'יומא כא,א', 'access': 'לא נגיש בסבב 8.12.2026 – לא אומת'}]})
w('entries/bundle.json', {'x': 'תמיד ז,ג – לא אומת'})                                              # מדולג
open(os.path.join(T, 'tools', 'x.py'), 'w', encoding='utf-8').write(
    '# שכבת השיר\n#   12 קולות (ערכין ב,ו: "אין פוחתין" – לא אומת)\nx = 1\n')
out = os.path.join(T, 'out'); q = os.path.join(T, 'data', 'lashon_queue.json')
# T-1124: מצב בדיקה (ברירת המחדל, וגם עם --queue בלי --write) אינו כותב את התור; הדוח והתוצאה זהים לריצת --write
rc0 = la.main(['--root', T, '--out', out])
rc0b = la.main(['--root', T, '--out', out, '--queue', q])
check('T-1124: מצב בדיקה אינו כותב את התור', rc0 == 0 and rc0b == 0 and not os.path.exists(q))
rep0 = json.load(open(os.path.join(out, 'report.json'), encoding='utf-8'))
rc = la.main(['--root', T, '--out', out, '--queue', q, '--write'])
rep = json.load(open(os.path.join(out, 'report.json'), encoding='utf-8'))
s = rep['summary']
check('T-1124: הדוח במצב בדיקה זהה לדוח של --write', rep0 == rep and os.path.exists(q))
_qb = open(q, 'rb').read()
la.main(['--root', T, '--out', out, '--queue', q]); la.main(['--root', T, '--out', out, '--queue', q, '--write', '--no-queue'])
check('T-1124: ריצת בדיקה חוזרת אינה משנה תור קיים', open(q, 'rb').read() == _qb)
check('ריצה נקייה: קוד 0 (הטיוטה אינה מעכבת)', rc == 0 and s['fail'] == 0, s)
check('מספר המופעים (bundle מדולג; כולל הערת הגישה של T-817)', s['occurrences'] == 10, s)
refs = {it['ref'] for it in rep['items']}
check('מקור מן השדה השכן (src)', 'תמיד ז,ד' in refs, refs)
check('הערה בכלי – ערכין ב,ו', any(it['file'] == 'tools/x.py' and it['ref'] == 'ערכין ב,ו' and it['line'] == 2 for it in rep['items']))
check('לסנכרן: ערכין ב,ה אומת ועדיין "לא אומת"', s['sync_warnings'] == 1 and rep['sync'][0]['ref'] == 'ערכין ב,ה', rep['sync'])
check('לאמת מחדש – לא FAIL', s['reverify'] == 1)
check('מספר הלכה מסווג', any(it['kind'] == 'מספר הלכה' and it['ref'] == 'רמב"ם כלי המקדש ג,ג' for it in rep['items']))
g = rep['groups'][0]
check('מיון: תמיד ז ראשון (3 מופעים)', g['group'] == 'תמיד ז' and g['count'] == 3, rep['groups'][:2])
qq = json.load(open(q, encoding='utf-8'))['queue']
e = {x['ref']: x for x in qq}
check('תור: לסנכרן עם קישור, לא-אומת עם קישור ויקיטקסט', e['ערכין ב,ה']['already_verified'] and e['ערכין ב,ה']['url']
      and 'wikisource' in (e['תמיד ז,ג']['url'] or '') and e['תמיד ז,ד']['note'] == 'חסום', e)
check('תור: לא-אומת לפני לסנכרן', qq.index(e['תמיד ז,ג']) < qq.index(e['ערכין ב,ה']))
check('report.md נכתב', '## לסנכרן' in open(os.path.join(out, 'report.md'), encoding='utf-8').read())
# T-817(ג) (לילה לט): הערת גישה ומחרוזת קוד נספרות בנפרד מן הפתוחים
_cat = {(it['file'], it['path']): it['category'] for it in rep['items']}
check('T-817: הערת גישה', _cat.get(('entries/access.json', 'sources_checked/0/access')) == 'הערת גישה', _cat)
check('T-817: tools/*.py – מחרוזת קוד', _cat.get(('tools/x.py', 'line 2')) == 'מחרוזת קוד', _cat)
check('T-817: סכום הקטגוריות', s['open'] + s['access_notes'] + s['code_strings'] == s['occurrences']
      and s['access_notes'] == 1 and s['open'] >= 1, s)

# 3. FAIL: ערך "נבדק" עם לשון שלא אומתה
w('entries/draft.json', {'id': 'draft', 'status': 'נבדק', 'chain': [
    {'ref': 'יומא כא,א', 'quote_short': 'ניסי דבראי', 'quote_from': 'פרשנים – לא אומת'}]})
rc = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(ROOT, 'tools', 'lashon_audit.py'), '--root', T, '--out', out, '--no-queue'],
                    capture_output=True, text=True, encoding='utf-8')
rep = json.load(open(os.path.join(out, 'report.json'), encoding='utf-8'))
check('FAIL וקוד 1', rc.returncode == 1 and rep['summary']['status'] == 'FAIL' and rep['fails'][0]['ref'] == 'יומא כא,א', rc.stdout)
print(f'{ok}/{ok}')
