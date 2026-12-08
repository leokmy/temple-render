# v31 – T-188: חלת לחם הפנים בקיפול מקושת + תיקון שפת הבזיכין שחדרה לחלה. מבוסס על v30 (work/model.blend).
# מנחות יא,ד: "החלות... ארכן עשרה ורחבן חמשה וקרנותיהן שבע אצבעות".
# מנחות יא,ה (ר' מאיר) = רמב"ם תמידין ומוספין ה: "נותן ארכן כנגד רחבו של שלחן... וכופל טפחיים מכאן וטפחיים מכאן".
# המצב ב-v26–v30: חתך U בעל דפנות ישרות – באורך פרוש של כ-9.5 טפחים בלבד, וזוויות חדות.
# ב-v31: אורך פרוש (לאורך אמצע הבצק) = 10 טפחים בדיוק; רוחב על השולחן = 6 טפחים; הקיפול מקושת (פינה מעוגלת וקרן
# שנוטה פנימה), ורום הקרנות = 7 אצבעות בדיוק. 2 טפחי הקיפול שאינם נכנסים ב-7 אצבעות של גובה – מתקשתים פנימה.
# בזיכין: ב-v26 השפה (0.9 טפח) והקערה חדרו כ-0.55 טפח לתוך החלה התחתונה. עכשיו הקערה מחוץ לשולחן והשפה מונחת על הזר,
# צמודה לחלה ואינה חודרת בה (רמב"ם שם – הבזיכין בצד כל מערכה, על השולחן). לא מוחקים: העצמים הקודמים עוברים לארכיון.
import bpy, bmesh, math, sys
from mathutils import Vector
SRC='/home/claude/temple-render/work/model.blend'; DST=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
T=1/6.0; FL=22.0; X0,Y0=-161.0,52.5; L,W,H=12*T,6*T,9*T
GOLD=bpy.data.materials['gold']; BREAD=bpy.data.materials['lechem_hapanim']
col=bpy.data.collections['heichal_vessels_v25']
arch=bpy.data.collections.new('archive_v30_lechem'); bpy.context.scene.collection.children.link(arch)
arch.hide_render=True; arch.hide_viewport=True
for nm in ('lechem_hapanim','bazichin','levona'):
    o=bpy.data.objects[nm]
    for c in list(o.users_collection): c.objects.unlink(o)
    arch.objects.link(o); o.name='archv30_'+nm; o.hide_render=True

th=0.3*T; ROM=7/4*T; kr=0.12*T; pitch=ROM+kr; DEV=10*T; rc=0.3*T
def centerline(R,phi,n1=8,n2=18):
    """חצי ימני של קו האמצע: משטח (y=0) ← פינה מעוגלת rc ← קשת R בזווית phi פנימה. מחזיר נקודות (y,z) ונורמלים."""
    yo=W/2-th/2; z0=th/2; pts=[(0.0,z0)]
    cy,cz=yo-rc,z0+rc
    for i in range(n1+1):
        a=-math.pi/2+math.pi/2*i/n1; pts.append((cy+rc*math.cos(a),cz+rc*math.sin(a)))
    cy2,cz2=yo-R,z0+rc
    for i in range(1,n2+1):
        a=phi*i/n2; pts.append((cy2+R*math.cos(a),cz2+R*math.sin(a)))
    return pts
def measure(R,phi):
    p=centerline(R,phi); half=sum(math.dist(a,b) for a,b in zip(p,p[1:]))
    poly=offset(p); zt=max(z for y,z in poly); return 2*half,zt
def offset(p):
    out=[]
    for i,(y,z) in enumerate(p):
        a=p[max(i-1,0)]; b=p[min(i+1,len(p)-1)]; ty,tz=b[0]-a[0],b[1]-a[1]; l=math.hypot(ty,tz); ny,nz=-tz/l,ty/l
        out.append((y+ny*th/2,z+nz*th/2,y-ny*th/2,z-nz*th/2))
    return [(q[0],q[1]) for q in out]+[(q[2],q[3]) for q in out]
# פתרון: אורך פרוש = 10 טפחים, רום = 7 אצבעות
best=None
for i in range(1,160):
    R=0.2*T+i*0.05*T
    for j in range(1,150):
        phi=j*0.02
        dv,zt=measure(R,phi); e=abs(dv-DEV)/T+abs(zt-ROM)/T
        if best is None or e<best[0]: best=(e,R,phi)
