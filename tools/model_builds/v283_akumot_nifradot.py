# v283 – סבב הענן 28.12.2026 12:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v283_akumot_nifradot.py work/model.blend [--test] [--out X.blend]
#
# ממצא 116 (בעין ב-V282a/b, ריצה 52268098394; הערת הבודק 1 של v282): השיפור של v282 כמעט לא נראה –
#   קצה משכב הגחלים fire__ember_bed_T089 עדיין הילה אפורה רכה.
#   הסיבה: צבע האפר והשקיפות נשענו על אותה עקומה (v281_fade, ‏0.58→0.72 על v279_rad), ולכן במקום שהצבע כבר
#   אפר בהיר, ה-Alpha כבר קרוב ל-0.1 – האפר הבהיר כמעט שקוף, וברצועת הביניים שולט הבסיס הכהה.
#   התיקון: חומר חדש ember_bed_v283 (עותק של ember_bed_v282; הקודמים נשארים בקובץ, לא נמחקו):
#   (א) עקומת צבע נפרדת v283_color_fade: ‏0.45→0.62 על v279_rad (Smoother Step) – האפר הבהיר נכנס מוקדם, אטום.
#   (ב) עקומת שקיפות נפרדת v283_alpha_fade: ‏0.64→0.72 – הקצה נמס בגג רק ברצועה הדקה האחרונה.
#   v281_fade נשאר בעץ ואינו מחובר. הערכים פרמטרים חזותיים, לא מידות.
#   מקורות: משנה תמיד א,ד – "המאכלות הפנימיות"; רמב"ם תמידין ומוספין ב,יב – "הגחלים שנתאכלו בלב האש";
#   מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז. האפר הבהיר בקצה – הנחת מודל חזותית.
#   הקודקודים והפאות לא משתנים (assert).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v283' and not test: print('already v283'); sys.exit(0)
assert sc.get('model_version') == 'v282', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert me.users == 1 and len(ob.material_slots) == 1
assert ob.material_slots[0].material.name == 'ember_bed_v282'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v282']
m = D.materials.get('ember_bed_v283') or src.copy()
m.name = 'ember_bed_v283'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes; L = nt.links
def node(name, kind):
    n = N.get(name) or N.new(kind); n.name = name; return n
def ramp(name, lo, hi):
    r = node(name, 'ShaderNodeMapRange'); r.clamp = True; r.interpolation_type = 'SMOOTHERSTEP'
    r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi
    r.inputs['To Min'].default_value = 0.0; r.inputs['To Max'].default_value = 1.0
    L.new(N['v279_rad'].outputs['Value'], r.inputs['Value']); return r

cf = ramp('v283_color_fade', 0.45, 0.62)
af = ramp('v283_alpha_fade', 0.64, 0.72)
L.new(cf.outputs['Result'], N['v281_fade_k'].inputs[0])
L.new(af.outputs['Result'], N['v281_alpha'].inputs[0])
assert not N['v281_fade'].outputs['Result'].is_linked
m['v283'] = 'משכב גחלים: עקומת צבע (0.45–0.62) ועקומת שקיפות (0.64–0.72) נפרדות (ממצא 116; מראה בלבד)'

ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v283'] = 'משכב הגחלים בחומר ember_bed_v283 (צבע ושקיפות בעקומות נפרדות; מראה בלבד)'

if not test:
    sc['model_version'] = 'v283'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v283 ok', outp)
