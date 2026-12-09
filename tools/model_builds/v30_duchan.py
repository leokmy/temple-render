# v30 – T-166: הדוכן ושיר הלויים. מבוסס על v29 (work/model.blend). יחידה = אמה, טפח = 1/6.
# מקורות (מספרים – data/measures.json M103–M108, M111–M113):
#   ערכין ב,ו: "אין פוחתין משנים עשר לוים עומדים על הדוכן" (M104) – 12 לויים משוררים בשורה העליונה (עיקר השירה בפה).
#   ערכין ב,ג: "אין פוחתין משני נבלים" (M106; לשון אומתה בוויקיטקסט – data/sources_map.json).
#   ערכין ב,ה: חצוצרות – לא פחות משתיים; כינורות – לא פחות מתשעה; "והצלצל לבד" (M103, M105, M107; ערכין ב,ה "והצלצל לבד" – אומת מול data/texts, לילה ל).
#   רמב"ם כלי המקדש ג,ג–ה (אומת מול data/texts, לילה ל; בספריא ההלכה "ואין פוחתין משתי חצוצרות ולא מוסיפין על עשרים ומאה" – ג,ד).
#   תמיד ז,ג: "הקיש בן ארזא בצלצל... עמדו שני כהנים על שלחן החלבים ושתי חצוצרות של כסף בידם... באו ועמדו אצל בן ארזא,
#            אחד מימינו ואחד משמאלו" (M112) – לכן שני הכהנים עם החצוצרות עומדים משני צדי מקיש הצלצל, על הדוכן.
#   מנגנים בכלים: מחלוקת ערכין ב,ד (עבדי הכהנים / משפחות מיוחסות / לויים – רבי חנינא בן אנטיגנוס). במודל: דמות לבנה פשוטה
#            כמו הלויים, בלי להכריע מי היו (הערה בכל דמות).
# הלויים: אינם לובשים בגדי כהונה – בגד לבן פשוט (חומר levi_white_simple), בלי מגבעת ובלי אבנט. 3.5 אמות, יחפים, בלי פנים מזוהות
#   (אותו גוף של kohen_A/kohen_B – החלטת מיכאל). הכיוון: פניהם מזרחה, אל עזרת ישראל (הכרעת מודל – המשנה אינה מפרשת).
# כלים (אין במשנה מידות – צורה לפי השראה ממכון המקדש, בלי העתקה; גודל לפי אחיזה):
#   כינור – לירה: תיבה קטנה, שתי זרועות ועול, 7 נימין (ערכין יג,ב, ר' יהודה: "כנור של מקדש של שבעת נימין היה" – אומת, לילה כח).
#   נבל – גדול יותר, תיבת תהודה גדולה, 10 נימין (תהלים לג,ב "בנבל עשור").  צלצל – זוג מצלתיים נחושת.
#   חצוצרות – כסף, ישרות (במדבר י,ב "מקשה תעשה אתם").
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
SRC='/home/claude/temple-render/work/model.blend'; DST=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
T=1/6.0
def mat(name,col,rough,metal=0.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    return m
LEVI=mat('levi_white_simple',(0.78,0.75,0.68),0.88)
WOOD=mat('kinor_wood',(0.30,0.16,0.07),0.55)
STRING=mat('kinor_string',(0.80,0.74,0.58),0.4)
BRONZE=mat('tziltzal_nechoshet',(0.72,0.45,0.22),0.3,1.0)
SILVER=bpy.data.materials.get('silver_klei_sharet') or mat('silver_klei_sharet',(0.86,0.86,0.84),0.22,1.0)
class M:
    def __init__(s): s.bm=bmesh.new()
    def box(s,c,d,mi=0,rot=None):
        r=bmesh.ops.create_cube(s.bm,size=1.0); vs=r['verts']
        bmesh.ops.scale(s.bm,vec=Vector(d),verts=vs)
        if rot: bmesh.ops.rotate(s.bm,cent=Vector((0,0,0)),matrix=rot,verts=vs)
        bmesh.ops.translate(s.bm,vec=Vector(c),verts=vs)
        for f in {f for v in vs for f in v.link_faces}: f.material_index=mi
    def bar(s,a,b,w,mi=0):   # קורה בין שתי נקודות
        a,b=Vector(a),Vector(b); d=b-a
        rot=d.to_track_quat('Z','Y').to_matrix().to_4x4()
        s.box((a+b)/2,(w,w,d.length),mi,rot)
    def lathe(s,prof,c,seg=24,mi=0,axis=None):
        R=axis.to_track_quat('Z','Y').to_matrix() if axis else Matrix.Identity(3)
        rings=[[s.bm.verts.new(Vector(c)+R@Vector((math.cos(2*math.pi*i/seg)*r,math.sin(2*math.pi*i/seg)*r,h))) for i in range(seg)] for r,h in prof]
        for A,B in zip(rings,rings[1:]):
            for i in range(seg): s.bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i])).material_index=mi
        if prof[0][0]>1e-4: s.bm.faces.new(rings[0][::-1]).material_index=mi
        if prof[-1][0]>1e-4: s.bm.faces.new(rings[-1]).material_index=mi
    def obj(s,name,mats,coll,props):
        me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces); s.bm.to_mesh(me); s.bm.free()
        for m in mats: me.materials.append(m)
        o=bpy.data.objects.new(name,me); coll.objects.link(o)
        for k,v in props.items(): o[k]=v
        return o
