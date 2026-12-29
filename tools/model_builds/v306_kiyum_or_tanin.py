# v306 – סבב הענן 29.12.2026 09:35. מראה בלבד: אין מידה חדשה ואין מידה שמשתנה; קודקודי הרשת לא זזים.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v306_kiyum_or_tanin.py work/model.blend [--test] [--out X.blend]
#        [--k 0.95] [--z0 -0.05] [--z1 0.3] [--pc 0.022] [--ash 0.008] [--scale 9] [--edge 0.04] [--nmin 0.7] [--sheen 0.02] [--dep 0.3]
#
# ממצא 138 (ענן 29.12 07:34; נסגר בחלקו ב-v305): בשמש מול המצלמה (V305n, ריצה 52468501656, נבדק בעין בסבב הזה) עצי מערכת
#   הקיום עדיין נראים כעץ אפור-חום יבש שלא נשרף – רק פס כתום דק בתחתית. שכבת הפחם של v305 (0.03 ×0.7) חלשה מכדי להיראות,
#   והיא מוסתרת בברק ובמרקם הסיבים.
#   התיקון, בחומר עצי הקיום בלבד (maarachah_wood_embers_v301_kiyum; fire__logs_T084 בחומר v299 בלי שינוי): "עור תנין" –
#   הדגם האופייני של עץ שנחרך על האש: גושים של פחם שחור-מט עם ברק כסוף קל, ובסדקים שביניהם עומק כהה עוד יותר (סדק בהיר נראה כרשת מצוירת – נדחה ב-A/B).
#   Voronoi (מרחק לשפה, קואורדינטות אובייקט, קנה --scale) קובע את הסדקים (רוחב --edge). המסכה: נורמל Z בין --z0 ל---z1
#   (הצד העליון והצדדים – הפונים אל האש שמעל), כפול רעש v305 במיפוי משלו (--nmin–1; שלא תהיה חגורה אחידה, אבל שהפחם ייראה), כפול (1−cap) – החתכים בלי שינוי,
#   בעוצמה --k. באזור המסכה: צבע פחם --pc בגושים ו---ash בסדקים, שקועים בבליטה (--dep), חספוס 0.92, ברק 0.12 ו-Sheen --sheen (פחם מט; האפור של v305 בא מן הברק).
#   הצד התחתון והמוצל (Z<z0) בלי שינוי – ממצא 136 לא חוזר.
#   מקורות: מערכת הקיום – רמב"ם תמידין ומוספין ב,ד–ה, ט ("לקיים מצות האש"; "ומצית בה את האש"); יומא ד,ו (מחלוקת:
#   ר"מ ארבע, ר' יוסי שלוש, ר' יהודה שתיים; יומא מה,א); הרמב"ם פוסק שלוש – כמו measures.json.
#   עצי המערכה – תמיד ב,ג–ה; רמב"ם ב,ז–ח. דגם החריכה – הנחת מודל חזותית (עץ על אש דולקת).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = args[0]; test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
def arg(n, d): return float(args[args.index(n) + 1]) if n in args else d
K = arg('--k', 0.95); Z0 = arg('--z0', -0.05); Z1 = arg('--z1', 0.3); PC = arg('--pc', 0.022); ASH = arg('--ash', 0.008)
SCALE = arg('--scale', 9.0); EDGE = arg('--edge', 0.04)
NMIN = arg('--nmin', 0.7); SHM = arg('--sheen', 0.02); DEP = arg('--dep', 0.3)
assert 0.2 <= K <= 1.0 and 0.01 <= PC <= 0.06 and 0.003 <= ASH <= 0.35 and -0.5 <= Z0 < Z1 <= 1.0 and 2 <= SCALE <= 40 and 0.01 <= EDGE <= 0.2 and 0.0 <= SHM <= 0.08 and 0.0 <= DEP <= 1.0 and 0.0 <= NMIN <= 1.0
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v306' and not test: print('already v306'); sys.exit(0)
assert sc.get('model_version') == 'v305', sc.get('model_version')
m = D.materials['maarachah_wood_embers_v301_kiyum']
assert m.users == 1, m.users          # רק עצי הקיום משתמשים בחומר הזה
T = m.node_tree; N = T.nodes; L = T.links
assert 'v306_mask' not in N and 'v305_top_mask' in N
ob = D.objects['fire__logs_T089_kiyum']; me = ob.data
co0 = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
bs = N['Principled BSDF']
bc = bs.inputs['Base Color']; ro = bs.inputs['Roughness']; spi = bs.inputs['Specular IOR Level']
assert bc.links[0].from_node.name == 'v299_avak_mix' and ro.links[0].from_node.name == 'v299_rough' and spi.links[0].from_node.name == 'v299_spec'
src_bc = bc.links[0].from_socket; src_ro = ro.links[0].from_socket; src_sp = spi.links[0].from_socket
cap = N['v299_cap']; geo = N['v305_geo']; nz5 = N['v305_noise']
x0, y0 = bs.location.x - 600, bs.location.y - 900
def nn(t, name, dx, dy):
    n = N.new(t); n.name = name; n.location = (x0 + dx, y0 + dy); return n
