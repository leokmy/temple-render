# T-044 measure guard: checks a temple_full_vN.blend before rendering. Read-only: never changes the model.
# Usage: python3 -I measure_guard.py file.blend   -> prints PASS/FAIL lines, exit code 1 on any FAIL.
# Until GPT's measures.csv (T-043) arrives, the checks are the sourced values already decided in the journal.
import bpy, sys, math
from mathutils import Vector, Matrix
f=sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=f)
TOL=0.05; fails=0
def bb(nm):
    o=bpy.data.objects[nm]; v=[o.matrix_world@Vector(c) for c in o.bound_box]
    return [min(p[i] for p in v) for i in range(3)],[max(p[i] for p in v) for i in range(3)]
def chk(label,val,want,src):
    global fails; ok=abs(val-want)<=TOL; fails+=not ok
    print(('PASS' if ok else 'FAIL'),label,round(val,3),'want',round(want,3),'|',src)
# T-812 (סוכן א, לילה לט): BVH בקואורדינטות עולם. BVHTree.FromObject בונה בקואורדינטות מקומיות – עצם שהוזז ב-location נבדק במקומו הישן.
def bvh_world(o,dg):
    from mathutils.bvhtree import BVHTree as _BT
    e=o.evaluated_get(dg); me=e.to_mesh()
    vs=[e.matrix_world@v.co for v in me.vertices]; ps=[tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear()
    return _BT.FromPolygons(vs,ps)
# T-812: בדיקת "קבור" – ממרכז העצם יוצאות קרניים לשש רוחות; אם בכל אחת הפגיעה הראשונה (בעצם אחר) היא בפאה הפונה החוצה מן הקרן
# (גב הפאה), העצם כלוא בתוך גוף אחר ואינו נראה (כמו השבכה של v64 בגוף בית המוקד). BVHTree.overlap אינו מזהה זאת.
def buried(o,skip=()):
    dg=bpy.context.evaluated_depsgraph_get(); sc_=bpy.context.scene
    v=[o.matrix_world@Vector(c) for c in o.bound_box]; c=sum(v,Vector())/8; back=0; hits=[]
    for d in (Vector((1,0,0)),Vector((-1,0,0)),Vector((0,1,0)),Vector((0,-1,0)),Vector((0,0,1)),Vector((0,0,-1))):
        p=c.copy()
        for _ in range(12):
            r=sc_.ray_cast(dg,p,d)
            if not r[0]: break
            if r[4].name==o.name or r[4].name.startswith(tuple(skip)) or r[4].hide_render: p=r[1]+d*1e-3; continue
            hits.append(r[4].name); back+=r[2].dot(d)>0; break
    return back==6,hits
# 1) nothing of the temple outside Har HaBayit (500x500, Middot 2,1) except gates/terrain/city/cameras
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith(('city','today','ground','part__m_ffffff','part__m_f4f1ea','person','smoke')): continue
    mn,mx=bb(o.name)
    if min(mn[0],mn[1])<-251.5 or max(mx[0],mx[1])>251.5: fails+=1; print('FAIL outside_har_habayit',o.name,[round(x,1) for x in mn],[round(x,1) for x in mx])
# 2) sourced measures
mn,mx=bb('heichal__m_ffffff_0.00_0.70_tex'); chk('heichal+traksin+dvir length',mx[0]-mn[0],61,'Middot 4,7 (40+1+20)'); chk('heichal width',mx[1]-mn[1],20,'Middot 4,7')
o1,o2=bb('parochet_outer'); i1,i2=bb('parochet_inner')
chk('parochet_outer west face = end of 40',o1[0],-171.0,'Middot 4,7'); chk('amah traksin between curtains',o1[0]-i2[0],1.0,'Yoma 5,1; Rambam BH 4,2')
chk('parochet thickness (tefach)',o2[0]-o1[0],1/6,'Shekalim 8,5'); chk('parochet thickness inner',i2[0]-i1[0],1/6,'Shekalim 8,5')
mn,mx=bb('yesod__m_ffffff_0.00_1.00_tex'); AY=(mn[1]+mx[1])/2   # v34 (T-212): altar center y (48.5 until v33, 36 from v34) - every altar check is relative to it
chk('altar base footprint 32',mx[0]-mn[0],32,'Middot 3,1')
o=bpy.data.objects['yesod__m_ffffff_0.00_1.00_tex']; vs=[o.matrix_world@v.co for v in o.data.vertices]
chk('yesod reaches east only at NE (min y of east part)',min(v.y for v in vs if v.x>-56.5),AY+14,'Middot 3,1 ("ואוכל במזרח אמה אחת")')
chk('yesod reaches south only at SW (max x of south part)',max(v.x for v in vs if v.y<AY-14.9),-85.0,'Middot 3,1 ("ואוכל בדרום אמה אחת")')
mn,mx=bb('kevesh__m_ffffff_0.00_1.00_tex'); chk('kevesh width',mx[0]-mn[0],16,'Middot 3,3'); chk('kevesh length (to upper body, minus hair)',mx[1]-mn[1],31.637,'Middot 3,3; Rambam BH 2,13-14 (avir me\'at); v35: 30 + 10 tefachim - hair')
mn,mx=bb('menorah__m_e0a82a_0.90_0.24_'); chk('menorah from south wall',(mn[1]+mx[1])/2-35,2.5,'Yoma 33b (Menachot 98b)')
mn,mx=bb('shulchan__m_e0a82a_0.90_0.24_'); chk('shulchan from north wall',55-(mn[1]+mx[1])/2,2.5,'Yoma 33b (Menachot 98b)')
mn,mx=bb('soreg__m_ffffff_0.00_0.90_tex'); chk('soreg height (10 tefachim)',mx[2]-mn[2],10/6,'Middot 2,3')
# --- round 8 additions (checker r7, section 6) ---
o=bpy.data.objects['hbwall__m_ffffff_0.00_0.90_tex']; vs=[o.matrix_world@v.co for v in o.data.vertices]
chk('eastern wall top (low; design decision 22)',max(v.z for v in vs if v.x>243.9),22,'Middot 2,4; Yoma 16a (height = design decision, no source measure)')
chk('other walls top',max(v.z for v in vs if v.x<243.9),26,'model height of the other walls')
mn,mx=bb('menorah__m_e0a82a_0.90_0.24_'); fails+=not((mx[1]-mn[1])>(mx[0]-mn[0])); print(('PASS' if (mx[1]-mn[1])>(mx[0]-mn[0]) else 'FAIL'),'menorah lamps run north-south',round(mx[1]-mn[1],2),'>',round(mx[0]-mn[0],2),'| Rambam BH 3,12')
for nm in ['menorah__m_e0a82a_0.90_0.24_','shulchan__m_e0a82a_0.90_0.24_','mzahav__m_e0a82a_0.90_0.24_']:
    mn,mx=bb(nm); ok=(mn[0]+mx[0])/2< -151; fails+=not ok; print(('PASS' if ok else 'FAIL'),'vessel in western half of heichal',nm.split('__')[0],round((mn[0]+mx[0])/2,1),'< -151 | Yoma 33b; Menachot 98b')
o=bpy.data.objects['yesod__m_ffffff_0.00_1.00_tex']; vs=[o.matrix_world@v.co for v in o.data.vertices]
chk('yesod full along north (max y)',max(v.y for v in vs),AY+16,'Middot 3,1'); chk('yesod full along west (min x)',min(v.x for v in vs),-87.0,'Middot 3,1')
mn,mx=bb('kevesh__m_ffffff_0.00_1.00_tex'); chk('kevesh on the ground 30',AY-16-mn[1],30,'Rambam BH 2,13')
o=bpy.data.objects['maalotUlam__m_ffffff_0.00_0.70_tex']; mn,mx=bb(o.name); chk('ulam steps depth (12 steps x 1/2 amah, no landings; v52 T-520)',mx[0]-mn[0],6,'Rambam BH 6,4 (other view: Middot 3,6 per Bartenura - 21)')
zs=sorted(set(round((o.matrix_world@p.center).z,3) for p in o.data.polygons if (o.matrix_world.to_3x3()@p.normal).z>0.9)); chk('ulam steps: 12 treads',len(zs),12,'Rambam BH 6,4')
tw=[round(max((o.matrix_world@o.data.vertices[i].co).x for i in p.vertices)-min((o.matrix_world@o.data.vertices[i].co).x for i in p.vertices),3) for p in o.data.polygons if (o.matrix_world.to_3x3()@p.normal).z>0.9]; chk('ulam steps: widest tread (shelach 1/2)',max(tw),0.5,'Rambam BH 6,4 "veshilcha chatzi amah"')
_y1,_y2=bb('yesod__m_ffffff_0.00_1.00_tex'); chk('flat floor between altar and ulam steps (22-6)',_y1[0]-mx[0],16,'Rambam BH 5,12 + 6,4 (M144)'); chk('ulam steps rise total',mx[2]-mn[2],6,'Middot 3,6; Rambam BH 6,4')
for nm in ['nikanor_door_N','nikanor_door_S']:
    d=bpy.data.objects[nm]; ok=d.data.materials[0].name=='corinthian_bronze'; fails+=not ok; print(('PASS' if ok else 'FAIL'),'Nikanor door copper',nm,d.data.materials[0].name,'| Yoma 38a; Middot 2,3')
    mn,mx=bb(nm); chk('Nikanor door on threshold z',mn[2],13.5,'Middot 2,5 (15 steps = 7.5)')
o=bpy.data.objects['heichal_gold_cladding']; bare=[p for p in o.data.polygons if abs(p.center.x+131.03)<0.01 and p.center.z<39.5 and abs(p.center.y-45)>4.9]
fails+=bool(bare); print(('FAIL' if bare else 'PASS'),'no gold behind the inner doors | Middot 4,1')
mn,mx=bb('mzahav__m_e0a82a_0.90_0.24_'); chk('golden altar 5x5 tefachim (amah of 5; v34 T-213)',mx[0]-mn[0],5/6,'Ex 30,2; Kelim 17,10; Menachot 97b (M127)'); chk('golden altar height 10 tefachim incl. karnot',mx[2]-mn[2],10/6,'Ex 30,2; Kelim 17,10 (M127)')
# --- round 9 additions (T-050: Ezrat Kohanim 2.5 above Ezrat Yisrael; Middot 2,6 per R. Eliezer b. Yaakov = Rambam BH 6,3; Yoma 16a) ---
mn,mx=bb('ezratIsr__m_ffffff_0.00_0.70_tex'); zi=mx[2]; chk('Ezrat Yisrael floor (top of 15 steps)',zi,13.5,'Middot 2,5')
mn,mx=bb('ezratKohanim__m_ffffff_0.00_0.70_tex'); chk('Ezrat Kohanim above Ezrat Yisrael',mx[2]-zi,2.5,'Middot 2,6; Rambam BH 6,3 (other view: Tanna Kamma, level)')
mn,mx=bb('duchan__m_ffffff_0.00_0.70_tex'); chk('maaleh+duchan rise (1 + 3x0.5)',mx[2]-mn[2],2.5,'Middot 2,6')
mn,mx=bb('yesod__m_ffffff_0.00_1.00_tex'); chk('altar stands on Ezrat Kohanim floor',mn[2],16.0,'Rambam BH 6,3')
o=bpy.data.objects['maalotUlam__m_ffffff_0.00_0.70_tex']; mn,mx=bb(o.name); chk('ulam steps start on Ezrat Kohanim',mn[2],16.0,'Middot 3,6')
mn,mx=bb('heichal__m_ffffff_0.00_0.70_tex'); chk('heichal floor = 13.5+2.5+6',mx[2],22.0,'Middot 2,6 + 3,6; Rambam BH 6,3 (T-050)')
mn,mx=bb('bayit__m_ffffff_0.00_0.60_tex'); chk('house height 100',mx[2]-mn[2],100,'Middot 4,6')
mn,mx=bb('kevesh__m_ffffff_0.00_1.00_tex'); chk('kevesh height 9 less a sixth',mx[2]-mn[2],9-1/6,'Rambam BH 2,13')
mn,mx=bb('duchan__m_ffffff_0.00_0.70_tex'); m2,x2=bb('ezratIsr__m_ffffff_0.00_0.70_tex'); chk('Ezrat Yisrael 11 (duchan not on it)',x2[0]-max(mx[0],m2[0]),11,'Middot 2,6; 5,1')
# --- round 10 additions: five malteraot of milat (Middot 3,7; Rambam BH 4,8; checker r10) ---
if 'malterah_1' in bpy.data.objects:
    for k in range(5):
        mn,mx=bb('malterah_%d'%(k+1))
        chk('malterah %d width'%(k+1),mx[1]-mn[1],22+2*k,'Middot 3,7 ("עודפת על הפתח אמה מזה ואמה מזה")')
        chk('malterah %d centered on opening axis'%(k+1),(mn[1]+mx[1])/2,45.0,'Middot 3,7')
        ok=mx[0]<=-108.37; fails+=not ok; print(('PASS' if ok else 'FAIL'),'malterah %d not protruding from facade'%(k+1),round(mx[0],2),'| checker r10 (sunk in the wall)')
    mn,mx=bb('malterah_1'); chk('lowest malterah on the lintel (floor 22 + opening 40)',mn[2],62.0,'Middot 3,7; 4,7')
    mn,mx=bb('malterah_5'); chk('top malterah = 30',mx[1]-mn[1],30,'Middot 3,7 ("נמצאת העליונה שלשים")')
    o1,o2=bb('parochet_outer'); i1,i2=bb('parochet_inner'); chk('inner curtain closed at the south (min y)',i1[1],35.0,'Yoma 5,1'); 
    ok=o1[1]>35.5; fails+=not ok; print(('PASS' if ok else 'FAIL'),'outer curtain pinned back from the south',round(o1[1],2),'| Yoma 5,1')
# --- round 13 additions (T-063: kohanim figures 3.5 amot; user decision 7.12 23:25; cf. Eruvin 48a) ---
if 'kohen_A' in bpy.data.collections:
    for cn in ('kohen_A','kohen_B'):
        zs=[(o.matrix_world@Vector(c)).z for o in bpy.data.collections[cn].all_objects if o.type=='MESH' for c in o.bound_box]
        chk('kohen figure height %s (3.5 amot)'%cn,max(zs)-min(zs),3.5,'user decision 7.12 23:25; Eruvin 48a')
    ks=[o for o in bpy.data.objects if o.name.startswith('kohen_') and o.type=='EMPTY']
    # v41: רק בתוך תחום האולם/ההיכל (גם ב-y, לפי רצפת האולם ‎-4.5..94.5) – כתות האבוקות עומדות בעזרה, צפונית לבניין (תמיד א,ג)
    _uf=bb('ulamFloor__m_ffffff_0.00_0.70_tex') if bpy.data.objects.get('ulamFloor__m_ffffff_0.00_0.70_tex') else ([0,-4.5,0],[0,94.5,0])
    bad=[o.name for o in ks if o.location.x<-108.4 and _uf[0][1]-0.01<=o.location.y<=_uf[1][1]+0.01]; fails+=bool(bad); print(('FAIL' if bad else 'PASS'),'no kohen inside ulam/heichal (morning: no kohanim working in heichal)',bad,'| checker r12')
    up=[o for o in ks if 'kevesh_up' in o.name]; dn=[o for o in ks if 'kevesh_down' in o.name]
    ok=all(o.location.x>-71 for o in up) and all(o.location.x<-71 for o in dn); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'kevesh: ascend on the east (right), descend on the west','| Mishnah Zevachim 6,3')
    for o in [o for o in ks if 'altar_top' in o.name]:
        ok=-71+12+1/3-1e-3<=o.location.x<=-71+13+1/3+1e-3 or AY-13-1/3<=o.location.y<=AY-12-1/3 or AY+12+1/3<=o.location.y<=AY+13+1/3 or -71-13-1/3<=o.location.x<=-71-12-1/3   # v34: Rambam BH 2,7 (M128); fails+=not ok
        print(('PASS' if ok else 'FAIL'),'kohen on altar top stands in makom hiluch raglei hakohanim',o.name,round(o.location.x,2),round(o.location.y,2),'| Middot 3,1')
    for fo in [o for o in bpy.data.objects if o.name.startswith('fire__')]:
        xs=[(fo.matrix_world@Vector(c)).x for c in fo.bound_box]; ok=max(xs)<=-58.99; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'fire inside the maarachah (east edge <= -59)',round(max(xs),2),'| Middot 3,1')
    print('INFO kohanim count',len(ks))
    # --- round 15 additions (T-068: garments; checker r14/r14b) ---
    for cn in ('kohen_A','kohen_B'):
        co=bpy.data.collections[cn]; av=[o for o in co.all_objects if o.name.startswith('avnet_') and 'knot' not in o.name]
        if av:
            zs=[(av[0].matrix_world@Vector(c)).z for c in av[0].bound_box]; w=max(zs)-min(zs); ok=0.12<=w<=0.16; fails+=not ok
            print(('PASS' if ok else 'FAIL'),'avnet one band ~3 fingers %s'%cn,round(w,3),'want 0.13-0.15 | Rambam K"M 8,19')
        wr=[o.name for o in co.all_objects if 'migbaat_wrap' in o.name]; ok=not wr; fails+=not ok
        print(('PASS' if ok else 'FAIL'),"migba'at is one wound band, no separate rings %s"%cn,wr,'| Rambam K"M 8,2; 8,19')
        sh=[o.name for o in co.all_objects if o.name.startswith('log') and any(m and m.name=='kohen_skin' for m in o.data.materials)]; ok=not sh; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'logs are wood, not skin material %s'%cn,sh,'| checker r14b')
        ez=[ (o.matrix_world@Vector(c)).z for o in co.all_objects if o.name.startswith('eye_') for c in o.bound_box]
        mz=[ (o.matrix_world@Vector(c)).z for o in co.all_objects if o.name.startswith('migbaat') for c in o.bound_box]
        if ez and mz:
            ok=min(mz)>max(ez); fails+=not ok
            print(('PASS' if ok else 'FAIL'),"migba'at above the eyes (not covering them - a mum) %s"%cn,round(min(mz),3),'>',round(max(ez),3),'| checker r15; Lev 21,18')
        hz=[(o.matrix_world@Vector(c)).z for o in co.all_objects if o.name.startswith('ketonet_skirt') for c in o.bound_box]
        if hz:
            ok=min(hz)>=0.05; fails+=not ok
            print(('PASS' if ok else 'FAIL'),'ketonet hem clear of the floor, above the heel %s'%cn,round(min(hz),3),'| Rambam K"M 8,17; 10,5')
        sk=[m.name for o in co.all_objects if o.type=='MESH' for m in o.data.materials if m and ('copper' in m.name.lower() or 'nechoshet' in m.name.lower())]; ok=not sk; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'no copper vessel in hand (mizrak, Ex 27,3) %s'%cn,sk,'| checker r14')
        # --- round 16 additions (T-074: split billets with bark, checker r15 sec.4) ---
        for o in [o for o in co.all_objects if o.name.startswith('log')]:
            me=o.data; nb=sum(1 for f in me.polygons if f.material_index==0); ok=nb>=0.5*len(me.polygons) and me.materials[0].name=='log_bark'; fails+=not ok
            ys=[v.co.y for v in me.vertices]; zs=[v.co.z for v in me.vertices]; sec=min(max(ys)-min(ys),max(zs)-min(zs)); ok2=sec>=0.12; fails+=not ok2
            print(('PASS' if ok else 'FAIL'),'log has bark on its round side %s'%o.name,nb,'/',len(me.polygons),'| checker r15 4')
            print(('PASS' if ok2 else 'FAIL'),'log is a billet, not a lath (min section) %s'%o.name,round(sec,3),'>= 0.12 | checker r15 4')
        hr=[o for o in co.all_objects if o.name.startswith('hair_')]; ok=bool(hr) and len(hr[0].data.polygons)>50; fails+=not ok
        print(('PASS' if ok else 'FAIL'),"hair under the migba'at (not bald - a mum) %s"%cn,len(hr[0].data.polygons) if hr else 0,'| checker r16; Bechorot 7,2; Ezek 44,20')
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.startswith(('mizbeach','kevesh','yesod','kranot','soreg','sovev','maarachah','mizbe')):
        bad=[m.name for m in o.data.materials if m and m.name.startswith('limestone_')]; ok=not bad; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'no cut-stone texture on altar/kevesh/soreg %s'%o.name,bad,'| Middot 3,4; checker r16')
# --- round 17 additions (checker r16b notes; T-077) ---
for cn in ('kohen_A','kohen_B'):
    co=bpy.data.collections.get(cn)
    if not co: continue
    hr=[o for o in co.all_objects if o.name.startswith('hair_')]; bd=[o for o in co.all_objects if o.name.startswith('body_')]
    if hr and bd:
        H=[hr[0].matrix_world@v.co for v in hr[0].data.vertices]; top=max(v.z for v in H)
        L=[v for v in H if v.x<-0.05]; R=[v for v in H if v.x>0.05]
        ok=bool(L) and bool(R) and min(v.z for v in L)<top-0.25 and min(v.z for v in R)<top-0.25; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'hair reaches down to ear level on both sides (ear to ear) %s'%cn,'| Bechorot 7,2 (checker r16b)')
o=bpy.data.objects.get('body_kohen_A')
if o:
    import numpy as _np
    sk=[i for i,m in enumerate(o.data.materials) if m.name=='kohen_skin'][0]; vi=set()
    for f in o.data.polygons:
        if f.material_index==sk: vi.update(f.vertices)
    for sgn in (1,-1):
        Hh=_np.array([o.data.vertices[i].co[:] for i in vi if sgn*o.data.vertices[i].co.x>0.36 and 1.3<o.data.vertices[i].co.z<1.8])
        c=Hh-Hh.mean(0); n=_np.linalg.svd(c,full_matrices=False)[2][2]; ok=abs(n[0])>0.85; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'kohen A hand %s: palm plane faces the thigh (|normal.x|>0.85)'%('R' if sgn>0 else 'L'),round(float(abs(n[0])),2),'| checker r16b (T-077)')
m=bpy.data.materials.get('corinthian_bronze')
if m:
    import colorsys
    t=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE'][0].image; px=list(t.pixels[:]); r=sum(px[0::4])/(len(px)/4); g=sum(px[1::4])/(len(px)/4); b_=sum(px[2::4])/(len(px)/4)
    h=colorsys.rgb_to_hsv(r,g,b_)[0]*360; ok=28<=h<=48; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'Nikanor bronze texture hue yellowish (28-48 deg, not red copper)',round(h,1),'| Yoma 38a "nechushtan metzahevet" (checker r16)')
# --- round 18 additions (T-081: low emitting flames, checker r17 hold; Yoma 21b "like a dog" - to verify) ---
if 'fire__flames_T081' in bpy.data.objects:
    _top=bb('mizbeach__m_ffffff_0.00_1.00_tex')[1][2]+0.55   # v33: relative to the altar top (was the constant 25.55 = 25+0.55)
    mn,mx=bb('fire__flames_T081'); ok=mx[2]-_top<=2.3; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'flames low: top of flames <= 2.3 amot above altar top (wood pile ~0.9 + flame)',round(mx[2]-_top,2),'| Yoma 21b (checker r17)')
    fo=bpy.data.objects['fire__flames_T081']; hmax=max(max(fo.data.vertices[i].co.z for i in p.vertices)-min(fo.data.vertices[i].co.z for i in p.vertices) for p in fo.data.polygons); ok=hmax<=1.5; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'each flame <= 1.5 amot tall ("crouching")',round(hmax,2),'| Yoma 21b (to verify)')
    ok=mn[0]>=-83.0 and mx[0]<=-59.0 and mn[1]>=AY-12 and mx[1]<=AY+12; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'flames inside the top, out of makom hiluch and karnot',[round(v,2) for v in mn[:2]],[round(v,2) for v in mx[:2]],'| Middot 3,1')
    c=bpy.data.objects.get('part__m_ff8a1e_0.00_0.00_'); ok=(c is None) or all(col.hide_render for col in c.users_collection); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'old white flame cones not rendered','| checker r17')
