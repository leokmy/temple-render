#!/usr/bin/env python3
# drawings_all.py – T-187: מריץ את שלושת כלי השרטוט מן המודל ופולט דוח אחד work/drawings/report.json (הממציא, 8.12.2026).
#   heichal_plan.py (תכנית ההיכל), heichal_section.py (חתך גובה, T-185), azara_plan.py (תכנית העזרה, T-186).
# שימוש: python3 -I tools/drawings_all.py [--blend work/model.blend] [--outdir work/drawings]
# קוד יציאה 1 אם באחד הכלים יש FAIL. הכלים פותחים את המודל לקריאה בלבד – אין שמירה.
import os, sys, json, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import argv_get, model_version, ROOT

a = sys.argv[1:]
BLEND = argv_get(a, '--blend', os.path.join(ROOT, 'work', 'model.blend'))
OD = argv_get(a, '--outdir', os.path.join(ROOT, 'work', 'drawings'))
os.makedirs(OD, exist_ok=True)
T = os.path.join(ROOT, 'tools')
JOBS = [
    ('heichal_plan', [os.path.join(T, 'heichal_plan.py'), '--blend', BLEND, '--out', os.path.join(OD, 'heichal_plan.png'), '--json', os.path.join(OD, 'heichal_plan.json')]),
    ('heichal_section', [os.path.join(T, 'heichal_section.py'), '--blend', BLEND, '--out', os.path.join(OD, 'heichal_section'), '--json', os.path.join(OD, 'heichal_section.json')]),
    ('azara_plan', [os.path.join(T, 'azara_plan.py'), '--blend', BLEND, '--out', os.path.join(OD, 'azara_plan'), '--json', os.path.join(OD, 'azara_plan.json')]),
    ('levels_profile', [os.path.join(T, 'levels_profile.py'), '--blend', BLEND, '--out', os.path.join(OD, 'levels_profile'), '--json', os.path.join(OD, 'levels_profile.json')]),
]
rep = dict(created=time.strftime('%Y-%m-%d %H:%M:%S'), model=model_version(), blend=os.path.relpath(BLEND, ROOT), tools=[], totals={})
for name, cmd in JOBS:
    t0 = time.time()
    r = subprocess.run([sys.executable, '-I'] + cmd, capture_output=True, text=True)
    jp = cmd[cmd.index('--json') + 1]
    try: d = json.load(open(jp, encoding='utf-8'))
    except Exception as e: d = dict(error=str(e), stderr=r.stderr[-800:])
    checks = d.get('checks', [])
    summ = {}
    for c in checks: summ[c['status']] = summ.get(c['status'], 0) + 1
    for k, v in summ.items(): rep['totals'][k] = rep['totals'].get(k, 0) + v
    rep['tools'].append(dict(tool=name, exit=r.returncode, seconds=round(time.time() - t0, 1), summary=summ,
                             outputs=[p for p in [d.get('out'), d.get('svg'), d.get('png')] if p], json=jp,
                             fails=[c for c in checks if c['status'] in ('FAIL', 'WARN', 'MISSING')]))
    print('%-16s exit %d  %s' % (name, r.returncode, ' '.join('%s=%d' % kv for kv in sorted(summ.items()))))
    if r.returncode not in (0, 1): print(r.stderr[-1500:], file=sys.stderr)
out = os.path.join(OD, 'report.json')
json.dump(rep, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('totals', rep['totals'], '| report', out)
sys.exit(1 if rep['totals'].get('FAIL') or any(t['exit'] not in (0, 1) for t in rep['tools']) else 0)