protos=bpy.data.collections['kohen_protos']
KA,KB=bpy.data.collections['kohen_A'],bpy.data.collections['kohen_B']
NOTE_LEVI='לוי – בגד לבן פשוט (לויים אינם לובשים בגדי כהונה); בלי מגבעת ובלי אבנט; 3.5 אמות, יחף, בלי פנים מזוהות'
def levi_proto(name,src):
    """גוף הכהן (A – ידיים לצדדים, B – ידיים לפנים) בלי העצים, המגבעת והאבנט; הבגד – חומר לבן פשוט (עותק רשת)."""
    c=bpy.data.collections.new(name); protos.children.link(c)
    for o in src.objects:
        if o.name.startswith(('log','avnet','migbaat')): continue
        if o.name.startswith(('body_','ketonet_')):
            n=o.copy(); n.data=o.data.copy(); n.name=o.name.split('_kohen')[0]+'_'+name
            for i,m in enumerate(n.data.materials):
                if m and m.name=='kohen_linen': n.data.materials[i]=LEVI
            n['note']=NOTE_LEVI; c.objects.link(n)
        else: c.objects.link(o)
    return c
def kohen_proto(name):
    c=bpy.data.collections.new(name); protos.children.link(c)
    for o in KB.objects:
        if not o.name.startswith('log'): c.objects.link(o)
    return c
HY,HZ=-0.66,2.40
# --- אבות-טיפוס ---
cShar=levi_proto('levi_shar',KA)          # 12 משוררים – ידיים לצדדים
cKin=levi_proto('levi_kinor',KB)
m=M(); y0=HY-0.08
m.box((0,y0,HZ-0.05),(0.42,0.12,0.22))                                 # תיבת התהודה
m.bar((-0.19,y0,HZ+0.04),(-0.27,y0,HZ+0.75),0.05); m.bar((0.19,y0,HZ+0.04),(0.27,y0,HZ+0.75),0.05)   # זרועות
m.bar((-0.32,y0,HZ+0.72),(0.32,y0,HZ+0.72),0.05)                       # העול
for i in range(7):
    x=-0.15+i*0.05; m.bar((x,y0-0.07,HZ+0.06),(x*1.1,y0-0.03,HZ+0.70),0.008,mi=1)
m.obj('t166_kinor',[WOOD,STRING],cKin,{'T':'T-166','version':'v30','instrument':'kinor','source':'ערכין ב,ה (לא פחות מתשעה); רמב"ם כלי המקדש ג; 7 נימין – ערכין יג,ב, ר\' יהודה (אומת)','inspiration':'השראה: מכון המקדש – כלי הנגינה (צורה בלבד)'})
cNev=levi_proto('levi_nevel',KB)
m=M(); y0=HY-0.12
m.box((0,y0,HZ-0.35),(0.55,0.28,0.65))                                 # תיבת תהודה גדולה
m.bar((-0.24,y0,HZ-0.05),(-0.34,y0,HZ+1.05),0.07); m.bar((0.24,y0,HZ-0.05),(0.30,y0,HZ+1.05),0.07)
m.bar((-0.40,y0,HZ+1.02),(0.36,y0,HZ+1.10),0.07)
for i in range(10):
    x=-0.20+i*0.045; m.bar((x,y0-0.15,HZ-0.02),(x*1.15,y0-0.05,HZ+1.0),0.008,mi=1)
m.obj('t166_nevel',[WOOD,STRING],cNev,{'T':'T-166','version':'v30','instrument':'nevel','source':'ערכין ב,ג "אין פוחתין משני נבלים" (אומת); רמב"ם כלי המקדש ג; 10 נימין – תהלים לג,ב','inspiration':'השראה: מכון המקדש – נבל (צורה בלבד)'})
cTz=levi_proto('levi_tziltzal',KB)
m=M()
for sx in (-1,1):
    m.lathe([(0,0),(0.17,0.0),(0.19,0.025),(0.05,0.045),(0,0.06)],(sx*0.05,HY-0.05,HZ+0.05),seg=28,axis=Vector((-sx,0,0)))
