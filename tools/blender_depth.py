# -*- coding: utf-8 -*-
"""blender_depth.py (T-459) – מפת עומק גאומטרית אמיתית לשוט מן המודל, בלי רינדור: הטלת קרניים (scene.ray_cast)
מן המצלמה של השוט, ברזולוציה נמוכה (ברירת מחדל 480x270), נשמרת כ-.npy (מרחק לאורך ציר המצלמה, באמות-יחידות המודל).
tools/still_to_motion.py מגדיל אותה מונחית-תמונה (guided filter) לרזולוציה של הפריים – זה "מעבר ה-Z" של פריים רינדור.
המודל לא משתנה (נפתח לקריאה בלבד, לא נשמר).
שימוש: python3 -I tools/blender_depth.py --blend work/model.blend --shots shots/tamid_film_v1.json --name TF_04_kiyor1_a \
        --out work/s2m/TF_04_kiyor1_a_depth.npy [--w 480 --h 270]
T-463 (סוכן א, לילה כב): כמה שוטים בפתיחה אחת של המודל – --names a,b,c --outdir <תיקייה> (נשמר <שם>_depth.npy).
T-461: הפונקציה ray_depth(sc, sh, W, H) משמשת גם את render_frames.py ("depth": true בשוט) – מיד אחרי הרינדור, עם אותן
הסתרות/חיתוך של השוט, כך שכל פריים חווה יכול להפוך לשוט חי (build_trailer --live) עם עומק אמיתי.
"""
import sys, json, math, time, os
import numpy as np

SCENE_FRAME = {'dawn': 961, 'morning': 8641, 'noon': 10801, 'sunset': 13700, 'night': 1}


# T-484 (סוכן א, לילה כד): מסכות מן המודל באותה הטלת קרניים – בלי רינדור נוסף. כל מחלקה = קידומות של שמות אוספים
# (האוסף של העצם שנפגע; גם במופע של אוסף – ray_cast מחזיר את העצם המקורי שבאוסף) או של שמות עצמים.
MASK_CLASSES = {
    'kohanim': ('kohen',),                                   # kohen_A/B, kohen_omed, kohen_avuka, kohen_ketoret... (בגדי כהונה)
    'people': ('kohen', 'levi', 'yisrael', 'am_yisrael', 'duchan_leviim'),
}
MASK_OBJ_PREFIX = {'kohanim': ('kohen_', 'body_kohen', 'ketonet_top_kohen', 'ketonet_skirt_kohe', 'migbaat_band_kohen', 'avnet_kohen',
                               'avnet_knot_kohen', 'hair_kohen', 'eye_l_kohen', 'eye_r_kohen', 'mikhnasayim_kohen')}


def mask_lookup(classes):
    """{שם עצם: set(מחלקות)} לכל העצמים שבאוספים/בשמות של המחלקות."""
    import bpy
    lut = {}
    for cl in classes:
        if cl not in MASK_CLASSES: raise SystemExit('masks: מחלקה לא מוכרת %r (מותר: %s)' % (cl, ', '.join(MASK_CLASSES)))
        pre = MASK_CLASSES[cl]
        for col in bpy.data.collections:
            if col.name.lower().startswith(pre):
                for o in col.all_objects: lut.setdefault(o.name, set()).add(cl)
        op = MASK_OBJ_PREFIX.get(cl, ())
        for o in bpy.data.objects:
            if o.name.lower().startswith(pre + op): lut.setdefault(o.name, set()).add(cl)
    return lut


def ray_depth(sc, sh, W=480, H=270, dg=None, masks=None):
    """מפת עומק (H×W, float32, NaN = שמיים/החטאה) למצלמה החופשית של השוט (loc/target/lens). מניח שהסצנה כבר במצב השוט.
    T-484: masks=["kohanim", ...] – מחזיר (D, {מחלקה: uint8 H×W}) – פיקסל שהקרן הראשונה שלו פוגעת בעצם של המחלקה."""
    import bpy
    from mathutils import Vector
    if dg is None: dg = bpy.context.evaluated_depsgraph_get()
    loc = Vector(sh['loc']); fwd = (Vector(sh['target']) - loc).normalized()
    q = fwd.to_track_quat('-Z', 'Y'); right = q @ Vector((1, 0, 0)); up = q @ Vector((0, 1, 0))
    lens = float(sh.get('lens', 35)); sensor = 36.0      # sensor_fit AUTO, רוחב 36 מ"מ – כמו מצלמת ברירת המחדל של render_frames
    hw = sensor / 2 / lens; hh = hw * H / W
    D = np.full((H, W), np.nan, np.float32)
    lut = mask_lookup(masks) if masks else {}
    M = {cl: np.zeros((H, W), np.uint8) for cl in (masks or [])}
    for j in range(H):
        v = (1 - 2 * (j + 0.5) / H) * hh
        for i in range(W):
            u = (2 * (i + 0.5) / W - 1) * hw
            d = (fwd + right * u + up * v).normalized()
            hit, p, _n, _ix, ob, _mx = sc.ray_cast(dg, loc, d, distance=5000.0)
            if hit:
                D[j, i] = (p - loc).dot(fwd)
                if lut and ob is not None:
                    nm = getattr(ob, 'original', ob).name
                    for cl in lut.get(nm, ()): M[cl][j, i] = 255
    return (D, M) if masks else D