e,R,phi=best
lo,hi=(R*0.97,phi*0.97),(R*1.03,phi*1.03)
for _ in range(3):   # עידון
    bb_=None
    for i in range(41):
        for j in range(41):
            r=lo[0]+(hi[0]-lo[0])*i/40; f=lo[1]+(hi[1]-lo[1])*j/40; dv,zt=measure(r,f); ee=abs(dv-DEV)/T+abs(zt-ROM)/T
            if bb_ is None or ee<bb_[0]: bb_=(ee,r,f)
    e,R,phi=bb_; lo,hi=(R-(hi[0]-lo[0])/8,phi-(hi[1]-lo[1])/8),(R+(hi[0]-lo[0])/8,phi+(hi[1]-lo[1])/8)
dv,zt=measure(R,phi); print('SOLVED R=%.3fT phi=%.1fdeg dev=%.4fT rom=%.4fT (want 10, 1.75)'%(R/T,math.degrees(phi),dv/T,zt/T))
half=centerline(R,phi); full=[(-y,z) for y,z in reversed(half[1:])]+half
# קו אמצע מלא, ממורכז; עובי
prof=[]
for i,(y,z) in enumerate(full):
    a=full[max(i-1,0)]; b=full[min(i+1,len(full)-1)]; ty,tz=b[0]-a[0],b[1]-a[1]; l=math.hypot(ty,tz); ny,nz=-tz/l,ty/l
    prof.append(((y-ny*th/2,z-nz*th/2),(y+ny*th/2,z+nz*th/2)))   # (חיצוני/תחתון, פנימי/עליון)
# תיקון קטן: ודא שהחלה לא יוצאת מרחב השולחן (6 טפחים)
ymax=max(max(abs(o[0]),abs(i_[0])) for o,i_ in prof); sy_=(W/2)/ymax
zmin=min(min(o[1],i_[1]) for o,i_ in prof); zmax=max(max(o[1],i_[1]) for o,i_ in prof); sz_=ROM/(zmax-zmin)
prof=[((o[0]*sy_,(o[1]-zmin)*sz_),(i_[0]*sy_,(i_[1]-zmin)*sz_)) for o,i_ in prof]
bm=bmesh.new(); n=len(prof)
for sx in (-1,1):
    xc=X0+sx*3.5*T; xa,xb=xc-2.45*T,xc+2.45*T
    for j in range(6):
        z=FL+H+j*pitch; V={}
        for k,x in enumerate((xa,xb)):
            for i,(o,i_) in enumerate(prof):
                V[k,i,0]=bm.verts.new((x,Y0+o[0],z+o[1])); V[k,i,1]=bm.verts.new((x,Y0+i_[0],z+i_[1]))
        for i in range(n-1):
            bm.faces.new((V[0,i,0],V[0,i+1,0],V[1,i+1,0],V[1,i,0]))   # חוץ/תחתית
            bm.faces.new((V[0,i,1],V[1,i,1],V[1,i+1,1],V[0,i+1,1]))   # פנים
            bm.faces.new((V[0,i,0],V[0,i,1],V[0,i+1,1],V[0,i+1,0]))   # דופן קדמית
            bm.faces.new((V[1,i,0],V[1,i+1,0],V[1,i+1,1],V[1,i,1]))   # דופן אחורית
        for i in (0,n-1): bm.faces.new((V[0,i,0],V[1,i,0],V[1,i,1],V[0,i,1]))   # קצות הקרנות
dvf=sum(math.dist(((a[0][0]+a[1][0])/2,(a[0][1]+a[1][1])/2),((b[0][0]+b[1][0])/2,(b[0][1]+b[1][1])/2)) for a,b in zip(prof,prof[1:]))
print('FINAL developed %.4fT width %.4fT rom %.4fT inward lean of horn tip %.3fT'%(dvf/T,2*max(abs(q[0][0]) for q in prof)/T,ROM/T,(W/2-abs(prof[0][0][0]))/T))
me=bpy.data.meshes.new('lechem_hapanim'); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
me.materials.append(BREAD)
for p in me.polygons: p.use_smooth=True
o=bpy.data.objects.new('lechem_hapanim',me); col.objects.link(o)
o['T']='T-188'; o['version']='v31'; o['verts_per_loaf']=4*n; o['profile_n']=n
o['source']='מנחות יא,ד "ארכן עשרה ורחבן חמשה וקרנותיהן שבע אצבעות"; מנחות יא,ה (ר\' מאיר) = רמב"ם תמידין ומוספין ה: ארכה כנגד רחבו של שולחן, כופל טפחיים מכאן וטפחיים מכאן'
o['fix']='v31: אורך פרוש 10 טפחים (ב-v26–v30 כ-9.5), קיפול מקושת – פינה מעוגלת וקרן נוטה פנימה, רום 7 אצבעות'
o['inspiration']='השראה: מכון המקדש – לחם הפנים (צורת "תיבה פרוצה"); הכרעה: לשון המשנה והרמב"ם'
o['other_view']="ר' יהודה (מנחות יא,ה): כופל 2.5 טפחים מכל צד, על שולחן 10×5"
# --- בזיכין, v31: קערה מחוץ לשולחן, שפה על הזר, צמודה לחלה בלי לחדור ---
class Mb:
    def __init__(s): s.bm=bmesh.new()
    def lathe(s,prof,c,seg=24):
        rings=[[s.bm.verts.new(Vector(c)+Vector((math.cos(2*math.pi*i/seg)*r,math.sin(2*math.pi*i/seg)*r,h))) for i in range(seg)] for r,h in prof]
        for A,B in zip(rings,rings[1:]):
            for i in range(seg): s.bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i]))
        if prof[0][0]>1e-4: s.bm.faces.new(rings[0][::-1])
        if prof[-1][0]>1e-4: s.bm.faces.new(rings[-1])
    def box(s,c,d):
        r=bmesh.ops.create_cube(s.bm,size=1.0); bmesh.ops.scale(s.bm,vec=Vector(d),verts=r['verts']); bmesh.ops.translate(s.bm,vec=Vector(c),verts=r['verts'])
    def obj(s,name,mat,props):
        me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces); s.bm.to_mesh(me); s.bm.free(); me.materials.append(mat)
        for p in me.polygons: p.use_smooth=True
        ob=bpy.data.objects.new(name,me); col.objects.link(ob)
        for k,v in props.items(): ob[k]=v
        return ob
