#!/usr/bin/env python3
# setup_win.py – המקבילה של setup.sh לתחנת Windows (LAPTOP-6FCQV3E8, 15.12.2026). setup.sh לא שונה.
# שימוש:  <venv>\Scripts\python.exe -X utf8 -I tools\setup_win.py
# דורש: סביבה מבודדת עם Python 3.13 ו-bpy==5.3.0, numpy, pillow (C:\Users\Owner\temple-venv).
# תוצאה: work/model.blend (המודל העדכני, פרוס), work/tex/, work/measure_guard.log. יוצא 1 אם measure_guard נכשל.
import os, sys, lzma, shutil, subprocess, time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.environ.get('WORK', os.path.join(REPO, 'work'))
PY = sys.executable
t0 = time.time()
for d in ('tex', 'fonts', 'out'):
    os.makedirs(os.path.join(WORK, d), exist_ok=True)

# מרקמים
src = os.path.join(REPO, 'assets', 'tex')
n = 0
for f in os.listdir(src):
    dst = os.path.join(WORK, 'tex', f)
    if not os.path.exists(dst):
        shutil.copy2(os.path.join(src, f), dst); n += 1
print('מרקמים חדשים:', n)

# המודל
blend = os.path.join(WORK, 'model.blend')
with lzma.open(os.path.join(REPO, 'models', 'temple_current.blend.xz')) as fi, open(blend, 'wb') as fo:
    shutil.copyfileobj(fi, fo, 1 << 20)
r = subprocess.run([PY, '-X', 'utf8', '-I', os.path.join(REPO, 'tools', 'relink_tex.py'), blend, os.path.join(WORK, 'tex')],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
print('\n'.join(l for l in r.stdout.splitlines() if 'relinked' in l))
for b1 in (blend + '1',):
    if os.path.exists(b1): os.remove(b1)

# גרסה (T-903)
fv = open(os.path.join(REPO, 'models', 'VERSION'), encoding='utf-8').read().strip()
r = subprocess.run([PY, '-X', 'utf8', '-I', '-c',
                    "import sys,bpy;bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);print('MV=%s'%bpy.context.scene.get('model_version','?'))", blend],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
mv = next((l.split('=', 1)[1] for l in r.stdout.splitlines() if l.startswith('MV=')), '?')
print('גרסת המודל: פרוס', mv, '| models/VERSION', fv)
if mv not in ('?', fv):
    print('T-903: המודל הפרוס אינו models/VERSION'); sys.exit(1)

# measure_guard – חובה לפני כל רינדור
log = os.path.join(WORK, 'measure_guard.log')
with open(log, 'w', encoding='utf-8') as fo:
    r = subprocess.run([PY, '-X', 'utf8', '-I', os.path.join(REPO, 'tools', 'measure_guard.py'), blend],
                       stdout=fo, stderr=subprocess.STDOUT, encoding='utf-8', errors='replace')
lines = open(log, encoding='utf-8', errors='replace').read().splitlines()
npass = sum(l.startswith('PASS') for l in lines); nfail = sum(l.startswith('FAIL') for l in lines)
print('measure_guard: %d עברו, %d נכשלו (קוד %d)' % (npass, nfail, r.returncode))
if r.returncode != 0:
    print('\n'.join(lines[-30:])); sys.exit(1)
print('מוכן תוך %d שניות. מודל: %s' % (time.time() - t0, blend))
