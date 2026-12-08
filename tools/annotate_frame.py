# annotate_frame.py – "שכבת מידות": מצייר על פריים מרונדר קווי מידה ותוויות עבריות עם מקור (T-חדש, סוכן ד, 8.12).
# קריאה בלבד מהמודל: פותח את ה-blend, מעמיד את אותה מצלמה כמו render_frames.py, מקרין נקודות תלת-ממדיות
# של רכיבי המפתח לדו-ממד ומצייר בעזרת PIL. לעולם לא שומר את המודל.
# שימוש:
#   python3 -I annotate_frame.py --blend work/model.blend --shots shots/trailer_keyframes.json --name K_kevesh \
#          --img out/K_kevesh.jpg --out out/K_kevesh_measures.jpg [--labels my_labels.json] [--font F.ttf] [--tracking 0.2] [--show-hidden]
# בדיקה עצמית: כל מידה נמדדת מתיבת הגבול של האובייקט במודל ומושווית לערך שבמקור.
#   תווית ירוקה-זהב = המודל תואם את המקור (סטייה <= tol); תווית אדומה = אי-התאמה (סימן לבדיקה ב-measure_guard).
#   קו מקווקו = הקצה מוסתר מאחורי גוף אחר (ray_cast מהמצלמה).
# גופן: מחפש BA Vilna (כל משקל חוץ מ-Title, לפי הוראת המשתמש) ב-work/fonts, ~/.fonts, /usr/share/fonts;
#   אם נמצא – ריווח 0.2 (הוראת המשתמש: הגופן צפוף). בלי Vilna – DejaVu Sans Bold (ריווח 0) כגיבוי זמני.
#   כאן ה-"0.2" מיושם כתוספת של 0.2 נק' לכל 10 נק' גודל גופן בין אות לאות (=2% מגובה הגופן).
import bpy, sys, os, json, glob
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image, ImageDraw, ImageFont
try:
    from bidi import get_display
except ImportError:
    try: from bidi.algorithm import get_display
    except ImportError: get_display = None

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def arg(k, d=None): return a[a.index(k) + 1] if k in a else d
BLEND = arg('--blend', 'work/model.blend'); SHOTS = arg('--shots'); NAME = arg('--name')
IMG = arg('--img'); OUT = arg('--out'); LABELS = arg('--labels'); FONT = arg('--font'); TRK = arg('--tracking'); SHOWHID = '--show-hidden' in a

# ---- קטלוג המידות (רק מידות שכבר נבדקות ב-measure_guard.py, עם אותו מקור) ----
# axis: ציר תיבת הגבול שלאורכו נמדד; want: הערך שבמקור (באמות); tol: סבולת; text/src: מה שמוצג.
CATALOG = [
    {"obj": "kevesh__m_ffffff_0.00_1.00_tex", "axis": "y", "want": 31.97, "tol": 0.1, "text": "אורך הכבש 32 אמה", "src": "מידות ג,ג"},
    {"obj": "kevesh__m_ffffff_0.00_1.00_tex", "axis": "x", "want": 16, "tol": 0.05, "text": "רוחב הכבש 16 אמה", "src": "מידות ג,ג"},
    {"obj": "kevesh__m_ffffff_0.00_1.00_tex", "axis": "z", "want": 9 - 1/6, "tol": 0.05, "text": "גובה הכבש 9 אמות פחות שישית", "src": "רמב\"ם בית הבחירה ב,יג"},
    {"obj": "yesod__m_ffffff_0.00_1.00_tex", "axis": "x", "want": 32, "tol": 0.05, "text": "המזבח 32 על 32 אמה", "src": "מידות ג,א"},
    {"obj": "bayit__m_ffffff_0.00_0.60_tex", "axis": "z", "want": 100, "tol": 0.05, "text": "גובה הבית 100 אמה", "src": "מידות ד,ו"},
    {"obj": "heichal__m_ffffff_0.00_0.70_tex", "axis": "y", "want": 20, "tol": 0.05, "text": "רוחב ההיכל 20 אמה", "src": "מידות ד,ז"},
    {"obj": "maalotUlam__m_ffffff_0.00_0.70_tex", "axis": "z", "want": 6, "tol": 0.05, "text": "12 מעלות האולם – 6 אמות", "src": "מידות ג,ו"},
    {"obj": "soreg__m_ffffff_0.00_0.90_tex", "axis": "z", "want": 10/6, "tol": 0.05, "text": "הסורג 10 טפחים", "src": "מידות ב,ג"},
]
if LABELS: CATALOG = json.load(open(LABELS, encoding='utf-8'))

