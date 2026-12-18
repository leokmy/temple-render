# v149 – סבב הענן, 18.12.2026 13:35. מראה בלבד: שום קודקוד, שום עצם ושום מידה לא שונו.
#   שונו רק החומרים v145_gazit_ezrot (כותלי העזרה ועזרת הנשים) ו-v144_gazit_lishkot (כותלי ארבע הלשכות).
# ממצא 51 (ענן 13:05, TP24k): בשמש פני האבן חלקים ואחידים מדי – לוח שיש אחד מוקטן לאבן שלמה, ופרטיו קטנים.
#   A/B 960x540/24 מ-TP24k (לשכת העצים, כותל מואר בשמש):
#   (ב) Bump של השיש 0.6→1.0, Distance 0.05→0.12 – כמעט אין הבדל; נדחה.
#   (ד) סיתות פרוצדורלי Noise 6 / חוזק 1.0 / 0.15 – נראה כטיח ומכסה את השוליים; נדחה.
#   (ה) סיתות פרוצדורלי Noise 10 (Detail 8, Roughness 0.62, קואורדינטות Object) / חוזק 0.5 / Distance 0.05,
#       בשרשרת לפני ה-Bump של השיש – מרקם ניקור דק, השוליים המסותתים נשארים ברורים. נבחר.
# מקור: מידות ב,ה; רמב"ם בית הבחירה א,ח. צורת הסיתות – מראה בלבד, לפי שרידי הכותל (סיתות במסרק ובמקבת).
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend')][-1]
test = '--test' in args
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v149' and not test: print('already v149'); sys.exit(0)
assert sc.get('model_version') == 'v148', sc.get('model_version')
for mn, prev in (('v145_gazit_ezrot', 'v145_bump'), ('v144_gazit_lishkot', 'v144_bump')):
    m = bpy.data.materials[mn]; N = m.node_tree.nodes; L = m.node_tree.links
    B = N['Bump']
    assert B.inputs['Normal'].links[0].from_node.name == prev
    tc = N.new('ShaderNodeTexCoord'); tc.name = tc.label = 'v149_tc'; tc.location = (B.location.x - 900, B.location.y - 500)
    nz = N.new('ShaderNodeTexNoise'); nz.name = nz.label = 'v149_situt'; nz.location = (B.location.x - 650, B.location.y - 500)
    nz.inputs['Scale'].default_value = 10.0; nz.inputs['Detail'].default_value = 8.0; nz.inputs['Roughness'].default_value = 0.62
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    bb = N.new('ShaderNodeBump'); bb.name = bb.label = 'v149_situt_bump'; bb.location = (B.location.x - 250, B.location.y - 400)
    bb.inputs['Strength'].default_value = 0.5; bb.inputs['Distance'].default_value = 0.05
    L.new(nz.outputs['Fac'], bb.inputs['Height'])
    L.new(N[prev].outputs['Normal'], bb.inputs['Normal'])
    L.new(bb.outputs['Normal'], B.inputs['Normal'])
if test:
    bpy.ops.wm.save_mainfile(filepath=f.replace('.blend', '_test.blend')); print('test saved'); sys.exit(0)
sc['model_version'] = 'v149'
bpy.ops.wm.save_mainfile(filepath=f)
print('v149 ok')
