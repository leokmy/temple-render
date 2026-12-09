# v37 – "האש, העשן והאור". מבוסס על v36 (work/model.blend). לא מוחקים: מה שיוצא מהרינדור עובר לקולקציה מוסתרת archive_v36.
# מערכת הצירים: x = מזרח (+), y = צפון (+), z = גובה; אמה = יחידה.
#
# 1. T-104 – אש המערכה באש נפחית (Principled Volume עם פליטה), במקום כרטיסי הלהבה של T-081:
#    • שלוש המערכות (תמיד ב,ב–ה; רמב"ם תמידין ומוספין ב,ד–ו): הגדולה במזרח הגזרים, של קטורת בדרום-מערב, של קיום האש בצפון-מערב.
#      גבולות האש = גבולות הגזרים הקיימים (fire__logs_T084 / T089) – לא שונו מידות המזבח והמערכות.
#    • גובה האש נמוך – עד 1.9 אמה מעל פני ראש המזבח (measure_guard: עד 2.3 מעל ראש המזבח + 0.55): "אש של מערכה רבוצה ככלב" בבית שני (יומא כא:; אומת מול data/texts, לילה ל – ר' חנינא סגן הכהנים: "אני ראיתיה, ורבוצה ככלב").
#    • בפתח המזרחי של המערכה הגדולה ("וחזיתה מזרחה", תמיד ב,ד) – אין אש (מסכה בשיידר, כמו הבדיקה של T-089).
#    • כרטיסי הלהבה T-081 – hide_render (נשארים בקובץ לבדיקות הקודמות); עשן ה-previs – לארכיון.
# 2. T-104 – עשן המערכה: עמוד צר אנכי מעל המערכה הגדולה, שאינו נוטה ברוח.
#    מקור: אבות ה,ה "ולא נצחה הרוח את עמוד העשן"; יומא כא: (בין הנסים במקדש – עמוד העשן אינו זז ברוח). אבות ה,ה – אומת (לילה כח); יומא כא – לא נמצא שם הצירוף (לילה ל), המקור – אבות ה,ה.
#    "עולה כמקל" – לשון חז"ל על עשן הקטורת (יומא נג,א – אומת מול data/texts, לילה ל: "היה מתמר ועולה כמקל עד שמגיע לשמי קורה") – כדימוי בלבד.
#    הכרעה במודל: ציר אנכי לגמרי (אין נטייה, אין סחיפה), עובי הליבה כ-2.4 אמות בבסיס ומתרחב רק 0.4% לאמה; הגובה הנראה עד כ-175 –
#    מידת מודל בלי מקור. אין דם.
# 3. T-105 – ההיכל בבוקר: שבעת הנרות דולקים – אור חם קטן (נקודת אור 25W) בכל אחד מהנרות, במקום הלהבה הקיימת.
#    (הטבת הנרות בבוקר – תמיד ג,ט; ו,א; רמב"ם תמידין ומוספין ג,י–יב. בלי כהנים בתוך ההיכל – שוטי הבוקר בלי דמויות.)
# 4. T-133 – שיש GPT (חלופה v1a) בכותלי הבית והאולם מבחוץ, בעדינות (מכפלה 45% מעל החומר הקיים), עם פסי כוחלא ולא זהב:
#    ב"ב ד. "באבני כוחלא ושישא... שף שורה ושייר שורה"; "סבר למשעייה בדהבא, אמרו ליה רבנן: שבקיה" – לכן לא פסי זהב.
#    ראה tools/model_builds/v37_tex_t133.py. גובה הנדבך במרקם – 2 אמות (לוח = 12 אמות): מידת מודל בלי מקור.
#    ציפוי הזהב בחזית האולם (חומר gold) – ללא שינוי.
import bpy, bmesh, sys, math
from mathutils import Vector
SRC = '/home/claude/temple-render/work/model.blend'; DST = sys.argv[-1]
TEX133 = '/home/claude/temple-render/work/tex/T-133_marble_kochla_gpt_v1a_tile.jpg'
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
arch = bpy.data.collections.new('archive_v36'); sc.collection.children.link(arch)
arch.hide_render = True; arch.hide_viewport = True
def bbw(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(c[i] for c in cs) for i in range(3)]), Vector([max(c[i] for c in cs) for i in range(3)])
mn, mx = bbw(bpy.data.objects['yesod__m_ffffff_0.00_1.00_tex']); AY = (mn.y + mx.y) / 2
_mz = bpy.data.objects['mizbeach__m_ffffff_0.00_1.00_tex']
TOP = max((_mz.matrix_world @ v.co).z for v in _mz.data.vertices)
SURF = bbw(bpy.data.objects['tapuach_ash_mound'])[0].z   # פני ראש המזבח שעליהם המערכות (25.33)
print('AY', AY, 'altar top', TOP, 'surface', SURF)

