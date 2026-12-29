# v316 – סבב הענן 30.12.2026 00:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v316_kiyum_katze_lo_chishurim.py work/model.blend [--test] [--out X.blend]
#        [--angw 1.0] [--ry 1.3] [--cbrk 0.36] [--ringk 0.17]
#
# הערה 1 של בודק v314 (נשארה פתוחה בבודק v315): בפני הקצה של עצי הקיום הסדקים הרדיאליים מסודרים כחישורי גלגל
#   (כ-8 קווים שווים מנקודה אחת), וטבעות האפר נראות כקישוט חרוט. הסיבה: ב-v314 ה-Voronoi של הקצה רץ על
#   (זווית, 0.6·רדיוס) – הזווית לבדה קובעת את התאים, ולכן הקווים ישרים ובמרווחים כמעט שווים.
#   התיקון, בחומר maarachah_wood_embers_v301_kiyum בלבד (על מסכת הקצה log_cap):
#   (1) הזווית מעוותת ברעש (--angw, ברדיאנים) – הסדקים מתפתלים והמרווחים לא שווים;
#   (2) הרדיוס בציר ה-Y של ה-Voronoi גדל (--ry, היה 0.6) – סדקים מתפצלים ונגמרים ברדיוסים שונים;
#   (3) מסכת רעש קוטעת חלק מן הסדקים (--cbrk) – לא כל סדק מגיע מן ההיקף;
#   (4) עוצמת טבעות האפר 0.3→--ringk.
#   A/B מקומי על V315ka (1280x720/16, אותה מצלמה): (1) angw 1.4, ry 1.6, cbrk 0.45 – החישורים נעלמו, אבל הקצה כמעט חלק;
#   (2) angw 1.0, ry 1.3, cbrk 0.36 – סדקים לא סדירים ונראים – נבחר.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד; ב,ה; ב,ט; משנה יומא ד,ו; בבלי יומא מה,א. עצי המערכה – משנה תמיד ב,ג.
#   דגם הסדקים והאפר – הנחת מודל חזותית (עץ על אש דולקת).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
ANGW = arg('--angw', 1.0); RY = arg('--ry', 1.3); CBRK = arg('--cbrk', 0.36); RK = arg('--ringk', 0.17)
assert 0.0 <= ANGW <= 3.0 and 0.3 <= RY <= 4.0 and 0.3 <= CBRK <= 0.6 and 0.0 <= RK <= 0.3
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v316' and not test: print('already v316'); sys.exit(0)
assert sc.get('model_version') == 'v315', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v301_kiyum']; assert m.users == 1, m.users
T = m.node_tree; N = T.nodes; L = T.links
assert 'v316_ang_noise' not in N
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
tc = N['v306_tc']; ax = N['v314_ang_k']; an = N['v314_ang']; ry = N['v314_r_k']; c1 = N['v314_chk_m1']; cc = N['v314_chk']; r3 = N['v314_ring']
assert ax.inputs[0].links[0].from_node == an and cc.inputs[0].links[0].from_node == c1
x0, y0 = ax.location.x, ax.location.y - 900
def nn(t, name, dx, dy):
    n = N.new(t); n.name = name; n.location = (x0 + dx, y0 + dy); return n
# (1) עיוות הזווית: ang + (noise − 0.5)·2·ANGW
an_n = nn('ShaderNodeTexNoise', 'v316_ang_noise', 0, 0); an_n.inputs['Scale'].default_value = 4.0; an_n.inputs['Detail'].default_value = 3.0
L.new(tc.outputs['Object'], an_n.inputs['Vector'])
an_s = nn('ShaderNodeMath', 'v316_ang_sub', 200, 0); an_s.operation = 'SUBTRACT'; an_s.inputs[1].default_value = 0.5
L.new(an_n.outputs['Fac'], an_s.inputs[0])
an_k = nn('ShaderNodeMath', 'v316_ang_w', 400, 0); an_k.operation = 'MULTIPLY'; an_k.inputs[1].default_value = 2 * ANGW
L.new(an_s.outputs[0], an_k.inputs[0])
an_a = nn('ShaderNodeMath', 'v316_ang_add', 600, 0); an_a.operation = 'ADD'
L.new(an.outputs[0], an_a.inputs[0]); L.new(an_k.outputs[0], an_a.inputs[1])
L.remove(ax.inputs[0].links[0]); L.new(an_a.outputs[0], ax.inputs[0])
# (2) רדיוס
ry.inputs[1].default_value = RY
# (3) קטיעת חלק מן הסדקים
cb_n = nn('ShaderNodeTexNoise', 'v316_chk_brk_noise', 0, -250); cb_n.inputs['Scale'].default_value = 7.0; cb_n.inputs['Detail'].default_value = 2.0
L.new(tc.outputs['Object'], cb_n.inputs['Vector'])
cb = nn('ShaderNodeMapRange', 'v316_chk_brk_mr', 200, -250)
cb.inputs['From Min'].default_value = CBRK; cb.inputs['From Max'].default_value = CBRK + 0.1
cb.inputs['To Min'].default_value = 0.0; cb.inputs['To Max'].default_value = 1.0
L.new(cb_n.outputs['Fac'], cb.inputs['Value'])
cbm = nn('ShaderNodeMath', 'v316_chk_brk', 400, -250); cbm.operation = 'MULTIPLY'
L.new(c1.outputs[0], cbm.inputs[0]); L.new(cb.outputs['Result'], cbm.inputs[1])
L.remove(cc.inputs[0].links[0]); L.new(cbm.outputs[0], cc.inputs[0])
# (4) טבעות האפר
r3.inputs[1].default_value = RK
assert ax.inputs[0].links[0].from_node == an_a and cc.inputs[0].links[0].from_node == cbm
v299 = D.materials['maarachah_wood_embers_v299'].node_tree.nodes; assert 'v316_ang_noise' not in v299
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
m['v316'] = f'עצי הקיום, פני הקצה: זווית מעוותת ({ANGW}), רדיוס ({RY}), סדקים נקטעים ({CBRK}), טבעות אפר ({RK}) – הערת בודק v314,1; מראה בלבד'
ob['v316'] = 'עצי הקיום: קצה בלי חישורי גלגל; מראה בלבד'
if not test:
    sc['model_version'] = 'v316'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v316 OK')
