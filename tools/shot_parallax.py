#!/usr/bin/env python3
# shot_parallax.py – T-1580 (הממציא, סבב תחנה 14, 14.12.2026): "מד החיוּת" של תנועת מצלמה, ומציע תנועה חיה לשוט קיים – מן המודל.
#
# למה: המטרה העליונה של מיכאל – סרט חי, "לא שקופיות". פריים חווה שמקבל zoompan (התקרבות והזזה דו-ממדית) הוא שקופית: כל
# הפיקסלים זזים יחד. מה שהעין קוראת כ"מצלמה אמיתית" הוא הפרלקסה – הקרוב זז יותר מן הרחוק. הכלי מודד בדיוק את זה, בלי רינדור:
#   1. מטיל קרניים ממצלמת השוט אל המודל (רשת 48×27) ומקבל את נקודות העולם שרואים בפריים.
#   2. לכל תנועת מצלמה מועמדת (דולי פנימה/החוצה, טראק ימין/שמאל, מנוף מעלה/מטה, קשת ימין/שמאל סביב המטרה) מטיל את אותן
#      נקודות למצלמת הסוף, ומתאים לתזוזה את העיוות הדו-ממדי הטוב ביותר (הומוגרפיה: zoompan + סיבוב + פרספקטיבה של משטח).
#   3. "החיוּת" = מה שעיוות דו-ממדי **אינו** מסביר: השארית (אחוזון 90), באחוזים מרוחב הפריים. שארית 0 = שקופית – אפשר היה לזייף
#      את התנועה בדו-ממד; שארית גדולה = עומק אמיתי שרק רינדור של מסלול תלת-ממדי נותן.
#   4. פוסל תנועה שהמצלמה בה מתקרבת לגאומטריה (פחות מ---clearance אמות, ברירת מחדל 1) או עוברת דרך קיר, תנועה שמוציאה את
#      מרכז תיבת הנושא מן הפריים, ובשוט שהוצהר "expect_figures": 0 – תנועה שבסופה נראית דמות (לפי shot_figures).
#   5. --emit: כותב קובץ שוטים (N פריימים לאורך התנועה הטובה ביותר, האטה בקצוות) ש-render_frames מרנדר כמות שהוא – מסלול
#      מצלמה אמיתי במקום zoompan. שאר שדות השוט (hide, doors, lamps_state, חשיפה, הערה) מועתקים בלי שינוי.
#
# הספים (הנחת הכלי – לא כוילו מול עין; T-1583): שארית < 0.3% מרוחב הפריים – "שקופית"; 0.3%–1.5% – "עדין"; מעל 1.5% – "חי".
# גודל התנועה: --move אמות (ברירת מחדל: 6% מן העומק החציוני של הפריים, ולא יותר מ-6 אמות) – תנועה קצרה של שוט בן כמה שניות.
#
# גבולות (ביושר):
#   - מודד גאומטריה בלבד: לא אור, לא אש, לא עשן, לא תנועת דמויות. שוט יכול להיות "חי" בפרלקסה ומת בכל השאר.
#   - הנקודות נדגמות ממצלמת ההתחלה; מה שמתגלה מאחורי עצם בזמן התנועה (חשיפה) אינו נמדד, ושמיים אינם נספרים.
#   - המרווח נבדק בשש קרניים צירי העולם ובכיוון התנועה, בתשע נקודות לאורך המסלול – לא בדיקת התנגשות מלאה.
#   - אין כאן טענה הלכתית. הכלי מזיז מצלמה בלבד ואינו משנה את המודל (נפתח לקריאה בלבד, אינו נשמר). שוט נגזר שומר את הצהרות
#     השוט המקורי; אחרי --emit יש להריץ עליו את shot_audit ואת shot_figures כרגיל (המצלמה זזה – מה שבפריים עשוי להשתנות).
#
# שימוש: python -I tools/shot_parallax.py --blend work/model.blend --shots shots/v86_station13.json [--only שם,שם]
#            [--out work/out/moves] [--move 3.0] [--clearance 1.0] [--emit shots_out.json --frames 24]
# פלט: <out>/<שוט>_moves.json (כל המועמדות, מדורגות) ושורת סיכום לכל שוט. קוד יציאה 0; 2 על שורת פקודה לא תקינה.
# החלק הטהור (שארית הפרלקסה, המועמדות, המסלול) נבדק ב-tools/test_shot_parallax.py בלי המודל.
import os, sys, json, math, copy
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import shot_figures as F

