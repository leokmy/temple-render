# v143 – סבב הענן, 18.12.2026 06:35. מראה בלבד: שום קודקוד, שום עצם ושום מידה לא שונו; שונו רק ערכים בעץ הצמתים
#   של החומר v132_chatach_etz (חתך הגזרים) שנבנה ב-v142.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v143_nigud_tabaot.py work/model.blend [--test]  (שומר במקומו)
#
# ממצא 46 (ג) (ענן 04:35–05:35, TP24g/TP27): בפנורמה 2048 מתשע אמות חתכי הגזרים נראים בגוון עץ אחיד; הטבעות (מרווח
#   כ-2 ס"מ, כהות 0.55) קטנות וחלשות מכדי להיראות, ורואים רק את שפת הקליפה.
#   התיקון: (1) טבעות רחבות יותר (Scale 16→10, כ-3 ס"מ) וכהות יותר (0.55→0.38), קו כהה רחב מעט (From Min 0.72→0.62);
#   (2) עץ לב כהה ורחב (עד d≈0.5) מול עץ צעיר בהיר – הניגוד הטונלי הזה נקרא גם ממרחק, כשהטבעות עצמן כבר אינן נפרדות.
# מקור: מידות ב,ה; תמיד ב,ג. מראה החתך עצמו אינו במקור – מראה בלבד.
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v143' and not test: print('already v143'); sys.exit(0)
assert sc.get('model_version') == 'v142', sc.get('model_version')

m = bpy.data.materials['v132_chatach_etz']
N = m.node_tree.nodes
wave = [n for n in N if n.bl_idname == 'ShaderNodeTexWave' and n.wave_type == 'RINGS']
assert len(wave) == 1, wave
wave = wave[0]
wave.inputs['Scale'].default_value = 10.0
ring = wave.outputs['Fac'].links[0].to_node
assert ring.bl_idname == 'ShaderNodeMapRange'
ring.inputs['From Min'].default_value = 0.62
ring.inputs['To Max'].default_value = 0.38

ramps = [n for n in N if n.bl_idname == 'ShaderNodeValToRGB' and len(n.color_ramp.elements) == 7]
assert len(ramps) == 1, ramps
cr = ramps[0].color_ramp
while len(cr.elements) > 2: cr.elements.remove(cr.elements[1])
stops = [(0.0, (0.38, 0.25, 0.15)), (0.10, (0.55, 0.40, 0.26)), (0.46, (0.66, 0.50, 0.34)), (0.56, (1.02, 0.96, 0.88)),
         (0.80, (1.14, 1.09, 1.02)), (0.88, (0.95, 0.85, 0.72)), (0.92, (0.42, 0.30, 0.20)), (1.0, (0.30, 0.21, 0.14))]
cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
for p, c in stops[1:-1]:
    e = cr.elements.new(p); e.color = (*c, 1)

if not test:
    sc['model_version'] = 'v143'
bpy.ops.wm.save_mainfile(filepath=f)
print('v143 ok', sc.get('model_version'))
