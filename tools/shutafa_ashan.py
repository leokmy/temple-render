"""שכבת עשן ואש בלבד, עם שקיפות. כל השאר חוסם ואינו נראה."""
import sys;sys.dont_write_bytecode=True
from shutafa_mekor import *
w,h_,s_,step,shard,shards=map(int,sys.argv[1:7]);out=sys.argv[7];os.makedirs(out,exist_ok=True);sc,cam=setup();N_=N
h=bpy.data.materials.new('hold');h.use_nodes=True;N,L=h.node_tree.nodes,h.node_tree.links;N.clear();L.new(N.new('ShaderNodeHoldout').outputs[0],N.new('ShaderNodeOutputMaterial').inputs[0])
for o in bpy.data.objects:
    if o.type!='MESH':continue
    v=any(s.material and any(k in s.material.name for k in('smoke','fire_volume')) for s in o.material_slots)
    if not v:
        for s in o.material_slots:s.link='OBJECT';s.material=h
        if not o.material_slots:o.data.materials.append(h)
sc.render.film_transparent=True;sc.cycles.use_denoising=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
for i in list(range(0,N_,step))[shard::shards]:
    p=f'{out}/{i:04d}.png'
    if os.path.exists(p[:-3]+'jpg'):continue
    t0=time.time();t=i/FPS;cam_at(cam,t);smoke_time(t);sc.cycles.seed=7;render(sc,p,w,h_,s_);q=np.asarray(Image.open(p));Image.fromarray(np.concatenate([q[...,:3],q[...,3:].repeat(3,-1)])).save(p[:-3]+'jpg',quality=97,subsampling=0);os.remove(p);print('FRAME',i,round(time.time()-t0,1),flush=True)
