# v32 – תיקוני הבודק ההלכתי (8.12, דוח בתיקייה 07). מבוסס על v31 (work/model.blend). לא מוחקים – הקודם עובר לארכיון מוסתר.
# 1. בזיכין על המערכת (חכמים, מנחות יא,ה; ויקרא כד,ז "ונתת על המערכת לבנה זכה"): ב-v31 הקערה הונחה מחוץ לקצה השולחן –
#    לא כשום שיטה. עכשיו בזך אחד על ראש כל מערכה, בתוך הקיפול של החלה העליונה, בלי לחדור בה.
# 2. גובה פנים ההיכל: תחתית התקרה 61.8 → 62.0, כלומר 40 אמה מרצפת ההיכל (22) – מידות ד,ו "וגבהו ארבעים אמה". הגג (100 מן האטם) לא זז.
# 3. אבן השתייה: "גבוהה מן הארץ שלש אצבעות" (יומא ה,ב) = 0.125 אמה (ב-v31: 0.427); מקומה במערבו של קודש הקדשים
#    (רמב"ם בית הבחירה ד,א "אבן היתה בקדש הקדשים במערבו" – אומת, לילה כח).
# 4. הפרוכת הפנימית פרופה מן הצפון (יומא ה,א "החיצונה פרופה מן הדרום והפנימית מן הצפון"): פתח וקיפול בצפון.
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
SRC='/home/claude/temple-render/work/model.blend'; DST=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
T=1/6.0; FL=22.0; X0,Y0=-161.0,52.5; H=9*T
arch=bpy.data.collections.new('archive_v31'); bpy.context.scene.collection.children.link(arch)
arch.hide_render=True; arch.hide_viewport=True
def archive_copy(o):
    c=o.copy(); c.data=o.data.copy(); arch.objects.link(c); c.name='archv31_'+o.name; c.hide_render=True; return c
def wb(o):
    v=[o.matrix_world@Vector(c) for c in o.bound_box]; return [min(p[i] for p in v) for i in range(3)],[max(p[i] for p in v) for i in range(3)]
# ---------- 1. בזיכין על המערכת ----------
lo=bpy.data.objects['lechem_hapanim']; n=int(lo['profile_n']); th=0.3*T; ROM=7/4*T; kr=0.12*T; pitch=ROM+kr
zl=[]
for nm in ('bazichin','levona'):
    o=bpy.data.objects[nm]; c=archive_copy(o)
    for cc in list(o.users_collection): cc.objects.unlink(o)
    bpy.data.objects.remove(o)      # המקור נשמר בארכיון (archv31_*)
col=bpy.data.collections['heichal_vessels_v25']
# פני הבסיס הפנימיים של החלה העליונה (j=5) ושל קצות הקרנות – מן הרשת עצמה
me=lo.data; mw=lo.matrix_world; per=4*n
top_base=max((mw@v.co).z for v in me.vertices if abs((mw@v.co).y-Y0)<0.5*T and (mw@v.co).z<FL+H+5*pitch+0.6*T)   # פני הבצק העליונים בבסיס החלה העליונה
print('top loaf inner base z',round(top_base,4))
tips=[mw@me.vertices[i].co for i in range(per) ]
inner_y=min(abs(v.y-Y0) for v in tips if v.z>FL+H+ROM*0.6)   # הקצה הפנימי של הקרנות (נוטות פנימה)
def lathe(bm,prof,c,seg=24):
    rings=[[bm.verts.new(Vector(c)+Vector((math.cos(2*math.pi*i/seg)*r,math.sin(2*math.pi*i/seg)*r,h))) for i in range(seg)] for r,h in prof]
    for A,B in zip(rings,rings[1:]):
        for i in range(seg): bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i]))
    if prof[0][0]>1e-4: bm.faces.new(rings[0][::-1])
    if prof[-1][0]>1e-4: bm.faces.new(rings[-1])
