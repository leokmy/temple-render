# v27 – T-164: כלי שרת בידי הכהנים. מבוסס על v26 (work/model.blend). יחידה = אמה, טפח = 1/6.
# אין דם בשום מקום (החלטת מיכאל): המזרק ריק, ואין חומר אדום/דם.
# הכהנים: אותו גוף של kohen_B (ידיים לפנים; 3.5 אמות, יחפים, בגדי כהונה, בלי פנים מזוהות) – בלי העצים, ובידיו כלי.
#  מחתה    – תמיד ה,ה; ו,ב: "מי שזכה במחתה... עירן לתוך של זהב"; יומא ד,ד: בכל יום ידה קצרה (רמב"ם תמידין ומוספין ג).
#  כף ובזך – (שגוי ב-v27: הכלים הפוכים; תוקן ב-v29 – ראה v29_kaf_bazach_fix.py: תמיד ו,ג "נוטל את הבזך מתוך הכף"; תמיד ה,ד).
#  בזיכי לבונה – מנחות יא,ז: "ושנים בידם שני בזיכין" – שני כהנים, בזך אחד ביד כל אחד; רמב"ם תמידין ומוספין ה.
#  מזרק ריק – פסחים ה,ה: "ולא היו לבזיכין שולים" (שולי כלי הדם חדים, שלא יניחום); רמב"ם כלי המקדש. ריק – אין דם.
# אין במשנה מידות לכלים אלה (מלבד נפח המחתה – שלשת קבין, יומא ד,ד); הצורה – השראה ממכון המקדש, הגודל – לפי אחיזה בידיים.
import bpy, bmesh, math, sys
from mathutils import Vector
SRC='/home/claude/temple-render/work/model.blend'; DST=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
T=1/6.0
GOLD=bpy.data.materials['gold']
def mat(name,col,rough,metal=0.0,emit=None,strength=0.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    if emit:
        b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=strength
    return m
SILVER=mat('silver_klei_sharet',(0.86,0.86,0.84),0.22,1.0)
COAL=mat('gechalim_coals',(0.05,0.02,0.01),0.9,0.0,(1.0,0.32,0.06),6.0)
LEVONA=bpy.data.materials.get('levona_white') or mat('levona_white',(0.88,0.85,0.74),0.85)
KETORET=mat('ketoret_powder',(0.42,0.27,0.14),0.9)
class M:
    def __init__(s): s.bm=bmesh.new()
    def box(s,c,d,mi=0):
        r=bmesh.ops.create_cube(s.bm,size=1.0); vs=r['verts']
        bmesh.ops.scale(s.bm,vec=Vector(d),verts=vs); bmesh.ops.translate(s.bm,vec=Vector(c),verts=vs)
        for f in {f for v in vs for f in v.link_faces}: f.material_index=mi
    def lathe(s,prof,c,seg=24,mi=0):
        rings=[]
        for r,h in prof:
            rings.append([s.bm.verts.new(Vector(c)+Vector((math.cos(2*math.pi*i/seg)*r,math.sin(2*math.pi*i/seg)*r,h))) for i in range(seg)])
        for A,B in zip(rings,rings[1:]):
            for i in range(seg): s.bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i])).material_index=mi
        if prof[0][0]>1e-4: s.bm.faces.new(rings[0][::-1]).material_index=mi
        if prof[-1][0]>1e-4: s.bm.faces.new(rings[-1]).material_index=mi
    def obj(s,name,mats,coll,props):
        me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces); s.bm.to_mesh(me); s.bm.free()
        for m in mats: me.materials.append(m)
        for p in me.polygons: p.use_smooth=True
        o=bpy.data.objects.new(name,me); coll.objects.link(o)
        for k,v in props.items(): o[k]=v
        return o
# --- prototypes: kohen_B body without the logs, + vessel in the hands (hands at local y≈-0.66, z≈2.5; front = -Y) ---
protos=bpy.data.collections.get('kohen_protos') or bpy.data.collections.new('kohen_protos')
KB=bpy.data.collections['kohen_B']
HY,HZ=-0.66,2.50
def proto(name):
    c=bpy.data.collections.new(name); protos.children.link(c) if c.name not in protos.children else None
    for o in KB.objects:
        if not o.name.startswith('log'): c.objects.link(o)
    return c
