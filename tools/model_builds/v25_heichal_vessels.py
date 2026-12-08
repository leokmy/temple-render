# v25 – כלי ההיכל: שולחן ולחם הפנים (T-160), מנורה (T-161), מזבח הזהב (T-162). יחידה = אמה, טפח = 1/6.
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
SRC='/home/claude/temple-render/work/model.blend'; DST=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
T=1/6.0; FL=22.0
GOLD=bpy.data.materials['gold']
def mat(name,col,rough,emit=None):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    return m
BREAD=mat('lechem_hapanim',(0.20,0.09,0.03),0.85); LEVONA=mat('levona_white',(0.88,0.85,0.74),0.85)
STONE=bpy.data.objects['menorah__m_ffffff_0.00_0.70_tex'].data.materials[0]
# --- archive (לא מוחקים) ---
arch=bpy.data.collections.new('archive_v24_heichal_vessels'); bpy.context.scene.collection.children.link(arch)
arch.hide_render=True; arch.hide_viewport=True
for nm in ['menorah__m_e0a82a_0.90_0.24_','menorah__m_ffffff_0.00_0.70_tex','shulchan__m_e0a82a_0.90_0.24_','shulchan__m_d39a52_0.00_0.90_','mzahav__m_e0a82a_0.90_0.24_','part__m_ffc04a_0.00_0.00_']:
    o=bpy.data.objects[nm]
    for c in list(o.users_collection): c.objects.unlink(o)
    arch.objects.link(o); o.name='archv24_'+nm; o.hide_render=True
col=bpy.data.collections.new('heichal_vessels_v25'); bpy.context.scene.collection.children.link(col)
# --- geometry helpers ---
class M:
    def __init__(s): s.bm=bmesh.new()
    def box(s,c,d,mi=0):
        r=bmesh.ops.create_cube(s.bm,size=1.0); vs=r['verts']
        bmesh.ops.scale(s.bm,vec=Vector(d),verts=vs); bmesh.ops.translate(s.bm,vec=Vector(c),verts=vs)
        for f in {f for v in vs for f in v.link_faces}: f.material_index=mi
    def lathe(s,prof,c,seg=20,axis='z',mi=0):
        # prof: [(r,h)], revolved about axis through c
        rings=[]
        for r,h in prof:
            ring=[]
            for i in range(seg):
                a=2*math.pi*i/seg; ca,sa=math.cos(a)*r,math.sin(a)*r
                p={'z':(ca,sa,h),'x':(h,ca,sa),'y':(ca,h,sa)}[axis]
                ring.append(s.bm.verts.new(Vector(c)+Vector(p)))
            rings.append(ring)
        for A,B in zip(rings,rings[1:]):
            for i in range(seg):
                f=s.bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i])); f.material_index=mi
        for ring,rev in ((rings[0],True),(rings[-1],False)):
            if prof[[0,-1][not rev]][0]>1e-4:
                f=s.bm.faces.new(ring[::-1] if rev else ring); f.material_index=mi
    def tube(s,pts,rad,seg=10,mi=0):
        pts=[Vector(p) for p in pts]; rings=[]
        for i,p in enumerate(pts):
            d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            u=d.cross(Vector((1,0,0))) if abs(d.x)<0.9 else d.cross(Vector((0,1,0))); u.normalize(); w=d.cross(u)
            rings.append([s.bm.verts.new(p+rad*(math.cos(2*math.pi*k/seg)*u+math.sin(2*math.pi*k/seg)*w)) for k in range(seg)])
        for A,B in zip(rings,rings[1:]):
            for k in range(seg): s.bm.faces.new((A[k],A[(k+1)%seg],B[(k+1)%seg],B[k])).material_index=mi
        for ring,rev in ((rings[0],True),(rings[-1],False)): s.bm.faces.new(ring[::-1] if rev else ring).material_index=mi
    def prism(s,poly_yz,x0,x1,mi=0):
        a=[s.bm.verts.new((x0,y,z)) for y,z in poly_yz]; b=[s.bm.verts.new((x1,y,z)) for y,z in poly_yz]; n=len(a)
        s.bm.faces.new(a[::-1]).material_index=mi; s.bm.faces.new(b).material_index=mi
        for i in range(n): s.bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])).material_index=mi
    def obj(s,name,mats,props=None):
        me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces); s.bm.to_mesh(me); s.bm.free()
        for m in mats: me.materials.append(m)
        for p in me.polygons: p.use_smooth=True
        o=bpy.data.objects.new(name,me); col.objects.link(o)
        for k,v in (props or {}).items(): o[k]=v
        return o
