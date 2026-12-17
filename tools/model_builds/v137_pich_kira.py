# v137 – סבב הענן, 17.12.2026 23:35. מראה בלבד: שום מידה ושום קודקוד קיים לא שונו; נוספו מישורי פיח דקים (decal) ותא אש כהה בתוך הכירה של לשכת הנזירים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v137_pich_kira.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 42 (ענן 22:35, TP26): הכירה הבנויה (v136) נקייה מדי – על הכותל הדרומי שמעליה ובתוך פתחי ההסקה אין פיח.
# המקור לבישול שם: "דרומית מזרחית, היא היתה לשכת הנזירים, ששם הנזירים מבשלין את שלמיהן, ומגלחין את שערן, ומשלחים תחת הדוד" (מידות ב,ה).
#   בישול קבוע תחת דודים משאיר פיח – זה מראה בלבד, אין לו מידה במקור.
# התוספת:
#   א. שלוש "לשונות" פיח על פני הכותל הדרומי (y=-22.5 לפי הטלת קרניים; מישור ב-y=-22.48), אחת מאחורי כל דוד:
#      רוחב 3.2 אמות, גובה 3.6 מעל הכירה, דועכות כלפי מעלה ולצדדים, עם רעש כתמים. חומר v137_pich (שחור-חום, חספוס גבוה, Alpha).
#   ב. תא אש כהה: דפנות פנימיות (גב, תקרה, שני צדדים) בתוך הכירה, פתוחות לחזית – נראות מבעד לפתחי ההסקה כאבן מפוחמת.
#   ג. פס פיח קטן על חזית המשטח העליון מעל כל פתח הסקה.
#   בלי אש דולקת ובלי פליטה.
import bpy, bmesh, sys
from mathutils import Matrix, Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v137' and not test: print('already v137'); sys.exit(0)
assert sc.get('model_version') == 'v136', sc.get('model_version')
FLOOR = 6.0
KL, KD, KH = 9.0, 2.0, 1.3
kcx, kcy = 87.0, -22.5 + 1.0 + 0.4 + KD / 2      # כמו ב-v136
WALL_Y = -22.5 + 0.02
col = bpy.data.collections.new('v137_pich_kira'); sc.collection.children.link(col)


