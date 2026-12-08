# T-191 – חישוב אוטומטי של הנקודות החמות לנגן הטריילר מתוך המודל.
# לכל שוט בטריילר (shots/trailer_v14_titles.json → מצלמות ב-shots/trailer_v14.json) מציב את המצלמה כמו tools/render_frames.py,
# דוגם נקודות על פני כל אובייקט שיש לו ערך (entries/*.json שדה model_objects + מיפוי משלים למקומות שעוד אין להם ערך),
# מטיל כל נקודה למסך (bpy_extras.object_utils.world_to_camera_view), בודק הסתרה ב-ray_cast מהמצלמה,
# ומציב את הנקודה החמה על הנקודה הנראית הקרובה לחציון הנקודות הנראות. מתקן את הזום האיטי של build_trailer (1.0→1.07).
# פלט: player/hotspots_auto.json באותו פורמט כמו player/hotspots.json, ודוח סטייה מול הידני.
# הרצה: python3 -I tools/hotspots_from_model.py [--blend /home/claude/temple-render/work/model.blend] [--repo .]
import sys, os, json, glob, re, math, statistics
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
REPO = os.path.abspath(arg('--repo', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))
BLEND = arg('--blend', '/home/claude/temple-render/work/model.blend')
TITLES = os.path.join(REPO, arg('--titles', 'shots/trailer_v14_titles.json'))
SHOTS = os.path.join(REPO, arg('--shots', 'shots/trailer_v14.json'))
MANUAL = os.path.join(REPO, 'player/hotspots.json')
OUT = os.path.join(REPO, arg('--out', 'player/hotspots_auto.json'))
W, H, FPS, SD = 1280, 720, 25, 5.5
# חלונות הזמן בתוך חלון של 5.5 שניות – כמו בידני (פריים A, מעבר, פריים B)
WIN = [(0.2, 2.7), (2.9, 5.4)]
SAFE = (0.03, 0.97, 0.05, 0.86)          # x0,x1,y0,y1 – לא על פס הפקדים של הנגן ולא בשוליים
MIN_EXT, MAX_PER, MIN_SEP = 0.045, 5, 0.09   # גודל נראה מינימלי (שורש שטח המסגרת), מספר נקודות לחלון, מרחק מינימלי
PASS_THROUGH = re.compile(r'^(smoke_column|part__|menorah_flames|fire__flames)')  # שקופים – לא מסתירים

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

# מיפוי משלים: מקום בנגן → אובייקטים במודל (קידומות שם). ערך ב-entries/ גובר, חוץ מן המצוין ב-OVERRIDE.
SUPP = {
    'har_habayit': ['hbwall__'], 'azara': ['azara__'], 'heichal': ['bayit__'],
    'shaar_nikanor': ['nikanor__', 'nikanor_door_'], 'ulam': ['ulam__'], 'maltraot': ['malterah_'],
    'gefen_zahav': ['gefen__'], 'pesach_heichal': ['heichalDoor__', 'heichal_door_out_'], 'duchan': ['duchan__'],
    'chut_hasikra': ['sikra__'], 'maarachot': ['fire__logs', 'tapuach_ash_mound', 'fire__ember'],
    'maalot_haulam': ['maalotUlam__'], 'even_hamenorah': ['menorah_even_maalot'],
    'mizbach_hazahav': ['mzahav__'], 'parochet': ['parochet_outer', 'parochet_inner'],
    'kohen': ['@kohen_'],                 # @ = נקודות לאורך גוף כהן (3.5 אמות) מעל כל empty בשם הזה
}
# בערך המנורה רשומה גם האבן שלפניה – לנקודה החמה של המנורה לוקחים את גוף המנורה בלבד
OVERRIDE = {'menorah': ['menorah__', 'menorah_lamps']}

def load_map():
    m, names = {}, {}
    for f in sorted(glob.glob(os.path.join(REPO, 'entries', '*.json'))):
        b = os.path.basename(f)
        if b in ('bundle.json', 'schema.json'): continue
        e = json.load(open(f, encoding='utf-8'))
        if e.get('model_objects'):
            m[e['id']] = list(e['model_objects']); names[e['id']] = e.get('title', e['id'])
    for k, v in SUPP.items(): m.setdefault(k, v)
    m.update(OVERRIDE)
    return m, names

def objs_for(prefixes):
    out = []
    for p in prefixes:
        if p.startswith('@'): continue
        for o in bpy.data.objects:
            if o.type in ('MESH', 'CURVE') and not o.hide_render and (o.name == p or o.name.startswith(p)):
                out.append(o)
    return list(dict.fromkeys(out))