# ---------- 1. האש הנפחית ----------
old = bpy.data.objects['fire__flames_T081']; old.hide_render = True   # hide_viewport לא – matrix_world של אובייקט מוסתר לא מתעדכן
old['v37'] = 'T-104: לא מרונדר – הוחלף באש נפחית fire__volume_*; נשאר בקובץ לבדיקות measure_guard של T-081/T-089'
sm = bpy.data.objects['smoke_column_previs']
for c in list(sm.users_collection): c.objects.unlink(sm)
arch.objects.link(sm); sm.hide_render = True; sm.name = 'archv36_smoke_column_previs'

def box(name, x0, x1, y0, y1, z0, z1, mat, col):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    bmesh.ops.convex_hull(bm, input=vs); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.data.materials.append(mat); return o

def fire_material():
    m = bpy.data.materials.new('fire_volume_T104'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); pv = N.new('ShaderNodeVolumePrincipled')
    L.new(pv.outputs['Volume'], out.inputs['Volume'])
    tc = N.new('ShaderNodeTexCoord')
    sep_g = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep_g.inputs[0])     # 0..1 בתוך התיבה
    sep_w = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep_w.inputs[0])        # האובייקט בראשית – קואורדינטות עולם
    def math(op, a, b=None, clamp=False):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    # רעש מתוח לגובה – לשונות אש
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 0.75)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.0; nz.inputs['Detail'].default_value = 6.0
    nz.inputs['Roughness'].default_value = 0.6; L.new(mp.outputs['Vector'], nz.inputs['Vector'])
    h = sep_g.outputs['Z']
    # שוליים אופקיים רכים
    def edge(s):
        return math('MINIMUM', s, math('SUBTRACT', 1.0, s))
    e = math('MINIMUM', edge(sep_g.outputs['X']), edge(sep_g.outputs['Y']))
    ef = math('MULTIPLY', e, 6.0, clamp=True)
    thr = math('ADD', 0.27, math('MULTIPLY', h, 0.30))
    f = math('MULTIPLY', math('SUBTRACT', nz.outputs['Fac'], thr), 8.0, clamp=True)
    f = math('MULTIPLY', f, ef)
    f = math('MULTIPLY', f, math('SUBTRACT', 1.0, math('POWER', h, 2.0), clamp=True))
    # הפתח המזרחי: x > -61.9 ו-|y-AY| < 0.65 – בלי אש
    inx = math('GREATER_THAN', sep_w.outputs['X'], -61.9)
    iny = math('LESS_THAN', math('ABSOLUTE', math('SUBTRACT', sep_w.outputs['Y'], AY)), 0.65)
    f = math('MULTIPLY', f, math('SUBTRACT', 1.0, math('MULTIPLY', inx, iny)))
    # צבע: לבן-צהוב בבסיס, כתום, אדום כהה בקצה
    t = math('SUBTRACT', 1.0, math('ADD', math('MULTIPLY', h, 0.8), math('MULTIPLY', math('SUBTRACT', 1.0, f), 0.35)), clamp=True)
    cr = N.new('ShaderNodeValToRGB'); L.new(t, cr.inputs['Fac'])
    el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (0.45, 0.06, 0.01, 1)
    el[1].position = 1.0; el[1].color = (1.0, 0.86, 0.55, 1)
    mid = el.new(0.55); mid.color = (1.0, 0.38, 0.06, 1)
    L.new(cr.outputs['Color'], pv.inputs['Emission Color'])
    L.new(math('MULTIPLY', f, 55.0), pv.inputs['Emission Strength'])
    L.new(math('MULTIPLY', f, 0.4), pv.inputs['Density'])
    pv.inputs['Color'].default_value = (0.08, 0.06, 0.05, 1)
    m['source'] = 'T-104: אש נפחית; "רבוצה ככלב" – יומא כא,ב (אומת, לילה כח); פתח מזרחי בלי אש – תמיד ב,ד'
    return m