# T-539 (סוכן א, לילה כו): מקורות האש מן המודל – לא לפי צבע. קידומות העצמים: המערכה הגדולה, מערכת הקטורת,
# מערכת קיום האש (fire__volume_T104_*; רמב"ם תמידין ומוספין ב,ה), אבוקות (avuka_flame*), נרות המנורה (menorah_flames_n*).
FIRE_KINDS = (('fire__volume_T104_gedolah', 'maaracha_gedola', 1.0), ('fire__volume_T104_ketoret', 'maaracha_ketoret', 0.6),
              ('fire__volume_T104_kiyum', 'maaracha_kiyum', 0.5), ('avuka_flame', 'avuka', 0.45), ('menorah_flames_n', 'ner', 0.2),
              # T-555 (v53): מדורת בית המוקד בלשכה הצפונית-מערבית, והזוהר על משקוף הפתח לטרקלין
              ('fire__moked_medura_flames', 'medurat_moked', 0.5), ('fire__moked_glow', 'medurat_moked_petach', 0.35))
FIRE_OCC = ('fire__', 'avuka_', 'menorah_flames', 'makom_hadeshen')    # עצם שהקרן פוגעת בו ליד האש – אינו מסתיר


def fire_lights(sc, sh, W=1280, H=720, dg=None):
    """רשימת מקורות האש הגלויים לשוט: name, kind, rel, u/v (0..1 בפריים המלא), z (מרחק לאורך ציר המצלמה, אמות),
    wu (רוחב יחסי בפריים), visible (קרן מן המצלמה אל מרכז האש אינה נחסמת). מניח שהסצנה כבר במצב השוט."""
    import bpy
    from mathutils import Vector
    if dg is None: dg = bpy.context.evaluated_depsgraph_get()
    loc = Vector(sh['loc']); fwd = (Vector(sh['target']) - loc).normalized()
    q = fwd.to_track_quat('-Z', 'Y'); right = q @ Vector((1, 0, 0)); up = q @ Vector((0, 1, 0))
    lens = float(sh.get('lens', 35)); hw = 36.0 / 2 / lens; hh = hw * H / W
    def proj(p):
        v = p - loc; z = v.dot(fwd)
        if z <= 0.05: return None
        return ((v.dot(right) / z / hw + 1) / 2, (1 - v.dot(up) / z / hh) / 2, z)
    out = []
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render or not o.visible_get(): continue
        kind = next(((k, r) for pre, k, r in FIRE_KINDS if o.name.startswith(pre)), None)
        if not kind: continue
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        ctr = sum(cs, Vector()) / 8
        pc = proj(ctr)
        if pc is None: continue
        us = [pp[0] for pp in (proj(c) for c in cs) if pp]
        if not (-0.05 <= pc[0] <= 1.05 and -0.05 <= pc[1] <= 1.05): continue
        dist = (ctr - loc).length; d = (ctr - loc).normalized()
        hit, hp, _n, _i, ob, _m = sc.ray_cast(dg, loc, d, distance=dist)
        nm = getattr(ob, 'original', ob).name if (hit and ob is not None) else ''
        vis = (not hit) or (hp - loc).length >= dist * 0.9 or nm.startswith(FIRE_OCC)
        out.append(dict(name=o.name, kind=kind[0], rel=kind[1], u=round(pc[0], 4), v=round(pc[1], 4), z=round(pc[2], 3),
                        wu=round(max(us) - min(us), 4) if us else 0.0, visible=bool(vis), blocker='' if vis else nm))
    out.sort(key=lambda s: (-s['rel'], s['z']))
    return out


def _vis_for_shot(sh):
    """הסתרות של השוט – כמו ב-render_frames.py (hide/show); ray_cast רואה עצמים הגלויים בתצוגה."""
    import bpy
    for o in bpy.data.objects:
        vis = not o.hide_render
        if sh.get('hide') and o.name.startswith(tuple(sh['hide'])): vis = False
        if sh.get('show') and o.name.startswith(tuple(sh['show'])): vis = True
        try: o.hide_set(not vis)
        except Exception: pass


def main():
    import bpy
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    def arg(k, d=None):
        return a[a.index(k) + 1] if k in a else d
    W, H = int(arg('--w', 480)), int(arg('--h', 270))
    bpy.ops.wm.open_mainfile(filepath=arg('--blend', 'work/model.blend'))
    names = arg('--names') or arg('--name')
    names = names.split(',')
    allsh = {s['name']: s for s in json.load(open(arg('--shots'), encoding='utf-8'))}
    sc = bpy.context.scene
    for nm in names:
        sh = allsh[nm]
        if 'loc' not in sh:
            print('דילוג %s: נתמך רק שוט עם מצלמה חופשית (loc/target)' % nm, flush=True); continue
        sc.frame_set(int(sh.get('frame', SCENE_FRAME.get(sh.get('scene_time'), sc.frame_current))))
        _vis_for_shot(sh)
        t = time.time()
        D = ray_depth(sc, sh, W, H)
        out = arg('--out') if (arg('--out') and len(names) == 1) else os.path.join(arg('--outdir', 'work/s2m'), nm + '_depth.npy')
        os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
        np.save(out, D)
        ok = np.isfinite(D)
        print('depth %s %dx%d %.1fs hit %.1f%% near %.1f far %.1f → %s' % (nm, W, H, time.time() - t, 100 * ok.mean(),
              np.nanmin(D) if ok.any() else -1, np.nanmax(D) if ok.any() else -1, out), flush=True)


if __name__ == '__main__':
    main()