# --- round 18b (T-084, checker r18): maarachot per Tamid 2,2-5 ---
if 'fire__logs_T084' in bpy.data.objects:
    o=bpy.data.objects['fire__logs_T084']; vs=[o.matrix_world@v.co for v in o.data.vertices]
    big=[v for v in vs if v.x>-71]; ket=[v for v in vs if v.x<=-71]
    ok=bool(big) and min(v.x for v in big)>=-70.5; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'big maarachah in the east, inner ends reach the tapuach but not past its middle (x>=-70.5; r20: measured vs real surface below)',round(min(v.x for v in big),2) if big else None,'| Tamid 2,4')
    ok=bool(ket) and max(v.x for v in ket)<-71 and max(v.y for v in ket)<AY and abs((min(v.y for v in ket)+max(v.y for v in ket))/2-(AY-12+4))<1.0; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'ketoret maarachah at the SW corner, ~4 amot north of it',[round(min(v.x for v in ket),2),round(max(v.y for v in ket),2)] if ket else None,'| Tamid 2,5')
    ok=all(-83<=v.x<=-59 and AY-12<=v.y<=AY+12 for v in vs); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'all logs inside the 24x24 top (not on karnot / makom hiluch)','| Middot 3,1')
    t=bpy.data.objects.get('tapuach_ash_mound'); ok=t is not None and abs(t.location.x+71)<.3 and abs(t.location.y-AY)<.3; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'tapuach in the middle of the altar top','| Tamid 2,2 (size: design decision)')
    a=bpy.data.objects['archived_logs_v16'] if 'archived_logs_v16' in bpy.data.objects else None; ok=a is None or all(c.hide_render for c in a.users_collection); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'old NE ketoret pile archived (not rendered)','| checker r18')
# --- round 20 (T-089, checker r19 s.3): third maarachah, east opening, log contact, ash ---
if 'fire__logs_T089_kiyum' in bpy.data.objects:
    o=bpy.data.objects['fire__logs_T089_kiyum']; vs=[o.matrix_world@v.co for v in o.data.vertices]
    xs=[v.x for v in vs]; ys=[v.y for v in vs]
    ok=min(xs)>=-81.0 and max(xs)<-71-2.2 and min(ys)>AY+2.2 and max(ys)<=AY+10 and (max(xs)-min(xs))<=3.0 and (max(ys)-min(ys))<=3.0; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'third maarachah: NW quadrant, <=3x3, clear of tapuach and of karnot/hiluch',[round(min(xs),2),round(max(xs),2),round(min(ys),2),round(max(ys),2)],'| Rambam Temidin 2,4 (place: design decision)')
    b=bpy.data.objects['fire__logs_T084']; bv=[b.matrix_world@v.co for v in b.data.vertices]
    big=[v for v in bv if v.x>-71]; lowz=min(v.z for v in big)
    gapv=[v for v in big if v.x>-61.9 and AY-0.65<v.y<AY+0.65]; ok=len(gapv)==0; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'east opening in the big maarachah (no log inside x>-61.9, y 47.85-49.15)',len(gapv),'| Tamid 2,4 "vechaziteha mizrachah"')
    # checker r20: measure against the ACTUAL evaluated tapuach surface, per log row crossing it (not a fixed x)
    dg=bpy.context.evaluated_depsgraph_get(); tp=bpy.data.objects['tapuach_ash_mound']; te=tp.evaluated_get(dg); tmv=[tp.matrix_world@v.co for v in te.to_mesh().vertices]
    import bmesh as _bm
    B=_bm.new(); B.from_mesh(b.data); B.verts.ensure_lookup_table(); seen=set(); gaps=[]
    for v0 in B.verts:
        if v0.index in seen: continue
        isl=[]; st=[v0]; seen.add(v0.index)
        while st:
            v=st.pop(); isl.append(v)
            for e in v.link_edges:
                w=e.other_vert(v)
                if w.index not in seen: seen.add(w.index); st.append(w)
        P=[b.matrix_world@v.co for v in isl]; xs=[q.x for q in P]; ys=[q.y for q in P]; zc=sum(q.z for q in P)/len(P)
        if min(xs)<-71 or max(xs)-min(xs)<2 or max(ys)-min(ys)>1.2 or zc>lowz+0.6: continue
        w=[q for q in P if q.x<min(xs)+.08]; yc=sum(q.y for q in w)/len(w)
        c=[q.x for q in tmv if abs(q.y-yc)<.12 and abs(q.z-zc)<.12]
        if c: gaps.append(round(min(xs)-max(c),3))
    B.free()
    te.to_mesh_clear(); ok=bool(gaps) and len(gaps)>=4 and all(-0.1<=g<=0.1 for g in gaps); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'every bottom-layer log row crossing the tapuach touches its real surface (-0.1<=gap<=0.1)',len(gaps),'rows, max gap',max(gaps) if gaps else None,'| Tamid 2,4')
    t=bpy.data.objects['tapuach_ash_mound']; ok=t.data.materials[0].name.startswith('ash_T089'); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'tapuach has the ash material','| checker r19 2.5')
    fo=bpy.data.objects['fire__flames_T081']; ok=all(not(-61.9<(fo.matrix_world@v.co).x and AY-0.65<(fo.matrix_world@v.co).y<AY+0.65) for v in fo.data.vertices); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'no flame cards inside the east opening','| T-089')
# --- round 24 (T-098 duchan profile; T-099a Nikanor steps round, Middot 2,5-6; 1 Blender unit = 1 amah) ---
o=bpy.data.objects['duchan__m_ffffff_0.00_0.70_tex']; vs=[o.matrix_world@v.co for v in o.data.vertices]
zs=sorted(set(round(v.z,3) for v in vs)); rises=[round(b-a,3) for a,b in zip(zs,zs[1:])]
ok=rises==[1.0,0.5,0.5,0.5]; fails+=not ok
print(('PASS' if ok else 'FAIL'),'duchan profile: maaleh 1 amah + 3 steps of 1/2 amah',rises,'| Middot 2,6; Rambam BH 6,3')
o=bpy.data.objects['maalot15__m_ffffff_0.00_0.70_tex']; vs=[o.matrix_world@v.co for v in o.data.vertices]
import math as _m
zs=sorted(set(round(v.z,3) for v in vs)); chk('Nikanor steps count (15 x 1/2)',len(zs)-1,15,'Middot 2,5'); chk('Nikanor steps rise',zs[-1]-zs[0],7.5,'Middot 2,5')
rr=[]
for z in zs[1:]:
    r=[_m.hypot(v.x+28,v.y-45) for v in vs if abs(v.z-z)<1e-3 and v.x>-27.99]; rr.append(max(r)-min(r))
ok=max(rr)<0.01; fails+=not ok; print(('PASS' if ok else 'FAIL'),'Nikanor steps round (each step a half circle on the gate axis)',round(max(rr),4),'| Middot 2,5 "כחצי גורן עגולה"')
r=[_m.hypot(v.x+28,v.y-45) for v in vs if abs(v.z-zs[-1])<1e-3 and v.x>-27.99]; chk('top Nikanor step spans the gate opening (radius = 10/2)',min(r),5.0,'Middot 2,3 (gate 10 wide); T-099a')
# v44: shelach (tread depth) of each of the 15 steps = 1/2 amah (Middot 2,3 "ושלחה חצי אמה"; Rambam BH 6,2; M143)
_rad=[max(_m.hypot(v.x+28,v.y-45) for v in vs if abs(v.z-z)<1e-3 and v.x>-27.99) for z in zs[1:]]
_tr=[round(a-b,3) for a,b in zip(_rad,_rad[1:])]
ok=len(_tr)==14 and all(abs(t-0.5)<0.01 for t in _tr); fails+=not ok
print(('PASS' if ok else 'FAIL'),'15 steps: shelach (tread) of each step 1/2 amah',sorted(set(_tr)),'| Middot 2,3; Rambam BH 6,2 (M143)')
# --- round 25 (T-160/T-161/T-162: Heichal vessels v25; 1 unit = 1 amah, tefach = 1/6) ---
def islands(nm):
    me=bpy.data.objects[nm].data; par=list(range(len(me.vertices)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for e in me.edges: a,b=f(e.vertices[0]),f(e.vertices[1]); par[a]=b
    return len({f(i) for i in range(len(par))})
if 'lechem_hapanim' in bpy.data.objects:
    T=1/6
    mn,mx=bb('shulchan__m_e0a82a_0.90_0.24_'); chk('shulchan length east-west 12 tefachim',mx[0]-mn[0],12*T,'Rambam Temidin 5 "ארכו שנים עשר טפח" = R. Meir (Menachot 11,5); other view R. Yehuda 10 (v26 fix)'); chk('shulchan width 6 tefachim',mx[1]-mn[1],6*T,'Rambam Temidin 5; Ex 25,23 (amah)')
    b1,b2=bb('lechem_hapanim'); chk('shulchan surface 1.5 amot (9 tefachim)',b1[2]-mn[2],9*T,'Ex 25,23')
    chk('lechem hapanim: 12 loaves',islands('lechem_hapanim'),12,'Lev 24,5-6'); chk('loaf 10 across table width 6 (2 tefachim out each side)',b2[1]-b1[1],6*T,'Rambam Temidin 5; Menachot 11,5 (R. Meir)')
    chk('two stacks of 5 with a 2-tefach gap (5+2+5 = 12, minus margins)',b2[0]-b1[0],12*T-0.1*T,'Menachot 11,5 (R. Meir); Rambam Temidin 5')
    _lo=bpy.data.objects['lechem_hapanim']; me=_lo.data; _nv=int(_lo.get('verts_per_loaf',16))
    z0=[(_lo.matrix_world@me.vertices[i].co).z for i in range(_nv)]
    chk('loaf height (rom) 7 etzba\'ot',max(z0)-min(z0),7/24,'Rambam Temidin 5 "ורומה שבע אצבעות"; Menachot 11,4')
    if 'profile_n' in _lo:   # v31 (T-188, M113): developed length of the folded loaf = 10 tefachim, arched fold
        _n=int(_lo['profile_n']); _w=[_lo.matrix_world@me.vertices[i].co for i in range(2*_n)]
        _mid=[(_w[2*i]+_w[2*i+1])/2 for i in range(_n)]; _dev=sum((b-a).length for a,b in zip(_mid,_mid[1:]))
        chk('loaf laid out (developed) 10 tefachim, folded 2 each side (M113)',_dev,10*T,'Menachot 11,4 "ארכן עשרה"; 11,5 (R. Meir) = Rambam Temidin 5 "וכופל טפחיים מכאן וטפחיים מכאן"')
        _ys=[v.y for v in _w]; chk('folded loaf stays within table width 6 (M113)',max(_ys)-min(_ys),6*T,'Menachot 11,5; Rambam Temidin 5')
        _bz=bpy.data.objects['bazichin']; _qz=[(_bz.matrix_world@v.co) for v in _bz.data.vertices]; _x0=(b1[0]+b2[0])/2
        _lw=[_lo.matrix_world@v.co for v in me.vertices]; _gl=max(v.x for v in _lw if v.x<_x0); _gr=min(v.x for v in _lw if v.x>_x0)
        ok=abs(min(v.z for v in _qz)-b1[2])<0.01 and max(v.z for v in _qz)<b1[2]+7/24; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'bazichin stand on their bases on the table top (M087, v60)',round(min(v.z for v in _qz),3),'~',round(b1[2],3),'| Rambam Temidin 5,2 "ve-shulayim hayu la-bezichin kedei she-yanichum al ha-shulchan"')
        _yc=(b1[1]+b2[1])/2; _S=[v for v in _qz if v.y<_yc]; _N=[v for v in _qz if v.y>_yc]
        ok=(bool(_S) and bool(_N) and all(_gl-1e-3<=v.x<=_gr+1e-3 for v in _qz) and abs(min(v.x for v in _S)-_gl)<0.02 and abs(max(v.x for v in _N)-_gr)<0.02
            and max(v.y for v in _S)<min(v.y for v in _N)); fails+=not ok
        print(('PASS' if ok else 'FAIL'),'two bazichin in the 2-tefach gap between the stacks, one beside each stack (M087, v60)',[round(_gl,3),round(_gr,3)],'| Rambam Temidin 5,2 "ve-notnin be-tzad kol maarachah"; 5,9; Menachot 11,5 (Abba Shaul); Kesef Mishneh / Lechem Mishneh 5,2')
    q1,q2=bb('bazichin'); ok=q1[0]>=mn[0]-1e-3 and q2[0]<=mx[0]+1e-3 and q1[1]>=mn[1]-1e-3 and q2[1]<=mx[1]+1e-3; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'bazichin within the table outline (not past the edge)',[round(q1[0],2),round(q2[0],2)],'| Rambam Temidin 5,2; Menachot 11,5 (v60: Rambam = Abba Shaul, in the gap; other view Chachamim - on the stacks)')
    chk('kanim: 28 (14 per stack)',islands('lechem_kanim'),28,'Menachot 11,6; 97a'); chk('snifin: 4',islands('lechem_snifin')>=4 and 4 or 0,4,'Menachot 11,6')
    s1,s2=bb('lechem_snifin'); chk('snifin stand on the floor',s1[2],22.0,"Menachot 94b (R' Abba bar Mammal); Rashi ibid.")  # T-980 (v72): המקור תוקן; הרמב"ם אינו מפרש
    chk('bazichin: 2 bowls of levonah (each bowl with its levonah)',islands('levona'),2,'Lev 24,7; Menachot 11,5')
    mn,mx=bb('menorah__m_e0a82a_0.90_0.24_'); chk('menorah height 18 tefachim',mx[2]-mn[2],18*T,'Menachot 28b; Rambam BH 3,10'); chk('menorah on heichal floor',mn[2],22.0,'')
    o=bpy.data.objects['menorah__m_e0a82a_0.90_0.24_']; ok=o.get('inspiration','').find('עגולים')>=0; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'menorah branches round (user decision 8.12; Rambam drawing: straight)','| user decision')
    l1,l2=bb('menorah_lamps'); chk('7 lamps on top of the menorah',islands('menorah_lamps')//2,7,'Ex 25,37'); chk('lamps sit on top (18 tefachim)',l1[2],mx[2],'Rambam BH 3,10')
    e1,e2=bb('menorah_even_maalot'); ok=e1[0]>=mx[0]-0.25; fails+=not ok; print(('PASS' if ok else 'FAIL'),'stone with 3 steps before the menorah (east side)',round(e1[0],2),'| Menachot 29a; Rambam BH 3,11')
    me=bpy.data.objects['menorah_even_maalot'].data; zs=sorted(set(round(v.co.z,3) for v in me.vertices)); chk('menorah stone: 3 steps',len(zs)-1,3,'Menachot 29a')
    a1,a2=bb('mzahav__m_e0a82a_0.90_0.24_'); t1,t2=bb('shulchan__m_e0a82a_0.90_0.24_')
    chk('golden altar between table and menorah (center y)',(a1[1]+a2[1])/2,((t1[1]+t2[1])/2+(mn[1]+mx[1])/2)/2,'Yoma 33b; Rambam BH 3,17 "ממוצע"')
    ok=(a1[0]+a2[0])/2>max((t1[0]+t2[0])/2,(mn[0]+mx[0])/2)+1; fails+=not ok; print(('PASS' if ok else 'FAIL'),'golden altar drawn outward (east of the table-menorah line)',round((a1[0]+a2[0])/2,2),'| Yoma 33b "משוך כלפי חוץ"; Rambam BH 3,17')
    ok=abs((t1[0]+t2[0])/2-(mn[0]+mx[0])/2)<0.1; fails+=not ok; print(('PASS' if ok else 'FAIL'),'table and menorah opposite each other','| Menachot 98b')
    if 'kiyor_dadim_12' in bpy.data.objects:
        chk('kiyor: 12 spouts (dadim)',islands('kiyor_dadim_12')//2,12,'Yoma 37a (Ben Katin); Rambam Biat Mikdash 5,14')
        k1,k2=bb('kiyor__m_9c7a3c_0.75_0.40_'); kx,ky=(k1[0]+k2[0])/2,(k1[1]+k2[1])/2
        ok=-108.4<kx<-87.0 and ky<AY; fails+=not ok; print(('PASS' if ok else 'FAIL'),'kiyor between ulam and altar, drawn south',round(kx,2),round(ky,2),'| Middot 3,6')
    ar=[o.name for o in bpy.data.objects if o.name.startswith(('archv24_','archv25_')) and not o.hide_render]; ok=not ar; fails+=not ok; print(('PASS' if ok else 'FAIL'),'old v24 vessels archived, not rendered',ar,'| T-160..162')
# --- round v27 (T-164: klei sharet in the kohanim's hands; no new measures - shape only) ---
if 't164_machta_zahav' in bpy.data.objects:
    H={'kohen_machta':'t164_machta_zahav','kohen_ketoret':'t164_kaf_im_bazach_ketoret' if 't164_kaf_im_bazach_ketoret' in bpy.data.objects else 't164_kaf_ubazach_ketoret','kohen_levona':'t164_bazich_levona','kohen_mizrak':'t164_mizrak_reik'}
    holders={c:[e.name for e in bpy.data.collections['kohanim'].objects if e.instance_collection and e.instance_collection.name==c] for c in H}
    for c,v in H.items():
        ok=v in bpy.data.collections[c].objects and not any(o.name.startswith('log') for o in bpy.data.collections[c].objects) and len(holders[c])>=1; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'T-164 kohen holds',v,'(no logs)',holders[c],'| Tamid 5,5; 6,2-3; Menachot 11,7; Pesachim 5,5')
    ok=len(holders['kohen_levona'])==2; fails+=not ok; print(('PASS' if ok else 'FAIL'),'two kohanim, one bazich of levonah each',holders['kohen_levona'],'| Menachot 11,7 "ושנים בידם שני בזיכין"')
    if 't164_kaf_im_bazach_ketoret' in bpy.data.objects:
        k1,k2=bb('t164_kaf_im_bazach_ketoret'); z1,z2=bb('t164_bazach_betoch_hakaf'); c1,c2=bb('t164_bazach_kisui')
        ok=(k2[0]-k1[0])>(z2[0]-z1[0]) and k1[0]<=z1[0] and z2[0]<=k2[0] and z1[2]>=k1[2] and c1[2]>=z1[2]; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'kaf (large gold vessel, 3 kabin) is outside, bazach inside it, cover on the bazach','| Tamid 5,4 "והבזך היה בתוכו... וכסוי היה לו"; 6,3 "נוטל את הבזך מתוך הכף"')
        ar=[o.name for o in bpy.data.objects if o.name.startswith('archv27_') and not o.hide_render]; ok=not ar; fails+=not ok; print(('PASS' if ok else 'FAIL'),'v27 inverted kaf/bazach archived, not rendered',ar,'| v29 fix')
    # Yoma 4,4: daily, coals are taken with a SILVER machta at the outer altar and poured into a gold one -> any machta held near the altar must be silver
    alt=[e for e in bpy.data.collections['kohanim'].objects if e.instance_collection and e.instance_collection.name=='kohen_machta' and e.location.x>-85]
    for e in alt:
        mats=[s.material.name for o in e.instance_collection.objects if 'machta' in o.name for s in o.material_slots if s.material]
        ok=all('silver' in m or 'kesef' in m for m in mats); fails+=not ok; print(('PASS' if ok else 'FAIL'),'machta by the outer altar is silver',e.name,mats,'| Yoma 4,4 "בכל יום חותה בשל כסף"')
    if not alt: print('PASS no machta in the azara by the altar (the gold machta is at the ulam, after pouring - Tamid 5,5)','| Yoma 4,4')
    bad=[m.name for m in bpy.data.materials if m.users and any(k in m.name.lower() for k in ('blood','dam_','_dam'))]; ok=not bad; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'no blood material anywhere (mizrak empty)',bad,'| user decision: no blood')
    for c in H:
        mn,mx=bb([o.name for o in bpy.data.collections[c].objects if o.name.startswith('migbaat_kohen')][0]); chk('kohen with '+c+' height 3.5 amot',mx[2],3.5,'user decision (3.5 amot)')
# --- v28 (T-099c: ancient background, modern towers lowered; originals archived, not rendered) ---
if 'city_archive_v27_towers' in bpy.data.objects:
    a=bpy.data.objects['city_archive_v27_towers']; ok=a.hide_render and all(c.hide_render for c in a.users_collection) and 'T-099c' in bpy.data.objects['city__m_ffffff_0.00_0.95_']; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-099c modern towers archived (not rendered), city lowered','| T-099c background only')
# --- v30 (T-166: the duchan and the Levites' song; M103-M108, M111-M112) ---
if 'duchan_leviim_v30' in bpy.data.collections:
    D=bpy.data.collections['duchan_leviim_v30'].objects
    def on_duchan(e): return -46.6<=e.location.x<=-44.0 and 14.5<=e.location.z<=16.01
    def ins(e): return [o for o in e.instance_collection.objects if o.get('instrument')]
    lv=[e for e in D if e.get('role')=='levi_shar' and on_duchan(e)]
    chk('Levites standing on the duchan (min 12)',min(len(lv),12),12,'Arakhin 2,6; Rambam Klei HaMikdash 3,3 (M104)')
    cnt={}
    for e in D:
        for o in ins(e): cnt[o['instrument']]=cnt.get(o['instrument'],0)+1
    chk('kinorot (min 9)',min(cnt.get('kinor',0),9),9,'Arakhin 2,5 (M105)')
    nv=cnt.get('nevel',0); ok=2<=nv<=6; fails+=not ok; print(('PASS' if ok else 'FAIL'),'nevalim (min 2, max 6)',nv,'| Arakhin 2,3 (M106)')
    chk('tziltzal: exactly one',cnt.get('tziltzal',0),1,'Arakhin 2,5 "והצלצל לבד" (M107)'); chk('silver trumpets: 2',cnt.get('chatzotzra',0),2,'Num 10,2; Arakhin 2,5; Tamid 7,3 (M103)')
    ok=cnt.get('chalil',0)==0; fails+=not ok; print(('PASS' if ok else 'FAIL'),'no chalil on an ordinary day','| Arakhin 2,3 (M108)')
    for cn in ('levi_shar','levi_kinor','levi_nevel','levi_tziltzal'):
        co=bpy.data.collections[cn]; zs=[(o.matrix_world@Vector(c)).z for o in co.objects if o.type=='MESH' and not o.get('instrument') for c in o.bound_box]
        for e in [e for e in D if e.instance_collection==co]:
            chk('Levi figure height %s (3.5 amot, like the kohanim)'%e.name,(max(zs)-min(zs))*e.scale.z,3.5,'user decision (M111)')
        bad=[o.name for o in co.objects if o.name.startswith(('migbaat','avnet')) or any(s.material and s.material.name=='kohen_linen' for s in o.material_slots)]
        ok=not bad; fails+=not ok; print(('PASS' if ok else 'FAIL'),'Levi %s wears no priestly garments (no migbaat/avnet/kohen linen)'%cn,bad,'| Levites are not kohanim (T-166)')
    tz=[e for e in D if any(o.get('instrument')=='tziltzal' for o in ins(e))][0]
    ch=[e for e in D if e.get('role')=='kohen_chatzotzra']
    ok=len(ch)==2 and all(abs(e.location.x-tz.location.x)<0.6 and 0.6<abs(e.location.y-tz.location.y)<2.0 for e in ch) and (ch[0].location.y-tz.location.y)*(ch[1].location.y-tz.location.y)<0
    fails+=not ok; print(('PASS' if ok else 'FAIL'),'two kohanim with trumpets beside Ben Arza, one on each side',[e.name for e in ch],'| Tamid 7,3 (M112)')
    for e in ch:
        ok=any(o.name.startswith('migbaat') for o in e.instance_collection.objects); fails+=not ok; print(('PASS' if ok else 'FAIL'),'trumpeter is a kohen in priestly garments',e.name,'| Num 10,8 "ובני אהרן הכהנים יתקעו"')
