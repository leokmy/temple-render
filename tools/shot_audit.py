# shot_audit.py – T-171: בקרת שוטים אוטומטית במודל, לפני רינדור (הממציא, 8.12.2026).
# בודק כל שוט ברשימת שוטים (shots/*.json, אותו פורמט כמו tools/render_frames.py) בקרני ray_cast במודל עצמו –
# בלי רינדור – לפי "רשימת בקרת איכות לטריילר" של GPT (T-171). סעיפים שנבדקים אוטומטית:
#   10  גבולות הקדושה: המצלמה אינה בקודש הקדשים (גם במהלך כל השוט, לשוטי סמן – sweep); מצלמה בהיכל = INFO.
#   13  המצלמה אינה בתוך גוף מוצק ואינה צמודה לקיר (clearance); אין חדירת עצם בעצם בטווח הראייה
#       (עומק חדירה נמדד: נקודות דגימה על פני עצם A שנמצאות בתוך גוף B, לפי זוגיות חציות קרן ב-3 כיוונים).
#   9   אין כהן/לוי בתוך האולם או ההיכל; אין דמות בקודש הקדשים; פנים: אזהרה אם ראש דמות תופס יותר מ-7% מגובה הפריים
#       (החלטת מיכאל: בלי פנים מזוהות); אין חומר "דם".
#   1–2,4 מידות ומיקום של הכלים והמזבח שבטווח הראייה – כל מספר נקרא מ-data/measures.json לפי המזהה (Mxxx).
#   12  חומרים: כלי זהב בזהב, מזבח וכבש בסיד, נחושת ניקנור, וכו'; מרקם חסר (ורוד ברינדור) = BAD; חומרי previs = WARN.
# סעיפים 3,5–8,11,14,15 – ידניים (מסומנים MANUAL בדוח).
# שימוש:
#   python3 -I tools/shot_audit.py --blend work/model.blend --shots shots/trailer_v15.json[,shots/x.json] --out work/audit \
#          [--grid 128x72] [--sweep 24] [--w 1280 --h 720]
# פלט לכל רשימה: <out>/<שם>/report.json, report.html, sheet.png (מפת עצמים בצבעים מזויפים לכל שוט, עם סימון BAD).
# קוד יציאה 1 אם יש BAD כלשהו. המודל נפתח לקריאה בלבד – אין save בשום מקום (דגלי הנראות משתנים בזיכרון בלבד).
import bpy, sys, os, json, math, time, re, html
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def arg(k, d=None): return a[a.index(k) + 1] if k in a else d
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLEND = arg('--blend', os.path.join(ROOT, 'work/model.blend')); SHOTS = arg('--shots'); OUT = arg('--out', os.path.join(ROOT, 'work/audit'))
GW, GH = [int(x) for x in arg('--grid', '128x72').split('x')]; SWEEP = int(arg('--sweep', 24))
RW, RH = int(arg('--w', 1280)), int(arg('--h', 720))
T0 = time.time()
CAT = {m['id']: m for m in json.load(open(os.path.join(ROOT, 'data', 'measures.json'), encoding='utf-8'))}
def mv(i): return float(CAT[i]['value_amot'])
def msrc(i):
    m = CAT[i]; s = m.get('source') or ''
    if m.get('rambam') and m['rambam'] not in s: s += '; רמב"ם ' + m['rambam']
    return '%s (%s)' % (s, i)
VERSION = open(os.path.join(ROOT, 'models', 'VERSION')).read().strip() if os.path.exists(os.path.join(ROOT, 'models', 'VERSION')) else '?'

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND))
sc = bpy.context.scene; D = bpy.data
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RW, RH, 100
# נראות כמו ברינדור: ray_cast של הסצנה משתמש בנראות ה-viewport – מעתיקים אליה את דגלי hide_render (בזיכרון בלבד)
for c in D.collections: c.hide_viewport = c.hide_render
for o in D.objects: o.hide_viewport = o.hide_render
vl = bpy.context.view_layer
def lc_walk(lc):
    yield lc
    for c in lc.children: yield from lc_walk(c)
for lc in lc_walk(vl.layer_collection):
    if lc.collection.hide_render: lc.hide_viewport = True
vl.update()
dg = bpy.context.evaluated_depsgraph_get()

# ---------- דמויות (מופעי אוסף: כהנים ולויים) ----------
FIG = {o.name: o for o in D.objects if o.type == 'EMPTY' and o.instance_collection and not o.hide_render}
def fig_kind(n): return 'levi' if n.startswith('levi') else 'kohen'
inst_index = {}   # שם אובייקט פנימי -> [(תרגום עולמי, שם הדמות)]
FIGALL = {}      # שם הדמות -> פינות bbox של כל חלקי הדמות (בלי כלים ביד) – לגובה
FIGPTS = {}      # שם הדמות -> נקודות עולם של הגוף והבגדים (לבדיקת חדירה)
for ins in dg.object_instances:
    if ins.is_instance and ins.parent and ins.parent.name in FIG and ins.object.type == 'MESH':
        inst_index.setdefault(ins.object.name, []).append((ins.matrix_world.translation.copy(), ins.parent.name))
        on = ins.object.name
        if not on.startswith(('t164_', 't166_', 'log', 'avuka_')):
            FIGALL.setdefault(ins.parent.name, []).extend(ins.matrix_world @ Vector(c) for c in ins.object.bound_box)
        if on.startswith(('body_', 'ketonet_skirt')):
            me = ins.object.data; M = ins.matrix_world.copy(); step = max(1, len(me.vertices) // 400)
            FIGPTS.setdefault(ins.parent.name, []).extend(M @ me.vertices[i].co for i in range(0, len(me.vertices), step))
SCENE_NAMES = {o.name for o in sc.objects}
def owner_of(obj, matrix):
    """לשם אובייקט ומטריצה שהחזיר ray_cast – שם הדמות (אם זה מופע) או שם האובייקט."""
    L = inst_index.get(obj.name)
    if L and obj.name not in SCENE_NAMES:
        t = matrix.translation; return min(L, key=lambda e: (e[0] - t).length)[1]
    return obj.name

# ---------- עזרי bbox ----------
def bb(name):
    o = D.objects.get(name)
    if o is None: return None
    v = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]
def ctr(b): return [(b[0][i] + b[1][i]) / 2 for i in range(3)]
def find(prefix):
    for o in D.objects:
        if o.name.startswith(prefix) and not o.hide_render and o.visible_get() and o.type == 'MESH': return o.name
    return None

# ---------- בדיקות מידה ומיקום גלובליות (סעיפים 1, 2, 4) – כל ערך מ-measures.json ----------
GLOBAL = []
def G(item, label, objs, ok, val, want, src, sev='BAD'):
    GLOBAL.append(dict(item=item, label=label, objects=[o for o in objs if o], status='OK' if ok else sev,
                       value=(round(val, 3) if isinstance(val, float) else val), want=(round(want, 3) if isinstance(want, float) else want), source=src))
