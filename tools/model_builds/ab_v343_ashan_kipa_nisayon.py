# ניסוי A/B בלבד (סבב הענן 1.1.2027 08:34), ממצא 155: לא משנה את המודל.
# שימוש: python3.13 ab_v343_ashan_kipa_nisayon.py -- <model.blend> <out_dir> <var> [K [DN]] [far]
#   K  – 'כיפה': דעיכת הראש תלויה גם ברדיוס המנורמל (Math.009): Z_eff = Z + גל + K·r, כך שהשוליים נמוגים נמוך מן הציר והראש מתעגל במקום 'כובע' שטוח.
#   DN – מכפיל הראש (v336_up ‏×3.5) יורד ל-DN בין Z 135 ל-165.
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
T=D.materials['smoke_maarachah_T104'].node_tree; N=T.nodes
if nums:
    K = nums[0]
    hj = N['v333_h_jit']; r2 = N['Map Range.002']
    mk = N.new('ShaderNodeMath'); mk.operation = 'MULTIPLY_ADD'; mk.inputs[1].default_value = K
    T.links.new(N['Math.009'].outputs[0], mk.inputs[0]); T.links.new(hj.outputs[0], mk.inputs[2])
    T.links.new(mk.outputs[0], r2.inputs['Value'])
    if len(nums) > 1:
        dn = N.new('ShaderNodeMapRange'); dn.inputs['From Min'].default_value=135; dn.inputs['From Max'].default_value=165
        dn.inputs['To Min'].default_value=1.0; dn.inputs['To Max'].default_value=nums[1]/3.5
        T.links.new(N['Separate XYZ'].outputs['Z'], dn.inputs['Value'])
        m2 = N.new('ShaderNodeMath'); m2.operation='MULTIPLY'
        T.links.new(N['v336_up_mul'].outputs[0], m2.inputs[0]); T.links.new(dn.outputs['Result'], m2.inputs[1])
        T.links.new(m2.outputs[0], N['Principled Volume'].inputs['Density'])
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