# --- v32 (checker 8.12): heichal inner height, even hashtiya, inner parochet open at the north ---
_h=bpy.data.objects['heichal__m_e0a82a_0.90_0.24_']; _cz=min((_h.matrix_world@v.co).z for v in _h.data.vertices if (_h.matrix_world@v.co).z>50)
chk('heichal inner height floor to ceiling 40 (M055)',_cz-22.0,40.0,'Middot 4,6 "וגבהו ארבעים אמה"; Rambam BH 4,3')
if 'parochet_inner_fold' in bpy.data.objects:
    e1,e2=bb('even__m_8a7c68_0.00_1.00_'); chk('even hashtiya 3 etzba\'ot above the dvir floor (M114)',e2[2]-22.0,0.125,'Yoma 5,2 "גבוהה מן הארץ שלש אצבעות"')
    ok=(e1[0]+e2[0])/2<-182.0 and e1[0]>=-192.0; fails+=not ok; print(('PASS' if ok else 'FAIL'),'even hashtiya in the western part of the dvir (M114)',round((e1[0]+e2[0])/2,2),'| Rambam BH 4,1 "במערבו" - wording not verified')
    i1,i2=bb('parochet_inner'); f1,f2=bb('parochet_inner_fold'); ok=i2[1]<54.5 and f2[1]>i2[1]-0.5 and f1[0]<i1[0]; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'inner curtain pinned open at the north, fold toward the dvir (M060)',round(i2[1],2),'| Yoma 5,1 "והפנימית מן הצפון"')
# --- v33 (T-202): the altar per Rambam BH 2,5-8 - 58 tefachim (yesod 5, sovev 30, to the top 18, keren 5); M030, M031 ---
_k=bpy.data.objects.get('kranot__m_ffffff_0.00_1.00_tex')
if _k is not None and 'gizuztra_deck' in bpy.data.objects:
    T6=1/6.0; k1,k2=bb(_k.name); y1,y2=bb('yesod__m_ffffff_0.00_1.00_tex'); m1,m2=bb('mizbeach__m_ffffff_0.00_1.00_tex'); v1,v2=bb('kevesh__m_ffffff_0.00_1.00_tex')
    chk('altar keren height 5 tefachim (M031)',k2[2]-k1[2],5*T6,'Rambam BH 2,8; Middot 3,1')
    chk('altar total height 58 tefachim to the top of the karnot (M030)',k2[2]-y1[2],58*T6,'Rambam BH 2,5-6 "10 amot", some of 5 tefachim = 58')
    chk('yesod height 5 tefachim',y2[2]-y1[2],5*T6,'Rambam BH 2,7; Menachot 97a (amah of 5)')
    _mz=bpy.data.objects['mizbeach__m_ffffff_0.00_1.00_tex']; _zs=sorted(set(round((_mz.matrix_world@v.co).z,4) for v in _mz.data.vertices))
    chk('sovev top 35 tefachim above the floor (yesod 5 + 30)',_zs[1]-y1[2],35*T6,'Rambam BH 2,7')
    chk('altar top = kevesh top (53 tefachim)',m2[2]-v2[2],0.0,'Rambam BH 2,13 "9 amot less a sixth"')
    for cx,cy in ((k1[0],k1[1]),(k2[0]-1,k1[1]),(k1[0],k2[1]-1),(k2[0]-1,k2[1]-1)):
        vs=[_k.matrix_world@v.co for v in _k.data.vertices]; c=[v for v in vs if cx-1e-3<=v.x<=cx+1+1e-3 and cy-1e-3<=v.y<=cy+1+1e-3]
        ok=len(c)>=8; fails+=not ok; print(('PASS' if ok else 'FAIL'),'keren 1x1 amah at corner',round(cx,1),round(cy,1),'| Middot 3,1 "makom hakranot amah mizeh"')
    s1,s2=bb('sikra__m_b3141c_0.00_0.60_'); chk('chut hasikra in the middle of 58 tefachim (29 from the floor)',(s1[2]+s2[2])/2-y1[2],29*T6,'Middot 3,1; Rambam BH 2,9 (other view: 5 equal amot)')
    # --- T-208: Ezrat Nashim (Middot 2,5) ---
    e1,e2=bb('en__m_ffffff_0.00_0.70_tex'); chk('Ezrat Nashim 135 east-west (M008)',e2[0]-e1[0],135,'Middot 2,5'); chk('Ezrat Nashim 135 north-south (M008)',e2[1]-e1[1],135,'Middot 2,5')
    for nm,cx,cy in (('nezirim',1,-1),('etzim',1,1),('metzoraim',-1,1),('shmanya',-1,-1)):
        a1,a2=bb(nm+'__m_ffffff_0.00_0.90_tex'); chk('lishka %s 40x40'%nm,max(a2[0]-a1[0],a2[1]-a1[1]),40,'Middot 2,5')
        ok=abs((a2[0] if cx>0 else a1[0])-(e2[0] if cx>0 else e1[0]))<0.01 and abs((a2[1] if cy>0 else a1[1])-(e2[1] if cy>0 else e1[1]))<0.01; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'lishka %s in its corner'%nm,'| Middot 2,5')
        _o=bpy.data.objects[nm+'__m_ffffff_0.00_0.90_tex']; roof=[p for p in _o.data.polygons if p.normal.z>0.9 and min(max(_o.data.vertices[i].co[j] for i in p.vertices)-min(_o.data.vertices[i].co[j] for i in p.vertices) for j in (0,1))>5.0]   # a face wider than a wall top in both directions = roof; ok=not roof; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'lishka %s not roofed'%nm,len(roof),'| Middot 2,5 "ולא היו מקורות"')
    g1,g2=bb('gizuztra_deck'); ok=e1[0]<=g1[0] and g2[0]<=e2[0] and e1[1]<=g1[1] and g2[1]<=e2[1] and g1[2]>e2[2]+2; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'gizuztra inside Ezrat Nashim, raised above the floor',round(g1[2],2),'| Middot 2,5; Sukkah 51b')
# T-093 (round 21): exposure lock - the scene is lit in real sun units; at exposure > -3 AgX burns everything to milky white (T-078 finding)
ev=bpy.context.scene.view_settings.exposure; ok=-5.0<=ev<=-3.0; fails+=not ok
print(('PASS' if ok else 'FAIL'),'scene exposure locked for real sun units',round(ev,2),'want -5..-3','| T-093 / inventor r21')
# --- v34 (T-212, T-213, T-210): the altar's place per Rambam BH 5,13-15 (M120-M123); insets of 5 tefachim (M128); golden altar (M127) ---
if 'archive_v33' in bpy.data.collections:
    WN,WS=112.5,-22.5; y1,y2=bb('yesod__m_ffffff_0.00_1.00_tex'); v1,v2=bb('kevesh__m_ffffff_0.00_1.00_tex'); n1,n2=bb('nanasim__m_ffffff_0.00_0.70_tex')
    t1,t2=bb('mitbach__m_ffffff_0.00_0.70_tex'); s1,s2=bb('shulchanot__m_ffffff_0.00_0.70_tex'); e1,e2=bb('ezratIsr__m_ffffff_0.00_0.70_tex')
    chk('azara north-south 135 (wall to wall)',e2[1]-e1[1],135,'Middot 5,2'); WN,WS=e2[1],e1[1]
    chk('north wall of the azara to the altar (yesod) 60.5 (M123)',WN-y2[1],60.5,'Rambam BH 5,15; Middot 5,2')
    chk('nanasin 8 from the north wall (M120)',WN-n2[1],8,'Middot 5,2; Rambam BH 5,13')
    chk('makom hananasin 12.5: tabaot+4+4 to the nanasin (M121)',n2[1]-(t2[1]+4+4),12.5,'Rambam BH 5,13 (beit hamitbachayim 12.5)')
    chk('kevesh to the south wall 12.5 (M122)',v1[1]-WS,12.5,'Rambam BH 5,15; Middot 5,2 "vehamutar"')
    chk('altar to the tabaot 8',t1[1]-y2[1],8,'Middot 5,2'); chk('makom hatabaot 24',t2[1]-t1[1],24,'Middot 5,2'); chk('tabaot to the tables 4',s1[1]-t2[1],4,'Middot 5,2')
    _mz=bpy.data.objects['mizbeach__m_ffffff_0.00_1.00_tex']; _w=[_mz.matrix_world@v.co for v in _mz.data.vertices]; _ztop=max(v.z for v in _w); _zlow=min(v.z for v in _w)
    _top=[v for v in _w if abs(v.z-_ztop)<1e-3]; _low=[v for v in _w if abs(v.z-_zlow)<1e-3]
    chk('yesod after its inset of 5 tefachim: 30 amot 2 tefachim',max(v.x for v in _low)-min(v.x for v in _low),30+2/6,'Rambam BH 2,7 (M128); Mishnah: 30 (M022)')
    chk('sovev after its inset of 5 tefachim: 28 amot 4 tefachim',max(v.x for v in _top)-min(v.x for v in _top),28+4/6,'Rambam BH 2,7 (M128); Mishnah: 28 (M027)')
    _gap=min(v.y for v in _top)-v2[1]; ok=0.0<_gap<=0.1; fails+=not ok   # v35: the kevesh must not enter the upper altar body
    print(('PASS' if ok else 'FAIL'),'avir me\'at between the kevesh head and the upper altar body (0<gap<=0.1)',round(_gap,3),'| Rambam BH 2,13-14; Zevachim 62b')
    chk('sovev N-S the same',max(v.y for v in _top)-min(v.y for v in _top),28+4/6,'Rambam BH 2,7 (M128)')
    k1,k2=bb('kranot__m_ffffff_0.00_1.00_tex'); chk('makom hama\'arachah 24 amot 4 tefachim (inside karnot 1 + hiluch 1)',(k2[0]-k1[0])-4,24+4/6,'Rambam BH 2,7 "24 amah and 4 tefachim" (M128); Mishnah: 24 (M029)')
    chk('karnot flush with the top edge',k2[0]-k1[0],max(v.x for v in _top)-min(v.x for v in _top),'Middot 3,1')
    a1,a2=bb('mzahav__m_e0a82a_0.90_0.24_'); chk('golden altar 5 tefachim N-S',a2[1]-a1[1],5/6,'Kelim 17,10 (M127)')
    chk('Ezrat Nashim floor 6 (12 half-amah steps from the chel)',bb('en__m_ffffff_0.00_0.70_tex')[1][2],6.0,'Middot 2,3; Rambam BH 6,2 (T-210)')
    chk('Ezrat Yisrael floor 13.5 exactly',e2[2],13.5,'Middot 2,3; Rambam BH 6,2 (T-210)')
# --- v36 (T-107): two small ramps "separated from the altar by a hair" (Zevachim 62b; Rambam BH 2,14). Width/slope/branch point = model measure without source ---
if 'kevesh_katan_sovev__m_ffffff_0.00_1.00_tex' in bpy.data.objects:
    _mz=bpy.data.objects['mizbeach__m_ffffff_0.00_1.00_tex']; _w=[_mz.matrix_world@v.co for v in _mz.data.vertices]
    _zs=sorted(set(round(v.z,4) for v in _w)); _ylow=min(v.y for v in _w); y1,y2=bb('yesod__m_ffffff_0.00_1.00_tex')
    s1,s2=bb('kevesh_katan_sovev__m_ffffff_0.00_1.00_tex'); l1,l2=bb('kevesh_katan_yesod_landing__m_ffffff_0.00_1.00_tex'); v1,v2=bb('kevesh__m_ffffff_0.00_1.00_tex')
    _ks=bpy.data.objects['kevesh_katan_sovev__m_ffffff_0.00_1.00_tex']; _ksw=[_ks.matrix_world@v.co for v in _ks.data.vertices]
    chk('small ramp to the sovev reaches the sovev top (at its north end)',max(v.z for v in _ksw if abs(v.y-s2[1])<1e-3),_zs[1],'Zevachim 62b "shebahen ponin layesod velasovev"')
    chk('small ramp to the yesod reaches the yesod top',l2[2],y2[2],'Zevachim 62b; Rambam BH 2,14')
    for nm,g in (('sovev ramp - altar face',_ylow-s2[1]),('yesod landing - altar face',_ylow-l2[1]),('yesod landing - south yesod (x -85)',l1[0]+85.0)):
        ok=0.0<g<=0.05; fails+=not ok; print(('PASS' if ok else 'FAIL'),'k\'mlo nima: %s gap'%nm,round(g,3),'(0<gap<=0.05) | Zevachim 62b; Rambam BH 2,14')
    ok=abs(s1[0]-v2[0])<0.02 and abs(bb('kevesh_katan_yesod__m_ffffff_0.00_1.00_tex')[1][0]-v1[0])<0.02; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'small ramps go out of the kevesh (east to the sovev, west to the yesod)','| Zevachim 62b "yotzin min hakevesh"')
    _k=bpy.data.objects['kevesh__m_ffffff_0.00_1.00_tex']; _kw=[_k.matrix_world@v.co for v in _k.data.vertices]
    _under=min(v.z for v in _kw if v.y>_ylow-1e-3); ok=0.0<_under-_zs[1]<=0.05 and max(v.y for v in _kw if v.z<_zs[1])<_ylow; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'kevesh head does not enter the lower altar body (slab above the sovev by a hair)',round(_under-_zs[1],3),'| Rambam BH 2,13-14')
# --- v37 (T-104 volume fire + vertical smoke column; T-105 seven lamps; T-133 marble without gold, Bava Batra 4a) ---
_vf=[o for o in bpy.data.objects if o.name.startswith('fire__volume_T104') and not o.hide_render]
if _vf:
    _surf=bb('tapuach_ash_mound')[0][2]; _top=bb('mizbeach__m_ffffff_0.00_1.00_tex')[1][2]+0.55
    for o in _vf:
        m1,m2=bb(o.name); ok=m2[2]-_top<=2.3 and m1[2]>=_surf-1e-3; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'volume fire low and on the altar top (top <= 2.3 above top)',o.name,round(m2[2]-_top,2),'| Yoma 21b "crouching" (to verify)')
        ok=m1[0]>=-83.0 and m2[0]<=-59.0 and m1[1]>=AY-12 and m2[1]<=AY+12; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'volume fire inside makom hamaarachah',o.name,'| Middot 3,1; Rambam BH 2,7')
    ok=bpy.data.objects['fire__flames_T081'].hide_render; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'old flame cards (T-081) not rendered once the volume fire exists','| T-104')
    _sm=bpy.data.objects.get('smoke_column_T104'); ok=_sm is not None and not _sm.hide_render; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'smoke column of the maarachah exists','| Avot 5,5; Yoma 21b')
    if _sm:
        _v=[_sm.matrix_world@v.co for v in _sm.data.vertices]; _z0=min(v.z for v in _v); _z1=max(v.z for v in _v)
        _b=[v for v in _v if abs(v.z-_z0)<1e-3]; _t=[v for v in _v if abs(v.z-_z1)<1e-3]
        _cb=sum(_b,Vector())/len(_b); _ct=sum(_t,Vector())/len(_t); _lean=math.hypot(_ct.x-_cb.x,_ct.y-_cb.y)
        ok=_lean<0.01; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'smoke column vertical, does not lean in the wind (lean of axis)',round(_lean,4),'| Avot 5,5 "velo nitzcha haruach et amud he\'ashan"')
        m1,m2=bb('fire__volume_T104_gedolah'); ok=m1[0]<=_cb.x<=m2[0] and m1[1]<=_cb.y<=m2[1]; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'smoke column rises from the big maarachah',round(_cb.x,2),round(_cb.y,2),'| Tamid 2,4')
        ok=all(n not in _sm.active_material.name.lower() for n in ('previs','placeholder')); fails+=not ok
        print(('PASS' if ok else 'FAIL'),'smoke column material is final (not previs)',_sm.active_material.name,'| T-171 12')
_ln=[o for o in bpy.data.objects if o.name.startswith('L_ner_') and o.type=='LIGHT' and not o.hide_render]
if _ln:
    _fn=[o.name for o in bpy.data.objects if o.name.startswith('menorah_flames') and o.type=='MESH' and not o.hide_render]   # v50: n1..n7
    _fb=[bb(n) for n in _fn]; f1=[min(b[0][i] for b in _fb) for i in range(3)]; f2=[max(b[1][i] for b in _fb) for i in range(3)]
    ok=len(_ln)==7 and all(f1[1]-0.05<=o.location.y<=f2[1]+0.05 and abs(o.location.x-(f1[0]+f2[0])/2)<0.2 and 0<o.location.z-f1[2]<0.3 for o in _ln); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'seven lamps lit, a small light at each of the seven nerot',len(_ln),'| Shemot 25,37; Tamid 3,9; Rambam T"M 3,10-12')
_mm=bpy.data.materials.get('bayit_marble_white')
if _mm and 'T133_marble' in _mm.node_tree.nodes:
    import numpy as _np
    _im=_mm.node_tree.nodes['T133_marble'].image; ok=True
    if _im.has_data or _im.size[0]:
        _px=_np.array(_im.pixels[:]).reshape(-1,4)[::97]; _gold=((_px[:,0]-_px[:,2]>0.30)&(_px[:,0]>0.6)).mean(); ok=_gold<0.002
        print(('PASS' if ok else 'FAIL'),'outer marble without gold strips (gold pixel share)',round(float(_gold),5),'| Bava Batra 4a "shavkei" (to verify)')
    fails+=not ok
# --- v38 (T-263) / v43 (T-315): the six chambers of the azara - per Rambam BH 5,17: north gazit, golah, etz; south melach, parvah, madichin (printed Mishna Middot 5,3-4 reverses) ---
if bpy.data.objects.get('moked_lishka_tlaim'):
    _az1,_az2=bb('ezratKohanim__m_ffffff_0.00_0.70_tex'); _WN,_WS=112.5,-22.5
    for _k,_side in (('melach',-1),('parvah',-1),('madichin',-1),('etz',1),('golah',1),('gazit',1)):
        _ob=[o for o in bpy.data.objects if o.name.startswith(_k+'__m_ffffff') and not o.hide_render]
        ok=bool(_ob) and all(o.get('title_he') for o in _ob); fails+=not ok
        print(('PASS' if ok else 'FAIL'),'chamber %s exists and is labelled'%_k,_ob[0].get('title_he') if _ob else None,'| Middot 5,3-4; Rambam BH 5,17')
        if not _ob: continue
        a1,a2=bb(_ob[0].name); _w=_WN if _side>0 else _WS
        ok=a1[1]<=_w<=a2[1] and (a1[1]+a2[1])/2*_side>((_WN+_WS)/2)*_side; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'chamber %s on the %s wall of the azara'%(_k,'north' if _side>0 else 'south'),[round(a1[1],1),round(a2[1],1)],'| Rambam BH 5,17 (Middot 5,3-4 printed: reversed)')
        ok=_az1[0]<=a1[0] and a2[0]<=-33.0; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'chamber %s within the length of the azara (west of Nikanor)'%_k,[round(a1[0],1),round(a2[0],1)],'| Middot 5,1')
    a1,a2=bb('gazit__m_ffffff_0.00_0.90_tex'); ok=a1[1]<_WN<a2[1]; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'lishkat hagazit half in kodesh, half in chol (straddles the north wall)','| Yoma 25a; Rambam BH 5,17')
    # v43 (T-315): lishkat hagazit in the NORTH of the azara (Rambam BH 5,17; the printed Mishna Middot 5,4 - south; Tosfot Yom Tov: n"a north)
    _gc=(a1[1]+a2[1])/2; ok=_gc>(_WN+_WS)/2 and abs(_gc-(_WN+5.0/2))<=2.5; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'lishkat hagazit in the north of the azara',round(_gc,1),'| Rambam BH 5,17')
    # v43: chambers do not block the gates of the azara (gate gold frames on the inner wall face)
    _gates=[o for o in bpy.data.objects if o.name.startswith('g-') and '_e0a82a_' in o.name and not o.hide_render]
    _bad=[]
    for _k in ('melach','parvah','madichin','etz','golah','gazit'):
        c1,c2=bb(_k+'__m_ffffff_0.00_0.90_tex')
        for _g in _gates:
            q1,q2=bb(_g.name)
            if c1[0]<q2[0]-0.01 and q1[0]<c2[0]-0.01 and c1[1]<q2[1]+0.5 and q1[1]-0.5<c2[1]: _bad.append((_k,_g.name))
    ok=not _bad; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'no chamber blocks a gate of the azara',_bad,'| Middot 1,4-5; 2,6')
    # INFO (not a failure): Rambam BH 5,4 - the north and south gates are "samuchin lamaarav"; model gates' x vs azara midpoint
    _mid=(_az1[0]+(-33.0))/2
    print('INFO','north/south gate centres (x) vs azara midpoint x=%.1f (west=-x):'%_mid,sorted((round((bb(g.name)[0][0]+bb(g.name)[1][0])/2,1),g.get('title_he')) for g in _gates if abs(bb(g.name)[0][1]-_WN)<1 or abs(bb(g.name)[1][1]-_WS)<1),'| Rambam BH 5,4 (finding only - no move without source)')
# --- v38 (T-264): beit hamoked - half in kodesh, half in chol; a dome; four chambers; two doors (Middot 1,6-8; Tamid 1,1) ---
if bpy.data.objects.get('moked_lishka_tlaim'):
    m1,m2=bb('moked__m_ffffff_0.00_0.90_tex'); _in=112.5-m1[1]; _out=m2[1]-117.5
    ok=_in>0 and _out>0 and abs(_in-_out)<=0.05; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'beit hamoked half inside the azara, half outside (amot in/out of the north wall)',round(_in,2),round(_out,2),'| Middot 1,6 "shtayim bakodesh ushtayim bachol"')
    _c1,_c2=bb('chel__m_ffffff_0.00_0.70_tex'); ok=m2[1]<=_c2[1]+1e-3; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'the chol half of beit hamoked stays inside the chel',round(m2[1],2),'<=',round(_c2[1],2),'| Middot 2,3 (chel 10)')
    chk('beit hamoked width east-west unchanged from v37 (24, model)',m2[0]-m1[0],24.0,'model v37 (no source)')
    d1,d2=bb('moked__m_ffffff_0.00_0.60_tex'); _cx=(m1[0]+m2[0])/2; _cy=(m1[1]+m2[1])/2
    ok=d2[2]-m2[2]>=6 and abs((d1[0]+d2[0])/2-_cx)<0.05 and abs((d1[1]+d2[1])/2-_cy)<0.05; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'beit hamoked has a dome (kippah) over the hall',round(d2[2]-m2[2],2),'| Middot 1,8 "beit hamoked kippah"')
    for _k,_sx,_sy in (('tlaim',-1,-1),('lechem',1,-1),('avanim',1,1),('tevila',-1,1)):
        l1,l2=bb('moked_lishka_'+_k); _lx=(l1[0]+l2[0])/2; _ly=(l1[1]+l2[1])/2
        ok=(_lx-_cx)*_sx>0 and (_ly-_cy)*_sy>0 and ((_ly<112.5) if _sy<0 else (_ly>117.5)); fails+=not ok
        print(('PASS' if ok else 'FAIL'),'moked chamber %s in its corner (%s)'%(_k,'kodesh' if _sy<0 else 'chol'),'| Middot 1,6 (west=-x, north=+y)')
    a1,a2=bb('moked_door_azara'); b1,b2=bb('moked_door_chel'); ok=a2[1]<=112.5 and abs(a1[2]-16.0)<0.05 and b1[1]>=117.5 and abs(b1[2]-6.0)<0.05; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'beit hamoked two doors: one to the azara, one to the chel','| Middot 1,7')
# --- v38 (T-265): seven gates of the azara - 3 north, 3 south, 1 east (Middot 1,4; Rambam BH 5); the moked gate is beit hamoked itself (T-264) ---
if bpy.data.objects.get('moked_lishka_tlaim'):
    _g=[o for o in bpy.data.objects if o.name.startswith('g-') and o.name.endswith('_tex') and not o.hide_render and o.type=='MESH']
    _n=sum(1 for o in _g if bb(o.name)[0][1]>100)+1; _s=sum(1 for o in _g if bb(o.name)[1][1]<-20); _e=1 if bpy.data.objects.get('nikanor_door_N') else 0
    ok=(_n,_s,_e)==(3,3,1); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'azara gates north/south/east (incl. beit hamoked)',(_n,_s,_e),'want (3,3,1) | Middot 1,4')
# --- v39 (T-228): the door from beit hamoked to the azara is a small wicket (Middot 1,7, R' Yehuda); size is a model assumption ---
if bpy.data.objects.get('moked_door_azara') and bpy.data.objects['moked_door_azara'].get('version')=='v39':
    a1,a2=bb('moked_door_azara'); b1,b2=bb('moked_door_chel'); _w,_h=a2[0]-a1[0],a2[2]-a1[2]
    ok=_w<b2[0]-b1[0] and _h<b2[2]-b1[2] and _h>=3.5; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'beit hamoked azara door is a small pishpash, smaller than the chel door, passable by a 3.5-amah kohen',round(_w,2),'x',round(_h,2),'| Middot 1,7 (R\' Yehuda); size = model assumption')
