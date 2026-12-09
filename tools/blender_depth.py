# -*- coding: utf-8 -*-
"""blender_depth.py (T-459) – מפת עומק גאומטרית אמיתית לשוט מן המודל, בלי רינדור: הטלת קרניים (scene.ray_cast)
מן המצלמה של השוט, ברזולוציה נמוכה (ברירת מחדל 480x270), נשמרת כ-.npy (מרחק לאורך ציר המצלמה, באמות-יחידות המודל).
tools/still_to_motion.py מגדיל אותה מונחית-תמונה (guided filter) לרזולוציה של הפריים – זה "מעבר ה-Z" של פריים רינדור.
המודל לא משתנה (נפתח לקריאה בלבד, לא נשמר).
שימוש: python3 -I tools/blender_depth.py --blend work/model.blend --shots shots/tamid_film_v1.json --name TF_04_kiyor1_a \
        --out work/s2m/TF_04_kiyor1_a_depth.npy [--w 480 --h 270]
"""
import bpy, sys, json, math, time
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def arg(k, d=None):
    return a[a.index(k) + 1] if k in a else d
W, H = int(arg('--w', 480)), int(arg('--h', 270))
bpy.ops.wm.open_mainfile(filepath=arg('--blend', 'work/model.blend'))
sh = [s for s in json.load(open(arg('--shots'), encoding='utf-8')) if s['name'] == arg('--name')][0]
if 'loc' not in sh: raise SystemExit('נתמך רק שוט עם מצלמה חופשית (loc/target)')
sc = bpy.context.scene
SCENE_FRAME = {'dawn': 961, 'morning': 8641, 'noon': 10801, 'sunset': 13700, 'night': 1}
sc.frame_set(int(sh.get('frame', SCENE_FRAME.get(sh.get('scene_time'), sc.frame_current))))
# הסתרות של השוט – כמו ב-render_frames.py (hide/show); ray_cast רואה עצמים הגלויים בתצוגה
for o in bpy.data.objects:
    vis = not o.hide_render
    if sh.get('hide') and o.name.startswith(tuple(sh['hide'])): vis = False
    if sh.get('show') and o.name.startswith(tuple(sh['show'])): vis = True
    try: o.hide_set(not vis)
    except Exception: pass
dg = bpy.context.evaluated_depsgraph_get()
loc = Vector(sh['loc']); fwd = (Vector(sh['target']) - loc).normalized()
q = fwd.to_track_quat('-Z', 'Y'); right = q @ Vector((1, 0, 0)); up = q @ Vector((0, 1, 0))
lens = float(sh.get('lens', 35)); sensor = 36.0          # sensor_fit AUTO, רוחב 36 מ"מ – כמו מצלמת ברירת המחדל של render_frames
hw = sensor / 2 / lens; hh = hw * H / W
D = np.full((H, W), np.nan, np.float32); t = time.time()
for j in range(H):
    v = (1 - 2 * (j + 0.5) / H) * hh
    for i in range(W):
        u = (2 * (i + 0.5) / W - 1) * hw
        d = (fwd + right * u + up * v).normalized()
        hit, p, *_ = sc.ray_cast(dg, loc, d, distance=5000.0)
        if hit: D[j, i] = (p - loc).dot(fwd)
np.save(arg('--out'), D)
ok = np.isfinite(D)
print('depth %s %dx%d %.1fs hit %.1f%% near %.1f far %.1f' % (sh['name'], W, H, time.time() - t, 100 * ok.mean(),
      np.nanmin(D) if ok.any() else -1, np.nanmax(D) if ok.any() else -1), flush=True)
