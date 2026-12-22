# סרטון ניסיון של השותפה: הליכה אל שער ניקנור. מראה בלבד, על עותק בזיכרון; המודל והמידות אינם משתנים.
# שימוש: WORK=work python3 tools/shutafa_video_nikanor.py רוחב גובה דגימות קפיצה חלק חלקים תיקיית_פלט
import bpy,sys,os,math,time
import numpy as np
from PIL import Image
from mathutils import Vector
W=os.environ.get('WORK','work').rstrip('/')+'/'
W=os.path.abspath(W)+'/'
HIDE=("avnet_","avuka_","body_","eye_","hair_","ketonet_","kisui_","kohen_","levi_","migbaat_","part__m_f4f1ea","yashen_","yisrael_")
def load():
    bpy.ops.wm.open_mainfile(filepath=W+'model.blend')
    for im in bpy.data.images:
        if im.packed_file or not im.filepath:continue
        p=W+'tex/'+os.path.basename(im.filepath)
        if os.path.exists(p):im.filepath=p;im.reload()
    sc=bpy.context.scene;sc.timeline_markers.clear();sc.frame_set(10801)
    def objs(c):
        yield from c.objects
        for ch in c.children:yield from objs(ch)
    for o in bpy.data.objects:
        if o.name.startswith(HIDE):o.hide_render=True
    for c in bpy.data.collections:
        if c.get('hide_except') is not None and 'noon' not in list(c['hide_except']):
            for o in objs(c):o.hide_render=True
    cd=bpy.data.cameras.new('k');cam=bpy.data.objects.new('k',cd);sc.collection.objects.link(cam);sc.camera=cam
    cam.location=(140,45,90);p=math.radians(-20);cam.rotation_euler=Vector((-math.cos(p),0,math.sin(p))).to_track_quat('-Z','Y').to_euler()
    cd.angle=math.radians(90);cd.clip_start=.1;cd.clip_end=60000
    sun(sc,-35,47);sc.view_settings.exposure=-4
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.use_denoising=True;sc.cycles.max_bounces=4;sc.cycles.transparent_max_bounces=24;sc.cycles.seed=7
    return sc,cam
def sun(sc,az,el):
    az,el=math.radians(az),math.radians(el);s=bpy.data.objects['sun'];z=az+math.pi/2
    s.animation_data and setattr(s.animation_data,'action',None)
    s.rotation_euler=(math.pi/2-el,0,z);t=sc.world.node_tree
    if t.animation_data:t.animation_data.action=None
    for n in t.nodes:
        if n.type=='TEX_SKY':n.sun_rotation=(math.pi-z)%(2*math.pi);n.sun_elevation=el
def render(sc,out,w,h,s,border=None):
    r=sc.render;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100;sc.cycles.samples=s
    r.image_settings.file_format='PNG';r.filepath=out;r.use_border=r.use_crop_to_border=bool(border)
    if border:r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=border
    bpy.ops.render.render(write_still=True)
def G(nt):
    N,L=nt.nodes,nt.links
    def n(t,op=None,**kw):
        x=N.new(t)
        if op:x.operation=op
        for k,v in kw.items():setattr(x,k,v)
        return x
    def m(op,*a,clamp=False):
        x=n('ShaderNodeMath',op);x.use_clamp=clamp
        for i,v in enumerate(a):
            if isinstance(v,(int,float)):x.inputs[i].default_value=v
            else:L.new(v,x.inputs[i])
        return x.outputs[0]
    def noise(vec,scale,det=3,rough=.55):
        x=n('ShaderNodeTexNoise');L.new(vec,x.inputs['Vector']);x.inputs['Scale'].default_value=scale;x.inputs['Detail'].default_value=det;x.inputs['Roughness'].default_value=rough
        return x.outputs[0]
    def rng(v,a,b,c,d,smooth=False):
        x=n('ShaderNodeMapRange');x.clamp=True
        if smooth:x.interpolation_type='SMOOTHSTEP'
        L.new(v,x.inputs['Value'])
        for k,q in zip(('From Min','From Max','To Min','To Max'),(a,b,c,d)):x.inputs[k].default_value=q
        return x.outputs[0]
    def bump(h,dist,normal=None,strength=1):
        x=n('ShaderNodeBump');L.new(h,x.inputs['Height']);x.inputs['Distance'].default_value=dist;x.inputs['Strength'].default_value=strength
        if normal:L.new(normal,x.inputs['Normal'])
        return x.outputs[0]
    def vscale(v,s):
        x=n('ShaderNodeVectorMath','MULTIPLY');L.new(v,x.inputs[0]);x.inputs[1].default_value=s;return x.outputs[0]
    return N,L,n,m,noise,rng,bump,vscale
