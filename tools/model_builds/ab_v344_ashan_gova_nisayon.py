# ניסוי A/B בלבד (סבב הענן 1.1.2027 09:35), ממצא 156: לא משנה את המודל.
# שימוש: python3.13 ab_v344_ashan_gova_nisayon.py -- <model.blend> <out_dir> <var> [FMIN P] [far]
#   FMIN – תחילת דעיכת הראש (Map Range.002; היום 128). P – החזקה על הדעיכה (v342_rosh_pow; היום 3). סוף הדעיכה 168 נשאר (קצה הרשת 175).
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]
blend, outd, var = a[0], a[1], a[2]
far = 'far' in a; nums = [float(x) for x in a[3:] if x != 'far']
bpy.ops.wm.open_mainfile(filepath=blend)
D=bpy.data; sc=bpy.context.scene
sm=D.objects['smoke_column_T104']; mw=sm.matrix_world
bb=[mw @ Vector(c) for c in sm.bound_box]
cx=sum(v.x for v in bb)/8; cy=sum(v.y for v in bb)/8; zmin=min(v.z for v in bb); zmax=max(v.z for v in bb)
N=D.materials['smoke_maarachah_T104'].node_tree.nodes
if nums:
    N['Map Range.002'].inputs['From Min'].default_value = nums[0]
    N['v342_rosh_pow'].inputs[1].default_value = nums[1]
for o in D.objects:
    if any(o.name.startswith(p) for p in ["avnet_","avuka_","body_","eye_","hair_","ketonet_","kisui_","kohen_","levi_","migbaat_","yashen_","yisrael_"]): o.hide_render=True
cam=D.objects.new('abcam', D.cameras.new('abcam')); sc.collection.objects.link(cam)
cam.location=(140,45,90) if far else (-45.75,26.0,19.2); tgt=Vector((cx,cy,zmin+(zmax-zmin)*(0.55 if far else 0.8)))
cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=45 if far else 35
for m in sc.timeline_markers: m.camera=None
sc.frame_set(10801); sc.camera=cam
sun=D.objects.get('sun'); az,el=math.radians(-35),math.radians(47)
if sun.animation_data: sun.animation_data_clear()
z=az+math.pi/2; sun.rotation_euler=(math.pi/2-el,0.0,z)
sky=next((n for n in sc.world.node_tree.nodes if n.type=='TEX_SKY'),None)
if sky: sky.sun_rotation=(math.pi-z)%(2*math.pi); sky.sun_elevation=el
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=64; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4
sc.render.resolution_x=360; sc.render.resolution_y=480; sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG'; sc.render.filepath='%s/ab_%s.jpg'%(outd,var)
bpy.ops.render.render(write_still=True); print('done',var)
