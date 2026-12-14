#!/usr/bin/env python3
# test_shot_figures.py – בדיקות ל-shot_figures.py (T-1521, הממציא, תחנה 14). החלק הטהור (הטלה, תיבות, objmap) – בלי bpy;
# אם bpy מותקן – גם סצנה זעירה שנבנית בזיכרון (לא המודל, ושום קובץ אינו נשמר): דמות גלויה, דמות מאחורי קיר, דמות מוסתרת בשוט.
# שימוש: python -I tools/test_shot_figures.py   (קוד 1 אם בדיקה נכשלה)
import os, sys, json, math, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import shot_figures as F

fails = []


def ok(name, cond, info=''):
    print('%s  %s%s' % ('PASS' if cond else 'FAIL', name, ('  ' + str(info)) if info and not cond else ''))
    if not cond: fails.append(name)


def near(a, b, t=1e-6): return abs(a - b) <= t


# --- מצלמה והטלה
cam = F.cam_from_look((0, 0, 0), (10, 0, 0), 18, 960, 540)       # מביטה מזרחה (+X); עדשה 18 ← חצי רוחב 1.0
ok('מצלמה: חצי רוחב 36/2/18 = 1, חצי גובה 9/16', near(cam['hw'], 1.0) and near(cam['hh'], 0.5625))
ok('מצלמה: למעלה = +Z', near(cam['up'][2], 1.0) and near(cam['fwd'][0], 1.0))
ok('מצלמה: ימין = ‎-Y כשמביטים אל +X', near(cam['right'][1], -1.0), cam['right'])
u, v, z = F.project(cam, (10, 0, 0))
ok('הטלה: נקודת המטרה במרכז הפריים', near(u, 0.5) and near(v, 0.5) and near(z, 10))
ok('הטלה: נקודה מימין (‎-Y) ← u > 0.5', F.project(cam, (10, -5, 0))[0] > 0.5)
ok('הטלה: נקודה גבוהה ← v < 0.5', F.project(cam, (10, 0, 3))[1] < 0.5)
ok('הטלה: קצה שדה הראייה ← u = 1', near(F.project(cam, (10, -10, 0))[0], 1.0))
ok('הטלה: מאחורי המצלמה ← None', F.project(cam, (-5, 0, 0)) is None)
d = F.ray_dir(cam, 0.8, 0.3); q = F.project(cam, tuple(20 * x for x in d))
ok('ray_dir הפוך ל-project', near(q[0], 0.8, 1e-9) and near(q[1], 0.3, 1e-9))
camd = F.cam_from_look((0, 0, 10), (0, 0, 0), 35)
ok('מצלמה אנכית (מבט מטה) – בסיס אורתונורמלי', near(sum(a * b for a, b in zip(camd['right'], camd['up'])), 0) and near(camd['fwd'][2], -1))
try:
    import bpy as _bpy_first      # mathutils נטען עם bpy
    from mathutils import Vector
    for loc, tgt in (((-36, 45, 19.6), (-108, 45, 46)), ((-141, 45, 58), (-129, 45, 36)), ((3, -7, 2), (-4, 5, 9))):
        c = F.cam_from_look(loc, tgt, 20); qt = (Vector(tgt) - Vector(loc)).normalized().to_track_quat('-Z', 'Y')
        r, up = qt @ Vector((1, 0, 0)), qt @ Vector((0, 1, 0))
        ok('מצלמה: זהה ל-to_track_quat של Blender %s' % (loc,), all(near(a, b, 1e-5) for a, b in zip(c['right'] + c['up'], tuple(r) + tuple(up))))
except ImportError:
    print('SKIP  השוואה ל-mathutils (אין bpy)')

# --- רשומת דמות
def body(x, y, z0=0.0, h=3.5, w=0.8):
    return [(x, y + dy, z0 + h * k / 6.0) for k in range(7) for dy in (-w / 2, 0, w / 2)]