def samples(obj, n=300):
    # נקודות אקראיות (זרע קבוע) על פני המשטח, משוקללות לפי שטח – גם לאובייקט של פאות מעטות וגדולות
    import random
    rnd = random.Random(hash(obj.name) & 0xffff)
    me = obj.evaluated_get(dg).to_mesh(); me.calc_loop_triangles()
    mw = obj.matrix_world
    tris = [[mw @ me.vertices[i].co for i in t.vertices] for t in me.loop_triangles]
    obj.evaluated_get(dg).to_mesh_clear()
    if not tris: return []
    area = [((b - a).cross(c - a)).length / 2 for a, b, c in tris]; tot = sum(area) or 1
    cum, acc = [], 0
    for x in area: acc += x / tot; cum.append(acc)
    import bisect
    pts = []
    for _ in range(n):
        a, b, c = tris[min(bisect.bisect_left(cum, rnd.random()), len(tris) - 1)]
        u, v = rnd.random(), rnd.random()
        if u + v > 1: u, v = 1 - u, 1 - v
        pts.append(a + (b - a) * u + (c - a) * v)
    return pts

def visible(cam_loc, p, own):
    d = p - cam_loc; dist = d.length; dr = d.normalized(); org = cam_loc.copy()
    for _ in range(6):
        hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, org, dr, distance=dist + 0.5)
        if not hit: return True
        hd = (loc - cam_loc).length
        if hd >= dist - max(0.35, dist * 0.004): return True
        nm = ob.original.name if ob else ''
        if nm in own: return True
        if PASS_THROUGH.match(nm): org = loc + dr * 0.05; continue
        return False
    return True

def place_camera(sh):
    if 'marker' in sh:
        f0, f1 = [(mm[0], marks[i + 1][0] if i + 1 < len(marks) else sc.frame_end + 1)
                  for i, mm in enumerate(marks) if mm[1] == sh['marker']][0]
        sc.frame_set(f0 + int(float(sh.get('at', 0)) * (f1 - f0 - 1)))
        sc.camera = bpy.data.objects[sh['marker']]
    else:
        sc.frame_set(int(sh.get('frame', sc.frame_current)))
        kc.location = sh['loc']
        kc.rotation_euler = (Vector(sh['target']) - Vector(sh['loc'])).to_track_quat('-Z', 'Y').to_euler()
        cd.lens = sh.get('lens', 35); sc.camera = kc
    bpy.context.view_layer.update()

def project(cam, pts, own, zoom):
    cl = cam.matrix_world.translation
    inframe, vis = 0, []
    for p in pts:
        c = world_to_camera_view(sc, cam, p)
        if c.z <= 0: continue
        x = 0.5 + (c.x - 0.5) * zoom; y = 0.5 + ((1 - c.y) - 0.5) * zoom
        if not (SAFE[0] <= x <= SAFE[1] and SAFE[2] <= y <= SAFE[3]): continue
        inframe += 1
        if visible(cl, p, own): vis.append((x, y))
    return inframe, vis

def extent(vis):
    dx = max(v[0] for v in vis) - min(v[0] for v in vis); dy = max(v[1] for v in vis) - min(v[1] for v in vis)
    return max(math.sqrt(dx * dy), 0.4 * dy)   # כהן: קו אנכי – לפי הגובה

def anchor(vis):
    mx = statistics.median(v[0] for v in vis); my = statistics.median(v[1] for v in vis)
    return min(vis, key=lambda v: (v[0] - mx) ** 2 + (v[1] - my) ** 2)

bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
for o in bpy.data.objects:
    if o.hide_render: o.hide_viewport = True
marks = sorted([(mm.frame, mm.name) for mm in sc.timeline_markers])
cd = bpy.data.cameras.new('hs_cam'); kc = bpy.data.objects.new('hs_cam', cd); sc.collection.objects.link(kc)
dg = bpy.context.evaluated_depsgraph_get()

MAP, NAMES = load_map()
manual = json.load(open(MANUAL, encoding='utf-8'))
cams = {s['name']: s for s in json.load(open(SHOTS, encoding='utf-8'))}
titles = json.load(open(TITLES, encoding='utf-8'))

