# v54 – בית המוקד: פרחי כהונה ישנים "איש כסתו בארץ" וזקני בית אב על רובדי האבן (T-560); פתח הלשכה אינו לבן שרוף (T-561).
# סוכן א, לילה כח, 9.12.2026.
# שימוש: python3 -I tools/model_builds/v54_moked_yeshenim.py work/model.blend   (שומר את הקובץ במקומו)
#
# א. T-560 – משנה תמיד א,א (נוסח data/texts/Mishnah_Tamid.json): "בית המוקד כפה ובית גדול היה, מוקף רובדים של אבן, וזקני בית
#    אב ישנים שם ומפתחות העזרה בידם. ופרחי כהונה איש כסתו בארץ. לא היו ישנים בבגדי קודש, אלא פושטין ומקפלין ומניחים אותן תחת
#    ראשיהן, ומתכסין בכסות עצמן". לכן:
#    1. yashen_perach_1..6 – שישה פרחי כהונה שוכבים על הרצפה בטרקלין (החצי הצפוני, חול – בשטח שנבנה ב-v53), לאורך הכותל הדרומי
#       של הטרקלין, הראש אל הכותל: כסת (מצע צמר) על הרצפה, גוף מכוסה בכסות עצמן (צמר, לא בגדי כהונה), ובגדי הקודש המקופלים
#       (פשתן לבן) תחת הראש. אורך הגוף 3.5 אמות (החלטת מיכאל – גובה הכהנים). הראש – כדור שיער בלבד, בלי פנים (החלטת מיכאל).
#    2. moked_rovdin – רובד אבן (אצטבה) לאורך הכותל הצפוני של הטרקלין, גובה אמה ועומק אמה (הנחת מודל, בלי מקור למידה), ועליו
#       yashen_zaken_1..2 – זקני בית אב, באותו מבנה (מגבם/רחוק, בלי פנים).
#    אין שינוי במתאר בית המוקד ואין שינוי במידה מ-data/measures.json.
# ב. T-561 – בשוטי V53_moked_medura הפתח היה לבן שרוף (L_moked_medura 900W במרחק אמה מן הקיר). L_moked_medura ‏900 → 300 (ונמוך יותר, 17.1),
#    משטח הזוהר fire__moked_glow (שכיסה את כל הפתח) מוסתר, להבות המדורה 18 → 7, ונפח חם קל בתוך הלשכה (moked_medura_haze – בלי הקידומת fire__, כדי שלא ייספר כמקור אש ב-fire_lights),
#    כך שרואים את הלהבות הנמוכות ("אש רבוצה") דרך הפתח ואת האור החם על הקירות. מקור: תמיד א,א "ומדורה היתה שם"; מידות א,ו
#    ופיה"מ לרמב"ם וברטנורא שם.
import bpy, bmesh, sys, math
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v54': print('already v54'); sys.exit(0)
assert sc.get('model_version') == 'v53', sc.get('model_version')

SRC_A = ('תמיד א,א "וזקני בית אב ישנים שם... ופרחי כהונה איש כסתו בארץ. לא היו ישנים בבגדי קודש, אלא פושטין ומקפלין '
         'ומניחים אותן תחת ראשיהן, ומתכסין בכסות עצמן"')
FLOOR = 16.5

col = D.collections.get('moked_yeshenim_v54') or D.collections.new('moked_yeshenim_v54')
if col.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(col)
col['note'] = 'T-560: ' + SRC_A


def mat(name, rgb, rough=0.9):
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    return m


M_WOOL = D.materials.get('yisrael_wool_A') or mat('wool_own_v54', (0.33, 0.25, 0.18))      # כסות עצמן – לא בגדי כהונה
M_KESAT = D.materials.get('yisrael_wool_B') or mat('kesat_v54', (0.22, 0.17, 0.12))
M_LINEN = D.materials.get('kohen_linen') or mat('linen_v54', (0.85, 0.83, 0.78), 0.7)     # בגדי הקודש המקופלים
M_HAIR = mat('hair_dark_v54', (0.035, 0.025, 0.02), 0.6)
M_STONE = D.materials.get('limestone_ashlar')


def obj(name, bm, m):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = D.objects.new(name, me); col.objects.link(o); return o


def box(c, s):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((c[0] + v.co.x * s[0], c[1] + v.co.y * s[1], c[2] + v.co.z * s[2]))
    return bm


def blob(c, s, seg=20, ring=10):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=0.5)
    for v in bm.verts: v.co = Vector((c[0] + v.co.x * s[0], c[1] + v.co.y * s[1], c[2] + v.co.z * s[2]))
    return bm