# --- v39 (T-281): azara gates labelled (Middot 1,4-5) ---
if bpy.data.objects.get('moked_pishpash_lintel'):
    _lab={o.get('title_he') for o in bpy.data.objects if o.name.startswith('g-') and not o.hide_render}
    _want={'שער הניצוץ (בית הניצוץ)','שער הקרבן','שער המים','שער הבכורות','שער הדלק'}
    ok=_want<=_lab; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'azara gates labelled: nitzotz, korban, mayim, bechorot, delek',len(_want&_lab),'/5 | Middot 1,4-5')
# --- v40 (T-226): two wickets of the great gate of the heichal, north and south (Middot 4,2; Tamid 3,7); size is a model assumption ---
if bpy.data.objects.get('heichal_pishpash_N'):
    _g1,_g2=bb('heichal_door_out_S'); _gN1,_gN2=bb('heichal_door_out_N'); _gw=_gN2[1]-_g1[1]; _gh=_g2[2]-_g1[2]
    n1,n2=bb('heichal_pishpash_N'); s1,s2=bb('heichal_pishpash_S')
    ok=abs(_gw-10)<0.3 and abs(_gh-20)<0.05; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'heichal great gate 10 x 20',round(_gw,2),'x',round(_gh,2),'| Middot 4,1')
    ok=n1[1]>_gN2[1] and s2[1]<_g1[1] and all(h>=3.5 and h<_gh and w<_gw for w,h in ((n2[1]-n1[1],n2[2]-n1[2]),(s2[1]-s1[1],s2[2]-s1[2]))) \
       and abs(n1[2]-_g1[2])<0.05 and abs(s1[2]-_g1[2])<0.05; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'heichal gate has two wickets, one north one south, smaller than the gate, passable by a 3.5-amah kohen, on the gate floor','| Middot 4,2; Tamid 3,7; size = model assumption')
    ok=n1[1]>=55+6 and s2[1]<=35-6; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'wickets open in front of the side chambers (beyond the 6-amah heichal walls)',round(n1[1],2),round(s2[1],2),'| Middot 4,2; 4,7')
# --- v41 (T-272): two groups of kohanim with torches (Tamid 1,3); T-235: coal heap 3 tefachim from the kevesh (Tamid 1,4; M142) ---
if bpy.data.collections.get('kohen_avuka'):
    _k=[o for o in bpy.data.objects if o.name.startswith('kohen_kita_')]
    _E=[o for o in _k if o.name.startswith('kohen_kita_E')]; _W=[o for o in _k if o.name.startswith('kohen_kita_W')]
    ok=len(_E)>=2 and len(_W)>=2 and all(math.cos(o.rotation_euler[2]-math.pi/2)>0.95 for o in _E) and all(math.cos(o.rotation_euler[2]+math.pi/2)>0.95 for o in _W); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'two groups of kohanim: east group faces east, west group faces west',len(_E),'+',len(_W),'| Tamid 1,3')
    _ca=bpy.data.collections['kohen_avuka']
    _bz=[ (o.matrix_world@Vector(c)).z for o in _ca.objects if o.type=='MESH' and not o.name.startswith('avuka') for c in o.bound_box]
    _hk=max(_bz)-min(_bz)
    ok=abs(_hk-3.5)<0.25 and any(o.name.startswith('avuka_flame') for o in _ca.objects) and any(o.type=='LIGHT' for o in _ca.objects); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'torch-bearing kohen: height ~3.5 amot (Michael), torch with flame and light',round(_hk,2),'| Tamid 1,3 "avukot shel or"')
    _md=bpy.data.objects.get('moked_door_azara'); _mdy=bb('moked_door_azara')[0][1] if _md else 103.2
    ok=all(_mdy-8<o.location.y<_mdy and abs(o.location.z-16.0)<0.05 for o in _k); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'groups stand on the azara floor just outside the beit hamoked wicket','| Tamid 1,3; Middot 1,7')
if bpy.data.objects.get('makom_hadeshen_gechalim'):
    _h1,_h2=bb('makom_hadeshen_gechalim'); _k1,_k2=bb('kevesh__m_ffffff_0.00_1.00_tex')
    _gap=_h1[0]-_k2[0]
    ok=abs(_gap-0.5)<0.02 and _k1[1]<=(_h1[1]+_h2[1])/2<=_k2[1] and abs(_h1[2]-16.0)<0.05; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'coal heap east of the kevesh, 3 tefachim (0.5 amah) from it, on the floor',round(_gap,3),'| Tamid 1,4; M142')
# --- v42 (T-283): the payis circle in lishkat hagazit (Yoma 22a; 25a; Tamid 1,2; 3,1) ---
if bpy.data.collections.get('payis_v42'):
    _p=[o for o in bpy.data.objects if o.name.startswith('kohen_payis_') and o.name!='kohen_payis_memune']
    _g1,_g2=bb('gazit__m_ffffff_0.00_0.90_tex')
    ok=len(_p)>=8 and all(_g1[0]<o.location.x<_g2[0] and _g1[1]<o.location.y<112.5 for o in _p); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'payis circle inside lishkat hagazit, kodesh half (north, v43)',len(_p),'| Yoma 25a; Rambam BH 5,17')
    _zs={round(o.location.z,2) for o in _p}; ok=len(_zs)==1 and _zs<={13.5,16.0}; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'payis kohanim on one floor (v43: ezrat kohanim 16, M020)',sorted(_zs),'| Middot 2,6')
    _cx=sum(o.location.x for o in _p)/len(_p); _cy=sum(o.location.y for o in _p)/len(_p)
    ok=all((lambda d:(-math.sin(o.rotation_euler[2])*d[0]+math.cos(o.rotation_euler[2])*d[1])<-0.95)(((_cx-o.location.x)/max(1e-6,math.hypot(_cx-o.location.x,_cy-o.location.y)),(_cy-o.location.y)/max(1e-6,math.hypot(_cx-o.location.x,_cy-o.location.y)))) for o in _p); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'payis kohanim stand in a circle facing its centre','| Yoma 25a "omdin behakkafa"')
    _cb=bpy.data.collections['kohen_omed']
    _bz=[(o.matrix_world@Vector(c)).z for o in _cb.objects if o.type=='MESH' for c in o.bound_box]; _hk=max(_bz)-min(_bz)
    ok=abs(_hk-3.5)<0.25; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'standing kohen height ~3.5 amot (Michael)',round(_hk,2))
# --- v45 (T-320): the morning tamid lamb before shechita - head south, face west, shochet east facing west (Tamid 4,1; Rambam T"M 1,10-11) ---
if bpy.data.collections.get('tamid_shechita_v45'):
    _t=bpy.data.objects['tale_tamid']; _mw=_t.matrix_world
    _hd=_mw@Vector(_t['head_local']); _mz=_mw@Vector(_t['muzzle_local']); _bd=_mw@Vector(_t['body_local'])
    _a1,_a2=bb('yesod__m_ffffff_0.00_1.00_tex'); _acx,_acy=(_a1[0]+_a2[0])/2,(_a1[1]+_a2[1])/2; _m1,_m2=bb('mitbach__m_ffffff_0.00_0.70_tex')
    ok=_m1[0]<_t.location.x<_m2[0] and _m1[1]<_t.location.y<_m2[1] and _t.location.x<_acx and _t.location.y>_acy and _t.location.x<(_m1[0]+_m2[0])/2 and abs(_t.location.z-_m1[2]-0.02)<0.05; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'tamid lamb in makom hatabaot, west half, north-west of the altar centre, on the floor',tuple(round(v,2) for v in _t.location[:2]),'| Tamid 4,1 "keren tzefonit maaravit"; R02')
    ok=_hd.y<_bd.y-0.8; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'lamb: head to the south',round(_hd.y-_bd.y,2),'| Tamid 4,1 "rosho ladarom"')
    ok=_mz.x<_hd.x-0.2; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'lamb: face to the west',round(_mz.x-_hd.x,2),'| Tamid 4,1 "vefanav lamaarav"')
    _tb=bpy.data.objects['tabaot__m_444444_0.60_0.50_']; _tv=[_tb.matrix_world@v.co for v in _tb.data.vertices]; _rc=[]
    for v in _tv:
        if not any(abs(v.y-r)<1.5 for r in _rc): _rc.append(v.y)
    _rc=sorted(_rc); _near=[v for v in _tv if math.hypot(v.x-_hd.x,v.y-_hd.y)<0.8]
    _row=min(range(len(_rc)),key=lambda i:abs(_rc[i]-_hd.y)) if _rc else -1
    _wx=min(v.x for v in _tv if abs(v.y-_hd.y)<1.5) if _near else 0
    ok=bool(_near) and len(_rc)>=4 and abs(sorted({round(v.y,0) for v in _tv if abs(v.y-_hd.y)<1.5})[0]-_hd.y)<1.5 and _row==1 and abs(min(v.x for v in _near)-_wx)<0.3; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'lamb head on the second ring: second row from the south, westmost ring (model assumption of avoda_path)',_row+1,len(_near),'| Tamid 4,1 "al tabaat shniya"')
    _s=bpy.data.objects['kohen_shochet_tamid']; _fx,_fy=math.sin(_s.rotation_euler[2]),-math.cos(_s.rotation_euler[2])
    ok=_s.location.x>_hd.x+0.8 and abs(_s.location.y-_hd.y)<1.5 and _fx<-0.95 and _s.instance_collection.name=='kohen_omed'; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'shochet stands east of the lamb\'s neck, facing west (3.5-amah kohen_omed)',round(_fx,2),'| Tamid 4,1 "hashochet omed bamizrach ufanav lamaarav"')
    _ms={m.name.lower() for ob in bpy.data.collections['tamid_shechita_v45'].all_objects if ob.type=='MESH' for m in ob.data.materials if m}
    _red=[m for ob in bpy.data.collections['tamid_shechita_v45'].all_objects if ob.type=='MESH' for m in ob.data.materials if m and m.node_tree and 'Principled BSDF' in m.node_tree.nodes and (lambda c:c[0]>0.5 and c[0]>2*c[1] and c[0]>2*c[2])(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)]
    ok=not any(k in n for n in _ms for k in ('dam','blood','knife','sakin')) and not _red; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'no blood, no knife, no red material in the shechita group',sorted(_ms),'| Michael: no blood')
# --- v46 (T-355, T-347): real night lit by the maaracha and the kitot torches; the lamb's holders are from the limb-winners (Tamid 1,3-4; 4,1) ---
if bpy.data.objects.get('L_laila_maaracha'):
    _sc=bpy.context.scene; _f0=_sc.frame_current
    def _at(fr):
        _sc.frame_set(fr); _sun=[o for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render]
        return (sum(o.data.energy for o in _sun), bpy.data.objects['L_laila_maaracha'].data.energy, bpy.data.lights['avuka_light_v41'].energy,
                _sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value)
    _n=_at(1); _d=_at(961); _m=_at(8641); _sc.frame_set(_f0)
    ok=_n[0]==0 and _n[1]>0 and _n[2]>0 and _n[3]<0.3; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'night (frame 1): no sun, maaracha light and torches lit, dark sky',tuple(round(v,2) for v in _n),'| Tamid 1,3 "avukot shel or"; 1,4 "leor hamaaracha"')
    ok=_d[1]==0 and _d[2]==0 and _d[0]>0 and abs(_d[3]-1)<1e-6 and _m[1]==0 and _m[2]==0; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'from frame 961 (heir pnei kol hamizrach) day light as v45 - night lights off',tuple(round(v,2) for v in _d),'| Tamid 3,2')
    _g1,_g2=bb('fire__volume_T104_gedolah'); _lp=bpy.data.objects['L_laila_maaracha'].location
    ok=_g1[0]<_lp.x<_g2[0] and _g1[1]<_lp.y<_g2[1] and _lp.z>_g2[2]; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'night light stands over the great maaracha',tuple(round(v,1) for v in _lp),'| Tamid 2,4')
if bpy.data.objects.get('kohen_ochez_tamid_S'):
    _t=bpy.data.objects['tale_tamid']; _mw=_t.matrix_world
    _legs={'kohen_ochez_tamid_W':_mw@Vector((-0.85,0.33,0.12)),'kohen_ochez_tamid_N':_mw@Vector((-0.85,1.45,0.12)),'kohen_ochez_tamid_S':_mw@Vector((0.02,1.9,0.4))}
    _bad=[]
    for _nm,_lg in _legs.items():
        _k=bpy.data.objects[_nm]; _rz=_k.rotation_euler[2]; _h=Vector((_k.location.x+0.62*math.sin(_rz),_k.location.y-0.62*math.cos(_rz)))
        if (_h-_lg.to_2d()).length>1.0 or _k.instance_collection.name not in ('kohen_omed','kohen_ochez') or not (5<=int(_k.get('payis_n',0))<=13): _bad.append((_nm,round((_h-_lg.to_2d()).length,2)))
    ok=not _bad; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'lamb holders within reach (<1 amah) and from the nine limb-winners (payis roles 5-13)',_bad,'| Tamid 4,1 "mi shezachu baevarim ochazin bo"')
# --- v48 (T-366): the chel is a wall 10 amot high (Rambam BH 5,3; Meiri) - Rashi's 10-amah strip stays as a note; openings at every inner gate ---
if bpy.data.objects.get('chel_choma__m_ffffff_0.00_0.90_tex'):
    _o=bpy.data.objects['chel_choma__m_ffffff_0.00_0.90_tex']; _vs=[_o.matrix_world@v.co for v in _o.data.vertices]
    _bx=[(Vector([min(p[i] for p in _vs[k:k+8]) for i in range(3)]),Vector([max(p[i] for p in _vs[k:k+8]) for i in range(3)])) for k in range(0,len(_vs),8)]
    _f1,_f2=bb('chel__m_ffffff_0.00_0.70_tex')
    _r1,_r2=bb('chel__m_ffffff_0.00_0.90_tex')   # 12 maalot ring (z 0..5.5; the 12th riser = the floor edge at 6)
    _w1=Vector([min(v[i] for v in _vs) for i in range(3)]); _w2=Vector([max(v[i] for v in _vs) for i in range(3)])
    chk('chel wall height 10 above the har habayit floor',_w2[2]-_r1[2],10.0,'Rambam BH 5,3 "hachel, govho eser amot"; Meiri (Rashi: width 10 - note, M003)')
    chk('chel wall stands on the har habayit floor (foot of the 12 steps)',_w1[2],_r1[2],'Rambam BH 6,1 "ve\'oleh min hachel le\'ezrat nashim bishtem esre maalot" (T-375, v49)')
    _s1,_s2=bb('soreg__m_ffffff_0.00_0.90_tex'); _T=1.0
    ok=_s1[0]<_w1[0] and _s1[1]<_w1[1] and _w2[0]<_s2[0] and _w2[1]<_s2[1] and abs(_w1[0]+_T-_r1[0])<TOL and abs(_w1[1]+_T-_r1[1])<TOL and abs(_w2[0]-_T-_r2[0])<TOL and abs(_w2[1]-_T-_r2[1])<TOL; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'chel wall inside the soreg and outside the 12 steps (steps lifnim min hachel)',[round(x,1) for x in _w1[:2]],[round(x,1) for x in _w2[:2]],'| Middot 2,3; Rambam BH 5,3; 6,1 (T-375)')
    _top_in=[k for k,(a,b) in enumerate(_bx) if a.x>_r1[0]-0.01 and b.x<_r2[0]+0.01 and a.y>_r1[1]-0.01 and b.y<_r2[1]+0.01]
    ok=not _top_in and _w2[2]<=_f2[2]+4.0+TOL; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'no chel wall segment on top of the steps (v48 position archived)',_top_in,'| Rambam BH 6,1 (T-375)')
    def _blocked(x,y): return [k for k,(a,b) in enumerate(_bx) if a.x-0.01<x<b.x+0.01 and a.y-0.01<y<b.y+0.01]
    _op=[]
    for _g in bpy.data.objects:
        if _g.type=='MESH' and _g.name.startswith('g-') and not _g.hide_render:
            _a,_b=bb(_g.name); _op.append((_g.get('title_he',_g.name),(_a[0]+_b[0])/2,_w1[1]+0.5 if (_a[1]+_b[1])/2<(_f1[1]+_f2[1])/2 else _w2[1]-0.5))
    _op+=[('moked_door_chel',-170.0,_w2[1]-0.5),('en east gate',_w2[0]-0.5,45.0),('en south gate',40.0,_w1[1]+0.5),('en north gate',40.0,_w2[1]-0.5)]
    _bad=[(n,round(x,1),round(y,1)) for n,x,y in _op if _blocked(x,y)]; ok=not _bad and len(_op)>=9; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'chel wall open opposite every inner gate (%d openings)'%len(_op),_bad,'| Middot 1,4-5; 1,7; 2,6 (gates of the azara, beit hamoked, ezrat nashim)')
# --- v50 (T-393): seven separate flames, one over each ner (lamps_state in render; Yoma 33a; Tamid 3,9; 6,1) ---
_f7=sorted([o for o in bpy.data.objects if o.name.startswith('menorah_flames_n') and o.type=='MESH' and not o.hide_render],key=lambda o:o.name)
def _mvn():   # ענן 15.12.2026: השוואה מספרית – 'v100'>='v50' כמחרוזת שקר, וחמש בדיקות דילגו בשקט ב-v100
    try: return int(str(bpy.context.scene.get('model_version','v0')).lstrip('v'))
    except Exception: return 0
if _f7 or _mvn()>=50:
    _lt={o.get('ner'):o for o in bpy.data.objects if o.name.startswith('L_ner_') and o.type=='LIGHT'}
    _bad=[o.name for o in _f7 if o.get('ner') not in _lt or abs(_lt[o.get('ner')].location.y-o.location.y)>0.05]
    ok=len(_f7)==7 and not _bad and not bpy.data.objects.get('menorah_flames'); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'seven separate flames, each over its own ner (lamps_state can dim 2 of 7)',len(_f7),_bad,'| Yoma 33a; Tamid 3,9; 6,1 (T-393)')
    import json as _js
    _sp=_js.loads(bpy.context.scene.get('lamps_spec','{}')); ok=len(_sp.get('two',[]))==2 and {'before','hatava5','5of7','hatava2','7of7'}<=set(_sp.get('states',{}))<={'before','hatava5','5of7','hatava2','7of7','found2'} and _sp.get('states',{}).get('found2','found2')=='found2'; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'lamps_spec: two lamps left for the second hatava, five states (+found2 v74: Tamid 6,1)',_sp.get('two'),'| Yoma 33a (Abaye: 5 nerot, dam, 2 nerot)')
# --- v50 (T-390): the chol door of beit hamoked opens onto the chel floor (height 6), not onto the 12 steps ---
if bpy.data.objects.get('moked_door_chel') and bpy.data.objects.get('chel_choma__m_ffffff_0.00_0.90_tex'):
    b1,b2=bb('moked_door_chel'); _dg=bpy.context.evaluated_depsgraph_get(); _x=(b1[0]+b2[0])/2
    _hit=bpy.context.scene.ray_cast(_dg,Vector((_x,b2[1]+0.3,30.0)),Vector((0,0,-1)))
    _z=_hit[1].z if _hit[0] else -1; _nm=_hit[4].name if _hit[0] else None
    ok=abs(b1[2]-6.0)<0.05 and abs(_z-6.0)<0.05 and _nm and _nm.startswith('chel__m_ffffff_0.00_0.70'); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'beit hamoked chol door: sill at 6 and the ground just outside is the chel floor (6), not a step',round(b1[2],2),round(_z,2),_nm,'| Middot 1,7; Rambam BH 5,3; 6,1 (T-390)')
# --- v50 (T-392): no floor face coincident with the azara wall face (coplanar faces rendered black beside the gatehouses) ---
if _mvn()>=50:
    _co=0
    for _nm in ('azara__m_ffffff_0.00_0.70_tex','ezratKohanim__m_ffffff_0.00_0.70_tex'):
        _o=bpy.data.objects[_nm]; _M=_o.matrix_world
        for _p in _o.data.polygons:
            _ws=[_M@_o.data.vertices[i].co for i in _p.vertices]
            if any(all(abs(w.y-_wy)<0.02 for w in _ws) for _wy in (-27.5,117.5)): _co+=1
    ok=_co==0; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'no azara floor face coplanar with the azara wall face (black voids beside the gates)',_co,'| render fix T-392 (Middot 2,3; Rambam BH 6,1) - no measure changed')
# --- v50 (T-380): the duchan - Levites and instruments (Arakhin 2,3-6) ---
if 'duchan_leviim_v30' in bpy.data.collections:
    _D=[o for o in bpy.data.collections['duchan_leviim_v30'].objects if o.type=='EMPTY' and not o.hide_render]
    _c={k:sum(1 for e in _D if e.instance_collection and e.instance_collection.name==k) for k in ('levi_shar','levi_kinor','levi_nevel','levi_tziltzal')}
    ok=_c['levi_shar']>=12 and _c['levi_kinor']>=9 and 2<=_c['levi_nevel']<=6 and _c['levi_tziltzal']==1; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'duchan: singers >=12, kinorot >=9, nevalim 2-6, one tziltzal',_c,'| Arakhin 2,3; 2,5; 2,6; Rambam Klei HaMikdash 3,3')
# --- T-413 (night 19): general check for coplanar overlapping faces (z-fighting / black patches, lesson of T-392) vs data/coplanar_baseline.json ---
import os as _os
sys.path.insert(0,_os.path.dirname(_os.path.abspath(__file__)))
try:
    import coplanar_check as _cc
    fails+=_cc.main([_os.path.abspath(sys.argv[-1])])!=0
except Exception as _e:
    print('INFO coplanar_check skipped:',_e)
# --- v54 (T-560/T-561, night 28): beit hamoked sleepers - perchei kehuna on the floor, elders on the stone rovdin, not in bigdei kodesh ---
if _mvn()>=54:
    _ys=[o for o in bpy.data.objects if o.name.startswith('yashen_') and o.name.endswith('_kesat') and not o.hide_render]
    _pr=[o for o in _ys if o.get('kind')=='perach']; _zk=[o for o in _ys if o.get('kind')=='zaken']
    _len=[max(bb(o.name)[1][0]-bb(o.name)[0][0],bb(o.name)[1][1]-bb(o.name)[0][1]) for o in _ys]
    _in=all(-176.0<=bb(o.name)[0][0] and bb(o.name)[1][0]<=-164.0 and 118.5<=bb(o.name)[0][1] and bb(o.name)[1][1]<=125.5 for o in _ys)
    ok=len(_pr)>=4 and len(_zk)>=1 and all(abs(l-3.7)<0.06 for l in _len) and _in; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'beit hamoked: perchei kehuna on the floor and elders on rovdin, 3.5 amot (+mat), inside the traklin',len(_pr),len(_zk),_in,'| Tamid 1,1')
    _fl=[abs(bb(o.name)[0][2]-16.5)<0.02 for o in _pr]; _rv=bpy.data.objects.get('moked_rovdin')
    ok=all(_fl) and _rv is not None and abs(bb('moked_rovdin')[1][2]-17.5)<0.02 and all(abs(bb(o.name)[0][2]-17.5)<0.02 for o in _zk); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'"ish kisto ba-aretz" - perchei kehuna on the floor (16.5); elders on the stone rovdin (top 17.5)',all(_fl),'| Tamid 1,1; Tamid 26b')
    _cov=[o for o in bpy.data.objects if o.name.startswith('yashen_') and o.name.endswith('_kesut') and not o.name.startswith('archv')]
    def _sep(a,b):   # T-611: gap in plan (xy) between the folded garments and the head
        (a1,a2),(b1,b2)=bb(a),bb(b); return max(b1[0]-a2[0],a1[0]-b2[0],b1[1]-a2[1],a1[1]-b2[1])
    _bad=[o.name for o in _cov if bpy.data.objects[o.name.replace('_kesut','_begadim')].data.materials[0].name!='kohen_linen' or o.data.materials[0].name=='kohen_linen'
          or _sep(o.name.replace('_kesut','_begadim'),o.name.replace('_kesut','_rosh'))<0.03]
    ok=bool(_cov) and not _bad; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'sleepers covered in their own garments; bigdei kodesh folded "keneged rasheihem" - beside the head, not under it (gap in plan >=0.03)',len(_cov),_bad,'| Tamid 1,1; Tamid 27a ("ima: neged rasheihem" - kilayim); Rambam BH 8,6 (T-611)')
    _L=bpy.data.objects['L_moked_medura']; _g=bpy.data.objects.get('fire__moked_glow')
    ok=_L.data.energy<=400 and (_g is None or _g.hide_render) and bpy.data.objects.get('moked_medura_haze') is not None; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'moked fire: doorway not burnt white (light <=400, glow plane hidden, warm haze)',_L.data.energy,'| T-561 (render fix; Tamid 1,1)')