hot, covered, log = [], [], []
for t0, a, b, *_ in titles:
    covered.append(t0)
    for wi, name in enumerate((a, b)):
        place_camera(cams[name]); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera
        win = []
        w0, w1 = WIN[wi]; zoom = 1.0 + 0.07 * ((w0 + w1) / 2) / SD
        for hid, prefs in MAP.items():
            cands = []
            if any(p.startswith('@') for p in prefs):
                emp = [o for o in bpy.data.objects if o.type == 'EMPTY' and any(o.name.startswith(p[1:]) for p in prefs if p.startswith('@'))]
                for e in emp:
                    base = e.matrix_world.translation
                    pts = [base + Vector((0, 0, z)) for z in (0.6, 1.2, 1.8, 2.4, 3.0)]
                    own = {o.name for o in bpy.data.objects if 'kohen' in o.name}
                    fr, vis = project(cam, pts, own, zoom)
                    if len(vis) >= 3: cands.append((len(vis), fr, vis))
            else:
                obs = objs_for(prefs)
                if not obs: continue
                pts = [p for o in obs for p in samples(o, max(60, 400 // len(obs)))]
                fr, vis = project(cam, pts, {o.name for o in obs}, zoom)
                if fr and len(vis) >= 6 and len(vis) / fr >= 0.08: cands.append((len(vis), fr, vis))
            if not cands: continue
            nv, fr, vis = max(cands, key=lambda c: extent(c[2]))   # בין כמה כהנים – הגדול שבהם
            x, y = anchor(vis)
            ext = extent(vis)
            if ext < MIN_EXT: continue
            score = ext * (1.3 if hid in NAMES else 1.0)
            win.append({'id': hid, 't0': round(t0 + w0, 2), 't1': round(t0 + w1, 2), 'x': round(x, 3), 'y': round(y, 3),
                        'shot': name, 'vis': round(nv / max(fr, 1), 2), 'size': round(ext, 3), '_s': score})
        # לכל היותר MAX_PER נקודות בחלון, הגדולות קודם, ובלי שתי נקודות צמודות
        keep = []
        for h in sorted(win, key=lambda h: -h['_s']):
            if len(keep) >= MAX_PER: break
            if any(math.hypot((h['x'] - k['x']) * 16 / 9, h['y'] - k['y']) < MIN_SEP for k in keep): continue
            keep.append(h)
        for h in keep: h.pop('_s'); hot.append(h)
        print('shot', t0, name, sum(1 for h in hot if h['shot'] == name), flush=True)

# ערכים שאין להם עדיין מטא בידני – שם מן הערך
ent = dict(manual['entries'])
for h in hot:
    if h['id'] not in ent: ent[h['id']] = {'name': NAMES.get(h['id'], h['id']), 'measures': []}

# השוואה מול הידני: לכל נקודה ידנית – הנקודה האוטומטית של אותו מקום באותו חלון
dev, missing, extra = [], [], []
for m in manual['hotspots']:
    if not any(c <= m['t0'] < c + SD for c in covered): continue
    a = [h for h in hot if h['id'] == m['id'] and abs(h['t0'] - m['t0']) < 0.35]
    if not a: missing.append((m['id'], m['t0'])); continue
    d = math.hypot((a[0]['x'] - m['x']) * W, (a[0]['y'] - m['y']) * H); dev.append((round(d), m['id'], m['t0']))
for h in hot:
    if not any(m['id'] == h['id'] and abs(h['t0'] - m['t0']) < 0.35 for m in manual['hotspots']): extra.append((h['id'], h['t0']))
dd = sorted(x[0] for x in dev)
report = {'compared': len(dev), 'median_px': dd[len(dd) // 2] if dd else None, 'mean_px': round(sum(dd) / len(dd)) if dd else None,
          'within_80px': sum(1 for x in dd if x <= 80), 'worst': sorted(dev, reverse=True)[:8],
          'missing_in_auto': missing, 'new_in_auto': extra}
out = {'_doc': 'T-191 – נקודות חמות שחושבו אוטומטית מן המודל (tools/hotspots_from_model.py). x,y יחסיים לפריים המלא (0..1), כולל תיקון הזום של build_trailer. '
               'הנגן משתמש בהן בשוטים שב-covered_t0, ובשאר החלונות (למשל 45.5 מן הטריילר הבסיסי) – בנקודות הידניות שב-hotspots.json.',
       'video': manual['video'], 'version': manual['version'], 'source_model': open(os.path.join(REPO, 'models/VERSION')).read().strip() if os.path.exists(os.path.join(REPO, 'models/VERSION')) else '',
       'covered_t0': covered, 'shots': manual['shots'], 'entries': ent, 'hotspots': hot, 'compare_manual': report}
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(report, ensure_ascii=False))
print('hotspots', len(hot), '->', OUT)
