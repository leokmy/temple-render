# annotate_frame.py – "שכבת מידות": מצייר על פריים מרונדר קווי מידה ותוויות עבריות עם מקור (T-חדש, סוכן ד, 8.12).
# קריאה בלבד מהמודל: פותח את ה-blend, מעמיד את אותה מצלמה כמו render_frames.py, מקרין נקודות תלת-ממדיות
# של רכיבי המפתח לדו-ממד ומצייר בעזרת PIL. לעולם לא שומר את המודל.
# שימוש:
#   python3 -I annotate_frame.py --blend work/model.blend --shots shots/trailer_keyframes.json --name K_kevesh \
#          --img out/K_kevesh.jpg --out out/K_kevesh_measures.jpg [--catalog data/measures.json | --labels my_labels.json]
#          [--font F.ttf] [--tracking 0.2] [--show-hidden] [--json res.json]
# קטלוג (T-137): ברירת המחדל היא data/measures.json דרך tools/measures_catalog.py (מקור יחיד לערכים ולמראי המקום);
#   --catalog נתיב לקובץ measures.json אחר; --labels קובץ תוויות גולמי (פורמט ישן: obj/axis/want/tol/text/src[/lo_obj]).
# --json: כותב תוצאה מכונה-קריאה {name, font, tracking, labels:[{status OK/BAD/OFF/SKIP, id, text, measured, want, src, hidden}]}.
# בדיקה עצמית: כל מידה נמדדת מתיבת הגבול של האובייקט במודל ומושווית לערך שבמקור.
#   תווית ירוקה-זהב = המודל תואם את המקור (סטייה <= tol); תווית אדומה = אי-התאמה (סימן לבדיקה ב-measure_guard).
#   קו מקווקו = הקצה מוסתר מאחורי גוף אחר (ray_cast מהמצלמה).
# גופן: מחפש BA Vilna (כל משקל חוץ מ-Title, לפי הוראת המשתמש) ב-<מאגר>/work/fonts, ./work/fonts, ~/.fonts, /usr/share/fonts;
#   שורה ראשית ב-Bold, שורת המקור ב-Medium (T-140);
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
CATF = arg('--catalog'); JSONOUT = arg('--json')
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)

# ---- קטלוג המידות (T-137): הערכים ומראי המקום מ-data/measures.json בלבד; הקשירה לאובייקטים ב-measures_catalog.py ----
# axis: ציר תיבת הגבול שלאורכו נמדד; want: הערך שבמקור (באמות); tol: סבולת; text/src: מה שמוצג;
# lo_obj (רשות): המדידה מתחילה בראש האובייקט הזה (הפרש גובה בין רצפות).
if LABELS: CATALOG = json.load(open(LABELS, encoding='utf-8'))
else:
    sys.path.insert(0, HERE)   # python3 -I אינו מוסיף את תיקיית הסקריפט
    from measures_catalog import load_labels
    CATALOG = load_labels(CATF)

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
    return (not hit) or (loc - cpos).length > L - max(0.35, 0.025 * L)   # סבולת יחסית למבט משיק (רצפה 13.53 מול תחתית 13.5)
def bbox(o):
    v = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in v) for i in range(3)]), Vector([max(p[i] for p in v) for i in range(3)])

# ---- גופן ----
def find_font():
    """מחזיר (גופן ראשי, גופן משני, ריווח). Vilna: Bold/Medium (לעולם לא Title, לא hollow), ריווח 0.2."""
    if FONT: return FONT, FONT, float(TRK or (0.2 if 'vilna' in FONT.lower() else 0))
    for d in [os.path.join(ROOT, 'work', 'fonts'), os.path.join(os.getcwd(), 'work', 'fonts'), os.path.expanduser('~/.fonts'),
              '/usr/share/fonts', '/usr/local/share/fonts']:
        if not os.path.isdir(d): continue
        fs = [f for f in glob.glob(d + '/**/*', recursive=True) if 'vilna' in os.path.basename(f).lower()
              and 'title' not in os.path.basename(f).lower() and 'hollow' not in os.path.basename(f).lower() and f.lower().endswith(('.ttf', '.otf'))]
        def pick(*prefs):
            for pref in prefs:
                c = sorted(f for f in fs if pref in os.path.basename(f).lower() and (pref != 'bold' or 'extrabold' not in os.path.basename(f).lower()))
                if c: return c[0]
        if fs:
            main = pick('bold', 'extrabold', 'medium', 'regular', ''); sub = pick('medium', 'regular', 'bold', '')
            return main, sub, float(TRK or 0.2)
    dj = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    return dj, dj, float(TRK or 0)
