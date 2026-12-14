#!/usr/bin/env python3
# shot_figures.py – T-1521 (הממציא, סבב תחנה 14, 14.12.2026): "האמת מן המודל" על הדמויות שבפריים של כל שוט.
# פותח את המודל לקריאה בלבד (אינו נשמר), מעמיד את הסצנה במצב השוט (אותן הסתרות ודמויות זמניות של render_frames),
# מטיל כל דמות (כהן / לוי / ישראל) אל מצלמת השוט, ובודק בהטלת קרניים כמה ממנה באמת נראה. בלי רינדור.
# פלט: <תיקיית הפלט>/<שם השוט>_figures.json – לכל דמות: תיבה בפריים (שברים 0–1), גובה בשברי הפריים, שיעור הנקודות שבתוך
# הפריים, שיעור הנקודות הגלויות (לא מוסתרות), "seen" (נראית בפועל), "cut" (חתוכה בשפת הפריים), תנוחה (birkat), מרחק.
#
# למה: shot_claim_check (C1) מוצא דמות בפריים לפי צבע וצורה בלבד, והכיסוי שלו לא נמדד מעולם מול אמת (T-1521); ו-C2 מסמן
# "עצם לא צפוי" גם כשהוא דמות שהשוט התכוון אליה ונחתכה בשפה (T-1520). כאן האמת באה מן המודל: כמה דמויות יש בפריים והיכן.
# shot_claim_check --figures <תיקייה> קורא את הקבצים האלה: (א) מודד את כיסוי C1; (ב) שוט שהוצהר ריק ובמודל נראית בו דמות –
# אזהרה C1m (מן המודל, לא מן הצבע); (ג) עצם חתוך בשפה שהוא דמות מן המודל – INFO ולא WARN.
# בכל קובץ גם "objmap": רשת גסה (96×54) של שם עצם המודל שהקרן הראשונה פוגעת בו בכל משבצת – כך shot_claim_check יודע **מהו**
# העצם ש-C2 סימן (names_in_box), בלי ריצה שנייה. --identify <דוח json של shot_claim_check>: אותו זיהוי ברשת צפופה (7×7 לתיבה).
#
# מהי "דמות": מופע (EMPTY עם instance_collection) של אוסף ששמו מתחיל ב-kohen / levi / yisrael / goref, שאינו מוסתר לרינדור
# במצב השוט, וכן דמויות "figures" הזמניות של השוט. "נראית" (seen): לפחות SEEN_MIN (12%) מנקודות הדגימה שלה גם בתוך הפריים
# וגם גלויות, וגובה התיבה לפחות MIN_H (1.5%) מגובה הפריים.
#
# גבולות (ביושר):
#   - מצב השוט מועתק מ-render_frames (hide / show / hide_at_night / hide_except / neger / chor_bartenura / figures / place /
#     xform / doors / cut – עותק זמני של הרשת בזיכרון, כמו שם; המכסה "cap" של החתך אינו נבנה). אם render_frames ישתנה – לעדכן כאן.
#   - שוט marker נתמך (מצלמת הסמן); שוט pano או ortho – מדולג ונרשם (skipped).
#   - "גלוי" הוא גאומטרי בלבד: דמות בצל עמוק או שרופה באור נספרת כנראית. אין כאן מדידת אור.
#   - אין כאן טענה הלכתית. הכלי רק מדווח היכן בפריים עומדות הדמויות שבמודל; "אין דמות באולם/בהיכל" (M077 – מקורו פתוח, T-1306)
#     נבדק ב-shot_audit סעיף 9, לא כאן.
#
# שימוש: python -I tools/shot_figures.py --blend work/model.blend --shots shots/v86_station13.json --out work/out/figs
#            [--only שם,שם] [--w 960 --h 540] [--identify report.json]
# קוד יציאה: 0; 2 על שורת פקודה/קובץ שוטים לא תקינים. החלק הטהור (הטלה, תיבות) נבדק ב-tools/test_shot_figures.py בלי המודל.
import os, sys, json, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SENSOR = 36.0                 # מ"מ, sensor_fit AUTO – כמו מצלמת render_frames וכמו blender_depth.ray_depth
FIG_PREFIX = ('kohen', 'levi', 'yisrael', 'goref')
SEEN_MIN = 0.12               # שיעור מזערי של נקודות הדמות שגם בפריים וגם גלויות
MIN_H = 0.015                 # גובה מזערי של תיבת הדמות (שברי גובה הפריים) כדי להיחשב נראית
OCC_TOL = 0.25                # אמות: פגיעה במרחק זה מן הנקודה נחשבת פגיעה בדמות עצמה
OBJMAP = (96, 54)             # רשת זיהוי העצמים (משבצות)
MAX_PTS = 90                  # נקודות דגימה לדמות (לבדיקת הנראות)
SCENE_FRAME = {'dawn': 961, 'morning': 8641, 'noon': 10801, 'sunset': 13700, 'night': 1}    # כמו render_frames


