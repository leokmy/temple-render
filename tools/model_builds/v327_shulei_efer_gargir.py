# v327 – סבב הענן 30.12.2026 11:36. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; שום קודקוד ושום עצם לא זז.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v327_shulei_efer_gargir.py work/model.blend [--test] [--out X.blend]
#
# ממצא 149 (V326a, ריצה 52713927813): השוליים הנמוגים של שכבת הגחלים והאפר שמתחת לגזרי המערכה הגדולה
#   (fire__ember_under_logs_v326) נראים ככתמי עשן אפורים ורכים על הסיד, ולא כאפר. הסיבה: השקיפות בשוליים
#   נקבעה ברעש Noise רך (קנה 9) על פני רצועה של 0.4 אמה, והצבע בכתמי Noise גדולים (קנה 1.6).
#   התיקון (בחומר ember_under_logs_v326 בלבד):
#   1. רצועת הדעיכה מצטמצמת ל-0.25 אמה: v326_edge (0 בגבול, 1 ב-0.4 אמה) ממופה 0..0.625 -> 0..1.
#   2. השקיפות בשוליים נקבעת בגרגר: Voronoi F1 בקנה 55 (גרגרים של כ-1–2 ס"מ). הגרגר מופיע כשהבסיס עולה
#      על מרחקו ממרכז התא, ובמעבר חד (MapRange צר) – כלומר נקודות אפר בודדות בקצה, וצפופות יותר פנימה.
#   3. כתמי הצבע: הרעש הגדול (קנה 1.6) מקבל תוספת רעש דק (קנה 38) לפני ה-ColorRamp, והמעבר בין פחם לאפר
#      מצטמצם (0.47–0.55 במקום 0.42–0.62) – כתמים בעלי שפה מגורענת, ולא ענני אפור רכים.
#   4. בשוליים הצבע נוטה לאפר אפור-בהיר (לא אפור-עשן כהה): ערבוב לפי 1-בסיס אל אפר 0.52.
#   מקורות לשכבה עצמה: ראה v326 (ויקרא ו,ו; משנה תמיד א,ד; רמב"ם תמידין ומוספין ב,יב–יג; תמיד ב,ד). צורת הגרגר – הנחת מודל חזותית.
#   (בודק v327, הערה 1: "אש תמיד תוקד" מובא ברמב"ם תמידין ומוספין ב,א; ב,יג עוסקת בגריפת הדשן – תיקון לייחוס שבהערת v326.
#    הערה 2: רצועת הדעיכה 0.25 אמה, קנה הגרגר 55 וגווני האפר – הנחות מודל חזותיות, בלי מקור למידה ובלי טענה למידה.)
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else (f[:-6] + '_v327test.blend' if test else f)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v327' and not test: print('already v327'); sys.exit(0)
assert sc.get('model_version') == 'v326', sc.get('model_version')

def snap():
    return {o.name: (tuple(round(c, 5) for c in o.matrix_world.translation), len(o.data.vertices) if o.type == 'MESH' else 0) for o in D.objects}
s0 = snap()
ob = D.objects['fire__ember_under_logs_v326']
co0 = [tuple(v.co) for v in ob.data.vertices]
mat = D.materials['ember_under_logs_v326']; nt = mat.node_tree; N = nt.nodes; L = nt.links
bs = N['Principled BSDF']
at = next(n for n in N if n.type == 'ATTRIBUTE' and n.attribute_name == 'v326_edge')
tc = next(n for n in N if n.type == 'TEX_COORD')
# הקלט הישן של Alpha מתנתק (צומת asum נשאר בעץ, בלי שימוש)
for lk in list(bs.inputs['Alpha'].links): L.remove(lk)