R=0.55*T; assert R<inner_y-0.1*T, (R/T,inner_y/T)
bz=bmesh.new(); bl=bmesh.new()
for sx in (-1,1):
    c=(X0+sx*3.5*T,Y0,top_base+0.005)
    # בזך: קערה נמוכה עם שפה, בסיס שטוח על פני החלה; גובה 0.55 טפח – כולו בתוך הקיפול (רום 7 אצבעות)
    lathe(bz,[(0,0),(0.32*T,0),(0.45*T,0.12*T),(R,0.5*T),(R+0.06*T,0.55*T),(R-0.05*T,0.55*T),(0.4*T,0.18*T),(0,0.1*T)],c,seg=28)
    lathe(bl,[(0,0.1*T),(0.46*T,0.1*T),(0.4*T,0.38*T),(0.2*T,0.55*T),(0,0.6*T)],c,seg=20)
for nm,bm,mat in (('bazichin',bz,bpy.data.materials['gold']),('levona',bl,bpy.data.materials['levona_white'])):
    m=bpy.data.meshes.new(nm); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(m); bm.free(); m.materials.append(mat)
    for p in m.polygons: p.use_smooth=True
    o=bpy.data.objects.new(nm,m); col.objects.link(o)
    o['T']='T-188'; o['version']='v32'
bpy.data.objects['bazichin']['source']='ויקרא כד,ז "ונתת על המערכת לבנה זכה"; מנחות יא,ה (חכמים) – בזך על כל מערכה'
bpy.data.objects['bazichin']['other_view']="אבא שאול (מנחות יא,ה): בריווח של 2 טפחים שבין המערכות"
bpy.data.objects['bazichin']['fix']='v32: ב-v31 הקערה מחוץ לקצה השולחן (עיכוב הבודק); לשון הרמב"ם תמידין ומוספין ה,ב – אומת מול data/texts, לילה ל: "ונותנין בצד כל מערכה כלי שיש בו קמץ לבונה" (ראו T-636)'
# ---------- 2. תקרת ההיכל ----------
h=bpy.data.objects['heichal__m_e0a82a_0.90_0.24_']; archive_copy(h); k=0
for v in h.data.vertices:
    if abs((h.matrix_world@v.co).z-61.8)<1e-3: v.co.z+=0.2; k+=1
h.data.update(); h['fix_v32']='תחתית התקרה 61.8→62.0: גובה פנים 40 מרצפת ההיכל (מידות ד,ו)'; print('ceiling verts moved',k)
# ---------- 3. אבן השתייה ----------
e=bpy.data.objects['even__m_8a7c68_0.00_1.00_']; archive_copy(e)
a,b=wb(e); e.location.x+=-189.5-(a[0]+b[0])/2; e.location.z+=(FL+0.125)-b[2]
e['source']='יומא ה,ב "גבוהה מן הארץ שלש אצבעות"; מקום: רמב"ם בית הבחירה ד,א "במערבו" (אומת)'; e['fix_v32']='גובה 0.427→0.125; הוזזה מערבה'
# ---------- 4. הפרוכת הפנימית – פתח בצפון ----------
p=bpy.data.objects['parochet_inner']; archive_copy(p)
for v in p.data.vertices:
    if abs(v.co.y-55.0)<1e-3: v.co.y=52.0
p.data.update(); p['source']='יומא ה,א "והפנימית (פרופה) מן הצפון" – פתח בצפון, סגורה בדרום'
of=bpy.data.objects['parochet_outer_fold']; f=of.copy(); f.data=of.data.copy(); f.name='parochet_inner_fold'
for cc in of.users_collection: cc.objects.link(f)
# שיקוף: הקיפול של החיצונה (מזרחה ודרומה מן הציר) → הקיפול של הפנימית (מערבה, לתוך הדביר, וצפונה)
M_=Matrix.Diagonal((-1,-1,1,1))
for v in f.data.vertices: v.co=(M_@v.co.to_4d()).to_3d()
f.data.flip_normals() if hasattr(f.data,'flip_normals') else None
f.location=Vector((-172.167,52.0,of.location.z)); f['source']='יומא ה,א – הפנימית פרופה מן הצפון'; f['T']='v32'
bpy.ops.wm.save_as_mainfile(filepath=DST,compress=False)
print('BUILT',DST)