def near(v, w, t=0.06): return abs(v - w) <= t
HE = find('heichal__m_ffffff'); hb = bb(HE)          # רצפת ההיכל+דביר: x -192..-131, y 35..55
HX0, HX1, HY0, HY1 = hb[0][0], hb[1][0], hb[0][1], hb[1][1]; HZ = mv('M042')   # רצפת ההיכל 22 (לא bbox – לרצפה עובי 0.03)
PI = bb('parochet_inner'); PO = bb('parochet_outer')
DVIR = (HX0, PI[0][0], HY0, HY1, HZ, HZ + mv('M125'))               # קודש הקדשים: מערבית לפרוכת הפנימית
HEICHAL = (PO[1][0], HX1, HY0, HY1, HZ, HZ + mv('M055'))
ULAM = (HX1, bb(find('ulam__m_ffffff'))[1][0], bb(find('ulam__m_ffffff'))[0][1], bb(find('ulam__m_ffffff'))[1][1], HZ, HZ + mv('M048'))
def inbox(p, B, pad=0.0): return B[0] - pad <= p[0] <= B[1] + pad and B[2] - pad <= p[1] <= B[3] + pad and B[4] - pad <= p[2] <= B[5] + pad
G('2', 'אורך ההיכל + אמה טרקסין + דביר', [HE], near(HX1 - HX0, mv('M056')), HX1 - HX0, mv('M056'), msrc('M056'))
G('2', 'פרוכת חיצונה בסוף 40 האמות', ['parochet_outer'], near(PO[0][0], mv('M057')), PO[0][0], mv('M057'), msrc('M057'))
G('2', 'אמה טרקסין בין הפרוכות', ['parochet_outer', 'parochet_inner'], near(PO[0][0] - PI[1][0], mv('M058')), PO[0][0] - PI[1][0], mv('M058'), msrc('M058'))
for nm, mid, f in [('menorah__m_e0a82a', 'M065', lambda c: c[1] - HY0), ('shulchan__m_e0a82a', 'M066', lambda c: HY1 - c[1])]:
    o = find(nm); c = ctr(bb(o)); G('2', CAT[mid]['component'], [o], near(f(c), mv(mid), 0.1), f(c), mv(mid), msrc(mid))
for nm in ['menorah__m_e0a82a', 'shulchan__m_e0a82a', 'mzahav__m_e0a82a']:
    o = find(nm); c = ctr(bb(o)); half = (PO[0][0] + HX1) / 2
    G('2', 'כלי בחצי המערבי של ההיכל: ' + nm.split('__')[0], [o], c[0] < half, c[0], '< %.1f' % half, msrc('M067'))
    lim = HX1 - mv('M100'); G('2', 'כלי משליש ההיכל ולפנים: ' + nm.split('__')[0], [o], c[0] <= lim, c[0], '<= %.2f' % lim, msrc('M100'))
o = find('menorah__m_e0a82a'); b = bb(o)
G('5', 'נרות המנורה בכיוון צפון-דרום', [o], (b[1][1] - b[0][1]) > (b[1][0] - b[0][0]), round(b[1][1] - b[0][1], 2), '> %.2f' % (b[1][0] - b[0][0]), msrc('M068'))
o = find('shulchan__m_e0a82a'); b = bb(o)
G('6', 'שולחן – אורך מזרח-מערב', [o], near(b[1][0] - b[0][0], mv('M093'), 0.05), b[1][0] - b[0][0], mv('M093'), msrc('M093'))
G('6', 'שולחן – רוחב', [o], near(b[1][1] - b[0][1], mv('M094'), 0.05), b[1][1] - b[0][1], mv('M094'), msrc('M094'))
G('6', 'שולחן – גובה', [o], near(b[1][2] - b[0][2], mv('M095'), 0.05), b[1][2] - b[0][2], mv('M095'), msrc('M095'))
o = find('mzahav__m_e0a82a'); b = bb(o)
G('7', 'מזבח הזהב – גובה כולל קרנות', [o], near(b[1][2] - b[0][2], mv('M127'), 0.05), b[1][2] - b[0][2], mv('M127'), msrc('M127'))
ev = find('even__m_8a7c68'); b = bb(ev)
G('10', 'אבן השתייה בקודש הקדשים', [ev], DVIR[0] <= ctr(b)[0] <= DVIR[1], ctr(b)[0], 'בין %.1f ל-%.1f' % (DVIR[0], DVIR[1]), msrc('M114'))
G('1', 'אבן השתייה – גובה מעל הרצפה', [ev], near(b[1][2] - HZ, mv('M114'), 0.03), b[1][2] - HZ, mv('M114'), msrc('M114'))
Y = bb(find('yesod__m_ffffff')); MZ = bb(find('mizbeach__m_ffffff')); KV = bb(find('kevesh__m_ffffff')); AYc = ctr(Y)[1]; AXc = ctr(Y)[0]
ALT = [find('yesod__m_ffffff'), find('mizbeach__m_ffffff')]
G('4', 'מזבח – בסיס 32×32', ALT, near(Y[1][0] - Y[0][0], mv('M021')) and near(Y[1][1] - Y[0][1], mv('M021')), Y[1][0] - Y[0][0], mv('M021'), msrc('M021'))
KR = bb(find('kranot__m_ffffff'))
G('4', 'מזבח – עד ראש הקרנות 58 טפחים ("עשר אמות" שמקצתן בנות 5)', ALT + [find('kranot__m_ffffff')], near(KR[1][2] - Y[0][2], 58 / 6, 0.05), KR[1][2] - Y[0][2], 58 / 6, msrc('M030'))
G('4', 'מזבח – עד מקום המערכה תשע אמות פחות טפח', ALT, near(MZ[1][2] - Y[0][2], mv('M036'), 0.05), MZ[1][2] - Y[0][2], mv('M036'), msrc('M036'))
G('4', 'מזבח עומד על רצפת עזרת כהנים', ALT, near(Y[0][2], mv('M020')), Y[0][2], mv('M020'), msrc('M020'))
kv = find('kevesh__m_ffffff')
G('4', 'כבש – רוחב', [kv], near(KV[1][0] - KV[0][0], mv('M033')), KV[1][0] - KV[0][0], mv('M033'), msrc('M033'))
G('4', 'כבש – במרכז צד הדרום של המזבח', [kv], near(ctr(KV)[0], AXc, 0.05), ctr(KV)[0], AXc, 'מידות ג,ג; רמב"ם בית הבחירה ב,יג')
G('4', 'כבש – אוכל בארץ 30', [kv], near(Y[0][1] - KV[0][1], mv('M035')), Y[0][1] - KV[0][1], mv('M035'), msrc('M035'))
G('4', 'כבש – גובה תשע אמות פחות שתות', [kv], near(KV[1][2] - KV[0][2], mv('M036')), KV[1][2] - KV[0][2], mv('M036'), msrc('M036'))
o = D.objects[kv]; ups = [p for p in o.data.polygons if (o.matrix_world.to_3x3() @ p.normal).z > 0.2]
nset = {tuple(round(x, 3) for x in (o.matrix_world.to_3x3() @ p.normal).normalized()) for p in ups}
G('4', 'כבש משופע בלי מדרגות (פני העלייה – מישור אחד)', [kv], len(nset) == 1 and all(abs(n[2]) < 0.999 for n in nset), len(nset), 1, 'מידות ג,ג; שמות כ,כג ("ולא תעלה במעלות")')
for nm in ['mizbeach__m_ffffff', 'yesod__m_ffffff', 'kevesh__m_ffffff', 'kranot__m_ffffff']:
    on = find(nm); ms = [m.name for m in D.objects[on].data.materials if m]
    G('4', 'סיד לבן, לא אבן גזית: ' + nm.split('__')[0], [on], all(m == 'altar_lime_plaster' for m in ms), ','.join(ms), 'altar_lime_plaster', msrc('M032'))
