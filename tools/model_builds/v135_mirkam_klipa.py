# v135 – סבב הענן, 17.12.2026 21:35. מראה בלבד: שום קודקוד ושום מידה לא שונו; רק צומתי חומר בשלושת חומרי הקליפה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v135_mirkam_klipa.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 41 (ענן 20:35, TP24b): גזרי העצים בלשכת העצים (מידות ב,ה) נראים כגלילים חלקים – החומר רעש בלבד.
# התיקון: מרקם קליפה פרוצדורלי בקואורדינטות העצם (ציר x של העצם = ציר הגזר, ראו log() ב-v132):
#   אגוז – קליפה מבוקעת בבקיעים ארוכים לאורך הגזר (Voronoi מרחק-לשפה, מתוח בציר הגזר), הבקיעים כהים;
#   עץ שמן (זית) – קליפה מבוקעת ומפותלת: אותו עיקרון בתאים קצרים יותר ועיוות רעש חזק;
#   תאנה – קליפה חלקה אפורה: רק פסים רוחביים דקים (עדשיות) וכתמים, בקיעה חלשה.
#   מקור סוגי העצים: "תאנה ואגוז ועץ שמן" (תמיד ב,ג). בלי מרקם מרוחק ובלי תמונה של מחולל.
# הבקיעים מכהים את הצבע (מכפיל על הסקלר הקיים) ומזינים את ה-Bump במקום רעש בלבד.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v135' and not test: print('already v135'); sys.exit(0)
assert sc.get('model_version') == 'v134', sc.get('model_version')

# A/B ראשון (x 5/9, רוחב בקיע 0.10–0.12, כהות 0.38–0.45, עיוות 0.35–0.9) נראה כעור לטאה/בוץ סדוק – התאים קוצרו ונמתחו.
# name: (scale x along log, scale across, edge width, crack darkness, distortion, noise share, bump strength)
SPEC = {'v132_klipa_egoz':   (1.6, 30.0, 0.06, 0.55, 0.08, 0.30, 0.9),
        'v132_klipa_shemen': (3.0, 24.0, 0.07, 0.58, 0.25, 0.35, 0.9),
        'v132_klipa_teena':  (1.2, 9.0, 0.04, 0.80, 0.15, 0.55, 0.45)}
for n, (sx, sy, ew, dark, dist, nshare, bstr) in SPEC.items():
    m = bpy.data.materials[n]; T = m.node_tree; N = T.nodes; L = T.links
    tc = [x for x in N if x.type == 'TEX_COORD'][0]
    vm = [x for x in N if x.type == 'VECT_MATH' and x.operation == 'SCALE'][0]
    mul = [x for x in N if x.type == 'MATH' and x.operation == 'MULTIPLY'][0]
    bp = [x for x in N if x.type == 'BUMP'][0]
    nb = bp.inputs['Height'].links[0].from_node   # רעש הגבשושיות הקיים
    # עיוות: קואורדינטת העצם + רעש
    dn = N.new('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value = 6.0; dn.inputs['Detail'].default_value = 3.0
    L.new(tc.outputs['Object'], dn.inputs['Vector'])
    sub = N.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    L.new(dn.outputs['Color'], sub.inputs[0])
    dsc = N.new('ShaderNodeVectorMath'); dsc.operation = 'SCALE'; dsc.inputs['Scale'].default_value = dist * 0.12
    L.new(sub.outputs['Vector'], dsc.inputs[0])
    add = N.new('ShaderNodeVectorMath'); add.operation = 'ADD'
    L.new(tc.outputs['Object'], add.inputs[0]); L.new(dsc.outputs['Vector'], add.inputs[1])
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sx, sy, sy)
    L.new(add.outputs['Vector'], mp.inputs['Vector'])
    vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.0
    L.new(mp.outputs['Vector'], vo.inputs['Vector'])
    mk = N.new('ShaderNodeMapRange'); mk.inputs['From Min'].default_value = 0.0; mk.inputs['From Max'].default_value = ew
    mk.interpolation_type = 'SMOOTHSTEP'   # 0 בבקיע, 1 על לוח הקליפה
    L.new(vo.outputs['Distance'], mk.inputs['Value'])
    # כהות בבקיע: dark..1
    cm = N.new('ShaderNodeMapRange'); cm.inputs['To Min'].default_value = dark; cm.inputs['To Max'].default_value = 1.0
    L.new(mk.outputs['Result'], cm.inputs['Value'])
    m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'
    L.new(mul.outputs[0], m2.inputs[0]); L.new(cm.outputs['Result'], m2.inputs[1])
    L.new(m2.outputs[0], vm.inputs['Scale'])
    # גובה: לוחות + רעש
    hm = N.new('ShaderNodeMix'); hm.data_type = 'FLOAT'; hm.inputs['Factor'].default_value = nshare
    L.new(mk.outputs['Result'], hm.inputs['A']); L.new(nb.outputs['Fac'], hm.inputs['B'])
    L.new(hm.outputs['Result'], bp.inputs['Height'])
    bp.inputs['Strength'].default_value = bstr; bp.inputs['Distance'].default_value = 0.03
    if n == 'v132_klipa_teena':   # עדשיות: פסים רוחביים דקים לאורך הגזר
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
        wv.inputs['Scale'].default_value = 14.0; wv.inputs['Distortion'].default_value = 4.0
        L.new(add.outputs['Vector'], wv.inputs['Vector'])
        wr = N.new('ShaderNodeMapRange'); wr.inputs['From Min'].default_value = 0.85; wr.inputs['From Max'].default_value = 1.0
        wr.inputs['To Min'].default_value = 1.0; wr.inputs['To Max'].default_value = 0.82
        L.new(wv.outputs['Fac'], wr.inputs['Value'])
        m3 = N.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'
        L.new(m2.outputs[0], m3.inputs[0]); L.new(wr.outputs['Result'], m3.inputs[1])
        L.new(m3.outputs[0], vm.inputs['Scale'])
    print(n, 'ok')
if not test:
    sc['model_version'] = 'v135'
bpy.ops.wm.save_mainfile(filepath=f)
print('v135 ok', sc.get('model_version'))
