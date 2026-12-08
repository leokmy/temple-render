# v28 – T-099 ג: רקע עתיק בשוט הר הבית (S01) – בלי מגדלים מודרניים. מבוסס על v27 (work/model.blend).
# במש של העיר (city__m_ffffff_0.00_0.95_) יש מאות "מגדלים" (תיבות בגובה 30–187 אמה) מעבר ל-680 אמה מהמרכז – רקע של ירושלים של היום.
# בתי העיר העתיקה היו נמוכים (בית בן קומה–שתיים); לכן: כל בניין שגבהו מעל 30 אמה מונמך ל-12 אמות (בסיסו במקומו).
# לא מוחקים: הגיאומטריה המקורית של המגדלים נשמרת בעצם מוסתר city_archive_v27_towers (לא מרונדר).
# אין כאן מידה הלכתית – רקע בלבד; שום עצם של המקדש לא זז (measure_guard).
import bpy, bmesh, numpy as np, sys
SRC='/home/claude/temple-render/work/model.blend'; DST=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
H_MAX, H_NEW = 30.0, 12.0
o=bpy.data.objects['city__m_ffffff_0.00_0.95_']
bm=bmesh.new(); bm.from_mesh(o.data)
# הקירות הם ריבועים נפרדים; מאחדים קודקודים חופפים בעותק עזר כדי לזהות בניין שלם
aux=bm.copy(); bmesh.ops.remove_doubles(aux,verts=aux.verts,dist=0.02)
aux.verts.ensure_lookup_table(); bm.verts.ensure_lookup_table()
# מיפוי קודקוד מקורי -> קודקוד ממוזג לפי מיקום
from mathutils import kdtree
kd=kdtree.KDTree(len(aux.verts))
for v in aux.verts: kd.insert(v.co,v.index)
kd.balance()
na=len(aux.verts); par=np.arange(na)
def find(i):
    r=i
    while par[r]!=r: r=par[r]
    while par[i]!=r: par[i],i=r,par[i]
    return r
for e in aux.edges:
    a,b=find(e.verts[0].index),find(e.verts[1].index)
    if a!=b: par[a]=b
MW=o.matrix_world
root=np.array([find(i) for i in range(na)]); zw=np.array([(MW@v.co).z for v in aux.verts])
u,inv=np.unique(root,return_inverse=True)
zmin=np.full(len(u),1e9); zmax=np.full(len(u),-1e9); np.minimum.at(zmin,inv,zw); np.maximum.at(zmax,inv,zw)
tall=(zmax-zmin)>H_MAX
print('buildings',len(u),'tall',int(tall.sum()))
amap=np.array([kd.find(v.co)[1] for v in bm.verts])
isl=inv[amap]; tv=tall[isl]
# ארכיון: עותק של המגדלים בלבד
arc=bm.copy(); arc.verts.ensure_lookup_table()
bmesh.ops.delete(arc,geom=[v for v in arc.verts if not tv[v.index]],context='VERTS')
me=bpy.data.meshes.new('city_archive_v27_towers'); arc.to_mesh(me); arc.free()
for m in o.data.materials: me.materials.append(m)
ao=bpy.data.objects.new('city_archive_v27_towers',me); ao.matrix_world=o.matrix_world.copy()
ac=bpy.data.collections.get('archive_v27_city') or bpy.data.collections.new('archive_v27_city')
if ac.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(ac)
ac.objects.link(ao); ac.hide_render=True; ac.hide_viewport=True; ao.hide_render=True
# הנמכה: z_new = zmin + (z - zmin) * H_NEW/h  (במרחב העולם; המטריצה של העצם היא זהות או הזזה בלבד)
inv_mw=MW.inverted()
cnt=0
for v in bm.verts:
    if not tv[v.index]: continue
    i=isl[v.index]; w=MW@v.co; w.z=zmin[i]+(w.z-zmin[i])*H_NEW/(zmax[i]-zmin[i]); v.co=inv_mw@w; cnt+=1
bm.to_mesh(o.data); bm.free(); aux.free(); o.data.update()
o['T-099c']='v28: %d בניינים מעל %g אמה הונמכו ל-%g אמות (רקע עתיק); המקור ב-city_archive_v27_towers'%(int(tall.sum()),H_MAX,H_NEW)
bpy.ops.wm.save_as_mainfile(filepath=DST,compress=False)
print('BUILT',DST,'verts moved',cnt)
