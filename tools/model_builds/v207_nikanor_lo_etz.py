# v207 – סבב הענן 23.12.2026 19:34. מראה (חומר) בלבד: שום קודקוד, מידה או מקום לא השתנו.
# הממצא (בעין, V204n_nikanor_N_mimizrach, 1280x720/64, ריצה 51372014188): במבט ממזרח הכנף הצפונית של דלתות ניקנור
#   נראית כקורת עץ – כתום-חום, עם פסים אנכיים כסיבי עץ, ובלי ברק של מתכת.
# הסיבה: ב-corinthian_bronze (v93) רעש ההברשה (v93_brush_noise, מתיחה 6:6:0.25 – פסים לאורך z) מניע גם את הגוון
#   (v93_honey: 0.72,0.49,0.21 ↔ 0.90,0.66,0.31 – ניגוד חזק בין חום לדבש) וגם bump; ואחרי v205 (חספוס 0.45–0.60) אין ברק שיבדיל מעץ.
# התיקון: (1) v93_honey – שני הגוונים קרובים (0.80,0.58,0.26 ↔ 0.88,0.65,0.31): הפסים נשארים כהברשה עדינה, לא כסיבים;
#   (2) v93_brush_bump 0.04→0.015; (3) v93_rough 0.45–0.60 → 0.24–0.55, ו-(4) v93_hammer_bump 0.06→0.20:
#   ברק מתכתי חוזר, והריקוע שובר את המשטח השטוח כך שהשמש אינה נשרפת בו כמראה אחת (הבעיה של v204). הנחושת נשארת "מצהיב" (מידות ב,ג; יומא לח,א; רמב"ם בית הבחירה ה,ה).
#   החומר משמש רק את nikanor_door_N ו-nikanor_door_S. לא נוגע בירוקת (v203) ובמרקם.
# הערה: v206 (tools/model_builds/v206_revuva.py) מוכן ולא הוחל (ממתין לשינוי shot_audit סעיף 4). הסקריפט הזה מקבל v205 או v206.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v207_nikanor_lo_etz.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v207' and not test: print('already v207'); sys.exit(0)
assert sc.get('model_version') in ('v205', 'v206'), sc.get('model_version')
m = bpy.data.materials['corinthian_bronze']
users = sorted(o.name for o in bpy.data.objects if o.type == 'MESH' and m.name in [s.name for s in o.data.materials if s])
assert users == ['nikanor_door_N', 'nikanor_door_S'], users
N = m.node_tree.nodes
h = N['v93_honey']
a = [i for i in h.inputs if i.identifier == 'A_Color'][0]; b = [i for i in h.inputs if i.identifier == 'B_Color'][0]
assert abs(a.default_value[0] - 0.72) < 1e-3 and abs(b.default_value[0] - 0.90) < 1e-3
a.default_value = (0.80, 0.58, 0.26, 1.0)
b.default_value = (0.88, 0.65, 0.31, 1.0)
bb = N['v93_brush_bump']; assert abs(bb.inputs['Strength'].default_value - 0.04) < 1e-4
bb.inputs['Strength'].default_value = 0.015
r = N['v93_rough']
assert abs(r.inputs['To Min'].default_value - 0.45) < 1e-4 and abs(r.inputs['To Max'].default_value - 0.60) < 1e-4
r.inputs['To Min'].default_value = 0.24
r.inputs['To Max'].default_value = 0.55
hb = N['v93_hammer_bump']; assert abs(hb.inputs['Strength'].default_value - 0.06) < 1e-4
hb.inputs['Strength'].default_value = 0.20
m['v207'] = 'דלתות ניקנור לא כעץ: ניגוד גווני ההברשה הוקטן (0.80–0.88), bump הברשה 0.015, ריקוע 0.20, חספוס 0.24–0.55; מראה בלבד'
if not test:
    sc['model_version'] = 'v207'
    sc['v207_note'] = 'corinthian_bronze: brush colour contrast reduced, brush bump 0.015, hammer bump 0.20, roughness 0.24-0.55 - Nikanor door read as wood from the east (V204n). Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v207', outp)