sk = find('sikra__m_b3141c'); b = bb(sk)
G('4', 'חוט הסיקרא – גובה מרכז החוט', [sk], near((b[0][2] + b[1][2]) / 2 - Y[0][2], mv('M129'), 0.1), (b[0][2] + b[1][2]) / 2 - Y[0][2], mv('M129'), msrc('M129'))
ki = find('kiyor__m_9c7a3c'); b = bb(ki); ul_e = ULAM[1]; ce = ctr(b)
G('2', 'כיור בין האולם ולמזבח', [ki], ul_e < ce[0] < Y[0][0], ce[0], 'בין %.1f ל-%.1f' % (ul_e, Y[0][0]), msrc('M101'))
G('2', 'כיור משוך כלפי דרום', [ki], ce[1] < AYc, ce[1], '< %.1f (מרכז המזבח)' % AYc, msrc('M101'))
G('2', 'בין האולם ולמזבח 22', ALT, near(Y[0][0] - ul_e, mv('M038'), 0.1), Y[0][0] - ul_e, mv('M038'), msrc('M038'))
mb = bb(find('mitbach__m_ffffff'))
G('2', 'בין המזבח למקום הטבעות', [find('tabaot__m_444444'), find('mitbach__m_ffffff')], near(mb[0][1] - Y[1][1], mv('M117')), mb[0][1] - Y[1][1], mv('M117'), msrc('M117'))
G('2', 'מקום הטבעות 24', [find('tabaot__m_444444'), find('mitbach__m_ffffff')], near(mb[1][1] - mb[0][1], mv('M118')), mb[1][1] - mb[0][1], mv('M118'), msrc('M118'))
for nm in ['nikanor_door_N', 'nikanor_door_S']:
    ms = D.objects[nm].data.materials[0].name
    G('12', 'דלת ניקנור בנחושת: ' + nm, [nm], ms == 'corinthian_bronze', ms, 'corinthian_bronze', msrc('M012'))
# דמויות: אין דמות באולם/בהיכל/בדביר (M077) ; גובה 3.5 (M075) ; מניין הלויים והכלים (M103–M107, M112)
for fn, fo in FIG.items():
    p = fo.matrix_world.translation
    bad = p.x < ULAM[1] - 0.01 and HY0 - 30 < p.y < HY1 + 30
    G('9', 'דמות לא באולם/בהיכל: ' + fn, [fn], not bad, round(p.x, 2), '> %.1f' % ULAM[1], msrc('M077'))
levi = [n for n in FIG if n.startswith('levi')]; duch = bb(find('duchan__m_ffffff'))
ondu = [n for n in levi if duch[0][0] - 2.5 <= FIG[n].matrix_world.translation.x <= duch[1][0] + 0.5]
G('9', 'לויים על הדוכן – לפחות 12', levi, len(ondu) >= mv('M104'), len(ondu), '>= %d' % mv('M104'), msrc('M104'))
cnt = lambda p: len([n for n in FIG if n.startswith(p)])
G('9', 'כינורות – לפחות 9', levi, cnt('levi_kinor') >= mv('M105'), cnt('levi_kinor'), '>= 9', msrc('M105'))
G('9', 'נבלים – 2 עד 6', levi, mv('M106') <= cnt('levi_nevel') <= 6, cnt('levi_nevel'), '2–6', msrc('M106'))
G('9', 'צלצל אחד', levi, cnt('levi_tziltzal') == mv('M107'), cnt('levi_tziltzal'), 1, msrc('M107'))
G('9', 'חצוצרות – לפחות 2', [n for n in FIG if 'chatzotzra' in n], cnt('kohen_chatzotzra') >= mv('M103'), cnt('kohen_chatzotzra'), '>= 2', msrc('M103'))
if 'levi_tziltzal_ben_arza' in FIG and cnt('kohen_chatzotzra') == 2:
    ya = FIG['levi_tziltzal_ben_arza'].matrix_world.translation.y; ys = sorted(FIG[n].matrix_world.translation.y for n in FIG if 'chatzotzra' in n)
    G('9', 'חצוצרות – אחד מימין בן ארזא ואחד משמאלו', [n for n in FIG if 'chatzotzra' in n] + ['levi_tziltzal_ben_arza'], ys[0] < ya < ys[1], [round(y, 1) for y in ys], 'משני צדי %.1f' % ya, msrc('M112'))
for fn, pts in FIGALL.items():
    zs = [p.z for p in pts]; h = max(zs) - min(zs)
    G('9', 'גובה הדמות 3.5: ' + fn, [fn], abs(h - mv('M075')) < 0.25, h, mv('M075'), msrc('M075'), sev='WARN')

# ---------- חומרים (סעיף 12) ----------
# הכללים עצמם ב-tools/shot_matrules.py (בלי bpy; נבדקים ב-tools/test_shot_audit.py) – T-1266
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shot_matrules
MATRULE = shot_matrules.matrules(msrc)
PREVIS = re.compile(r'(previs|^Material(\.\d+)?$|^m_c0392b|debug|placeholder)', re.I)
BLOOD = re.compile(r'(blood|\bdam\b|_dam_|^dam)', re.I)
MISSING_IMG = set()
for im in D.images:
    if im.source == 'FILE' and not im.packed_file:
        if not os.path.exists(bpy.path.abspath(im.filepath)): MISSING_IMG.add(im.name)
def mat_missing_tex(m):
    if not m or not m.node_tree: return []
    return [n.image.name for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.name in MISSING_IMG]