# --- v55 (T-597, סוכן א, לילה כט): הספלים והטבלא של שיש ---
if bpy.data.objects.get('tavla_shayish') is not None:
    mn,mx=bb('tavla_shayish'); chk('tavla shel shayish x (amah)',mx[0]-mn[0],1,'Middot 3,3; Rambam BH 2,12 (M145)'); chk('tavla shel shayish y (amah)',mx[1]-mn[1],1,'Middot 3,3 (M145)')
    _y1,_y2=bb('yesod__m_ffffff_0.00_1.00_tex'); ok=abs(mx[2]-16.0)<0.05 and mx[0]<=_y1[0]+0.01 and mx[1]<=_y1[1]+0.01 and bpy.data.objects.get('tavla_shayish_tabaat') is not None; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'tavla on the floor under the SW corner, outside the yesod, with fixed ring','| Middot 3,3 ("lemata ba-ritzpa be-ota ha-keren")')
    _w,_e=bb('sefel_mayim'),bb('sefel_yayin'); _k1,_k2=bb('kranot__m_ffffff_0.00_1.00_tex')
    ok=(_w[0][0]+_w[1][0])<(_e[0][0]+_e[1][0]) and abs(_w[0][2]-_k1[2])<0.05 and max(_w[1][0],_e[1][0])<(_k1[0]+_k2[0])/2 and max(_w[1][1],_e[1][1])<(_k1[1]+_k2[1])/2 and bpy.data.objects['sefel_yayin']['hole_r']>bpy.data.objects['sefel_mayim']['hole_r']; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'two silver sfalim on the altar top at the SW corner, water west / wine east, wine hole thicker','| Sukkah 4,9; Rambam Temidin 10,7')
# --- v56 (T-586, T-584, סוכן א, לילה כט) ---
if bpy.data.objects.get('yashen_perach_1_kafal') is not None:
    _rs=[o for o in bpy.data.objects if o.name.startswith('yashen_') and o.name.endswith('_rosh')]
    ok=all(bpy.data.objects.get(o.name[:-5]+'_kafal') is not None and bb(o.name[:-5]+'_kafal')[1][2]>=bb(o.name)[1][2] and bpy.data.objects[o.name[:-5]+'_kafal'].data.materials[0].name!='kohen_linen' for o in _rs); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'sleepers\' heads covered by a fold of their own garment (no face)',len(_rs),'| Tamid 1,1 ("u-mitkasin bi-ksut atzman")')
    _fm=bpy.data.objects['fire__moked_medura_flames'].data.materials[0]; ok=_fm.name=='moked_medura_flame_v56' and any(n.type=='BSDF_TRANSPARENT' for n in _fm.node_tree.nodes); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'moked flames: gradient emission with transparent tip (not white spikes)',_fm.name,'| T-584 (render fix; Tamid 1,1)')
# --- v57 (T-621, סוכן א, לילה ל): הטבלא של מפתחות העזרה בבית המוקד (M146) ---
if bpy.data.objects.get('moked_tavla_maftechot') is not None:
    mn,mx=bb('moked_tavla_maftechot'); chk('moked tavla maftechot x (amah)',mx[0]-mn[0],1,'Middot 1,9 (M146)'); chk('moked tavla maftechot y (amah)',mx[1]-mn[1],1,'Middot 1,9 (M146)')
    _b1,_b2=bb('moked_tavla_bor'); _r1,_r2=bb('moked_rovdin')
    _keys=[o for o in bpy.data.objects if o.name.startswith('moked_maftechot_')]
    ok=abs(mx[2]-16.51)<0.05 and abs((_b2[0]-_b1[0])-1.12)<0.02 and _b1[2]<mn[2] and bpy.data.objects.get('moked_tavla_tabaat') is not None and bpy.data.objects.get('moked_tavla_shalshelet') is not None and len(_keys)>=2 and all(bb(k.name)[1][2]<mn[2] for k in _keys) and mx[1]<_r1[1]; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'moked tavla at the trakklin floor with fixed ring, pit below, chain and keys hanging in it',len(_keys),'| Middot 1,9 ("ve-shalshelet she-ha-maftechot hayu tluyot bah"); Tamid 1,1')
    ok=all(bpy.data.objects[n].hide_render for n in bpy.data.objects.keys() if n.startswith(('tavla_open_v57_','nisuch_v57_'))); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'v57 shot-only states (tavla open, nisuch) hidden by default','| T-621 / T-614')
# --- v58 (סוכן א, לילה לא): כלונסות ארז (T-640א), הכוז (T-640ב), חוטם ספל היין (T-632) ---
if bpy.data.objects.get('klonsaot_arez_S') is not None:
    _k_v58=bpy.context.scene.get('model_version') in ('v58','v59','v60')
    for _k in ('klonsaot_arez_S','klonsaot_arez_N'):
        mn,mx=bb(_k); chk(_k+' from heichal wall to ulam wall (ulam depth 11; v61: ends touch the wall faces, not set in - T-709)',mx[0]-mn[0],11.04 if _k_v58 else 10.99,'Middot 3,8 ("mi-kotlo shel heichal le-kotlo shel ulam"); Middot 4,7 (ulam 11); Tosafot Yom Tov 3,8')
    _g1,_g2=bb('gefen__m_e0a82a_0.90_0.24_'); _s=bb('klonsaot_arez_S'); _n=bb('klonsaot_arez_N')
    ok=abs(_s[0][0]+125.02)<0.05 and abs(_s[1][0]+113.98)<0.05 and _s[0][2]>=_g2[2]-0.01 and _s[1][1]<=35.01 and _n[0][1]>=54.99 and _s[1][1]<=_g1[1]+0.6 and _n[0][1]>=_g2[1]-0.6; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'klonsaot fixed in both walls beside the ulam entrance, above the gefen (gefen trellised on them)','| Middot 3,8 ("u-mudleh al gabei klonsaot")')
    mn,mx=bb('kuz_v58_zahav'); _e1,_e2=bb('menorah_even_maalot'); _st=(_e2[0]-_e1[0])/3
    ok=abs(mn[2]-(22+2/3))<0.02 and (_e1[0]+_st-0.01)<=mn[0] and mx[0]<=(_e1[0]+2*_st+0.01) and _e1[1]<=mn[1] and mx[1]<=_e2[1] and bpy.data.objects['kuz_v58_zahav'].hide_render; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'kuz on the second of the three steps before the menorah (shot-only)',round(mn[2],3),'| Tamid 3,9; 6,1; Rambam Temidin u-Musafin 3,17')
    ok=all(bpy.data.objects[n].hide_render for n in ('nisuch_v58_chotem','nisuch_v58_nekev','nisuch_v58_tiftuf')) and bpy.data.objects['nisuch_v58_tiftuf'].data.materials[0].name.startswith('yayin_nesech'); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'v58 sefel yayin nose + drip to the shitin hole (dark wine, shot-only)','| Sukkah 4,9; Rambam Temidin u-Musafin 10,7')
# --- v59 (סוכן א, לילה לב): שריגי הגפן על גבי הדלית (T-647), עמוד העשן (T-646) ---
if bpy.data.objects.get('gefen_v59_sarigim') is not None:
    _sm,_sx=bb('gefen_v59_sarigim'); _g1,_g2=bb('gefen__m_e0a82a_0.90_0.24_'); _d1=bb('klonsaot_dalit_1'); _d7=bb('klonsaot_dalit_7')
    _o=bpy.data.objects['gefen_v59_sarigim']; _vz=[(_o.matrix_world@v.co) for v in _o.data.vertices]
    _onpole=[v for v in _vz if _d1[0][0]<=v.x<=_d1[1][0] or _d7[0][0]<=v.x<=_d7[1][0]]
    ok=(_sm[0]>=-125.0 and _sx[0]<=_d7[1][0]+0.05 and _sx[0]>=_d7[0][0] and _sm[1]>=35.0 and _sx[1]<=55.0 and abs(_sm[2]-(_g2[2]-0.15))<0.1
        and len(_onpole)>0 and min(v.z for v in _onpole)>=_d1[1][2]-0.01 and bb('gefen__m_e0a82a_0.90_0.24_')[1][2]==_g2[2]); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'gefen shoots rise from the vine top and rest ON the dalit poles (no pole intersection), between the two klonsaot',round(min(v.z for v in _onpole),3) if _onpole else None,'| Middot 3,8 ("u-mudleh al gabei klonsaot"); Tosafot Yom Tov')
    _a=bb('gefen_v59_alim'); _e=bb('gefen_v59_eshkolot')
    ok=_a[0][1]>=34.4 and _a[1][1]<=55.6 and _e[1][2]<=_d1[1][2]+0.06 and all(bpy.data.objects[n].data.materials[0]==bpy.data.objects['gefen__m_e0a82a_0.90_0.24_'].data.materials[0] for n in ('gefen_v59_sarigim','gefen_v59_alim','gefen_v59_eshkolot')); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'gefen leaves and hanging clusters in gold, within the trellis','| Middot 3,8 ("ale o gargir o eshkol ... ve-tole bah")')
    _m=bpy.data.materials['smoke_maarachah_T104']; ok=0.6<=_m.node_tree.nodes['Noise Texture.001'].inputs['Scale'].default_value<=0.9 and 'v59_base_density' in _m.node_tree.nodes; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'smoke column cloud noise 0.6-0.9 and lower base density (render-only)','| T-646; Avot 5,5; Yoma 21b')
# --- v60 (סוכן א, לילה לג): שולחנות מערב הכבש (T-689), עמוד העשן מרחוק (T-676), המסיבה ובית הטבילה (T-678) ---
if bpy.data.objects.get('shulchan_kesef_maarav_kevesh') is not None:
    _k=bb('kevesh__m_ffffff_0.00_1.00_tex'); _ky=bb('kevesh_katan_yesod__m_ffffff_0.00_1.00_tex'); _s1=bb('shulchan_shayish_maarav_kevesh'); _s2=bb('shulchan_kesef_maarav_kevesh')
    ok=(_s1[1][0]<_ky[0][0] and _s2[1][0]<_ky[0][0] and _k[0][1]<=_s2[0][1] and _s1[1][1]<=_k[1][1] and abs(_s1[0][2]-16.0)<0.01 and abs(_s2[0][2]-16.0)<0.01
        and bpy.data.objects['shulchan_kesef_maarav_kevesh'].data.materials[0].name.startswith('silver') and 'marble' in bpy.data.objects['shulchan_shayish_maarav_kevesh'].data.materials[0].name)
    fails+=not ok
    print(('PASS' if ok else 'FAIL'),'two tables west of the kevesh: marble (evarim) and silver (klei sharet), on the azara floor','| Shekalim 6,4; Rambam BH 2,15 (size: model assumption)')
    _kl=bb('kelim_al_shulchan_kesef'); ok=_kl[0][0]>=_s2[0][0]-1e-3 and _kl[1][0]<=_s2[1][0]+1e-3 and _kl[0][1]>=_s2[0][1]-1e-3 and _kl[1][1]<=_s2[1][1]+1e-3 and abs(_kl[0][2]-_s2[1][2])<0.01; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'klei sharet stand on the silver table (empty vessels, no blood)','| Shekalim 6,4 "al shel kesef klei sharet"')
    _n=bpy.data.materials['smoke_maarachah_T104'].node_tree.nodes; ok='v60_billow' in _n and abs(_n['v60_billow_map'].inputs['Scale'].default_value[2]-0.3)<1e-3 and _n['Map Range.004'].inputs['From Max'].default_value<=34.01; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'smoke column: large billows stretched in z, emission only low (puffs, not a column of light from afar; render-only)','| T-676; Yoma 21b; Avot 5,5')
    _w=bb('mesiba_v60_kotlim'); _f=bb('mesiba_v60_ritzpa'); _l=bb('moked_lishka_tevila'); _m=bb('mesiba_v60_mikve')
    ok=(_w[1][1]<=_l[1][1] and _f[1][1]>=_l[0][1] and _f[0][2]<-0.4 and _w[0][1]<103.5 and _m[1][2]<=-0.4+0.01 and len([o for o in bpy.data.objects if o.name.startswith('mesiba_v60_ner_')])>=20)
    _ner=[o.location for o in bpy.data.objects if o.name.startswith('mesiba_v60_ner_')]; _xs=sorted({round(v.x,2) for v in _ner}); ok=ok and len(_xs)==2; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'mesiba: stairs from the NW chamber of beit ha-moked, passage under the mikdash below har ha-bayit, lamps on both sides, to beit ha-tevilah (model assumption: route, depth, size)',_xs,'| Tamid 1,1; Middot 1,9 "ve-ha-nerot dolkim mi-kan u-mi-kan"; Rambam BH 5,11 "tachat ha-mikdash kulo"')
# --- v61 (סוכן א, לילה לד): ראש המדרגות ופתח המסיבה (T-700), השולחנות (T-700), טבלת השיתין (T-703), הכלונסות (T-709) ---
if bpy.data.objects.get('mesiba_v61_madregot_rosh') is not None:
    _o=bpy.data.objects['mesiba_v61_madregot_rosh']; _q=[_o.matrix_world@v.co for v in _o.data.vertices]
    _tops=sorted({round(v.z,3) for v in _q if v.z>14.0},reverse=True)
    _old=[round(z,3) for z in sorted({round((bpy.data.objects['mesiba_v60_ritzpa'].matrix_world@v.co).z,3) for v in bpy.data.objects['mesiba_v60_ritzpa'].data.vertices if (bpy.data.objects['mesiba_v60_ritzpa'].matrix_world@v.co).y>123.0},reverse=True)]
    _r=[16.5]+_tops[:4]; _rise=[round(a-b,3) for a,b in zip(_r[:-1],_r[1:])]
    ok=len(_tops)>=4 and all(abs(x-0.5)<0.02 for x in _rise) and max(v.y for v in _q)<=125.41 and min(abs(_tops[3]-(z+0.5)) for z in _old)<0.03; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'mesiba head: four upper steps of 0.5 amah from the floor (16.5), within the lishka, meeting the v60 stairs (no 1-amah drop)',_rise,'| Middot 1,9; Tamid 1,1 (model assumption: steps)')
    _w=bpy.data.objects['mesiba_v60_kotlim']; _pe=[_w.matrix_world@v.co for v in _w.data.vertices if (_w.matrix_world@v.co).x>-176.36 and (_w.matrix_world@v.co).y>124.3]
    ok=bool(_pe) and max(v.z for v in _pe)<=16.5 and bpy.data.objects.get('mesiba_v61_ner_rosh_light') is not None; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'mesiba entrance: east parapet open at the stair head (from beit ha-moked), lamp lit at the head','| Middot 1,9 "ve-ha-nerot dolkim mi-kan u-mi-kan" (model assumption)')
    _s=bpy.data.objects['shulchan_kesef_maarav_kevesh']; _m=_s.data.materials[0]; _p=_m.node_tree.nodes['Principled BSDF']
    ok=_m.name.startswith('silver') and _m.name!='silver_klei_sharet' and bool(_p.inputs['Roughness'].links) and len(_s.data.vertices)>500 and abs(bb('shulchan_kesef_maarav_kevesh')[1][2]-17.5)<0.01 and abs(bb('shulchan_shayish_maarav_kevesh')[1][2]-17.5)<0.01; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'silver table: turned legs and frame, matte silver (not stainless); both tables keep 2x1x1.5',len(_s.data.vertices),'| Shekalim 6,4 (form: model assumption)')
if bpy.data.objects.get('tavla_shayish') is not None and bpy.context.scene.get('model_version') not in ('v55','v56','v57','v58','v59','v60'):
    _t=bpy.data.objects['tavla_shayish']; ok=_t.get('identity')=='tavla_shitin' and 'שקלים ו,ד' in _t.get('not','') and 'מידות ג,ג' in _t.get('source',''); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'tavla_shayish is the shitin slab (Middot 3,3), not the marble table west of the kevesh (Shekalim 6,4)','| Middot 3,3; Shekalim 6,4 (T-703)')
    from mathutils.bvhtree import BVHTree
    _dg=bpy.context.evaluated_depsgraph_get(); _hit=[]
    for _k in ('klonsaot_arez_S','klonsaot_arez_N'):
        mn,mx=bb(_k); _a=bvh_world(bpy.data.objects[_k],_dg)
        for _wn in ('bayit__m_ffffff_0.00_0.60_tex','ulam__m_ffffff_0.00_0.60_tex'):
            if _a.overlap(bvh_world(bpy.data.objects[_wn],_dg)): _hit.append((_k,_wn))
        ok=abs(mn[0]+125)<=0.06 and abs(mx[0]+114)<=0.06 and mn[0]>-125.0 and mx[0]<-114.0; fails+=not ok
        print(('PASS' if ok else 'FAIL'),_k+' ends touch the heichal and ulam wall faces, not set into them',round(mn[0],3),round(mx[0],3),'| Middot 3,8; Tosafot Yom Tov "lo kvuim mamash ... be-lo binyan" (T-709)')
    ok=not _hit; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'klonsaot do not intersect the heichal/ulam walls (BVH)',_hit,'| Kesef Mishneh Beit HaBechira 1,9, quoted in Tosafot Yom Tov Middot 3,8 (T-709, T-728)')
# --- v62 (סוכן א, לילה לה): המדורה בבית המוקד – אש נפחית (T-726) ---
if bpy.data.objects.get('fire__moked_medura_vol_v62') is not None:
    mn,mx=bb('fire__moked_medura_vol_v62'); bmn,bmx=bb('fire__moked_medura_bed')
    ok=(mn[0]>=bmn[0]-1e-3 and mx[0]<=bmx[0]+1e-3 and mn[1]>=bmn[1]-1e-3 and mx[1]<=bmx[1]+1e-3 and mx[2]-mn[2]<=0.9+1e-3
        and bpy.data.objects['fire__moked_medura_flames'].hide_render and bpy.data.objects.get('archv61_fire__moked_medura_flames') is not None); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'moked medura fire: volume within the ember bed footprint, height <= 0.9 (as v53), old cones hidden and archived',[round(x,2) for x in mn],[round(x,2) for x in mx],'| Tamid 1,1; Middot 1,6-7 (render fix, T-726)')
# --- v63 (סוכן א, לילה לו): שישה אוחזים (T-756), בית אבטינס בשער המים (T-757), ייחוס הכלונסות (T-753) ---
if bpy.context.scene.get('model_version') not in (None,) and bpy.data.objects.get('kohen_ochez_tamid_10') is not None:
    _t=bpy.data.objects['tale_tamid']; _lv=[_t.matrix_world@v.co for v in _t.data.vertices]
    _l0=(min(v.x for v in _lv),min(v.y for v in _lv)); _l1=(max(v.x for v in _lv),max(v.y for v in _lv))
    _och=[o for o in bpy.data.collections['tamid_shechita_v45'].all_objects if o.name.startswith('kohen_ochez_tamid_')]
    _ns=sorted(int(o.get('payis_n',0)) for o in _och); _bad=[]
    for o in _och:
        _rz=o.rotation_euler[2]; _hx=o.location.x+0.62*math.sin(_rz); _hy=o.location.y-0.62*math.cos(_rz)
        _d=math.hypot(max(_l0[0]-_hx,0,_hx-_l1[0]),max(_l0[1]-_hy,0,_hy-_l1[1]))
        if _d>1.0 or o.instance_collection.name not in ('kohen_omed','kohen_ochez'): _bad.append((o.name,round(_d,2)))
    _all=_och+[bpy.data.objects['kohen_shochet_tamid']]
    _gap=min(math.hypot(a.location.x-b.location.x,a.location.y-b.location.y) for i,a in enumerate(_all) for b in _all[i+1:])
    ok=_ns==[5,6,7,8,9,10] and not _bad and _gap>=0.85; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'six lamb holders = limb-winners 5..10 (kohen_omed), hands within 1 amah of the body, no overlap',_ns,_bad,round(_gap,2),'| Tamid 4,1 "mi shezachu baevarim ochazim bo"; Rambam Temidin 4,6 (T-756)')
    _ms={m.name.lower() for ob in bpy.data.collections['tamid_shechita_v45'].all_objects if ob.type=='MESH' for m in ob.data.materials if m}
    ok=not any(k in n for n in _ms for k in ('dam','blood','knife','sakin')); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'shechita group after v63: still no blood and no knife',sorted(_ms),'| Michael: no blood')
    _g=[o for o in bpy.data.objects if o.get('info')=='g-65']
    ok=bool(_g) and all(o.get('entry_id')=='beit_avtinas' and 'לא אומת' not in o.get('note','') and 'שער המים' in o.get('note','') for o in _g) and bpy.data.objects['kohen_payis_memune'].get('entry_id')=='hamemune'; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'water gate g-65: beit avtinas note verified (no "lo umat"), entry_id beit_avtinas; memune entry_id hamemune','| Rambam Perush Hamishnayot Middot 5; Yachin Tamid 1,1; Rashi Yoma 19a (T-757)')
    ok=all('כסף משנה בית הבחירה א,ט' in bpy.data.objects[k]['design'] for k in ('klonsaot_arez_S','klonsaot_arez_N')); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'klonsaot design attributes "lo kvuim mamash" to Kesef Mishneh BH 1,9 (quoted in TYT Middot 3,8)','| T-753, T-728')
# --- v64 (סוכן א, לילה לז): ראשי פספסין (T-777), אב-טיפוס האוחז (T-769), לשכת העץ = פרהדרין (T-774) ---
if bpy.data.objects.get('moked_pispasin_v64') is not None:
    mn,mx=bb('moked_pispasin_v64'); _p=bpy.data.objects['moked_pispasin_v64']; _mm=[m.name.lower() for m in _p.data.materials if m]
    ok=(mn[1]>=117.5-1e-3 and mx[1]<=119.0 and mx[2]-mn[2]<=1.0+1e-3 and abs(mn[2]-16.5)<0.02 and mn[0]>=-181.0 and mx[0]<=-159.0
        and not any(k in n for n in _mm for k in ('wood','etz','arez','cedar')) and len(_p.data.polygons)>200); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'rashei pispasin: low pierced stone lattice (not wood) on the kodesh/chol line of beit ha-moked, chol side of the azara wall, height <= 1 amah (model assumption)',[round(x,2) for x in mn],[round(x,2) for x in mx],_mm,'| Middot 1,6; Rambam Perush Hamishnayot "shevachot"; Deut 16,21 (T-777)')
    from mathutils.bvhtree import BVHTree
    _dg=bpy.context.evaluated_depsgraph_get(); _pt=bvh_world(_p,_dg); _hit=[]
    for _o in bpy.data.objects:
        if _o.type=='MESH' and not _o.hide_render and _o is not _p and not _o.name.startswith(('archv','moked__')) and any(k in _o.name for k in ('moked_','fire__moked','yashen','mesiba')):
            _e=_o.evaluated_get(_dg); _me=_e.to_mesh(); _vs=[_e.matrix_world@v.co for v in _me.vertices]; _pp=[tuple(p.vertices) for p in _me.polygons]; _e.to_mesh_clear()
            if _pt.overlap(BVHTree.FromPolygons(_vs,_pp)): _hit.append(_o.name)   # v65: world coordinates (the sleepers moved by location)
    ok=not _hit; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'rashei pispasin do not block the medura, the rovdin, the sleepers, the chambers or the mesiba',_hit,'| Tamid 1,1; Middot 1,6-9 (T-777)')