# ---------- החלק הטהור (בלי bpy) ----------
def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def _norm(a):
    n = math.sqrt(_dot(a, a))
    if n < 1e-12: raise ValueError('וקטור אפס')
    return (a[0] / n, a[1] / n, a[2] / n)


def cam_from_look(loc, target, lens, w=960, h=540):
    """מצלמה חופשית (loc/target/lens) ← dict: loc, fwd, right, up, hw, hh. כמו to_track_quat('-Z','Y'): ה"למעלה" נוטה אל +Z."""
    fwd = _norm(_sub(target, loc))
    if abs(fwd[2]) > 0.99999: right = (1.0, 0.0, 0.0) if fwd[2] < 0 else (-1.0, 0.0, 0.0)   # מבט אנכי – כמו Blender
    else: right = _norm(_cross(fwd, (0.0, 0.0, 1.0)))
    up = _cross(right, fwd)
    hw = SENSOR / 2.0 / float(lens)
    return dict(loc=tuple(float(x) for x in loc), fwd=fwd, right=right, up=up, hw=hw, hh=hw * h / float(w))


def cam_from_axes(loc, right, up, fwd, lens, w=960, h=540):
    hw = SENSOR / 2.0 / float(lens)
    return dict(loc=tuple(loc), fwd=_norm(fwd), right=_norm(right), up=_norm(up), hw=hw, hh=hw * h / float(w))


def project(cam, p):
    """נקודת עולם ← (u, v, z): u,v שברי הפריים (0,0 = שמאל-למעלה), z מרחק לאורך ציר המצלמה. None אם מאחורי המצלמה."""
    d = _sub(p, cam['loc']); z = _dot(d, cam['fwd'])
    if z <= 0.05: return None
    return ((_dot(d, cam['right']) / z / cam['hw'] + 1) / 2.0, (1 - _dot(d, cam['up']) / z / cam['hh']) / 2.0, z)


def ray_dir(cam, u, v):
    """שברי הפריים ← כיוון הקרן בעולם (מנורמל)."""
    a = (2 * u - 1) * cam['hw']; b = (1 - 2 * v) * cam['hh']
    f, r, up = cam['fwd'], cam['right'], cam['up']
    return _norm((f[0] + r[0] * a + up[0] * b, f[1] + r[1] * a + up[1] * b, f[2] + r[2] * a + up[2] * b))


def figure_record(cam, pts, visible=None):
    """נקודות הדמות בעולם (+ לכל נקודה אם גלויה) ← רשומת הדמות. visible=None: בלי בדיקת הסתרה (הכול גלוי)."""
    n = len(pts)
    pr = [project(cam, p) for p in pts]
    front = [q for q in pr if q is not None]
    if not front: return dict(box=None, box_full=None, h_frac=0.0, in_frame=0.0, visible=0.0, seen_frac=0.0, seen=False, cut=False, dist=None)
    us = [q[0] for q in front]; vs = [q[1] for q in front]
    full = [min(us), min(vs), max(us), max(vs)]
    inf = [i for i, q in enumerate(pr) if q is not None and 0 <= q[0] <= 1 and 0 <= q[1] <= 1]
    vis_in = [i for i in inf if visible is None or visible[i]]
    box = [max(0.0, full[0]), max(0.0, full[1]), min(1.0, full[2]), min(1.0, full[3])]
    if box[2] <= box[0] or box[3] <= box[1]: box = None
    h_frac = (box[3] - box[1]) if box else 0.0
    in_frame = len(inf) / float(n); seen_frac = len(vis_in) / float(n)
    behind = len(front) < n
    cut = bool(box) and (behind or full[0] < 0 or full[1] < 0 or full[2] > 1 or full[3] > 1) and in_frame > 0
    return dict(box=[round(x, 4) for x in box] if box else None, box_full=[round(x, 4) for x in full], h_frac=round(h_frac, 4),
                in_frame=round(in_frame, 3), visible=round(len(vis_in) / float(len(inf)), 3) if inf else 0.0,
                seen_frac=round(seen_frac, 3), seen=bool(seen_frac >= SEEN_MIN and h_frac >= MIN_H), cut=bool(cut),
                dist=round(sum(q[2] for q in front) / len(front), 2))