# ---------- חדירות (סעיף 13): עומק חדירה של עצמי חזית לתוך גופים מוצקים ----------
FORE = re.compile(r'^(mizbeach__|yesod__|kevesh__|kranot__|kiyor|menorah|shulchan__|mzahav__|lechem_|bazichin|levona|even__|nikanor_door|heichal_door|malterah|duchan__|maalotUlam__|fire__|tapuach|shitin__|tabaot__|nanasim__|shulchanot__|parochet_)')
# לא נבדקים כגוף מוצק: סביבה; ציפוי הזהב (קופסת חלל ההיכל); bayit/ulam – ערימת קופסאות חופפות עם נורמלים לא עקביים, זוגיות החציות בהן אינה אמינה
SKIPB = re.compile(r'^(city|ground|har__|today|part__|smoke|person|stav__|heichal_gold_cladding|bayit__|ulam__)')
def world_tris(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles(); M = o.matrix_world
    V = [M @ v.co for v in me.vertices]; T = [tuple(t.vertices) for t in me.loop_triangles]
    oe.to_mesh_clear(); return V, T
SOLID = {}
def solid(name):
    if name not in SOLID:
        o = D.objects[name]; V, T = world_tris(o); SOLID[name] = (BVHTree.FromPolygons(V, T, epsilon=0.0), V, T)
    return SOLID[name]
def crossings(bvh, p, d, maxd=5000):
    n = 0; o = p.copy(); last = None
    for _ in range(64):
        loc, nor, idx, dist = bvh.ray_cast(o, d, maxd)
        if loc is None: break
        n += 1; o = loc + d * 1e-4
    return n
DIRS3 = [Vector((0.123, 0.271, 0.954)).normalized(), Vector((0.951, -0.212, 0.224)).normalized(), Vector((-0.31, 0.93, -0.19)).normalized()]
def inside(bvh, p): return sum(crossings(bvh, p, d) % 2 for d in DIRS3) >= 2
def samples(V, T, cap=1500):
    P = list(V)
    for t in T:
        P.append((V[t[0]] + V[t[1]] + V[t[2]]) / 3)
        for i in range(3): P.append((V[t[i]] + V[t[(i + 1) % 3]]) / 2)
    step = max(1, len(P) // cap); return P[::step]
def penetration(Pa, nb):
    """עומק החדירה המרבי של נקודות Pa לתוך גוף nb, ושיעור הנקודות שבתוכו (מעל 90% = 'מוכל בחלל', למשל כלי בתוך ההיכל – לא חדירה)."""
    bvh = solid(nb)[0]; best = 0.0; where = None; n_in = 0; n = 0
    for p in Pa:
        loc, nor, idx, dist = bvh.find_nearest(p)
        if loc is None: continue
        if dist < 0.02: continue         # על פני השטח (מגע) – לא נספר
        n += 1
        if (p - loc).dot(nor) < 0 and inside(bvh, p):     # הפאה הקרובה פונה החוצה ממנו + זוגיות חציות – בתוך החומר, לא בתוך חלל
            n_in += 1
            if dist > best: best, where = dist, p
    if n_in < 3: return 0.0, None, 0.0      # נקודה בודדת על קצה – רעש נומרי, לא חדירה
    return best, where, n_in / max(1, n)
# חדירות מכוונות (לא ליקוי): מקור/נימוק לכל אחת
DESIGN = [(r'^fire__', r'^(fire__|tapuach)', 'להבות בין הגזרים והגזרים נוגעים בתפוח – תמיד ב,ד (נבדק ב-measure_guard)'),
          (r'^malterah', r'^ulam__', 'המלתראות שקועות בכותל האולם – הבודק r10; מידות ג,ז'),
          (r'^shitin__', r'^yesod__', 'השיתין – נקבים בקרן היסוד – מידות ג,ב'),
          (r'^even__', r'^bayit__', 'אבן השתייה עולה מן הסלע שמתחת לרצפת הדביר – יומא ה,ב')]
def design_reason(a_, b_):
    for ra, rb, why in DESIGN:
        if (re.match(ra, a_) and re.match(rb, b_)) or (re.match(ra, b_) and re.match(rb, a_)): return why
    return None
vis_mesh = [o for o in D.objects if o.type == 'MESH' and o.visible_get() and not o.hide_render]
fore = [o for o in vis_mesh if FORE.match(o.name)]
others = [o for o in vis_mesh if not SKIPB.match(o.name)]
def aabb_overlap(A, B, pad=0.0): return all(A[0][i] - pad <= B[1][i] and B[0][i] - pad <= A[1][i] for i in range(3))
BBX = {o.name: bb(o.name) for o in others}
PEN = []; seen = set()
for fo in fore:
    Va, Ta = world_tris(fo); Pa = samples(Va, Ta)
    for ob in others:
        if ob is fo or (ob.name, fo.name) in seen or not aabb_overlap(BBX[fo.name], BBX[ob.name]): continue
        seen.add((fo.name, ob.name))
        d1, w1, f1 = penetration(Pa, ob.name)
        Vb, Tb = solid(ob.name)[1], solid(ob.name)[2]; d2, w2, f2 = penetration(samples(Vb, Tb), fo.name)
        if f1 >= 0.9 or f2 >= 0.9: continue          # מוכל בחלל (כלי בתוך בניין סגור), לא חדירה
        d, w = (d1, w1) if d1 >= d2 else (d2, w2)
        if d >= 0.02: PEN.append(dict(a=fo.name, b=ob.name, depth=round(d, 3), at=[round(x, 2) for x in w], design=design_reason(fo.name, ob.name)))
# דמויות: נקודות הגוף בתוך גופים מוצקים, ומגע הרגליים ברצפה
FIGPEN = []; FLOOR = {}
for fn, pts in FIGPTS.items():
    lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
    for ob in others:
        if not aabb_overlap((lo, hi), BBX[ob.name]) or ob.name.startswith(('body_', 'ketonet')): continue
        d, w, f = penetration(pts[::3], ob.name)
        if d >= 0.05 and f < 0.9: FIGPEN.append(dict(a=fn, b=ob.name, depth=round(d, 3), at=[round(x, 2) for x in w], design=None))
    p = FIG[fn].matrix_world.translation; feet = lo[2]
    hit = sc.ray_cast(dg, Vector((p.x, p.y, feet + 0.6)), Vector((0, 0, -1)), distance=10)
    # מדלג על פגיעה בדמות עצמה
    floors = []
    for dx, dy in [(0, 0), (.08, 0), (-.08, 0), (0, .08), (0, -.08)]:     # 5 קרניים צפופות (±0.08) מתחת למרכז הדמות; הגבוהה (קרן אחת נופלת בתפר בין שתי רצפות)
        o0 = Vector((p.x + dx, p.y + dy, feet + 0.6))
        for _ in range(8):
            r = sc.ray_cast(dg, o0, Vector((0, 0, -1)), distance=10)
            if not r[0]: break
            if owner_of(r[4], r[5]) in FIG: o0 = r[1] + Vector((0, 0, -1e-3)); continue   # מדלג על דמויות (גם שכנות)
            floors.append((r[1].z, r[4].name)); break
    if floors:
        fz, fo = max(floors); FLOOR[fn] = dict(gap=round(feet - fz, 3), floor=fo, at=Vector((p.x, p.y, fz)))
    else: FLOOR[fn] = dict(gap=None, floor=None, at=Vector((p.x, p.y, feet)))

print('global: %d checks, %d penetrations, %d figure penetrations (%.0fs)' % (len(GLOBAL), len(PEN), len(FIGPEN), time.time() - T0), flush=True)

# ---------- מצלמה ----------
marks = sorted([(m.frame, m.name) for m in sc.timeline_markers])
for mk in sc.timeline_markers: mk.camera = None
cdat = D.cameras.new('audit_cam'); kc = D.objects.new('audit_cam', cdat); sc.collection.objects.link(kc)
def marker_range(name):
    return [(m[0], marks[i + 1][0] if i + 1 < len(marks) else sc.frame_end + 1) for i, m in enumerate(marks) if m[1] == name][0]
def set_shot(sh, frame=None):
    if 'marker' in sh:
        f0, f1 = marker_range(sh['marker'])
        sc.frame_set(frame if frame is not None else f0 + int(float(sh.get('at', 0)) * (f1 - f0 - 1)))
        cam = D.objects[sh['marker']]
    else:
        sc.frame_set(int(sh.get('frame', {'dawn': 961, 'morning': 8641, 'noon': 10801, 'sunset': 13700, 'night': 1}.get(sh.get('scene_time'), sc.frame_current))))   # T-262 – כמו render_frames
        kc.location = sh['loc']
        kc.rotation_euler = (Vector(sh['target']) - Vector(sh['loc'])).to_track_quat('-Z', 'Y').to_euler()
        cdat.lens = sh.get('lens', 35); cam = kc
    sc.camera = cam; bpy.context.view_layer.update()
    return cam
DIR26 = [Vector((x, y, z)).normalized() for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]
def cam_body(pos):
    """בתוך גוף מוצק: רוב הקרניים פוגעות קודם בפאה אחורית (נורמל בכיוון הקרן). clearance: המרחק הקצר לפני שטח."""
    dgl = bpy.context.evaluated_depsgraph_get(); back = 0; hits = 0; mind = 1e9; who = None
    for d in DIR26:
        r = sc.ray_cast(dgl, pos, d, distance=2000)
        if not r[0]: continue
        hits += 1; dist = (r[1] - pos).length
        if dist < mind: mind, who = dist, owner_of(r[4], r[5])
        if r[2].dot(d) > 0: back += 1
    return back, hits, mind, who
def zone(p):
    if inbox(p, DVIR): return 'dvir'
    if inbox(p, HEICHAL): return 'heichal'
    if inbox(p, ULAM): return 'ulam'
    return 'out'

# ---------- צבעי מפת העצמים ----------
def colr(name):
    n = name
    if n in FIG: return (90, 140, 255) if n.startswith('kohen') else (120, 200, 255)
    for p, c in [('city', (70, 70, 70)), ('ground', (60, 50, 40)), ('har__', (110, 100, 80)), ('hbwall', (150, 140, 120)), ('chel', (130, 120, 100)),
                 ('mizbeach', (235, 235, 225)), ('yesod', (210, 210, 200)), ('kevesh', (200, 225, 200)), ('kranot', (250, 250, 240)), ('sikra', (200, 30, 40)),
                 ('fire', (255, 140, 30)), ('kiyor', (200, 150, 60)), ('menorah', (255, 215, 0)), ('shulchan', (240, 200, 40)), ('mzahav', (255, 190, 0)),
                 ('lechem', (220, 170, 110)), ('parochet', (120, 40, 160)), ('heichal', (190, 160, 90)), ('bayit', (175, 175, 190)), ('ulam', (165, 165, 180)),
                 ('azara', (150, 150, 130)), ('ezrat', (140, 130, 110)), ('nikanor', (190, 120, 60)), ('duchan', (120, 160, 120)), ('maalot', (130, 150, 130))]:
        if n.startswith(p): return c
    h = abs(hash(n)) % 360; import colorsys
    r, g, b = colorsys.hsv_to_rgb(h / 360, .35, .75); return (int(r * 255), int(g * 255), int(b * 255))

# ---------- ריצת השוטים ----------
from PIL import Image, ImageDraw, ImageFont
def font(sz):
    for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
F12, F14 = font(12), font(15)
MANUAL = {'3': 'אדריכלות – בלי עמודים ומגדלים חורגים', '5': 'המנורה – קנים מעוגלים, גביעים כפתורים ופרחים', '6': 'לחם הפנים – שש חלות במערכה',
          '7': 'יתר כלי השרת – צורה', '8': 'בגדי כהונה', '11': 'תאורה', '14': 'קצב ועריכה', '15': 'מוזיקה וקול'}
SEVR = {'OK': 0, 'INFO': 0, 'WARN': 1, 'BAD': 2}

OCC = re.compile(r'^(smoke_column|fire__volume)')
HIDDEN = set()
def audit(sh):
    """שדה "hide" של השוט (כמו render_frames): העצמים מוסתרים גם כאן – לקרניים, לכיסוי ולחדירות – ומוחזרים אחרי השוט."""
    hid = [o for o in D.objects if sh.get('hide') and o.name.startswith(tuple(sh['hide'])) and not o.hide_render]
    for o in hid: o.hide_render = True; o.hide_viewport = True
    HIDDEN.clear(); HIDDEN.update(o.name for o in hid)
    try: return _audit(sh)
    finally:
        for o in hid: o.hide_render = False; o.hide_viewport = False
        HIDDEN.clear(); bpy.context.view_layer.update()

def _audit(sh):
    cam = set_shot(sh); dgl = bpy.context.evaluated_depsgraph_get(); camw = cam.matrix_world.copy(); pos = camw.translation.copy()
    fr = [camw @ v for v in cam.data.view_frame(scene=sc)]   # tr, br, bl, tl
    tr, br, bl, tl = fr
    checks = []
    def C(item, label, status, value='', want='', src='', objs=(), uv=None):
        checks.append(dict(item=item, label=label, status=status, value=value, want=want, source=src, objects=list(objs), uv=uv))
    # סעיף 10: מקום המצלמה
    z = zone(pos)
    C('10', 'המצלמה אינה בקודש הקדשים', 'BAD' if z == 'dvir' else 'OK', [round(x, 2) for x in pos], 'מחוץ לדביר', msrc('M061') + '; כלים א,ט')
    if z in ('heichal', 'ulam'): C('10', 'המצלמה בתוך ה' + ('היכל' if z == 'heichal' else 'אולם') + ' (מותר למצלמה – לא לדמות)', 'INFO', z)
    back, hits, mind, who = cam_body(pos)
    C('13', 'המצלמה אינה בתוך גוף מוצק', 'BAD' if back >= 14 else 'OK', '%d/%d קרניים מאחורי פאה' % (back, hits), '< 14/26', 'T-171 סעיף 13')
    C('13', 'מרווח המצלמה מן העצם הקרוב', 'WARN' if mind < 0.4 else 'OK', '%.2f אמה (%s)' % (mind, who), '>= 0.4', 'T-171 סעיף 13')
    sweep = []
    if 'marker' in sh and SWEEP:
        f0, f1 = marker_range(sh['marker']); worst = []
        for k in range(SWEEP + 1):
            f = f0 + int(k * (f1 - f0 - 1) / SWEEP); set_shot(sh, f); p = sh_cam = D.objects[sh['marker']].matrix_world.translation.copy()
            zz = zone(p); bk, ht, md, wh = cam_body(p); sweep.append(dict(frame=f, pos=[round(x, 2) for x in p], zone=zz, back=bk, clear=round(md, 2), near=wh))
        bd = [s for s in sweep if s['zone'] == 'dvir']; inn = [s for s in sweep if s['back'] >= 14]; cl = [s for s in sweep if s['clear'] < 0.4]
        C('10', 'לאורך כל השוט (%d פריימים) המצלמה לא נכנסת לקודש הקדשים' % (SWEEP + 1), 'BAD' if bd else 'OK', [s['frame'] for s in bd] or '', '', msrc('M061'))
        C('13', 'לאורך כל השוט המצלמה אינה עוברת בתוך גוף', 'BAD' if inn else 'OK', ['%d:%s' % (s['frame'], s['near']) for s in inn] or '', '', 'T-171 סעיף 13')
        if cl: C('13', 'לאורך השוט המצלמה צמודה לעצם (< 0.4 אמה)', 'WARN', ['%d:%s %.2f' % (s['frame'], s['near'], s['clear']) for s in cl], '', 'T-171 סעיף 13')
        cam = set_shot(sh); dgl = bpy.context.evaluated_depsgraph_get()
    # רשת קרניים בטווח הראייה
    cover = {}; mats = {}; ids = []; names = []; nidx = {}
    for j in range(GH):
        v = (j + 0.5) / GH; row = []
        for i in range(GW):
            u = (i + 0.5) / GW
            top = tl.lerp(tr, u); bot = bl.lerp(br, u); tgt = top.lerp(bot, v); d = (tgt - pos).normalized()
            r = sc.ray_cast(dgl, pos, d, distance=20000)
            if not r[0]: row.append(-1); continue
            own = owner_of(r[4], r[5])
            if own not in nidx: nidx[own] = len(names); names.append(own)
            row.append(nidx[own]); cover[own] = cover.get(own, 0) + 1
            ob = r[4]
            try:
                mi = ob.data.polygons[r[3]].material_index; m = ob.material_slots[mi].material if mi < len(ob.material_slots) else None
            except Exception: m = None
            if m: mats.setdefault(m.name, set()).add(own if own in FIG else ob.name)
        ids.append(row)
    tot = GW * GH; vis = {k: round(100 * c / tot, 2) for k, c in sorted(cover.items(), key=lambda x: -x[1])}
    visset = set(vis)
    # T-261: חסימה ע"י האש הנפחית ועמוד העשן (v37). שוט שמטרתו האש/העשן (שם FIRE/ESH/SMOKE, או "fire_ok": true) – INFO בלבד.
    occ_n = [n for n in vis if OCC.match(n)]; occ = sum(vis[n] for n in occ_n)
    fire_ok = bool(sh.get('fire_ok')) or bool(re.search(r'(^|_)(FIRE|ESH|SMOKE|AMUD)(_|$)', sh['name'], re.I))
    if occ_n:
        st = 'INFO' if fire_ok else ('BAD' if occ > 35 else ('WARN' if occ > 12 else 'OK'))
        C('15', 'האש/עמוד העשן תופסים %.1f%% מהפריים' % occ, st, ','.join(occ_n), '<= 12% (שוט שאינו של האש)', 'T-261; אבות ה,ה', occ_n)
    ctgt = Vector(sh['target']) if 'target' in sh else (tl.lerp(br, 0.5))
    dv = ctgt - pos; dist = dv.length
    if dist > 1e-3:
        o0 = pos.copy(); hit_occ = None
        for _ in range(4):
            r = sc.ray_cast(dgl, o0, dv.normalized(), distance=max(0.0, dist - (o0 - pos).length))
            if not r[0]: break
            own = owner_of(r[4], r[5])
            if OCC.match(own): hit_occ = (own, (r[1] - pos).length); break
            break
        if hit_occ and dist - hit_occ[1] > 2.0:
            C('15', 'מרכז הפריים/המטרה מוסתר ע"י ' + hit_occ[0], 'INFO' if fire_ok else 'BAD', '%.1f אמה מהמצלמה, המטרה ב-%.1f' % (hit_occ[1], dist), 'קו ראייה פנוי', 'T-261', [hit_occ[0]])
    # סעיף 9: דמויות בטווח
    for fn in [n for n in vis if n in FIG]:
        p = FIG[fn].matrix_world.translation; zz = zone(p)
        if zz != 'out': C('9', 'דמות בתוך ה' + {'dvir': 'דביר', 'heichal': 'היכל', 'ulam': 'אולם'}[zz] + ': ' + fn, 'BAD', [round(x, 1) for x in p], 'אין', msrc('M077'), [fn])
        head = FIG[fn].matrix_world @ Vector((0, 0, 3.2)); loc = camw.inverted() @ head
        if loc.z < 0:
            dist = -loc.z; sh_h = cam.data.sensor_width / cam.data.lens * RH / RW if cam.data.sensor_fit != 'VERTICAL' else cam.data.sensor_height / cam.data.lens
            frac = 0.45 / (dist * sh_h)
            fwd = (FIG[fn].matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized(); facing = fwd.dot((pos - head).normalized())
            if frac > 0.07 and facing > 0.3:
                C('9', 'פני דמות גדולים בפריים (פנים מזוהות?): ' + fn, 'WARN', '%.0f%% מגובה הפריים' % (100 * frac), '<= 7%', 'החלטת מיכאל: בלי פנים מזוהות', [fn])
    # סעיף 12: חומרים
    for mn, users in sorted(mats.items()):
        miss = mat_missing_tex(D.materials.get(mn))
        if miss: C('12', 'מרקם חסר (ורוד ברינדור): ' + mn, 'BAD', ','.join(miss), 'קובץ קיים', 'tools/relink_tex.py', sorted(users)[:4])
        if PREVIS.search(mn): C('12', 'חומר זמני/previs בפריים: ' + mn, 'WARN', ','.join(sorted(users)[:3]), '', 'T-171 סעיף 12', sorted(users)[:4])
        if BLOOD.search(mn): C('9', 'חומר דם בפריים: ' + mn, 'BAD', ','.join(sorted(users)[:3]), 'אין דם', 'החלטת מיכאל', sorted(users)[:4])
    for on in [n for n in vis if n in D.objects and n not in FIG]:
        ms = {m.name for m in D.objects[on].data.materials if m} if D.objects[on].type == 'MESH' else set()
        for badm, allow, src in shot_matrules.forbidden(on, ms, MATRULE):
            C('12', 'חומר אסור ב-' + on, 'BAD', ','.join(badm), ','.join(allow), src, [on])
    # סעיף 13: חדירות בטווח
    # BAD רק אם מקום החדירה בתוך הפריים, לא מוסתר, וגודלה בפריים לפחות 2 פיקסלים (ברוחב RW); אחרת WARN/INFO
    from bpy_extras.object_utils import world_to_camera_view
    fovw = cam.data.sensor_width / cam.data.lens
    def seen_px(pt, size):
        pt = Vector(pt); q = world_to_camera_view(sc, cam, pt)
        if q.z <= 0 or not (0 <= q.x <= 1 and 0 <= q.y <= 1): return False, 0.0
        dv = pt - pos; dist = dv.length; r = sc.ray_cast(dgl, pos, dv.normalized(), distance=dist + 1)
        if r[0] and (r[1] - pos).length < dist - (size + 1.0): return False, 0.0
        UV[0] = [round(q.x, 4), round(1 - q.y, 4)]
        return True, size / (dist * fovw) * RW
    UV = [None]
    for pz in PEN + FIGPEN:
        if pz['a'] in HIDDEN or pz['b'] in HIDDEN:     # מוסתר בשוט הזה (hide) – לא ברינדור; נרשם כמידע בלבד
            if pz['a'] in visset or pz['b'] in visset:
                C('13', 'חדירה: %s בתוך %s' % (pz['a'], pz['b']), 'INFO', '%.3f אמה; מוסתר בשוט (hide)' % pz['depth'], '< 0.02', 'T-171 סעיף 13; render_frames hide', [pz['a'], pz['b']])
            continue
        if pz['a'] in visset or pz['b'] in visset:
            sn, px = seen_px(pz['at'], pz['depth'])
            lim = 0.25 if pz['a'] in FIG else 0.1     # דמות: כף רגל/שולי כתונת שנוגעים במדרגה עד רבע אמה מוסתרים בבגד – אזהרה בלבד
            st = 'INFO' if pz.get('design') else ('BAD' if sn and px >= 2 and pz['depth'] >= lim else ('WARN' if sn else 'INFO'))
            C('13', 'חדירה: %s בתוך %s' % (pz['a'], pz['b']), st, '%.3f אמה ב-%s; %s' % (pz['depth'], pz['at'], ('נראה, %.1f פיקסלים' % px) if sn else 'מחוץ לפריים או מוסתר'), '< 0.02',
              pz.get('design') or 'T-171 סעיף 13', [pz['a'], pz['b']], UV[0] if sn else None)
    for fn in [n for n in vis if n in FLOOR and n not in HIDDEN]:
        fl = FLOOR[fn]; g = fl['gap']
        if g is None or -0.08 <= g <= 0.08: continue
        sn, px = seen_px(fl['at'], abs(g))
        st = ('BAD' if g < -0.15 else 'WARN') if sn and px >= 2 else 'INFO'
        C('13', 'הדמות %s על %s: %s' % (fn, fl['floor'], 'שקועה ברצפה' if g < 0 else 'מרחפת'), st, '%.3f אמה; %s' % (g, ('נראה, %.1f פיקסלים' % px) if sn else 'מחוץ לפריים או מוסתר'),
          '±0.08', 'T-171 סעיף 13; ' + msrc('M075'), [fn], UV[0] if sn else None)
    # סעיפים 1–2,4–7,9,12 הגלובליים – לעצמים שבטווח
    for g in GLOBAL:
        if any(o in visset for o in g['objects']):
            C(g['item'], g['label'], g['status'], g['value'], g['want'], g['source'], g['objects'])
    st = max([SEVR[c['status']] for c in checks] + [0]); status = ['OK', 'WARN', 'BAD'][st]
    return dict(name=sh['name'], status=status, camera=[round(x, 2) for x in pos], zone=z, lens=round(cam.data.lens, 1), frame=sc.frame_current,
                visible=dict(list(vis.items())[:25]), sky=round(100 - sum(vis.values()), 1), checks=checks, sweep=sweep, _ids=ids, _names=names)

def thumb(r):
    im = Image.new('RGB', (GW * 3, GH * 3), (30, 34, 48)); px = im.load()
    badobj = {o for c in r['checks'] if c['status'] == 'BAD' for o in c['objects']}
    warnobj = {o for c in r['checks'] if c['status'] == 'WARN' for o in c['objects']}
    cols = [colr(n) for n in r['_names']]
    for j, row in enumerate(r['_ids']):
        for i, k in enumerate(row):
            if k < 0: c = (95, 135, 185)
            else:
                n = r['_names'][k]; c = cols[k]
                if n in badobj: c = (255, 40, 40) if (i + j) % 3 == 0 else c          # עצם מעורב ב-BAD: פסים אדומים
                elif n in warnobj: c = (255, 170, 0) if (i + j) % 4 == 0 else c
            for dy in range(3):
                for dx in range(3): px[i * 3 + dx, j * 3 + dy] = c
    d = ImageDraw.Draw(im)      # עיגול במקום הליקוי (חדירה/דמות שקועה) שנראה בפריים
    for c in r['checks']:
        if c.get('uv') and c['status'] in ('BAD', 'WARN'):
            x, y = c['uv'][0] * GW * 3, c['uv'][1] * GH * 3; rr = 9 if c['status'] == 'BAD' else 6
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(255, 0, 0) if c['status'] == 'BAD' else (255, 200, 0), width=3)
    return im

def resolve_titles(shots, path):
    """T-261: קובץ כותרות של טריילר (רשימת שורות [זמן, שוט, שוט, כותרת, מקור]) – כל שם שוט נפתר מתוך shots/*.json
    (הקובץ האחרון בסדר האלפביתי שמכיל אותו), כדי שגם trailer_v*_titles ייבדקו מול המודל."""
    if not shots or isinstance(shots[0], dict): return shots
    import glob
    idx = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'shots', '*.json'))):
        try: L = json.load(open(f, encoding='utf-8'))
        except Exception: continue
        for sh in L if isinstance(L, list) else []:
            if isinstance(sh, dict) and 'name' in sh: idx[sh['name']] = sh
    out, seen, miss = [], set(), []
    for row in shots:
        for x in row if isinstance(row, list) else []:
            if isinstance(x, str) and x in idx and x not in seen: seen.add(x); out.append(idx[x])
            elif isinstance(x, str) and re.fullmatch(r'[A-Za-z0-9_.\-]+', x) and x not in idx: miss.append(x)
    print('titles file %s: %d shots resolved%s' % (os.path.basename(path), len(out), ('; missing: ' + ','.join(miss)) if miss else ''), flush=True)
    return out