GRID = (48, 27)
FLAT, ALIVE = 0.3, 1.5        # אחוזים מרוחב הפריים (הנחת הכלי)
MOVE_FRAC, MOVE_MAX = 0.06, 6.0
ARC_NAMES = ('arc_right', 'arc_left')
HE = dict(dolly_in='דולי פנימה', dolly_out='דולי החוצה', truck_right='טראק ימינה', truck_left='טראק שמאלה', crane_up='מנוף מעלה',
          crane_down='מנוף מטה', arc_right='קשת ימינה', arc_left='קשת שמאלה')


# ---------- החלק הטהור ----------
def project_pts(cam, P, w=960, h=540):
    """נקודות עולם N×3 ← (uv N×2 ביחידות של רוחב הפריים – u 0..1, v 0..h/w; מסכת "לפני המצלמה")."""
    P = np.asarray(P, np.float64); d = P - np.asarray(cam['loc'])
    z = d @ np.asarray(cam['fwd']); okz = z > 0.05; zs = np.where(okz, z, 1.0)
    u = (d @ np.asarray(cam['right']) / zs / cam['hw'] + 1) / 2.0
    v = (1 - d @ np.asarray(cam['up']) / zs / cam['hh']) / 2.0 * (h / float(w))
    return np.stack([u, v], 1), okz


def similarity_residual(a, b):
    """שתי קבוצות נקודות N×2 ← (שארית לכל נקודה אחרי ה-zoompan הטוב ביותר b ≈ s·R·a + t, קנה המידה s, התזוזה הגולמית לכל נקודה)."""
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64); n = len(a)
    raw = np.hypot(*(b - a).T) if n else np.zeros(0)
    if n < 3: return np.zeros(n), 1.0, raw
    A = np.zeros((2 * n, 4)); A[0::2, 0] = a[:, 0]; A[0::2, 1] = -a[:, 1]; A[0::2, 2] = 1
    A[1::2, 0] = a[:, 1]; A[1::2, 1] = a[:, 0]; A[1::2, 3] = 1
    x, *_ = np.linalg.lstsq(A, b.reshape(-1), rcond=None)
    r = (A @ x - b.reshape(-1)).reshape(-1, 2)
    return np.hypot(r[:, 0], r[:, 1]), float(math.hypot(x[0], x[1])), raw


def homography_residual(a, b):
    """שתי קבוצות נקודות N×2 ← שארית לכל נקודה אחרי העיוות הדו-ממדי הטוב ביותר (הומוגרפיה, DLT מנורמל). סצנה שטוחה או סיבוב
    מצלמה במקומה מוסברים בה לגמרי (שארית 0); רק עומק אמיתי משאיר שארית."""
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64); n = len(a)
    if n < 5: return np.zeros(n)
    def nrm(p):
        c = p.mean(0); sc = math.sqrt(2) / max(1e-12, np.hypot(*(p - c).T).mean())
        T = np.array([[sc, 0, -sc * c[0]], [0, sc, -sc * c[1]], [0, 0, 1]]); return (p - c) * sc, T
    an, Ta = nrm(a); bn, Tb = nrm(b)
    A = np.zeros((2 * n, 9)); x, y, u, v = an[:, 0], an[:, 1], bn[:, 0], bn[:, 1]
    A[0::2, 0] = -x; A[0::2, 1] = -y; A[0::2, 2] = -1; A[0::2, 6] = u * x; A[0::2, 7] = u * y; A[0::2, 8] = u
    A[1::2, 3] = -x; A[1::2, 4] = -y; A[1::2, 5] = -1; A[1::2, 6] = v * x; A[1::2, 7] = v * y; A[1::2, 8] = v
    Hn = np.linalg.svd(A)[2][-1].reshape(3, 3)
    Hm = np.linalg.inv(Tb) @ Hn @ Ta
    q = np.c_[a, np.ones(n)] @ Hm.T; w = np.where(np.abs(q[:, 2]) < 1e-12, 1e-12, q[:, 2])
    return np.hypot(q[:, 0] / w - b[:, 0], q[:, 1] / w - b[:, 1])


