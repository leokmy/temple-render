"""חומרים אמיתיים מקרוב, על עותק בלבד. המידות והאבנים לא זזות; התבליט נכנס פנימה בלבד, עד כשני סנטימטרים.
מזבח: אבנים שלמות וחלקות, גדולות וקטנות, בתוך סיד (זבחים נד ע"א; רמב"ם בית הבחירה ב,טז), ומלבנים אותו במפה ולא בכפיס של ברזל (שם א,טז).
חוט הסקרא: קו צבע אדום על הסיד (מידות ג,א). במודל הוא רצועה שבולטת 0.08 אמה; כאן הוא נצבע באותו גובה ובאותו רוחב, בלי בליטה."""
import sys;sys.dont_write_bytecode=True
from shutafa_video_nikanor import *
import bmesh

def out(nt):return [x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]
def fresh(name):
    mt=bpy.data.materials.new(name);mt.use_nodes=True;nt=mt.node_tree;nt.nodes.clear()
    b=nt.nodes.new('ShaderNodeBsdfPrincipled');o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(b.outputs[0],o.inputs[0]);return mt,b,o
def mixc(n,L,f,a,b,mode='MIX'):
    x=n('ShaderNodeMix',data_type='RGBA',blend_type=mode);q=[i for i in x.inputs if i.type=='RGBA']
    for s,v in((x.inputs[0],f),(q[0],a),(q[1],b)):
        if hasattr(v,'links') or hasattr(v,'node'):L.new(v,s)
        else:s.default_value=v
    return [k for k in x.outputs if k.type=='RGBA'][0]
def frame_uv(n,m,L):
    """u לאורך הקיר, v לגובה; במשטח אופקי x ו-y"""
    g=n('ShaderNodeNewGeometry');p=g.outputs['Position'];s=n('ShaderNodeSeparateXYZ');L.new(p,s.inputs[0]);t=n('ShaderNodeSeparateXYZ');L.new(g.outputs['True Normal'],t.inputs[0])
    ax=m('ABSOLUTE',t.outputs[0]);top=m('GREATER_THAN',m('ABSOLUTE',t.outputs[2]),.8);fx=m('GREATER_THAN',ax,.5)
    mx=lambda f,a,b:m('ADD',m('MULTIPLY',a,m('SUBTRACT',1,f)),m('MULTIPLY',b,f))
    u=mx(top,mx(fx,s.outputs[0],s.outputs[1]),s.outputs[0]);v=mx(top,s.outputs[2],s.outputs[1]);return p,s,u,v,top
def strokes(n,m,L,noise,u,v,a,lu,lv):
    c=math.cos(a);s=math.sin(a);x=n('ShaderNodeCombineXYZ');L.new(m('MULTIPLY',m('ADD',m('MULTIPLY',u,c),m('MULTIPLY',v,s)),lu),x.inputs[0]);L.new(m('MULTIPLY',m('SUBTRACT',m('MULTIPLY',v,c),m('MULTIPLY',u,s)),lv),x.inputs[1]);return noise(x.outputs[0],1,5,.6)

