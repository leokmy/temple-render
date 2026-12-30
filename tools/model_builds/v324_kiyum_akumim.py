# v324 – סבב הענן 30.12.2026 08:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v324_kiyum_akumim.py work/model.blend [--test] [--out X.blend] [--amp 0.045]
#
# ממצא 144 (המשך – העקמומיות): עצי מערכת הקיום ישרים לגמרי לאורכם, כמו מוטות מחרטה. עץ אמיתי מעוקם מעט.
#   התיקון: מגביל Geometry Nodes (v324_bow) לפני ה-Subdivision מזיז כל קודקוד לפי מאפיין v324_bow:
#   קשת אופקית בניצב לציר העץ, 0 בקצוות, ושיא (0.030–0.045 אמה, כ-2% מן האורך) קרוב לאמצע (מוסט לכל עץ).
#   למה אופקית: שתי השכבות מוצלבות (תחתונה לאורך x, עליונה לאורך y), והמגע ביניהן אנכי; הזזה אופקית
#   מחליקה את נקודת המגע לאורך העץ שמתחת או מעל, והמגע נשאר. הכיוון: עצי השוליים – פנימה (תיבת המערכת
#   לא גדלה); העצים האמצעיים – לצד שבו הרווח לשכן גדול. הרווח הקטן בשכבה 0.15 אמה, ושתי קשתות זו מול זו 0.09.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד; ב,ה; ב,ט; משנה יומא ד,ו; בבלי יומא מה,א.
#   עצי המערכה – משנה תמיד ב,ג (פסולי עצים מתולעים; עצים כמות שהם). צורת הגזר – הנחת מודל חזותית.
import bpy, sys, math
import numpy as np
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v324test.blend' if test else f)
AMP = float(args[args.index('--amp') + 1]) if '--amp' in args else 0.045
assert 0.0 < AMP <= 0.06
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v324' and not test: print('already v324'); sys.exit(0)
assert sc.get('model_version') == 'v323', sc.get('model_version')
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data; mw = ob.matrix_world
assert [m.type for m in ob.modifiers] == ['SUBSURF', 'DISPLACE'], [m.name for m in ob.modifiers]
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
lid = [round(d.value, 4) for d in me.attributes['log_var'].data]
ids = sorted(set(lid)); assert len(ids) == 6, ids
mi = mw.inverted_safe().to_3x3()

# ציר, מרכז ורדיוס לכל עץ (בעולם)
info = {}
for k in ids:
    idx = [i for i in range(len(lid)) if lid[i] == k]
    A = np.array([tuple(mw @ me.vertices[i].co) for i in idx]); c = A.mean(0)
    ax = np.linalg.svd(A - c)[2][0]
    if abs(ax[0]) > abs(ax[1]): ax = ax * np.sign(ax[0])
    else: ax = ax * np.sign(ax[1])
    pr = (A - c) @ ax
    info[k] = dict(idx=idx, A=A, c=c, ax=ax, pr=pr, along_x=abs(ax[0]) > abs(ax[1]))
# כיוון הקשת לכל עץ: הניצב האופקי, לצד שבו הרווח לשכן באותה שכבה גדול יותר (בשוליים – פנימה)
amps = [1.0, 0.72, 0.86, 0.67, 0.93, 0.79]; peaks = [0.46, 0.55, 0.42, 0.58, 0.5, 0.44]
bow = [Vector((0, 0, 0))] * len(me.vertices)
for j, k in enumerate(ids):
    I = info[k]; perp = np.array([-I['ax'][1], I['ax'][0], 0.0]); perp /= np.linalg.norm(perp)
    same = [info[o]['c'] for o in ids if o != k and info[o]['along_x'] == I['along_x']]
    off = [float((s - I['c']) @ perp) for s in same]
    pos = [o for o in off if o > 0]; neg = [-o for o in off if o < 0]
    gp = min(pos) if pos else 99.0; gn = min(neg) if neg else 99.0
    sgn = 1.0 if (gp >= gn if (pos and neg) else bool(pos)) else -1.0
    a = AMP * amps[j]; p = peaks[j]
    lo, hi = I['pr'].min(), I['pr'].max()
    for n, i in enumerate(I['idx']):
        t = (I['pr'][n] - lo) / (hi - lo)
        u = t / p * 0.5 if t <= p else 0.5 + (t - p) / (1 - p) * 0.5   # שיא ב-p
        w = math.sin(math.pi * u)
        bow[i] = mi @ Vector(tuple(perp * sgn * a * w))
    print('log', k, 'along_x' if I['along_x'] else 'along_y', 'sign', sgn, 'amp', round(a, 4), 'peak', p)

at = me.attributes.get('v324_bow') or me.attributes.new('v324_bow', 'FLOAT_VECTOR', 'POINT')
for i, b in enumerate(bow): at.data[i].vector = b

ng = D.node_groups.new('v324_bow', 'GeometryNodeTree')
ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
N = ng.nodes; Lk = ng.links
gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT_VECTOR'; na.inputs['Name'].default_value = 'v324_bow'
sp = N.new('GeometryNodeSetPosition')
Lk.new(gi.outputs[0], sp.inputs['Geometry']); Lk.new(na.outputs['Attribute'], sp.inputs['Offset']); Lk.new(sp.outputs[0], go.inputs[0])
gm = ob.modifiers.new('v324_bow', 'NODES'); gm.node_group = ng
ob.modifiers.move(len(ob.modifiers) - 1, 0)
assert [m.name for m in ob.modifiers][0] == 'v324_bow'

# בדיקות: קודקודים לא זזו; ההזזה האופקית בלבד ועד AMP; תיבת המערכת לא גדלה (±0.002); רווח בשכבה > 0.05
dg = bpy.context.evaluated_depsgraph_get()
def ev(on):
    gm.show_viewport = gm.show_render = on
    for m in ob.modifiers[1:]: m.show_viewport = False
    dg.update(); e = ob.evaluated_get(dg); m = e.to_mesh(); P = [mw @ v.co for v in m.vertices]; e.to_mesh_clear(); return P
P0 = ev(False); P1 = ev(True)
for m in ob.modifiers: m.show_viewport = True
gm.show_render = True
d = [(P1[i] - P0[i]) for i in range(len(P0))]
assert max(abs(v.z) for v in d) < 1e-5 and max(v.length for v in d) <= AMP + 1e-5 and max(v.length for v in d) > AMP * 0.9
B0 = np.array([tuple(p) for p in P0]); B1 = np.array([tuple(p) for p in P1])
assert (B1.min(0) >= B0.min(0) - 0.002).all() and (B1.max(0) <= B0.max(0) + 0.002).all(), (B0.min(0), B1.min(0), B0.max(0), B1.max(0))
from mathutils.bvhtree import BVHTree
gap = 9.0
for k in ids:
    for o in ids:
        if o <= k or info[o]['along_x'] != info[k]['along_x']: continue
        t = BVHTree.FromPolygons([P1[i] for i in range(len(P1))], [tuple(p.vertices) for p in me.polygons if lid[p.vertices[0]] == o])
        for i in info[k]['idx']:
            h = t.find_nearest(P1[i])
            if h[0] is not None: gap = min(gap, h[3])
print('min same-layer gap after bow', round(gap, 3))
assert gap > 0.05, gap
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v324'] = f'עצי הקיום מעוקמים מעט לאורכם (קשת אופקית עד {AMP} אמה, ממצא 144 המשך); מראה בלבד'
if not test: sc['model_version'] = 'v324'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v324 OK ->', outp)