# ================= T-160 שולחן =================
X0,Y0=-161.0,52.5; L,W,H=10*T,5*T,7.5*T   # ר' יהודה (מנחות צו.) = רמב"ם תמידין ומוספין ה,ט: 10x5 טפחים; גובה אמה וחצי באמה של 5 טפחים = 7.5 טפחים
m=M()
m.box((X0,Y0,FL+H-0.15*T),(L,W,0.3*T))                       # הלוח
m.box((X0,Y0,FL+H-0.3*T-0.5*T),(L-0.8*T,W-0.8*T,1.0*T))   # מסגרת טפח (שמות כה,כה)
for sx in (-1,1):
    for sy in (-1,1):
        m.box((X0+sx*(L/2-0.25*T),Y0+sy*(W/2-0.25*T),FL+(H-0.3*T)/2),(0.4*T,0.4*T,H-0.3*T))
for sx in (-1,1): m.box((X0+sx*(L/2-0.05*T),Y0,FL+H+0.1*T),(0.1*T,W,0.2*T))   # זר זהב (שמות כה,כד)
for sy in (-1,1): m.box((X0,Y0+sy*(W/2-0.05*T),FL+H+0.1*T),(L,0.1*T,0.2*T))
tab=m.obj('shulchan__m_e0a82a_0.90_0.24_',[GOLD],{'T':'T-160','source':'שמות כה,כג; מנחות צו. (ר\' יהודה) = רמב"ם תמידין ומוספין ה,ט','inspiration':'השראה: מכון המקדש – שולחן לחם הפנים'})
# לחם הפנים: 12 חלות, 2 מערכות של 6 (ויקרא כד,ו). חלה 10x5 טפחים, ארכה לרוחב השולחן וכופל 2.5 טפחים מכל צד למעלה (מנחות יא,ד)
th=0.35*T; wall=2.5*T; kr=0.12*T; pitch=wall+kr
mb=M(); mk=M(); ms=M()
tops=[]
for sx in (-1,1):
    xc=X0+sx*2.5*T; xa,xb=xc-2.45*T,xc+2.45*T
    for j in range(6):
        z=FL+H+j*pitch; yo=W/2
        poly=[(Y0-yo,z),(Y0+yo,z),(Y0+yo,z+wall),(Y0+yo-th,z+wall),(Y0+yo-th,z+th),(Y0-yo+th,z+th),(Y0-yo+th,z+wall),(Y0-yo,z+wall)]
        mb.prism(poly,xa,xb)
        if j<5:   # קנים: 3 על כל חלה חוץ מן העליונה שאין עליה אלא 2 – 14 למערכה, 28 בסך הכל (מנחות יא,ו; צז.)
            n=3 if j<4 else 2
            for k in range(n):
                xk=xc+((k-(n-1)/2)*1.5*T)
                mk.tube([(xk,Y0-yo-0.35*T,z+wall+kr/2),(xk,Y0+yo+0.35*T,z+wall+kr/2)],kr/2,seg=8)
    tops.append((xc,FL+H+5*pitch+th))
    # 2 סניפין לכל מערכה (4 בסך הכל) עומדים בארץ, מפוצלים בראשיהם (מנחות יא,ו)
    for sy in (-1,1):
        ys=Y0+sy*(W/2+0.35*T); ztop=FL+H+5*pitch+wall
        ms.box((xc,ys,(FL+ztop)/2),(0.25*T,0.25*T,ztop-FL))
        for j in range(5):
            zj=FL+H+j*pitch+wall+kr/2
            for dx in (-1,1): ms.box((xc+dx*2.2*T,ys,zj),(0.2*T,0.2*T,0.2*T))
            ms.box((xc,ys,zj-0.1*T),(4.6*T,0.15*T,0.12*T))
        for dx in (-1,1): ms.box((xc+dx*0.25*T,ys,ztop+0.25*T),(0.12*T,0.12*T,0.5*T))   # מפוצל בראשו
bread=mb.obj('lechem_hapanim',[BREAD],{'T':'T-160','source':'ויקרא כד,ה-ו; מנחות יא,ד (ר\' יהודה: 10x5 טפחים); רמב"ם תמידין ומוספין ה,ט'})
mk.obj('lechem_kanim',[GOLD],{'source':'מנחות יא,ו; צז. – 28 קנים'})
ms.obj('lechem_snifin',[GOLD],{'source':'מנחות יא,ו – ארבעה סניפין'})
mz=M(); ml=M()
for xc,z in tops:   # שני בזיכי לבונה על גבי המערכות (מנחות יא,ה; רמב"ם תמידין ה,ב)
    mz.lathe([(0,0),(0.55*T,0.02),(0.6*T,0.5*T),(0.52*T,0.5*T),(0.45*T,0.08),(0,0.08)],(xc,Y0,z),seg=24)
    ml.lathe([(0,0),(0.5*T,0),(0.42*T,0.25*T),(0.2*T,0.42*T),(0,0.45*T)],(xc,Y0,z+0.06),seg=16)
