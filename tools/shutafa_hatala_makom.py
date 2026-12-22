import sys;
from shutafa_mekor import *
w,h=int(sys.argv[1]),int(sys.argv[2]);fr=[int(x) if x.isdigit() else x for x in sys.argv[3].split(',')];out=sys.argv[4]
import shutafa_exr as exr
def conv(p):
    e=exr.read(p+'.exr');g=lambda k:next(v for q,v in e.items() if q.endswith(k))
    np.save(p+'.npy',np.stack([g('Position.X'),g('Position.Y'),g('Position.Z')],-1));np.save(p+'n.npy',(np.stack([g('Normal.X'),g('Normal.Y'),g('Normal.Z')],-1)*127).astype(np.int8));np.save(p+'i.npy',g('Index.X').astype(np.uint16));os.remove(p+'.exr')
sc,cam=load();steps=bpy.data.objects['maalot15__m_ffffff_0.00_0.70_tex']
# חומר אחיד אטום: דרוש רק מקום ומספר עצם
m=bpy.data.materials.new('flat');names=[]
for o in bpy.data.objects:
    if o.type=='MESH':
        names.append(o.name);o.pass_index=len(names)
        for sl in o.material_slots:
            if sl.material and any(k in sl.material.name for k in('smoke','fire_volume')):o.hide_render=True
vl=sc.view_layers[0];vl.use_pass_position=True;vl.use_pass_normal=True;vl.use_pass_object_index=True;vl.material_override=m
c=sc.cycles;c.samples=1;c.use_denoising=False;c.use_adaptive_sampling=False;c.max_bounces=0;c.pixel_filter_type='BOX';c.filter_width=1.0
sc.render.use_persistent_data=True;r=sc.render;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
r.image_settings.media_type='MULTI_LAYER_IMAGE';r.image_settings.file_format='OPEN_EXR_MULTILAYER';r.image_settings.color_depth='32';r.image_settings.exr_codec='NONE';r.image_settings.use_exr_interleave=True
import json;json.dump(names,open(out+'/names.json','w'))
for i in fr:
    t0=time.time();
    if i=='treads':cam.location=(-9,45,21);cam.rotation_euler=(Vector((-24.5,45,9.5))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.angle=math.radians(62);cam.data.shift_y=0;i='treads'
    else:cam_at(cam,i/FPS);i=f'{i:04d}'
    bpy.context.view_layer.update();r.filepath=f'{out}/p{i}.exr';bpy.ops.render.render(write_still=True)
    M=np.array(cam.matrix_world.inverted());P=np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=w,y=h));np.save(f'{out}/c{i}.npy',P@M);conv(f'{out}/p{i}');print('POS',i,round(time.time()-t0,1),flush=True)
