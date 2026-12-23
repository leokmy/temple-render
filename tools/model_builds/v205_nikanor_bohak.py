# v205 – סבב הענן 23.12.2026 17:35. מראה (חומר) בלבד: שום קודקוד, מידה או מקום לא השתנו.
# הממצא (בעין, V204n_nikanor_N_mimaarav, 1280x720/64, ריצה 51372014188): בכנף הצפונית של דלתות ניקנור (nikanor_door_N),
#   במבט ממערב, הבהק השמש נשרף ללבן כמעט על חצי הכנף העליון, עם פסי הברשה אנכיים. זה הפס הלבן שנראה ב-A/B של סבב 16:34 –
#   לא רעש של 16 דגימות. הסיבה: חספוס corinthian_bronze 0.30–0.45 (v93_rough) על משטח מתכת שטוח וגדול (5x20 אמות)
#   מחזיר את השמש של 10:00 כמעט כמראה. ממזרח (V204n_nikanor_N_mimizrach) – אין פס.
# התיקון: v93_rough – To Min 0.30→0.45, To Max 0.45→0.60. הבהק מתפזר, והנחושת נשארת "מצהיב" (מידות ב,ג; רמב"ם בית הבחירה ה,ה).
#   החומר משמש רק את nikanor_door_N ו-nikanor_door_S. לא נוגע בגוון, בירוקת (v203) ובמרקם.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v205_nikanor_bohak.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v205' and not test: print('already v205'); sys.exit(0)
assert sc.get('model_version') == 'v204', sc.get('model_version')
m = bpy.data.materials['corinthian_bronze']
users = sorted(o.name for o in bpy.data.objects if o.type == 'MESH' and m.name in [s.name for s in o.data.materials if s])
assert users == ['nikanor_door_N', 'nikanor_door_S'], users
r = m.node_tree.nodes['v93_rough']
assert abs(r.inputs['To Min'].default_value - 0.30) < 1e-4 and abs(r.inputs['To Max'].default_value - 0.45) < 1e-4
r.inputs['To Min'].default_value = 0.45
r.inputs['To Max'].default_value = 0.60
m['v205'] = 'הבהק השמש בדלתות ניקנור: חספוס 0.45–0.60 (היה 0.30–0.45), כי הכנף הצפונית נשרפה ללבן ממערב; מראה בלבד'
if not test:
    sc['model_version'] = 'v205'
    sc['v205_note'] = 'corinthian_bronze roughness 0.45-0.60 (was 0.30-0.45): sun glare burnt the north Nikanor door wing. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v205', outp)