mz.obj('bazichin',[GOLD],{'source':'ויקרא כד,ז; מנחות יא,ה'}); ml.obj('levona',[LEVONA])
# ================= T-161 מנורה =================
MX,MY=-161.0,37.5
mm=M(); C=Vector((MX,MY,FL))
def cup(c):   # גביע משוקד: רחב למעלה
    mm.lathe([(0.12*T,0),(0.22*T,0.15*T),(0.45*T,0.5*T),(0.38*T,0.5*T),(0.12*T,0.18*T)],c,seg=16)
def knob(c):  # כפתור
    mm.lathe([(0,0),(0.25*T,0.04*T),(0.42*T,0.18*T),(0.42*T,0.3*T),(0.25*T,0.44*T),(0,0.48*T)],c,seg=16)
def flower(c,h=0.5*T): # פרח
    mm.lathe([(0.12*T,0),(0.2*T,h*0.4),(0.5*T,h),(0.42*T,h),(0.15*T,h*0.5)],c,seg=16)
def V(y,z): return C+Vector((0,y,z))
# רגלים ופרח – 3 טפחים
for k in range(3):
    a=2*math.pi*k/3+math.pi/2; d=Vector((math.cos(a),math.sin(a),0))
    mm.tube([C+d*1.6*T+Vector((0,0,0.1*T)),C+d*1.3*T+Vector((0,0,0.9*T)),C+d*0.7*T+Vector((0,0,1.7*T)),C+d*0.15*T+Vector((0,0,2.3*T))],0.18*T)
    mm.lathe([(0,0),(0.3*T,0),(0.3*T,0.12*T),(0,0.2*T)],C+d*1.6*T,seg=12)
flower(V(0,2.4*T),0.6*T)
mm.tube([V(0,2.2*T),V(0,18*T-0.5*T)],0.16*T,seg=14)   # קנה אמצעי
cup(V(0,5*T)); knob(V(0,5.45*T)); flower(V(0,5.6*T),0.4*T)         # טפח: גביע כפתור ופרח
for h in (8,10,12): knob(V(0,(h+0.25)*T))                            # 3 כפתורים שמהם יוצאים הקנים
for i in range(3): cup(V(0,(15+0.5*i)*T))
knob(V(0,16.55*T)); flower(V(0,17.5*T))                              # 3 גביעים, כפתור ופרח (טפחים 15-18)
ZC=14.5
for (h,hr) in ((8.5,4.5),(10.5,3.0),(12.5,1.5)):   # קנים עגולים (החלטת מיכאל; הרמב"ם בציורו – קנים ישרים)
    vr=ZC-h
    for s in (-1,1):
        pts=[V(s*hr*T*(1-math.cos(math.pi/2*i/16)),(ZC-vr*math.cos(math.pi/2*i/16+math.pi/2*0)*0)*T) for i in range(0)]
        pts=[]
        for i in range(17):
            a=math.pi/2*i/16
            pts.append(V(s*hr*T*math.sin(a),(h+vr*(1-math.cos(a)))*T))
        pts.append(V(s*hr*T,17.5*T))
        mm.tube(pts,0.14*T,seg=10)
        for i in range(3): cup(V(s*hr*T,(15+0.5*i)*T))
        knob(V(s*hr*T,16.55*T)); flower(V(s*hr*T,17.5*T))
men=mm.obj('menorah__m_e0a82a_0.90_0.24_',[GOLD],{'T':'T-161','source':'שמות כה,לא-מ; מנחות כח: (18 טפחים); רמב"ם בית הבחירה ג,א-י','inspiration':'השראה: מכון המקדש – המנורה; קנים עגולים – החלטת מיכאל'})
# נרות: על ראשי הקנים, פניהם כלפי נר האמצעי; האמצעי פונה למערב (רמב"ם בית הבחירה ג,ח)
mlp=M(); mfl=M(); FLAME=bpy.data.objects['archv24_part__m_ffc04a_0.00_0.00_'].data.materials[0]
for yo in (-4.5,-3,-1.5,0,1.5,3,4.5):
    base=V(yo*T,18*T); d=Vector((-1,0,0)) if yo==0 else Vector((0,-math.copysign(1,yo),0))
    mlp.lathe([(0,0),(0.3*T,0.02*T),(0.38*T,0.22*T),(0.25*T,0.38*T),(0,0.4*T)],base,seg=14)
    tip=base+d*0.5*T+Vector((0,0,0.3*T)); mlp.tube([base+d*0.2*T+Vector((0,0,0.2*T)),tip],0.08*T,seg=8)
    mfl.lathe([(0,0),(0.07*T,0.06*T),(0.08*T,0.15*T),(0.04*T,0.3*T),(0,0.45*T)],tip+Vector((0,0,0.03*T)),seg=10)
