# v56 – ישני בית המוקד מתכסים בכסות עצמן גם על הראש (T-586); להבות המדורה – שיפוע אש ולא "קוצים" לבנים (T-584).
# סוכן א, לילה כט, 9.12.2026. בסיס: v55 של T-611 (בגדי הקודש כנגד הראש) + v55_sfalim_tavla.py (T-597) – ראו שם.
# שימוש: python3 -I tools/model_builds/v56_kesut_lehavot.py work/model.blend   (שומר את הקובץ במקומו)
#
# א. T-586 – משנה תמיד א,א (נוסח data/texts): "ומתכסין בכסות עצמן". ב-v54 ראשי הישנים (yashen_*_rosh) נראו ככדורים כהים.
#    לכל ראש נוסף yashen_*_kafal – קפל של הכסות (צמר, אותו חומר של yashen_*_kesut) המכסה את הראש מלמעלה ומן הצדדים,
#    כך שהשוכב נראה עטוף. הראש עצמו לא נמחק (מוסתר בתוך הקפל); אין פנים (החלטת מיכאל). אין שינוי באורך (3.5 אמות) ובמיקום.
# ב. T-584 – fire__moked_medura_flames: החומר moked_medura_flame_v53 היה פולט אחיד (חזק 18, alpha 0.85), והקונוסים נראו
#    כקוצים לבנים דרך הפתח. חומר חדש moked_medura_flame_v56: פליטה בשיפוע לאורך הגובה (מקואורדינטות Generated) –
#    בבסיס אדום-כתום חזק, למעלה צהבהב חלש ושקוף (Mix עם Transparent), "אש רבוצה" נמוכה. מקור: תמיד א,א "ומדורה היתה שם";
#    מידות א,ו ופיה"מ לרמב"ם וברטנורא שם ("שמתחמם בה הכהן"). אין שינוי בגאומטריה, באור L_moked_medura או במידה.
import bpy, bmesh, sys
from mathutils import Vector

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v56': print('already v56'); sys.exit(0)
assert sc.get('model_version') == 'v55', sc.get('model_version')
assert D.objects.get('sefel_mayim') is not None, 'קודם v55_sfalim_tavla.py (T-597)'

col = D.collections['moked_yeshenim_v54']

# ---- א. קפל הכסות על הראש
n = 0
for o in [o for o in D.objects if o.name.startswith('yashen_') and o.name.endswith('_rosh')]:
    base = o.name[:-len('_rosh')]
    kes = D.objects[base + '_kesut']
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    mn = Vector([min(v[i] for v in vs) for i in range(3)]); mx = Vector([max(v[i] for v in vs) for i in range(3)])
    c = (mn + mx) / 2; s = mx - mn
    kv = [kes.matrix_world @ v.co for v in kes.data.vertices]
    kc = Vector([sum(v[i] for v in kv) / len(kv) for i in range(3)])
    d = Vector((kc.x - c.x, kc.y - c.y, 0.0)); d = d.normalized() if d.length > 1e-6 else Vector((0, 0, 0))
    # הקפל: מעט גדול מן הראש, מוסט מעט אל הגוף ולמעלה – מכסה את הראש ומתחבר לכסות
    cc = c + d * 0.10 + Vector((0, 0, 0.04))
    sz = Vector((s.x * 1.22 + abs(d.x) * 0.22, s.y * 1.22 + abs(d.y) * 0.22, s.z * 1.08))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=22, v_segments=12, radius=0.5)
    for v in bm.verts:
        p = Vector((v.co.x * sz.x, v.co.y * sz.y, v.co.z * sz.z))
        if p.z < -0.18 * sz.z: p.z = -0.18 * sz.z      # תחתית שטוחה – מונח על הבגדים המקופלים
        v.co = cc + p
    me = D.meshes.new(base + '_kafal'); bm.to_mesh(me); bm.free(); me.materials.append(kes.data.materials[0])
    for p in me.polygons: p.use_smooth = True
    k = D.objects.new(base + '_kafal', me); col.objects.link(k)
    for key in ('kind', 'source', 'title_he'):
        if key in kes: k[key] = kes[key]
    k['T'] = 'T-586'; k['version'] = 'v56'; k['face'] = 'none'
    k['note'] = 'קפל הכסות על הראש – "ומתכסין בכסות עצמן" (תמיד א,א)'
    n += 1
print('kafal', n)

# ---- ב. להבות המדורה – שיפוע
fl = D.objects['fire__moked_medura_flames']
fm = D.materials.new('moked_medura_flame_v56'); fm.use_nodes = True
nt = fm.node_tree; N = nt.nodes; Lk = nt.links
for x in list(N): N.remove(x)
out = N.new('ShaderNodeOutputMaterial')
tc = N.new('ShaderNodeTexCoord')
sep = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Generated'], sep.inputs[0])
ramp = N.new('ShaderNodeValToRGB'); Lk.new(sep.outputs['Z'], ramp.inputs['Fac'])
e = ramp.color_ramp.elements
e[0].position = 0.0; e[0].color = (1.0, 0.22, 0.03, 1)
e[1].position = 0.75; e[1].color = (1.0, 0.62, 0.18, 1)
em = N.new('ShaderNodeEmission'); Lk.new(ramp.outputs['Color'], em.inputs['Color'])
st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY_ADD'      # עוצמה: 9 בבסיס, יורדת למעלה
Lk.new(sep.outputs['Z'], st.inputs[0]); st.inputs[1].default_value = -7.0; st.inputs[2].default_value = 9.0
Lk.new(st.outputs[0], em.inputs['Strength'])
tr = N.new('ShaderNodeBsdfTransparent')
fac = N.new('ShaderNodeMapRange'); Lk.new(sep.outputs['Z'], fac.inputs['Value'])
fac.inputs['From Min'].default_value = 0.05; fac.inputs['From Max'].default_value = 0.95
fac.inputs['To Min'].default_value = 0.0; fac.inputs['To Max'].default_value = 1.0; fac.interpolation_type = 'SMOOTHSTEP'
mix = N.new('ShaderNodeMixShader')
Lk.new(fac.outputs['Result'], mix.inputs['Fac']); Lk.new(em.outputs[0], mix.inputs[1]); Lk.new(tr.outputs[0], mix.inputs[2])
Lk.new(mix.outputs[0], out.inputs['Surface'])
try: fm.surface_render_method = 'BLENDED'
except Exception: pass
old = fl.data.materials[0] if fl.data.materials else None
if old: old.use_fake_user = True   # לא מוחקים – החומר הקודם נשמר
fl.data.materials.clear(); fl.data.materials.append(fm)
fl['T_v56'] = 'T-584: חומר בשיפוע (בסיס אדום-כתום, קצה שקוף) – אש רבוצה; החומר הקודם moked_medura_flame_v53 נשמר בקובץ'

sc['model_version'] = 'v56'
sc['v56_note'] = ('T-586: yashen_*_kafal – קפל הכסות על ראשי הישנים (תמיד א,א "ומתכסין בכסות עצמן"); '
                  'T-584: fire__moked_medura_flames בחומר moked_medura_flame_v56 – שיפוע אש ושקיפות בקצה')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v56')