mfire = fire_material()
fcol = bpy.data.objects['fire__logs_T084'].users_collection[0]
Z0 = SURF + 0.02
fires = [box('fire__volume_T104_gedolah', -69.8, -60.6, 32.0, 40.0, Z0, SURF + 1.90, mfire, fcol),
         box('fire__volume_T104_ketoret', -82.5, -79.9, 26.3, 29.3, Z0, SURF + 1.30, mfire, fcol),
         box('fire__volume_T104_kiyum', -79.1, -76.9, 41.4, 43.5, Z0, SURF + 1.20, mfire, fcol)]
for o in fires:
    o['source'] = 'תמיד ב,ב–ה; רמב"ם תמידין ומוספין ב,ד–ו – שלוש מערכות; גבולות האש = גבולות הגזרים (לא שונו)'
    o['model_measure'] = 'גובה האש – מידת מודל: עד 2.3 אמות מעל ראש המזבח ("רבוצה ככלב", יומא כא: – אומת מול data/texts, לילה ל)'
sc.cycles.volume_step_rate = 1.0
try: sc.cycles.volume_max_steps = 256
except Exception: pass

# ---------- 2. עשן המערכה – עמוד אנכי ----------
CX, CY = -65.2, AY      # מרכז המערכה הגדולה (x ‎-69.8..-60.6)
ZS0, ZS1, R = SURF + 0.8, 175.0, 2.6
me = bpy.data.meshes.new('smoke_column_T104'); bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=R, radius2=R + 0.004 * (ZS1 - ZS0) + 0.4, depth=ZS1 - ZS0)
bmesh.ops.translate(bm, verts=bm.verts, vec=(CX, CY, (ZS0 + ZS1) / 2)); bm.to_mesh(me); bm.free()
smoke = bpy.data.objects.new('smoke_column_T104', me); sc.collection.objects.link(smoke)
ms = bpy.data.materials.new('smoke_maarachah_T104'); ms.use_nodes = True
nt = ms.node_tree; N = nt.nodes; L = nt.links
for n in list(N): N.remove(n)
out = N.new('ShaderNodeOutputMaterial'); pv = N.new('ShaderNodeVolumePrincipled'); L.new(pv.outputs['Volume'], out.inputs['Volume'])
pv.inputs['Color'].default_value = (0.72, 0.70, 0.67, 1); pv.inputs['Anisotropy'].default_value = 0.35
tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
def mth(op, a, b=None, clamp=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
dx = mth('SUBTRACT', sp.outputs['X'], CX); dy = mth('SUBTRACT', sp.outputs['Y'], CY)
r = mth('SQRT', mth('ADD', mth('MULTIPLY', dx, dx), mth('MULTIPLY', dy, dy)))
grow = mth('ADD', 1.0, mth('MULTIPLY', mth('SUBTRACT', sp.outputs['Z'], ZS0), 0.004))
rn = mth('DIVIDE', r, grow)
core = N.new('ShaderNodeMapRange'); core.interpolation_type = 'SMOOTHSTEP'
core.inputs['From Min'].default_value = 0.7; core.inputs['From Max'].default_value = 2.3
core.inputs['To Min'].default_value = 1.0; core.inputs['To Max'].default_value = 0.0; L.new(rn, core.inputs['Value'])
# רעש לאורך הציר בלבד ("פקעות" עשן), בלי היסט אופקי – העמוד לא נוטה
mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.9, 0.9, 0.12); L.new(tc.outputs['Object'], mp.inputs['Vector'])
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 4.0
L.new(mp.outputs['Vector'], nz.inputs['Vector'])
mod = mth('ADD', 0.45, mth('MULTIPLY', nz.outputs['Fac'], 0.9))
fin = N.new('ShaderNodeMapRange'); fin.inputs['From Min'].default_value = ZS0; fin.inputs['From Max'].default_value = ZS0 + 2.5
L.new(sp.outputs['Z'], fin.inputs['Value'])
fout = N.new('ShaderNodeMapRange'); fout.inputs['From Min'].default_value = 110.0; fout.inputs['From Max'].default_value = ZS1 - 2
fout.inputs['To Min'].default_value = 1.0; fout.inputs['To Max'].default_value = 0.0; L.new(sp.outputs['Z'], fout.inputs['Value'])
dens = mth('MULTIPLY', mth('MULTIPLY', core.outputs['Result'], mod), mth('MULTIPLY', fin.outputs['Result'], fout.outputs['Result']))
L.new(mth('MULTIPLY', dens, 0.45), pv.inputs['Density'])
smoke.data.materials.append(ms)
smoke['source'] = 'אבות ה,ה "ולא נצחה הרוח את עמוד העשן" (אומת); הצירוף אינו ביומא כא (לילה ל). "עולה כמקל" – דימוי מעשן הקטורת (יומא נג,א – אומת מול data/texts, לילה ל)'
smoke['model_measure'] = 'ציר אנכי x=%.2f y=%.2f; רדיוס ליבה ~1.2–2.3, גובה נראה עד %.0f – מידת מודל בלי מקור' % (CX, CY, ZS1)

