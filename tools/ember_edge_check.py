# ember_edge_check.py – בדיקה קבועה: השקיפות של משכב הגחלים בגבול הרשת שלו היא 0 (ממצא 121; בקשת הבודק 28.12.2026 15:53,
# אחרי ארבעה ממצאי קצה ברציפות: 117, 119, 120, 121). קריאה בלבד – אינו משנה את המודל.
# שימוש: <python עם bpy 5.3.0> -I tools/ember_edge_check.py work/model.blend [--obj fire__ember_bed_T089]
# בודק:
#   1. לעצם יש תכונת קודקוד v288_edge (FLOAT, POINT), והיא 0 בכל קודקוד גבול (קצה שיש לו פאה אחת).
#   2. כניסת Alpha של ה-Principled BSDF בחומר מחוברת לצומת MULTIPLY מוגבל (use_clamp), שאחד מקלטיו
#      הוא שרשרת שמגיעה לצומת Attribute של v288_edge, דרך צמתי Math בלבד.
#   3. ערך השרשרת כשהתכונה 0 ורעש הקצה בכל ערך 0..1 הוא 0 (מחושב לצמתי MULTIPLY_ADD / MULTIPLY).
# יציאה 1 על כל כישלון. מודל לפני v288 (בלי התכונה) – כישלון, כי הממצא פתוח בו.
import bpy, sys
from collections import Counter

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
blend = args[0]
OBJ = args[args.index('--obj') + 1] if '--obj' in args else 'fire__ember_bed_T089'
bpy.ops.wm.open_mainfile(filepath=blend)
fails = []
def ok(c, msg):
    print(('PASS ' if c else 'FAIL ') + msg)
    if not c: fails.append(msg)

ob = bpy.data.objects.get(OBJ)
ok(ob is not None, f'object {OBJ} exists')
if ob:
    me = ob.data
    ec = Counter(k for p in me.polygons for k in p.edge_keys)
    bv = sorted({i for k, c in ec.items() if c == 1 for i in k})
    at = me.attributes.get('v288_edge')
    ok(at is not None and at.domain == 'POINT' and at.data_type == 'FLOAT', 'attribute v288_edge (FLOAT, POINT)')
    if at:
        bad = [i for i in bv if abs(at.data[i].value) > 1e-6]
        ok(not bad, f'v288_edge == 0 on all {len(bv)} boundary vertices (bad: {bad[:8]})')
    m = ob.material_slots[0].material if ob.material_slots else None
    bsdf = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None) if m else None
    ok(bsdf is not None, f'material {m.name if m else None} has Principled BSDF')
    if bsdf:
        sa = bsdf.inputs['Alpha']
        mul = sa.links[0].from_node if sa.is_linked else None
        ok(mul is not None and mul.bl_idname == 'ShaderNodeMath' and mul.operation == 'MULTIPLY' and mul.use_clamp,
           'Alpha <- clamped MULTIPLY')

        def val(node, sock_out, depth=0):
            """הערך כשהתכונה 0: מחזיר (lo, hi) לטווח הערכים האפשרי, או None אם לא תלוי בתכונה ולא ניתן לחשב."""
            if depth > 12: return None
            if node.bl_idname == 'ShaderNodeAttribute':
                return (0.0, 0.0) if node.attribute_name == 'v288_edge' else None
            if node.bl_idname != 'ShaderNodeMath': return None
            ins = []
            for s in list(node.inputs)[:3]:
                if s.is_linked:
                    fn = s.links[0].from_node
                    r = val(fn, s.links[0].from_socket, depth + 1)
                    ins.append(r if r is not None else (0.0, 1.0) if fn.bl_idname.startswith('ShaderNodeTex') or fn.bl_idname == 'ShaderNodeMath' else None)
                else:
                    ins.append((s.default_value, s.default_value))
            if any(i is None for i in ins[:2]): return None
            op = node.operation
            def mulr(a, b):
                ps = [a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]]; return (min(ps), max(ps))
            if op == 'MULTIPLY': r = mulr(ins[0], ins[1])
            elif op == 'MULTIPLY_ADD':
                x = mulr(ins[0], ins[1]); r = (x[0] + ins[2][0], x[1] + ins[2][1])
            elif op == 'ADD': r = (ins[0][0] + ins[1][0], ins[0][1] + ins[1][1])
            else: return None
            if node.use_clamp: r = (min(max(r[0], 0), 1), min(max(r[1], 0), 1))
            return r

        def has_attr(node, depth=0):
            if depth > 12: return False
            if node.bl_idname == 'ShaderNodeAttribute': return node.attribute_name == 'v288_edge'
            return any(has_attr(s.links[0].from_node, depth + 1) for s in node.inputs if s.is_linked)

        if mul:
            br = [s.links[0].from_node for s in list(mul.inputs)[:2] if s.is_linked and has_attr(s.links[0].from_node)]
            ok(bool(br), 'one MULTIPLY input chains to Attribute v288_edge')
            if br:
                r = val(br[0], None)
                ok(r is not None and r[1] <= 1e-6, f'edge factor at boundary (attr 0, any noise) == 0 (range {r})')

print('RESULT', 'FAIL' if fails else 'PASS')
sys.exit(1 if fails else 0)
