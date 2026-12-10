# v62 – להבות המדורה בבית המוקד (T-726): אש נפחית מדורגת עם קצה שקוף, כמו אש המערכות על המזבח – במקום "חרוטים לבנים".
# סוכן א, לילה לה, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v62_medura_lehavot.py work/model.blend   (שומר את הקובץ במקומו)
#
# הממצא (T-726): fire__moked_medura_flames (v53) הם 7 חרוטים בגבהים 0.45–0.9, והחומר moked_medura_flame_v56 נותן שיפוע
#   לפי קואורדינטות Generated של העצם כולו ולא של כל לשון – גוף הלשון נשאר אטום ובעוצמה ~5.5–9, ובחשיפת לילה (0 עד 1.5,
#   פי 16–45 מן ‎-4) AgX מלבין אותו לגמרי. ניסיון ביניים בסבב הזה (לשונות טיפה עם תכונת גובה לכל לשון ופליטה בחיבור
#   על שקוף) עדיין נראה כגופים חיוורים מוגדרים – כל משטח סגור קשיח נראה "חפץ" ולא אש.
# התיקון – בדיוק כמו להבות המוקד הקיימות (fire__volume_T104_* על המזבח, v37):
#   (1) fire__moked_medura_vol_v62 – תיבת נפח מעל ערש הגחלים (טביעת הרגל של הערש, גובה ≤ 0.9 מעל הבסיס, כמו הלהבות של v53),
#       בחומר נפח חדש moked_medura_fire_v62 באותה שיטה כמו fire_volume_T104 (שדה רעש היורד עם הגובה ואל השוליים; צבע
#       מאדום כהה בשוליים לכתום ולצהוב בליבה; קצה שקוף מעצמו) – אבל ביחס לתיבה עצמה (Generated): fire_volume_T104 תלוי
#       בקבועי מקום של המזבח (‎-61.9, 36) ונותן בחדר הזה ערפל לבן אחיד. עוצמה מרבית EMIS (חדר קטן בלילה, לא מזבח פתוח).
#   (2) fire__moked_medura_flames (החרוטים) – מוסתר ברינדור (hide_render), נשאר בקובץ; עותק archv61_ ונשמר גם החומר v56.
# אין שינוי במקום (מרכז ערש הגחלים fire__moked_medura_bed), בגובה המרבי, באור L_moked_medura (300) או בשום מידה.
#   "אש רבוצה" (data/narration_tamid_v1.json) – האש נמוכה ורחבה.
# מקורות: תמיד א,א ("ומדורה היתה שם"); מידות א,ו–ז ופיה"מ לרמב"ם וברטנורא שם ("שמתחמם בה הכהן"); רמב"ם בית הבחירה ה,יא
#   (בית המוקד) – תיקון רינדור בלבד.
import bpy, bmesh, sys
from mathutils import Vector, Matrix

EMIS = 14.0      # עוצמת פליטה מרבית בליבה (AgX; שוטי לילה בחשיפה 0 עד 1.5)

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v62': print('already v62'); sys.exit(0)
assert sc.get('model_version') == 'v61', sc.get('model_version')

col = D.collections.get('v62_night35') or D.collections.new('v62_night35')
if col.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(col)


def W(o): return [o.matrix_world @ v.co for v in o.data.vertices]


fl = D.objects['fire__moked_medura_flames']
bed = D.objects['fire__moked_medura_bed']
qb = W(bed)
X0, X1 = min(v.x for v in qb), max(v.x for v in qb)
Y0, Y1 = min(v.y for v in qb), max(v.y for v in qb)
qf = W(fl)
Z0 = min(v.z for v in qf)                 # בסיס הלהבות כמו ב-v53 (16.68)
ZT = Z0 + 0.9                             # גובה מרבי כמו הלשון הגבוהה של v53 (0.9)
print('bed', round(X0, 2), round(X1, 2), round(Y0, 2), round(Y1, 2), 'z', round(Z0, 3), round(ZT, 3))

# ---- ארכיון החרוטים והסתרתם
arc = fl.copy(); arc.data = fl.data.copy(); arc.name = 'archv61_fire__moked_medura_flames'
arc.hide_render = True; arc.hide_viewport = True; col.objects.link(arc)
for m in fl.data.materials:
    if m: m.use_fake_user = True
fl.hide_render = True
fl['T_v62'] = 'T-726: מוסתר ברינדור – האש היא fire__moked_medura_vol_v62 (נפח, כמו fire__volume_T104 במזבח)'

