#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""בדיקות ל-tools/pano_proj.py (T-1273) ולשוטי הפנורמה ברשימת השוטים. בלי bpy.  שימוש: python3 tools/test_pano_proj.py"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pano_proj as P

n = 0
def ok(c, msg):
    global n
    n += 1
    if not c: print('FAIL', msg); sys.exit(1)

def close(a, b, e=1e-9): return abs(a - b) < e

ok(P.pano_size(1280) == (1280, 640), 'pano_size 1280')
ok(P.pano_size(1280, 2560) == (2560, 1280), 'pano_size pano_w')
ok(P.pano_size(961) == (960, 480), 'pano_size odd')
for w in (640, 960, 1280, 2048, 2560):
    pw, ph = P.pano_size(w); ok(pw == 2 * ph, 'ratio 2:1 %d' % w)
try: P.pano_size(1); ok(False, 'pano_size 1 should raise')
except ValueError: ok(True, '')
u, t = P.equirect_uv((0, 0, -1)); ok(close(u, 0.5) and close(t, 0.5), 'forward = centre')
u, t = P.equirect_uv((1, 0, 0)); ok(close(u, 0.75) and close(t, 0.5), 'right = 3/4')
u, t = P.equirect_uv((-1, 0, 0)); ok(close(u, 0.25) and close(t, 0.5), 'left = 1/4')
u, t = P.equirect_uv((0, 1, 0)); ok(close(t, 0.0), 'up = top')
u, t = P.equirect_uv((0, -1, 0)); ok(close(t, 1.0), 'down = bottom')
u, t = P.equirect_uv((1e-9, 0, 1)); ok(u > 0.999 and close(t, 0.5), 'behind = right edge')
u, t = P.equirect_uv((0, 1, -1)); ok(close(u, 0.5) and close(t, 0.25), '45 deg up')
ok(P.equirect_uv((0, 0, 0)) is None, 'origin')
for k in range(50):                       # כל כיוון נופל בתוך התמונה, והמרחק אינו משנה
    a, b = k * 0.37, math.sin(k) * 1.4
    v = (math.cos(b) * math.sin(a), math.sin(b), -math.cos(b) * math.cos(a))
    u, t = P.equirect_uv(v); u2, t2 = P.equirect_uv([7.5 * c for c in v])
    ok(0 <= u <= 1 and 0 <= t <= 1, 'in range'); ok(close(u, u2, 1e-7) and close(t, t2, 1e-7), 'scale invariant')
d = P.level_dir((-44, 45, 19), (-100, 45, 40)); ok(close(d[0], -1) and close(d[1], 0) and d[2] == 0, 'level west')
try: P.level_dir((0, 0, 0), (0, 0, 5)); ok(False, 'vertical should raise')
except ValueError: ok(True, '')

# שוטי הפנורמה ברשימות השוטים: loc/target, מבט מערבה (מרכז התמונה למערב – data/gemini_request_12-12_station4.md), בלי marker/ortho
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
seen = 0
for fn in sorted(os.listdir(os.path.join(REPO, 'shots'))):
    if not fn.endswith('.json'): continue
    try: L = json.load(open(os.path.join(REPO, 'shots', fn), encoding='utf-8'))
    except Exception: continue
    if not isinstance(L, list): continue
    for sh in L:
        if not (isinstance(sh, dict) and sh.get('pano')): continue
        seen += 1; nm = '%s:%s' % (fn, sh.get('name'))
        ok('loc' in sh and 'target' in sh and 'marker' not in sh and 'ortho_scale' not in sh, nm + ' pano needs loc/target only')
        ok(not sh.get('film_lens') and not sh.get('depth') and not sh.get('masks') and not sh.get('lights') and not sh.get('torches'),
           nm + ' pano: בלי film_lens/depth/masks/lights/torches (אינם תומכים בפנורמה)')
        d = P.level_dir(sh['loc'], sh['target'])
        if sh['name'].startswith('PANO_'): ok(d[0] < -0.99, nm + ' מרכז התמונה למערב')
        pw, ph = P.pano_size(1280, sh.get('pano_w')); ok(pw == 2 * ph and pw <= 4096, nm + ' size')
ok(seen >= 2, 'שתי פנורמות לפחות ברשימות השוטים (PANO_azara_east, PANO_heichal), נמצאו %d' % seen)
print('test_pano_proj: %d/%d PASS' % (n, n))
