#!/usr/bin/env python3
# test_route_minimap.py – בדיקות ל-route_minimap.py: ריצה נקייה עוברת, וקלקולים מכוונים נתפסים (הממציא, 9.12.2026).
# דורש את המטמון work/route_minimap/grid.npz (ריצה אחת עם --blend). שימוש: python3 -I tools/test_route_minimap.py
# T-1170 (הממציא, תחנה 4): תהליך בן עם פלט עברי – '-X utf8' ו-encoding='utf-8', כדי שהבדיקה תרוץ גם ב-Windows; תוכן הבדיקות לא שונה.
import os, sys, json, copy, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, 'tools', 'route_minimap.py')
PATH0 = json.load(open(os.path.join(ROOT, 'data', 'avoda_path.json'), encoding='utf-8'))
PLAN0 = json.load(open(os.path.join(ROOT, 'data', 'tamid_film_plan.json'), encoding='utf-8'))
TMP = tempfile.mkdtemp(prefix='rm_test_')
# T-1222 (הממציא, תחנה 5): קובץ האפייה grid.npz נאפה מן המודל (route_minimap.py --blend, דורש bpy – סוכן א בלבד) ואינו במאגר.
# כשהוא חסר הבדיקה אינה קורסת ואינה "עוברת": היא מדווחת SKIP במפורש ויוצאת בקוד 77 (דילוג – לא 0). אפשר לתת מיקום אחר
# במשתנה הסביבה ROUTE_MINIMAP_GRID. שום בדיקה לא הוקלה: כשהקובץ קיים הכול רץ כרגיל.
SKIP_CODE = 77
GRID = os.environ.get('ROUTE_MINIMAP_GRID') or os.path.join(ROOT, 'work', 'route_minimap', 'grid.npz')