def parallax(camA, camB, P, w=960, h=540):
    """← dict: parallax_pct (שארית, אחוזון 90, % מרוחב הפריים), motion_pct (תזוזה גולמית, אחוזון 90), zoom, kept (שיעור הנקודות שנשארו בפריים)."""
    if len(P) == 0: return dict(parallax_pct=0.0, motion_pct=0.0, zoom=1.0, kept=0.0, n=0)
    a, oa = project_pts(camA, P, w, h); b, ob = project_pts(camB, P, w, h)
    vmax = h / float(w)
    inb = ob & (b[:, 0] >= 0) & (b[:, 0] <= 1) & (b[:, 1] >= 0) & (b[:, 1] <= vmax)
    m = oa & inb
    if m.sum() < 5: return dict(parallax_pct=0.0, motion_pct=0.0, zoom=1.0, kept=round(float(m.mean()), 3), n=int(m.sum()))
    _r, s, raw = similarity_residual(a[m], b[m]); res = homography_residual(a[m], b[m])
    return dict(parallax_pct=round(100 * float(np.percentile(res, 90)), 3), motion_pct=round(100 * float(np.percentile(raw, 90)), 3),
                zoom=round(s, 4), kept=round(float(m.mean()), 3), n=int(m.sum()))


def verdict(pct):
    return 'שקופית' if pct < FLAT else ('עדין' if pct < ALIVE else 'חי')


def candidates(loc, target, amount):
    """← {שם: (loc סופי, target סופי)}. דולי – לאורך קו המבט; טראק/מנוף – הזזה טהורה (גם המטרה זזה); קשת – סביב המטרה, המטרה קבועה."""
    cam = F.cam_from_look(loc, target, 35)
    f, r = np.array(cam['fwd']), np.array(cam['right']); z = np.array((0.0, 0.0, 1.0))
    L, T = np.array(loc, np.float64), np.array(target, np.float64); a = float(amount)
    out = dict(dolly_in=(L + f * a, T + f * a), dolly_out=(L - f * a, T - f * a), truck_right=(L + r * a, T + r * a), truck_left=(L - r * a, T - r * a),
               crane_up=(L + z * a, T + z * a), crane_down=(L - z * a, T - z * a))
    d = L - T; dist = float(np.linalg.norm(d[:2]))
    if dist > 1e-6:
        for nm, sg in (('arc_right', 1.0), ('arc_left', -1.0)):            # ימינה = המצלמה נעה אל ימין המסך
            ang = sg * a / dist; ca, sa = math.cos(ang), math.sin(ang)
            out[nm] = (np.array((T[0] + d[0] * ca - d[1] * sa, T[1] + d[0] * sa + d[1] * ca, L[2])), T.copy())
    return {k: ([round(float(x), 4) for x in v[0]], [round(float(x), 4) for x in v[1]]) for k, v in out.items()}


def ease(t):
    """האטה בקצוות (smoothstep): 0→0, 1→1, נגזרת 0 בקצוות."""
    return t * t * (3 - 2 * t)


def path(loc0, tgt0, loc1, tgt1, n, name=None):
    """n נקודות (loc, target) מן ההתחלה אל הסוף עם האטה בקצוות. קשת – על מעגל סביב המטרה (המרחק האופקי נשמר)."""
    L0, T0, L1, T1 = (np.array(x, np.float64) for x in (loc0, tgt0, loc1, tgt1)); out = []
    arc = name in ARC_NAMES
    if arc:
        d0, d1 = L0 - T0, L1 - T0; a0, a1 = math.atan2(d0[1], d0[0]), math.atan2(d1[1], d1[0])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; rad = float(np.hypot(d0[0], d0[1]))
    for i in range(n):
        t = ease(i / float(n - 1)) if n > 1 else 0.0
        if arc: Lp = np.array((T0[0] + rad * math.cos(a0 + da * t), T0[1] + rad * math.sin(a0 + da * t), L0[2])); Tp = T0
        else: Lp = L0 + (L1 - L0) * t; Tp = T0 + (T1 - T0) * t
        out.append(([round(float(x), 4) for x in Lp], [round(float(x), 4) for x in Tp]))
    return out