m.obj('t166_tziltzal',[BRONZE],cTz,{'T':'T-166','version':'v30','instrument':'tziltzal','source':'ערכין ב,ה "והצלצל לבד"; תמיד ז,ג "הקיש בן ארזא בצלצל"; רמב"ם כלי המקדש ג','inspiration':'השראה: מכון המקדש – מצלתיים (צורה בלבד)'})
cCh=kohen_proto('kohen_chatzotzra')
m=M(); a=Vector((0,-0.36,HZ+0.02)); b=Vector((0,-1.40,HZ+0.50)); ax=(b-a).normalized()
m.lathe([(0.045,0),(0.03,0.04),(0.03,(b-a).length-0.2),(0.07,(b-a).length-0.06),(0.13,(b-a).length),(0.11,(b-a).length)],a,seg=20,axis=ax)
m.obj('t166_chatzotzra_kesef',[SILVER],cCh,{'T':'T-166','version':'v30','instrument':'chatzotzra','source':'במדבר י,ב "שתי חצוצרת כסף מקשה"; ערכין ב,ה; תמיד ז,ג; רמב"ם כלי המקדש ג','note':'אורך החצוצרה אינו מפורש במשנה – כאן כאמה; ישרה'})
for c in (cShar,cKin,cNev,cTz,cCh): c.hide_render=False
# --- הצבה על הדוכן (x -46..-44; מעלה 1 אמה ושלוש מעלות של חצי אמה, z 14.5/15/15.5/16 – מידות ב,ו) ---
coll=bpy.data.collections.new('duchan_leviim_v30'); bpy.context.scene.collection.children.link(coll)
coll['T']='T-166'; coll['source']='מידות ב,ו; ערכין ב,ג–ו; תמיד ז,ג'
def top(c): return max((o.matrix_world@Vector(v)).z for o in c.objects if o.type=='MESH' and not o.get('instrument') for v in o.bound_box)
LS=3.5/top(cShar)
CY=45.0; FACE=math.pi/2   # פנים מזרחה (+X) אל עזרת ישראל
def put(name,c,x,y,z,props):
    e=bpy.data.objects.new(name,None); e.instance_type='COLLECTION'; e.instance_collection=c
    e.location=(x,y,z); e.rotation_euler=(0,0,FACE); coll.objects.link(e)
    if c.name.startswith('levi_'):   # בלי מגבעת הדמות 3.355 – מוגדלת אחיד ל-3.5 אמות (החלטת מיכאל, M111)
        e.scale=(LS,LS,LS)
    for k,v in props.items(): e[k]=v
    return e
# שורה עליונה (z 16): 12 לויים משוררים
for i in range(12):
    put('levi_shar_%02d'%(i+1),cShar,-46.0,CY+(i-5.5)*1.5,16.0,{'role':'levi_shar','source':'ערכין ב,ו "אין פוחתין משנים עשר לוים עומדים על הדוכן"','note':NOTE_LEVI})
# שורה קדמית (המעלה העליונה, z 15.5): בן ארזא באמצע, שני כהנים בחצוצרות משני צדיו, כינורות ונבלים
FX,FZ=-45.33,15.5
put('levi_tziltzal_ben_arza',cTz,FX,CY,FZ,{'role':'menagen','instrument':'tziltzal','source':'תמיד ז,ג; ערכין ב,ה "והצלצל לבד"','note':'המקיש בצלצל (בן ארזא – תמיד ז,ג; שקלים ה,א). מי היו המנגנים – ערכין ב,ד (מחלוקת)'})
for k,(sy,side) in enumerate(((-1,'ימינו (דרום, כשפניו מזרחה)'),(1,'שמאלו (צפון)'))):
    put('kohen_chatzotzra_%d'%(k+1),cCh,FX,CY+sy*1.2,FZ,{'role':'kohen_chatzotzra','source':'תמיד ז,ג "באו ועמדו אצל בן ארזא, אחד מימינו ואחד משמאלו"; ערכין ב,ה','note':'כהן בבגדי כהונה, 3.5 אמות, יחף; עומד ל'+side+' של בן ארזא. לפני כן עמדו על שולחן החלבים (שם תקעו והריעו ותקעו) – כאן הרגע שבזמן השיר'})
for k in range(1,7):
    for sy in (-1,1):
        c,ins=(cNev,'nevel') if k==6 else (cKin,'kinor')
        put('levi_%s_%s%d'%(ins,'S' if sy<0 else 'N',k),c,FX,CY+sy*(1.2+k*1.4),FZ,{'role':'menagen','instrument':ins,'note':'מנגן בכלי. מי היו – ערכין ב,ד (עבדי הכהנים / משפחות מיוחסות / לויים); דמות לבנה פשוטה'})
bpy.ops.wm.save_as_mainfile(filepath=DST,compress=False)
print('BUILT',DST)