def edge(m,u,v,su,sv):
    # מרחק מקצה הלוח, באמות
    fu=m('FRACT',u);fv=m('FRACT',v)
    return m('MINIMUM',m('MULTIPLY',m('MINIMUM',fu,m('SUBTRACT',1,fu)),su),m('MULTIPLY',m('MINIMUM',fv,m('SUBTRACT',1,fv)),sv))
def gold(P):
    nt=bpy.data.materials['gold_ulam_chazit_v79'].node_tree;N,L,n,m,noise,rng,bump,vs=G(nt)
    b=N['Principled BSDF'];pos=n('ShaderNodeNewGeometry').outputs['Position'];s=n('ShaderNodeSeparateXYZ');L.new(pos,s.inputs[0])
    u=m('MULTIPLY',m('ADD',s.outputs[0],s.outputs[1]),.2);v=m('MULTIPLY',s.outputs[2],.2)
    c=n('ShaderNodeCombineXYZ');L.new(m('FLOOR',u),c.inputs[0]);L.new(m('FLOOR',v),c.inputs[1])
    w=n('ShaderNodeTexWhiteNoise');L.new(c.outputs[0],w.inputs['Vector']);sc=n('ShaderNodeSeparateColor');L.new(w.outputs['Color'],sc.inputs[0]);r1,r2,r3=sc.outputs[:3]
    d=edge(m,u,v,5,5)
    # גלי ריקוע רחבים, פגיעות פטיש, קימור הלוח לשוליו
    big=noise(vs(pos,(1,1,1)),P.get('bigs',.45),2);mid=noise(pos,1.6,2)
    vo=n('ShaderNodeTexVoronoi');L.new(pos,vo.inputs['Vector']);vo.inputs['Scale'].default_value=P.get('hs',2.6);vo.feature='SMOOTH_F1'
    pil=rng(d,0,1.1,0,1,True);seam=rng(d,.015,.07,0,1,True)
    nn=bump(big,P.get('big',.05));nn=bump(mid,P.get('mid',.006),nn);nn=bump(vo.outputs['Distance'],P.get('ham',.004),nn);nn=bump(pil,P.get('pil',.015),nn);nn=bump(seam,.012,nn)
    cen=n('ShaderNodeVectorMath','SUBTRACT');L.new(w.outputs['Color'],cen.inputs[0]);cen.inputs[1].default_value=(.5,.5,.5)
    ad=n('ShaderNodeVectorMath','ADD');L.new(nn,ad.inputs[0]);L.new(vs(cen.outputs[0],(P.get('tilt',.018),)*3),ad.inputs[1]);no=n('ShaderNodeVectorMath','NORMALIZE');L.new(ad.outputs[0],no.inputs[0]);L.new(no.outputs[0],b.inputs['Normal'])
    # חספוס: מלוטש, עם עמעום עדין ולא אחיד
    ro=m('ADD',rng(noise(pos,.25,6,.65),.3,.7,P.get('r0',.15),P.get('r1',.23)),m('MULTIPLY',r1,.06));ro=m('ADD',ro,rng(seam,0,1,.2,0));L.new(ro,b.inputs['Roughness'])
    x=n('ShaderNodeMix',data_type='RGBA');A,B=P.get('colA',(.97,.63,.20,1)),P.get('colB',(1,.70,.26,1));q=[i for i in x.inputs if i.type=='RGBA'];q[0].default_value=A;q[1].default_value=B
    L.new(m('ADD',m('MULTIPLY',r2,.6),m('MULTIPLY',big,.4)),x.inputs[0]);co=[o for o in x.outputs if o.type=='RGBA'][0]
    h=n('ShaderNodeVectorMath','SCALE');L.new(co,h.inputs[0]);L.new(rng(seam,0,1,.35,1),h.inputs['Scale']);L.new(h.outputs[0],b.inputs['Base Color'])
