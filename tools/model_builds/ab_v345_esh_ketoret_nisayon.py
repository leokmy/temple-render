# ניסוי A/B בלבד (סבב הענן 1.1.2027 11:35), "אש במערכה השנייה" (TP34/TP05): לא משנה את המודל.
# שימוש: python3.13 ab_v345_esh_ketoret_nisayon.py -- <model.blend> <out_dir> <var> [W EMIS THR]
#   W – עוצמת אור נקודתי חדש במרכז המערכה השנייה (0 = בלי); EMIS – מכפיל הפליטה בחומר נפרד לאש הקטורת (היום 162.5, משותף לשלוש);
#   THR – בסיס סף הרעש (Math.007, היום 0.47; נמוך יותר = יותר לשונות). גובה האש וגבולותיה (model_measure) לא נגעים.
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]
blend, outd, var = a[0], a[1], a[2]; nums=[float(x) for x in a[3:]]
bpy.ops.wm.open_mainfile(filepath=blend)
D=bpy.data; sc=bpy.context.scene
k=D.objects['fire__volume_T104_ketoret']
bb=[k.matrix_world@Vector(c) for c in k.bound_box]; cx=sum(v.x for v in bb)/8; cy=sum(v.y for v in bb)/8; z0=min(v.z for v in bb)
if nums:
    W,E,T=nums
    if W>0:
        L=D.lights.new('L_ketoret_fire_ab','POINT'); L.energy=W; L.color=(1.0,0.55,0.25); L.shadow_soft_size=0.8
        lo=D.objects.new('L_ketoret_fire_ab',L); sc.collection.objects.link(lo); lo.location=(cx,cy,z0+1.65)
    m=k.material_slots[0].material.copy(); m.name='fire_volume_ab_ketoret'; k.material_slots[0].material=m
    m.node_tree.nodes['Math.026'].inputs[1].default_value=E
    m.node_tree.nodes['Math.007'].inputs[0].default_value=T
for o in D.objects:
    if any(o.name.startswith(p) for p in ["avnet_","avuka_","body_","eye_","hair_","ketonet_","kisui_","kohen_","levi_","migbaat_","yashen_","yisrael_"]): o.hide_render=True
cam=D.objects.new('abcam', D.cameras.new('abcam')); sc.collection.objects.link(cam)
cam.location=(-57.0,44.0,28.0); tgt=Vector((cx,cy,z0+0.6))
cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=50
for m_ in sc.timeline_markers: m_.camera=None
sc.frame_set(10801); sc.camera=cam
sun=D.objects.get('sun'); az,el=math.radians(-35),math.radians(47)
if sun.animation_data: sun.animation_data_clear()
z=az+math.pi/2; sun.rotation_euler=(math.pi/2-el,0.0,z)
sky=next((n for n in sc.world.node_tree.nodes if n.type=='TEX_SKY'),None)
if sky: sky.sun_rotation=(math.pi-z)%(2*math.pi); sky.sun_elevation=el
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4
sc.render.resolution_x=480; sc.render.resolution_y=320; sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG'; sc.render.filepath='%s/ab_%s.jpg'%(outd,var)
bpy.ops.render.render(write_still=True); print('done',var)