def names_in_box(objmap, box, top=4):
    """objmap (מן הקובץ) + תיבה בשברים ← [[שם עצם, שיעור המשבצות], ...] מן הגדול לקטן. משבצת נספרת אם מרכזה בתיבה (ולפחות אחת)."""
    if not objmap or not box: return []
    gw, gh = int(objmap['w']), int(objmap['h']); names = objmap['names']; idx = objmap['idx']
    cells = [(i, j) for j in range(gh) for i in range(gw) if box[0] <= (i + 0.5) / gw <= box[2] and box[1] <= (j + 0.5) / gh <= box[3]]
    if not cells:
        cells = [(min(gw - 1, max(0, int((box[0] + box[2]) / 2 * gw))), min(gh - 1, max(0, int((box[1] + box[3]) / 2 * gh))))]
    cnt = {}
    for i, j in cells:
        row = idx[j]
        if isinstance(row, str): row = idx[j] = [int(t) for t in row.split()]      # בקובץ – שורה כמחרוזת (קובץ קצר)
        k = row[i]; nm = names[k] if 0 <= k < len(names) else '(שמיים)'
        cnt[nm] = cnt.get(nm, 0) + 1
    return [[k, round(c / float(len(cells)), 2)] for k, c in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[:top]]


def fig_kind(coll_name):
    c = (coll_name or '').lower()
    if c.startswith('kohen_birkat_tmp'): return 'kohen'
    for p in FIG_PREFIX:
        if c.startswith(p): return 'kohen' if p == 'goref' else p
    return None


def summarize(figs):
    seen = [f for f in figs if f.get('seen')]
    by = {}
    for f in seen: by[f['kind']] = by.get(f['kind'], 0) + 1
    return dict(figures_in_scene=len(figs), seen=len(seen), seen_by_kind=by, cut_seen=sum(1 for f in seen if f.get('cut')))


def load_shots(path):
    d = json.load(open(path, encoding='utf-8'))
    shots = d.get('shots') if isinstance(d, dict) else d
    if not isinstance(shots, list): raise ValueError('קובץ השוטים אינו רשימת שוטים: %s' % path)
    return [s for s in shots if isinstance(s, dict) and s.get('name')]


# ---------- החלק שב-Blender ----------
def _coll_objs(c):
    for o in c.objects: yield o
    for ch in c.children: yield from _coll_objs(ch)


