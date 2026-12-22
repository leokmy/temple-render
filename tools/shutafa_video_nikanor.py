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
    sun(sc,-35,47);sc.view_settings.exposure=-4.2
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
    # ריקוע דק מפזר חלק מאור השמש לכל הכיוונים: כך הזהב נשאר בהיר גם מגבוה, כשההשתקפות עצמה רואה רצפה
    if P.get('sheen',.14):
        out=[k for k in N if k.type=='OUTPUT_MATERIAL'][0];g2=n('ShaderNodeBsdfAnisotropic');g2.inputs['Roughness'].default_value=P.get('sheenr',.55);g2.inputs['Color'].default_value=(1,.74,.24,1);L.new(no.outputs[0],g2.inputs['Normal'])
        ms=n('ShaderNodeMixShader');ms.inputs[0].default_value=P.get('sheen',.14);L.new(b.outputs[0],ms.inputs[1]);L.new(g2.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],out.inputs['Surface'])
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
        f=m('MULTIPLY',f,rng(w.outputs[0],0,1,P.get('v0',.84),P.get('v1',1.12)))
        d=m('ADD',edge(m,u,v,2.25,2.25),m('MULTIPLY',m('SUBTRACT',noise(pos,2.5,3),.5),P.get('jw',.05)));joint=rng(d,P.get('j0',.012),P.get('j1',.045),0,1,True)
        f=m('MULTIPLY',f,rng(joint,0,1,P.get('jd',.45),1))
        f=m('MULTIPLY',f,rng(d,.03,.35,.90,1.0,True))
    ao=n('ShaderNodeAmbientOcclusion');ao.samples=4;ao.inputs['Distance'].default_value=3.0;f=m('MULTIPLY',f,rng(ao.outputs['AO'],.35,.95,P.get('ao',.62),1.04))
    f=m('MULTIPLY',f,P.get('gain',1.0))
    s=n('ShaderNodeVectorMath','SCALE');L.new(src,s.inputs[0]);L.new(f,s.inputs['Scale']);L.new(s.outputs[0],b.inputs['Base Color'])
    q=bump(noise(pos,3.5,8,.7),P.get('gr',.05),ns)
    if joint:q=bump(joint,P.get('jb',.05),q)
    if P.get('touch'):
        # תחושת מגע: סיתות עדין, גרגר גיר, ונטייה זעירה של כל אבן. הפינות חדות והאבן שלמה, בלי סדקים ובלי נקבים (רמב"ם בית הבחירה א,יד-טו)
        big=noise(pos,1.3,3,.5);q=bump(big,.045,q)
        tool=noise(vs(pos,(1,1,.55)),11,4,.6);q=bump(tool,.010,q)
        gr=noise(pos,38,5,.7);q=bump(gr,.0035,q);q=bump(noise(pos,120,2,.6),.0008,q)
        s2=n('ShaderNodeVectorMath','SCALE');L.new(b.inputs['Base Color'].links[0].from_socket,s2.inputs[0]);L.new(m('MULTIPLY',rng(tool,.3,.7,.93,1.05),rng(gr,.3,.7,.90,1.08)),s2.inputs['Scale']);L.new(s2.outputs[0],b.inputs['Base Color'])
        if cell:
            cn=n('ShaderNodeVectorMath','SUBTRACT');L.new(w.outputs['Color'],cn.inputs[0]);cn.inputs[1].default_value=(.5,.5,.5)
            ad=n('ShaderNodeVectorMath','ADD');L.new(q,ad.inputs[0]);L.new(vs(cn.outputs[0],(.04,)*3),ad.inputs[1]);no=n('ShaderNodeVectorMath','NORMALIZE');L.new(ad.outputs[0],no.inputs[0]);q=no.outputs[0]
    L.new(q,b.inputs['Normal'])