# ---- תיבת נפח
bm = bmesh.new()
m4 = Matrix.Translation(((X0 + X1) / 2, (Y0 + Y1) / 2, (Z0 + ZT) / 2)) @ Matrix.Diagonal((X1 - X0 - 0.1, Y1 - Y0 - 0.1, ZT - Z0, 1))
bmesh.ops.create_cube(bm, size=1.0, matrix=m4)
me = D.meshes.new('fire__moked_medura_vol_v62'); bm.to_mesh(me); bm.free()
mat = D.materials.new('moked_medura_fire_v62'); mat.use_nodes = True
nt = mat.node_tree; N = nt.nodes; Lk = nt.links
for x in list(N): N.remove(x)
out = N.new('ShaderNodeOutputMaterial')
tc = N.new('ShaderNodeTexCoord')
g = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Generated'], g.inputs[0])


def M(op, a, b=None, c=None):
    n = N.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: Lk.new(v, n.inputs[i])
    return n.outputs[0]


# r – מרחק אופקי ממרכז הערש (0 במרכז, 1 בשפה); h – גובה יחסי בתיבה (0 בבסיס, 1 בראש)
dx = M('SUBTRACT', g.outputs['X'], 0.5); dy = M('SUBTRACT', g.outputs['Y'], 0.5)
r = M('MULTIPLY', M('SQRT', M('ADD', M('MULTIPLY', dx, dx), M('MULTIPLY', dy, dy))), 2.0)
h = g.outputs['Z']
# לשונות: רעש מתוח לאורך הגובה (פסים אנכיים) – האש נפרמת למעלה
mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4.5, 4.5, 1.3)
Lk.new(tc.outputs['Object'], mp.inputs['Vector'])
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 5.0
nz.inputs['Roughness'].default_value = 0.6
Lk.new(mp.outputs['Vector'], nz.inputs['Vector'])
# שדה: (1 - 1.15r) × (1 - h)^1.2 + 3·(רעש − 0.5) − 0.35h ; מוגבל 0..1
base = M('MULTIPLY', M('SUBTRACT', 1.0, M('MULTIPLY', r, 1.15)), M('POWER', M('SUBTRACT', 1.0, h), 1.2))
fld = M('SUBTRACT', M('MULTIPLY_ADD', M('SUBTRACT', nz.outputs['Fac'], 0.5), 3.0, base), M('MULTIPLY', h, 0.35))
d = M('MINIMUM', M('MAXIMUM', fld, 0.0), 1.0)
ramp = N.new('ShaderNodeValToRGB'); Lk.new(d, ramp.inputs['Fac'])
e = ramp.color_ramp.elements
e[0].position = 0.0; e[0].color = (0.35, 0.03, 0.0, 1)        # שוליים: אדום כהה
e[1].position = 1.0; e[1].color = (1.0, 0.72, 0.32, 1)        # ליבה: צהוב
e.new(0.45).color = (1.0, 0.30, 0.04, 1)                       # גוף: כתום
em = N.new('ShaderNodeEmission'); Lk.new(ramp.outputs['Color'], em.inputs['Color'])
Lk.new(M('MULTIPLY', M('POWER', d, 2.2), EMIS), em.inputs['Strength'])   # שוליים חלשים ושקופים, ליבה בהירה
Lk.new(em.outputs[0], out.inputs['Volume'])
mat['v62'] = ('T-726: אש נפחית – שדה (רדיוס, גובה, רעש מתוח) → צבע אדום-כתום-צהוב ועוצמה d^2.2 × %.1f; '
              'השוליים והקצה שקופים מעצמם (כמו fire_volume_T104 במזבח)' % EMIS)
me.materials.append(mat)
vo = D.objects.new('fire__moked_medura_vol_v62', me); col.objects.link(vo)
vo['T'] = 'T-726'; vo['version'] = 'v62'
vo['source'] = 'תמיד א,א ("ומדורה היתה שם"); מידות א,ו–ז – אש רבוצה; מקום וגובה כמו הלהבות של v53'
vo['design'] = 'אש נפחית מעל ערש הגחלים, חומר האש של המזבח (fire_volume_T104) בעוצמה מוקטנת; הנחת מודל – תיקון רינדור'
print('vol', [round(x, 2) for x in vo.dimensions], 'emis', EMIS)

sc['model_version'] = 'v62'
sc['v62_note'] = ('T-726: המדורה בבית המוקד – אש נפחית fire__moked_medura_vol_v62 (כמו fire__volume_T104 במזבח, פליטה %.1f) '
                  'במקום החרוטים fire__moked_medura_flames (מוסתר); מקום, גובה ואור ללא שינוי (תמיד א,א; מידות א,ו–ז)' % EMIS)
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v62')