def pich_material(name, strength, vpow):
    """פיח: צבע כהה, Alpha = דעיכה כלפי מעלה (v^pow) × דעיכה לצדדים × רעש כתמים. UV: u לרוחב, v לגובה (0 למטה)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    t = m.node_tree; N = t.nodes; L = t.links
    b = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value = (0.022, 0.018, 0.015, 1)
    b.inputs['Roughness'].default_value = 0.95
    uv = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs['UV'], sep.inputs[0])
    # דעיכה אנכית: (1-v)^vpow
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    L.new(sep.outputs['Y'], inv.inputs[1])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = vpow
    L.new(inv.outputs[0], pw.inputs[0])
    # דעיכה לצדדים: 1-|2u-1|^2, ולשון שמצטמצמת כלפי מעלה (הרוחב קטן עם v)
    c = N.new('ShaderNodeMath'); c.operation = 'MULTIPLY_ADD'; c.inputs[1].default_value = 2.0; c.inputs[2].default_value = -1.0
    L.new(sep.outputs['X'], c.inputs[0])
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(c.outputs[0], ab.inputs[0])
    nar = N.new('ShaderNodeMath'); nar.operation = 'MULTIPLY_ADD'; nar.inputs[1].default_value = 0.8; nar.inputs[2].default_value = 1.0
    L.new(sep.outputs['Y'], nar.inputs[0])              # 1 + 0.8v
    abn = N.new('ShaderNodeMath'); abn.operation = 'MULTIPLY'; L.new(ab.outputs[0], abn.inputs[0]); L.new(nar.outputs[0], abn.inputs[1])
    sq = N.new('ShaderNodeMath'); sq.operation = 'POWER'; sq.inputs[1].default_value = 2.0; L.new(abn.outputs[0], sq.inputs[0])
    side = N.new('ShaderNodeMath'); side.operation = 'SUBTRACT'; side.use_clamp = True; side.inputs[0].default_value = 1.0
    L.new(sq.outputs[0], side.inputs[1])
    # רעש כתמים (בקואורדינטות העצם, כדי שלא יחזור בין הלשונות)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 6.0
    nz.inputs['Roughness'].default_value = 0.6
    L.new(uv.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeMapRange'); ramp.inputs['From Min'].default_value = 0.30; ramp.inputs['From Max'].default_value = 0.70
    ramp.inputs['To Min'].default_value = 0.72; ramp.inputs['To Max'].default_value = 1.0
    L.new(nz.outputs['Fac'], ramp.inputs['Value'])
    a1 = N.new('ShaderNodeMath'); a1.operation = 'MULTIPLY'; L.new(pw.outputs[0], a1.inputs[0]); L.new(side.outputs[0], a1.inputs[1])
    a2 = N.new('ShaderNodeMath'); a2.operation = 'MULTIPLY'; L.new(a1.outputs[0], a2.inputs[0]); L.new(ramp.outputs[0], a2.inputs[1])
    a3 = N.new('ShaderNodeMath'); a3.operation = 'MULTIPLY'; a3.use_clamp = True; a3.inputs[1].default_value = strength
    L.new(a2.outputs[0], a3.inputs[0])
    L.new(a3.outputs[0], b.inputs['Alpha'])
    return m


M_PICH = pich_material('v137_pich', 1.0, 0.85)    # A/B ראשון (0.92, 1.4, רוחב 3.2, גובה 3.6) – חלש מדי, כמעט לא נראה
M_PICH_K = pich_material('v137_pich_katan', 1.0, 0.45)
# תא האש: אבן מפוחמת אטומה
M_TA = bpy.data.materials.new('v137_even_mefuchemet'); M_TA.use_nodes = True
_b = [n for n in M_TA.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
_b.inputs['Base Color'].default_value = (0.035, 0.030, 0.026, 1); _b.inputs['Roughness'].default_value = 0.9


def quad(name, corners, m):
    """מישור בעל 4 פינות (סדר: שמאל-מטה, ימין-מטה, ימין-מעלה, שמאל-מעלה) עם UV 0..1."""
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in corners]
    fc = bm.faces.new(vs)
    uvl = bm.loops.layers.uv.new('UVMap')
    for lp, uvc in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uvc
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.data.materials.append(m); col.objects.link(o)
    o.visible_shadow = False
    return o


# --- א. לשונות פיח על הכותל הדרומי, מאחורי כל דוד (הדודים ב-x לפי v136)
z0, H, Wd = FLOOR + KH - 0.4, 4.4, 4.0
for i in range(3):
    x = kcx - KL / 2 + 0.3 + (i + 0.5) * (KL - 0.6) / 3
    yy = WALL_Y + 0.025 * i            # בלי חפיפה בין הלשונות (measure_guard T-413, TOL 0.01: ב-0.004 נכשל)
    quad('v137_pich_kotel_%d' % i, [(x + Wd / 2, yy, z0), (x - Wd / 2, yy, z0), (x - Wd / 2, yy, z0 + H), (x + Wd / 2, yy, z0 + H)], M_PICH)

# --- ב. תא אש כהה בתוך הכירה (פנים: x ‎±(KL/2-0.5), y מ-kcy-KD/2+0.5 עד kcy+KD/2-0.5, z מ-FLOOR+0.06 עד FLOOR+KH-0.24)
ix0, ix1 = kcx - KL / 2 + 0.51, kcx + KL / 2 - 0.51
iy0, iy1 = kcy - KD / 2 + 0.51, kcy + KD / 2 - 0.49
iz0, iz1 = FLOOR + 0.07, FLOOR + KH - 0.25
bm = bmesh.new()
def f4(p):
    bm.faces.new([bm.verts.new(v) for v in p])
f4([(ix0, iy0, iz0), (ix1, iy0, iz0), (ix1, iy0, iz1), (ix0, iy0, iz1)])          # גב
f4([(ix0, iy0, iz1), (ix1, iy0, iz1), (ix1, iy1, iz1), (ix0, iy1, iz1)])          # תקרה
f4([(ix0, iy0, iz0), (ix0, iy0, iz1), (ix0, iy1, iz1), (ix0, iy1, iz0)])          # צד מערבי
f4([(ix1, iy0, iz0), (ix1, iy1, iz0), (ix1, iy1, iz1), (ix1, iy0, iz1)])          # צד מזרחי
me = bpy.data.meshes.new('v137_ta_esh'); bm.to_mesh(me); bm.free()
o = bpy.data.objects.new('v137_ta_esh', me); o.data.materials.append(M_TA); col.objects.link(o)

# --- ג. פס פיח על חזית המשטח העליון מעל כל פתח (חזית ב-y=kcy+KD/2)
yf = kcy + KD / 2 + 0.012
for i in range(3):
    x = kcx - KL / 2 + 0.3 + (i + 0.5) * (KL - 0.6) / 3
    quad('v137_pich_peta_%d' % i, [(x - 1.2, yf, FLOOR + KH - 0.30), (x + 1.2, yf, FLOOR + KH - 0.30),
                                   (x + 1.2, yf, FLOOR + KH + 0.02), (x - 1.2, yf, FLOOR + KH + 0.02)], M_PICH_K)

print('objects', len(col.objects))
if not test:
    sc['model_version'] = 'v137'
bpy.ops.wm.save_mainfile(filepath=f)
print('v137 ok', sc.get('model_version'))