# ---------- 3. שבעת הנרות ----------
fl = bpy.data.objects['menorah_flames']
bm = bmesh.new(); bm.from_mesh(fl.data); bm.verts.ensure_lookup_table()
seen = set(); cents = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; comp = []; seen.add(v.index)
    while st:
        x = st.pop(); comp.append(fl.matrix_world @ x.co)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    cents.append(sum(comp, Vector()) / len(comp))
bm.free(); cents.sort(key=lambda c: c.y)
assert len(cents) == 7, cents
lcol = bpy.data.collections.get('heichal_vessels_v25') or sc.collection
for i, c in enumerate(cents):
    ld = bpy.data.lights.new('L_ner_%d' % (i + 1), 'POINT'); ld.energy = 25.0; ld.color = (1.0, 0.62, 0.28)
    ld.shadow_soft_size = 0.02
    lo = bpy.data.objects.new('L_ner_%d' % (i + 1), ld); lcol.objects.link(lo); lo.location = c + Vector((0, 0, 0.07))
    lo['source'] = 'T-105: נר %d משבעת הנרות – תמיד ג,ט; ו,א; רמב"ם תמידין ומוספין ג,י–יב' % (i + 1)
bpy.data.objects['L_menorah'].data.energy = 300.0   # היה 1500 – כתם אור על הכותל הדרומי; עכשיו האור משבעת הנרות
mf = bpy.data.materials['flame.002']; mf.node_tree.nodes['Emission'].inputs['Strength'].default_value = 80.0
print('menorah lamps', [tuple(round(x, 3) for x in c) for c in cents])

# ---------- 4. T-133 שיש וכוחלא בכותלי הבית והאולם ----------
mm = bpy.data.materials['bayit_marble_white']; nt = mm.node_tree; N = nt.nodes; L = nt.links
img = bpy.data.images.load(TEX133); img.name = 'T-133_marble_kochla_gpt_v1a_tile.jpg'
tx = N.new('ShaderNodeTexImage'); tx.name = 'T133_marble'; tx.image = img; tx.projection = 'BOX'; tx.projection_blend = 0.15
mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 12, 1 / 12, 1 / 12)   # לוח = 12 אמות, נדבך = 2 אמות
L.new(N['Geometry'].outputs['Position'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], tx.inputs['Vector'])
mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 0.45
bsdf = N['Principled BSDF']; src_link = [l for l in L if l.to_node == bsdf and l.to_socket.name == 'Base Color'][0]
L.new(src_link.from_socket, mul.inputs['A']); L.remove(src_link)
# מנרמלים את המרקם לבהירות ~1 כדי שהמכפלה לא תכהה את הכותל
br = N.new('ShaderNodeBrightContrast'); br.inputs['Bright'].default_value = 0.12
L.new(tx.outputs['Color'], br.inputs['Color']); L.new(br.outputs['Color'], mul.inputs['B'])
L.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
mm['T133'] = 'v37: שיש GPT T-133 v1a, פסי הזהב הומרו לכוחלא (ב"ב ד. – "שבקיה", לא זהב); BOX, מכפלה 45%'

sc['model_version'] = 'v37'
bpy.ops.wm.save_as_mainfile(filepath=DST, compress=False)
print('saved', DST)
