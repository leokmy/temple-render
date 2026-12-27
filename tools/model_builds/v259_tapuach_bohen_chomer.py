# v259 – סבב הענן 27.12.2026 11:35. מראה בלבד, חומר בלבד: ash_T089_tapuach_v213 (ערמת האפר שעל התפוח). אין שינוי בקודקודים.
# הממצא (ממצא 63, בעין, V258a_tapuach_karov, ריצה 52090408342): אחרי v258 השוליים קעורים, אבל קו המגע בין הערמה לגג עדיין
#   נראה כקו חד – מרקם האפר (שני Bump: גרגרים וגושים) נגמר בבת אחת מול טיח הגג החלק, והאפר בהיר בכ-5% מן הגג שלידו
#   (ממוצע פיקסלים: שולי הערמה 194/185/175, הגג משמאל לבוהן 191/182/172).
# התיקון: לפי גובה מקומי (Texture Coordinate Object, Z): מ-0 עד 0.15 אמה – מעבר smoothstep. בבסיס עוצמת שני ה-Bump יורדת ל-0.15
#   מן המקור, והגוון כפול 0.95 (כגוון הגג); מעל 0.15 – בלי שינוי. כך האפר "נפרש" אל הגג בלי שפה.
# מקור: "החלו מעלין באפר על גבי התפוח" (תמיד ב,ב); רמב"ם תמידין ומוספין ב,יג. צורת הערמה ומראה האפר – החלטת עיצוב (M073).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v259_tapuach_bohen_chomer.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def opt(k, d): return float(args[args.index(k) + 1]) if k in args else d
H = opt('--h', 0.15); BUMP0 = opt('--bump0', 0.15); TINT = opt('--tint', 0.95)
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v259' and not test: print('already v259'); sys.exit(0)
assert sc.get('model_version') == 'v258', sc.get('model_version')
o = bpy.data.objects['tapuach_ash_mound']
m = bpy.data.materials['ash_T089_tapuach_v213']
assert [s.material for s in o.material_slots] == [m]
assert m.users == 1, m.users
nt = m.node_tree; N = nt.nodes; Lk = nt.links
assert 'v259_toe' not in N
bsdf = N['Principled BSDF']; tc = N['Texture Coordinate']
sep = N.new('ShaderNodeSeparateXYZ'); sep.name = 'v259_sep'
Lk.new(tc.outputs['Object'], sep.inputs['Vector'])
mr = N.new('ShaderNodeMapRange'); mr.name = 'v259_toe'; mr.interpolation_type = 'SMOOTHSTEP'
mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = H
mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 1.0
Lk.new(sep.outputs['Z'], mr.inputs['Value'])
# גוון
col_link = [l for l in Lk if l.to_node == bsdf and l.to_socket.name == 'Base Color']; assert len(col_link) == 1
src = col_link[0].from_socket; Lk.remove(col_link[0])
tint = N.new('ShaderNodeMix'); tint.name = 'v259_tint'; tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
tint.inputs['Factor'].default_value = 1.0; tint.inputs[7].default_value = (TINT, TINT, TINT, 1)
Lk.new(src, tint.inputs[6])
mix = N.new('ShaderNodeMix'); mix.name = 'v259_tint_mix'; mix.data_type = 'RGBA'
Lk.new(mr.outputs['Result'], mix.inputs['Factor']); Lk.new(tint.outputs[2], mix.inputs[6]); Lk.new(src, mix.inputs[7])
Lk.new(mix.outputs[2], bsdf.inputs['Base Color'])
# עוצמת ה-Bump
bf = N.new('ShaderNodeMapRange'); bf.name = 'v259_bump_fac'
bf.inputs['From Min'].default_value = 0.0; bf.inputs['From Max'].default_value = 1.0
bf.inputs['To Min'].default_value = BUMP0; bf.inputs['To Max'].default_value = 1.0
Lk.new(mr.outputs['Result'], bf.inputs['Value'])
for bn in ('Bump', 'v213_bump_lump'):
    b = N[bn]; s0 = b.inputs['Strength'].default_value
    assert not b.inputs['Strength'].is_linked
    mu = N.new('ShaderNodeMath'); mu.name = 'v259_str_' + bn; mu.operation = 'MULTIPLY'
    mu.inputs[1].default_value = s0
    Lk.new(bf.outputs['Result'], mu.inputs[0]); Lk.new(mu.outputs['Value'], b.inputs['Strength'])
print('v259 nodes added; H %.2f bump0 %.2f tint %.2f' % (H, BUMP0, TINT))
o['v259'] = 'מעבר בחומר בשולי התפוח: ב-0.15 אמה התחתונות הגרגור נחלש והגוון כגוון הגג – בלי שפה חדה; מראה בלבד (תמיד ב,ב)'
if not test:
    sc['model_version'] = 'v259'
    sc['v259_note'] = 'ash_T089_tapuach_v213: toe blend by object Z 0-%.2f (smoothstep): bump strength x%.2f->1, color x%.2f->1. Material only, look only.' % (H, BUMP0, TINT)
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v259', outp)