def stone(name,P,cell=None,floor=False):
    mt=bpy.data.materials.get(name)
    if not mt:return
    nt=mt.node_tree;N,L,n,m,noise,rng,bump,vs=G(nt);b=N['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket;ns=b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
    geo=n('ShaderNodeNewGeometry');pos=geo.outputs['Position']
    f=rng(noise(pos,.035,5,.6),.3,.7,.86,1.08)                       # בליה רחבה
    f=m('MULTIPLY',f,rng(noise(pos,.9,8,.72),.28,.72,.80,1.14))      # כתמים בקנה מידה של אבן
    f=m('MULTIPLY',f,rng(noise(pos,7,5,.7),.3,.7,.90,1.07))          # גרעין
    if not floor:                                                    # נזילות מים אנכיות על הכתלים
        f=m('MULTIPLY',f,rng(noise(vs(pos,(.8,.8,.045)),1,5,.6),.42,.72,1.04,.78))
    joint=None
    if cell:
        p,has=cell;u=N[p+'_cx'].outputs[0];v=N[p+'_ry'].outputs[0]
        c=n('ShaderNodeCombineXYZ');L.new(m('FLOOR',u),c.inputs[0]);L.new(m('FLOOR',v),c.inputs[1]);w=n('ShaderNodeTexWhiteNoise');L.new(c.outputs[0],w.inputs['Vector'])
        f=m('MULTIPLY',f,rng(w.outputs[0],0,1,.84,1.12))
        d=m('ADD',edge(m,u,v,2.25,2.25),m('MULTIPLY',m('SUBTRACT',noise(pos,2.5,3),.5),.05));joint=rng(d,P.get('j0',.012),P.get('j1',.045),0,1,True)
        f=m('MULTIPLY',f,rng(joint,0,1,P.get('jd',.45),1))
        f=m('MULTIPLY',f,rng(d,.03,.35,.90,1.0,True))
    ao=n('ShaderNodeAmbientOcclusion');ao.samples=4;ao.inputs['Distance'].default_value=3.0;f=m('MULTIPLY',f,rng(ao.outputs['AO'],.35,.95,P.get('ao',.62),1.04))
    f=m('MULTIPLY',f,P.get('gain',1.0))
    s=n('ShaderNodeVectorMath','SCALE');L.new(src,s.inputs[0]);L.new(f,s.inputs['Scale']);L.new(s.outputs[0],b.inputs['Base Color'])
    q=bump(noise(pos,3.5,8,.7),P.get('gr',.05),ns)
    if joint:q=bump(joint,P.get('jb',.05),q)
    L.new(q,b.inputs['Normal'])
def fixes():
    # פאות חופפות שנראו ככתמים שחורים: הזחה של מאית אמה, בעותק בלבד
    o=bpy.data.objects['azara__m_e0a82a_0.90_0.24_'];M=o.matrix_world.copy();M.translation[2]+=.01;o.matrix_world=M
    import bmesh
    o=bpy.data.objects['nikanor__m_c2733e_0.80_0.35_'];bm=bmesh.new();bm.from_mesh(o.data);seen=set();i=0
    ax=o.matrix_world.to_3x3().inverted()@Vector((1,0,0))
    for v in bm.verts:
        if v in seen:continue
        st=[v];comp=[];seen.add(v)
        while st:
            q=st.pop();comp.append(q)
            for e in q.link_edges:
                w=e.other_vert(q)
                if w not in seen:seen.add(w);st.append(w)
        for q in comp:q.co+=ax*(.004*i)
        i+=1
    bm.to_mesh(o.data);bm.free();print('nikanor parts',i)
def apply_base(P={}):
    gold(P);fixes()
    stone('har_ritzpa_v122',P,('v122',1),True);stone('limestone_warm',P,('v126',1),False);stone('v145_gazit_ezrot',P);stone('v144_gazit_lishkot',P);stone('limestone_ashlar',P,('v127',1));stone('city_bayit_v114',P)
    sc=bpy.context.scene;sc.view_settings.look='AgX - Medium High Contrast';sc.cycles.max_bounces=6
SMK=[]
def near_stone():
    for mt in bpy.data.materials:
        if not mt.node_tree:continue
        N,L=mt.node_tree.nodes,mt.node_tree.links
        h=N.get('herod_tex')
        if h:   # תמונת האבן מכילה חריצים משלה, שאינם חופפים לגבולות האבנים במודל; נשאר הגוון הממוצע שלה
            c=N.new('ShaderNodeRGB');c.outputs[0].default_value=(.522,.431,.301,1)
            for l in list(h.outputs[0].links):L.new(c.outputs[0],l.to_socket)
            if 'herod_bump' in N:N['herod_bump'].inputs['Strength'].default_value=0
def sky():
    # העננים שנראים בשמיים לא נכללו בהשתקפות, ולכן הזהב ראה רק כחול
    t=bpy.context.scene.world.node_tree;N,L=t.nodes,t.links;lp=N['Light Path']
    mx=N.new('ShaderNodeMath');mx.operation='MAXIMUM';L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);L.new(lp.outputs['Is Glossy Ray'],mx.inputs[1])
    for l in list(lp.outputs['Is Camera Ray'].links):
        if l.to_node!=mx:L.new(mx.outputs[0],l.to_socket)
    # בהשתקפות בלבד: שמיים רכים יותר (ניסיון, יחד עם גוון הזהב)
    bg=N['Background'];src=bg.inputs['Color'].links[0].from_socket
    hs=N.new('ShaderNodeHueSaturation');L.new(src,hs.inputs['Color']);hs.inputs['Saturation'].default_value=.55
    m=N.new('ShaderNodeMix');m.data_type='RGBA';q=[i for i in m.inputs if i.type=='RGBA'];L.new(lp.outputs['Is Glossy Ray'],m.inputs[0]);L.new(src,q[0]);L.new(hs.outputs[0],q[1]);L.new([o for o in m.outputs if o.type=='RGBA'][0],bg.inputs['Color'])
