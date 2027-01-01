# ניסוי A/B בלבד (סבב הענן 1.1.2027 05:35), ממצא 154: לא משנה את המודל. מבט 45 מ"מ מ-TP11 (140,45,90) אל עמוד העשן, שמש az -35 el 47, 300x450/64.
# נוסחים: base; step – volume_step_rate של החומר 1→0.25; det – Detail של Noise Texture.001 6→2. תוצאה: שלושתם זהים בעין – הגרגר מעל הגג אינו מן הצעד ולא מן הפירוט,
# אלא מרעש מונטה-קרלו של נפח דליל ודק ב-64 דגימות. הכיוון הבא: ליבה צפופה ורחבה יותר בראש העמוד בלבד (Z>110), בלי לחזור ל"צינור האטום" (ממצא 152).
import bpy, sys, math
from mathutils import Vector
var = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath='/tmp/claude-0/w/model.blend')
D=bpy.data; sc=bpy.context.scene
import os
TEX='/tmp/claude-0/w/tex'
sm=D.objects['smoke_column_T104']; mw=sm.matrix_world
bb=[mw @ Vector(c) for c in sm.bound_box]
cx=sum(v.x for v in bb)/8; cy=sum(v.y for v in bb)/8; zmin=min(v.z for v in bb); zmax=max(v.z for v in bb)
print('smoke world', round(cx,1), round(cy,1), round(zmin,1), round(zmax,1))
m=D.materials['smoke_maarachah_T104']; N=m.node_tree.nodes
if 'step' in var:
    print('has step', hasattr(m.cycles,'volume_step_rate')); m.cycles.volume_step_rate=0.25
if 'det' in var:
    N['Noise Texture.001'].inputs['Detail'].default_value=2.0
if 'scat' in var:
    pass
for o in D.objects:
    if any(o.name.startswith(p) for p in ["avnet_","avuka_","body_","eye_","hair_","ketonet_","kisui_","kohen_","levi_","migbaat_","yashen_","yisrael_"]): o.hide_render=True
cam=D.objects.new('abcam', D.cameras.new('abcam')); sc.collection.objects.link(cam); sc.camera=cam
cam.location=(140,45,90); tgt=Vector((cx,cy,(zmin+zmax)*0.55))
cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=45
for mk in sc.timeline_markers: mk.camera=None
sc.frame_set(10801); sc.camera=cam
sun=D.objects.get('sun'); az,el=math.radians(-35),math.radians(47)
for fc in (sun.animation_data.action.fcurves if sun.animation_data and sun.animation_data.action and hasattr(sun.animation_data.action,'fcurves') else []): fc.mute=True
z=az+math.pi/2; sun.rotation_euler=(math.pi/2-el,0.0,z)
sky=next((n for n in sc.world.node_tree.nodes if n.type=='TEX_SKY'),None)
if sky: sky.sun_rotation=(math.pi-z)%(2*math.pi); sky.sun_elevation=el
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=64; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4
sc.render.resolution_x=300; sc.render.resolution_y=450; sc.render.resolution_percentage=100
sc.view_settings.exposure=-4.0
sc.render.image_settings.file_format='JPEG'; sc.render.filepath='/tmp/claude-0/w/ab_%s.jpg'%var
bpy.ops.render.render(write_still=True); print('done',var)
