# v286 – סבב הענן 28.12.2026 14:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; הגאומטריה לא זזה.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v286_gargir_efer.py work/model.blend [--test] [--out X.blend]
#        [--gs 110] [--lo 0.34] [--hi 0.66] [--bump 0.5] [--det 10]
#
# ממצא 119 (בעין ב-V285a/b, ריצה 52287233359; הערת הבודק 3 ב-data/checker_2026-12-28_v285_aefer.md):
#   סינר האפר בשולי משכב הגחלים fire__ember_bed_T089 חלק ולבן מדי, כמו קצף או שלג, בלי גרגר;
#   וב-V285b טריז לבן עם שפה ישרה בקצה השמאלי של הגבעה.
#   הסיבה: צבע האפר (קלט B של v281_edge_ash) הוא צבע אחיד אחד (0.74), בלי מרקם ובלי בליטות;
#   ורעש הקצה v280_rim_noise בפירוט 6 – בקנה הקטן הקצה עדיין ישר.
#   התיקון: חומר חדש ember_bed_v286 (עותק של ember_bed_v285; הקודמים נשארים בקובץ, לא נמחקו):
#   (א) גרגר: רעש עדין v286_grain (קנה gs, פירוט 12) ← v286_ash_ramp (אפור כהה lo ← אפור-לבן hi) נכנס ל-B של v281_edge_ash –
#       שונות אפור-לבן בגרגר דק ובכתמים.
#   (ב) בליטות עדינות v286_bump מאותו רעש (עוצמה bump) ל-Normal של ה-BSDF – האפר מחוספס ולא קצף.
#   (ג) פירוט רעש הקצה v280_rim_noise ‏6 ← det (חספוס 0.6 ← 0.68) – הקצה נשבר גם בקנה הקטן (הטריז הישר).
#   הערכים נבחרו ב-A/B מקומי 640x360/16 על V285a/b מתוך שתיים (קנה 70, 0.46–0.80, בליטות 0.25 – שיפור קלוש; קנה 110, 0.34–0.66, בליטות 0.5 – גרגר ניכר). פרמטרים חזותיים, לא מידה.
#   מקורות: משנה תמיד א,ד – "המאכלות הפנימיות"; רמב"ם תמידין ומוספין ב,יב – "הגחלים שנתאכלו בלב האש";
#   מקום המערכה: תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז. גוון האפר וגרגרו – הנחת מודל חזותית.
#   הקודקודים והפאות לא משתנים (assert).
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
GS = arg('--gs', 110.0); LO = arg('--lo', 0.34); HI = arg('--hi', 0.66); BUMP = arg('--bump', 0.5); DET = arg('--det', 10.0)
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v286' and not test: print('already v286'); sys.exit(0)
assert sc.get('model_version') == 'v285', sc.get('model_version')

ob = D.objects['fire__ember_bed_T089']
me = ob.data
assert me.users == 1 and len(ob.material_slots) == 1
assert ob.material_slots[0].material.name == 'ember_bed_v285'
co0 = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
nf0 = len(me.polygons)

src = D.materials['ember_bed_v285']
m = D.materials.get('ember_bed_v286') or src.copy()
m.name = 'ember_bed_v286'
src.use_fake_user = True
nt = m.node_tree; N = nt.nodes
coord = N['v276_coord']; mix = N['v281_edge_ash']; bsdf = N['Principled BSDF']; rn = N['v280_rim_noise']
mixB = [i for i in mix.inputs if i.name == 'B' and i.type == 'RGBA'][0]
assert mix.data_type == 'RGBA' and not mixB.is_linked and not bsdf.inputs['Normal'].is_linked

g = N.get('v286_grain') or N.new('ShaderNodeTexNoise'); g.name = 'v286_grain'
g.inputs['Scale'].default_value = GS; g.inputs['Detail'].default_value = 12.0; g.inputs['Roughness'].default_value = 0.7
nt.links.new(coord.outputs['Object'], g.inputs['Vector'])
r = N.get('v286_ash_ramp') or N.new('ShaderNodeValToRGB'); r.name = 'v286_ash_ramp'
e = r.color_ramp.elements
e[0].position = 0.36; e[0].color = (LO, LO * 0.97, LO * 0.92, 1)
e[1].position = 0.64; e[1].color = (HI, HI * 0.98, HI * 0.94, 1)
nt.links.new(g.outputs['Fac'], r.inputs['Fac'])
nt.links.new(r.outputs['Color'], mixB)
b = N.get('v286_bump') or N.new('ShaderNodeBump'); b.name = 'v286_bump'
b.inputs['Strength'].default_value = BUMP; b.inputs['Distance'].default_value = 0.004
nt.links.new(g.outputs['Fac'], b.inputs['Height'])
nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])
rn.inputs['Detail'].default_value = DET; rn.inputs['Roughness'].default_value = 0.68
m['v286'] = f'משכב גחלים: גרגר ושונות אפור-לבן באפר (קנה {GS}, {LO}–{HI}, בליטות {BUMP}), פירוט רעש הקצה {DET} (ממצא 119; מראה בלבד)'

ob.material_slots[0].material = m
me.update()
assert len(me.polygons) == nf0
assert [tuple(round(c, 6) for c in v.co) for v in me.vertices] == co0
ob['v286'] = 'משכב הגחלים בחומר ember_bed_v286 (גרגר באפר ושוליים שבורים; מראה בלבד)'

if not test:
    sc['model_version'] = 'v286'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v286 ok', outp, GS, LO, HI, BUMP, DET)
