#!/usr/bin/env python3
# בדיקות יחידה ל-coplanar_check (T-413): שני משטחים חופפים באותו מישור – נתפסים; מוזזים ב-2 ס"מ – לא; גב אל גב – נספרים בנפרד.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, coplanar_check as cc
def plane(name, z, flip=False, x=0.0):
    bpy.ops.mesh.primitive_plane_add(size=4, location=(x, 0, z)); o = bpy.context.object; o.name = name
    if flip: o.rotation_euler[0] = 3.14159265
    bpy.context.view_layer.update(); return o
bpy.ops.wm.read_factory_settings(use_empty=True)
plane('a', 6.0); plane('b', 6.0, x=1.0)
s, b, _ = cc.scan(bpy); assert sum(s.values()) == 1, s
bpy.data.objects['b'].location.z = 6.02; bpy.context.view_layer.update()
s, b, _ = cc.scan(bpy); assert sum(s.values()) == 0, s
bpy.data.objects['b'].location.z = 6.0; bpy.data.objects['b'].rotation_euler[0] = 3.14159265; bpy.context.view_layer.update()
s, b, _ = cc.scan(bpy); assert sum(s.values()) == 0 and sum(b.values()) == 1, (s, b)
print('OK 3/3')
