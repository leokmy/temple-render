# v26 – תיקון הלכתי לשולחן ולחם הפנים לפי הרמב"ם (תמידין ומוספין ה: 12×6 = ר' מאיר). מבוסס על v25.
# v25 – כלי ההיכל: שולחן ולחם הפנים (T-160), מנורה (T-161), מזבח הזהב (T-162). יחידה = אמה, טפח = 1/6.
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
SRC='/home/claude/temple-render/work/model_v25.blend'; DST=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
T=1/6.0; FL=22.0
GOLD=bpy.data.materials['gold']
def mat(name,col,rough,emit=None):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    return m
BREAD=mat('lechem_hapanim',(0.20,0.09,0.03),0.85); LEVONA=mat('levona_white',(0.88,0.85,0.74),0.85)
# --- archive v25 table (לא מוחקים) ---
arch=bpy.data.collections.new('archive_v25_shulchan'); bpy.context.scene.collection.children.link(arch)
arch.hide_render=True; arch.hide_viewport=True
for nm in ['shulchan__m_e0a82a_0.90_0.24_','lechem_hapanim','lechem_kanim','lechem_snifin','bazichin','levona']:
    o=bpy.data.objects[nm]
    for c in list(o.users_collection): c.objects.unlink(o)
    arch.objects.link(o); o.name='archv25_'+nm; o.hide_render=True
col=bpy.data.collections['heichal_vessels_v25']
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
# ================= T-160 שולחן (v26) =================
# רמב"ם תמידין ומוספין ה: "השלחן ארכו שנים עשר טפח ורחבו ששה טפחים" = ר' מאיר (מנחות יא,ה). דעה אחרת: ר' יהודה 10×5.
X0,Y0=-161.0,52.5; L,W,H=12*T,6*T,9*T   # גובה אמה וחצי = 9 טפחים (שמות כה,כג)
m=M()
m.box((X0,Y0,FL+H-0.15*T),(L,W,0.3*T))
m.box((X0,Y0,FL+H-0.3*T-0.5*T),(L-0.8*T,W-0.8*T,1.0*T))   # מסגרת טפח (שמות כה,כה)
for sx in (-1,1):
    for sy in (-1,1):
        m.box((X0+sx*(L/2-0.25*T),Y0+sy*(W/2-0.25*T),FL+(H-0.3*T)/2),(0.4*T,0.4*T,H-0.3*T))
for sx in (-1,1): m.box((X0+sx*(L/2-0.05*T),Y0,FL+H+0.1*T),(0.1*T,W,0.2*T))   # זר זהב
for sy in (-1,1): m.box((X0,Y0+sy*(W/2-0.05*T),FL+H+0.1*T),(L,0.1*T,0.2*T))
m.obj('shulchan__m_e0a82a_0.90_0.24_',[GOLD],{'T':'T-160','version':'v26','source':'שמות כה,כג; מנחות יא,ה (ר\' מאיר) = רמב"ם תמידין ומוספין ה: 12×6 טפחים; גובה 9 טפחים','other_view':'ר\' יהודה: 10×5','inspiration':'השראה: מכון המקדש – שולחן לחם הפנים; מקור הלכתי: רמב"ם תמידין ומוספין ה'})
# חלה 10×5 טפחים; ארכה כנגד רחבו של שולחן (6) ויוצאת/כפולה 2 טפחים מכאן ו-2 מכאן; רומה 7 אצבעות (רמב"ם שם)
th=0.3*T; rom=7/4*T; kr=0.12*T; pitch=rom+kr
mb=M(); mk=M(); ms=M(); stk=[]
for sx in (-1,1):
    xc=X0+sx*3.5*T; xa,xb=xc-2.45*T,xc+2.45*T     # 5 + 2 (ריווח) + 5 = 12
    for j in range(6):
        z=FL+H+j*pitch; yo=W/2
        poly=[(Y0-yo,z),(Y0+yo,z),(Y0+yo,z+rom),(Y0+yo-th,z+rom),(Y0+yo-th,z+th),(Y0-yo+th,z+th),(Y0-yo+th,z+rom),(Y0-yo,z+rom)]
        mb.prism(poly,xa,xb)
        if j<5:
            n=3 if j<4 else 2
            for k in range(n):
                xk=xc+((k-(n-1)/2)*1.5*T)
                mk.tube([(xk,Y0-yo-0.35*T,z+rom+kr/2),(xk,Y0+yo+0.35*T,z+rom+kr/2)],kr/2,seg=8)
    for sy in (-1,1):
        ys=Y0+sy*(W/2+0.35*T); ztop=FL+H+5*pitch+rom
        ms.box((xc,ys,(FL+ztop)/2),(0.25*T,0.25*T,ztop-FL))
        for j in range(5):
            zj=FL+H+j*pitch+rom+kr/2
            for dx in (-1,1): ms.box((xc+dx*2.2*T,ys,zj),(0.2*T,0.2*T,0.2*T))
            ms.box((xc,ys,zj-0.1*T),(4.6*T,0.15*T,0.12*T))
        for dx in (-1,1): ms.box((xc+dx*0.25*T,ys,ztop+0.25*T),(0.12*T,0.12*T,0.5*T))
mb.obj('lechem_hapanim',[BREAD],{'T':'T-160','version':'v26','source':'ויקרא כד,ה-ו; מנחות יא,ד-ה; רמב"ם תמידין ומוספין ה: 10×5 טפחים, יוצאת 2 טפחים מכל צד, רומה 7 אצבעות'})
mk.obj('lechem_kanim',[GOLD],{'source':'מנחות יא,ו; צז. – 28 קנים'})
ms.obj('lechem_snifin',[GOLD],{'source':'מנחות יא,ו – ארבעה סניפין'})
# בזיכין: בצד כל מערכה, על השולחן – שפה להם כדי שיונחו על השולחן (רמב"ם תמידין ומוספין ה). דעה אחרת: אבא שאול – בריווח שבין המערכות; חכמים במשנה – על המערכת.
mz=M(); ml=M()
for sx in (-1,1):
    bx=X0+sx*(L/2+0.45*T); zt=FL+H
    mz.lathe([(0,-0.45*T),(0.5*T,-0.43*T),(0.6*T,0.15*T),(0.52*T,0.15*T),(0.42*T,-0.33*T),(0,-0.33*T)],(bx,Y0,zt),seg=24)
    mz.box((X0+sx*(L/2-0.15*T),Y0,zt+0.06*T),(0.9*T,0.6*T,0.12*T))    # השפה המונחת על השולחן
    ml.lathe([(0,0),(0.5*T,0),(0.42*T,0.2*T),(0.2*T,0.36*T),(0,0.4*T)],(bx,Y0,zt-0.05*T),seg=16)
mz.obj('bazichin',[GOLD],{'source':'ויקרא כד,ז; רמב"ם תמידין ומוספין ה – בצד כל מערכה, על השולחן','other_view':'אבא שאול: בין המערכות'}); ml.obj('levona',[LEVONA])
bpy.ops.wm.save_as_mainfile(filepath=DST,compress=False)
print('BUILT',DST)