r = F.figure_record(cam, body(20, 0, -1.75))
ok('דמות במרכז: בפריים כולה, נראית, לא חתוכה', r['seen'] and not r['cut'] and r['in_frame'] == 1.0 and near(r['h_frac'], 3.5 / 20 / (2 * 0.5625), 1e-3), r)
ok('דמות במרכז: התיבה סביב מרכז הפריים', r['box'][0] < 0.5 < r['box'][2] and r['box'][1] < 0.5 < r['box'][3])
r = F.figure_record(cam, body(20, 0, -1.75), [False] * 21)
ok('דמות מוסתרת כולה ← אינה נראית', not r['seen'] and r['visible'] == 0.0)
r = F.figure_record(cam, body(20, 0, -1.75), [i < 3 for i in range(21)])
ok('דמות ש-3 מ-21 נקודותיה גלויות (14%) ← נראית (סף 12%)', r['seen'] and near(r['seen_frac'], 0.143, 1e-3))
r = F.figure_record(cam, body(20, 0, -12.0))
ok('דמות חתוכה בשפה התחתונה ← cut, התיבה נקטמת ל-1', r['cut'] and r['box'][3] == 1.0 and 0 < r['in_frame'] < 1, r)
r = F.figure_record(cam, body(20, 60, 0))
ok('דמות מחוץ לפריים ← אינה נראית, בלי תיבה', not r['seen'] and r['box'] is None)
r = F.figure_record(cam, body(-20, 0, 0))
ok('דמות מאחורי המצלמה ← אינה נראית', not r['seen'] and r['box'] is None)
r = F.figure_record(cam, body(400, 0, -1.75))
ok('דמות רחוקה מאוד (פחות מ-1.5% מגובה הפריים) ← אינה נספרת כנראית', not r['seen'] and r['h_frac'] < F.MIN_H)

# --- סוג, סיכום, objmap
ok('סוג: kohen_omed / levi_kinor / yisrael_A / goref / birkat', [F.fig_kind(c) for c in ('kohen_omed', 'levi_kinor', 'yisrael_A', 'goref_pesachter_v72', 'kohen_birkat_tmp_kohen_B')]
   == ['kohen', 'levi', 'yisrael', 'kohen', 'kohen'])
ok('סוג: אוסף כלים אינו דמות', F.fig_kind('heichal_vessels_v25') is None and F.fig_kind('') is None)
s = F.summarize([dict(kind='kohen', seen=True, cut=True), dict(kind='levi', seen=True), dict(kind='levi', seen=False)])
ok('סיכום', s == dict(figures_in_scene=3, seen=2, seen_by_kind={'kohen': 1, 'levi': 1}, cut_seen=1), s)
om = dict(w=4, h=2, names=['kotel', 'gefen'], idx=['0 0 1 1', '0 0 -1 1'])
ok('objmap: רבע ימני עליון ← gefen 100%', F.names_in_box(om, [0.5, 0.0, 1.0, 0.5]) == [['gefen', 1.0]])
ok('objmap: חצי ימני ← gefen 75%, שמיים 25%', F.names_in_box(om, [0.5, 0.0, 1.0, 1.0]) == [['gefen', 0.75], ['(שמיים)', 0.25]])
ok('objmap: תיבה קטנה ממשבצת ← המשבצת שבמרכזה', F.names_in_box(om, [0.05, 0.05, 0.1, 0.1]) == [['kotel', 1.0]])
ok('objmap: בלי מפה ← []', F.names_in_box(None, [0, 0, 1, 1]) == [])

# --- שורת הפקודה
def run(*args):
    return subprocess.run([sys.executable, '-X', 'utf8', '-I', os.path.join(ROOT, 'tools', 'shot_figures.py')] + list(args), capture_output=True, text=True, encoding='utf-8')
p = run('--help')
ok('CLI: --help', p.returncode == 0 and 'shot_figures' in p.stdout and 'T-1521' in p.stdout)
ok('CLI: בלי --shots ← קוד 2', run().returncode == 2)
ok('CLI: קובץ שוטים חסר ← קוד 2', run('--shots', os.path.join(ROOT, 'no_such.json')).returncode == 2)