FPATH, FPATH2, TRACK = find_font()
SZ = max(11, int(H / 26)); F1 = ImageFont.truetype(FPATH, SZ); F2 = ImageFont.truetype(FPATH2, int(SZ * 0.78))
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
def face_edges(mn, mx, ax, n=8):
    # גיבוי (T-138): כשאף אחת מארבע פינות התיבה לא בפריים (רכיב ארוך כמו הדוכן או עזרת ישראל) – קווי מידה על פני
    # התיבה עצמם, בנקודות ביניים לאורך הציר האחר. רק כגיבוי, כי בגוף שאינו תיבתי (כבש) פני התיבה אינם משטח אמיתי.
    o = [i for i in range(3) if i != ax]; out = []
    for k in (0, 1):
        A, B = o[k], o[1 - k]
        for t in range(1, n):
            u = mn[A] + (mx[A] - mn[A]) * t / n
            for w in (mn[B], mx[B]):
                p = Vector(mn); p[A] = u; p[B] = w; q = Vector(p); p[ax] = mn[ax]; q[ax] = mx[ax]; out.append((p, q))
    return out

ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov); placed = []; report = []; res = []
for L in CATALOG:
    o = bpy.data.objects.get(L['obj'])
    if not o: report.append('SKIP missing ' + L['obj']); res.append(dict(status='SKIP', id=L.get('id'), text=L['text'], src=L['src'])); continue
    mn, mx = bbox(o); ax = AX[L['axis']]
    if L.get('lo_obj'):
        o2 = bpy.data.objects.get(L['lo_obj'])
        if not o2: report.append('SKIP missing ' + L['lo_obj']); res.append(dict(status='SKIP', id=L.get('id'), text=L['text'], src=L['src'])); continue
        mn[ax] = max(mn[ax], bbox(o2)[1][ax])
    meas = mx[ax] - mn[ax]; ok = abs(meas - L['want']) <= L.get('tol', 0.05)
    best = None; face = False
    for cands in (edges(mn, mx, ax), face_edges(mn, mx, ax)):
        for p, q in cands:
            P, Q = proj(p), proj(q)
            if not (inframe(P) and inframe(Q)): continue
            vp, vq = visible(p), visible(q); ln = ((P[0] - Q[0]) ** 2 + (P[1] - Q[1]) ** 2) ** .5
            sc_ = (vp + vq) * 10000 + ln
            if not (vp or vq) and not SHOWHID: continue   # קצה מוסתר לגמרי (למשל ההיכל מאחורי האולם) – לא מסמנים
            if face and not (vp and vq): continue          # קו על פני התיבה – רק כששני קצותיו נראים בפועל
            if ln > 25 and (best is None or sc_ > best[0]): best = (sc_, P, Q, vp and vq)
        if best: break
        face = True
    if not best:
        report.append('OFF  %s (%s) not in frame / fully hidden' % (L['text'], L['obj'].split('__')[0]))
        res.append(dict(status='OFF', id=L.get('id'), text=L['text'], src=L['src'], measured=round(meas, 3), want=round(L['want'], 3), ok=ok)); continue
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
    res.append(dict(status='OK' if ok else 'BAD', id=L.get('id'), text=L['text'], src=L['src'], measured=round(meas, 3), want=round(L['want'], 3), hidden=not seen, face=face))
    report.append('%s %s | measured %.3f want %.3f | %s%s' % ('OK  ' if ok else 'BAD ', L['text'], meas, L['want'], L['src'], ('' if seen else ' (hidden edge)') + (' (face edge)' if face else '')))

out = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); out.save(OUT, quality=93)
if JSONOUT:
    json.dump(dict(name=NAME, img=IMG, out=OUT, font=FPATH, font2=FPATH2, tracking=TRACK, labels=res), open(JSONOUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('font:', FPATH, '+', os.path.basename(FPATH2), 'tracking', TRACK, '| bidi' if get_display else '| manual reversal')
for r in report: print(r)
print('WROTE', OUT)