def apply_shot_state(bpy, sc, sh):
    """מצב השוט כמו ב-render_frames (הסתרות, הצגות, דמויות זמניות, place). מחזיר פונקציית שחזור."""
    from mathutils import Vector, Matrix
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    hidden = [o for o in bpy.data.objects if sh.get('hide') and o.name.startswith(tuple(sh['hide'])) and not o.hide_render]
    if sh.get('scene_time') == 'night' and not sh.get('crowd_at_night'):
        hidden += [o for c in bpy.data.collections if c.get('hide_at_night') for o in _coll_objs(c) if not o.hide_render and o not in hidden]
    if sh.get('scene_time'):
        hidden += [o for c in bpy.data.collections if c.get('hide_except') is not None and sh['scene_time'] not in list(c['hide_except'])
                   and c.name not in sh.get('keep_colls', []) for o in _coll_objs(c) if not o.hide_render and o not in hidden]
    for o in hidden: o.hide_render = True
    shown = [o for o in bpy.data.objects if sh.get('show') and o.name.startswith(tuple(sh['show'])) and o.hide_render]
    for o in shown: o.hide_render = False
    if sh.get('doors') and float(sh['doors'].get('in', 1.0)) == 0.0 and sh.get('neger', True):
        ng = [o for o in bpy.data.objects if o.name.startswith('neger_v75') and o.hide_render and o not in shown]
        for o in ng: o.hide_render = False
        shown += ng
    if sh.get('chor_bartenura'):
        cb = [o for o in bpy.data.objects if o.name.startswith('pishpash_N_chor_bartenura') and o.hide_render and o not in shown]
        for o in cb: o.hide_render = False
        shown += cb
    temp = []
    for fg in sh.get('figures', []):
        col = bpy.data.collections.get(fg['coll'])
        if col is None: raise SystemExit('figures: אין אוסף %r' % fg['coll'])
        if fg.get('pose') == 'birkat':
            import birkat_pose as BP
            col = BP.posed_collection(col)
        x, y = fg['loc'][0], fg['loc'][1]
        if len(fg['loc']) > 2: z = fg['loc'][2]
        else:
            hit = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, 200.0)), Vector((0, 0, -1)))
            z = hit[1].z if hit[0] else 16.0
        e = bpy.data.objects.new('tmpfig_%s_%d' % (sh['name'], len(temp)), None)
        e.instance_type = 'COLLECTION'; e.instance_collection = col
        e.location = (x, y, z); e.rotation_euler = (0, 0, math.radians(float(fg.get('rot', 90))))
        e['pose'] = str(fg.get('pose') or ''); e['coll0'] = str(fg['coll'])
        sc.collection.objects.link(e); temp.append(e)
    placed = []
    for pl in sh.get('place', []):
        for o in [o for o in bpy.data.objects if o.name.startswith(pl['prefix'])]:
            placed.append((o, o.matrix_basis.copy())); o.matrix_basis = Matrix.Translation(Vector(pl['delta'])) @ o.matrix_basis
    swapped = []
    xf = list(sh.get('xform', []))
    if sh.get('doors') and sc.get('heichal_door_hinges_v74'):
        for k, hg in json.loads(sc['heichal_door_hinges_v74']).items():
            pp = float(sh['doors'].get(k.split('_')[0], 1.0))
            if pp < 1.0: xf.append(dict(object=hg['object'], pivot=hg['pivot'], deg=hg['closed_deg'] * (1.0 - pp), region=hg.get('region')))
    xmesh = {}
    for x in xf:
        o = bpy.data.objects[x['object']]
        if o.name not in xmesh:
            xmesh[o.name] = o.data; o.data = o.data.copy()
        m = o.data; mw = o.matrix_world; inv = mw.inverted()
        a = math.radians(float(x['deg'])); ca, sa = math.cos(a), math.sin(a); px, py = x['pivot']; rg = x.get('region')
        for v in m.vertices:
            wv = mw @ v.co
            if rg and not all(rg[0][i] <= wv[i] <= rg[1][i] for i in range(3)): continue
            dx, dy = wv.x - px, wv.y - py
            v.co = inv @ Vector((px + dx * ca - dy * sa, py + dx * sa + dy * ca, wv.z))
        m.update()
    for n, d in xmesh.items(): swapped.append((bpy.data.objects[n], d))
    if 'cut' in sh:
        import bmesh
        cz = float(sh['cut']['z']); pre = tuple(sh['cut']['prefix'])
        for o in bpy.data.objects:
            if o.type != 'MESH' or not o.name.startswith(pre) or o.hide_render: continue
            bm = bmesh.new(); bm.from_mesh(o.data); inv = o.matrix_world.inverted()
            co = inv @ Vector((0, 0, cz)); no = (inv.to_3x3().transposed() @ Vector((0, 0, 1))).normalized()
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
            m = o.data.copy(); bm.to_mesh(m); bm.free(); swapped.append((o, o.data)); o.data = m
    for o in bpy.data.objects:                       # ray_cast רואה את מה שגלוי בתצוגה – כמו blender_depth._vis_for_shot
        try: o.hide_set(bool(o.hide_render))
        except Exception: pass
    bpy.context.view_layer.update()

    def restore():
        for o, d in reversed(swapped): m = o.data; o.data = d; bpy.data.meshes.remove(m)
        for o, m in placed: o.matrix_basis = m
        for e in temp: bpy.data.objects.remove(e, do_unlink=True)
        for o in hidden: o.hide_render = False
        for o in shown: o.hide_render = True
    return restore