sep = nn('ShaderNodeSeparateXYZ', 'v306_nz', -1000, 0)
rz = nn('ShaderNodeMapRange', 'v306_zmask', -800, 0)
rz.inputs['From Min'].default_value = Z0; rz.inputs['From Max'].default_value = Z1
inv = nn('ShaderNodeMath', 'v306_nocap', -800, -200); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
rn = nn('ShaderNodeMapRange', 'v306_noise_mask', -800, -150)       # הרעש של v305, במיפוי חזק יותר (שם 0.35–1)
rn.inputs['From Min'].default_value = 0.32; rn.inputs['From Max'].default_value = 0.52
rn.inputs['To Min'].default_value = NMIN; rn.inputs['To Max'].default_value = 1.0
L.new(nz5.outputs['Fac'], rn.inputs['Value'])
m1 = nn('ShaderNodeMath', 'v306_m1', -600, 0); m1.operation = 'MULTIPLY'
m2 = nn('ShaderNodeMath', 'v306_m2', -400, 0); m2.operation = 'MULTIPLY'
mk = nn('ShaderNodeMath', 'v306_mask', -200, 0); mk.operation = 'MULTIPLY'; mk.inputs[1].default_value = K
tc = nn('ShaderNodeTexCoord', 'v306_tc', -1000, -400)
vo = nn('ShaderNodeTexVoronoi', 'v306_voronoi', -800, -400); vo.feature = 'DISTANCE_TO_EDGE'
vo.inputs['Scale'].default_value = SCALE
if 'Randomness' in vo.inputs: vo.inputs['Randomness'].default_value = 0.85
ce = nn('ShaderNodeMapRange', 'v306_sedek', -600, -400)
ce.inputs['From Min'].default_value = 0.0; ce.inputs['From Max'].default_value = EDGE
ce.inputs['To Min'].default_value = 1.0; ce.inputs['To Max'].default_value = 0.0
cc = nn('ShaderNodeMix', 'v306_gush_sedek', -400, -400); cc.data_type = 'RGBA'
cc.inputs[6].default_value = (PC, PC * 0.92, PC * 0.85, 1.0)                 # גוש פחם
cc.inputs[7].default_value = (ASH, ASH * 0.97, ASH * 0.92, 1.0)              # אפר בסדק
fm = nn('ShaderNodeMix', 'v306_char_mix', 0, 0); fm.data_type = 'RGBA'
rm = nn('ShaderNodeMix', 'v306_rough_mix', 0, -250); rm.data_type = 'FLOAT'; rm.inputs[3].default_value = 0.92
sm = nn('ShaderNodeMix', 'v306_spec_mix', 0, -450); sm.data_type = 'FLOAT'; sm.inputs[3].default_value = 0.12
L.new(geo.outputs['Normal'], sep.inputs[0]); L.new(sep.outputs['Z'], rz.inputs['Value'])
L.new(cap.outputs['Fac'], inv.inputs[1])
L.new(rz.outputs['Result'], m1.inputs[0]); L.new(rn.outputs['Result'], m1.inputs[1])
L.new(m1.outputs[0], m2.inputs[0]); L.new(inv.outputs[0], m2.inputs[1])
L.new(m2.outputs[0], mk.inputs[0])
L.new(tc.outputs['Object'], vo.inputs['Vector']); L.new(vo.outputs['Distance'], ce.inputs['Value'])
L.new(ce.outputs['Result'], cc.inputs[0])
L.new(mk.outputs[0], fm.inputs[0]); L.new(src_bc, fm.inputs[6]); L.new(cc.outputs[2], fm.inputs[7])
L.new(mk.outputs[0], rm.inputs[0]); L.new(src_ro, rm.inputs[2])
L.new(mk.outputs[0], sm.inputs[0]); L.new(src_sp, sm.inputs[2])
# Sheen באזור החריכה (האפור של v305 בא גם ממנו) ועומק הסדקים בבליטה
sh0 = bs.inputs['Sheen Weight']; assert not sh0.is_linked and abs(sh0.default_value - 0.08) < 1e-3
shm = nn('ShaderNodeMix', 'v306_sheen_mix', 0, -650); shm.data_type = 'FLOAT'
shm.inputs[2].default_value = 0.08; shm.inputs[3].default_value = SHM
L.new(mk.outputs[0], shm.inputs[0]); L.new(shm.outputs[0], sh0)
bump = N['Bump']; bh = bump.inputs['Height']; src_h = bh.links[0].from_socket
cd = nn('ShaderNodeMath', 'v306_sedek_omek', 200, -800); cd.operation = 'MULTIPLY'
cd2 = nn('ShaderNodeMath', 'v306_sedek_omek2', 400, -800); cd2.operation = 'MULTIPLY'; cd2.inputs[1].default_value = DEP
hs = nn('ShaderNodeMath', 'v306_height', 600, -800); hs.operation = 'SUBTRACT'
L.new(ce.outputs['Result'], cd.inputs[0]); L.new(mk.outputs[0], cd.inputs[1]); L.new(cd.outputs[0], cd2.inputs[0])
L.new(src_h, hs.inputs[0]); L.new(cd2.outputs[0], hs.inputs[1]); L.new(hs.outputs[0], bh)
assert bh.links[0].from_node == hs and sh0.links[0].from_node == shm
L.new(fm.outputs[2], bc); L.new(rm.outputs[0], ro); L.new(sm.outputs[0], spi)
assert bc.links[0].from_node == fm and ro.links[0].from_node == rm and spi.links[0].from_node == sm
assert all(s.is_linked for s in (sep.inputs[0], rz.inputs['Value'], inv.inputs[1], m1.inputs[0], m1.inputs[1], m2.inputs[0], m2.inputs[1],
                                 mk.inputs[0], vo.inputs['Vector'], ce.inputs['Value'], cc.inputs[0], fm.inputs[0], fm.inputs[6], fm.inputs[7],
                                 rm.inputs[0], rm.inputs[2], sm.inputs[0], sm.inputs[2]))
# החומר של הגזרים הגדולים לא נגע
v299 = D.materials['maarachah_wood_embers_v299'].node_tree.nodes
assert 'v306_mask' not in v299
assert [s.material.name for s in D.objects['fire__logs_T084'].material_slots] == ['maarachah_wood_embers_v299']
m['v306'] = f'עצי הקיום: עור תנין – גושי פחם {PC} וסדקים {ASH} בעומק {DEP}, Sheen {SHM} (Voronoi {SCALE}, {EDGE}) בצד הפונה מעלה (Z {Z0}–{Z1}, ×{K}), חספוס 0.92, ברק 0.12 – ממצא 138; מראה בלבד'
assert [tuple(round(c, 5) for c in v.co) for v in me.vertices] == co0
ob['v306'] = 'עצי הקיום: חריכת עור תנין בצד העליון, כעץ על אש דולקת (ממצא 138); מראה בלבד'
if not test:
    sc['model_version'] = 'v306'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v306 ok', outp, K, Z0, Z1, PC, ASH, SCALE, EDGE)