def bronze():
    nt=bpy.data.materials['corinthian_bronze'].node_tree;N,L,n,m,noise,rng,bump,vs=G(nt);b=N['Principled BSDF']
    pos=n('ShaderNodeNewGeometry').outputs['Position']
    ho=N['v93_honey'];L.new(rng(noise(pos,.8,4,.6),.3,.7,.3,.7),[i for i in ho.inputs if i.name=='Factor' and i.type=='VALUE'][0])
    N['v93_rough'].inputs['To Min'].default_value=.16;N['v93_rough'].inputs['To Max'].default_value=.24
    N['v93_brush_bump'].inputs['Strength'].default_value=.008
    old=b.inputs['Normal'].links[0].from_socket
    vo=n('ShaderNodeTexVoronoi');vo.feature='SMOOTH_F1';vo.inputs['Scale'].default_value=2.6;L.new(pos,vo.inputs['Vector'])
    q=bump(noise(pos,.5,2),.04,old);q=bump(vo.outputs['Distance'],.006,q);L.new(q,b.inputs['Normal'])
def smoke():
    nt=bpy.data.materials['smoke_maarachah_T104'].node_tree;N,L=nt.nodes,nt.links;geo=N['Geometry'].outputs['Position']
    mp=N.new('ShaderNodeMapping');t=N['Noise Texture.001'];L.new(geo,mp.inputs[0]);L.new(mp.outputs[0],t.inputs['Vector'])
    SMK.extend([(mp,1.0),(N['v60_billow_map'],.3),(N['Mapping'],.12)])