def fixes():
    # כתמים שחורים נולדו ממשטחים כפולים, ששני חלקים חופפים בהם זה בזה. מסירים רק את הכפילות הנסתרת: פני הבניין הנראים לא זזים
    import bmesh
    def edit(name,f):
        o=bpy.data.objects[name];M=o.matrix_world.copy();I=M.inverted();bm=bmesh.new();bm.from_mesh(o.data);f(bm,M,I);bm.to_mesh(o.data);bm.free()
    near=lambda a,b:abs(a-b)<.002
    def jambs(bm,M,I):      # ראשי המזוזות (33.5 עד 34) בלועים בתוך המשקוף
        for v in bm.verts:
            p=M@v.co
            if near(p.z,34):p.z=33.5;v.co=I@p
        dead=[f for f in bm.faces if all(near((M@v.co).z,33.5) for v in f.verts) and not any(near((M@v.co).y,y) for v in f.verts for y in (34,56)) and max((M@v.co).y for v in f.verts)-min((M@v.co).y for v in f.verts)<2]
        print('jamb tops removed',len(dead));bmesh.ops.delete(bm,geom=dead,context='FACES')
    edit('nikanor__m_c2733e_0.80_0.35_',jambs)
    def cap(bm,M,I):        # שתי הפינות המזרחיות של כרכוב העזרה כפולות עם כרכוב כותל המזרח
        k=0
        for v in bm.verts:
            p=M@v.co
            if near(p.x,-27.4):p.x=-33.6;v.co=I@p;k+=1
        print('cap verts',k)
    edit('azara__m_e0a82a_0.90_0.24_',cap)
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
    ho=N['v93_honey'];c=[i for i in ho.inputs if i.type=='RGBA'];c[0].default_value=(.84,.63,.25,1);c[1].default_value=(.96,.76,.34,1)   # נחושת צהובה מבריקה (מידות ב,ג: שנחושתן מצהיב)
    L.new(rng(noise(pos,.8,4,.6),.3,.7,.3,.7),[i for i in ho.inputs if i.name=='Factor' and i.type=='VALUE'][0])
    N['v93_rough'].inputs['To Min'].default_value=.16;N['v93_rough'].inputs['To Max'].default_value=.24
    N['v93_brush_bump'].inputs['Strength'].default_value=.008
    old=b.inputs['Normal'].links[0].from_socket
    vo=n('ShaderNodeTexVoronoi');vo.feature='SMOOTH_F1';vo.inputs['Scale'].default_value=2.6;L.new(pos,vo.inputs['Vector'])
    q=bump(noise(pos,.5,2),.04,old);q=bump(vo.outputs['Distance'],.006,q);L.new(q,b.inputs['Normal'])
def smoke():
    nt=bpy.data.materials['smoke_maarachah_T104'].node_tree;N,L=nt.nodes,nt.links;geo=N['Geometry'].outputs['Position']
    mp=N.new('ShaderNodeMapping');t=N['Noise Texture.001'];L.new(geo,mp.inputs[0]);L.new(mp.outputs[0],t.inputs['Vector'])
    SMK.extend([(mp,1.0),(N['v60_billow_map'],.3),(N['Mapping'],.12)])
def smoke_soft():
    N=bpy.data.materials['smoke_maarachah_T104'].node_tree.nodes
    N['v59_base_density'].inputs[1].default_value=1.15;N['v60_billow_range'].inputs['To Min'].default_value=0;N['Map Range.003'].inputs['From Min'].default_value=.38;N['Map Range.003'].inputs['From Max'].default_value=.66;N['Map Range.003'].inputs['To Min'].default_value=0
def flames():
    # לשונות אש נפרדות במקום אובך אחיד. גובה הלהבה והנפח של המודל לא משתנים
    N=bpy.data.materials['fire_volume_T104'].node_tree.nodes
    for k,v in (('Math.009',26),('Math.026',160),('Math.007',.42)):
        for i in N[k].inputs:
            if not i.is_linked:i.default_value=v
    N['Noise Texture'].inputs['Scale'].default_value=1.3;N['Mapping'].inputs['Scale'].default_value=(1.7,1.7,.45)