# T-1243 (הממציא, תחנה 6): בדיקות שרצות תמיד, גם בלי קובץ אפייה – route_minimap --check בלי grid.npz (או עם קובץ פגום) אינו קורס:
# הוא כותב report.json לתיקיית ה---out עם R0=FAIL ויוצא בקוד 3. (קודם: Traceback ובלי דוח – זו הייתה הנפילה ב-Windows.)
pre = []
def pre_case(name, grid_path):
    out = os.path.join(TMP, 'pre_%d' % len(pre))
    r = subprocess.run([sys.executable, '-X', 'utf8', '-I', TOOL, '--check', '--grid', grid_path, '--out', out],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    rp = os.path.join(out, 'report.json'); rep = json.load(open(rp, encoding='utf-8')) if os.path.isfile(rp) else {}
    res = {c['id']: c['status'] for c in rep.get('checks', [])}
    ok = r.returncode == 3 and res == {'R0': 'FAIL'} and rep.get('summary') == {'FAIL': 1} and 'Traceback' not in r.stderr and 'R0' in r.stdout
    pre.append(ok); print('%s  %s → דוח %s, קוד %d' % ('✓' if ok else '✗', name, res or 'לא נכתב', r.returncode))
    if not ok: print((r.stdout + r.stderr)[-600:])
pre_case('בלי קובץ אפייה – דוח עם R0=FAIL, קוד 3, בלי Traceback', os.path.join(TMP, 'no_such_dir', 'grid.npz'))
_bad = os.path.join(TMP, 'bad_grid.npz'); open(_bad, 'wb').write(b'this is not an npz file')
pre_case('קובץ אפייה פגום – דוח עם R0=FAIL, קוד 3, בלי Traceback', _bad)
if not all(pre):
    print('%d/%d' % (sum(pre), len(pre))); sys.exit(1)

if not os.path.isfile(GRID):
    print('%d/%d בדיקות "בלי קובץ אפייה" עברו; בדיקות המסלול עצמן:' % (sum(pre), len(pre)))
    print('SKIP  חסר קובץ אפייה: %s' % GRID)
    print('      בדיקות המסלול (12) לא רצו – זה אינו PASS. לאפות: python3 -I tools/route_minimap.py --blend <model.blend> (bpy – סוכן א),')
    print('      או להצביע על קובץ קיים: ROUTE_MINIMAP_GRID=<נתיב ל-grid.npz>')
    sys.exit(SKIP_CODE)

def run(path=None, plan=None, extra=()):
    pp, pl = os.path.join(TMP, 'path.json'), os.path.join(TMP, 'plan.json')
    json.dump(path or PATH0, open(pp, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(plan or PLAN0, open(pl, 'w', encoding='utf-8'), ensure_ascii=False)
    rp = os.path.join(TMP, 'out', 'report.json')
    if os.path.exists(rp): os.remove(rp)   # שלא ייקרא דוח של ריצה קודמת
    r = subprocess.run([sys.executable, '-X', 'utf8', '-I', TOOL, '--check', '--grid', GRID, '--path', pp, '--plan', pl, '--out', os.path.join(TMP, 'out')] + list(extra),
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if not os.path.isfile(rp):
        print('FAIL  route_minimap לא כתב דוח (קוד %d):\n%s' % (r.returncode, (r.stdout + r.stderr)[-1200:])); sys.exit(1)
    rep = json.load(open(os.path.join(TMP, 'out', 'report.json'), encoding='utf-8'))
    return r.returncode, {c['id']: c['status'] for c in rep['checks']}

def st(path, n): return next(s for s in path['stations'] if s['n'] == n)
cases = []
def case(name, want_id, want_status, path=None, plan=None, extra=(), code=None):
    rc, res = run(path, plan, extra); ok = res.get(want_id) == want_status and (code is None or rc == code)
    cases.append(ok); print('%s  %s → %s=%s (קוד %d)' % ('✓' if ok else '✗', name, want_id, res.get(want_id), rc))

case('ריצה נקייה – בלי FAIL', 'R2', 'PASS', code=0)
case('ריצה נקייה – זמנים מוצעים: סנכרון קול-מפה', 'R8', 'PASS', extra=('--timing', 'suggested'), code=0)
p = copy.deepcopy(PATH0); st(p, 12)['pos'] = [-185.0, 45.0, 22.03]
case('תחנה בקודש הקדשים', 'R2', 'FAIL', path=p, code=1)
p = copy.deepcopy(PATH0); st(p, 11)['key'] = 'shaar_x'
case('אין תחנת פתיחת שער – כניסה להיכל אסורה', 'R3', 'FAIL', path=p, code=1)
p = copy.deepcopy(PATH0); pl = copy.deepcopy(PLAN0)
z = st(p, 15); z.update(pos=[-71.0, 36.0, 24.83], show=True, key='zrika', zone='altar_top')
pl['rows'].append(dict(station_n=15, start=78.03, end=78.5, scene_time='morning', minute=[26, 28]))
case('הזריקה עם סמן וזמן', 'R6', 'FAIL', path=p, plan=pl, code=1)
pl = copy.deepcopy(PLAN0)
for r in pl['rows']:
    if r['station_n'] == 10: r['end'] = r['start'] + 0.6 if r['shot'].endswith('_a') else r['end']
for r in pl['rows']:
    if r['station_n'] == 10 and r['shot'].endswith('_b'): r['start'] = r['end'] - 0.6
case('חלון קצר מדי להליכה מן הגזית לבית המוקד', 'R7', 'WARN', plan=pl, code=0)
p = copy.deepcopy(PATH0); s12, s13 = st(p, 12), st(p, 13); s12['n'], s13['n'] = 13, 12
case('סדר תחנות שבור', 'R1', 'FAIL', path=p, code=1)
# T-302: הנסכים – עולה וחוזר על עקביו (זבחים ו,ג)
case('ריצה נקייה – נסכים על עקביו', 'R11', 'PASS', code=0)
p = copy.deepcopy(PATH0); st(p, 25)['zone'] = 'azara'
case('הנסכים בלי עלייה נפרדת בכבש', 'R11', 'FAIL', path=p, code=1)
# T-303: הליכה ארוכה – מעבר-חתך
case('ריצה נקייה – מעבר-חתך לבית המוקד ← לשכת הגזית', 'R12', 'PASS', code=0)
cases = pre + cases
print('%d/%d' % (sum(cases), len(cases))); sys.exit(0 if all(cases) else 1)