def run_list(path):
    shots = json.load(open(path, encoding='utf-8')); nm = os.path.splitext(os.path.basename(path))[0]; od = os.path.join(OUT, nm); os.makedirs(od, exist_ok=True)
    shots = resolve_titles(shots, path)
    res = []
    for sh in shots:
        t = time.time(); r = audit(sh); res.append(r)
        print('%-5s %-32s %s  (%.1fs)' % (r['status'], r['name'], '; '.join(c['label'] for c in r['checks'] if c['status'] == 'BAD')[:150], time.time() - t), flush=True)
    # גיליון PNG
    cw, ch = GW * 3, GH * 3; cols = 4; rows = (len(res) + cols - 1) // cols; pad = 34
    sheet = Image.new('RGB', (cols * (cw + 10) + 10, rows * (ch + pad + 10) + 60), (18, 20, 28)); dr = ImageDraw.Draw(sheet)
    nb = sum(r['status'] == 'BAD' for r in res); nw = sum(r['status'] == 'WARN' for r in res)
    dr.text((10, 12), 'shot_audit (T-171)  %s  model %s  %d shots: %d BAD, %d WARN, %d OK   red=BAD objects, orange=WARN' % (nm, VERSION, len(res), nb, nw, len(res) - nb - nw), fill=(240, 240, 240), font=F14)
    for k, r in enumerate(res):
        x = 10 + (k % cols) * (cw + 10); y = 50 + (k // cols) * (ch + pad + 10)
        sheet.paste(thumb(r), (x, y + pad))
        col = {'OK': (80, 200, 120), 'WARN': (255, 170, 0), 'BAD': (255, 60, 60)}[r['status']]
        dr.rectangle([x - 2, y + pad - 2, x + cw + 1, y + pad + ch + 1], outline=col, width=2)
        dr.text((x, y + 2), '%s  %s' % (r['status'], r['name'][:34]), fill=col, font=F14)
        bads = [c for c in r['checks'] if c['status'] == 'BAD']
        dr.text((x, y + 19), ('BAD: ' + ', '.join(sorted({c['item'] for c in bads}))) if bads else 'cam %s %s' % (r['camera'], r['zone']), fill=(200, 200, 200), font=F12)
    sheet.save(os.path.join(od, 'sheet.png'))
    for r in res: r.pop('_ids'); r.pop('_names')
    out = dict(tool='tools/shot_audit.py', checklist='T-171 (GPT, 8.12.2026)', model_version=VERSION, shots_file=path, grid='%dx%d' % (GW, GH), sweep=SWEEP,
               summary=dict(shots=len(res), bad=nb, warn=nw, ok=len(res) - nb - nw), manual_items=MANUAL, global_checks=GLOBAL, penetrations=PEN, figure_penetrations=FIGPEN, shots=res)
    json.dump(out, open(os.path.join(od, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    write_html(out, os.path.join(od, 'report.html'))
    return out

def write_html(rep, path):
    e = lambda s: html.escape(str(s))
    css = ('body{font-family:"Frank Ruhl Libre","David",serif;background:#faf7f0;color:#222;margin:16px;direction:rtl}table{border-collapse:collapse;width:100%;margin:6px 0 18px}'
           'td,th{border:1px solid #ccc;padding:3px 6px;font-size:13px;vertical-align:top}th{background:#eee}.BAD{background:#fdd;color:#900;font-weight:bold}.WARN{background:#fff0d0}'
           '.OK{color:#286}.INFO{color:#557}h2{margin-top:28px;border-bottom:2px solid #b8962e}code{direction:ltr;unicode-bidi:embed}')
    s = ['<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8"><title>בקרת שוטים</title><style>%s</style><body>' % css]
    sm = rep['summary']
    s.append('<h1>בקרת שוטים אוטומטית – %s</h1><p>מודל %s · %d שוטים · <b class="BAD">%d BAD</b> · <span class="WARN">%d WARN</span> · %d OK · רשת קרניים %s · sweep %d · לפי רשימת הבקרה T-171</p>'
             % (e(os.path.basename(rep['shots_file'])), e(rep['model_version']), sm['shots'], sm['bad'], sm['warn'], sm['ok'], e(rep['grid']), rep['sweep']))
    import base64
    sp = os.path.join(os.path.dirname(path), 'sheet.png')
    if os.path.exists(sp): s.append('<p><img src="data:image/png;base64,%s" style="max-width:100%%;border:1px solid #999" alt="גיליון השוטים"></p>' % base64.b64encode(open(sp, 'rb').read()).decode())
    agg = {}
    for r in rep['shots']:
        for c in r['checks']:
            if c['status'] == 'BAD': agg.setdefault((c['item'], c['label'], c['source']), []).append(r['name'])
    s.append('<h2>ליקויים מעכבים (BAD) – מאוחד</h2><table><tr><th>סעיף</th><th>ליקוי</th><th>מקור</th><th>שוטים</th></tr>')
    for (it, lb, sr), names in sorted(agg.items()):
        s.append('<tr class="BAD"><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (it, e(lb), e(sr), e(', '.join(names))))
    s.append('</table>')
    s.append('<p>סעיפים ידניים (לא נבדקים כאן): %s</p>' % ' · '.join('%s – %s' % (k, e(v)) for k, v in rep['manual_items'].items()))
    s.append('<h2>בדיקות מודל כלליות</h2><table><tr><th>סעיף</th><th>בדיקה</th><th>מצב</th><th>נמדד</th><th>נדרש</th><th>מקור</th></tr>')
    for g in rep['global_checks']:
        s.append('<tr class="%s"><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (g['status'], g['item'], e(g['label']), g['status'], e(g['value']), e(g['want']), e(g['source'])))
    s.append('</table><h2>חדירות (עומק באמות)</h2><table><tr><th>עצם</th><th>בתוך</th><th>עומק</th><th>נקודה</th><th>מכוון (מקור)</th></tr>')
    for p in sorted(rep['penetrations'] + rep['figure_penetrations'], key=lambda p: -p['depth']):
        s.append('<tr class="%s"><td>%s</td><td>%s</td><td>%.3f</td><td><code>%s</code></td><td>%s</td></tr>' % ('INFO' if p.get('design') else ('BAD' if p['depth'] >= 0.1 else 'WARN'), e(p['a']), e(p['b']), p['depth'], e(p['at']), e(p.get('design') or '')))
    s.append('</table>')
    for r in rep['shots']:
        s.append('<h2 class="%s">%s – %s</h2><p>מצלמה <code>%s</code> (%s), עדשה %s, פריים %s · שמים %s%% · נראים: %s</p>' % (r['status'], e(r['name']), r['status'], r['camera'], r['zone'], r['lens'], r['frame'], r['sky'],
                 e(', '.join('%s %.1f%%' % (k, v) for k, v in list(r['visible'].items())[:10]))))
        s.append('<table><tr><th>סעיף</th><th>בדיקה</th><th>מצב</th><th>נמדד</th><th>נדרש</th><th>מקור</th></tr>')
        for c in sorted(r['checks'], key=lambda c: -SEVR[c['status']]):
            s.append('<tr class="%s"><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (c['status'], c['item'], e(c['label']), c['status'], e(c['value']), e(c['want']), e(c['source'])))
        s.append('</table>')
    s.append('</body></html>'); open(path, 'w', encoding='utf-8').write('\n'.join(s))

anybad = False
for p in SHOTS.split(','):
    rep = run_list(p); anybad |= rep['summary']['bad'] > 0
    print('==> %s: %s  (%s)' % (p, rep['summary'], os.path.join(OUT, os.path.splitext(os.path.basename(p))[0])), flush=True)
print('DONE %.0fs' % (time.time() - T0))
sys.exit(1 if anybad else 0)