def cedar():
    # ארז לפי מחקר החומרים: סיבים ופסים לאורך הקורה, גוון בסיס B99058
    src=bpy.data.materials['arez_klonsaot_v58']
    for o in list(bpy.data.objects):
        if o.type!='MESH':continue
        for sl in o.material_slots:
            if sl.material!=src:continue
            ax=int(np.argmax(o.dimensions));nm=f'arez_sivim_{ax}';mt=bpy.data.materials.get(nm)
            if not mt:
                mt=src.copy();mt.name=nm;N,L,n,m,noise,rng,bump,vs=G(mt.node_tree);b=N['Principled BSDF'];pos=n('ShaderNodeNewGeometry').outputs['Position']
                k=[9,9,9];k[ax]=.35;g=noise(vs(pos,k),1,6,.62);k2=[60,60,60];k2[ax]=2;f=noise(vs(pos,k2),1,3,.6)
                r=n('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.32;r.color_ramp.elements[0].color=(.27,.13,.05,1);r.color_ramp.elements[1].position=.62;r.color_ramp.elements[1].color=(.56,.33,.13,1);L.new(g,r.inputs[0])
                h=n('ShaderNodeVectorMath','SCALE');L.new(r.outputs[0],h.inputs[0]);L.new(rng(f,.3,.7,.8,1.1),h.inputs['Scale']);L.new(h.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.5;L.new(bump(f,.004,bump(g,.01)),b.inputs['Normal'])
            sl.material=mt
def aba():
    # תשובות אבא מ-22.12.2026, על עותק בלבד: פסי זהב דקים בין לוחות שיש לבן מבריק בעזרה; שורות ירוקות בקירות הבית; רצפת ההיכל שיש זהבהב
    nt=bpy.data.materials['azara_pavement_slabs'].node_tree;N,L=nt.nodes,nt.links;b=N['Principled BSDF']
    N['Mix.001'].inputs[7].default_value=(1,.62,.18,1);L.new(N['Math.002'].outputs[0],b.inputs['Metallic']);N['Mix.002'].inputs[3].default_value=.2
    N['Hue/Saturation/Value'].inputs['Saturation'].default_value=.14;N['Hue/Saturation/Value'].inputs['Value'].default_value=1.45
    N['Map Range.001'].inputs['To Min'].default_value=.10;N['Map Range.001'].inputs['To Max'].default_value=.24
    N,L,n,m,noise,rng,bump,vs=G(bpy.data.materials['bayit_marble_white'].node_tree);b=N['Principled BSDF'];pos=n('ShaderNodeNewGeometry').outputs['Position']
    x=n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');q=[i for i in x.inputs if i.type=='RGBA'];v=n('ShaderNodeValToRGB');v.color_ramp.elements[0].position=.36;v.color_ramp.elements[0].color=(.27,.43,.41,1);v.color_ramp.elements[1].position=.66;v.color_ramp.elements[1].color=(.58,.72,.69,1)
    w=n('ShaderNodeTexNoise');L.new(vs(pos,(1,1,2.2)),w.inputs['Vector']);w.inputs['Scale'].default_value=.55;w.inputs['Detail'].default_value=9;w.inputs['Distortion'].default_value=1.8;L.new(w.outputs[0],v.inputs[0])
    top=m('LESS_THAN',N['Math.002'].outputs[0],.5);L.new(m('MULTIPLY',N['Math.007'].outputs[0],top),x.inputs[0]);L.new(b.inputs['Base Color'].links[0].from_socket,q[0]);L.new(v.outputs[0],q[1]);L.new([o for o in x.outputs if o.type=='RGBA'][0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.38
    o=bpy.data.objects['heichal__m_ffffff_0.00_0.70_tex'];mt=bpy.data.materials['azara_pavement_slabs'].copy();mt.name='heichal_shayish_zahavhav';N=mt.node_tree.nodes
    N['Mix'].inputs[7].default_value=(1,.80,.48,1);o.material_slots[0].material=mt
def blue_sky():
    # יום בהיר אחרי גשם: פחות אובך, תכלת עמוקה, עננים לבנים. מיקום השמש לא משתנה
    t=bpy.context.scene.world.node_tree;N,L=t.nodes,t.links;N['Sky Texture'].aerosol_density=.3
    # מה שהמצלמה רואה בלבד; האור על הבניין נשאר של שמיים פיזיקליים
    mx=N['Mix'];a=[i for i in mx.inputs if i.type=='RGBA'][0];h=N.new('ShaderNodeHueSaturation');L.new(N['Sky Texture'].outputs[0],h.inputs['Color']);h.inputs['Hue'].default_value=.505;h.inputs['Saturation'].default_value=1.0;h.inputs['Value'].default_value=1.55
    m=N.new('ShaderNodeMix');m.data_type='RGBA';q=[i for i in m.inputs if i.type=='RGBA'];L.new(N['Light Path'].outputs['Is Camera Ray'],m.inputs[0]);L.new(N['Sky Texture'].outputs[0],q[0]);L.new(h.outputs[0],q[1]);L.new([o for o in m.outputs if o.type=='RGBA'][0],a)
def smoke_time(sec):   # עולה ישר מעלה, כשתי אמות וחצי בשנייה
    for nd,s in SMK:nd.inputs['Location'].default_value[2]=-2.5*sec*s
    # להבות: עולות כארבע אמות בשנייה ומשנות צורה תוך כדי
    N=bpy.data.materials['fire_volume_T104'].node_tree.nodes;t=N['Noise Texture'];t.noise_dimensions='4D';t.inputs['W'].default_value=1.4*sec;N['Mapping'].inputs['Location'].default_value[2]=-1.8*sec
def apply2(P={}):
    st=steps_material();apply_base(P);stone('maalot15_even',P,('v127',1));steps_edge(*st);near_stone();sky();bronze();smoke()
    sc=bpy.context.scene;sc.view_settings.look='AgX - Medium High Contrast'
def stairs_dark():
    # מדרגות שבנויות כתיבות זו בתוך זו: הדפנות חופפות, וקרני האור נתקעות ביניהן ויוצא כתם שחור. קרן שפוגעת במרחק אפסי עוברת הלאה. שום אבן לא זזה
    new={}
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.name.startswith('g-'):continue
        for sl in o.material_slots:
            a=sl.material
            if not a or not a.use_nodes:continue
            if a.name not in new:
                c=a.copy();N,L,n,m,*_=G(c.node_tree);out=[x for x in N if x.type=='OUTPUT_MATERIAL'][0];l=n('ShaderNodeLightPath');mx=n('ShaderNodeMixShader')
                L.new(m('MULTIPLY',m('LESS_THAN',l.outputs['Ray Length'],.0015),m('SUBTRACT',1,l.outputs['Is Camera Ray'])),mx.inputs[0]);L.new(out.inputs[0].links[0].from_socket,mx.inputs[1]);L.new(n('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[2]);L.new(mx.outputs[0],out.inputs[0]);new[a.name]=c
            sl.link='OBJECT';sl.material=new[a.name]
    bpy.context.scene.cycles.transparent_max_bounces=64
def steps_material():
    # חמש עשרה המעלות: עותק של חומר האבן, שבו כל מעלה היא שורת אבנים משלה סביב ציר השער. לפני כן שורות הכותל (2.25 אמה) חצו כמה מעלות
    mt=bpy.data.materials['limestone_ashlar'].copy();mt.name='maalot15_even'
    o=bpy.data.objects['maalot15__m_ffffff_0.00_0.70_tex']
    for sl in o.material_slots:
        if sl.material and sl.material.name=='limestone_ashlar':sl.material=mt
    N,L,n,m,noise,rng,bump,vs=G(mt.node_tree);pos=n('ShaderNodeNewGeometry').outputs['Position'];q=n('ShaderNodeSeparateXYZ');L.new(pos,q.inputs[0]);x,y,z=q.outputs
    dx=m('ADD',x,28);dy=m('SUBTRACT',y,45);r=m('SQRT',m('ADD',m('MULTIPLY',dx,dx),m('MULTIPLY',dy,dy)));h=m('DIVIDE',m('SUBTRACT',z,6),.5)
    k=m('MAXIMUM',m('FLOOR',m('SUBTRACT',h,.002)),0);fz=m('SUBTRACT',h,k);t=m('SUBTRACT',m('ADD',m('MULTIPLY',r,2),k),23)
    ang=m('ARCTAN2',dy,dx);R=m('SUBTRACT',12,m('MULTIPLY',k,.5))
    cx=m('ADD',m('DIVIDE',m('MULTIPLY',ang,R),2.25),m('MULTIPLY',k,.618));ry=m('ADD',m('ADD',k,.3),m('MULTIPLY',m('ADD',fz,t),.2))
    land=m('MULTIPLY',m('GREATER_THAN',z,13.499),m('LESS_THAN',r,4.99))
    for name,new in (('v127_cx',cx),('v127_ry',ry)):
        old=N[name];mix=m('ADD',m('MULTIPLY',old.outputs[0],land),m('MULTIPLY',new,m('SUBTRACT',1,land)));mx=mix.node
        mine={mx}|{l.to_node for l in old.outputs[0].links if l.to_node.name.startswith('Math')and not l.to_node.name.startswith('v127')}
        for l in list(old.outputs[0].links):
            if l.to_node.name.startswith('v127'):L.new(mix,l.to_socket)
        old.name=name+'_kotel';mx.name=name
    L.new(N['v127_col'].outputs[0],N['v127_cell'].inputs[0]);L.new(k,N['v127_cell'].inputs[2])   # גוון אחד לכל אבן: קודם הגוון התחלף באמצע אבן במקום שהקשת פונה 45 מעלות
    return mt,m('MULTIPLY',m('MINIMUM',fz,t),m('SUBTRACT',1,land)),(dx,dy)
def steps_edge(mt,e,d):
    # קצה חד שתופס קו אור דק, בלי שחיקה ובלי שינוי צורה
    N,L,n,m,noise,rng,bump,vs=G(mt.node_tree);b=N['Principled BSDF'];w=rng(e,.955,.99,0,1,True)
    c=n('ShaderNodeCombineXYZ');L.new(d[0],c.inputs[0]);L.new(d[1],c.inputs[1]);nr=n('ShaderNodeVectorMath','NORMALIZE');L.new(c.outputs[0],nr.inputs[0])
    up=n('ShaderNodeVectorMath','ADD');L.new(nr.outputs[0],up.inputs[0]);up.inputs[1].default_value=(0,0,1)
    sc=n('ShaderNodeVectorMath','SCALE');L.new(up.outputs[0],sc.inputs[0]);L.new(m('MULTIPLY',w,.7),sc.inputs['Scale'])
    ad=n('ShaderNodeVectorMath','ADD');L.new(b.inputs['Normal'].links[0].from_socket,ad.inputs[0]);L.new(sc.outputs[0],ad.inputs[1]);no=n('ShaderNodeVectorMath','NORMALIZE');L.new(ad.outputs[0],no.inputs[0]);L.new(no.outputs[0],b.inputs['Normal'])
    s=n('ShaderNodeVectorMath','SCALE');L.new(b.inputs['Base Color'].links[0].from_socket,s.inputs[0]);L.new(rng(w,0,1,1,1.05),s.inputs['Scale']);L.new(s.outputs[0],b.inputs['Base Color'])
TILES=[(30,3),(110,3),(320,3),(395,3),(425,195),(290,415),(340,415),(60,200)]   # רק חלקים נקיים מסדקים
def one_slab():
    # תמונת השיש מכילה חריצי ריצוף. כל אבן במודל מקבלת פנים של לוח אחד מתוכה, כמו v144-v148 בכותלי הגזית
    for name,p in (('limestone_ashlar','v127'),('maalot15_even','v127'),('limestone_warm','v126'),('har_ritzpa_v122','v122')):
        nt=bpy.data.materials[name].node_tree;N,L,n,m,noise,rng,bump,vs=G(nt)
        u=m('FRACT',N[p+'_cx'].outputs[0]);v=m('FRACT',N[p+'_ry'].outputs[0])
        w=n('ShaderNodeTexWhiteNoise');L.new(vs(N[p+'_cell'].outputs[0],(1.7,2.3,1.1)),w.inputs['Vector']);sc=n('ShaderNodeSeparateColor');L.new(w.outputs['Color'],sc.inputs[0])
        r=n('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT'
        for i,(x,y) in enumerate(TILES):
            e=r.color_ramp.elements[i] if i<2 else r.color_ramp.elements.new(i/len(TILES))
            e.position=i/len(TILES)
        for e,(x,y) in zip(r.color_ramp.elements,TILES):e.color=(x/900,1-(y+178)/900,0,1)
        L.new(sc.outputs[0],r.inputs[0]);o=n('ShaderNodeSeparateColor');L.new(r.outputs[0],o.inputs[0])
        f=m('GREATER_THAN',sc.outputs[1],.5);u=m('ABSOLUTE',m('SUBTRACT',f,u))
        c=n('ShaderNodeCombineXYZ');L.new(m('MULTIPLY_ADD',u,.196,o.outputs[0]),c.inputs[0]);L.new(m('MULTIPLY_ADD',v,.196,o.outputs[1]),c.inputs[1])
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
    one_slab();azara_floor();cedar();aba();stairs_dark();blue_sky();smoke_soft();flames();bpy.context.scene.cycles.max_bounces=8;bpy.context.scene.cycles.diffuse_bounces=6
    A=bpy.data.materials['altar_lime_plaster'].node_tree.nodes   # סיד: טיח ביד, קצת יותר חי מקרוב
    A['v102_sid_trowel_bump'].inputs['Strength'].default_value=.3;A['v102_sid_mid_r'].inputs['To Min'].default_value=.87;A['v102_sid_big_r'].inputs['To Min'].default_value=.80
    N=bpy.data.materials['corinthian_bronze'].node_tree.nodes
    N['v93_low'].inputs['To Max'].default_value=.12;N['v93_patina_spots'].inputs['To Max'].default_value=.05

NEAR=dict(touch=1,v0=.92,v1=1.06,jw=.012,big=.075,tilt=.028,colA=(.95,.55,.13,1),colB=(1,.62,.18,1),jd=.6,ao=.97,gr=.018,jb=.02,j0=.006,j1=.026)
def sm(t):return t*t*(3-2*t)
def fl(x):return 6+7.5*min(1,max(0,(-15.8-x)/7.6))
AIR,WALK=7.5,13.5          # שניות: מעוף מעל עזרת הנשים, ואחריו הליכה
X=np.linspace(-2,-30,2801);EYE=np.array([sum(fl(x+d*.12) for d in range(-7,8))/15 for x in X])+3.2
ARC=np.concatenate([[0],np.cumsum(np.hypot(np.diff(X),np.diff([fl(x) for x in X])))]);LEN=ARC[-1]
END=2.0;V=LEN/(WALK-END/2)   # קצב הליכה קבוע באמות לשנייה, ועצירה רכה בסוף
def path(sec):
    if sec<AIR:              # עקומה חלקה שמסתיימת בדיוק בקצב ההליכה
        u=sec/AIR;h=(2*u**3-3*u**2+1,u**3-2*u**2+u,-2*u**3+3*u**2,u**3-u**2)
        P0,P1,V0,V1=np.array([100,8,36.]),np.array([-2,45,9.2]),np.array([-5,1,0.])*AIR,np.array([-V,0,0])*AIR
        return tuple(h[0]*P0+h[1]*V0+h[2]*P1+h[3]*V1)
    q=sec-AIR;l=V*q if q<=WALK-END else LEN-V*(WALK-q)**2/(2*END)
    x=float(np.interp(l,ARC,X));w=min(1,q/1.5)*min(1,(WALK-q)/1.5)   # תנועת גוף עדינה של הולך: כסנטימטר וחצי
    return x,45+.02*w*math.sin(math.pi*1.8*q),float(np.interp(-x,-X,EYE))+.03*w*math.sin(2*math.pi*1.8*q)
def setcam(cam,t):
    # מצלמה מאוזנת עם הזזת עדשה, כדי שקירות ישרים ייראו ישרים. המבט אל השער, ובסוף ישר מערבה
    sec=t*(AIR+WALK);x,y,z=path(sec);k=sm(min(1,sec/AIR));cam.location=(x,y,z)
    d=Vector((-28-x,(45-y),0)) if sec<AIR else Vector((-1,0,0));cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    f=math.radians(44+34*k);cam.data.angle=f;zt=27+(16.2-27)*k
    end=.165+.03*sm(max(0,min(1,(sec-AIR)/WALK)));cam.data.shift_y=(zt-z)/d.length/(2*math.tan(f/2)) if sec<AIR else end
def phone(a):
    # גימור כמו בצילום טלפון: הרמת צללים, ניגוד עדין, צבע חי מעט וחידוד דק
    a=lut()[a];im=Image.fromarray(a);from PIL import ImageFilter
    f=np.asarray(im).astype(np.float32)/255;f=f+.10*(f-.5)*4*f*(1-f)*1.6
    g=f.mean(2,keepdims=True);sat=f.max(2,keepdims=True)-f.min(2,keepdims=True);f=g+(f-g)*(1.10+.12*(1-sat))
    # סנוור עדין סביב הזהב הבוהק בלבד. אין טשטוש: התמונה עצמה נשארת חדה
    hot=(np.clip((f[...,0]-.90)/.10,0,1)*(np.clip((f[...,0]-f[...,2]-.10)/.15,0,1)))[...,None]*f;h=Image.fromarray((hot.clip(0,1)*255).astype('uint8'));W,H=h.size;h=h.resize((max(1,W//8),max(1,H//8)));g=sum(np.asarray(h.filter(ImageFilter.GaussianBlur(W/8*r)).resize((W,H),3)).astype(np.float32)/255*k for r,k in((.004,.10),(.02,.10)));f=1-(1-f.clip(0,1))*(1-g)
    return Image.fromarray((f.clip(0,1)*255+.5).astype('uint8')).filter(ImageFilter.UnsharpMask(1.2,60,2))
def lut():   # העין מסתגלת לצל: הרמה עדינה של הכהים בלבד
    x=np.arange(256)/255;y=x+1.3*x*(1-x)**5;return (np.clip(y,0,1)*255).round().astype('uint8')

SHOTS={  # עומדות: מיקום, יעד אופקי, זווית עדשה, הזזת עדשה
 'bayit':((190,-185,58),(-112,34),40,.04),'shaar':((8,37,9.2),(-28,46),74,.2),'maalot':((-5,37,9.2),(-28,46),56,.02),'pnim':((-23.4,45,16.7),(-125,45),66,.27)}
def shot(cam,k):
    a,t,f,sh=SHOTS[k];cam.location=a;cam.rotation_euler=Vector((t[0]-a[0],t[1]-a[1],0)).to_track_quat('-Z','Y').to_euler();cam.data.angle=math.radians(f);cam.data.shift_y=sh
FRAMES=504
def frame(sc,cam,i,out,w,h,s):
    t=i/(FRAMES-1);setcam(cam,t);smoke_time(i/24);sc.cycles.seed=7+i
    p=f'{out}/{i:04d}.png';render(sc,p,w,h,s)
    phone(np.asarray(Image.open(p).convert('RGB'))).save(f'{out}/{i:04d}.jpg',quality=97,subsampling=0);os.remove(p)
def strip(sc,cam,name,i,n,w,h,s,out):
    # תמונה עומדת בפסים אופקיים, עם חפיפה של 32 שורות לתפירה
    shot(cam,name);smoke_time(5);p=f'{out}/{name}_{i:02d}.png';render(sc,p,w,h,s,(0,1,max(0,i/n-32/h),min(1,(i+1)/n+32/h)))
    Image.open(p).convert('RGB').save(p[:-3]+'jpg',quality=98,subsampling=0);os.remove(p)
if __name__=='__main__':
    w,h,s,step,shard,shards=map(int,sys.argv[1:7]);out=sys.argv[7];os.makedirs(out,exist_ok=True)
    todo=list(range(0,FRAMES,step))[shard::shards]
    stills=os.environ.get('STILLS','').split()
    sc,cam=load();apply2(NEAR);close_up();sc.cycles.use_adaptive_sampling=False;sc.render.use_persistent_data=True
    if stills:
        n=shards//len(stills);t0=time.time();strip(sc,cam,stills[shard//n],shard%n,n,w,h,s,out);print('FRAME',shard,round(time.time()-t0),flush=True);todo=[]
    for i in todo:
        if os.path.exists(f'{out}/{i:04d}.jpg'):continue
        t0=time.time();frame(sc,cam,i,out,w,h,s);print('FRAME',i,round(time.time()-t0),flush=True)