def emit_shots(sh, move, n):
    """השוט + תנועה (רשומת מועמדת) ← n שוטים <שם>_mvNN ל-render_frames. הצהרות השוט מועתקות; שדות עזר של פריים בודד מוסרים."""
    out = []
    for i, (L, T) in enumerate(path(sh['loc'], sh['target'], move['loc'], move['target'], n, move['name'])):
        s = copy.deepcopy(sh)
        for k in ('depth', 'masks', 'lights', 'torches'): s.pop(k, None)
        s.update(name='%s_mv%02d' % (sh['name'], i), loc=L, target=T, move_of=sh['name'], move=move['name'], move_frame=[i, n])
        out.append(s)
    return out


def subject_center(sh):
    sb = sh.get('subject_box'); b = sb.get('box') if isinstance(sb, dict) else sb
    return ((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0) if isinstance(b, list) and len(b) == 4 else None


# ---------- החלק שב-Blender ----------
def scene_points(sc, dg, cam):
    """← (נקודות העולם שרואים בפריים N×3, עומקים, שיעור השמיים)."""
    from mathutils import Vector
    P = []; Z = []; miss = 0; o = Vector(cam['loc'])
    for j in range(GRID[1]):
        for i in range(GRID[0]):
            d = Vector(F.ray_dir(cam, (i + 0.5) / GRID[0], (j + 0.5) / GRID[1]))
            hit, p, *_ = sc.ray_cast(dg, o, d, distance=5000.0)
            if hit: P.append(tuple(p)); Z.append((p - o).dot(Vector(cam['fwd'])))
            else: miss += 1
    return np.array(P, np.float64).reshape(-1, 3), np.array(Z), miss / float(GRID[0] * GRID[1])


def clearance(sc, dg, pts):
    """המרחק המזערי מן הגאומטריה לאורך המסלול (שש קרניים בצירי העולם מכל נקודה), ואם קטע כלשהו חסום."""
    from mathutils import Vector
    mn = 1e9; blocked = False
    for k, p in enumerate(pts):
        o = Vector(p)
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            hit, hp, *_ = sc.ray_cast(dg, o, Vector(d), distance=50.0)
            if hit: mn = min(mn, (hp - o).length)
        if k:
            seg = o - Vector(pts[k - 1]); ln = seg.length
            if ln > 1e-6 and sc.ray_cast(dg, Vector(pts[k - 1]), seg.normalized(), distance=ln)[0]: blocked = True
    return (None if mn > 1e8 else round(mn, 2)), blocked


def moves_for_shot(bpy, sc, sh, w=960, h=540, move=None, clear=1.0):
    cam, skip = F.shot_camera(bpy, sc, sh, w, h)
    if cam is None or 'loc' not in sh or 'marker' in sh:
        return dict(shot=sh['name'], skipped=skip or 'רק מצלמה חופשית (loc/target)', moves=[])
    lens = float(sh['lens']) if isinstance(sh.get('lens'), (int, float)) else float(sh.get('focal', 35))
    restore = F.apply_shot_state(bpy, sc, sh)
    try:
        dg = bpy.context.evaluated_depsgraph_get()
        P, Z, sky = scene_points(sc, dg, cam)
        med = float(np.median(Z)) if len(Z) else 0.0
        amount = float(move) if move else min(MOVE_MAX, MOVE_FRAC * med)
        sc_ = subject_center(sh); res = []
        for nm, (L1, T1) in candidates(sh['loc'], sh['target'], amount).items():
            camB = F.cam_from_look(L1, T1, lens, w, h)
            r = parallax(cam, camB, P, w, h); r.update(name=nm, he=HE[nm], loc=L1, target=T1, reject=[])
            pts = [p[0] for p in path(sh['loc'], sh['target'], L1, T1, 9, nm)]
            cl, blocked = clearance(sc, dg, pts); r['clearance'] = cl
            if blocked: r['reject'].append('המסלול עובר דרך גאומטריה')
            elif cl is not None and cl < clear: r['reject'].append('המצלמה מתקרבת לגאומטריה עד %.2f אמה (הסף %.1f)' % (cl, clear))
            if r['kept'] < 0.6: r['reject'].append('רק %d%% מן הפריים נשאר בפריים' % round(100 * r['kept']))
            if sc_ and len(P):
                # מרכז הנושא: נקודת העולם שבמרכז תיבת הנושא – האם נשארת בפריים
                from mathutils import Vector
                hit, hp, *_ = sc.ray_cast(dg, Vector(cam['loc']), Vector(F.ray_dir(cam, sc_[0], sc_[1])), distance=5000.0)
                if hit:
                    q = F.project(camB, tuple(hp))
                    if q is None or not (0.05 <= q[0] <= 0.95 and 0.05 <= q[1] <= 0.95): r['reject'].append('מרכז הנושא יוצא מן הפריים')
            r['verdict'] = verdict(r['parallax_pct'])
            res.append(r)
    finally:
        restore()
    if sh.get('expect_figures') == 0:               # שוט שהוצהר ריק: תנועה שבסופה נראית דמות – נפסלת
        for r in res:
            if r['reject']: continue
            fg = F.figures_for_shot(bpy, sc, dict(sh, loc=r['loc'], target=r['target']), w, h)
            if fg['summary']['seen']: r['reject'].append('בסוף התנועה נראות %d דמויות בשוט שהוצהר ריק' % fg['summary']['seen'])
    res.sort(key=lambda r: (bool(r['reject']), -r['parallax_pct']))
    best = next((r for r in res if not r['reject']), None)
    return dict(shot=sh['name'], tool='shot_parallax', task='T-1580', amount=round(amount, 2), median_depth=round(med, 2), sky=round(sky, 3),
                depth_p10_p90=[round(float(np.percentile(Z, 10)), 2), round(float(np.percentile(Z, 90)), 2)] if len(Z) else None,
                thresholds=dict(flat=FLAT, alive=ALIVE, note='הנחת הכלי – לא כויל מול עין'), best=best['name'] if best else None, moves=res,
                note='גאומטריה בלבד (פרלקסה מעבר ל-zoompan); אין טענה הלכתית')


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv and argv.index(k) + 1 < len(argv) else d
    if '--help' in argv or '-h' in argv or not arg('--shots'):
        for ln in open(os.path.abspath(__file__), encoding='utf-8').read().splitlines()[1:]:
            if not ln.startswith('#'): break
            print(ln[2:] if ln.startswith('# ') else ln[1:])
        return 0 if ('--help' in argv or '-h' in argv) else 2
    blend = arg('--blend', os.path.join(ROOT, 'work', 'model.blend')); out = arg('--out', os.path.join(ROOT, 'work', 'out', 'moves'))
    only = set((arg('--only') or '').split(',')) - {''}
    try:
        shots = []
        for f in arg('--shots').split(','): shots += F.load_shots(f)
        move = float(arg('--move')) if arg('--move') else None; clear = float(arg('--clearance', 1.0)); nfr = int(arg('--frames', 24))
    except (OSError, ValueError) as e:
        print('FAIL  %s' % e); return 2
    if only: shots = [s for s in shots if s['name'] in only]
    if not os.path.isfile(blend): print('FAIL  אין מודל: %s' % blend); return 2
    import bpy
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))       # קריאה בלבד – אין כאן save
    sc = bpy.context.scene; os.makedirs(out, exist_ok=True); emitted = []
    for sh in shots:
        rep = moves_for_shot(bpy, sc, sh, move=move, clear=clear)
        open(os.path.join(out, sh['name'] + '_moves.json'), 'w', encoding='utf-8').write(json.dumps(rep, ensure_ascii=False, indent=1) + '\n')
        if rep.get('skipped'): print('%-34s דולג (%s)' % (sh['name'], rep['skipped'])); continue
        b = next((r for r in rep['moves'] if r['name'] == rep['best']), None)
        print('%-34s עומק חציוני %.1f, תנועה %.2f אמות: %s' % (sh['name'], rep['median_depth'], rep['amount'],
              ('הטובה ביותר – %s: חיוּת %.2f%% (%s), תזוזה %.2f%%' % (b['he'], b['parallax_pct'], b['verdict'], b['motion_pct'])) if b else 'כל התנועות נפסלו'), flush=True)
        for r in rep['moves']:
            print('     %-12s חיוּת %5.2f%%  %-6s מרווח %s%s' % (r['he'], r['parallax_pct'], r['verdict'], r['clearance'],
                  ('  ✗ ' + '; '.join(r['reject'])) if r['reject'] else ''))
        if b and arg('--emit'): emitted += emit_shots(sh, b, nfr)
    if arg('--emit'):
        open(arg('--emit'), 'w', encoding='utf-8').write(json.dumps(emitted, ensure_ascii=False, indent=1) + '\n')
        print('נכתב קובץ שוטים: %s (%d פריימים)' % (arg('--emit'), len(emitted)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
