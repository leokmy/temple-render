#!/usr/bin/env python3
# test_shot_parallax.py – בדיקות ל-shot_parallax.py (T-1580, הממציא, תחנה 14). החלק הטהור בלי bpy; אם bpy מותקן – גם סצנה זעירה
# בזיכרון (לא המודל; שום קובץ אינו נשמר). שימוש: python -I tools/test_shot_parallax.py   (קוד 1 אם בדיקה נכשלה)
import os, sys, json, math, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import shot_parallax as P
import shot_figures as F

fails = []


def ok(name, cond, info=''):
    print('%s  %s%s' % ('PASS' if cond else 'FAIL', name, ('  ' + str(info)) if info and not cond else ''))
    if not cond: fails.append(name)


rng = np.random.RandomState(5)
LOC, TGT = (0.0, 0.0, 2.0), (30.0, 0.0, 2.0)
cam = F.cam_from_look(LOC, TGT, 24)
def wall(x, n=400):            # קיר שטוח מול המצלמה, במרחק x
    return np.stack([np.full(n, x), rng.uniform(-x * 0.5, x * 0.5, n), 2 + rng.uniform(-x * 0.25, x * 0.25, n)], 1)
def deep(n=400):               # סצנה עמוקה: קרוב (8) ורחוק (80) מעורבים
    return np.vstack([wall(8.0, n // 2), wall(80.0, n // 2)])
C = P.candidates(LOC, TGT, 2.0)

# --- zoompan מוסבר לגמרי ← שארית אפס
a = rng.uniform(0, 1, (200, 2)); th = 0.05; R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
res, s, raw = P.similarity_residual(a, 1.3 * a @ R.T + np.array([0.1, -0.05]))
ok('zoompan טהור (הגדלה 1.3, סיבוב, הזזה) ← שארית 0, קנה מידה 1.3', res.max() < 1e-9 and abs(s - 1.3) < 1e-9 and raw.max() > 0.05)
ok('פחות משלוש נקודות ← שארית 0', P.similarity_residual(a[:2], a[:2] + 1)[0].sum() == 0)

# --- קיר שטוח = שקופית; סצנה עמוקה = חיה
for nm in ('truck_right', 'crane_up', 'dolly_in'):
    r = P.parallax(cam, F.cam_from_look(C[nm][0], C[nm][1], 24), wall(30.0))
    ok('קיר שטוח, %s ← "שקופית" (שארית ≈ 0) אף שהתמונה זזה' % nm, r['parallax_pct'] < 0.01 and r['motion_pct'] > 0.5 and P.verdict(r['parallax_pct']) == 'שקופית', r)
rt = P.parallax(cam, F.cam_from_look(C['truck_right'][0], C['truck_right'][1], 24), deep())
ok('סצנה עמוקה, טראק ← "חי"', P.verdict(rt['parallax_pct']) == 'חי' and rt['parallax_pct'] > 3, rt)
rd = P.parallax(cam, F.cam_from_look(C['dolly_in'][0], C['dolly_in'][1], 24), deep())
ok('סצנה עמוקה, דולי ← יש פרלקסה', rd['parallax_pct'] > P.FLAT, rd)
r0 = P.parallax(cam, cam, deep())
ok('בלי תנועה ← 0', r0['parallax_pct'] == 0 and r0['motion_pct'] == 0 and r0['zoom'] == 1.0)
big = P.parallax(cam, F.cam_from_look(*P.candidates(LOC, TGT, 4.0)['truck_right'], 24), deep())
ok('תנועה כפולה ← פרלקסה גדולה יותר', big['parallax_pct'] > rt['parallax_pct'] * 1.5, (big, rt))
ok('בלי נקודות ← 0, לא קריסה', P.parallax(cam, cam, np.zeros((0, 3)))['n'] == 0)
far = P.parallax(cam, F.cam_from_look((0, 0, 2), (0, 30, 2), 24), deep())
ok('מצלמה שהסתובבה לגמרי ← kept נמוך', far['kept'] < 0.2, far)
ok('ספים: 0.1 שקופית, 1.0 עדין, 2.0 חי', [P.verdict(x) for x in (0.1, 1.0, 2.0)] == ['שקופית', 'עדין', 'חי'])

# --- המועמדות
ok('שמונה מועמדות', set(C) == set(P.HE))
ok('דולי פנימה: לאורך קו המבט, 2 אמות', C['dolly_in'][0] == [2.0, 0.0, 2.0] and C['dolly_in'][1] == [32.0, 0.0, 2.0])
ok('טראק ימינה: אל ימין המסך (‎-Y כשמביטים אל +X), המטרה זזה אתה', C['truck_right'][0] == [0.0, -2.0, 2.0] and C['truck_right'][1] == [30.0, -2.0, 2.0])
ok('מנוף מעלה: +Z', C['crane_up'][0] == [0.0, 0.0, 4.0])
d = np.array(C['arc_right'][0]) - np.array(TGT)
ok('קשת: המרחק מן המטרה נשמר, המטרה קבועה, המצלמה נעה ימינה', abs(np.hypot(d[0], d[1]) - 30) < 1e-3 and C['arc_right'][1] == list(TGT) and C['arc_right'][0][1] < 0, C['arc_right'])
ra = P.parallax(cam, F.cam_from_look(C['arc_right'][0], C['arc_right'][1], 24), wall(30.0))
ok('קיר שטוח, קשת ← "שקופית" (הפרספקטיבה של משטח מוסברת בהומוגרפיה)', ra['parallax_pct'] < 0.01 and ra['motion_pct'] > 0.3, ra)
rp = P.parallax(cam, F.cam_from_look(LOC, (30.0, 3.0, 2.0), 24), deep())
ok('סיבוב מצלמה במקומה (פאן) בסצנה עמוקה ← "שקופית" – אין פרלקסה בלי תזוזה', rp['parallax_pct'] < 0.01 and rp['motion_pct'] > 3, rp)
ok('מבט אנכי: בלי קשת, לא קריסה', 'arc_right' not in P.candidates((0, 0, 10), (0, 0, 0), 1.0))

# --- המסלול והפלט
ok('האטה: 0, חצי, 1', P.ease(0) == 0 and P.ease(0.5) == 0.5 and P.ease(1) == 1)
pt = P.path(LOC, TGT, C['dolly_in'][0], C['dolly_in'][1], 9, 'dolly_in')
st = [pt[i + 1][0][0] - pt[i][0][0] for i in range(8)]
ok('מסלול: מתחיל בהתחלה, נגמר בסוף, צעדים קטנים בקצוות', pt[0][0] == list(LOC) and pt[-1][0] == C['dolly_in'][0] and st[0] < st[3] and st[-1] < st[4] and min(st) > 0, st)
pa = P.path(LOC, TGT, C['arc_left'][0], C['arc_left'][1], 7, 'arc_left')
ok('מסלול קשת: כל הנקודות במרחק 30 מן המטרה', all(abs(math.hypot(p[0][0] - 30, p[0][1]) - 30) < 1e-3 for p in pa))
sh = dict(name='K1', loc=list(LOC), target=list(TGT), lens=24, note='הערה', hide=['x'], expect_figures=0, depth=True, subject_box=[0.2, 0.2, 0.8, 0.9])
em = P.emit_shots(sh, dict(name='dolly_in', loc=C['dolly_in'][0], target=C['dolly_in'][1]), 12)
ok('emit: 12 שוטים בשמות K1_mv00..11, עם loc/target/lens', len(em) == 12 and em[0]['name'] == 'K1_mv00' and em[11]['name'] == 'K1_mv11' and all(e['lens'] == 24 for e in em))
ok('emit: הצהרות השוט מועתקות (hide, expect_figures, note), depth מוסר', em[5]['hide'] == ['x'] and em[5]['expect_figures'] == 0 and em[5]['note'] == 'הערה' and 'depth' not in em[5])
ok('emit: השוט המקורי לא שונה', sh['loc'] == list(LOC) and sh.get('depth') is True)
ok('emit: הפריים הראשון = מצלמת השוט', em[0]['loc'] == list(LOC) and em[-1]['loc'] == C['dolly_in'][0])
ok('מרכז הנושא', P.subject_center(sh) == (0.5, 0.55) and P.subject_center(dict(subject_box=dict(box=[0, 0, 1, 1]))) == (0.5, 0.5) and P.subject_center({}) is None)

# --- שורת הפקודה
def run(*args):
    return subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(ROOT, 'tools', 'shot_parallax.py')] + list(args), capture_output=True, text=True, encoding='utf-8')
p = run('--help')
ok('CLI: --help', p.returncode == 0 and 'T-1580' in p.stdout and 'שקופית' in p.stdout)
ok('CLI: בלי --shots ← קוד 2', run().returncode == 2)
ok('CLI: קובץ שוטים חסר ← קוד 2', run('--shots', os.path.join(ROOT, 'no_such.json')).returncode == 2)

# --- סצנה זעירה ב-Blender (בזיכרון)
try: import bpy
except ImportError: bpy = None
if bpy is None:
    print('SKIP  בדיקות הסצנה (אין bpy)')
else:
    def build(pillars):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
        def box(name, size, loc):
            sx, sy, sz = (x / 2.0 for x in size)
            vs = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (0, 2 * sz)]
            me = bpy.data.meshes.new(name); me.from_pydata(vs, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.update()
            o = bpy.data.objects.new(name, me); o.location = loc; sc.collection.objects.link(o)
        box('kotel', (1, 200, 100), (60, 0, -30))                       # קיר רחוק שממלא את הפריים
        if pillars:
            for i, y in enumerate((-6, -2, 2, 6)): box('amud_%d' % i, (1, 1, 12), (12, y, -4))     # עמודים קרובים
        bpy.context.view_layer.update(); return sc
    shb = dict(name='S', loc=[0, 0, 2], target=[60, 0, 2], lens=24)
    rep = P.moves_for_shot(bpy, build(False), shb, move=2.0)
    ok('Blender: קיר שטוח בלבד – כל התנועות "שקופית"', all(m['verdict'] == 'שקופית' for m in rep['moves']), [(m['name'], m['parallax_pct']) for m in rep['moves']])
    rep = P.moves_for_shot(bpy, build(True), shb, move=2.0)
    by = {m['name']: m for m in rep['moves']}
    ok('Blender: עמודים קרובים לפני קיר רחוק – הטראק "חי"', by['truck_right']['verdict'] == 'חי', by['truck_right'])
    ok('Blender: התנועה הטובה ביותר אינה פסולה, והיא בעלת החיוּת הגבוהה מבין הכשרות',
       rep['best'] and by[rep['best']]['parallax_pct'] == max(m['parallax_pct'] for m in rep['moves'] if not m['reject']))
    ok('Blender: עומק חציוני וטווח עומק נרשמו', rep['median_depth'] > 10 and rep['depth_p10_p90'][0] < 15 < rep['depth_p10_p90'][1], rep['depth_p10_p90'])
    rep = P.moves_for_shot(bpy, build(True), dict(shb, loc=[12, 0, 2]), move=3.0)      # המצלמה בין שני עמודים: טראק של 3 אמות נכנס בעמוד
    by = {m['name']: m for m in rep['moves']}
    ok('Blender: טראק שנכנס בעמוד ← נפסל (מסלול חסום או מרווח קטן)', bool(by['truck_right']['reject']), by['truck_right'])
    ok('Blender: דולי פנימה בין העמודים ← כשר', not by['dolly_in']['reject'], by['dolly_in'])
    ok('Blender: שוט פנורמה ← מדולג', P.moves_for_shot(bpy, build(False), dict(shb, pano=True)).get('skipped') == 'pano')

print('\n%d בדיקות נכשלו' % len(fails) if fails else '\nכל הבדיקות עברו')
sys.exit(1 if fails else 0)