def lime(band=None):
    mt,b,o=fresh('sid_mizbeach'+('_sikra' if band else ''));N,L,n,m,noise,rng,bump,vs=G(mt.node_tree);p,s,u,v,top=frame_uv(n,m,L)
    # אבנים חלקות בשני גדלים, עטופות סיד
    wp=n('ShaderNodeVectorMath','ADD');nn=n('ShaderNodeTexNoise');L.new(p,nn.inputs['Vector']);nn.inputs['Scale'].default_value=.9;nn.inputs['Detail'].default_value=2;L.new(p,wp.inputs[0]);L.new(vs(nn.outputs['Color'],(.55,)*3),wp.inputs[1])
    def dome(sc):
        w=n('ShaderNodeTexVoronoi');w.feature='SMOOTH_F1';w.inputs['Scale'].default_value=sc;w.inputs['Smoothness'].default_value=.18;L.new(wp.outputs[0],w.inputs['Vector']);d=w.outputs['Distance'];return m('SUBTRACT',1,m('MULTIPLY',m('MULTIPLY',d,d),2.1),clamp=True)
    A=dome(1.15);B=dome(2.7);k=rng(noise(p,.55,2),.44,.56,0,1,True);st=m('ADD',m('MULTIPLY',A,m('SUBTRACT',1,k)),m('MULTIPLY',m('MULTIPLY',B,.85),k))
    lev=rng(noise(p,.42,4,.6),.3,.7,.30,.92);
    x=n('ShaderNodeMath');x.operation='SMOOTH_MAX';L.new(st,x.inputs[0]);L.new(lev,x.inputs[1]);x.inputs[2].default_value=.22;h=x.outputs[0]
    thin=rng(m('SUBTRACT',st,lev),.0,.42,0,1,True)
    # משיחות במפה: בכיוונים שונים, אזור אזור
    s1=strokes(n,m,L,noise,u,v,.35,1.3,17);s2=strokes(n,m,L,noise,u,v,-.7,1.1,14);s3=strokes(n,m,L,noise,u,v,1.45,1.2,15)
    z1=rng(noise(p,.8,3),.42,.55,0,1,True);z2=rng(noise(vs(p,(1.3,1.1,.9)),.7,3),.45,.58,0,1,True)
    mxx=lambda f,a,c:m('ADD',m('MULTIPLY',a,m('SUBTRACT',1,f)),m('MULTIPLY',c,f));sw=mxx(z2,mxx(z1,s1,s2),s3)
    lump=noise(p,3.2,5,.62);gr=noise(p,34,6,.72)
    pit=n('ShaderNodeTexVoronoi');pit.inputs['Scale'].default_value=11;L.new(p,pit.inputs['Vector']);ph=m('MULTIPLY',rng(pit.outputs['Distance'],.05,.12,1,0,True),rng(noise(p,1.7,2),.52,.62,0,1))
    H=m('ADD',m('ADD',m('MULTIPLY',h,.62),m('MULTIPLY',lump,.22)),m('ADD',m('MULTIPLY',sw,.10),m('MULTIPLY',gr,.055)));H=m('SUBTRACT',H,m('MULTIPLY',ph,.10))
    # צבע: סיד שכבות, חם וקר; דק מעל האבן, אבק ליד הרצפה, אפר ליד המערכה
    c=mixc(n,L,rng(noise(p,.33,5,.65),.3,.7,0,1),(.83,.80,.735,1),(.74,.725,.69,1));c=mixc(n,L,m('MULTIPLY',thin,rng(noise(p,2.2,6,.7),.35,.65,.15,.75)),c,(.56,.495,.40,1))
    f=m('MULTIPLY',rng(sw,.3,.7,.86,1.06),rng(gr,.28,.72,.88,1.06));f=m('MULTIPLY',f,rng(noise(p,1.1,7,.7),.3,.7,.86,1.06));f=m('MULTIPLY',f,rng(h,.32,.75,.86,1.0,True));f=m('MULTIPLY',f,m('SUBTRACT',1,m('MULTIPLY',ph,.35)))
    dr=strokes(n,m,L,noise,u,v,0,3.4,.16);f=m('MULTIPLY',f,m('SUBTRACT',1,m('MULTIPLY',rng(dr,.55,.72,0,.13,True),m('SUBTRACT',1,top))))
    dust=m('MULTIPLY',rng(s.outputs[2],16,17.5,1,0,True),rng(noise(p,1.5,6,.7),.3,.65,.15,.75));c=mixc(n,L,dust,c,(.57,.49,.385,1))
    ledge=m('MULTIPLY',top,rng(noise(p,.9,6,.7),.38,.66,.05,.55));c=mixc(n,L,ledge,c,(.53,.49,.43,1))
    c2=n('ShaderNodeVectorMath','SCALE');L.new(c,c2.inputs[0]);L.new(f,c2.inputs['Scale']);c=c2.outputs[0];rough=.86
    if band:
        lo,hi=band;w1=m('MULTIPLY',m('SUBTRACT',noise(p,1.6,5,.65),.5),.07);w2=m('MULTIPLY',m('SUBTRACT',noise(p,2.1,5,.65),.5),.07)
        e=m('MULTIPLY',rng(m('SUBTRACT',s.outputs[2],m('ADD',w1,lo)),-.008,.012,0,1,True),rng(m('SUBTRACT',m('ADD',w2,hi),s.outputs[2]),-.008,.012,0,1,True))
        br=strokes(n,m,L,noise,u,v,0,.9,26);cov=m('MULTIPLY',e,m('MULTIPLY',rng(br,.24,.46,.55,1,True),rng(m('ADD',m('MULTIPLY',gr,.6),m('MULTIPLY',h,.4)),.34,.46,.35,1,True)))
        red=mixc(n,L,rng(noise(p,2.6,6,.7),.3,.7,0,1),(.36,.050,.026,1),(.47,.090,.045,1));c=mixc(n,L,cov,c,red);H=m('ADD',H,m('MULTIPLY',m('MULTIPLY',cov,br),.035))
    L.new(c,b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=.25
    relief(n,L,o,H,.045);return mt

def relief(n,L,o,H,depth):
    d=n('ShaderNodeDisplacement');L.new(H,d.inputs['Height']);d.inputs['Midlevel'].default_value=1.0;d.inputs['Scale'].default_value=depth;L.new(d.outputs[0],o.inputs['Displacement'])
def carve(o,mt):
    for sl in o.material_slots:sl.link='OBJECT';sl.material=mt
    mt.displacement_method='BOTH';M=o.data.copy();o.data=M;bm=bmesh.new();bm.from_mesh(M);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(M);bm.free()
    k=o.modifiers.new('chad','SUBSURF');k.subdivision_type='SIMPLE';k.levels=0;k.render_levels=1
    for t,a in((k,'use_adaptive_subdivision'),(o.cycles,'use_adaptive_subdivision')):
        if hasattr(t,a):setattr(t,a,True)

ALTAR=('kevesh__','kevesh_katan','kranot__','yesod__')
def altar():
    bpy.context.scene.render.engine='CYCLES'
    a=lime();s=lime((20.683,20.983))
    for o in bpy.data.objects:
        if o.type!='MESH' or o.hide_render:continue
        if o.name.startswith('mizbeach__'):carve(o,s)
        elif o.name.startswith(ALTAR):carve(o,a)
        elif o.name.startswith('sikra__'):o.hide_render=True