base = N.new('ShaderNodeMapRange'); base.label = 'v327_base'
base.inputs['From Min'].default_value = 0.0; base.inputs['From Max'].default_value = 0.625; base.clamp = True
L.new(at.outputs['Fac'], base.inputs['Value'])
vor = N.new('ShaderNodeTexVoronoi'); vor.label = 'v327_gargir'; vor.feature = 'F1'
vor.inputs['Scale'].default_value = 55.0; vor.inputs['Randomness'].default_value = 1.0
L.new(tc.outputs['Object'], vor.inputs['Vector'])
jit = N.new('ShaderNodeTexNoise'); jit.inputs['Scale'].default_value = 4.0; jit.inputs['Detail'].default_value = 2
L.new(tc.outputs['Object'], jit.inputs['Vector'])
# t = base*1.25 + 0.3*(jit-0.5) - 1.1*dist
b2 = N.new('ShaderNodeMath'); b2.operation = 'MULTIPLY_ADD'; L.new(jit.outputs['Fac'], b2.inputs[0]); b2.inputs[1].default_value = 0.3
b1 = N.new('ShaderNodeMath'); b1.operation = 'MULTIPLY'; L.new(base.outputs['Result'], b1.inputs[0]); b1.inputs[1].default_value = 1.25
L.new(b1.outputs['Value'], b2.inputs[2])
b3 = N.new('ShaderNodeMath'); b3.operation = 'MULTIPLY_ADD'; L.new(vor.outputs['Distance'], b3.inputs[0]); b3.inputs[1].default_value = -1.1
L.new(b2.outputs['Value'], b3.inputs[2])
b4 = N.new('ShaderNodeMath'); b4.operation = 'SUBTRACT'; L.new(b3.outputs['Value'], b4.inputs[0]); b4.inputs[1].default_value = 0.15
al = N.new('ShaderNodeMapRange'); al.label = 'v327_alpha'; al.clamp = True
al.inputs['From Min'].default_value = 0.0; al.inputs['From Max'].default_value = 0.06
L.new(b4.outputs['Value'], al.inputs['Value'])
# בגבול עצמו (בסיס 0) – שקוף לגמרי, תמיד
gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; L.new(al.outputs['Result'], gm.inputs[0])
gate = N.new('ShaderNodeMapRange'); gate.clamp = True; gate.inputs['From Min'].default_value = 0.0; gate.inputs['From Max'].default_value = 0.08
L.new(base.outputs['Result'], gate.inputs['Value']); L.new(gate.outputs['Result'], gm.inputs[1])
L.new(gm.outputs['Value'], bs.inputs['Alpha'])
# צבע: כתמים מגורענים
ramp = next(n for n in N if n.type == 'VALTORGB')
ns = ramp.inputs['Fac'].links[0].from_node
fn = N.new('ShaderNodeTexNoise'); fn.label = 'v327_dak'; fn.inputs['Scale'].default_value = 38.0; fn.inputs['Detail'].default_value = 3
L.new(tc.outputs['Object'], fn.inputs['Vector'])
fa = N.new('ShaderNodeMath'); fa.operation = 'MULTIPLY_ADD'; L.new(fn.outputs['Fac'], fa.inputs[0]); fa.inputs[1].default_value = 0.22
L.new(ns.outputs['Fac'], fa.inputs[2])
fb = N.new('ShaderNodeMath'); fb.operation = 'SUBTRACT'; L.new(fa.outputs['Value'], fb.inputs[0]); fb.inputs[1].default_value = 0.11
L.new(fb.outputs['Value'], ramp.inputs['Fac'])
ramp.color_ramp.elements[0].position = 0.47; ramp.color_ramp.elements[1].position = 0.55
# צבע: בשוליים אפר בהיר
old = bs.inputs['Base Color'].links[0].from_socket
mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.label = 'v327_efer'
mix.inputs['B'].default_value = (0.52, 0.505, 0.48, 1)
inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; inv.use_clamp = True
L.new(base.outputs['Result'], inv.inputs[1])
fm = N.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; fm.use_clamp = True; L.new(inv.outputs['Value'], fm.inputs[0]); fm.inputs[1].default_value = 0.8
L.new(fm.outputs['Value'], mix.inputs['Factor'])
L.new(old, mix.inputs['A']); L.new(mix.outputs['Result'], bs.inputs['Base Color'])

assert [tuple(v.co) for v in ob.data.vertices] == co0, 'קודקוד זז'
assert snap() == s0, 'עצם זז'
ob['v327'] = 'שולי השכבה בגרגר אפר ורצועת דעיכה 0.25 (ממצא 149); מראה בלבד'
if not test: sc['model_version'] = 'v327'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v327 OK ->', outp)