# --- סצנה זעירה ב-Blender (בזיכרון בלבד)
try: import bpy
except ImportError: bpy = None
if bpy is None:
    print('SKIP  בדיקות הסצנה (אין bpy)')
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    def box_mesh(name, size, loc, coll=None):
        sx, sy, sz = (x / 2.0 for x in size)
        vs = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (0, 2 * sz)]
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
        o = bpy.data.objects.new(name, me); o.location = loc
        (coll or sc.collection).objects.link(o); return o
    proto = bpy.data.collections.new('kohen_omed')             # אב-טיפוס: גוף 0.8×0.5×3.5 אמות (גובה הדמות – החלטת מיכאל)
    box_mesh('body_kohen_omed', (0.5, 0.8, 3.5), (0, 0, 0), proto)
    def inst(name, loc):
        e = bpy.data.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = proto; e.location = loc
        sc.collection.objects.link(e); return e
    inst('kohen_galuy', (20, 0, 0)); inst('kohen_meachorei_kir', (30, -8, 0)); inst('kohen_mustar', (20, 5, 0))
    box_mesh('kir_bdika', (0.5, 6, 8), (26, -8, 0)); box_mesh('ritzpa_bdika', (200, 200, 0.2), (0, 0, -0.2))
    vessels = bpy.data.collections.new('heichal_vessels'); box_mesh('kli', (1, 1, 1), (0, 0, 0), vessels)
    e = bpy.data.objects.new('kli_inst', None); e.instance_type = 'COLLECTION'; e.instance_collection = vessels; e.location = (20, -4, 0)
    sc.collection.objects.link(e)
    bpy.context.view_layer.update()
    sh = dict(name='T1', loc=[0, 0, 1.75], target=[20, 0, 1.75], lens=18, hide=['kohen_mustar'])
    rep = F.figures_for_shot(bpy, sc, sh)
    by = {f['name']: f for f in rep['figures']}
    ok('Blender: כלי (אוסף שאינו דמות) אינו נמנה; המוסתר בשוט אינו נמנה', set(by) == {'kohen_galuy', 'kohen_meachorei_kir'}, list(by))
    g = by['kohen_galuy']
    ok('Blender: דמות גלויה ← נראית, התיבה במרכז, גובה 3.5/20 מן השדה', g['seen'] and g['box'][0] < 0.5 < g['box'][2] and near(g['h_frac'], 3.5 / 20 / 1.125, 0.01), g)
    ok('Blender: דמות מאחורי קיר ← בפריים אך אינה נראית', by['kohen_meachorei_kir']['in_frame'] == 1.0 and not by['kohen_meachorei_kir']['seen'], by['kohen_meachorei_kir'])
    ok('Blender: סיכום – 2 במצב השוט, 1 נראית', rep['summary']['figures_in_scene'] == 2 and rep['summary']['seen'] == 1, rep['summary'])
    ok('Blender: ההסתרה של השוט הוחזרה', not bpy.data.objects['kohen_mustar'].hide_render)
    rep2 = F.figures_for_shot(bpy, sc, dict(sh, hide=[]))
    ok('Blender: בלי hide – שלוש דמויות, שתיים נראות', rep2['summary']['figures_in_scene'] == 3 and rep2['summary']['seen'] == 2, rep2['summary'])
    nm = F.names_in_box(rep['objmap'], g['box'])
    ok('Blender: objmap – בתיבת הדמות נפגע גוף הדמות', nm and nm[0][0] == 'body_kohen_omed', nm)
    kb = by['kohen_meachorei_kir']['box']
    ok('Blender: objmap – בתיבת הדמות המוסתרת נפגע הקיר', F.names_in_box(rep['objmap'], kb)[0][0] == 'kir_bdika')
    idn = F.identify(bpy, sc, sh, [g['box']])
    ok('Blender: identify ← גוף הדמות', idn[0]['hits'][0][0] == 'body_kohen_omed', idn)
    rep3 = F.figures_for_shot(bpy, sc, dict(name='T3', loc=[0, 0, 1.75], target=[20, 0, 1.75], lens=18,
                                             figures=[dict(coll='kohen_omed', loc=[15, 3, 0])]))
    ok('Blender: דמות זמנית של השוט (figures) נמנית ונראית', any(f['name'].startswith('tmpfig_') and f['seen'] for f in rep3['figures']), [f['name'] for f in rep3['figures']])
    ok('Blender: הדמות הזמנית הוסרה אחרי השוט', not any(o.name.startswith('tmpfig_') for o in bpy.data.objects))
    ok('Blender: שוט פנורמה ← מדולג', F.figures_for_shot(bpy, sc, dict(name='P', pano=True, loc=[0, 0, 0], target=[1, 0, 0])).get('skipped') == 'pano')
    rep4 = F.figures_for_shot(bpy, sc, dict(name='T4', loc=[0, 0, 1.75], target=[20, 0, 1.75], lens=18, cut=dict(z=1.0, prefix=['kir_bdika'])))
    ok('Blender: חתך (cut) מוריד את הקיר ← הדמות שמאחוריו נראית', {f['name']: f for f in rep4['figures']}['kohen_meachorei_kir']['seen'])
    ok('Blender: רשת הקיר הוחזרה אחרי החתך', max(v.co.z for v in bpy.data.objects['kir_bdika'].data.vertices) > 7.9)

print('\n%d בדיקות נכשלו' % len(fails) if fails else '\nכל הבדיקות עברו')
sys.exit(1 if fails else 0)
