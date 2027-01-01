# ניסוי A/B בלבד (סבב הענן 1.1.2027 07:35), ממצא 155: לא משנה את המודל. מבט 35 מ"מ מ-TP12 (הדוכן, ‎-45.75,26,19.2) אל ראש עמוד העשן, שמש az -35 el 47.
# שימוש: python3.13 ab_v342_ashan_kova_nisayon.py -- <model.blend> <out_dir> <var> [fmin fmax jit [P]]
#   var=base – כמו v341; אחרת: Map Range.002 From Min/From Max (דעיכת הראש) ו-v333_h_jit (משרעת הגל) לפי הפרמטרים.
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]
blend, outd, var = a[0], a[1], a[2]
bpy.ops.wm.open_mainfile(filepath=blend)
D=bpy.data; sc=bpy.context.scene
sm=D.objects['smoke_column_T104']; mw=sm.matrix_world
bb=[mw @ Vector(c) for c in sm.bound_box]
cx=sum(v.x for v in bb)/8; cy=sum(v.y for v in bb)/8; zmin=min(v.z for v in bb); zmax=max(v.z for v in bb)
print('smoke world', round(cx,1), round(cy,1), round(zmin,1), round(zmax,1))
N=D.materials['smoke_maarachah_T104'].node_tree.nodes
if var not in ('base', 'farbase'):
    fmin, fmax, jit = map(float, a[3:6])
    N['Map Range.002'].inputs['From Min'].default_value = fmin
    N['Map Range.002'].inputs['From Max'].default_value = fmax
    N['v333_h_jit'].inputs[1].default_value = jit
    if len(a) > 6:  # חזקה על הדעיכה: צפיפות × דעיכה^P – שוליים רכים בראש במקום 'כובע'
        T = D.materials['smoke_maarachah_T104'].node_tree; r2 = N['Map Range.002']
        pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = float(a[6])
        for l in list(r2.outputs['Result'].links):
            T.links.new(pw.outputs[0], l.to_socket)
        T.links.new(r2.outputs['Result'], pw.inputs[0])
for o in D.objects:
    if any(o.name.startswith(p) for p in ["avnet_","avuka_","body_","eye_","hair_","ketonet_","kisui_","kohen_","levi_","migbaat_","yashen_","yisrael_"]): o.hide_render=True
cam=D.objects.new('abcam', D.cameras.new('abcam')); sc.collection.objects.link(cam)
far = var.startswith('far')  # מבט רחוק מ-TP11 (140,45,90) 45 מ"מ, כמו בניסוי ממצא 154
cam.location=(140,45,90) if far else (-45.75,26.0,19.2); tgt=Vector((cx,cy,zmin+(zmax-zmin)*(0.55 if far else 0.8)))
cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=45 if far else 35
for mk in sc.timeline_markers: mk.camera=None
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