def shot_camera(bpy, sc, sh, w, h):
    """← (cam, סיבת דילוג או None)."""
    if sh.get('pano'): return None, 'pano'
    if 'ortho_scale' in sh: return None, 'ortho'
    if 'marker' in sh:
        ob = bpy.data.objects.get(sh['marker'])
        if ob is None or ob.type != 'CAMERA': return None, 'אין מצלמת סמן %r' % sh['marker']
        marks = sorted((m.frame, m.name) for m in sc.timeline_markers)
        rng = [(m[0], marks[i + 1][0] if i + 1 < len(marks) else sc.frame_end + 1) for i, m in enumerate(marks) if m[1] == sh['marker']]
        if rng: sc.frame_set(rng[0][0] + int(float(sh.get('at', 0)) * (rng[0][1] - rng[0][0] - 1)))
        M = ob.matrix_world; R = M.to_3x3()
        col = lambda i, s=1.0: (s * R[0][i], s * R[1][i], s * R[2][i])
        return cam_from_axes(tuple(M.translation), col(0), col(1), col(2, -1.0), ob.data.lens, w, h), None
    if 'loc' not in sh or 'target' not in sh: return None, 'אין loc/target'
    sc.frame_set(int(sh.get('frame', SCENE_FRAME.get(sh.get('scene_time'), sc.frame_current))))
    lens = float(sh['lens']) if isinstance(sh.get('lens'), (int, float)) else float(sh.get('focal', 35))
    return cam_from_look(sh['loc'], sh['target'], lens, w, h), None


def cast(sc, dg, origin, direction, maxd):
    """← (פגע?, מרחק, שם העצם)."""
    from mathutils import Vector
    o = Vector(origin)
    hit, p, _n, _i, ob, _m = sc.ray_cast(dg, o, Vector(direction), distance=maxd)
    if not hit: return False, None, ''
    return True, (p - o).length, (getattr(ob, 'original', ob).name if ob is not None else '')


