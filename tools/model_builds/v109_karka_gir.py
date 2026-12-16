# v109 – סבב הענן, 16.12.2026 06:38. מראה בלבד; שום מידה, קודקוד או מקום לא שונו – רק צבע חומר הקרקע ground_earth.
# שימוש: <python עם bpy 5.3.0> -I tools/model_builds/v109_karka_gir.py work/model.blend   (שומר את הקובץ במקומו)
#
# ממצא 11 (הר הזיתים ומבט העל, TP11c/TP11d/TP20c): הקרקע סביב הר הבית (ground_terrain, חומר ground_earth) נראית חומה-כתומה.
#   הסיבה: תמונת rock_surface_diff_2k אדמדמה, ומעורבבת 60% עם גוון שזוף (0.78,0.66,0.50).
#   ניסיון קודם (ענן 15.12 23:45) הוסיף כתמי צמחייה ברעש ונראה כערפל ירקרק – לא חוזרים עליו.
# התיקון: צומת Hue/Saturation אחרי התמונה (רוויה 0.40, בהירות 1.05) והגוון המעורבב לגיר חיוור-אפרפר (0.72,0.68,0.60) –
#   הרי יהודה סביב ירושלים הם גיר ודולומיט חיוורים. מרקם התמונה (סלעים, סדקים) נשאר כמו שהוא. אין מקור למידה – אין מידה.
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v109': print('already v109'); sys.exit(0)
assert sc.get('model_version') == 'v108', sc.get('model_version')
m = bpy.data.materials['ground_earth']; nt = m.node_tree
img = nt.nodes['Image Texture']; mix = nt.nodes['Mix']
assert img.image.name == 'rock_surface_diff_2k.jpg'
lk = [l for l in nt.links if l.from_node == img and l.to_node == mix]
assert len(lk) == 1; to_sock = lk[0].to_socket; nt.links.remove(lk[0])
hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.name = 'v109_gir'; hs.location = (img.location.x + 250, img.location.y)
hs.inputs['Saturation'].default_value = 0.40; hs.inputs['Value'].default_value = 1.05
nt.links.new(img.outputs['Color'], hs.inputs['Color']); nt.links.new(hs.outputs['Color'], to_sock)
bsock = [s for s in mix.inputs if s.name == 'B' and s.type == 'RGBA'][0]
assert all(abs(a - b) < 0.01 for a, b in zip(bsock.default_value[:3], (0.78, 0.66, 0.5))), tuple(bsock.default_value)
bsock.default_value = (0.72, 0.68, 0.60, 1.0)
m['v109'] = 'finding 11: rock texture desaturated (0.40) + pale limestone mix colour; look only'
sc['model_version'] = 'v109'
bpy.ops.wm.save_mainfile(filepath=f)
print('v109 saved')