mlp.obj('menorah_lamps',[GOLD]); mfl.obj('menorah_flames',[FLAME])
# אבן ובה שלש מעלות לפני המנורה (מנחות כט.; רמב"ם בית הבחירה ג,יא) – גובה המעלות: אין מידה במקור, החלטת עיצוב 2 טפחים כל מעלה
st=M()
for i in range(3):
    dep=0.4*(3-i); st.box((MX+0.35+dep/2, MY, FL+(i+1)*T), (dep, 1.2, (i+1)*2*T))
stones=st.obj('menorah_even_maalot',[STONE],{'source':'מנחות כט.; רמב"ם בית הבחירה ג,יא','note':'גובה מעלה 2 טפחים – החלטת עיצוב'})
# ================= T-162 מזבח הזהב =================
AX,AY=-157.0,45.0; ma=M()
ma.box((AX,AY,FL+(2-T)/2),(1,1,2-T))                         # גוף אמה על אמה
for sx in (-1,1):
    for sy in (-1,1): ma.box((AX+sx*(0.5-T/2),AY+sy*(0.5-T/2),FL+2-T/2),(T,T,T))   # 4 קרנות טפח
for sx in (-1,1): ma.box((AX+sx*(0.5-0.05*T),AY,FL+2-T+0.3*T),(0.1*T,1-2*T,0.6*T))     # זר זהב סביב (שמות ל,ג)
for sy in (-1,1): ma.box((AX,AY+sy*(0.5-0.05*T),FL+2-T+0.3*T),(1-2*T,0.1*T,0.6*T))
for z in (0.25,1.6): # פסי עיטור
    ma.box((AX,AY,FL+z),(1.012,1.012,0.12*T))
alt=ma.obj('mzahav__m_e0a82a_0.90_0.24_',[GOLD],{'T':'T-162','source':'שמות ל,א-ג; יומא לג: ; רמב"ם בית הבחירה ג,יז','inspiration':'השראה: מכון המקדש – מזבח הקטורת'})
# ================= T-163 כיור: 12 דדים (יומא לז. – בן קטין) ומוכני =================
KX,KY=-100.0,11.0; BR=bpy.data.materials['bronze']; mkk=M()
for i in range(12):
    a=2*math.pi*i/12; d=Vector((math.cos(a),math.sin(a),0))
    p0=Vector((KX,KY,18.6))+d*2.05; p1=p0+d*0.38+Vector((0,0,-0.12)); p2=p1+d*0.08+Vector((0,0,-0.18))
    mkk.tube([p0,p1,p2],0.06,seg=10)
    mkk.lathe([(0.0,0),(0.09,0.02),(0.09,0.1),(0,0.12)],p1+Vector((0,0,0.02)),seg=10)   # ברז
mkk.obj('kiyor_dadim_12',[BR],{'T':'T-163','source':'יומא לז. (בן קטין עשה שנים עשר דד לכיור); רמב"ם ביאת מקדש ה,יד','inspiration':'השראה: מכון המקדש – הכיור'})
WOOD=bpy.data.materials.get('milat_wood'); mw=M(); my0=KY-3.4
for dx in (-1.2,1.2): mw.box((KX+dx,my0,16+1.6),(0.3,0.3,3.2))
mw.tube([(KX-1.45,my0,18.9),(KX+1.45,my0,18.9)],0.12,seg=12)
mw.lathe([(0,-0.12),(0.75,-0.12),(0.75,0.12),(0,0.12)],(KX+1.55,my0,18.9),seg=24,axis='x')
mw.tube([(KX,my0,18.9),(KX,my0+1.2,19.6),(KX,KY-2.2,20.1)],0.03,seg=6)
mw.obj('kiyor_mukheni',[WOOD],{'T':'T-163','source':'יומא לז. (בן קטין עשה מוכני לכיור); תמיד א,ד; ג,ח','note':'צורת המוכני (כננת עץ) – החלטת עיצוב; אין מידה במקור'})
# אור המנורה
Lm=bpy.data.objects['L_menorah']; Lm.location=(MX+0.3,MY,FL+3.3); Lm.data.energy=1500; Lm.data.shadow_soft_size=0.3
bpy.ops.wm.save_as_mainfile(filepath=DST,compress=False)
print('BUILT',DST)