def collect_figures(bpy, dg):
    """← {שם ה-EMPTY: dict(kind, coll, pose, pts=np.array N×3 בעולם)} לכל דמות שאינה מוסתרת."""
    import numpy as np
    out = {}
    for ins in dg.object_instances:
        if not ins.is_instance or ins.parent is None or ins.object.type != 'MESH': continue
        par = ins.parent.original
        if par.type != 'EMPTY' or par.instance_collection is None or par.hide_render: continue
        kind = fig_kind(par.get('coll0') or par.instance_collection.name)
        if kind is None: continue
        me = ins.object.data; nv = len(me.vertices)
        if nv == 0: continue
        co = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        co = co[::max(1, nv // 160)]
        M = np.array(ins.matrix_world, np.float64)
        w = co @ M[:3, :3].T + M[:3, 3]
        r = out.setdefault(par.name, dict(kind=kind, coll=str(par.get('coll0') or par.instance_collection.name),
                                          pose=str(par.get('pose') or ''), parts=[]))
        r['parts'].append(w)
    for r in out.values():
        r['pts'] = np.vstack(r.pop('parts'))
    return out


def figures_for_shot(bpy, sc, sh, w=960, h=540):
    import numpy as np
    cam, skip = shot_camera(bpy, sc, sh, w, h)
    if cam is None: return dict(shot=sh['name'], skipped=skip, figures=[], summary=summarize([]))
    restore = apply_shot_state(bpy, sc, sh)
    try:
        dg = bpy.context.evaluated_depsgraph_get()
        figs = []
        for name, r in sorted(collect_figures(bpy, dg).items()):
            P = r['pts']; step = max(1, len(P) // MAX_PTS); S = P[::step]
            # התיבה – מכל הנקודות; הנראות – מן הדגימה
            full = figure_record(cam, [tuple(p) for p in P])
            vis = []
            for p in S:
                q = project(cam, tuple(p))
                if q is None or not (0 <= q[0] <= 1 and 0 <= q[1] <= 1): vis.append(False); continue
                d = _sub(tuple(p), cam['loc']); dist = math.sqrt(_dot(d, d))
                hit, hd, _nm = cast(sc, dg, cam['loc'], _norm(d), dist)
                vis.append((not hit) or hd >= dist - OCC_TOL)
            rec = figure_record(cam, [tuple(p) for p in S], vis)
            rec['box'] = full['box']; rec['box_full'] = full['box_full']; rec['h_frac'] = full['h_frac']
            rec['cut'] = bool(full['cut']); rec['seen'] = bool(rec['seen_frac'] >= SEEN_MIN and full['h_frac'] >= MIN_H)
            rec.update(name=name, kind=r['kind'], coll=r['coll'], pose=r['pose'])
            figs.append(rec)
        names = []; ix = {}; idx = []
        for j in range(OBJMAP[1]):
            row = []
            for i in range(OBJMAP[0]):
                hit, _d, nm = cast(sc, dg, cam['loc'], ray_dir(cam, (i + 0.5) / OBJMAP[0], (j + 0.5) / OBJMAP[1]), 5000.0)
                if not hit: row.append(-1); continue
                if nm not in ix: ix[nm] = len(names); names.append(nm)
                row.append(ix[nm])
            idx.append(' '.join(str(k) for k in row))
        objmap = dict(w=OBJMAP[0], h=OBJMAP[1], names=names, idx=idx)
    finally:
        restore()
    return dict(shot=sh['name'], size=[w, h], cam=dict(loc=[round(x, 3) for x in cam['loc']], fwd=[round(x, 4) for x in cam['fwd']],
                                                        hw=round(cam['hw'], 5)),
                target=sh.get('target'), lens=sh.get('lens'), figures=figs, summary=summarize(figs), objmap=objmap)


def identify(bpy, sc, sh, boxes, w=960, h=540, grid=7):
    """תיבות בפריים (שברים) ← לכל תיבה: [(שם עצם המודל, שיעור הקרניים)] – מה העצם ש-C2 סימן."""
    cam, skip = shot_camera(bpy, sc, sh, w, h)
    if cam is None: return [dict(box=b, skipped=skip) for b in boxes]
    restore = apply_shot_state(bpy, sc, sh)
    out = []
    try:
        dg = bpy.context.evaluated_depsgraph_get()
        for b in boxes:
            cnt = {}; n = 0
            for j in range(grid):
                for i in range(grid):
                    u = b[0] + (b[2] - b[0]) * (i + 0.5) / grid; v = b[1] + (b[3] - b[1]) * (j + 0.5) / grid
                    hit, _d, nm = cast(sc, dg, cam['loc'], ray_dir(cam, u, v), 5000.0); n += 1
                    cnt[nm if hit else '(שמיים)'] = cnt.get(nm if hit else '(שמיים)', 0) + 1
            out.append(dict(box=b, hits=[[k, round(c / float(n), 2)] for k, c in sorted(cnt.items(), key=lambda kv: -kv[1])[:5]]))
    finally:
        restore()
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv and argv.index(k) + 1 < len(argv) else d
    if '--help' in argv or '-h' in argv or not arg('--shots'):
        for ln in open(os.path.abspath(__file__), encoding='utf-8').read().splitlines()[1:]:
            if not ln.startswith('#'): break
            print(ln[2:] if ln.startswith('# ') else ln[1:])
        return 0 if ('--help' in argv or '-h' in argv) else 2
    blend = arg('--blend', os.path.join(ROOT, 'work', 'model.blend')); out = arg('--out', os.path.join(ROOT, 'work', 'out', 'figs'))
    w, h = int(arg('--w', 960)), int(arg('--h', 540)); only = set((arg('--only') or '').split(',')) - {''}
    try:
        shots = []
        for f in arg('--shots').split(','): shots += load_shots(f)
    except (OSError, ValueError) as e:
        print('FAIL  --shots: %s' % e); return 2
    if only: shots = [s for s in shots if s['name'] in only]
    if not os.path.isfile(blend): print('FAIL  אין מודל: %s' % blend); return 2
    import bpy
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))       # קריאה בלבד – אין כאן save
    sc = bpy.context.scene
    os.makedirs(out, exist_ok=True)
    ident = None
    if arg('--identify'):
        rep = json.load(open(arg('--identify'), encoding='utf-8'))
        ident = {}
        for r in rep.get('frames', []):
            if r.get('shot') and r.get('objects'): ident.setdefault(r['shot'], []).extend(o['box'] for o in r['objects'])
    for sh in shots:
        rep = figures_for_shot(bpy, sc, sh, w, h)
        rep.update(tool='shot_figures', task='T-1521', model=os.path.basename(blend),
                   note='אמת גאומטרית מן המודל; אין טענה הלכתית. "גלוי" אינו "מואר".')
        if ident and ident.get(sh['name']): rep['identified'] = identify(bpy, sc, sh, ident[sh['name']], w, h)
        p = os.path.join(out, sh['name'] + '_figures.json')
        open(p, 'w', encoding='utf-8').write(json.dumps(rep, ensure_ascii=False, indent=1) + '\n')
        s = rep['summary']
        print('%-34s %s' % (sh['name'], ('דולג (%s)' % rep['skipped']) if rep.get('skipped') else
              'דמויות במצב השוט %d; נראות בפריים %d %s; חתוכות בשפה %d' % (
                  s['figures_in_scene'], s['seen'], json.dumps(s['seen_by_kind'], ensure_ascii=False), s['cut_seen'])), flush=True)
        for it in rep.get('identified', []):
            print('     עצם %s ← %s' % (it['box'], ', '.join('%s %.0f%%' % (k, 100 * c) for k, c in it.get('hits', []))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