# ---- פתיחת המודל (קריאה בלבד) והעמדת המצלמה בדיוק כמו render_frames.py ----
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND))
sc = bpy.context.scene
im = Image.open(IMG).convert('RGB'); W, H = im.size
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
sh = [s for s in json.load(open(SHOTS, encoding='utf-8')) if s['name'] == NAME][0]
if 'marker' in sh:
    marks = sorted([(m.frame, m.name) for m in sc.timeline_markers])
    f0, f1 = [(m[0], marks[i + 1][0] if i + 1 < len(marks) else sc.frame_end + 1) for i, m in enumerate(marks) if m[1] == sh['marker']][0]
    sc.frame_set(f0 + int(float(sh.get('at', 0)) * (f1 - f0 - 1))); cam = bpy.data.objects[sh['marker']]
else:
    sc.frame_set(int(sh.get('frame', sc.frame_current)))
    cd = bpy.data.cameras.new('af_cam'); cam = bpy.data.objects.new('af_cam', cd); sc.collection.objects.link(cam)
    cam.location = sh['loc']; cam.rotation_euler = (Vector(sh['target']) - Vector(sh['loc'])).to_track_quat('-Z', 'Y').to_euler()
    cd.lens = sh.get('lens', 35)
sc.camera = cam; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); cpos = cam.matrix_world.translation.copy()

def proj(p):
    v = world_to_camera_view(sc, cam, p)
    return (v.x * W, (1 - v.y) * H, v.z)   # z>0 = לפני המצלמה
def inframe(q, m=4): return q[2] > 0 and -m <= q[0] <= W + m and -m <= q[1] <= H + m
def visible(p):
    d = p - cpos; L = d.length; hit, loc, *_ = sc.ray_cast(dg, cpos, d.normalized(), distance=L)
    return (not hit) or (loc - cpos).length > L - 0.35
def bbox(o):
    v = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in v) for i in range(3)]), Vector([max(p[i] for p in v) for i in range(3)])

# ---- גופן ----
def find_font():
    if FONT: return FONT, float(TRK or 0)
    for d in ['/home/claude/work/fonts', os.path.expanduser('~/.fonts'), '/usr/share/fonts', '/usr/local/share/fonts']:
        fs = [f for f in glob.glob(d + '/**/*', recursive=True) if 'vilna' in f.lower() and 'title' not in f.lower() and f.lower().endswith(('.ttf', '.otf'))]
        for pref in ('medium', 'bold', 'regular', ''):
            c = [f for f in fs if pref in os.path.basename(f).lower() and 'hollow' not in f.lower()]
            if c: return sorted(c)[0], float(TRK or 0.2)
    return '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', float(TRK or 0)
FPATH, TRACK = find_font()
SZ = max(11, int(H / 26)); F1 = ImageFont.truetype(FPATH, SZ); F2 = ImageFont.truetype(FPATH, int(SZ * 0.78))
def vis(s): return get_display(s) if get_display else s[::-1]   # עברית מימין לשמאל לתצוגה
def tw(s, f): s = vis(s); return sum(f.getlength(ch) for ch in s) + TRACK / 10 * f.size * max(0, len(s) - 1)
def dtext(dr, xy, s, f, fill):
    x, y = xy; s = vis(s)
    for ch in s:
        dr.text((x + 1, y + 1), ch, font=f, fill=(0, 0, 0, 200)); dr.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + TRACK / 10 * f.size