LOAF_EDGE=2.45*T+3.5*T   # 5.95 טפח מן המרכז – קצה המערכה החיצוני
ZER=0.2*T                # זר הזהב: 0.2 טפח מעל פני השולחן
mz=Mb(); ml=Mb()
for sx in (-1,1):
    bx=X0+sx*(L/2+0.68*T); zt=FL+H
    mz.lathe([(0,-0.45*T),(0.5*T,-0.43*T),(0.6*T,0.15*T),(0.52*T,0.15*T),(0.42*T,-0.33*T),(0,-0.33*T)],(bx,Y0,zt),seg=24)
    x_in,x_out=LOAF_EDGE+0.02*T,L/2+0.2*T      # השפה: מן החלה (בלי מגע) עד שפת הקערה
    mz.box((X0+sx*(x_in+x_out)/2,Y0,zt+ZER+0.05*T),(x_out-x_in,0.6*T,0.1*T))
    ml.lathe([(0,0),(0.5*T,0),(0.42*T,0.2*T),(0.2*T,0.36*T),(0,0.4*T)],(bx,Y0,zt-0.05*T),seg=16)
mz.obj('bazichin',GOLD,{'T':'T-188','version':'v31','source':'ויקרא כד,ז; רמב"ם תמידין ומוספין ה – בצד כל מערכה, על השולחן','other_view':'אבא שאול: בין המערכות; חכמים במשנה: על המערכת','fix':'v31: השפה והקערה חדרו לחלה התחתונה ב-v26–v30; עכשיו השפה על הזר והקערה מחוץ לשולחן'})
ml.obj('levona',bpy.data.materials['levona_white'],{'T':'T-188','version':'v31'})
# --- T-099ד: "מלבן לבן על המזבח בשוט האש" ---
# נבדקו כל העצמים מעל ראש המזבח: אין כרטיס/מישור לבן פולט שנראה ברינדור (ממלא-מקום הלהבה part__m_ff8a1e בעוצמה 30
# ובולי v16/v20 נמצאים באוסף archive_T081 שמוסתר מרינדור). הכתם הלבן הבולט ברינדור בדיקה (FIRE_sunset_SE) – תפוח הדשן:
# רמפת הוורונוי שלו עלתה ללבן טהור (1.0) כבר ב-0.12, והדשן נראה כגוש לבן בוהק. מתקנים לאפור-אפר. משטח הסיד הלבן של
# המזבח עצמו נשאר – מידות ג,ד "ומלבינין אותו פעמיים בשנה".
ash=bpy.data.materials['ash_T089']
for nd in ash.node_tree.nodes:
    if nd.type=='VALTORGB' and nd.name=='Color Ramp.001':
        nd.color_ramp.elements[1].color=(0.46,0.44,0.41,1.0); nd.color_ramp.elements[1].position=0.35
    if nd.type=='VALTORGB' and nd.name=='Color Ramp':
        nd.color_ramp.elements[1].color=(0.48,0.46,0.43,1.0)
ash['fix']='v31 T-099ד: רמפת הדשן מלבן טהור לאפור-אפר'
bpy.ops.wm.save_as_mainfile(filepath=DST,compress=False)
print('BUILT',DST)
