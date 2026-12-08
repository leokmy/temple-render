# v29 – תיקון הלכתי (עיכוב הבודק ההלכתי, 8.12): כף ובזך היו הפוכים ב-v27. מבוסס על v28 (work/model.blend).
# תמיד ה,ד: "נטל את הכף... תרקב גדול של זהב היה מחזיק שלשת קבין, והבזך היה בתוכו מלא וגדוש קטרת, וכסוי היה לו".
# תמיד ו,ג: "מי שזכה בקטרת היה נוטל את הבזך מתוך הכף ונותנו לאוהבו".
# לכן: הכלי החיצוני הגדול = הכף (תרקב גדול של זהב); בתוכו הבזך, מלא וגדוש קטורת; המכסה – על הבזך.
# עוד (הערות הבודק, לא מעכבות): במזרק – פסחים ה,ה עוסק בשחיטת הפסח ("ולא היו לבזיכין שולים"); ההחלה על המזרק היא היקש,
# והושמט "רמב"ם כלי המקדש" (אין הלכה מדויקת מצוטטת). לא מוחקים: עצמי v27 עוברים לאוסף ארכיון מוסתר.
import bpy, bmesh, math, sys
from mathutils import Vector
SRC='/home/claude/temple-render/work/model.blend'; DST=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
T=1/6.0; HY,HZ=-0.66,2.50
GOLD=bpy.data.materials['gold']
KETORET=bpy.data.materials.get('ketoret_powder')
if not KETORET:
    KETORET=bpy.data.materials.new('ketoret_powder'); KETORET.use_nodes=True
    b=KETORET.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.42,0.27,0.14,1); b.inputs['Roughness'].default_value=0.9
cK=bpy.data.collections['kohen_ketoret']
# --- ארכיון v27 ---
arch=bpy.data.collections.new('archive_v27_kaf_bazach'); bpy.context.scene.collection.children.link(arch)
arch.hide_render=True; arch.hide_viewport=True
for nm in ('t164_kaf_ubazach_ketoret','t164_kaf_kisui'):
    o=bpy.data.objects[nm]
    for c in list(o.users_collection): c.objects.unlink(o)
    arch.objects.link(o); o.name='archv27_'+nm; o.hide_render=True
class M:
    def __init__(s): s.bm=bmesh.new()
    def lathe(s,prof,c,seg=24):
        rings=[[s.bm.verts.new(Vector(c)+Vector((math.cos(2*math.pi*i/seg)*r,math.sin(2*math.pi*i/seg)*r,h))) for i in range(seg)] for r,h in prof]
        for A,B in zip(rings,rings[1:]):
            for i in range(seg): s.bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i]))
        if prof[0][0]>1e-4: s.bm.faces.new(rings[0][::-1])
        if prof[-1][0]>1e-4: s.bm.faces.new(rings[-1])
    def obj(s,name,mat,props):
        me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces); s.bm.to_mesh(me); s.bm.free()
        me.materials.append(mat)
        for p in me.polygons: p.use_smooth=True
        o=bpy.data.objects.new(name,me); cK.objects.link(o)
        for k,v in props.items(): o[k]=v
        return o
C=(0,HY-0.05,HZ)
# הכף – תרקב גדול של זהב (שלשת קבין): קערה עמוקה ורחבה, היא הכלי החיצוני שבידי הכהן
m=M(); m.lathe([(0,0),(1.0*T,0),(1.45*T,0.35*T),(1.62*T,0.95*T),(1.7*T,1.0*T),(1.6*T,1.0*T),(1.52*T,0.92*T),(1.36*T,0.4*T),(0.95*T,0.08*T),(0,0.08*T)],C,seg=32)
m.obj('t164_kaf_im_bazach_ketoret',GOLD,{'T':'T-164','version':'v29','role':'הכף – הכלי החיצוני',
 'source':'תמיד ה,ד "תרקב גדול של זהב היה מחזיק שלשת קבין, והבזך היה בתוכו"; תמיד ו,ג "נוטל את הבזך מתוך הכף"',
 'fix':'v29: ב-v27 הכלים היו הפוכים (עיכוב הבודק ההלכתי)','inspiration':'השראה: מכון המקדש – כף הקטורת; הכרעה: לשון המשנה'})
# הבזך – בתוך הכף, מלא וגדוש קטורת
m=M(); m.lathe([(0,0.08*T),(0.7*T,0.08*T),(0.95*T,0.5*T),(1.0*T,0.85*T),(0.93*T,0.85*T),(0.88*T,0.52*T),(0.66*T,0.16*T),(0,0.16*T)],C,seg=28)
m.obj('t164_bazach_betoch_hakaf',GOLD,{'T':'T-164','version':'v29','role':'הבזך – בתוך הכף','source':'תמיד ה,ד "והבזך היה בתוכו מלא וגדוש קטרת"'})
m=M(); m.lathe([(0.9*T,0.8*T),(0.7*T,0.95*T),(0.3*T,1.05*T),(0,1.08*T)],C,seg=20)
m.obj('t164_ketoret_gadush',KETORET,{'T':'T-164','source':'תמיד ה,ד "מלא וגדוש קטרת"'})
# המכסה – על הבזך
m=M(); m.lathe([(1.04*T,0.85*T),(1.0*T,0.98*T),(0.75*T,1.12*T),(0.3*T,1.2*T),(0,1.22*T)],C,seg=28)
m.obj('t164_bazach_kisui',GOLD,{'T':'T-164','version':'v29','source':'תמיד ה,ד "וכסוי היה לו" – המכסה על הבזך'})
# המזרק – תיקון ייחוס
z=bpy.data.objects['t164_mizrak_reik']
z['source']='פסחים ה,ה "ולא היו לבזיכין שולים, שמא יניחום ויקרש הדם" – נאמר בשחיטת הפסח; ההחלה על המזרק כאן היא היקש (שוליים חדים)'
z['other_view']='פסחים ה,ה: שורה של כסף ושורה של זהב – גם זהב אפשרי'; z['version']='v29'
bpy.ops.wm.save_as_mainfile(filepath=DST,compress=False)
print('BUILT',DST)