# ---- בחירת קצה תיבת הגבול הטוב ביותר לכל מידה ----
AX = {'x': 0, 'y': 1, 'z': 2}
def edges(mn, mx, ax):
    o = [i for i in range(3) if i != ax]; out = []
    for u in (mn[o[0]], mx[o[0]]):
        for w in (mn[o[1]], mx[o[1]]):
            p, q = Vector(mn), Vector(mn); p[o[0]] = q[o[0]] = u; p[o[1]] = q[o[1]] = w; p[ax] = mn[ax]; q[ax] = mx[ax]; out.append((p, q))
    return out

ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov); placed = []; report = []
for L in CATALOG:
    o = bpy.data.objects.get(L['obj'])
    if not o: report.append('SKIP missing ' + L['obj']); continue
    mn, mx = bbox(o); ax = AX[L['axis']]; meas = mx[ax] - mn[ax]; ok = abs(meas - L['want']) <= L.get('tol', 0.05)
    best = None
    for p, q in edges(mn, mx, ax):
        P, Q = proj(p), proj(q)
        if not (inframe(P) and inframe(Q)): continue
        vp, vq = visible(p), visible(q); ln = ((P[0] - Q[0]) ** 2 + (P[1] - Q[1]) ** 2) ** .5
        sc_ = (vp + vq) * 10000 + ln
        if not (vp or vq) and not SHOWHID: continue   # קצה מוסתר לגמרי (למשל ההיכל מאחורי האולם) – לא מסמנים
        if ln > 25 and (best is None or sc_ > best[0]): best = (sc_, P, Q, vp and vq)
    if not best: report.append('OFF  %s (%s) not in frame / fully hidden' % (L['text'], L['obj'].split('__')[0])); continue
    _, P, Q, seen = best
    col = (232, 196, 92, 255) if ok else (235, 60, 50, 255)
    # קו מידה עם "מחסומים" בקצוות; מקווקו אם מוסתר
    dx, dy = Q[0] - P[0], Q[1] - P[1]; ln = (dx * dx + dy * dy) ** .5; nx, ny = -dy / ln * 6, dx / ln * 6
    if seen: dr.line([P[:2], Q[:2]], fill=col, width=3)
    else:
        n = int(ln // 10)
        for k in range(0, n, 2): dr.line([(P[0] + dx * k / n, P[1] + dy * k / n), (P[0] + dx * (k + 1) / n, P[1] + dy * (k + 1) / n)], fill=col, width=3)
    for E in (P, Q): dr.line([(E[0] - nx, E[1] - ny), (E[0] + nx, E[1] + ny)], fill=col, width=3)
    # תווית: טקסט + מקור, בתיבה כהה, ליד אמצע הקו, בלי חפיפה לתוויות קודמות
    t1 = L['text'] + ('' if ok else '  (במודל: %.2f)' % meas); t2 = L['src']
    bw = max(tw(t1, F1), tw(t2, F2)) + 14; bh = SZ + F2.size + 14
    cx, cy = (P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2
    x0 = min(max(4, cx - bw / 2), W - bw - 4); y0 = min(max(4, cy - bh - 10), H - bh - 4)
    for _ in range(20):
        if not any(x0 < b[2] and x0 + bw > b[0] and y0 < b[3] and y0 + bh > b[1] for b in placed): break
        y0 = y0 + bh + 4 if y0 + 2 * bh + 8 < H else 4
    placed.append((x0, y0, x0 + bw, y0 + bh))
    dr.line([(cx, cy), (x0 + bw / 2, y0 + bh)], fill=col[:3] + (160,), width=1)
    dr.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=6, fill=(12, 14, 20, 175), outline=col, width=2)
    dtext(dr, (x0 + bw - 7 - tw(t1, F1), y0 + 4), t1, F1, (255, 255, 255, 255))     # יישור לימין
    dtext(dr, (x0 + bw - 7 - tw(t2, F2), y0 + 6 + SZ), t2, F2, col)
    report.append('%s %s | measured %.3f want %.3f | %s%s' % ('OK  ' if ok else 'BAD ', L['text'], meas, L['want'], L['src'], '' if seen else ' (hidden edge)'))

out = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); out.save(OUT, quality=93)
print('font:', FPATH, 'tracking', TRACK, '| bidi' if get_display else '| manual reversal')
for r in report: print(r)
print('WROTE', OUT)
