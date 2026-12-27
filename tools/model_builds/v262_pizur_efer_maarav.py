# v262 – סבב הענן 27.12.2026 14:35. מראה בלבד: השלמת פיזור האפר סביב בסיס התפוח (ממצא 97).
# הממצא (בעין, V261a_tapuach_tzafon, ריצות 52102980772 ו-52105604206): מן הצפון, בשולי הערמה במערב, נשאר קו רך
#   בין האפר לגג. מדידה ב-bpy (סבב זה): בסיס tapuach_ash_mound מגיע עד r 2.25–2.46 ממרכזו (המרבי – 60° ו-270°),
#   ואילו ב-v261 השקיפות מלאה רק עד r 2.25, והרעש (MULTIPLY_ADD 2.6, ‎-0.55) מוריד אותה גם בתוך התחום המלא
#   (alpha_raw יכול לרדת עד 0.45 – כמעט שקוף). לכן במקומות מסוימים שפת הערמה יושבת על גג נקי – הקו.
#   בנוסף: נורמלי tapuach_ash_scatter_v261 פונים מטה (‎-Z; בודק v261 הערה 4).
# התיקון: (1) נורמלי הפיזור נשארים מטה (ראו למטה – היפוך מפיל את T-413). (2) "ליבה" מובטחת: MAXIMUM בין השקיפות של v261 לבין MapRange על הרדיוס –
#   1 עד r 2.55, 0 מ-r 2.75 (SMOOTHSTEP) – כך שכל שפת הערמה (עד 2.46) יושבת על אבק אטום, והכתמים שבחוץ נשארים.
#   (3) העיקר (A/B מקומי 640x360/16 בסבב זה: עם (1)+(2) בלבד הקו נשאר; כשהפיזור מוסתר רואים שזו שפת רצועת הבסיס
#   של הערמה עצמה): בחומר הערמה, בגובה Z 0–0.06 (Object) הנורמל מעורב בהדרגה אל +Z (SMOOTHSTEP) – כך שהבוהן
#   מוארת כמו הגג השטוח שסביבה, ואין מדרגת הצללה בקו החיתוך עם הגג ועם הפיזור. רק הצללה, הגאומטריה לא זזה.
#   הערמה, הגג והגזרים לא זזים (אסרט על תיבות). אין שינוי מידה.
# מקור: "החלו מעלין באפר על גבי התפוח" (תמיד ב,ב); "ותפוח היה באמצע המזבח" (תמיד ב,ב);
#   רמב"ם תמידין ומוספין ב,יג: "וגורפין את הדשן במגרפות מכל צדדי המזבח". מראה האפר – החלטת עיצוב (M073).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v262_pizur_efer_maarav.py work/model.blend [--test] [--out X.blend] [--core 2.55] [--edge 2.75] [--toe 0.06]
import bpy, sys, os
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
CORE = opt('--core', 2.55); EDGE = opt('--edge', 2.75); TOE = opt('--toe', 0.06)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v262' and not test: print('already v262'); sys.exit(0)
assert sc.get('model_version') == 'v261', sc.get('model_version')
def bbox(o):
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return tuple(round(min(v[i] for v in bb), 4) for i in range(3)) + tuple(round(max(v[i] for v in bb), 4) for i in range(3))
keep = [o for o in bpy.data.objects if o.name == 'tapuach_ash_mound' or o.name.startswith('altar') or o.name.startswith('gizrei') or 'maarach' in o.name]
b_keep = {o.name: bbox(o) for o in keep}
ob = bpy.data.objects['tapuach_ash_scatter_v261']
b_sc = bbox(ob)
# (1) נורמלים: נשארים כלפי מטה בכוונה. ניסיון ההיפוך בסבב זה הפיל את measure_guard (T-413: הטבעת 0.006 מעל הגג נספרה
#     "coplanar overlapping faces (same facing)" עם mizbeach__m_ffffff; כשהם פונים מטה היא נספרת back-to-back ומותרת).
#     ב-Cycles כיוון הנורמל הגאומטרי אינו משנה את ההצללה כאן (בודק v261 הערה 4) – לכן אין צורך בהיפוך.
assert ob.data.polygons[0].normal.z < -0.99
# (2) ליבה מובטחת
mat = bpy.data.materials['ash_scatter_v261']
nt = mat.node_tree; N = nt.nodes; L = nt.links
assert 'v262_core' not in N
al = N['v261_alpha']; mix = N['v261_mix']; ln = N['v261_r']
core = N.new('ShaderNodeMapRange'); core.name = 'v262_core'; core.interpolation_type = 'SMOOTHSTEP'
core.inputs['From Min'].default_value = CORE; core.inputs['From Max'].default_value = EDGE
core.inputs['To Min'].default_value = 1.0; core.inputs['To Max'].default_value = 0.0
L.new(ln.outputs['Value'], core.inputs['Value'])
mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.name = 'v262_alpha_max'
L.new(al.outputs['Result'], mx.inputs[0]); L.new(core.outputs['Result'], mx.inputs[1])
L.new(mx.outputs['Value'], mix.inputs['Fac'])
# (3) נורמל הבוהן אל +Z
m2 = bpy.data.materials['ash_T089_tapuach_v213']; N2 = m2.node_tree.nodes; L2 = m2.node_tree.links
assert 'v262_toe_up' not in N2
bsdf2 = N2['Principled BSDF']; bump2 = N2['Bump']; sep2 = N2['v259_sep']
tr2 = N2.new('ShaderNodeMapRange'); tr2.name = 'v262_toe_up'; tr2.interpolation_type = 'SMOOTHSTEP'
tr2.inputs['From Min'].default_value = 0.0; tr2.inputs['From Max'].default_value = TOE
L2.new(sep2.outputs['Z'], tr2.inputs['Value'])
up2 = N2.new('ShaderNodeCombineXYZ'); up2.name = 'v262_up'; up2.inputs['Z'].default_value = 1.0
mx2 = N2.new('ShaderNodeMix'); mx2.name = 'v262_toe_normal'; mx2.data_type = 'VECTOR'
L2.new(tr2.outputs['Result'], mx2.inputs['Factor']); L2.new(up2.outputs[0], mx2.inputs[4]); L2.new(bump2.outputs['Normal'], mx2.inputs[5])
nm2 = N2.new('ShaderNodeVectorMath'); nm2.name = 'v262_toe_norm'; nm2.operation = 'NORMALIZE'
L2.new(mx2.outputs[1], nm2.inputs[0]); L2.new(nm2.outputs[0], bsdf2.inputs['Normal'])
ob['v262'] = 'נורמל בוהן הערמה אל +Z עד Z %.2f;' % TOE + ' ליבה אטומה עד r %.2f, דעיכה עד %.2f (בסיס הערמה עד 2.46); מראה בלבד (ממצא 97)' % (CORE, EDGE)
assert bbox(ob) == b_sc
assert all(bbox(o) == b_keep[o.name] for o in keep)
if not test:
    sc['model_version'] = 'v262'
    sc['v262_note'] = ('mound toe normal blended to +Z for Z<%.2f; ' % TOE) + 'tapuach_ash_scatter_v261: guaranteed opaque core r<=%.2f fading to %.2f (mound base reaches r 2.46). Look only, no measure change.' % (CORE, EDGE)
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v262', outp)