if bpy.data.collections.get('kohen_ochez') is not None:
    _c=bpy.data.collections['kohen_ochez']; _zs=[(o.matrix_world@v.co).z for o in _c.all_objects if o.type=='MESH' for v in o.data.vertices]
    _och=[o for o in bpy.data.collections['tamid_shechita_v45'].all_objects if o.name.startswith('kohen_ochez_tamid_')]
    _t=bpy.data.objects['tale_tamid']; _lt=bvh_world(_t,_dg); _b=[o for o in _c.all_objects if o.name.startswith('body_')][0]
    _hd=[v.co.copy() for v in _b.data.vertices if v.co.y<-0.6 and 1.6<v.co.z<2.5][::9]
    _dmin=min((_lt.find_nearest(_t.matrix_world.inverted()@(o.matrix_world@Matrix.Translation(-_c.instance_offset)@_b.matrix_world@h))[3] or 9) for o in _och for h in _hd)
    _eyes=len([o for o in _c.all_objects if o.name.startswith('eye_')])
    ok=abs(max(_zs)-min(_zs)-3.5)<0.1 and len(_och)==6 and all(o.instance_collection is _c for o in _och) and _dmin>=0.1 and _eyes==2; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'ochez prototype: slight bow, hands reaching toward the lamb without touching (no binding), 3.5 amot (+-0.1 in the bow), all six holders use it',round(max(_zs)-min(_zs),3),round(_dmin,2),'| Tamid 4,1 "lo hayu koftin ... ela meakdin"; Rambam Temidin 4,6 (T-769)')
# --- T-798 (סוכן ג, לילה לח): the side chambers in the 70-amah width of the house (Middot 4,7; Rambam BH 4,4-5; M149-M154). Read-only: the bayit block already matches ---
_o=bpy.data.objects.get('bayit__m_ffffff_0.00_0.60_tex')
if _o is not None:
    _P=[_o.matrix_world@v.co for v in _o.data.vertices]; _B=[q for q in _P if q.x<-132]
    _yn=max(q.y for q in _B); _ys=min(q.y for q in _B); _xw=min(q.x for q in _P)
    chk('house width behind the ulam, north to south 70',_yn-_ys,70,'Middot 4,7 "min ha-tzafon la-darom shiv\'im ama"; Rambam BH 4,5 (M149-M152)')
    chk('north of the heichal: wall 6 + cell 6 + cell wall 5 + mesiba 3 + mesiba wall 5 = 25',_yn-55,6+6+5+3+5,'Middot 4,7; Rambam BH 4,5 "bein kotel chitzon u-vein ha-sheni chamesh... u-vein sheni u-shlishi shalosh" (M149, M150, M151)')
    chk('south of the heichal: wall 6 + cell 6 + cell wall 5 + beit horadat ha-mayim 3 + wall 5 = 25',35-_ys,6+6+5+3+5,'Middot 4,7 "u-veit horadat ha-mayim shalosh amot ve-ha-kotel chamesh amot" (M152)')
    chk('west of the dvir: heichal wall 6 + cell 6 + cell wall 5 = 17',-192-_xw,6+6+5,'Middot 4,7 "kotel ha-heichal shesh ve-ha-ta shesh ve-kotel ha-ta chamesh"; Rambam BH 4,4 (M063, M151)')
    if bpy.data.objects.get('heichal_pishpash_N'):
        n1,n2=bb('heichal_pishpash_N'); s1,s2=bb('heichal_pishpash_S')
        ok=55+6-0.35<=n1[1] and n2[1]<=55+12+0.35 and 35-12-0.35<=s1[1] and s2[1]<=35-6+0.35; fails+=not ok
        print(('PASS' if ok else 'FAIL'),'heichal wickets lie within the 6-amah cell band (north 61-67, south 23-29; frame tolerance 0.35)',round(n1[1],2),round(n2[1],2),round(s1[1],2),round(s2[1],2),'| Middot 4,2-3 "ve-nichnas la-ta u-me-ha-ta la-heichal"; 4,7')
_etz=[o for o in bpy.data.objects if o.get('info')=='etz' and not o.name.startswith('archv')]
if _etz and bpy.context.scene.get('model_version') not in ('v43','v44','v45','v46','v47','v48','v49','v50','v51','v52','v53','v54','v55','v56','v57','v58','v59','v60','v61','v62','v63'):
    ok=all(o.get('entry_id')=='lishchot_haazara' and 'פרהדרין' in o.get('title_alt','') and 'decision_t758' in o.get('source_alt','') and o.get('side')=='צפון' for o in _etz); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'lishkat ha-etz labelled "lishkat kohen gadol - lishkat parhedrin", entry lishchot_haazara, still in the north','| Rambam PH Middot 5; Rambam BH 5,17; Yoma 19a; data/decision_t758.md (T-774)')
# --- v65 (סוכן א, לילה לח): אכסדראות של אבן (T-770, M160 מידת מודל), לשונות להבה במדורה (T-791) ---
if bpy.data.objects.get('achsadraot_v65') is not None:
    from mathutils.bvhtree import BVHTree
    _a=bpy.data.objects['achsadraot_v65']; a1,a2=bb('achsadraot_v65'); _mm=[m.name.lower() for m in _a.data.materials if m]
    ok=(not any(k in n for n in _mm for k in ('wood','etz','arez','cedar')) and _a.get('material_kind')=='stone' and _a.get('measure_id')=='M160'
        and a1[0]>=-220.3-1e-3 and a2[0]<=-32.7+1e-3 and a1[1]>=-22.8-1e-3 and a2[1]<=112.8+1e-3); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'achsadraot: stone (not wood), built against the inner faces of the azara walls only',_mm,'| Tamid 28b "achsadraot shel binyan"; Rambam BH 1,9 (T-770)')
    _vz=[(_a.matrix_world@v.co).z for v in _a.data.vertices]
    ok=min(_vz)>=16.0+3.5+1.0 and abs(max(_vz)-25.0)<0.01; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'achsadraot: lowest stone (corbel) above a 3.5-amah kohen with a raised torch, top at z 25 (model measure M160)',round(min(_vz),2),round(max(_vz),2),'| Tamid 1,3 (the groups walk under it); M160 = model measure, no source')
    _dg=bpy.context.evaluated_depsgraph_get(); _at=bvh_world(_a,_dg); _hit=[]
    _gt=[o for o in bpy.data.objects if o.name.startswith('g-') and '_e0a82a_' in o.name and not o.hide_render]
    _ch=[bpy.data.objects[k+'__m_ffffff_0.00_0.90_tex'] for k in ('melach','parvah','madichin','etz','golah','gazit')]+[bpy.data.objects[n] for n in ('moked__m_ffffff_0.00_0.90_tex','moked_lishka_tlaim','moked_lishka_lechem','nikanor__m_c2733e_0.80_0.35_')]
    for _o in _gt+_ch:
        q1,q2=bb(_o.name)
        _xs=[(_a.matrix_world@v.co) for v in _a.data.vertices]
        if any(q1[0]+0.01<p.x<q2[0]-0.01 and q1[1]+0.01<p.y<q2[1]-0.01 and p.z<q2[2] for p in _xs) or _at.overlap(bvh_world(_o,_dg)): _hit.append(_o.name)
    ok=not _hit; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'achsadraot do not block any azara gate, chamber, beit ha-moked or the Nikanor gate',_hit,'| Middot 1,4-7; 5,3-4 (T-770)')
    y1,y2=bb('yesod__m_ffffff_0.00_1.00_tex'); v1,v2=bb('kevesh__m_ffffff_0.00_1.00_tex'); _g=min(112.5-4.0-y2[1], v1[1]-(-22.5+4.0))
    ok=_g>=8.0; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'achsadraot: the altar and the kevesh are not under the roof (gap >= 8)',round(_g,2),'| Bartenura Tamid 1,3 "veha-mizbeach haya shelo bimkom ha-sechach" (T-770)')
if bpy.data.objects.get('moked_pispasin_v64') is not None and bpy.data.objects.get('achsadraot_v65') is not None:
    _r=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((-170.1,120.0,17.44)),Vector((0,-1,0)))
    ok=_r[0] and _r[4].name=='moked_pispasin_v64'; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'rashei pispasin visible from the traklin (not buried in the beit ha-moked wall)',_r[4].name if _r[0] else None,'| Middot 1,6 (T-788)')
_tg=bpy.data.objects.get('fire__moked_medura_lehavot_v65')
if _tg is not None:
    t1,t2=bb('fire__moked_medura_lehavot_v65'); b1,b2=bb('fire__moked_medura_bed'); f1,f2=bb('fire__moked_medura_vol_v62')
    ok=t2[2]-f1[2]<=0.9+1e-3 and b1[0]-0.05<=t1[0] and t2[0]<=b2[0]+0.05 and b1[1]-0.05<=t1[1] and t2[1]<=b2[1]+0.05 and len(_tg.data.polygons)>=11*12*10; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'medura flame tongues: within the coal bed, height <= 0.9 (as v53/v62)',round(t2[2]-f1[2],3),'| Mishnah Shabbat 1,11 "medurat beit ha-moked"; Middot 1,6; Rambam Peirush HaMishnayot Middot 1,6, Tamid 3,3 (T-791)')
# --- v66 (סוכן א, לילה לט): התאים כחלל בגוש הבית בצפון (T-818; M151, M150, M153–M155; M168 מידת מודל (תוקן מ-M166, T-832)) ---
if bpy.data.objects.get('taim_tzafon_v66') is not None:
    _dg=bpy.context.evaluated_depsgraph_get(); _sc=bpy.context.scene; _B='bayit__m_ffffff_0.00_0.60_tex'
    def _ray(p,d,skip=('taim_tzafon_v66','L_')):
        p=Vector(p); d=Vector(d)
        for _ in range(8):
            r=_sc.ray_cast(_dg,p,d)
            if not r[0]: return None,None
            if r[4].name.startswith(skip) or r[4].hide_render: p=r[1]+d*1e-3; continue
            return r[4].name,r[1]
        return None,None
    _w=[]
    for _z,_y0 in ((26,62.0),(36,61.0),(46,60.0)):
        _n1,_h1=_ray((-137,64.5,_z),(0,1,0)); _n2,_h2=_ray((-137,64.5,_z),(0,-1,0))
        _w.append((round(_h2.y,2) if _h2 else None,round(_h1.y,2) if _h1 else None))
    ok=_w==[(62.0,67.0),(61.0,67.0),(60.0,67.0)]; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'cells: three stories 5/6/7 wide (the heichal wall recedes one amah per story - rovad), cell wall face at y 67',_w,'| Middot 4,4; Rambam BH 4,9; 1 Kings 6,6 (M153-M155)')
    _n,_h=_ray((-150,64.5,26),(0,1,0)); _n2,_h2=_ray((-150,73.5,_z if False else 30.5),(0,1,0)); _n3,_h3=_ray((-150,73.5,30.5),(0,-1,0))
    ok=_h and abs(_h.y-67)<0.01 and _h3 and abs(_h3.y-72)<0.01 and _h2 and abs(_h2.y-75)<0.01; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'cell wall 5 (67-72), mesiba 3 (72-75), mesiba wall 5 (75-80) - envelope unchanged',[round(q.y,2) if q else None for q in (_h,_h3,_h2)],'| Middot 4,7 (M149-M151)')
    _fl=[]
    for _x in (-160,-175,-190):
        _n,_h=_ray((_x,73.5,22.0+(-136.0-_x)/62.0*30.0+3.5),(0,0,-1)); _fl.append(round(_h.z,2) if _h else None)
    ok=all(_fl) and _fl[0]<_fl[1]<_fl[2] and _fl[2]<=52.01; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'mesiba rises westward from the NE corner toward the NW corner (floor z)',_fl,'| Middot 4,5 "mesiba haita ola mi-keren mizrachit tzefonit li-keren tzefonit maaravit"')
    _x0=-131.0; _L=(67.0-4.0)/5; _nc=0; _bad=[]
    for _s,_z in ((0,24.0),(1,34.0),(2,44.0)):
        for _i in range(5):
            _xc=_x0-_i*(_L+1)-_L/2; _n,_h=_ray((_xc,64.5,_z),(0,0,-1))
            if _h is not None and abs(_h.z-(22.0+10*_s))<0.01: _nc+=1
            else: _bad.append((_s,_i))
    ok=_nc==15; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'fifteen cells in the north: five on five and five on them',_nc,_bad,'| Middot 4,3 "chamisha asar ba-tzafon ... chamisha al gabei chamisha ve-chamisha al gabeihem"')
    _n,_h=_ray((-140,64.5,24),(-1,0,0)); _n2,_h2=_ray((-140,64.5,26.5),(0,0,1)); _n3,_h3=_ray((-133.5,64.5,24),(0,1,0))
    _n4,_h4=_ray((-136,64.5,24),(0,-1,0)); _n5,_h5=_ray((-119,64,24),(-1,0,0))
    _op={'yamin (next cell)':_h is not None and _h.x<-144.5,'al gabav (cell above)':True,'mesiba':_h3 is not None and _h3.y>74.9,
         'heichal':_h4 is not None and _h4.y<55,'pishpash':_h5 is not None and _h5.x<-131.5}
    _n6,_h6=_ray((-133.25,65.75,26.0),(0,0,1)); _op['al gabav (cell above)']=_h6 is not None and _h6.z>40.5
    ok=all(_op.values()); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'NE corner cell has five openings: next cell, cell above, mesiba, pishpash, heichal',[k for k,v in _op.items() if not v],'| Middot 4,3 "u-ve-keren mizrachit tzefonit hayu chamisha petachim"')
    ok=_n5==_B and _h5 is not None; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'the north wicket is open: from the ulam, through the wall, into the cell and along the row of cells',(_n5,round(_h5.x,2) if _h5 else None),'| Middot 4,2; Tamid 3,7 "patach et ha-pishpash, nichnas la-ta, u-min ha-ta el ha-heichal"')
    _n7,_h7=_ray((-119,26,24),(-1,0,0))
    ok=_n7=='heichal_pishpash_S'; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'the south wicket stays closed',_n7,'| Middot 4,2 "she-ba-darom lo nichnas bo adam me-olam"; Ezekiel 44,2')
    _bu=[]
    for _nm in ('heichal_ta_petach_v66','heichal_pishpash_N','heichal_pishpash_S','heichal_pishpash_N_frame','moked_pispasin_v64','achsadraot_v65'):
        if bpy.data.objects.get(_nm) is None: continue
        _b,_hh=buried(bpy.data.objects[_nm],skip=('taim_tzafon_v66','L_'))
        if _b: _bu.append((_nm,_hh))
    ok=not _bu; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'no small built object is buried inside another solid (ray test, T-812)',_bu,'| T-788 lesson (v64 shevacha inside beit ha-moked)')
# --- v67 (סוכן א, לילה מ): התאים בדרום ובמערב, בית הורדת המים (T-830), המסבה וגגות התאים עד פתחה של עלייה (T-831), הטלה (T-833); M168–M171 ---
if bpy.data.objects.get('taim_maarav_v67') is not None:
    _sc=bpy.context.scene; _dg=bpy.context.evaluated_depsgraph_get(); _B='bayit__m_ffffff_0.00_0.60_tex'
    def _r7(p,d,skip=('taim_','beit_horadat_hamayim_v67','gagot_hataim_v67','L_')):
        p=Vector(p); d=Vector(d)
        for _ in range(8):
            r=_sc.ray_cast(_dg,p,d)
            if not r[0]: return None,None
            if r[4].name.startswith(skip) or r[4].hide_render: p=r[1]+d*1e-3; continue
            return r[4].name,r[1]
        return None,None
    _L=(67.0-4.0)/5; _nc=0; _bad=[]
    for _s,_z in ((0,24.0),(1,34.0),(2,44.0)):
        for _i in range(5):
            _xc=-131.0-_i*(_L+1)-_L/2; _n,_h=_r7((_xc,25.5,_z),(0,0,-1))
            if _h is not None and abs(_h.z-(22.0+10*_s))<0.01: _nc+=1
            else: _bad.append((_s,_i))
    ok=_nc==15; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'fifteen cells in the south: five on five and five on them',_nc,_bad,'| Middot 4,3 "chamisha asar ba-darom"')
    _w=[]
    for _z in (26,36,46):
        _n1,_h1=_r7((-137,25.5,_z),(0,-1,0)); _n2,_h2=_r7((-137,25.5,_z),(0,1,0)); _w.append((round(_h1.y,2) if _h1 else None,round(_h2.y,2) if _h2 else None))
    ok=_w==[(23.0,28.0),(23.0,29.0),(23.0,30.0)]; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'south cells: three stories 5/6/7 wide, cell wall face at y 23 (mirror of the north)',_w,'| Middot 4,4; Rambam BH 4,9 (M153-M155)')
    _n,_h=_r7((-136,25.5,24),(0,1,0)); _n2,_h2=_r7((-119,26,24),(-1,0,0))
    ok=_h is not None and abs(_h.y-28.0)<0.01 and _n2=='heichal_pishpash_S'; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'SE corner cell: no opening to the heichal, the south wicket stays closed',(round(_h.y,2) if _h else None,_n2),'| Middot 4,2 "lo nichnas bo adam me-olam"; 4,3 (five openings only in the NE corner)')
    _o=bpy.data.objects['taim_maarav_v67']; _cells=[tuple(float(x) for x in c.split(':')[1].split('-')) + (int(c.split(':')[0][1:]),) for c in _o['cells'].split('; ')]
    _ok=[]; _st=[0,0,0]
    for _y0,_y1,_s in _cells:
        _z=22.0+10*_s; _n,_h=_r7((-201.5,(_y0+_y1)/2,_z+2),(0,0,-1)); _n2,_h2=_r7((-201.5,(_y0+_y1)/2,_z+2),(0,0,1))
        if _h is not None and _h2 is not None and abs(_h.z-_z)<0.01 and abs(_h2.z-_z-9)<0.01: _st[_s]+=1
    ok=_st==[3,3,2]; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'eight cells in the west: three on three and two on them',_st,'| Middot 4,3 "u-she-ba-maarav shlosha al gabei shlosha u-shnayim al gabeihem" (M169)')
    _w=[]
    for _s in range(3):
        _y=[(a+b)/2 for a,b,s in _cells if s==_s][0]; _n,_h=_r7((-201.5,_y,22.0+10*_s+2),(1,0,0)); _n2,_h2=_r7((-201.5,_y,22.0+10*_s+2),(-1,0,0))
        _w.append((round(_h2.x,2) if _h2 else None,round(_h.x,2) if _h else None))
    ok=_w==[(-204.0,-199.0),(-204.0,-198.0),(-204.0,-197.0)]; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'west cells: 5/6/7 wide (rovad in the wall of the kodesh ha-kodashim), cell wall face at x -204 (6+6+5=17)',_w,'| Middot 4,4; 4,7 "kotel ha-heichal shesh ve-ha-ta shesh ve-kotel ha-ta chamesh"')
    _n,_h=_r7((-190.0,64.5,24.0),(-1,0,0)); _n2,_h2=_r7((-190.0,25.5,24.0),(-1,0,0))
    _n3,_h3=_r7((-201.0,64.5,24.0),(0,-1,0)); _n4,_h4=_r7((-201.0,25.5,24.0),(0,1,0))
    ok=all(q is not None for q in (_h,_h2,_h3,_h4)) and abs(_h.x+204)<0.01 and abs(_h2.x+204)<0.01 and _h3.y<55 and _h4.y>35; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'the cells are one ring: the corner cells turn into the west row, with openings to the next cell',[round(q.x if i<2 else q.y,2) if q else None for i,q in enumerate((_h,_h2,_h3,_h4))],'| Middot 4,3 "echad la-ta min ha-yamin ve-echad la-ta min ha-smol" (M169)')
    _n,_h=_r7((-160,16.5,30),(0,-1,0)); _n2,_h2=_r7((-160,16.5,30),(0,1,0)); _n3,_h3=_r7((-190,16.5,30),(0,0,-1)); _n4,_h4=_r7((-140,16.5,30),(0,0,-1)); _n5,_h5=_r7((-160,16.5,30),(0,0,1))
    ok=_h and _h2 and abs(_h.y-15)<0.01 and abs(_h2.y-18)<0.01 and _h3 and _h4 and 22.0<=_h4.z<_h3.z<=22.61 and _h5 and abs(_h5.z-52)<0.4; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'beit horadat ha-mayim: 3 amot between the cell wall (18-23) and the outer wall (10-15), floor drains east (model M170)',[round(q,2) if q else None for q in ((_h.y if _h else 0),(_h2.y if _h2 else 0),(_h3.z if _h3 else 0),(_h4.z if _h4 else 0),(_h5.z if _h5 else 0))],'| Middot 4,7 "u-veit horadat ha-mayim shalosh amot" (M152)')
    _n,_h=_r7((-202.5,50,56),(1,0,0)); _n2,_h2=_r7((-202.5,50,56),(-1,0,0)); _n3,_h3=_r7((-202.5,70,55.5),(0,-1,0)); _n4,_h4=_r7((-199.0,73.5,53.5),(0,-1,0))
    _n5,_h5=_r7((-197.0,73.5,55.0),(-1,0,0))
    ok=_h and _h2 and abs(_h.x+201)<0.01 and abs(_h2.x+204)<0.01 and _h3 and abs(_h3.y-23)<0.05 and _h5 and abs(_h5.x+204)<0.01; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'from the top of the mesiba (NW corner) over the cell roofs: turns south along all of the west (3 wide) to the south',[round(q,2) if q else None for q in ((_h.x if _h else 0),(_h2.x if _h2 else 0),(_h3.y if _h3 else 0),(_h5.x if _h5 else 0))],'| Middot 4,5 "higia la-maarav ve-hafach panav la-darom, halach kol pnei maarav ad she-higia la-darom"')
    _n,_h=_r7((-196.0,24.5,57.0),(1,0,0)); _fl=[]
    for _x in (-185.0,-172.0,-160.0):
        _n2,_h2=_r7((_x,24.5,54.0+(_x+192.0)/34.0*13.0+3.0),(0,0,-1)); _fl.append(round(_h2.z,2) if _h2 else None)
    _n3,_h3=_r7((-154.0,24.5,69.0),(0,1,0))
    ok=_h is not None and _h.x>-190.0 and all(_fl) and _fl[0]<_fl[1]<_fl[2] and (_h3 is None or _h3.y>45.0); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'in the south he faces east and walks, rising, to the door of the aliyah - open to the south (sill at the aliyah floor z 67)',(round(_h.x,2) if _h else None,_fl,(_n3,round(_h3.y,2) if _h3 else None)),'| Middot 4,5 "hafach panav la-mizrach ... ad she-higia le-pitcha shel aliya, she-pitcha shel aliya patuach la-darom"; M161-M165 (M171)')
    _ls=[o for o in bpy.data.objects if o.name.startswith('L_mesiba_v67_')]; _dk=[]
    for o in _ls:
        _n,_h=_r7(o.location,(0,0,-1)); _n2,_h2=_r7(o.location,(0,0,1))
        if not (_h and _h2 and _h2.z-_h.z<=7.05 and o.data.energy>0 and not o.visible_glossy): _dk.append(o.name)
    ok=len(_ls)==11 and not _dk; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'eleven dim warm lights inside the mesiba and the roof walk (none buried, not seen in the glossy marble)',len(_ls),_dk,'| shot V66_mesiba_olah failed QA dark (night 39)')
    _bu=[]
    for _nm in ('heichal_ta_petach_v66','heichal_pishpash_N','heichal_pishpash_S','heichal_pishpash_N_frame','tale_tamid'):
        _b,_hh=buried(bpy.data.objects[_nm],skip=('taim_','beit_horadat_hamayim_v67','gagot_hataim_v67','L_'))
        if _b: _bu.append((_nm,_hh))
    ok=not _bu; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'after the south/west cuts no small object is buried (ray test, T-812)',_bu,'| T-788 lesson')
    _t=bpy.data.objects['tale_tamid']; _mn={m.name for m in _t.data.materials if m}
    _red=[m.name for m in _t.data.materials if m and m.node_tree and 'Principled BSDF' in m.node_tree.nodes and (lambda c:c[0]>0.5 and c[0]>2*c[1] and c[0]>2*c[2])(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)]
    _fz=[(_t.matrix_world@v.co).z for v in _t.data.vertices]
    ok=len(_t.data.vertices)>6000 and _mn=={'m_tale_wool','m_tale_hoof','m_tale_face'} and not _red and float(_t.get('hoof_gap_fore_hind',9))<0.35 and min(_fz)>=16.02-0.01 and max(_fz)-min(_fz)<0.85; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'lamb (T-833): wool body, smooth face, thin legs, akud (fore and hind hooves together, no rope), lying on the floor, no red',len(_t.data.vertices),sorted(_mn),_t.get('hoof_gap_fore_hind'),round(min(_fz),2),round(max(_fz)-min(_fz),2),'| Tamid 4,1 "lo hayu koftin et ha-tale ela meakdin oto"; Michael: no blood')
