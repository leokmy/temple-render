# ניסוי (ענן 17.12.2026 00:35) לממצא 31 – גוון לכל אבן בכתלים (limestone_warm) לפי צירי הטלת BOX של Cycles.
# לא משנה את המודל במאגר: פותח /tmp/work/model.blend, מוסיף גוון מוגזם בזיכרון ומרנדר תמונה קטנה לבדיקה בעין.
# שימוש: RW=640 RH=640 python3 -I tools/model_builds/test_kotel_givun_box.py out.png SAMPLES "(x,y,z)" "(tx,ty,tz)" LO HI
# תוצאה ראשונה: בפאות X נראה מיושר; בפאות Y לא חד; בכותל en (x 112) לא נראה שינוי – לבדוק.
import bpy, sys, time, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/tmp/work/model.blend')
sc=bpy.context.scene
for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
sc.frame_set(8641)
S=0.2222222
m=bpy.data.materials['limestone_warm']; T=m.node_tree; N=T.nodes; L=T.links
geo=N['Geometry']
def nn(t,**kw):
    n=N.new(t)
    for k,v in kw.items(): setattr(n,k,v)
    return n
def mth(op,a=None,b=None,c=None):
    n=nn('ShaderNodeMath',operation=op)
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: L.new(v,n.inputs[i])
    return n.outputs[0]
sep=nn('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sep.inputs[0])
nsep=nn('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'],nsep.inputs[0])
X,Y,Z=[mth('MULTIPLY',sep.outputs[i],S) for i in range(3)]
NX,NY,NZ=nsep.outputs[0],nsep.outputs[1],nsep.outputs[2]
ax,ay,az=[mth('ABSOLUTE',n) for n in (NX,NY,NZ)]
# Cycles box: X face uv=(y,z) [flip u if N.x<0], Y face uv=(x,z) [flip u if N.y>0], Z face uv=(y,x) [flip u if N.z>0]
def flip(c,cond): # cond 1 -> 1-c
    return mth('MULTIPLY_ADD',cond,mth('SUBTRACT',mth('SUBTRACT',1.0,c),c),c)
uX=flip(Y,mth('LESS_THAN',NX,0.0)); vX=Z
uY=flip(X,mth('GREATER_THAN',NY,0.0)); vY=Z
uZ=flip(Y,mth('GREATER_THAN',NZ,0.0)); vZ=X
isX=mth('MULTIPLY',mth('GREATER_THAN',ax,ay),mth('GREATER_THAN',ax,az))
isY=mth('MULTIPLY',mth('SUBTRACT',1.0,isX),mth('GREATER_THAN',ay,az))
isZ=mth('SUBTRACT',mth('SUBTRACT',1.0,isX),isY)
def sel(a,b,c): return mth('ADD',mth('ADD',mth('MULTIPLY',a,isX),mth('MULTIPLY',b,isY)),mth('MULTIPLY',c,isZ))
u=sel(uX,uY,uZ); v=sel(vX,vY,vZ)
row=mth('FLOOR',mth('MULTIPLY',v,2.0))
par=mth('FLOORED_MODULO',row,2.0)
off=mth('MULTIPLY_ADD',par,-0.5,0.5)
col=mth('FLOOR',mth('MULTIPLY_ADD',u,2.0,off))
face=mth('ADD',isY,mth('MULTIPLY',isZ,2.0))
cmb=nn('ShaderNodeCombineXYZ'); L.new(col,cmb.inputs[0]); L.new(row,cmb.inputs[1]); L.new(face,cmb.inputs[2])
wn=nn('ShaderNodeTexWhiteNoise',noise_dimensions='3D'); L.new(cmb.outputs[0],wn.inputs['Vector'])
mr=nn('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=float(sys.argv[-2]); mr.inputs['To Max'].default_value=float(sys.argv[-1]); L.new(wn.outputs['Value'],mr.inputs['Value'])
bl=[l for l in L if l.to_node.name=='Principled BSDF' and l.to_socket.name=='Base Color'][0]
old=bl.from_socket; L.remove(bl)
mx=nn('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs['Factor'].default_value=1.0
L.new(old,mx.inputs['A']); L.new(mr.outputs['Result'],mx.inputs['B']); L.new(mx.outputs['Result'],N['Principled BSDF'].inputs['Base Color'])
cd=bpy.data.cameras.new('t'); cam=bpy.data.objects.new('t',cd); sc.collection.objects.link(cam); sc.camera=cam
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=int(sys.argv[-5]); sc.cycles.device='CPU'
r.resolution_x=int(__import__("os").environ.get("RW","480")); r.resolution_y=int(__import__("os").environ.get("RH","320")); r.resolution_percentage=100
loc=Vector(eval(sys.argv[-4])); tgt=Vector(eval(sys.argv[-3])); cd.lens=35
cam.location=loc; cam.rotation_euler=(tgt-loc).to_track_quat('-Z','Y').to_euler()
r.filepath=sys.argv[-6]; t=time.time(); bpy.ops.render.render(write_still=True); print('render',time.time()-t)