# ---- 1) מחתה של זהב עם גחלים ----
cM=proto('kohen_machta')
m=M(); w,d,h=3.0*T,2.4*T,0.5*T; t=0.08*T
m.box((0,HY-0.08,HZ),(w,d,t))
for sx in (-1,1): m.box((sx*(w/2-t/2),HY-0.08,HZ+h/2),(t,d,h))
for sy in (-1,1): m.box((0,HY-0.08+sy*(d/2-t/2),HZ+h/2),(w,t,h))
m.box((0,HY-0.08+d/2+0.8*T,HZ+0.1*T),(0.35*T,1.6*T,0.12*T))   # ידה קצרה – לכיוון הגוף (יומא ד,ד)
machta=m.obj('t164_machta_zahav',[GOLD],cM,{'T':'T-164','version':'v27','source':'תמיד ה,ה; ו,ב; יומא ד,ד (בכל יום ידה קצרה, מחזקת שלשת קבין); רמב"ם תמידין ומוספין ג','inspiration':'השראה: מכון המקדש – מחתה; הכרעה: רמב"ם'})
g=M()
for i in range(9):
    g.box(((i%3-1)*0.8*T,HY-0.08+(i//3-1)*0.65*T,HZ+0.42*T+(i%2)*0.06*T),(0.62*T,0.5*T,0.5*T))   # גחלים גדושות מעט מעל השפה
g.obj('t164_gechalim',[COAL],cM,{'T':'T-164','source':'תמיד ה,ה – גחלים מן המזבח החיצון (בלי דם)'})
# ---- 2) כף הקטורת בתוך הבזך, מכוסה ----
cK=proto('kohen_ketoret')
m=M()
m.lathe([(0,0),(1.5*T,0),(1.7*T,0.25*T),(1.62*T,0.25*T),(1.42*T,0.06*T),(0,0.06*T)],(0,HY-0.05,HZ),seg=32)   # בזך – קערה רחבה ושטוחה
m.lathe([(0,0.06*T),(0.75*T,0.06*T),(0.85*T,0.55*T),(0.78*T,0.55*T),(0.68*T,0.14*T),(0,0.14*T)],(0,HY-0.05,HZ),seg=24)   # הכף
kaf=m.obj('t164_kaf_ubazach_ketoret',[GOLD],cK,{'T':'T-164','version':'v27','source':'תמיד ו,ג "נוטל את הכף מתוך הבזך"; ה,ד; רמב"ם תמידין ומוספין ג','inspiration':'השראה: מכון המקדש – כף הקטורת; הכרעה: רמב"ם'})
m=M(); m.lathe([(0.86*T,0.55*T),(0.7*T,0.68*T),(0.3*T,0.78*T),(0,0.8*T)],(0,HY-0.05,HZ),seg=24)
m.obj('t164_kaf_kisui',[GOLD],cK,{'T':'T-164','source':'תמיד ו,ג – "וכיסוי היה לה" (הכף מכוסה)'})
# ---- 3) בזיכי לבונה – שני כהנים, בזך אחד ביד כל אחד ----
cL=proto('kohen_levona')
m=M(); m.lathe([(0,-0.12*T),(0.5*T,-0.1*T),(0.6*T,0.45*T),(0.52*T,0.45*T),(0.42*T,0.0),(0,0.0)],(0,HY,HZ),seg=24)
m.box((0,HY+0.62*T,HZ+0.4*T),(0.5*T,0.4*T,0.08*T))   # השפה – כדי שיונח על השולחן (כמו ב-v26)
m.obj('t164_bazich_levona',[GOLD],cL,{'T':'T-164','version':'v27','source':'ויקרא כד,ז; מנחות יא,ז "ושנים בידם שני בזיכין"; רמב"ם תמידין ומוספין ה'})
m=M(); m.lathe([(0,0),(0.46*T,0),(0.38*T,0.22*T),(0.18*T,0.52*T),(0,0.58*T)],(0,HY,HZ+0.08*T),seg=16)
m.obj('t164_levona_bazich',[LEVONA],cL,{'T':'T-164','source':'ויקרא כד,ז – לבונה זכה'})
# ---- 4) מזרק ריק – שוליו חדים (אין לו שולים), כסף ----
cZ=proto('kohen_mizrak')
m=M(); m.lathe([(0,-0.9*T),(0.25*T,-0.6*T),(0.65*T,-0.1*T),(0.8*T,0.35*T),(0.86*T,0.45*T),(0.78*T,0.45*T),(0.72*T,0.33*T),(0.58*T,-0.05*T),(0.2*T,-0.5*T),(0,-0.72*T)],(0,HY,HZ+0.1*T),seg=28)
m.obj('t164_mizrak_reik',[SILVER],cZ,{'T':'T-164','version':'v27','empty':'ריק – אין דם (החלטת מיכאל)','source':'פסחים ה,ה "ולא היו לבזיכין שולים"; זבחים; רמב"ם כלי המקדש','other_view':'מזרקי זהב – פסחים ה,ה (שורה של כסף ושורה של זהב)'})
# --- assign: four kohanim at the ulam and one in the azara (positions/rotations unchanged) ---
A={'kohen_01_ulam_front':cK,'kohen_02_ulam_front_entering':cM,'kohen_04_ulam_steps':cL,'kohen_05_ulam_steps':cL,'kohen_12_azara_north':cZ}
for nm,c in A.items():
    e=bpy.data.objects[nm]; e['prev_proto']=e.instance_collection.name; e.instance_collection=c; e['holds']=c.name; e['T']='T-164'
for c in (cM,cK,cL,cZ): c.hide_render=False
# הסתרת אבות-הטיפוס עצמם (הם במקור 0,0,0) – כמו kohen_A/B, שאינם מקושרים לסצנה אלא דרך kohen_protos
if protos.name not in [c.name for c in bpy.context.scene.collection.children_recursive]: pass
bpy.ops.wm.save_as_mainfile(filepath=DST,compress=False)
print('BUILT',DST)