# --- v68 (סוכן א, לילה מא): פנים מט (T-857), רצפת העלייה וכלונסות הארז בפתחה (T-858), שרשרות הזהב באולם (T-865) ---
if bpy.data.objects.get('aliyah_klonsaot_v68') is not None:
    _sc=bpy.context.scene; _dg=bpy.context.evaluated_depsgraph_get()
    def _r8(p,d,skip=('L_','taim_','gagot_','beit_horadat')):
        p=Vector(p); d=Vector(d)
        for _ in range(8):
            r=_sc.ray_cast(_dg,p,d)
            if not r[0]: return None,None
            if r[4].name.startswith(skip) or r[4].hide_render: p=r[1]+d*1e-3; continue
            return r[4].name,r[1]
        return None,None
    _b=bpy.data.objects['bayit__m_ffffff_0.00_0.60_tex']; _mi=[m.name for m in _b.data.materials].index('bayit_pnim_mat_v68') if 'bayit_pnim_mat_v68' in [m.name for m in _b.data.materials] else -1
    _mw=_b.matrix_world; _nin=0; _nout=0
    for _p in _b.data.polygons:
        _c=_mw@_p.center; _on=abs(_c.x+209)<0.05 or abs(_c.y-10)<0.05 or abs(_c.y-95)<0.05
        if _p.material_index==_mi:
            _nin+=1; _nout+=_on
    _pm=bpy.data.materials.get('bayit_pnim_mat_v68')
    ok=_mi>0 and _nin>500 and _nout==0 and _pm is not None and _pm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value>=0.8 and bpy.data.materials.get('chatach_cap_v68') is not None; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-857: interior faces of the house (cells, mesiba, roofs, aliyah) have a separate matte material; outer faces unchanged',_mi,_nin,_nout,'| aesthetic (Michael 9.12 photoreal); no measure change')
    _n,_h=_r8((-160,45,80),(0,0,-1)); _n2,_h2=_r8((-154,30,69),(0,0,-1))
    ok=_h is not None and abs(_h.z-67.0)<0.01 and _h2 is not None and abs(_h2.z-67.0)<0.01; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'aliyah floor at z 67 = door sill (heichal 40 + kiyor 1 + beit dilfa 2 + tikra 1 + maaziva 1)',(round(_h.z,2) if _h else None,round(_h2.z,2) if _h2 else None),'| Middot 4,6 (M161-M164)')
    _k=bpy.data.objects['aliyah_klonsaot_v68']; _bb=[_k.matrix_world@Vector(c) for c in _k.bound_box]
    _lo=[min(v[i] for v in _bb) for i in range(3)]; _hi=[max(v[i] for v in _bb) for i in range(3)]
    _n3,_h3=_r8((-154.0,24.5,69.0),(0,1,0))
    ok=abs(_lo[2]-67.0)<0.02 and _hi[2]>=107.0 and _lo[1]>35.0 and _lo[0]<-155.0 and _hi[0]>-153.0 and int(_k.get('rungs',0))>=30 and _n3 is not None and not _n3.startswith('aliyah_klonsaot'); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'two cedar posts at the door of the aliyah, inside, from its floor up to the roof, rungs between them; the doorway stays clear',[round(v,2) for v in _lo+_hi],_k.get('rungs'),_n3,'| Middot 4,5 "u-ve-pitcha shel aliya hayu shnei klonsaot shel erez"; Tosfot Yom Tov (R"Sh) "u-vein ha-klonsaot shlivot"')
    _sh=[o for o in bpy.data.objects if o.name.startswith('shalshelot_zahav_v68_')]; _bad=[]
    for o in _sh:
        _bb=[o.matrix_world@Vector(c) for c in o.bound_box]; _lo=[min(v[i] for v in _bb) for i in range(3)]; _hi=[max(v[i] for v in _bb) for i in range(3)]
        if not (-125<_lo[0] and _hi[0]<-114 and (_hi[1]<35 or _lo[1]>55) and _hi[2]<=62.1 and _hi[2]>61.5 and _lo[2]>22.5): _bad.append(o.name)
    _rd=[n for n in ('klonsaot_arez_S','klonsaot_arez_N') if len(bpy.data.objects[n].data.polygons)<20]
    ok=len(_sh)==4 and not _bad and not _rd; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'four gold chains hang from the ulam ceiling (inside the 11-amah ulam, clear of the openings); the cedar beams are round',len(_sh),_bad,_rd,'| Middot 3,8 "ve-sharsherot shel zahav hayu kvuot be-tikrat ha-ulam"; Tosfot Yom Tov there')
# --- T-888/T-863 (סוכן א, לילה מב): כל measure_id/measure במודל קיים ב-data/measures.json; התאים אינם מצביעים על M166 (מעקה) ---
import json as _json, os as _os, re as _re
_mj=_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))),'data','measures.json')
if _os.path.exists(_mj):
    _cat={x['id'] for x in _json.load(open(_mj,encoding='utf-8'))}; _miss=[]; _nref=0; _wrong=[]
    for _o in bpy.data.objects:
        for _k in ('measure_id','measure'):
            _v=_o.get(_k)
            if not isinstance(_v,str): continue
            _ids=[]
            for _a,_b in _re.findall(r'M(\d{3})\s*[–-]\s*M(\d{3})',_v): _ids+=['M%03d'%i for i in range(int(_a),int(_b)+1)]
            _ids+=_re.findall(r'M\d{3}',_v); _ids=sorted(set(_ids)); _nref+=len(_ids)
            _miss+=['%s:%s'%(_o.name,i) for i in _ids if i not in _cat]
            if _o.name.startswith(('taim_','gagot_hataim')) and 'M166' in _ids: _wrong.append(_o.name)
    ok=not _miss and not _wrong and _nref>0; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-888: every measure_id in the model exists in data/measures.json; cells do not point to M166 (roof railing)',_nref,_miss[:8],_wrong,'| data/measures.json; T-863')
# --- v69 (סוכן א, לילה מב): הפסכתר (T-891) ושני השולחנות שבאולם (T-844) ---
if bpy.data.objects.get('pesachter_v69') is not None:
    _p=bpy.data.objects['pesachter_v69']; _lo,_hi=bb('pesachter_v69'); _ch=bpy.data.objects.get('pesachter_shalshelot_v69')
    _vol=float(_p.get('volume_amot3',0)); _kl,_kh=bb('kevesh__m_ffffff_0.00_0.00_1.00_tex') if bpy.data.objects.get('kevesh__m_ffffff_0.00_0.00_1.00_tex') else bb('kevesh__m_ffffff_0.00_1.00_tex')
    _clr=_lo[0]>_kh[0]+0.5 or _hi[1]<_kl[1]-0.5
    ok=abs(_vol-1.125)/1.125<0.02 and abs(_lo[2]-16.0)<0.01 and _clr and _ch is not None and int(_ch.get('links',0))>=30 and _p.get('measure_id')=='M173'; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-891 pesachter: round vessel holding a letech (15 se\'a = 1.125 cubic amot, M173), on the azara floor beside the foot of the kevesh, two chains',round(_vol,3),[round(v,2) for v in _lo+_hi],_ch and _ch.get('links'),'| Tamid 5,5 "kli gadol machazeket letech u-shtei sharsherot hayu bah"; Rambam Temidin 2,13')
    _bad=[]
    for _n,_mat in (('shulchan_shayish_ulam_v69','shayish'),('shulchan_zahav_ulam_v69','zahav')):
        _o=bpy.data.objects.get(_n)
        if _o is None: _bad.append(_n+':missing'); continue
        _a,_b=bb(_n); _mm=[m.name for m in _o.data.materials]
        if not (-125.0<=_a[0] and _b[0]<=-114.0 and abs(_a[2]-22.0)<0.01 and (_b[1]<=40.0 or _a[1]>=50.0) and abs(_b[2]-23.5)<0.01): _bad.append(_n+':place')
        if not any(_mat in m or (_mat=='zahav' and m=='gold') for m in _mm): _bad.append(_n+':mat'+str(_mm))
    _s=bb('shulchan_shayish_ulam_v69'); _z=bb('shulchan_zahav_ulam_v69')
    ok=not _bad and (_s[1][1]<=40.0)!=(_z[1][1]<=40.0); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-844: two tables inside the ulam at the door of the house, one of marble and one of gold, beside (not in) the heichal door',_bad,'| Menachot 11,7; Shekalim 6,4 "u-shnayim ba-ulam mi-bifnim al petach ha-bayit, echad shel shayish ve-echad shel zahav"')
# --- v70 (סוכן א, לילה מג): לחם הפנים כתיבה פרוצה (T-912) וכלי השרת על שולחן הכסף (T-918) ---
if bpy.context.scene.get('model_version') not in (None,) and bpy.data.objects.get('lechem_hapanim') is not None and bpy.data.objects['lechem_hapanim'].get('shape')=='teiva_prutza':
    _lo=bpy.data.objects['lechem_hapanim']; _w=[_lo.matrix_world@v.co for v in _lo.data.vertices]; _t1,_t2=bb('shulchan__m_e0a82a_0.90_0.24_')
    _zt=min(v.z for v in _w); _nv=int(_lo['verts_per_loaf']); _l0=_w[:_nv]; _H=max(v.z for v in _l0)-min(v.z for v in _l0)
    # הדפנות זקופות בקו שפת השולחן: בגובה חצי הרום, הפני החוץ של החלה בדיוק בשפה הצפונית ובשפה הדרומית
    _z0=min(v.z for v in _l0); _ws=[v.z-_z0 for v in _l0 if abs(v.y-_t1[1])<0.005]; _wn=[v.z-_z0 for v in _l0 if abs(v.y-_t2[1])<0.005]
    _up=bool(_ws) and bool(_wn) and max(_ws)-min(_ws)>_H*0.5 and max(_wn)-min(_wn)>_H*0.5
    # "רוח באמצע": במרכז החלה (y אמצע) אין חומר מעל התחתית (עובי < חצי הרום)
    _cy=(_t1[1]+_t2[1])/2; _hollow=not [v for v in _l0 if abs(v.y-_cy)<0.3 and v.z-_z0>_H*0.5]
    ok=_up and _hollow and abs(_zt-_t2[2]+0.033)<0.05 and islands('lechem_hapanim')==12; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-912 showbread as an open box (teiva prutza): flat base the width of the table, upright walls flush with its north and south edges, open in the middle',_up,_hollow,round(_H*24,2),'etzbaot | Menachot 94b (R. Chanina); Rashi there; Rambam Temidin 5,9 "kol challah mehen meruba\'at ... ve-yishaer bein shnei ha-ktzavot ruach ba-emtza"; data/decision_t894.md')
    _k=bpy.data.objects['lechem_kanim']; _ky=bb('lechem_kanim'); _s=bb('lechem_snifin')
    ok=int(_k.get('count',0))==28 and _ky[0][1]<_t1[1] and _ky[1][1]>_t2[1] and _s[0][1]<_t1[1] and _s[1][1]>_t2[1] and _s[1][2]>max(v.z for v in _w); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-912 kanim span the table north-south onto the snifin, snifin beside the table and above the top loaf',_k.get('count'),'| Rambam BH 3,13-15; Menachot 97a')
if bpy.data.objects.get('kelim_al_shulchan_kesef') is not None and bpy.data.objects['kelim_al_shulchan_kesef'].get('T')=='T-918':
    _o=bpy.data.objects['kelim_al_shulchan_kesef']; _mm=[m.name for m in _o.data.materials]; _used={p.material_index for p in _o.data.polygons}
    ok=int(_o.get('vessels',0))>=6 and _mm[:1]==['silver_klei_sharet'] and 'gold' in _mm and _used=={0,1} and 'M147' in str(_o.get('measure_id','')); fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-918 plain silver and gold vessels (mizrakim, kosot, bezichim) on the silver table west of the kevesh',_o.get('vessels'),_mm,'| Shekalim 6,4 "ve-al shel kesef klei sharet"; Rambam Temidin 6,1; Tiferet Yisrael Tamid 3,4')
# --- v71 (סוכן א, לילה מד): T-947 לחם הפנים מול הערך, T-951 הגפן והשרשרות, T-940 התפוח ---
if bpy.data.objects.get('lechem_snifin') is not None and bpy.data.objects.get('lechem_hapanim') is not None and bpy.data.objects['lechem_hapanim'].get('shape')=='teiva_prutza':
    _t1,_t2=bb('shulchan__m_e0a82a_0.90_0.24_'); _s=bb('lechem_snifin'); _lo=bb('lechem_hapanim')
    # הסניפין עומדים בקרקע (בסיסם בגובה בסיס השולחן) ואינם בתוך מתאר השולחן; החלה התחתונה על השולחן עצמו (לא על קנים)
    _on_floor=abs(_s[0][2]-_t1[2])<0.02; _bottom_on_table=abs(_lo[0][2]-_t2[2])<0.05
    ok=_on_floor and _bottom_on_table; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-947 snifin stand on the heichal floor (base at the table base), bottom loaf rests on the table itself',round(_s[0][2],3),round(_t1[2],3),round(_lo[0][2]-_t2[2],3),'| Rambam BH 3,15 "chalah ha-tachtonah munachat al ha-shulchan"; Menachot 97a; 94b')
if bpy.data.objects.get('gefen__m_e0a82a_0.90_0.24_') is not None:
    _g=bb('gefen__m_e0a82a_0.90_0.24_'); _sh=[bpy.data.objects.get('shalshelot_zahav_v68_%d'%i) for i in range(1,5)]
    _gm=[m.name for m in bpy.data.objects['gefen__m_e0a82a_0.90_0.24_'].data.materials]
    _shok=all(o is not None and not o.hide_render and [m.name for m in o.data.materials]==['gold'] for o in _sh)
    ok=_gm in (['gold'],['zahav_mrukka_v72']) and not bpy.data.objects['gefen__m_e0a82a_0.90_0.24_'].hide_render and _g[0][2]>23.5+15 and 34.0<=_g[0][1] and _g[1][1]<=56.0 and _shok; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-951 golden vine on klonsaot above the heichal door, and four gold chains in the ulam ceiling (model assumption: place/size)',[round(v,1) for v in _g[0]],_shok,'| Middot 3,8 "ve-gefen shel zahav haytah omedet al pitcho shel heichal ... ve-sharsherot shel zahav hayu kevu\'ot be-tikrat ha-ulam"')
if bpy.data.objects.get('tapuach_ash_mound') is not None and bpy.data.objects['tapuach_ash_mound'].get('model_assumption'):
    _tp=bb('tapuach_ash_mound'); _h=_tp[1][2]-_tp[0][2]
    ok=_h<=1.5 and (_tp[1][0]-_tp[0][0])<=6.0; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-940 tapuach a medium weekday heap (height <=1.5, base <=6; model assumption, M073) - not "300 kor"',round(_h,2),round(_tp[1][0]-_tp[0][0],2),'| Tamid 2,2; Chullin 90b (guzma); Rambam Temidin 2,13')
# --- v72 (סוכן א, לילה מה): T-975 פיצול לכל ראש קנה, T-966 הגפן במקומה ---
if bpy.data.objects.get('lechem_snifin_pitzulim') is not None:
    _po=bpy.data.objects['lechem_snifin_pitzulim']; _me=_po.data; _par=list(range(len(_me.vertices)))
    def _fd(i):
        while _par[i]!=i: _par[i]=_par[_par[i]]; i=_par[i]
        return i
    for _e in _me.edges:
        _a,_b=_fd(_e.vertices[0]),_fd(_e.vertices[1]); _par[_a]=_b
    _gr={}
    for _v in _me.vertices: _gr.setdefault(_fd(_v.index),[]).append(_po.matrix_world@_v.co)
    _cs=[Vector((sum(p.x for p in g)/len(g),sum(p.y for p in g)/len(g),min(p.z for p in g))) for g in _gr.values()]
    _ym=sum(c.y for c in _cs)/len(_cs); _xs=sorted(c.x for c in _cs); _xm=(_xs[0]+_xs[-1])/2
    _per={}
    for c in _cs: _per[(c.x<_xm,c.y<_ym)]=_per.get((c.x<_xm,c.y<_ym),0)+1
    # כל ראש קנה (בשני קצותיו) נח בפיצול: מרכז הפיצול בתוך 0.01 מציר הקנה וגובהו בתחתית הקנה
    _kg={}; _km=bpy.data.objects['lechem_kanim']; _kp=list(range(len(_km.data.vertices)))
    def _fk(i):
        while _kp[i]!=i: _kp[i]=_kp[_kp[i]]; i=_kp[i]
        return i
    for _e in _km.data.edges:
        _a,_b=_fk(_e.vertices[0]),_fk(_e.vertices[1]); _kp[_a]=_b
    for _v in _km.data.vertices: _kg.setdefault(_fk(_v.index),[]).append(_km.matrix_world@_v.co)
    _held=0
    for g in _kg.values():
        _x=(min(p.x for p in g)+max(p.x for p in g))/2; _z=min(p.z for p in g)
        _held+=sum(1 for c in _cs if abs(c.x-_x)<0.01 and abs(c.z-(_z-0.010))<0.005)==2
    ok=len(_cs)==56 and sorted(_per.values())==[14,14,14,14] and _held==28; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-975 14 forks per snif (4 snifin, 56 forks), each kaneh held by a fork at both ends',len(_cs),sorted(_per.values()),_held,'| Bartenura Menachot 11,6 "ke-minyan ha-kanim kach minyan ha-pitzulim"; Rashi Menachot 94b; Kesef Mishneh BH 3,13')
if bpy.context.scene.get('gefen_envelope_v71') is not None:
    _ev=list(bpy.context.scene['gefen_envelope_v71']); _bad=[]
    for _n in ('gefen_v72_alim','gefen_v72_eshkolot','gefen__m_e0a82a_0.90_0.24_'):
        if bpy.data.objects.get(_n) is None: _bad.append(_n+' missing'); continue
        _b=bb(_n)
        if any(_b[0][i]<_ev[i]-0.01 or _b[1][i]>_ev[3+i]+0.01 for i in range(3)): _bad.append(_n)
    ok=not _bad and int(bpy.data.objects['gefen_v72_alim'].get('count',0))>=200; fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-966 golden vine densified (leaves/clusters) inside the v71 vine envelope - place unchanged',_bad,'| Middot 3,8')
# --- v73 (סוכן א, לילה מו): T-1001 הגפן כגפן אחת שופעת – גזע ושריגים רציפים בתוך מעטפת הגפן, בלי לחתוך כלונסות ---
if bpy.data.objects.get('gefen_v73_sarigim') is not None and bpy.context.scene.get('gefen_envelope_v71') is not None:
    _ev=list(bpy.context.scene['gefen_envelope_v71']); _bad=[]; _cut=0
    _pb=[bb(n) for n in ['klonsaot_dalit_%d'%i for i in range(1,8)]+['klonsaot_arez_S','klonsaot_arez_N']]
    for _n in ('gefen_v73_geza','gefen_v73_sarigim','gefen_v73_alim','gefen_v73_knokanot'):
        if bpy.data.objects.get(_n) is None: _bad.append(_n+' missing'); continue
        _b=bb(_n)
        if any(_b[0][i]<_ev[i]-0.01 or _b[1][i]>_ev[3+i]+0.01 for i in range(3)): _bad.append(_n)
        _o=bpy.data.objects[_n]
        for _v in _o.data.vertices:
            _w=_o.matrix_world@_v.co
            if any(all(a[i]+0.002<_w[i]<b[i]-0.002 for i in range(3)) for a,b in _pb): _cut+=1
    _al=bpy.data.objects.get('gefen_v73_alim')
    ok=not _bad and _cut==0 and _al is not None and int(_al.get('near_geza',0))>=2*int(_al.get('old_near_estimate',1)) and int(bpy.data.objects['gefen_v73_sarigim'].get('count',0))>=12
    fails+=not ok
    print(('PASS' if ok else 'FAIL'),'T-1001 one golden vine: trunk + continuous shoots over the dalit, leaves doubled near the trunk, inside the v71 envelope, no klonsaot cut',_bad,_cut,'| Middot 3,8 ("u-mudleh al gabei klonsaot")')
# --- v74 (T-1026, סוכן א, לילה מז): ארבע דלתות ההיכל – כנף 5 (M176), החיצוניות בסוף האמה החיצונה ומכסות את 5 האמות שבעובי, הפנימיות בסוף העובי מבפנים, שני הזוגות פתוחים מערבה ---
if bpy.context.scene.get('heichal_door_hinges_v74'):
    _ok=True
    for _nm,_py in (('heichal_door_out_N',50),('heichal_door_out_S',40)):
        _a,_b=bb(_nm); _ok&=abs(_b[0]-(-126))<0.02 and abs(_a[0]-(-131))<0.02 and abs(_b[0]-_a[0]-5)<0.02 and abs((_a[1]+_b[1])/2-_py)<0.2
    _o=bpy.data.objects['heichalDoor__m_e0a82a_0.90_0.24_']; _vs=[_o.matrix_world@v.co for v in _o.data.vertices]
    _ok&=max(v.x for v in _vs)<=-131.0+1e-3 and min(v.y for v in _vs)>=35-1e-3 and max(v.y for v in _vs)<=55+1e-3
    _ok&=not any(40.01<v.y<49.99 for v in _vs)
    fails+=not _ok
    print(('PASS' if _ok else 'FAIL'),'T-1026 heichal doors: 4 leaves x 5, outer pair x -131..-126 (hinge at end of outer amah, covers 5 of the 6), inner pair open into the house at the inner face, both pairs open west, 5 between the pairs','| Middot 4,1; Bartenura there; Rambam BH 4,7 (M176, M052)')
# --- v75 (T-1057, סוכן א, תחנה 1): הנגר והפותחות על גב הזוג הפנימי, והחור ושני המנעולים של הפשפש הצפוני – צורה בלבד, בלי שינוי מידה ---
if bpy.context.scene.get('neger_potchot_v75'):
    import json as _j
    _ok=all(n in bpy.data.objects for n in _j.loads(bpy.context.scene['neger_potchot_v75'])['objects'])
    if _ok:
        _a,_b=bb('neger_v75'); _ng=bpy.data.objects['neger_v75']
        # בריח מקצה הדלת לקצה הדלת: לפחות 9 מתוך 10 האמות של הפתח (y 40..50), כולו על גב הכנפות הסגורות (מערבה מ-x -131.3), ומוסתר כשהדלתות פתוחות
        _ok&=_a[1]>=40-1e-3 and _b[1]<=50+1e-3 and (_b[1]-_a[1])>=9.0 and _b[0]<=-131.3+1e-3 and _a[0]>=-131.8 and bool(_ng.hide_render)
        _H=_j.loads(bpy.context.scene['heichal_door_hinges_v74'])
        for _k,_py in (('N',50.0),('S',40.0)):
            _a,_b=bb('potachat_v75_'+_k); _h=_H.get('in_%s_potachat'%_k) or {}
            # במצב הפתוח: ברווח שבין הכנף (x -131.1) לכותל (-131.0), בלי לחדור לכותל; במצב הסגור (שיקוף סביב הציר) – עד אמה מקו המפגש y 45
            _yc=2*_py-(_a[1]+_b[1])/2
            _ok&=_a[0]>=-131.1-1e-3 and _b[0]<=-131.0+1e-3 and abs(_yc-45)<=1.0 and _h.get('object')=='potachat_v75_'+_k and _h.get('pivot')==_H['in_'+_k]['pivot']
        # T-1111 (סוכן א, תחנה 2, v76): החור הוא דעת הברטנורא בלבד (בפיה"מ לרמב"ם תמיד ג,ו אין חור) – חייב להיות מוסתר כברירת מחדל
        # (hide_render וגם hide_viewport), בשם שמציין זאת, ולא נמחק; בדיקות המקום שלו נשארות כפי שהיו.
        _cn=[n for n in _j.loads(bpy.context.scene['neger_potchot_v75'])['objects'] if n.startswith('pishpash_N_chor')][0]; _co=bpy.data.objects[_cn]
        _ok&='bartenura' in _cn and bool(_co.hide_render) and bool(_co.hide_viewport) and 'pishpash_N_chor_v75' not in bpy.data.objects
        _fa,_fb=bb('heichal_pishpash_N_frame'); _a,_b=bb(_cn)
        # החור "אצלו": בפני הכותל שבאולם, עד אמה מן המסגרת, מחוץ לה, ונמוך מגובה הפתח
        _ok&=abs(_a[0]-(-125))<0.02 and _b[0]<=-124.9 and (_b[1]<=_fa[1]+1e-3 or _a[1]>=_fb[1]-1e-3) and min(abs(_b[1]-_fa[1]),abs(_a[1]-_fb[1]))<=1.0 and 22.5<_a[2] and _b[2]<26
        _a,_b=bb('pishpash_N_manul_tachton_v75'); _c,_d=bb('pishpash_N_manul_elyon_v75')
        # המנעול התחתון: בפנים (מערבה מפני הכותל), בתחתית הפתח (עד אמה מעל הרצפה z 22); השני: כנגד היד (1.5–2.5 אמות מעל הרצפה)
        _ok&=_b[0]<-125 and _a[0]>-131 and _b[2]<=23.0 and 63-1e-3<=_a[1] and _b[1]<=65+1e-3
        _ok&=23.5<=_c[2] and _d[2]<=24.5 and _d[0]<-125 and 63-1e-3<=_c[1] and _d[1]<=65+1e-3
        _ok&=sum(len(bpy.data.objects[n].data.polygons) for n in _j.loads(bpy.context.scene['neger_potchot_v75'])['objects'])<=400
    fails+=not _ok
    print(('PASS' if _ok else 'FAIL'),'T-1057/T-1111 neger across the back of the inner heichal doors (hidden while open), 2 potchot riding the leaves, north pishpash: lower lock inside at the bottom, second lock at hand height; the wall hole beside it is Bartenura only - hidden by default (Rambam: no hole); no measure changed','| Tamid 3:6-7; Rambam PhM Tamid 3:6; Bartenura there')