def sleeper(name, x, y, z0, axis, head_dir, kind, wid=1.0):
    """שוכב באורך 3.5 אמות. axis 'y' או 'x'; head_dir +1/-1 – לאן הראש. כסת, גוף מכוסה, בגדים מקופלים תחת הראש, ראש (שיער)."""
    L = 3.5
    def P(t, w, h):   # t לאורך הגוף (0 = ראש), w רוחב, h גובה
        a = t * head_dir
        return (x + a, y + w, h) if axis == 'x' else (x + w, y + a, h)
    def S(sl, sw, sh):
        return (sl, sw, sh) if axis == 'x' else (sw, sl, sh)
    # מרכז הגוף: t = -L/2 + ... ; הראש בקצה t ≈ +L/2 - 0.3
    parts = []
    parts.append(obj(name + '_kesat', box(P(0.0, 0.0, z0 + 0.06), S(L + 0.2, 1.05 * wid, 0.12)), M_KESAT))
    parts.append(obj(name + '_begadim', box(P(L / 2 - 0.35, 0.0, z0 + 0.12 + 0.11), S(0.55, 0.75, 0.22)), M_LINEN))
    parts.append(obj(name + '_rosh', blob(P(L / 2 - 0.42, 0.0, z0 + 0.34 + 0.25), S(0.46, 0.42, 0.44)), M_HAIR))
    parts.append(obj(name + '_kesut', blob(P(-0.25, 0.0, z0 + 0.12 + 0.2), S(L - 0.55, 0.86 * wid, 0.48), 24, 12), M_WOOL))
    for o in parts:
        o['T'] = 'T-560'; o['version'] = 'v54'; o['kind'] = kind; o['source'] = SRC_A
        o['title_he'] = 'פרחי כהונה ישנים – איש כסתו בארץ' if kind == 'perach' else 'זקני בית אב ישנים על רובדי האבן'
        o['face'] = 'none'
    return parts


# ---- א1. פרחי כהונה על הרצפה, לאורך הכותל הדרומי של הטרקלין (y 118.5), הראש דרומה
xs = [-174.6, -172.8, -171.0, -169.2, -167.4, -165.6]
for i, x in enumerate(xs, 1):
    sleeper('yashen_perach_%d' % i, x, 118.5 + 0.15 + 3.5 / 2 + 0.1, FLOOR, 'y', -1, 'perach')

# ---- א2. רובד אבן לאורך הכותל הצפוני (x ‎-176..‎-164 – בין הלשכה הצפונית-מערבית ללשכה הצפונית-מזרחית), ועליו שני זקנים
rov = obj('moked_rovdin', box((-170.0, 125.0, FLOOR + 0.5), (12.0, 1.0, 1.0)), M_STONE)
for p in rov.data.polygons: p.use_smooth = False
rov['T'] = 'T-560'; rov['version'] = 'v54'
rov['source'] = 'תמיד א,א "מוקף רובדים של אבן, וזקני בית אב ישנים שם"; תמיד כו,ב (רובדין – אצטבאות)'
rov['design'] = 'גובה אמה ועומק אמה לאורך הכותל הצפוני של הטרקלין – הנחת מודל, בלי מקור למידה'
for i, x in enumerate((-172.6, -167.2), 1):
    sleeper('yashen_zaken_%d' % i, x, 125.0, FLOOR + 1.0, 'x', -1, 'zaken', wid=0.92)   # רוחב הרובד אמה

# ---- ב. T-561 – הפתח אינו לבן שרוף
L = D.objects['L_moked_medura']; L.data.energy = 300.0; L.location.z = 17.1; L['T_v54'] = 'T-561: 900 → 300, גובה 17.7 → 17.1 (בין הגחלים ללהבות)'
fm = D.materials['moked_medura_flame_v53']; bs = fm.node_tree.nodes.get('Principled BSDF')
if 'Emission Strength' in bs.inputs: bs.inputs['Emission Strength'].default_value = 7.0
hz = D.materials.get('moked_haze_v54') or D.materials.new('moked_haze_v54'); hz.use_nodes = True
nt = hz.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes)]
out = nt.nodes.new('ShaderNodeOutputMaterial'); pv = nt.nodes.new('ShaderNodeVolumePrincipled')
pv.inputs['Color'].default_value = (1.0, 0.62, 0.38, 1); pv.inputs['Density'].default_value = 0.02
nt.links.new(pv.outputs[0], out.inputs['Volume'])
# משטח הזוהר של v53 (fire__moked_glow) כיסה את כל הפתח מבפנים – הוא שהלבין את הפתח. מוסתר (לא נמחק) – הלהבות עצמן גלויות דרך הפתח.
gl = D.objects['fire__moked_glow']; gl.hide_render = True; gl.hide_viewport = True
gl['T_v54'] = 'T-561: מוסתר – כיסה את הפתח כמשטח פולט; מקור האש הגלוי מן הטרקלין הוא fire__moked_medura_flames'
haze = obj('moked_medura_haze', box((-178.75, 123.75, 20.0), (4.2, 3.2, 7.8)), hz)
haze.visible_shadow = False; haze['T'] = 'T-561'; haze['version'] = 'v54'
haze['source'] = 'תמיד א,א "ומדורה היתה שם"; מידות א,ו ופיה"מ לרמב"ם וברטנורא – עשן קל בלשכה (נפח, לא מקור אש)'

sc['model_version'] = 'v54'
sc['v54_note'] = ('T-560: moked_yeshenim_v54 – 6 פרחי כהונה על הרצפה ו-2 זקנים על moked_rovdin, מכוסים בכסות עצמן, '
                  'בגדי הקודש מקופלים תחת ראשיהם (תמיד א,א); T-561: L_moked_medura 300, נפח moked_medura_haze')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v54')