def smoke_time(sec):   # עולה ישר מעלה, כשתי אמות וחצי בשנייה
    for nd,s in SMK:nd.inputs['Location'].default_value[2]=-2.5*sec*s
def apply2(P={}):
    apply_base(P);near_stone();sky();bronze();smoke()
    sc=bpy.context.scene;sc.view_settings.look='AgX - Medium High Contrast'
TILES=[(70,195),(210,195),(640,195),(290,408),(545,408),(70,625),(295,625),(525,625)]
def one_slab():
    # תמונת השיש מכילה חריצי ריצוף. כל אבן במודל מקבלת פנים של לוח אחד מתוכה, כמו v144-v148 בכותלי הגזית
    for name,p in (('limestone_ashlar','v127'),('limestone_warm','v126'),('har_ritzpa_v122','v122')):
        nt=bpy.data.materials[name].node_tree;N,L,n,m,noise,rng,bump,vs=G(nt)
        u=m('FRACT',N[p+'_cx'].outputs[0]);v=m('FRACT',N[p+'_ry'].outputs[0])
        w=n('ShaderNodeTexWhiteNoise');L.new(vs(N[p+'_cell'].outputs[0],(1.7,2.3,1.1)),w.inputs['Vector']);sc=n('ShaderNodeSeparateColor');L.new(w.outputs['Color'],sc.inputs[0])
        r=n('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT'
        for i,(x,y) in enumerate(TILES):
            e=r.color_ramp.elements[i] if i<2 else r.color_ramp.elements.new(i/len(TILES))
            e.position=i/len(TILES)
        for e,(x,y) in zip(r.color_ramp.elements,TILES):e.color=(x/900,1-(y+198)/900,0,1)
        L.new(sc.outputs[0],r.inputs[0]);o=n('ShaderNodeSeparateColor');L.new(r.outputs[0],o.inputs[0])
        f=m('GREATER_THAN',sc.outputs[1],.5);u=m('ABSOLUTE',m('SUBTRACT',f,u))
        c=n('ShaderNodeCombineXYZ');L.new(m('MULTIPLY_ADD',u,.22,o.outputs[0]),c.inputs[0]);L.new(m('MULTIPLY_ADD',v,.22,o.outputs[1]),c.inputs[1])
        for t in N:
            if t.type=='TEX_IMAGE' and t.image and 'marble_01' in t.image.name:t.projection='FLAT';L.new(c.outputs[0],t.inputs[0])
def azara_floor():
    # אותם חריצי ריצוף מיותרים ברצפת העזרה: הגוון הממוצע של תמונת השיש, עם גרעין ועננות של אבן; חלוקת הלוחות של המודל נשארת
    nt=bpy.data.materials['azara_pavement_slabs'].node_tree;N,L,n,m,noise,rng,bump,vs=G(nt);b=N['Principled BSDF'];pos=n('ShaderNodeNewGeometry').outputs['Position']
    f=m('MULTIPLY',rng(noise(pos,.8,8,.7),.28,.72,.86,1.12),rng(noise(pos,9,5,.7),.3,.7,.93,1.05));f=m('MULTIPLY',f,rng(noise(pos,26,2,.5),.24,.34,.7,1))
    im=N['Image Texture'].image;px=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(px);px=px.reshape(-1,4)[:,:3].mean(0)
    lin=[float(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in px]
    c=n('ShaderNodeRGB');c.outputs[0].default_value=(*lin,1);h=n('ShaderNodeVectorMath','SCALE');L.new(c.outputs[0],h.inputs[0]);L.new(f,h.inputs['Scale'])
    for l in list(N['Image Texture'].outputs[0].links):L.new(h.outputs[0],l.to_socket)
    r=rng(noise(pos,1.5,6,.65),.3,.7,.35,.7)
    for l in list(N['Image Texture.001'].outputs[0].links):L.new(r,l.to_socket)
    L.new(bump(noise(pos,5,7,.7),.008,b.inputs['Normal'].links[0].from_socket),b.inputs['Normal'])
def close_up():
    one_slab();azara_floor()
    A=bpy.data.materials['altar_lime_plaster'].node_tree.nodes   # סיד: טיח ביד, קצת יותר חי מקרוב
    A['v102_sid_trowel_bump'].inputs['Strength'].default_value=.5;A['v102_sid_mid_r'].inputs['To Min'].default_value=.87;A['v102_sid_big_r'].inputs['To Min'].default_value=.80
    N=bpy.data.materials['corinthian_bronze'].node_tree.nodes
    N['v93_low'].inputs['To Max'].default_value=.12;N['v93_patina_spots'].inputs['To Max'].default_value=.05

NEAR=dict(jd=.6,ao=.8,gr=.018,jb=.02,j0=.006,j1=.026)
def sm(t):return t*t*(3-2*t)
def path(t):
    # הליכה מתחנה 3 (‎-4) אל תוך השער; גובה עין 3.2 אמות מעל הרצפה או קו המעלות
    e=.12;u=t if False else (t-e/2 if e<t<1-e else (t*t/(2*e) if t<=e else 1-e-(1-t)**2/(2*e)))/(1-e)
    x=-6.5-23.5*u
    def fl(x):return 6+7.5*min(1,max(0,(-15.8-x)/7.6))
    z=sum(fl(x+d*.35) for d in range(-7,8))/15+3.2
    return x,45,z,0
def setcam(cam,t):
    x,y,z,_=path(t);cam.location=(x,y,z)
    # מבט אל פתח השער, ואחר כך אל המזבח והאולם; יורד לאט לאופק
    pit=math.radians(13+3*sm(t));cam.rotation_euler=Vector((-math.cos(pit),0,math.sin(pit))).to_track_quat('-Z','Y').to_euler();cam.data.angle=math.radians(84)
def lut():   # העין מסתגלת לצל: הרמה עדינה של הכהים בלבד
    x=np.arange(256)/255;y=x+.55*x*(1-x)**5*1.6;return (np.clip(y,0,1)*255).round().astype('uint8')

FRAMES=288
def frame(sc,cam,i,out,w,h,s):
    t=i/(FRAMES-1);setcam(cam,t);smoke_time(i/24);sc.cycles.seed=7+i
    p=f'{out}/{i:04d}.png';render(sc,p,w,h,s)
    Image.fromarray(lut()[np.asarray(Image.open(p).convert('RGB'))]).save(f'{out}/{i:04d}.jpg',quality=97,subsampling=0);os.remove(p)
if __name__=='__main__':
    w,h,s,step,shard,shards=map(int,sys.argv[1:7]);out=sys.argv[7];os.makedirs(out,exist_ok=True)
    todo=list(range(0,FRAMES,step))[shard::shards]
    sc,cam=load();apply2(NEAR);close_up();sc.cycles.use_adaptive_sampling=False;sc.render.use_persistent_data=True
    for i in todo:
        if os.path.exists(f'{out}/{i:04d}.jpg'):continue
        t0=time.time();frame(sc,cam,i,out,w,h,s);print('FRAME',i,round(time.time()-t0),flush=True)
