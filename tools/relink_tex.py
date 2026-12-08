# relink_tex.py – מקשר מחדש את כל המרקמים של המודל לתיקייה מקומית ושומר. שימוש: python3 -I relink_tex.py model.blend texdir
import bpy, sys, os
blend, tex = sys.argv[-2], os.path.abspath(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=blend)
miss = []
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    p = os.path.join(tex, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(p): im.filepath = p
    else: miss.append(im.name)
bpy.ops.wm.save_mainfile(filepath=blend, relative_remap=False, compress=False)
print('relinked; missing:', miss)
