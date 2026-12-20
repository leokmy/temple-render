# v175 – סבב הענן 20.12.2026 21:35. מראה בלבד: תאורה בלבד (בלי גאומטריה, בלי מידה, בלי עצם נראה).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v175_or_bamedura.py work/model.blend [--test] [--out X.blend] [--w 200] [--top-color 1,0.5,0.2] [--top-w 80]
#
# ממצא בעין (TP23y מול TP23x, סבב 20:35): האש חיוורת, אפרסק-ורוד, ונבלעת בקירות הבהירים; הקירות מעל המדורה לא מקבלים ממנה
#   אור כתום, ושולי המשכב כהים. הסיבה: אור הנקודה היחיד של המדורה (L_moked_medura, 210W) תלוי ב-z 18.2 – 0.65 מ' מעל קצות
#   הלשונות – בגוון שמנת (1,0.64,0.32), ולכן מאיר את הלשכה כמנורה ניטרלית מלמעלה ולא כאש מלמטה.
# התיקון (מראה בלבד):
#   א. אור נקודה חדש וחם (~1800K) בתוך גוף האש, בגובה אמצע הלשונות, רדיוס קטן – הקירות והמעלות מקבלים אור כתום מלמטה,
#      עם צללים מן הגחלים ומן השפה.
#   ב. L_moked_medura נשאר במקומו, עוצמתו יורדת 210W→80W וגוונו מתחמם (1,0.50,0.20) – פחות "מנורה" ניטרלית מלמעלה.
#   A/B מקומי 640x360/16 (מצלמה צמודה + TP23 רחב + פנורמה 512): v174 / 160W+210W / 200W+80W / 260W+20W.
#   160+210 – הקירות כתומים אבל כל החדר בהיר יותר והאש בלי ניגוד; 260+20 – התקרה כהה מדי; 200+80 נבחר (מעבר אור מלמטה).
#   visual_qa בפנורמה 512/16: v174 שחור 3.17%, 200+80 – 3.24%.
#   אינו נראה במצלמה (visible_camera=False), ואין טענה למקור אור חדש: זה האור של המדורה עצמה.
# מקור למקום המדורה ולקיומה כמו v153–v174: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); פירוש המשניות לרמב"ם, מידות א,ו.
import bpy, sys
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
W = float(args[args.index('--w') + 1]) if '--w' in args else 200.0
TOPW = float(args[args.index('--top-w') + 1]) if '--top-w' in args else 80.0
TOPC = tuple(float(x) for x in (args[args.index('--top-color') + 1] if '--top-color' in args else '1,0.5,0.2').split(','))
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v175' and not test: print('already v175'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v174', sc.get('model_version')
assert 'L_moked_lev_v175' not in D.objects

# מרכז גוף האש: מרכז תיבת הלשונות ב-xy, אמצע הגובה שבין הבסיס לקצה
fl = D.objects['fire__moked_medura_lehavot_v153']
bb = [fl.matrix_world @ Vector(v) for v in fl.bound_box]
cx = sum(p.x for p in bb) / 8; cy = sum(p.y for p in bb) / 8
z0 = min(p.z for p in bb); z1 = max(p.z for p in bb)
cz = z0 + 0.35 * (z1 - z0)

src = D.objects['L_moked_medura']
ld = D.lights.new('L_moked_lev_v175', 'POINT')
ld.energy = W
ld.color = (1.0, 0.40, 0.11)          # ~1800K, אור גחלים ולשונות
ld.shadow_soft_size = 0.25            # גוף האש קטן – צללים רכים אבל מוגדרים
ld['v175'] = 'אור המדורה מתוך גוף האש – מראה בלבד, לא מקור אור חדש'
o = D.objects.new('L_moked_lev_v175', ld)
for c in src.users_collection: c.objects.link(o)
o.location = (cx, cy, cz)
o.visible_camera = False
o.visible_glossy = True

src.data.color = TOPC
src.data['v175_color_was'] = '1.0,0.64,0.32'
if TOPW is not None:
    src.data['v175_energy_was'] = src.data.energy
    src.data.energy = TOPW

if not test:
    sc['model_version'] = 'v175'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v175 ok', outp, W, TOPC, (round(cx, 3), round(cy, 3), round(cz, 3)))
