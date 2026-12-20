# v176 – סבב הענן 20.12.2026 22:35. מראה בלבד: חומר הלשונות וגובה הגחלים (בלי מידה, בלי עצם חדש).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v176_lev_tzahov.py work/model.blend [--test] [--out X.blend]
#        [--no-ramp] [--no-edge] [--edge-min 0.35] [--gain 1.0] [--no-coals]
#
# ממצא בעין (TP23z מול TP23y, סבב 21:35): הלשונות בגוון אפרסק-ורוד חיוור ולא צהוב-כתום, וגושי גחלים כהים בשפה האחורית
#   (המערבית, מול המצלמה) נראים כחלוקים צפים מעל אבן הערש.
# הסיבה: ב-AgX פליטה גבוהה בגוון כתום-אדום (1,0.6,0.08 בליבה, ×2.5 מ-v170) מחווירה לוורוד-לבן; והשוליים האדומים פולטים
#   כמעט כמו הליבה, ולכן כל הלשון נשרפת לאותו גוון. בגחלים – כמה גושים בשוליים בולטים עד 12 ס"מ מעל המשכב.
# התיקון (מראה בלבד):
#   א. רמפת moked_medura_tongue_v153: ליבה צהובה-רוויה (1,0.80,0.10) – AgX מסיט אותה לצהוב-חם ולא לוורוד; גוף כתום, שוליים אדומים.
#   ב. פליטה בליבה בלבד: עוצמת הפליטה מוכפלת ב-MapRange(cpos: 0→1, 1→edge_min) – השוליים כהים יותר מן הליבה.
#   ג. גושי גחלים שתחתיתם מעל המשכב יורדים עד שהם שקועים בו 1.5 ס"מ; בשפה המערבית (x < ‎-180.1) גם הקצה העליון
#      מוגבל ל-4 ס"מ מעל המשכב.
# מקור למקום המדורה ולקיומה כמו v153–v175: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); פירוש המשניות לרמב"ם, מידות א,ו.
import bpy, sys, bmesh
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
EDGE_MIN = float(args[args.index('--edge-min') + 1]) if '--edge-min' in args else 0.35
GAIN = float(args[args.index('--gain') + 1]) if '--gain' in args else 1.0
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v176' and not test: print('already v176'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v175', sc.get('model_version')

m = D.materials['moked_medura_tongue_v153']; nt = m.node_tree; N = nt.nodes; L = nt.links
ramp = N['Color Ramp']
if '--no-ramp' not in args:
    el = ramp.color_ramp.elements
    cols = {0.0: (1.0, 0.80, 0.10), 0.12: (1.0, 0.58, 0.04), 0.35: (1.0, 0.30, 0.01), 0.7: (0.72, 0.08, 0.0), 1.0: (0.30, 0.02, 0.0)}
    for e in el:
        k = min(cols, key=lambda p: abs(p - e.position))
        e.color = (*cols[k], 1.0)
    m['v176_ramp'] = 'ליבה 1,0.80,0.10 – צהוב רווי במקום 1,0.60,0.08'
if '--no-edge' not in args:
    k = N['v170_k']
    cpos = ramp.inputs['Fac'].links[0].from_socket
    mr = N.new('ShaderNodeMapRange'); mr.name = 'v176_edge'
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 1.0
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = EDGE_MIN
    L.new(cpos, mr.inputs['Value'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.name = 'v176_mul'
    L.new(k.outputs[0], mul.inputs[0]); L.new(mr.outputs['Result'], mul.inputs[1])
    L.new(mul.outputs[0], N['Emission'].inputs['Strength'])
if GAIN != 1.0:
    k = N['v170_k']; m['v176_gain_was'] = k.inputs[1].default_value
    k.inputs[1].default_value *= GAIN

if '--no-coals' not in args:
    bed = D.objects['fire__moked_medura_bed']
    BED = max((bed.matrix_world @ Vector(v)).z for v in bed.bound_box)
    o = D.objects['fire__moked_medura_gechalim_v154']; me = o.data; mw = o.matrix_world; mi = mw.inverted()
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen = set(); moved = 0
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; comp = []; seen.add(v.index)
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        ws = [mw @ x.co for x in comp]
        zmin = min(p.z for p in ws); zmax = max(p.z for p in ws); cx = sum(p.x for p in ws) / len(ws)
        dz = max(0.0, zmin - (BED - 0.015))
        if cx < -180.1: dz = max(dz, zmax - (BED + 0.04))
        if dz > 1e-4:
            for x, p in zip(comp, ws): x.co = mi @ Vector((p.x, p.y, p.z - dz))
            moved += 1
    bm.to_mesh(me); bm.free(); me.update()
    print('coals moved', moved, 'bed', round(BED, 3))

if not test:
    sc['model_version'] = 'v176'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v176 ok', outp, EDGE_MIN, GAIN)