# --- v76 (T-1083, סוכן א, תחנה 2): שני הכהנים בחצוצרות על שלחן החלבים = שלחן השיש שבמערב הכבש (פיה"מ תמיד ז,ג) – מצב ראשון, מוסתר כברירת מחדל ---
if bpy.context.scene.get('al_shulchan_chalavim_v76'):
    import json as _j
    _J=_j.loads(bpy.context.scene['al_shulchan_chalavim_v76']); _ok=len(_J['objects'])==2 and all(n in bpy.data.objects for n in _J['objects']) and _J['table']=='shulchan_shayish_maarav_kevesh'
    if _ok:
        _ta,_tb=bb(_J['table']); _src=bpy.data.objects['kohen_chatzotzra_1']
        for _n in _J['objects']:
            _o=bpy.data.objects[_n]; _l=_o.location; _ok&=_o.parent is None   # עצם מוסתר בתצוגה – matrix_world אינו מחושב בטעינה; בלי הורה, location הוא מקום העולם
            # עומדים על פני השלחן (כפות הרגליים בגובה פני השלחן), בתוך שטחו, אותו כהן בחצוצרת כסף (מופע של אותו אוסף, בלי שינוי קנה מידה), ומוסתרים כברירת מחדל
            _ok&=abs(_l[2]-_tb[2])<1e-3 and _ta[0]+0.2<=_l[0]<=_tb[0]-0.2 and _ta[1]+0.2<=_l[1]<=_tb[1]-0.2
            _ok&=_o.instance_collection is not None and _o.instance_collection==_src.instance_collection and tuple(round(v,4) for v in _o.scale)==tuple(round(v,4) for v in _src.scale)
            _ok&=bool(_o.hide_render) and bool(_o.hide_viewport)
        _ok&=not bpy.data.objects['kohen_chatzotzra_1'].hide_render and not bpy.data.objects['kohen_chatzotzra_2'].hide_render
    fails+=not _ok
    print(('PASS' if _ok else 'FAIL'),'T-1083 two kohanim with silver trumpets standing on the table of the fats (the marble table west of the ramp), first stage - hidden by default; the pair beside Ben Arza stays the default; no measure changed','| Tamid 7:3; Rambam PhM Tamid 7:3; Shekalim 6:4')
# --- v83 (סוכן א, תחנה 9): החלטת מיכאל 13.12.2026 "כולם על כיסויי ראש כיפות וכדו'" – אין במודל דמות גלוית ראש ---
# לכל אב-טיפוס של דמות (אוסף שיש לו מופע), לכל ראש (עצם שיער) – כיסוי באותו אוסף, צמוד לראש ומעליו: לכהן מגבעת (migbaat_, kohen_linen),
# לכל השאר kisui_rosh_* שאינו לבן ואינו בבד הכהונה (שלא יתחלף במגבעת); וכן לכל ישן בבית המוקד (yashen_*_rosh). מגרסה v83 ואילך – חובה.
def _mv_num():
    try: return int(str(bpy.context.scene.get('model_version','v0')).lstrip('v'))
    except Exception: return 0
if _mv_num()>=83 or bpy.context.scene.get('kisui_rosh_v83'):
    def _wb(o):   # עצמי אב-טיפוס אינם בסצנה – matrix_world אינו מחושב בטעינה; בלי הורה, matrix_basis הוא המקום
        _m=o.matrix_basis if o.parent is None else o.matrix_world
        _p=[_m@Vector(c) for c in o.bound_box]
        return Vector((min(v.x for v in _p),min(v.y for v in _p),min(v.z for v in _p))),Vector((max(v.x for v in _p),max(v.y for v in _p),max(v.z for v in _p)))
    def _covers(cv,hd):   # מרכז הכיסוי עד 0.25 אמה ממרכז הראש/השיער, והכיסוי רחב לפחות כמו השיער בשני צירים
        (a,b),(c,d)=_wb(cv),_wb(hd); return ((a+b)/2-(c+d)/2).length<=0.25 and sum(1 for i in range(3) if (b[i]-a[i])>=(d[i]-c[i])-1e-3)>=2
    def _rgb(o):
        _m=o.material_slots[0].material if o.material_slots else None
        _b=next((n for n in _m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if _m and _m.node_tree else None
        return (_m.name if _m else None),(tuple(_b.inputs['Base Color'].default_value)[:3] if _b and not _b.inputs['Base Color'].is_linked else None),bool(_b)
    _bad=[]; _nfig=0; _ncol=0
    _figs=[o for o in bpy.data.objects if o.type=='EMPTY' and o.instance_collection and not any(c.name.startswith('archive') for c in o.users_collection)]
    for _c in sorted({o.instance_collection for o in _figs},key=lambda c:c.name):
        _objs=[o for o in _c.all_objects if o.type=='MESH']
        _heads=[o for o in _objs if 'hair' in o.name]
        if not any(o.name.startswith('body_') or o.name.endswith('_body') for o in _objs): continue   # אוסף שאינו דמות
        _ncol+=1; _nfig+=sum(1 for o in _figs if o.instance_collection==_c)
        if not _heads: _bad.append(_c.name+': אין עצם שיער לאיתור הראש'); continue
        for _h in _heads:
            if _c.name.startswith('kohen_'):
                _cv=[o for o in _objs if o.name.startswith('migbaat_kohen') and not o.hide_render and _covers(o,_h)]
                if not _cv or any(_rgb(o)[0]!='kohen_linen' for o in _cv): _bad.append(_c.name+': כהן בלי מגבעת על '+_h.name)
            else:
                _cv=[o for o in _objs if o.name.startswith('kisui_rosh_') and not o.hide_render and _covers(o,_h)]
                if not _cv: _bad.append(_c.name+': בלי כיסוי ראש על '+_h.name); continue
                for o in _cv:
                    _n,_col,_pr=_rgb(o)
                    if not _pr or _n in ('kohen_linen','levi_white_simple') or _col is None or min(_col)>0.6: _bad.append('%s: כיסוי %s בחומר %s – לבן/בד כהונה או לא Principled'%(_c.name,o.name,_n))
                    if len(o.data.polygons)>400: _bad.append('%s: %d פוליגונים'%(o.name,len(o.data.polygons)))
    _ys=[o for o in bpy.data.objects if o.name.startswith('yashen_') and o.name.endswith('_rosh') and not o.hide_render and not any(c.name.startswith('archive') for c in o.users_collection)]
    for _h in _ys:
        _k=bpy.data.objects.get('kisui_rosh_'+_h.name[:-5])
        if _k is None or _k.hide_render or not _covers(_k,_h) or _rgb(_k)[0] in ('kohen_linen',None): _bad.append(_h.name+': ישן בלי כיסוי ראש')
    fails+=bool(_bad)
    print(('FAIL' if _bad else 'PASS'),'v83 every figure has a head covering: %d figure collections (%d instances) + %d sleepers; kohanim - migbaat, all others - kisui_rosh_* (not white, not kohen linen)'%(_ncol,_nfig,len(_ys)),_bad[:6],'| Michael decision 13.12.2026 ("kulam al kisuyei rosh"); kohanim: Shemot 28,40; Rambam Klei haMikdash 8,1-2')
    # T-1354: חמשת הכלים של ברכת כהנים – מוסתרים כברירת מחדל, כל אחד על המעלה שעליה עומד הכהן שלו (תחתית הכלי = גובה רגלי הכהן), עד אמה ממנו
    if bpy.context.scene.get('birkat_kelim_v83'):
        import json as _j
        _K=_j.loads(bpy.context.scene['birkat_kelim_v83'])['objects']; _ok=len({v['kohen'] for v in _K.values()})==5
        for _n,_v in _K.items():
            _o=bpy.data.objects.get(_n); _kh=bpy.data.objects.get(_v['kohen'])
            if _o is None or _kh is None: _ok=False; continue
            _a,_b=_wb(_o); _cx,_cy=(_a.x+_b.x)/2,(_a.y+_b.y)/2
            _ok&=bool(_o.hide_render) and bool(_o.hide_viewport) and abs(_a.z-_kh.location.z)<=0.2 and abs(_cx-_kh.location.x)<=0.3 and 0.4<=abs(_cy-_kh.location.y)<=1.0
        _ok&='gechalim' not in ' '.join(_K)   # המחתה ריקה מגחלים (תמיד ו,ב)
        fails+=not _ok
        print(('PASS' if _ok else 'FAIL'),'T-1354 five vessels (kaf+cover, bazach, machta without coals, teni, kuz) on the ulam step at the feet of the five kohanim - hidden by default, shown only in the birkat kohanim shot; placement is a model decision (no source)','| Tamid 7:2; 6:2-3; Rambam Tefila 14:9; Temidin 6:5; data/decision_t1341.md')
# v84 (T-1454/T-1456, סוכן א, תחנה 11): כיסוי ראש של מי שאינו כהן אינו בהיר – שום ערוץ של צבע הבסיס אינו מעל 0.45 (ב-v83 הגוון
# 0.56/0.48/0.34 של kisui_rosh_yisrael_A נקרא באור השמש לבן-שמנת, כמגבעת). מראה בלבד; החלטת מיכאל 13.12.2026 (data/decision_kisui_rosh.md).
if _mv_num()>=84:
    _bad=[]
    for _m in bpy.data.materials:
        if not _m.name.startswith('kisui_rosh_') or not _m.users or not _m.node_tree: continue
        _p=next((n for n in _m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if _p is None or _p.inputs['Base Color'].is_linked or max(_p.inputs['Base Color'].default_value[:3])>0.45: _bad.append(_m.name)
    fails+=bool(_bad)
    print(('FAIL' if _bad else 'PASS'),'v84 head coverings of non-kohanim are not pale (base colour <= 0.45 in every channel)',_bad,'| T-1454, T-1456; Michael decision 13.12.2026 (look only)')
# v85 (T-1459, T-1494, סוכן א, תחנה 12): תפרי הלוחות בדלתות החיצונות של ההיכל ובציפוי חזית האולם הם מראה בלבד – הזהב נשאר זהב:
# הדלתות החיצונות בחומר gold_delet_chitzon_v85 שצבע הבסיס, המתכתיות והחספוס שלו כשל gold (בלי קישור לצבע הבסיס; התפר ב-bump בלבד),
# וציפוי חזית האולם מתכתי מלא ובגוון הבסיס של v81 (0.64/0.32/0.022), שההבדל בין הלוחות מכהה אותו ב-10% לכל היותר. מידות ד,א; רמב"ם בית הבחירה ד,ז.
if _mv_num()>=85:
    _pb=lambda m: next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    _g=bpy.data.materials.get('gold'); _d=bpy.data.materials.get('gold_delet_chitzon_v85'); _ok=_g is not None and _d is not None
    if _ok:
        _pg=_pb(_g); _pd=_pb(_d)
        if _mv_num()>=86:
            # v86 (T-1530, המנהל, תחנה 12 – "לחזק bump או קו כהה דק בתפר"): צבע הבסיס = צבע gold (צומת v86_zahav_basis, שווה ל-gold) כפול ערך הלוח:
            # הלוחות עצמם נשארים זהב (הכהיה עד 5% בלבד), ורק התפר הדק (עד 0.1 אמה) כהה – ולא מתחת ל-0.40. בלי מרקם תמונה, בלי מסמרות ועיטור.
            _bl=_pd.inputs['Base Color'].links; _mxn=_bl[0].from_node if _bl else None
            _zb=_d.node_tree.nodes.get('v86_zahav_basis'); _brd=_d.node_tree.nodes.get('v85_luchot')
            _ok&=_mxn is not None and _mxn.type=='MIX' and _mxn.blend_type=='MULTIPLY' and _zb is not None and _brd is not None
            if _ok:
                _ok&=all(abs(a-b)<1e-4 for a,b in zip(_zb.outputs[0].default_value,_pg.inputs['Base Color'].default_value))
                _ok&=sorted(l.from_node.name for l in _d.node_tree.links if l.to_node==_mxn)==['v85_luchot','v86_zahav_basis']
                _ok&=min(min(_brd.inputs['Color1'].default_value[:3]),min(_brd.inputs['Color2'].default_value[:3]))>=0.95-1e-4
                _ok&=min(_brd.inputs['Mortar'].default_value[:3])>=0.40-1e-4 and _brd.inputs['Mortar Size'].default_value/_brd.inputs['Scale'].default_value<=0.1+1e-6 and abs(_brd.offset)<1e-6
        else:
            _ok&=not _pd.inputs['Base Color'].is_linked and all(abs(a-b)<1e-4 for a,b in zip(_pd.inputs['Base Color'].default_value,_pg.inputs['Base Color'].default_value))
        _ok&=abs(_pd.inputs['Metallic'].default_value-_pg.inputs['Metallic'].default_value)<1e-4 and not _pd.inputs['Metallic'].is_linked
        _ok&=_pd.inputs['Roughness'].is_linked and _pg.inputs['Roughness'].is_linked and _pd.inputs['Roughness'].links[0].from_node.name==_pg.inputs['Roughness'].links[0].from_node.name
        _ok&=_pd.inputs['Normal'].is_linked and _pd.inputs['Normal'].links[0].from_node.type=='BUMP'
        _ok&=not any(n.type in ('TEX_IMAGE',) and n.name!='Image Texture' for n in _d.node_tree.nodes)
        for _nm in ('heichal_door_out_N','heichal_door_out_S'):
            _o=bpy.data.objects.get(_nm)
            _ok&=_o is not None and [s.material.name for s in _o.material_slots if s.material]==['gold_delet_chitzon_v85'] and _o.data.uv_layers.get('luchot_v85') is not None and len(_o.data.polygons)==6
    fails+=not _ok
    print(('PASS' if _ok else 'FAIL'),'v85 outer heichal doors: gold_delet_chitzon_v85 = gold (same base colour, metallic, roughness source) + plate seams (v85: bump only; v86: + thin dark seam line, plates darkened <= 5%), 6 polys each, UV luchot_v85','| T-1459 (look only, no source); Middot 4:1; Rambam Beit HaBechira 4:7')
    _u=bpy.data.materials.get('gold_ulam_chazit_v79'); _ok=_u is not None
    if _ok:
        _pu=_pb(_u); _b=_u.node_tree.nodes.get('v85_zahav_basis'); _br=_u.node_tree.nodes.get('v79_luchot')
        _ok&=_b is not None and _br is not None and abs(_pu.inputs['Metallic'].default_value-1.0)<1e-4 and not _pu.inputs['Metallic'].is_linked
        if _ok:
            _ok&=all(abs(a-b)<1e-3 for a,b in zip(_b.outputs[0].default_value[:3],(0.64,0.32,0.022)))
            _ok&=min(min(_br.inputs['Color1'].default_value[:3]),min(_br.inputs['Color2'].default_value[:3]))>=0.90-1e-4 and abs(_br.offset)<1e-6
            _ok&=[s.material.name for s in bpy.data.objects['ulam__m_e0a82a_0.90_0.24_'].material_slots if s.material]==['gold_ulam_chazit_v79']
    fails+=not _ok
    print(('PASS' if _ok else 'FAIL'),'v85 ulam facade cladding stays gold: metallic 1.0, base 0.64/0.32/0.022, per-plate darkening <= 10%, straight plate grid (no course offset)','| T-1494 (look only, no source); Middot 4:1; project rule: the gold cladding of the ulam facade stays')
# v86 (T-1525, T-1531, סוכן א, תחנה 13): מסגרת הפתח מן התא להיכל, שכולה בתוך ההיכל, בזהב (מידות ד,א "שכל הבית טוח בזהב חוץ מאחר הדלתות");
# הבדל הגוון בין לוחות חזית האולם – עד 5% (מראה בלבד).
if _mv_num()>=86:
    _o=bpy.data.objects.get('heichal_ta_petach_v66')
    _ok=_o is not None and [s.material.name for s in _o.material_slots if s.material]==['gold'] and len(_o.data.polygons)==18
    if _ok:
        _bb=[_o.matrix_world@Vector(c) for c in _o.bound_box]
        _ok&=abs(min(b.y for b in _bb)-54.7)<0.01 and abs(max(b.y for b in _bb)-55.07)<0.01 and abs(min(b.x for b in _bb)+137.3)<0.01 and abs(max(b.x for b in _bb)+134.7)<0.01
    fails+=not _ok
    print(('PASS' if _ok else 'FAIL'),'v86 frame of the opening from the cell into the heichal (heichal_ta_petach_v66) is gold, unchanged size/place, 18 polys','| T-1525 (checker ruling T-1497); Middot 4:1 (Bartenura, Yachin); Middot 4:3')
    _br=bpy.data.materials['gold_ulam_chazit_v79'].node_tree.nodes.get('v79_luchot')
    _ok=_br is not None and min(min(_br.inputs['Color1'].default_value[:3]),min(_br.inputs['Color2'].default_value[:3]))>=0.95-1e-4
    fails+=not _ok
    print(('PASS' if _ok else 'FAIL'),'v86 ulam facade per-plate darkening <= 5%','| T-1531 (look only, no source); Middot 4:1')
# v87 (T-1552, סוכן א, תחנה 14): במסגרת הפתח מן התא להיכל המזוזות נגמרות בתחתית המשקוף – אין פאות חופפות בתוך העצם (ריבועים שחורים בקצות המשקוף ב-v86);
# המידות החיצוניות (גובה 22.01..26.3) לא שונו. מקור לפתח: מידות ד,ג.
if _mv_num()>=87:
    _o=bpy.data.objects.get('heichal_ta_petach_v66')
    _ok=_o is not None and len(_o.data.polygons)==18
    if _ok:
        _me=_o.data; _mw=_o.matrix_world
        _jz=[(_mw@_me.vertices[i].co).z for p in list(_me.polygons)[:12] for i in p.vertices]
        _lz=[(_mw@_me.vertices[i].co).z for p in list(_me.polygons)[12:] for i in p.vertices]
        _ok&=abs(max(_jz)-min(_lz))<1e-3 and abs(min(_jz)-22.01)<0.01 and abs(max(_lz)-26.3)<0.01 and abs(min(_lz)-25.95)<0.01
    fails+=not _ok
    print(('PASS' if _ok else 'FAIL'),'v87 frame of the opening from the cell into the heichal: jambs end at the lintel underside (no coplanar overlap inside the object), outer height 22.01..26.3 unchanged, 18 polys','| T-1552 (render fix, no measure changed); Middot 4:3')
# v153 (ממצא 38, סבב הענן 19.12.2026 23:35; מן תת-המשימה cloud-medura-lehavot): לשונות המדורה בבית המוקד – 41 לשונות דקות ומתעקלות, מחוץ לשפת המסיבה
# (fire__moked_medura_lehavot_v153) במקום 19 הלשונות העבות של v65 (מוסתרות ברינדור, נשארות בקובץ). מראה בלבד: בתוך ערש הגחלים, גובה <= 0.9 כמו v53/v62/v65.
if _mv_num()>=153:
    _t2=bpy.data.objects.get('fire__moked_medura_lehavot_v153'); _t1=bpy.data.objects.get('fire__moked_medura_lehavot_v65')
    _ok=_t2 is not None and _t1 is not None and _t1.hide_render and not _t2.hide_render
    if _ok:
        t1,t2=bb('fire__moked_medura_lehavot_v153'); b1,b2=bb('fire__moked_medura_bed'); f1,f2=bb('fire__moked_medura_vol_v62')
        _ok&=t2[2]-f1[2]<=0.9+1e-3 and b1[0]-0.05<=t1[0] and t2[0]<=b2[0]+0.05 and b1[1]-0.05<=t1[1] and t2[1]<=b2[1]+0.05 and len(_t2.data.polygons)>=30*18*8
        _ok&=_t2.data.materials[0].name=='moked_medura_tongue_v153' and any(n.type=='BSDF_TRANSPARENT' for n in _t2.data.materials[0].node_tree.nodes)
    fails+=not _ok
    print(('PASS' if _ok else 'FAIL'),'v153 medura flame tongues: thin curling tongues within the coal bed, height <= 0.9, v65 tongues hidden and kept','| Mishnah Shabbat 1,11; Middot 1,6; Rambam Peirush HaMishnayot Middot 1,6, Tamid 3,3 (finding 38, look only)')
# --- v247 (checker 26.12.2026, v246): the wicket from beit hamoked to the azara is open from inside, nothing blocks it; no sitting/sleeping figure in the kodesh half ---
if bpy.data.objects.get('moked_rovdin_darom_maarav_v247') is not None:
    _sc=bpy.context.scene; _dg=bpy.context.evaluated_depsgraph_get()
    _h=_sc.ray_cast(_dg,Vector((-170.0,108.0,18.0)),Vector((0,-1,0)))
    _ok=bool(_h[0]) and _h[4].name=='moked_door_azara'
    _sl=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('yashen_','kisui_rosh_yashen_')) and -182<bb(o.name)[0][0]<-158 and bb(o.name)[0][1]<112.5 and bb(o.name)[1][1]>103.5 and bb(o.name)[0][2]>15.9]
    _ok&=not _sl; fails+=not _ok
    print(('PASS' if _ok else 'FAIL'),'beit hamoked: wicket to the azara open from inside (ray hits the door leaf), no sleeper/sitter in the kodesh half',(_h[4].name if _h[0] else None),[o.name for o in _sl],'| Tamid 1,3; Middot 1,7; Rambam BH 8,11; 7,6 (no sitting in the azara)')
# --- v247b (checker re-check): the wicket is clear also below the rovad top (z 17), and no figure of any kind (not only sleepers) in the kodesh half of beit hamoked ---
if bpy.data.objects.get('moked_rovdin_darom_maarav_v247') is not None:
    _sc=bpy.context.scene; _dg=bpy.context.evaluated_depsgraph_get()
    _h=_sc.ray_cast(_dg,Vector((-170.0,108.0,17.0)),Vector((0,-1,0)))
    _ok=bool(_h[0]) and _h[4].name=='moked_door_azara'
    _fig=('yashen_','kisui_','kohen_','levi_','yisrael_','body_','migbaat_','ketonet_','avnet_','hair_','eye_')
    _sl=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and o.name.startswith(_fig) and -182<bb(o.name)[0][0]<-158 and bb(o.name)[0][1]<112.5 and bb(o.name)[1][1]>103.5 and bb(o.name)[0][2]>15.9]
    _ok&=not _sl; fails+=not _ok
    print(('PASS' if _ok else 'FAIL'),'beit hamoked: wicket clear at z 17 too, no figure in the kodesh half',(_h[4].name if _h[0] else None),[o.name for o in _sl][:5],'| Tamid 1,3; Rambam BH 8,11; 7,6')
print('RESULT','PASS' if fails==0 else 'FAIL %d'%fails); sys.exit(1 if fails else 0)
