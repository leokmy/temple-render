# v222 – סבב הענן 24.12.2026 14:34. מראה בלבד בגזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (חוזר בלוח מ-24.12 08:10, "גזרי המערכה אחידים מדי"; בעין ב-TP05q_rosh_hakevesh, ריצה 51577957921): כל הגזרים במערכה
#   הגדולה ובמערכת קיום האש באותו גוון ובאותו להט, ודפוס הרעש רציף מגזר לגזר – הם נראים כמקשה אחת, ולא כעצים נפרדים.
# הסיבה: החומר maarachah_wood_embers משותף, ורעש הגוון והלהט נדגם בקואורדינטות האובייקט, שהן אחת לכל המערכה.
# התיקון: לכל גזר (אי ברשת) ערך אקראי קבוע log_var (תכונת נקודה, זרע 222). עותק של החומר (maarachah_wood_embers_v222) – רק
#   ל-fire__logs_T084 ול-fire__logs_T089_kiyum – מזיז לפיו את דפוס הרעש בכל גזר, משנה את בהירות הגוון (x0.70–1.15) ואת
#   הגוון מעט, ואת עוצמת הלהט (x0.55–1.35): יש גזר שאחז בו האור יותר ויש שפחות. החומר הישן נשאר לגזרים שבארכיון.
# מקור: צורת המערכה הגדולה (תמיד ב,ד) ומקום מערכת קיום האש (רמב"ם תמידין ומוספין ב,ד–ה, כרבי יוסי ביומא ד,ו; ר"מ ארבע מערכות, ר"י שתיים)
#   לא משתנים (בודק 24.12 14:34). גוון העצים
#   והלהט – החלטת עיצוב, מראה בלבד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v222_gizrei_maaracha.py work/model.blend [--test] [--out X.blend]
import bpy, bmesh, sys, os, random
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v222' and not test: print('already v222'); sys.exit(0)
assert sc.get('model_version') == 'v221', sc.get('model_version')
OLD = bpy.data.materials['maarachah_wood_embers']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v222'
nt = NEW.node_tree; N = nt.nodes; L = nt.links
noise = N['Noise Texture']; mix = N['Mix (Legacy)']; bsdf = N['Principled BSDF']; mth = N['Math']; tc = N['Texture Coordinate']
attr = N.new('ShaderNodeAttribute'); attr.attribute_type = 'GEOMETRY'; attr.attribute_name = 'log_var'
# דפוס רעש שונה לכל גזר
sca = N.new('ShaderNodeVectorMath'); sca.operation = 'SCALE'; sca.inputs[0].default_value = (13.7, 7.3, 5.1)
L.new(attr.outputs['Fac'], sca.inputs['Scale'])
add = N.new('ShaderNodeVectorMath'); add.operation = 'ADD'
L.new(tc.outputs['Object'], add.inputs[0]); L.new(sca.outputs['Vector'], add.inputs[1])
L.new(add.outputs['Vector'], noise.inputs['Vector'])
# בהירות וגוון לכל גזר
mrv = N.new('ShaderNodeMapRange'); mrv.inputs['To Min'].default_value = 0.70; mrv.inputs['To Max'].default_value = 1.15
L.new(attr.outputs['Fac'], mrv.inputs['Value'])
mrh = N.new('ShaderNodeMapRange'); mrh.inputs['To Min'].default_value = 0.485; mrh.inputs['To Max'].default_value = 0.515
L.new(attr.outputs['Fac'], mrh.inputs['Value'])
hsv = N.new('ShaderNodeHueSaturation')
L.new(mix.outputs['Color'], hsv.inputs['Color']); L.new(mrv.outputs['Result'], hsv.inputs['Value']); L.new(mrh.outputs['Result'], hsv.inputs['Hue'])
L.new(hsv.outputs['Color'], bsdf.inputs['Base Color'])
# להט לכל גזר (זרע אחר: 1-var, כדי שהבהיר לא יהיה תמיד גם הלוהט)
inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
L.new(attr.outputs['Fac'], inv.inputs[1])
mre = N.new('ShaderNodeMapRange'); mre.inputs['To Min'].default_value = 0.55; mre.inputs['To Max'].default_value = 1.35
L.new(inv.outputs['Value'], mre.inputs['Value'])
mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
L.new(mth.outputs['Value'], mul.inputs[0]); L.new(mre.outputs['Result'], mul.inputs[1])
L.new(mul.outputs['Value'], bsdf.inputs['Emission Strength'])
rng = random.Random(222); tot = 0
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; me = o.data
    pos0 = [tuple(v.co) for v in me.vertices]
    assert [m.name for m in me.materials] == ['maarachah_wood_embers'], [m.name for m in me.materials]
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    isl = {}; k = 0
    for v in bm.verts:
        if v.index in isl: continue
        st = [v]
        while st:
            x = st.pop()
            if x.index in isl: continue
            isl[x.index] = k; st.extend(e.other_vert(x) for e in x.link_edges)
        k += 1
    bm.free()
    # סדר דטרמיניסטי: לפי מרכז כל אי
    cen = {}
    for i, j in isl.items(): cen.setdefault(j, []).append(me.vertices[i].co)
    order = sorted(cen, key=lambda j: (round(sum(c.x for c in cen[j]) / len(cen[j]), 3), round(sum(c.y for c in cen[j]) / len(cen[j]), 3)))
    val = {j: rng.random() for j in order}
    if 'log_var' in me.attributes: me.attributes.remove(me.attributes['log_var'])
    a = me.attributes.new('log_var', 'FLOAT', 'POINT')
    a.data.foreach_set('value', [val[isl[i]] for i in range(len(me.vertices))])
    me.materials[0] = NEW
    assert [tuple(v.co) for v in me.vertices] == pos0
    print(name, 'logs', k); tot += k
    o['v222'] = 'גוון, להט ודפוס רעש שונים לכל גזר (log_var, זרע 222) – מראה בלבד; צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה)'
assert tot >= 20, tot
if not test:
    sc['model_version'] = 'v222'
    sc['v222_note'] = 'maarachah logs (T084, T089_kiyum): per-log random log_var -> noise offset, value x0.70-1.15, slight hue, emission x0.55-1.35 (material copy maarachah_wood_embers_v222). Geometry untouched. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v222', outp)
