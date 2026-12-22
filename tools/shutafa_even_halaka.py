import sys;sys.path.insert(0,'/home/claude/exp/tools');sys.path.insert(0,'/tmp/w/pj')
from shutafa_mekor import *
import json
sc,cam=setup();out='/tmp/w/pj/plain';os.makedirs(out,exist_ok=True)
for o in bpy.data.objects:
    if o.type=='MESH' and any(s.material and any(k in s.material.name for k in('smoke','fire_volume')) for s in o.material_slots):o.hide_render=True
STN=('limestone_ashlar','maalot15_even','limestone_warm','v145_gazit_ezrot','v144_gazit_lishkot','har_ritzpa_v122')
def mean(im):
    px=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(px);px=px.reshape(-1,im.channels)[:,:3].mean(0)
    return tuple(float(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in px)+(1,)
for mt in bpy.data.materials:
    if not mt.node_tree or not mt.name.startswith(STN):continue
    N,L=mt.node_tree.nodes,mt.node_tree.links;k=0
    for n in list(N):
        if n.type=='TEX_NOISE' and not n.inputs['Scale'].is_linked:n.inputs['Scale'].default_value=0;n.inputs['Detail'].default_value=0;k+=1
        if n.type=='TEX_IMAGE' and n.image and n.outputs[0].is_linked:
            c=N.new('ShaderNodeRGB');c.outputs[0].default_value=mean(n.image)
            for l in list(n.outputs[0].links):L.new(c.outputs[0],l.to_socket)
            k+=1
    print('PLAIN',mt.name,k)
def go(tag,s=10):
    t0=time.time();sc.cycles.seed=5;p=f'{out}/{tag}.png';render(sc,p,1920,1080,s);Image.fromarray(np.asarray(phone(np.asarray(Image.open(p).convert('RGB'))))).save(p)
    M=np.array(cam.matrix_world.inverted());P=np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1920,y=1080));np.save(f'{out}/{tag}_P.npy',P@M);print('FRAME',tag,round(time.time()-t0),flush=True)
for tag in sys.argv[1].split(','):
    if tag=='treads':   # מבט גבוה על מדרכי המעלות: רק להשלמת מה שלא נראה מן המסלול
        cam.location=(-9,45,21);cam.rotation_euler=(Vector((-24.5,45,9.5))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.angle=math.radians(62);cam.data.shift_y=0;bpy.context.view_layer.update()
    else:cam_at(cam,int(tag)/FPS);bpy.context.view_layer.update()
    go(tag)
